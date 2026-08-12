#!/usr/bin/env python3
"""Rigorous single-block certificate for nontrivial zeros of the Riemann zeta function.

A block is the half-open height interval ``(t_lo, t_hi]`` with integer endpoints.

Path A (count).  ``arb(t).zeta_nzeros()`` returns the number ``N(t)`` of zeros of
``zeta(s)`` with ``0 < Im(s) <= t``, counted with multiplicity.  This is Arb's
unconditional implementation of Turing's method.  The block target is
``delta = N(t_hi) - N(t_lo)``: the number of zeros of ``zeta`` anywhere in the
critical strip whose imaginary part lies in ``(t_lo, t_hi]``.

Path B (locate).  This file scans the critical line only, using ball arithmetic on
``zeta`` and ``lgamma``, and certifies sign changes of Hardy's function
``Z(t) = exp(i*theta(t)) * zeta(1/2 + i*t)``.  A certified sign change on ``(u, v)``
brackets at least one zero of ``Z``, hence a zero of ``zeta`` with real part exactly
``1/2``.  Path B never calls Arb's zero-finding or zero-counting code.  Arb's
principal branch of ``lgamma`` differs from the continuous Riemann-Siegel theta by a
multiple of ``2*pi``, which ``exp(i*theta)`` annihilates, so the computed value is
Hardy Z itself.

Inference.  Certified sign changes lie in disjoint brackets, so
``sign_changes <= distinct on-line zeros <= zeros with multiplicity = delta``.
If Path B certifies ``delta`` sign changes, both inequalities are equalities: every
zero in the block is simple and on the critical line.  Any off-line zero, multiple
zero, or unresolved close pair makes the scan fall short of ``delta`` and the block
fails to certify; the gate has no silent false positive.

Scope.  Nothing outside the block is certified.  No finite set of blocks is evidence
for the Riemann Hypothesis as a universal statement.

Trust.  Correctness rests on Arb ball enclosures being valid.  That assumption is
irreducible here and is declared, not verified, by this file.

Determinism.  Every grid point is an exact dyadic rational, the precision ladder and
the refinement order are fixed, and no randomness is used.
"""

from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
import platform
import sys
import time

from flint import acb, arb, ctx

PREC_LADDER = (64, 96, 128, 192, 256, 384, 512, 1024, 2048, 4096)
MAX_BISECTION_DEPTH = 14


def hardy_z(num: int, den_exp: int, prec: int) -> acb:
    """Hardy Z at the exact dyadic point ``num / 2**den_exp``, as a ball."""
    ctx.prec = prec
    t = arb(num) / arb(1 << den_exp)
    zeta_value = acb(arb(1) / 2, t).zeta()
    log_gamma = acb(arb(1) / 4, t / 2).lgamma()
    theta = log_gamma.imag - (t / 2) * arb.pi().log()
    return acb(arb(0), theta).exp() * zeta_value


def certified_sign(num: int, den_exp: int) -> tuple[int, int, float]:
    """Return ``(sign, prec, magnitude)``; ``sign`` 0 means the sign stayed undecided.

    ``magnitude`` is a certified lower bound on ``|Z|`` and is used only to order the
    refinement queue, never in the certified conclusion.
    """
    for prec in PREC_LADDER:
        value = hardy_z(num, den_exp, prec)
        if not value.imag.contains(arb(0)):
            raise AssertionError(
                f"Z({num}/2^{den_exp}) enclosure lost reality at prec {prec}"
            )
        real_part = value.real
        if real_part > 0:
            return 1, prec, float(real_part.abs_lower())
        if real_part < 0:
            return -1, prec, float(real_part.abs_lower())
    return 0, PREC_LADDER[-1], 0.0


def initial_step_exponent(t_hi: int) -> int:
    """Smallest ``m`` with ``2**-m`` below a third of the mean zero spacing at ``t_hi``."""
    height = max(t_hi, 10)
    mean_spacing = 2 * math.pi / math.log(height / (2 * math.pi))
    exponent = 0
    while 2.0**-exponent > mean_spacing / 3.0:
        exponent += 1
    return exponent


