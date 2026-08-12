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
- Do not allow administrators or Agents to bypass the candidate-proof firewall casually.

## Labels

Create compact label families rather than a label per topic:

- `track:rh`, `track:prime-correlations`, `track:infrastructure`
- `role:formalizer`, `role:falsifier`, `role:verifier`, `role:reproducer`, `role:auditor`
- `state:proposed`, `state:blocked`, `state:refuted`, `state:frontier-advanced`

## Size and artifact practice

Treat budget output as advisory. Enable releases or an external durable artifact store only when large irreducible evidence appears. Do not create a repository archive of obsolete code; remove it after a verified fix and keep only a compact lesson.

