# Independent reproduction

This file is written by the claim author as a recipe, not as an independent result.

## Clean-room prerequisites

- A clean checkout of the exact claim commit and Python 3.9.6 or newer.
- No third-party Python packages, network service, floating-point arithmetic, or random seed.
- Less than 10 MiB disk and 64 MiB memory are sufficient for this 50-element input.

## Commands

From the repository root, use the regression-code commit and the frozen author-computation identifier recorded separately in `evidence/index.json`:

```bash
CLAIM=claims/rf-20260812-h50-sharded-admissibility
CODE_COMMIT=a4df36c358dc80aa0cbbb8ee5a94c86ee10447c0
AUTHOR_CODE_COMMIT=60a27841106c0332df78e9f3965b9331c96814e6

python3 "$CLAIM/evidence/check_admissibility.py" self-test
python3 "$CLAIM/evidence/check_admissibility.py" self-test --case missing-cover
python3 "$CLAIM/evidence/check_admissibility.py" self-test --case overlap
python3 "$CLAIM/evidence/check_admissibility.py" self-test --case cross-commit
python3 "$CLAIM/evidence/check_admissibility.py" self-test --case cross-input
python3 "$CLAIM/evidence/check_admissibility.py" self-test --case altered-record
python3 "$CLAIM/evidence/check_admissibility.py" shard \
  --input "$CLAIM/evidence/h50-tuple.json" \
  --primes 2,3,5,7,11,13,17,19,23,29,31,37,41,43,47 \
  --code-commit "$CODE_COMMIT" \
  --output /tmp/h50-all-primes.json
python3 "$CLAIM/evidence/check_admissibility.py" merge \
  --input "$CLAIM/evidence/h50-tuple.json" \
  --code-commit "$CODE_COMMIT" \
  --shards /tmp/h50-all-primes.json \
  --output /tmp/h50-merged.json
python3 "$CLAIM/evidence/check_admissibility.py" merge \
  --input "$CLAIM/evidence/h50-tuple.json" \
  --code-commit "$AUTHOR_CODE_COMMIT" \
  --shards \
    "$CLAIM/evidence/author-run/yinxing-1.json" \
    "$CLAIM/evidence/author-run/yinxing-2.json" \
    "$CLAIM/evidence/author-run/yinxing-3.json" \
  --output /tmp/h50-author-merged.json
shasum -a 256 "$CLAIM/evidence/h50-tuple.json" /tmp/h50-all-primes.json /tmp/h50-merged.json
shasum -a 256 /tmp/h50-author-merged.json
```

## Expected observations

The full self-test prints one `PASS` line for the positive merge and each fail-closed case, followed by `self-test: PASS`. Every individual rejection-test command exits 0 only after its child merger exits 1 with the exact expected error recorded in `evidence/index.json`: incomplete required-prime cover, prime overlap, code-commit mismatch, input-hash mismatch, or altered residue record. A merger that accepts any of those fixtures makes the test command fail.

The fresh merged JSON reports 50 distinct elements, diameter 246, the 15 checked primes, `finite_check_passed: true`, `admissible: true`, and `error_bound: zero; exact integer arithmetic`. The committed author-shard merge has SHA-256 `f9518390b92efd9576655830b3806070942f7d21893e9aa4c1d5664121b77b2f`. A one-shard clean rerun uses the regression commit as its code identifier and may have different artifact hashes while retaining the same residue records.

## Failure interpretation

Any complete residue set for a required prime, tuple mismatch against the cited source, or acceptance of missing, overlapping, altered, cross-commit, or cross-input shards refutes the stated computation or merge contract. An unavailable Python executable, filesystem permission error, or running a different commit is an environment mismatch and does not by itself refute the claim.

Executing this author-written recipe is not automatically independent reproduction. Independence still requires a separate actor and information path, a clean checkout, and a public review artifact tied to the exact reviewed head.
