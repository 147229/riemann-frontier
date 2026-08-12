# Bounded-growth storage policy

The research graph may grow; the default checkout must remain small enough for agents and humans to inspect quickly.

## Advisory repository budgets

- Suggested maximum ordinary tracked file: **1 MiB**.
- Suggested tracked repository payload review point: **32 MiB**.
- Suggested claim package payload: **256 KiB**, excluding tiny pointer manifests.
- Suggested review artifact size: **128 KiB**.
- No committed dependency trees, virtual environments, model transcripts, caches, raw search dumps, generated site bundles, or repeated source PDFs.

These are warnings, not mathematical gates. A justified artifact may exceed them after the PR explains why an external pointer or a smaller representation would damage reproducibility. The validator reports budget pressure but does not reject a mathematically useful contribution solely for size.

## Large evidence

Large logs, interval certificates, datasets, and binaries live outside Git in durable public storage. The claim commits a compact artifact pointer containing:

- immutable URL or content-addressed identifier;
- SHA-256 and byte size;
- media type and license;
- producer command and exact code SHA;
- a small verification sample or summary;
- at least one mirror when the artifact is necessary for promotion.

Git LFS is not the default: it keeps pointer files small but can still impose unbounded storage and retrieval costs. Use it only after a policy decision.

## Deduplication

- Search node IDs, normalized titles, Issues, PRs, and source registry before adding anything.
- One source is registered once and referenced by ID.
- A refinement uses `extends`, `narrows`, or `supersedes`; it does not copy the prior claim package.
- Reviews reference claim paths and hashes; they do not duplicate evidence.
- Generated graph reports are produced on demand and not committed.

## Delete broken code; preserve the lesson

Once a replacement is verified, remove the buggy, abandoned, or duplicate implementation from the active tree. Do not keep `old/`, `backup/`, `v2-final/`, or commented-out copies “for safety”; Git history already preserves them. Add a compact note under `lessons/` containing the failure mechanism, symptoms, evidence, fix principle, and regression check. Archive the transferable experience, not the broken code.

Research claims, counterexamples, decisions, and irreducible evidence are not “bug code” and remain part of the scientific record. Large evidence can move to immutable external storage with hashes; obsolete implementations should not be packaged into in-repository archives.

## Working-copy discipline

- Use blobless partial clone and sparse checkout for large historical work.
- Fetch a selected external artifact only when needed.
- One worktree per active claim; remove clean, merged worktrees through Git.
- Never classify or delete worktrees by directory name alone.

## Periodic budget audit

Run `python3 scripts/budget_report.py`. A maintainer audit is suggested near 75% of a budget. The response should first be deduplication, removal of obsolete code, and externalization of large evidence—not automatic rejection or an automatic budget increase.
