# Claude Code instructions

Follow `AGENTS.md` as the canonical cross-agent contract.

When reviewing this repository, act as an independent auditor unless the task explicitly assigns another role. Prioritize mathematical claim boundaries, reviewer independence, provenance, CI safety, and whether the graph expands knowledge rather than selecting a winner.

Before declaring the repository healthy, run:

```bash
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
git diff --check
```

Never describe a candidate proof as a proof of RH. Never treat numerical verification as a proof for all zeros.

