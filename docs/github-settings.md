# GitHub repository settings

After the initial public push, configure these settings in GitHub. Repository files cannot enforce them alone.

## General

- Visibility: public.
- Default branch: `main`.
- Enable Issues and private vulnerability reporting.
- Disable wiki unless it gains a distinct purpose; durable research belongs in versioned paths.
- Prefer squash merge for single-purpose claim and infrastructure PRs.
- Delete head branches after merge.

## Ruleset for `main`

- Require a Pull Request.
- Require at least one approving review; require CODEOWNER review for protected paths.
- Dismiss stale approvals when new commits are pushed.
- Require `deterministic-validation` to pass.
- Require conversation resolution.
- Block force pushes and deletions.
- Allow administrator bypass so repository steward `147228` can use the release path defined in `AGENTS.md`: full local validation, a read-only exact-commit Claude Code CLI audit (`glm-5.2` preferred), then GitHub CI readback.
- Do not grant administrator or bypass roles to research Agents. The bypass changes release mechanics only; it never bypasses the candidate-proof firewall, independent mathematical review, or frontier-promotion gates.

GitHub cannot enforce the local model-audit step. The steward records the reviewed SHA, configured model, verdict, and blocking findings in the task handoff or existing PR without committing full model transcripts. A failed post-push CI run requires an immediate fix-forward or revert; it must not be described as a successful release.

## Labels

Create compact label families rather than a label per topic:

- `track:rh`, `track:prime-correlations`, `track:infrastructure`
- `role:formalizer`, `role:falsifier`, `role:verifier`, `role:reproducer`, `role:auditor`
- `state:proposed`, `state:blocked`, `state:refuted`, `state:frontier-advanced`

## Size and artifact practice

Treat budget output as advisory. Enable releases or an external durable artifact store only when large irreducible evidence appears. Do not create a repository archive of obsolete code; remove it after a verified fix and keep only a compact lesson.
