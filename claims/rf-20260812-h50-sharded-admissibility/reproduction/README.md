# Independent reproduction

This file is written by the claim author as a recipe, not as an independent result.

## Clean-room prerequisites

- A clean checkout of the exact claim commit and Python 3.12 or newer.
- No third-party Python packages, network service, floating-point arithmetic, or random seed.
- Less than 10 MiB disk and 64 MiB memory are sufficient for this 50-element input.

## Commands

From the repository root, set `CLAIM=claims/rf-20260812-h50-sharded-admissibility` and use the exact computation code commit recorded in `evidence/index.json`:

```bash
python3 "$CLAIM/evidence/check_admissibility.py" self-test
python3 "$CLAIM/evidence/check_admissibility.py" shard \
  --input "$CLAIM/evidence/h50-tuple.json" \
  --primes 2,3,5,7,11,13,17,19,23,29,31,37,41,43,47 \
  --code-commit COMPUTATION_CODE_COMMIT_FROM_EVIDENCE_INDEX \
  --output /tmp/h50-all-primes.json
python3 "$CLAIM/evidence/check_admissibility.py" merge \
  --input "$CLAIM/evidence/h50-tuple.json" \
  --code-commit COMPUTATION_CODE_COMMIT_FROM_EVIDENCE_INDEX \
  --shards /tmp/h50-all-primes.json \
  --output /tmp/h50-merged.json
shasum -a 256 "$CLAIM/evidence/h50-tuple.json" /tmp/h50-all-primes.json /tmp/h50-merged.json
```

## Expected observations

The self-test prints `self-test: PASS`. The merged JSON reports 50 distinct elements, diameter 246, the 15 checked primes, `finite_check_passed: true`, `admissible: true`, and `error_bound: zero; exact integer arithmetic`. Exact author artifact hashes are recorded in `evidence/index.json`; a one-shard clean reproduction may have a different shard hash from the three-shard author run while retaining the same merged residue records.

## Failure interpretation

Any complete residue set for a required prime, tuple mismatch against the cited source, or acceptance of missing, overlapping, altered, or cross-commit shards refutes the stated computation or merge contract. An unavailable Python executable, filesystem permission error, or running a different commit is an environment mismatch and does not by itself refute the claim.
