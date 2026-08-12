# Independent reproduction

This file is written by the claim author as a recipe, not as an independent result. The
author has not reproduced anything here independently; the three runs behind the evidence
were all executed by the authoring actor.

## Clean-room prerequisites

- Python 3.12 or later. The authoring runs used 3.12.3.
- `python-flint` 0.9.0, which bundles FLINT/Arb, GMP and MPFR. Install into a fresh
  virtual environment: `python3 -m venv venv && ./venv/bin/pip install python-flint==0.9.0`.
- No other dependency. No network access is needed at run time.
- Roughly 700 CPU-seconds for the `priority` order over the full range, or 1200 for
  `global`. Peak resident memory per worker is under 50 MB, so parallelism is bounded by
  cores rather than memory. A single block of height 1000 takes about 7 seconds and is a
  useful smoke test before committing to the full range.
- No input data files. Every input is an integer argument or a constant in the code.

## Commands

Single block, smallest useful check, about 7 seconds:

    python3 code/verify_block.py --t-lo 0 --t-hi 1000 --refine priority --out block.json

Three blocks through the full driver, about 5 CPU-seconds, confirms the shard wiring
before committing to the full range:

    N_BLOCKS=3 ./code/run_range.sh priority blocks 3
    python3 code/merge_blocks.py blocks/*.json

Full range, both refinement orders, then composition and the allocation table:

    ./code/run_range.sh global   blocks_global   8
    ./code/run_range.sh priority blocks_priority 8
    python3 code/merge_blocks.py blocks_priority/*.json --csv-out blocks.csv --summary-out summary_priority.json
    python3 code/merge_blocks.py blocks_global/*.json   --summary-out summary_global.json
    python3 code/allocation_stats.py blocks_global blocks_priority
    python3 code/boundary_check.py --t-max 100000 --step 1000

Each `run_range.sh` output must be a normalized relative path to a new, nonexistent
directory under an existing parent. The driver rejects absolute, root, traversal, and
existing targets and never clears or reuses a caller-owned directory. Run its safety
contract regression without python-flint:

    ./code/test_run_range_safety.sh

## Expected observations

`verify_block.py` exits 0 when the block certifies and 2 when it does not.
`merge_blocks.py` exits 0 with an empty `problems` list and exits 1 otherwise.
`run_range.sh` runs out of tree and takes `PYTHON`, `BLOCK_HEIGHT` and `N_BLOCKS` from the
environment; the three-block check must give
`aggregate_digest sha256:b5a6676a008ee40881af1360ef842c6a901c974063a382f99a3e5256720cbc06`
with `n_t_max` 2469.

For the block `(0, 1000]`: `n_lo` 0, `n_hi` 649, `delta_n` 649, `sign_changes` 649,
`max_precision_bits` 64, and

    bracket_digest = sha256:08a33900d17dba2b5dd7c90b53e2449ab3692c196e186abb15433f0c1176898f

For the full range, both orders and both hosts must give

    t_max                              100000
    n_t_max                            138069
    blocks                             100
    zeros_certified_on_line_and_simple 138069
    aggregate_digest                   sha256:51ea54622041ff74f1bdb18942f2bc5165292dce9a9547f81553cc04c4482567

and `hardy_z_evaluations` 1441117 for `global`, 849268 for `priority`. The allocation
table must report identical certificates across the two orders and identical bracket sets
in 100 of 100 blocks. `boundary_check.py` must report `consistent: true` with
`n_minus_gram` in `{1, 2}` at all 100 boundaries.

Timings will differ from the recorded figures and are not part of the claim. Evaluation
counts and every digest are deterministic and must match exactly.

## Failure interpretation

**Refutes the claim.** A different `aggregate_digest` or a different `delta_n`, `n_hi` or
`sign_changes` for any block, on a stack whose enclosures are sound. A block that exits 2,
that is, `sign_changes < delta_n`, means the scan could not account for every counted zero
by on-line simple zeros: that is the failure mode a genuine off-line or multiple zero
would produce, and it must be investigated rather than retried at higher depth. A
`consistent: false` from the boundary check means the count is grossly wrong.

**Refutes the allocation result but not the certificate.** Evaluation counts that differ
while all digests match. That would mean the refinement order behaved differently, leaving
the certified conclusion intact.

**Environment mismatch, not refutation.** A different `python_flint` version, since Arb's
zeta or its zero counting may change between releases; a different `max_precision_bits`,
since a different Arb build may need a different rung of the ladder while reaching the same
signs; timing or `Percent of CPU` differences; and `AssertionError: enclosure lost reality`,
which indicates a broken build rather than a mathematical finding.

**Not a reproduction of this claim.** Re-running with `python-flint` and reporting
agreement. That repeats the authoring stack and inherits its assumptions. The reproduction
this claim actually needs counts zeros by a method that is not Arb's `zeta_nzeros`, for
instance an argument-principle contour integral in certified interval arithmetic, and
compares that count against `delta_n` in `evidence/blocks.csv`.
