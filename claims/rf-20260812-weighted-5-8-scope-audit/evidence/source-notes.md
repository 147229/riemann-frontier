# Source notes for weighted 5/8 scope audit

All page numbers refer to the rendered PDF page labels and the exact hashes in
`evidence/index.json`.

## Pascadi, arXiv:2505.00653v2

- Page 1 identifies version 2 dated 2025-06-29.
- Page 2, Definition 1.1 defines triply-well-factorable weights.
- Page 2, Theorem 1.3(i) states the prime-distribution estimate for
  `Q <= x^(5/8-epsilon)` with those weights.
- Page 2 explicitly says this improves Lichtman's `66/107` exponent.
- Page 3, Corollary 1.4 states the upper bound
  `#{p <= x: p and p+2 prime} <= (3.203 + o(1)) Pi_2(x)`.
- Page 3 says this improves Lichtman's constant `3.229`.

## Lichtman, arXiv:2309.08522v1

- Page 1 identifies version 1 dated 2023-08-30.
- Page 3, Definition 1.4 defines triply well-factorable weights.
- Pages 3-4, Corollary 1.5 and Theorem 1.7 give the unconditional
  `66/107` exponent in that weight class.
- Page 2, Theorem 1.1 is an upper bound for the twin-prime counting function,
  not a lower bound.

## D. H. J. Polymath, arXiv:1407.4897v4

- The abstract and Theorem 1.4 state the unconditional `H_1 <= 246` result.
- Section 8, pages 68-71, discusses the parity barrier and distinguishes the
  missing bilinear correlation input from linear distribution information.

## Audit inference

The strict exponent comparison is exact: `5/8 - 66/107 = 7/856`.
The source-supported direct application changes a twin-prime counting upper
bound. Since an upper bound alone supplies no positive lower bound, it cannot by
itself establish the infinitely-often existence statement required to decrease
`H_1`. This inference is deliberately limited to the declared sources and does
not exclude a future transfer theorem with additional hypotheses.

## Environment

- Base Git SHA: `ec3f0bacd872dcdbde92c1d955a123edbf2ac44f`
- macOS 26.2, build 25C56, arm64
- curl 8.7.1
- Python 3.12.13
- pypdf 6.10.0
- pypdfium2 5.12.1
- Deterministic; no random seed
