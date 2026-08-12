# Pascadi 5/8 - epsilon weighted distribution does not by itself lower H1 <= 246

Claim ID: `rf-20260812-weighted-5-8-scope-audit`

## Exact statement

Fix the registered source versions arXiv:2505.00653v2 (Pascadi), arXiv:2309.08522v1
(Lichtman), and arXiv:1407.4897v4 (D. H. J. Polymath).

1. For every fixed nonzero integer `a`, every `A > 0`, every `epsilon > 0`, and
   `Q <= x^(5/8-epsilon)`, Pascadi Theorem 1.3(i) gives the stated averaged
   prime-distribution estimate when `(lambda_q)` is triply-well-factorable of
   level `Q`.
2. This is a strict exponent improvement over Lichtman's `66/107` result in
   the weight class that Pascadi v2 page 2 identifies as common to both results,
   because

   `5/8 - 66/107 = 7/856 > 0`.
3. Pascadi's declared twin-prime consequence, Corollary 1.4, is the upper bound

   `pi_2(x) <= (3.203 + o(1)) Pi_2(x)`.

   That inequality supplies no positive lower bound for `pi_2(x)`. Consequently,
   the cited result by itself does not establish `H_1 < 246`.

This is an `obstruction` claim about the direct transfer of one theorem, not a
claim that no future combination of weighted estimates and new lower-bound input
could improve `H_1`.

The positive source comparison `66/107 -> 5/8 - epsilon` is informational. The
normative content of this claim is the obstruction to reporting the cited upper
bound as a bounded-gap existence result without an additional transfer theorem.

## Why this changes a boundary

The encoded theorem boundary for triply-well-factorable weights moves from
`66/107` to `5/8`. The separate unconditional bounded-gap boundary remains
`H_1 <= 246` on the registered evidence. Keeping these as distinct graph nodes
prevents an upper-bound sieve improvement from being misreported as an
existence theorem.

## Argument or method

### A1. Match the hypotheses

Pascadi v2, page 2, Definition 1.1 gives the triply-well-factorable three-fold
convolution class and explicitly identifies Theorem 1.3(i) as improving
Lichtman's `66/107` exponent in that class. This audit records that published
statement; an independent verifier must still check the hypothesis match against
both theorem texts.

### A2. Compare the exponents

The exact arithmetic is

`5/8 - 66/107 = (535 - 528)/856 = 7/856`.

No numerical approximation is needed.

### A3. Inspect the conclusion type

Pascadi v2, page 3, Corollary 1.4 is an upper bound for the number of twin
primes up to `x`. It improves the multiplicative constant from `3.229` to
`3.203`, but it does not assert a positive lower bound or divergence.

### A4. Check against the bounded-gap definition

Polymath8b v4 defines `H_1 = liminf (p_(n+1) - p_n)` and proves
`H_1 <= 246`. A strict improvement requires an existence conclusion for
infinitely many prime pairs in a smaller fixed interval. An upper bound on
`pi_2(x)` is compatible even with `pi_2(x)` eventually constant, so A3 alone
cannot supply that conclusion.

The first non-mechanical step is the scope judgment in A4: it checks the
logical direction of the cited consequence and refuses an unstated transfer
from a weighted upper-bound estimate to a bounded-gap lower bound.

## Attack surface

- Hypothesis mismatch: show that Pascadi and Lichtman use materially different
  weight classes despite the explicit comparison on Pascadi page 2.
- Version drift: show that a later identified version retracts or changes
  Theorem 1.3(i) or Corollary 1.4.
- Missing transfer: provide a line-addressable theorem, with all hypotheses
  checked, that converts Pascadi Theorem 1.3(i) into `H_1 < 246`.
- Arithmetic error: refute the exact difference `7/856`.

## Evidence

See `evidence/index.json`. Large artifacts must use content-addressed pointers.

## Limitations

- It does not independently verify any proof in the three cited papers.
- It does not claim `5/8` is current-best in every distribution setting.
- It does not prove a universal non-implication theorem.
- It does not improve `H_1`, prove twin primes, or bear directly on RH.
- The finite PDF extraction and rendering checks validate source handling only,
  not the universal mathematics in the papers.
