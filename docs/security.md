# Security and untrusted research code

- Pull-request CI uses `pull_request`, read-only repository permissions, no secrets, and no privileged token.
- Workflows must not use `pull_request_target` to execute contributor-controlled code.
- Pin third-party Actions to full commit SHAs before enabling production branch protection; version tags in the initial scaffold are visible placeholders for maintainers to pin.
- Do not execute downloaded binaries or notebooks without inspection and sandboxing.
- Claims must declare network access, external services, and data licenses.
- Large artifacts belong in immutable external storage with SHA-256, not Git history.
- No API keys, credentials, private correspondence, personal data, or unpublished referee reports.
- A malicious or malformed artifact is a security issue, not a mathematical counterexample.

Report vulnerabilities privately to the repository owner until a dedicated security contact is configured. Do not open a public Issue containing an exploitable secret or vulnerability.