def scan_block(t_lo: int, t_hi: int, delta: int, strategy: str) -> dict:
    """Certify sign changes of Z on ``(t_lo, t_hi]`` until ``delta`` are found.

    ``strategy`` selects the refinement order only.  Both strategies stop the moment
    ``delta`` sign changes are certified, so the certified conclusion is independent
    of the choice; only the cost differs.

    ``global``   bisects every equal-sign gap in the block, round by round.
    ``priority`` bisects equal-sign gaps level by level like ``global``, but inside
                 each level it visits gaps in increasing order of the smaller
                 certified ``|Z|`` at their endpoints, and stops the moment the block
                 target is reached instead of finishing the level.
    """
    base_exp = initial_step_exponent(t_hi)
    den_exp = base_exp + MAX_BISECTION_DEPTH
    stride = 1 << MAX_BISECTION_DEPTH

    points = list(range(t_lo << den_exp, (t_hi << den_exp) + 1, stride))
    signs: dict[int, int] = {}
    magnitudes: dict[int, float] = {}
    evaluations = 0
    max_prec = 0
    undecided: list[str] = []

    def evaluate(point: int) -> int:
        nonlocal evaluations, max_prec
        sign, prec, magnitude = certified_sign(point, den_exp)
        evaluations += 1
        max_prec = max(max_prec, prec)
        signs[point] = sign
        magnitudes[point] = magnitude
        if sign == 0:
            undecided.append(f"{point}/2^{den_exp}")
        return sign

    for point in points:
        evaluate(point)

    found = sum(
        1 for a, b in zip(points, points[1:]) if signs[a] * signs[b] < 0
    )
    initial_grid_sign_changes = found

    gaps = [(a, b) for a, b in zip(points, points[1:]) if signs[a] * signs[b] >= 0]
    refinement_evaluations = 0
    refinement_successes = 0
    max_depth_used = 0

    if strategy == "priority":
        queue = [(0, min(magnitudes[a], magnitudes[b]), a, b) for a, b in gaps]
        heapq.heapify(queue)
        while found < delta and queue:
            depth, _, a, b = heapq.heappop(queue)
            if depth >= MAX_BISECTION_DEPTH:
                continue
            middle = (a + b) // 2
            evaluate(middle)
            refinement_evaluations += 1
            max_depth_used = max(max_depth_used, depth + 1)
            if signs[middle] * signs[a] < 0:
                found += 2
                refinement_successes += 1
            else:
                for left, right in ((a, middle), (middle, b)):
                    heapq.heappush(
                        queue,
                        (depth + 1, min(magnitudes[left], magnitudes[right]), left, right),
                    )
    else:
        depth = 0
        while found < delta and depth < MAX_BISECTION_DEPTH:
            depth += 1
            next_gaps = []
            for a, b in gaps:
                middle = (a + b) // 2
                evaluate(middle)
                refinement_evaluations += 1
                if signs[middle] * signs[a] < 0:
                    found += 2
                    refinement_successes += 1
                else:
                    next_gaps.extend([(a, middle), (middle, b)])
            gaps = next_gaps
            max_depth_used = depth

    ordered = sorted(signs)
    brackets = [
        f"{a},{b}"
        for a, b in zip(ordered, ordered[1:])
        if signs[a] * signs[b] < 0
    ]
    digest = hashlib.sha256(
        ("\n".join([f"den_exp={den_exp}"] + brackets) + "\n").encode("utf-8")
    ).hexdigest()

    return {
        "sign_changes": len(brackets),
        "denominator_exponent": den_exp,
        "initial_step_exponent": base_exp,
        "max_bisection_depth_used": max_depth_used,
        "grid_points": len(ordered),
        "evaluations": evaluations,
        "initial_grid_evaluations": evaluations - refinement_evaluations,
        "initial_grid_sign_changes": initial_grid_sign_changes,
        "refinement_evaluations": refinement_evaluations,
        "refinement_sign_changes": 2 * refinement_successes,
        "max_precision_bits": max_prec,
        "undecided_points": undecided,
        "bracket_digest": f"sha256:{digest}",
    }


def certify(t_lo: int, t_hi: int, strategy: str) -> dict:
    if not 0 <= t_lo < t_hi:
        raise SystemExit("require 0 <= t_lo < t_hi")
    ctx.prec = 128
    n_lo = int(arb(t_lo).zeta_nzeros().unique_fmpz()) if t_lo else 0
    n_hi = int(arb(t_hi).zeta_nzeros().unique_fmpz())
    delta = n_hi - n_lo

    started = time.time()
    scan = scan_block(t_lo, t_hi, delta, strategy)
    elapsed = time.time() - started

    certificate = {
        "t_lo": t_lo,
        "t_hi": t_hi,
        "n_lo": n_lo,
        "n_hi": n_hi,
        "delta_n": delta,
        "sign_changes": scan["sign_changes"],
        "all_zeros_on_line_and_simple": scan["sign_changes"] == delta
        and not scan["undecided_points"],
        "max_precision_bits": scan["max_precision_bits"],
    }
    certificate_digest = hashlib.sha256(
        json.dumps(certificate, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    return {
        "certificate": certificate,
        "certificate_digest": f"sha256:{certificate_digest}",
        "scan": {
            "strategy": strategy,
            "denominator_exponent": scan["denominator_exponent"],
            "initial_step_exponent": scan["initial_step_exponent"],
            "max_bisection_depth_used": scan["max_bisection_depth_used"],
            "grid_points": scan["grid_points"],
            "evaluations": scan["evaluations"],
            "initial_grid_evaluations": scan["initial_grid_evaluations"],
            "initial_grid_sign_changes": scan["initial_grid_sign_changes"],
            "refinement_evaluations": scan["refinement_evaluations"],
            "refinement_sign_changes": scan["refinement_sign_changes"],
            "undecided_points": scan["undecided_points"],
            "bracket_digest": scan["bracket_digest"],
            "seconds": round(elapsed, 3),
        },
        "environment": {
            "python": platform.python_version(),
            "python_flint": __import__("flint").__version__,
            "platform": platform.platform(),
            "deterministic": True,
            "random_seeds": [],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Certify one height block.")
    parser.add_argument("--t-lo", type=int, required=True)
    parser.add_argument("--t-hi", type=int, required=True)
    parser.add_argument("--refine", choices=("priority", "global"), default="priority")
    parser.add_argument("--out", default="-")
    args = parser.parse_args()

    result = certify(args.t_lo, args.t_hi, args.refine)
    text = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if args.out == "-":
        sys.stdout.write(text)
    else:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text)
    return 0 if result["certificate"]["all_zeros_on_line_and_simple"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
