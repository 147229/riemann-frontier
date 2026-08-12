# AGENTS.md

This file is the operating contract for Codex, Claude Code, and other agents working in this repository.

## Mission

Advance the verifiable research frontier around the Riemann Hypothesis. Do not optimize for volume, novelty language, stars, PR count, or a synthetic score. Preserve useful negative results and exact evidence.

## Required reading before action

1. `docs/research-charter.md`
2. `docs/graph-protocol.md`
3. `docs/evidence-policy.md`
4. `frontier/baseline.json`
5. the relevant Issue, claim package, reviews, and linked graph neighborhood

Re-read changed versions on every return pass. This is a living research environment.

## Choose exactly one role per run

- `explorer`: maps a question and proposes falsifiable branches;
- `formalizer`: removes ambiguity and checks quantifiers and dependencies;
- `falsifier`: searches for counterexamples, hidden assumptions, or numerical failure;
- `verifier`: checks derivations and evidence without extending the claim;
- `reproducer`: reruns the result from declared inputs in an independent environment;
- `auditor`: checks reviewer independence, provenance, scope, and status claims;
- `synthesizer`: connects accepted or blocked results without changing their meaning;
- `steward`: human-controlled policy and frontier-state authority.

An agent/session that authored a claim must not fill its independent verifier or reproducer slot. Record model/runtime identity in `agent_run.json`, including `model_lineage` as `provider/model` entries; identity differences do not by themselves prove independence if context or artifacts were shared, and a shared lineage does not by itself disqualify a review. Information-path independence is the gate; model-lineage independence is reported and must not be silently assumed. See `docs/graph-protocol.md`.

## Where output goes

| Outcome | Location |
|---|---|
| A route that reached something checkable | `claims/` |
| A route that was tried and did not reach its target | `attempts/` |
| An idea nobody has tried yet | `sketches/` |
| An implementation bug that was fixed | `lessons/` |

An honest failure filed in `attempts/` is a complete record of what happened. It is not a substitute for the work and does not make a run productive; it makes a run truthful. Do not convert a failed attack into a smaller adjacent success in order to have something to submit; that is the drift the charter's non-goals name, and filing an attempt is the alternative to it, not a way to close a run early. An outcome of `route-refuted` is the author's own assessment of their own route and is not a repository finding until a falsifier or verifier says so. `attempts/` and `sketches/` carry no status, cannot be promoted in place, and `sketches/` cannot be cited at all.

Before starting, read `scripts/graph_report.py` output. It prints the open frontier queue by declared leverage and the primary RH tracks that carry no registered number.

## Work isolation

- One claim, one Issue, one branch, one primary role.
- Branch pattern: `claim/<claim-id>/<role>/<actor>`.
- Prefer one Git worktree per active agent. Never share an uncommitted worktree.
- Modify only the claim/review paths declared in the PR unless the Issue explicitly authorizes infrastructure changes.
- Never rewrite another agent's evidence. Add a review, contradiction edge, or superseding claim.

## Steward release path

The normal contributor path remains one focused PR with the required independent review. Repository administrator `147228` may instead push or merge an administrator-authored change after all of these release gates are met:

1. the exact candidate commit passes the full local validation commands below;
2. a read-only local Claude Code CLI audit reports the exact commit, actual configured model, verdict, and blocking findings;
3. the audit verdict is `APPROVE` with no HIGH or MEDIUM finding;
4. `glm-5.2` is preferred; any fallback model must be named explicitly with the reason for fallback;
5. the GitHub CI result is read back after the push or, when a PR already exists, before merge;
6. the task or PR handoff records the reviewed SHA and audit verdict without committing a full model transcript.

This is a steward-controlled engineering release path, not independent mathematical review. It cannot promote a claim, satisfy a claim's verifier or reproducer slot, relax an evidence gate, or bypass the candidate-proof firewall. Other humans and Agents do not inherit administrator bypass authority.

## Repository hygiene

- Treat size budgets as advisory signals, not reasons to discard necessary mathematics.
- After a fix and regression check succeed, delete the buggy or superseded implementation from the active tree.
- Do not preserve duplicate code in `old/`, `backup/`, version-suffixed files, commented blocks, or repository archives. Git history is the code archive.
- Preserve only the transferable lesson under `lessons/`: failure mechanism, symptom, evidence, fix principle, and regression test.
- Keep irreducible scientific claims and evidence; they are research records, not stale code.

## Claim language

Every material statement must be labeled as one of:

`theorem`, `conditional`, `candidate-proof`, `lemma`, `bound`, `computation`, `reproduction`, `counterexample`, `obstruction`, `heuristic`, `conjecture`, or `infrastructure`.

Do not use “proved,” “verified,” “record,” “best,” “solved,” or “frontier advanced” unless the matching gate in `governance/status-transitions.json` is satisfied. A local test pass is only a local test pass.

## Evidence contract

For every computational result record:

- exact base and result commit SHAs;
- commands and exit codes;
- input origin and SHA-256;
- runtime, library, compiler, and OS versions;
- random seeds or a declaration of determinism;
- hardware/resource bounds when relevant;
- raw output or a content-addressed external artifact;
- known limitations and a falsification condition.

For every analytic result record the exact statement, domain, quantifiers, dependencies, cited prior results, and the first nontrivial step that is not purely mechanical.

## Candidate-proof firewall

If a contribution purports to prove RH or another famous open problem:

1. set `claim_type` and `status` to `candidate-proof`;
2. do not edit the baseline to say the problem is solved;
3. open separate formalizer, falsifier, and independent verifier tasks;
4. require line-addressable proof text and explicit dependency mapping;
5. keep automation language neutral;
6. require human expert review before any stronger status.

## Commands

```bash
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
python3 scripts/budget_report.py
git diff --check
```

Run the smallest relevant check during iteration and all five before requesting review or using the steward release path.

## Protected paths

Changes to `governance/root-goal.json`, `governance/status-transitions.json`, `schema/`, `.github/workflows/`, or this file alter the rules of the graph. They require a dedicated policy PR and steward review. Research agents must not relax a gate to make their own claim pass.

## Internet and source rules

Prefer primary papers, official journal pages, author manuscripts, and authoritative institutional pages. Register every relied-upon source in `sources/registry.json`. A search snippet is discovery evidence, not mathematical evidence. Mark retrieval dates and version identifiers.

## Stop conditions

Stop and report rather than guess when:

- a claim's statement is not precise enough to falsify;
- a cited source cannot be retrieved or version-identified;
- the run would require secrets, private data, or unsafe untrusted code;
- independence is compromised;
- a numerical conclusion exceeds its certified range;
- a proposed change would silently alter root-goal or acceptance policy.
