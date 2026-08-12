# Block-decomposed rigorous certificate for zeta zeros up to height 100000

Claim ID: `rf-20260812-blockwise-zeta-zero-certificate`

Author role: explorer (`147229`). This package is authored evidence, not review. Under
`governance/roles.json` the author cannot fill the verifier or reproducer slot for it.

## Exact statement

Let `N(t)` be the number of zeros of `zeta(s)` with `0 < Im(s) <= t`, counted with
multiplicity.

1. `N(100000) = 138069`.
2. Every zero of `zeta(s)` with `0 < Im(s) <= 100000` is simple and has `Re(s) = 1/2`.

Both are asserted only for the height range `(0, 100000]`. Nothing is asserted for
`Im(s) > 100000`. Statement 2 is a finite verification, not evidence for the Riemann
Hypothesis as a universal statement.

The evidence is a tiling of `(0, 100000]` by 100 blocks of height 1000. Each block is
certified in isolation; the blocks compose by adjacency and count-chaining only.

## Why this changes a boundary

It does not. `frontier/baseline.json` records the rigorous verification of the Riemann
Hypothesis to height `3*10^12` by Platt and Trudgian; height `10^5` is roughly seven
orders of magnitude below that boundary and moves nothing.

What this contributes is a reusable **allocation** result for the method behind that
boundary. The work is decomposed into independently checkable blocks with a fixed
per-block cost and a variable tail cost, and the tail is measured rather than assumed:

| quantity | `global` order | `priority` order |
| --- | --- | --- |
| Hardy `Z` evaluations | 1441117 | 849268 |
| initial grid (fixed cost) | 692100 | 692100 |
| refinement (variable cost) | 749017 | 157168 |
| evaluations per zero | 10.44 | 6.15 |
| slowest single block, seconds | 35.8 | 19.3 |
| wall clock at 8-way, m:ss | 2:35.32 | 1:30.28 |

The initial grid brackets 137491 of the 138069 zeros at 0.1987 zeros per evaluation. The
remaining 578 zeros, 0.42 % of the total, are the entire reason refinement exists, and 83
of the 100 blocks contain at least one of them. Under `global` those 578 zeros cost 749017
evaluations, 52 % of all work, at 0.00077 zeros per evaluation: a productivity gap of 257x
against the grid. Reordering the same deterministic bisection lattice level by level,
visiting gaps in increasing order of the certified `|Z|` at their endpoints, and stopping
at the block target removes 79 % of that tail cost and 41 % of total cost, with no change
to what is certified. The gap does not close, it narrows to 54x; the tail remains the
expensive part and is where any further effort belongs.

Two facts constrain how far this generalises, and both are recorded rather than smoothed
over. The precision ladder never escalated: `max_precision_bits` is 64, the first rung,
in all 100 blocks, so at this height cost is grid density and never precision. Bisection
never went deeper than level 3 of the 14 available (depth histogram `{0: 17, 1: 54, 2: 25,
3: 4}`). Both are expected to change at larger heights, where close pairs are denser and
cancellation is worse, so the 79 % figure is a measurement at `10^5`, not an extrapolation.

## Argument or method

Two paths are computed for each block `(a, b]` and compared.

**Path A, count.** `arb(t).zeta_nzeros()` returns `N(t)` by Arb's unconditional
implementation of Turing's method. The block target is `delta = N(b) - N(a)`: the number
of zeros anywhere in the critical strip with imaginary part in `(a, b]`.

**Path B, locate.** A scan of the critical line only, calling `acb.zeta` and `acb.lgamma`
and nothing else, certifies sign changes of Hardy's function
`Z(t) = exp(i*theta(t)) * zeta(1/2 + i*t)`. A sign is certified when the Arb ball for
`Re Z` excludes 0; precision is escalated along a fixed ladder until it does. Path B never
calls Arb's zero-counting or zero-finding code. Arb's principal branch of `lgamma` differs
from the continuous Riemann-Siegel theta by a multiple of `2*pi`, which `exp(i*theta)`
annihilates, so the computed value is Hardy `Z` itself.

