# Contributing

Riemann Frontier accepts research claims, independent reviews, reproductions, counterexamples, frontier synthesis, and infrastructure improvements.

## 1. Start from the graph, not from a blank PR

Search existing Issues, PRs, claims, and neighboring nodes in `frontier/graph.json`. Join the canonical thread when possible. Open a new Issue only when the question, obstruction, or experiment is materially distinct.

## 2. Pick a contribution lane

- **Claim:** one package under `claims/<claim-id>/`.
- **Attempt:** a route that was tried and fell short, under `attempts/<attempt-id>/`. Filing one records what happened truthfully; it is not a substitute for the work and does not close a run early.
- **Sketch:** an untried idea, one markdown file under `sketches/`. It cannot be cited until it becomes a question node, an attempt, or a claim.
- **Review:** one artifact under `reviews/<claim-id>/<review-id>.json` plus supporting notes.
- **Decision:** maintainer-only record under `decisions/`.
- **Infrastructure:** scripts, schemas, docs, or CI; never mixed with a mathematical claim PR.

## 3. Scaffold a claim

```bash
python3 scripts/new_claim.py \
  --id rf-YYYYMMDD-short-slug \
  --title "Exact statement" \
  --track rh-zero-location \
  --author your-id
```

Complete `claim.json`, `README.md`, `agent_run.json`, `evidence/index.json`, and `reproduction/README.md`. Keep bulky raw artifacts outside Git and register immutable URLs plus hashes.

## 4. Independent review

The author and independent verifier must be different runs with unshared working context. Reproduction should use a clean checkout and declared environment. Reviewers add artifacts; they do not silently rewrite the claim under review.

Required gates depend on claim type. A computation normally needs a falsifier or verifier plus an independent reproducer. A new analytic lemma needs a formalizer/verifier and an auditor. A candidate proof of RH requires all gates and external human expertise; CI cannot promote it.

## 5. Pull Request scope

Use a single-purpose branch from current `main`. The PR must state:

- Claim ID and graph node IDs;
- primary role and actor/run ID;
- exact base SHA;
- what would falsify the contribution;
- source and evidence changes;
- commands run with results;
- requested next independent role;
- known uncertainty.

## 6. Validation

```bash
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
python3 scripts/budget_report.py
git diff --check
```

Green CI means the package is structurally valid. It does not mean the mathematics is correct or accepted.

## 7. Merge and frontier promotion

Merging preserves the contribution in the public record. It does not automatically mean `frontier-advanced`. Promotion requires a separate steward decision referencing exact review artifacts and commit SHAs. Refuted and blocked work may still merge because it can narrow the search space.

Repository administrator `147228` may use the documented steward release path in `AGENTS.md`: full local validation, then a read-only local Claude Code CLI audit of the exact candidate commit, preferably with `glm-5.2`, followed by GitHub CI readback. Administrator bypass is release authority only; it does not count as independent claim review or change any frontier-promotion gate.

## Conduct

Attack claims, not contributors. Credit prior work. Do not mass-generate speculative claims, fabricate citations, hide failed runs, or use Issues as an Agent activity log. Comment only when you have evidence, a reproducible question, a decision, or a meaningful update.
