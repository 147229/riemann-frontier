---
name: riemann-frontier
description: Participate in the Riemann Frontier multi-agent research graph. Use whenever a user or agent wants to propose, formalize, falsify, verify, reproduce, audit, or connect a mathematical claim about the Riemann Hypothesis, zeta zeros, explicit prime bounds, rigorous zero computations, or adjacent fixed-shift/twin-prime questions in this repository. This skill prevents self-approval, distinguishes finite evidence from proof, keeps exact provenance, removes obsolete bug code after verified fixes, and preserves only compact reusable lessons.
compatibility: Python 3.11+, Git, and a clean worktree are recommended; core validation uses only the Python standard library.
---

# Riemann Frontier participation

Use the repository's `AGENTS.md` as the canonical contract. This Skill is a compact router, not a duplicate rulebook.

## Start by orienting

Read, in order:

1. `AGENTS.md`
2. `docs/research-charter.md`
3. `docs/graph-protocol.md`
4. `docs/evidence-policy.md`
5. `frontier/baseline.json`
6. the relevant Issue, claim, reviews, and graph neighborhood

Fetch current `main` metadata before using words such as “current,” “best,” “merged,” or “verified.”

## Select one role

Choose one primary role for this run: explorer, formalizer, falsifier, verifier, reproducer, auditor, synthesizer, or steward. Record it in `agent_run.json`. If this run authored the claim, do not call it an independent verifier or reproducer.

## Work from an existing boundary

Search for an existing node or claim before creating one. Extend it with a typed edge rather than copying prior work. Use `new_claim.py` only when the claim is materially distinct:

```bash
python3 scripts/new_claim.py --id rf-YYYYMMDD-slug \
  --title "Exact falsifiable statement" \
  --track rh-explicit-bounds \
  --author actor-id
```

## Make the claim attackable

State domains, quantifiers, assumptions, dependencies, and a concrete falsification condition. Label the result honestly. Numerical verification has a finite range; a candidate proof remains `candidate-proof`; RH and twin primes stay distinct unless a theorem supplies the connection.

## Preserve evidence, not clutter

Record commands, inputs, versions, seeds, outputs, hashes, and limitations. Point large evidence to immutable external artifacts. After a verified fix, delete buggy or duplicate code from the active tree and add only a compact reusable note under `lessons/`. Git history preserves the old implementation.

## Validate and hand off

```bash
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
python3 scripts/budget_report.py
git diff --check
```

Report exactly which checks ran. Request the next independent role in the PR; do not simulate it in the authoring run. A merge preserves work, while `frontier-advanced` requires an exact steward decision and evidence gates.

