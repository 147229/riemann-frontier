#!/usr/bin/env python3
"""Gross-error check on the Path A zero counts, independent of Turing's method.

For the Gram point ``g_n`` the Riemann-Siegel theta satisfies ``theta(g_n) = n*pi``
exactly, so the Riemann-von Mangoldt formula ``N(t) = theta(t)/pi + 1 + S(t)`` gives
``N(g_n) = n + 1 + S(g_n)``.  For an integer height ``T`` with ``g_n <= T < g_{n+1}``
we get ``theta(T)/pi`` in ``[n, n+1)`` and therefore ``N(T) - n - 1`` differs from
``S(T)`` by less than one.

``S(t)`` is known to be small at these heights, so ``N(T) - n`` far from 1 would
expose a gross error in the counting path.  This check uses ``arb.gram_point``, which
inverts theta and does not count zeros; it constrains ``N(T)`` only to within about
one unit and therefore does NOT independently determine ``N(T)``.
"""

from __future__ import annotations

import argparse
import json

from flint import arb, ctx


def gram_index_at(height: int) -> int:
    """Largest ``n`` with ``g_n <= height``, found by rigorous bracketing."""
    ctx.prec = 128
    target = arb(height)
    low, high = -1, 16
    while arb.gram_point(high) < target:
        low, high = high, high * 2
    while high - low > 1:
        middle = (low + high) // 2
        if arb.gram_point(middle) < target:
            low = middle
        else:
            high = middle
    return low


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--t-max", type=int, required=True)
    parser.add_argument("--step", type=int, required=True)
    parser.add_argument("--out", default="-")
    args = parser.parse_args()

    rows = []
    for height in range(args.step, args.t_max + 1, args.step):
        ctx.prec = 128
        count = int(arb(height).zeta_nzeros().unique_fmpz())
        index = gram_index_at(height)
        rows.append({"t": height, "n_t": count, "gram_index": index, "n_minus_gram": count - index})

    residuals = [row["n_minus_gram"] for row in rows]
    result = {
        "boundaries_checked": len(rows),
        "n_minus_gram_min": min(residuals),
        "n_minus_gram_max": max(residuals),
        "consistent": max(abs(value - 1) for value in residuals) <= 6,
        "rows": rows,
    }
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.out == "-":
        print(text)
    else:
        open(args.out, "w", encoding="utf-8").write(text)
    return 0 if result["consistent"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
