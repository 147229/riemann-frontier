# Claude CLI cross-audit — 2026-08-12

Reviewed public commit: `a4a92c0a3f7677c8a13b030958c84bd39f3c5ebe`

The local `claude` CLI was configured through `open.bigmodel.cn`; the successful audit used the requested `glm-4.7` model flag. The CLI response self-reported `claude-fable-5`, which conflicts with the configured gateway, so this record attributes the review to the **configured Claude CLI gateway**, not to a verified Anthropic Claude model identity.

The audit was read-only. It did not complete the Python commands because its permission mode withheld execution; local and GitHub CI results are tracked separately.

## Accepted findings

1. `schema/claim.schema.json` allowed any string for status while governance declared a finite state set. Fixed by using the exact governance enum and adding a parity test.
2. Independent-review enforcement covered verifier and reproducer but not auditor. Fixed by adding auditor to the enforced independent roles and adding a test.
3. `RH-solved` was listed as an automation-forbidden promotion despite not being a valid state. Fixed by moving it to a separate `forbidden_declarations` field.

## Findings not applied

1. The audit called the Actions checkout pin shortened. It is exactly 40 hexadecimal characters; a regression assertion now makes that explicit.
2. The audit said the uncommitted scaffold marker could pass non-strict validation. CI already invokes `validate_repo.py --strict`; a workflow assertion now makes this explicit. Scaffolding must remain possible before its first commit.
3. The audit suggested enforcing storage limits. This conflicts with the project decision that budgets are advisory. The existing PR contract already requires an explanation for exceptions; scientifically necessary evidence must not be rejected solely for size.

## Verdict disposition

The audit's overall verdict was architecturally sound with minor changes. All substantiated medium findings were fixed; low findings were either clarified, tested, or rejected with reasons.

