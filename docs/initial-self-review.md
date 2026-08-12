# Initial self-review — 2026-08-12

Scope: repository architecture before first publication. This is an engineering audit, not a mathematical peer review.

## Findings corrected

1. The prime-counting error formulation was initially connected to RH with a generic dependency edge. It is now an explicit `equivalent-to` edge.
2. The initial graph attached the parity barrier to the conditional result `H_1 <= 6`. The obstruction actually applies to the route from existing sieve machinery toward gap 2, so the `blocked-by` edge now starts at the twin-prime question.
3. Review independence originally relied too heavily on a free-form run ID. Reviews now require actor, runtime, base commit, context inputs, clean-checkout declaration, and hidden-reasoning disclosure.
4. Repository size limits were initially written as hard gates. They are now advisory warnings. Necessary mathematical evidence can exceed them with explanation.
5. The maintenance policy now says to delete verified-obsolete bug and duplicate code, rely on Git history for recovery, and retain only compact transferable lessons. Irreducible scientific evidence remains protected.
6. The validator now resolves graph evidence references, checks source URL deduplication, validates core claim/run/review fields, and prevents mismatched candidate-proof labels.

## Checks run

- `python3 scripts/validate_repo.py --strict` — pass, 0 errors and 0 warnings.
- `python3 -m unittest discover -s tests -v` — 11 tests passed.
- `PYTHONPYCACHEPREFIX=/tmp/riemann-frontier-pycache python3 -m compileall -q scripts tests` — pass.
- `python3 scripts/graph_report.py` — 12 connected nodes, 12 typed edges, 0 isolated nodes.
- `python3 scripts/budget_report.py` — about 100 KiB, below advisory thresholds.
- Ruby YAML parsing for both workflow files — pass.
- `git diff --check` — pass.

The first unprefixed `compileall` attempt could not write to the macOS system cache path under the sandbox. It was rerun with a temporary `PYTHONPYCACHEPREFIX` and passed; this was an environment permission issue, not a Python syntax failure.

## Residual limits before public acceptance

- Local validation is not evidence that GitHub Actions passes remotely.
- Branch protection, CODEOWNER enforcement, labels, and vulnerability reporting require live GitHub settings after repository creation.
- The dated mathematical baseline must be refreshed before any future “current best” claim.
- No repository protocol can replace qualified human mathematical peer review.
- Claude CLI external audit is pending explicit permission to send the local repository contents to the Claude service.

