Run the Riemann Frontier repository checks and audit the result without modifying mathematical claims:

1. Read `AGENTS.md` and act as `auditor`.
2. Run `python3 scripts/validate_repo.py --strict`.
3. Run `python3 -m unittest discover -s tests -v`.
4. Run `python3 scripts/graph_report.py` and `python3 scripts/budget_report.py`.
5. Run `git diff --check`.
6. Report failures, misleading status language, independence violations, evidence gaps, stale/duplicate code, and bloat risks in priority order.

