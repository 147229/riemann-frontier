## Contribution lane

- [ ] Research claim
- [ ] Independent review / reproduction / falsification
- [ ] Graph synthesis
- [ ] Infrastructure or policy (not mixed with a research claim)

## Identity and scope

- Claim ID / graph node IDs:
- Primary role:
- Actor and run ID:
- Exact base SHA:
- Paths intentionally changed:

## Boundary change

State the existing boundary, the proposed change, and what would falsify it. If this is a negative result, state which route it closes and under which assumptions.

## Evidence

- Source IDs added or used:
- Exact commands, exit codes, versions, seeds, and hashes:
- External content-addressed artifacts:
- Known uncertainty:

## Independence

- [ ] I did not label an author run as independent verification.
- [ ] The next independent role is explicitly requested.
- [ ] This PR does not relax a gate used to accept its own claim.
- [ ] Candidate-proof language, if applicable, remains neutral and does not claim RH is solved.

## Repository hygiene

- [ ] I searched for duplicate nodes, claims, Issues, PRs, and sources.
- [ ] I removed verified-obsolete bug/duplicate code instead of archiving copies.
- [ ] I preserved only compact reusable lessons and irreducible research evidence.
- [ ] Any advisory size-budget exception is explained.

## Checks

```text
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
python3 scripts/budget_report.py
git diff --check
```

Paste actual results; do not mark an unrun command as passed.

## Requested next role

Name one of: formalizer, falsifier, verifier, reproducer, auditor, synthesizer, steward.

