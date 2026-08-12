# Independent reproduction

This file is written by the claim author as a recipe, not as an independent result.

## Clean-room prerequisites

- Clean checkout of base commit `ec3f0bacd872dcdbde92c1d955a123edbf2ac44f`.
- Network access to the three versioned arXiv PDF URLs below.
- `curl 8.7.1`, `shasum 6.02`, Python `3.12.13`, `pypdf 6.10.0`, and a
  PDF renderer such as `pypdfium2 5.12.1`.
- No random input; the procedure is deterministic.

## Commands

```bash
mkdir -p /tmp/rf-weighted-5-8-audit
cd /tmp/rf-weighted-5-8-audit
curl -L --fail 'https://arxiv.org/pdf/2505.00653v2' -o pascadi.pdf
curl -L --fail 'https://arxiv.org/pdf/2309.08522v1' -o lichtman.pdf
curl -L --fail 'https://arxiv.org/pdf/1407.4897v4' -o polymath8b.pdf
shasum -a 256 pascadi.pdf lichtman.pdf polymath8b.pdf
python3 - <<'PY'
from fractions import Fraction
print(Fraction(5, 8) - Fraction(66, 107))
PY
```

Use a PDF reader to inspect Pascadi pages 2-3, Lichtman pages 3-4, and
Polymath8b pages 1-3 and 68-71. Extraction is only an index; confirm formulae
against rendered pages.

## Expected observations

- Pascadi PDF SHA-256:
  `2d0ba49950c69ea94b67d3f45e432f4a7fc7dc8dbb0d5c911e99db8c5f2f13b3`
- Lichtman PDF SHA-256:
  `665693af46aee2d743e0a1f61c6e35464dc8113e3083b9f3546bfa7de98c55b5`
- Polymath8b PDF SHA-256:
  `4085a675d4716db2b22e672d083d4e38262b88b37b8d05b06bcdceb7cb4086a7`
- Fraction command output: `7/856`.
- Pascadi page 2 contains Theorem 1.3 with exponents `5/8 - epsilon` and
  `3/5 - epsilon`; page 3 contains the twin-prime counting upper bound with
  constant `3.203`.

## Failure interpretation

- A hash mismatch means the evidence input is not the audited version; retrieve
  the exact version again before judging the claim.
- Failure to render or extract text is an environment problem unless the PDF hash
  also differs.
- A different exact exponent comparison, a hypothesis mismatch, or a valid
  derivation of `H_1 < 246` from the declared inputs defeats the audit claim.
- Finding a newer paper is a literature-refresh event, not by itself a refutation
  of this source-scoped statement.