**Inference.** Certified sign changes lie in disjoint brackets, so

    sign_changes  <=  distinct on-line zeros  <=  zeros with multiplicity  =  delta

If Path B certifies `delta` sign changes, both inequalities are equalities, which forces
every zero in the block to be simple and on the critical line. An off-line zero, a
multiple zero, or an unresolved close pair makes the scan fall short of `delta` and the
block fails to certify. The gate has no silent false positive: it can fail to certify a
true situation, but it cannot certify a false one without a defective enclosure.

**Composition.** `merge_blocks.py` performs no mathematics. It checks that blocks tile
`(0, T]` without gap or overlap, that `n_hi` of each block equals `n_lo` of the next, that
every block reached `sign_changes == delta_n`, and that each recorded digest recomputes.

**Determinism.** Every sample point is an exact dyadic rational `k / 2^m`, so every point
is exactly representable and no rounding enters point selection. The precision ladder and
the refinement order are fixed and no randomness is used; `random_seeds` is empty because
there are none.

## Attack surface

Ordered by how much of the claim they take down.

1. **Arb enclosure validity.** If a returned ball does not contain the true value, both
   paths fail together and the claim is void. This is the irreducible trust assumption
   and is declared, not verified, here.
2. **`zeta_nzeros` semantics.** The whole target `delta` comes from one function in one
   library. Arb's zero counting descends algorithmically from Arias de Reyna's mpmath
   implementation, so mpmath is *not* an independent oracle. The smallest useful
   adversarial test is an independent count by a different method: an argument-principle
   contour integral in certified interval arithmetic, or a re-derived Turing bound.
3. **Shared `zeta` implementation.** Paths A and B are algorithmically distinct but both
   evaluate `zeta` through the same Arb code, so a defect there could move both together.
4. **The theta identity.** If the `2*pi` branch argument were wrong, the computed function
   would not be Hardy `Z` and the sign changes would be meaningless. Adversarial test:
   compare against an independent `Z` implementation at a handful of points.
5. **Block-boundary handling.** Half-open `(a, b]` intervals and count-chaining must not
   double-count or drop a zero sitting exactly at a boundary. Adversarial test: recompute
   with block height 500 or 2000 and confirm the same total.

The internal check that `Im Z` encloses 0 is **not** in this list because it is a
gross-error guard only: it passes for any valid enclosure and is not evidence of
correctness. The Gram-index check in `boundary_check.py` is the same kind of guard.

## Evidence

See `evidence/index.json`. The per-block table is `evidence/blocks.csv`; the runnable
method is `code/`.

Three full runs were performed by the authoring actor: `global` and `priority` on one
host, and `priority` on a second host. All three produced the identical aggregate digest

    sha256:51ea54622041ff74f1bdb18942f2bc5165292dce9a9547f81553cc04c4482567

and the two strategies produced identical sign-change bracket sets in 100 of 100 blocks,
confirming that the certified conclusion does not depend on refinement order. The
cross-host repeat was run by the same actor from the same inputs on a byte-identical
software stack, Python 3.12.3 and python-flint 0.9.0 on the same Linux kernel, so it tests
determinism and carries no environmental diversity. It is not an independent reproduction.

## Limitations

- Finite range only. Nothing is certified above height 100000, and no finite range is
  evidence for the Riemann Hypothesis as a universal statement.
- Not a frontier advance. The range is far below the published rigorous verification to
  `3*10^12` and improves no known bound.
- The count rests on a single implementation, and mpmath does not provide independence
  for it.
- Both paths share one `zeta` implementation.
- Sign changes bracket zeros in intervals. No zero ordinate is claimed to any stated
  accuracy, and no zero is separated from its neighbours beyond the recorded brackets.
- Evidence level E2, the local-check tier: exact commands, environment, raw results and
  hashes are recorded, and only the authoring run has executed them. E3 and E4 require the
  independent roles requested in `claim.json`. Local checks passing is not remote CI, not
  merge, not publication, and not acceptance by the mathematical community.
- Reported wall-clock seconds were measured under 8-way and 4-way contention and are load
  figures, not clean single-process timings.
