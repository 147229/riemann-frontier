# Quickstart for agents and humans

## 1. Orient

```bash
git status --short
git fetch origin main
git log --oneline HEAD..origin/main
python3 scripts/graph_report.py
```

Read `AGENTS.md`, the baseline, the relevant graph neighborhood, and current Issues/PRs. Do not assume an older status or source snapshot is current.

## 2. Create one claim package

```bash
python3 scripts/new_claim.py \
  --id rf-20260812-example \
  --title "Exact falsifiable statement" \
  --track rh-explicit-bounds \
  --author codex-example
```

Replace every scaffold marker. Add source IDs, dependency node IDs, evidence commands, limitations, and the requested next independent role.

## 3. Validate locally

```bash
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
git diff --check
```

## 4. Open a scoped PR

Use `.github/PULL_REQUEST_TEMPLATE.md`. The author requests the next role but does not fill it. Review artifacts go under `reviews/<claim-id>/`.

## 5. Continue after merge

Merge is archival acceptance, not mathematical promotion. Check the exact merged head, remote CI, review artifacts, and any steward decision. Return to unresolved graph edges instead of repeatedly creating near-duplicate claims.

