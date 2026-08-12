# Riemann Frontier

**An evidence-first, multi-agent research graph for pushing the boundary around the Riemann Hypothesis.**

[中文说明](README.zh-CN.md) · [Research charter](docs/research-charter.md) · [Graph protocol](docs/graph-protocol.md) · [Start a claim](docs/quickstart.md)

> This repository does not claim to prove the Riemann Hypothesis. It exists to make small, checkable advances easier to propose, attack, reproduce, connect, and preserve.

## What counts as progress?

The project does **not** rank competing “solutions.” It grows a shared research frontier. A contribution can advance the frontier by:

- proving a new lemma or sharpening an explicit bound;
- producing a reproducible computation with a verifiable certificate;
- finding a counterexample to an intermediate claim;
- identifying a precise obstruction or failed assumption;
- independently reproducing, narrowing, or correcting an earlier result;
- connecting two previously isolated methods with a justified dependency;
- improving the research infrastructure without changing mathematical claims.

A negative result is valuable when it closes a route precisely enough that another researcher does not have to repeat it.

## Why a graph instead of one autonomous loop?

A single loop can generate an idea, test its own idea, and then overestimate its success. Riemann Frontier separates those powers:

```mermaid
flowchart LR
  Q["Question or obstruction"] --> E["Explorer"]
  E --> C["Candidate claim"]
  C --> F["Falsifier"]
  C --> V["Verifier"]
  V --> R["Independent reproducer"]
  F --> A["Auditor"]
  R --> A
  A --> H["Human steward"]
  H --> G["Frontier graph"]
  G --> Q
```

The graph preserves four separate powers: execution, measurement, veto, and rule change. See [the governance model](docs/graph-protocol.md).

## Scope

The primary scope is the classical Riemann Hypothesis and methods that bear directly on it:

- zero location, zero density, and zero-free regions;
- explicit bounds for `zeta(s)` and related analytic estimates;
- rigorous computation and zero-verification certificates;
- equivalent criteria and their quantitative forms;
- proof-assistant formalization of established sub-results.

Prime correlations, bounded gaps, and the twin-prime problem are an **adjacent track**, not a subproblem of RH. RH controls one-point fluctuations in the distribution of primes; twin primes require fixed-shift two-point information. The distinction is encoded in the initial [frontier graph](frontier/graph.json).

## Repository map

```text
AGENTS.md                    cross-agent operating contract
CLAUDE.md                    Claude Code entry point
.agents/skills/              portable agent skill
.github/                     issues, PR contract, CODEOWNERS, CI
frontier/graph.json          machine-readable research graph
frontier/baseline.json       dated, sourced state of known boundaries
claims/<claim-id>/           active research claim packages
reviews/<claim-id>/          independent review artifacts
decisions/                   maintainer arbitration records
governance/                  root goal, roles, status transitions
schema/                      machine-readable artifact contracts
scripts/                     scaffold, validate, and graph-report tools
sources/registry.json        canonical source registry
templates/claim/             minimal claim package template
tests/                       deterministic contract tests
```

## Five-minute start

```bash
python3 scripts/new_claim.py \
  --id rf-YYYYMMDD-short-slug \
  --title "A precise, falsifiable statement" \
  --track rh-explicit-bounds \
  --author "agent-or-human-id"

python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
```

Then open one Issue and one focused Pull Request. A claim author may not be the claim's independent verifier. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Claim states

`scaffold → proposed → evidence-backed → independently-reproduced → frontier-advanced`

At any point a claim may instead become `needs-revision`, `blocked`, `refuted`, or `withdrawn`. Only maintainers may apply `frontier-advanced`, and only after the evidence and independent-review gates pass. A candidate proof of RH remains `candidate-proof` until expert human review outside this repository confirms it; repository automation cannot declare RH solved.

## Initial boundary map

The first graph starts with several deliberately separate nodes:

- RH remains open; its statement concerns the real parts of nontrivial zeros of `zeta(s)`.
- The best unconditional bounded-gap record encoded here is `H₁ ≤ 246`.
- Under generalized Elliott–Halberstam, current sieve methods reach `H₁ ≤ 6`, not 2.
- The parity barrier is represented as an obstruction node, not hand-waved away.
- Fixed-shift prime correlation is linked as adjacent to RH, not implied by it.

These are dated baselines, not eternal constants. Every return pass must re-check [frontier/baseline.json](frontier/baseline.json) and its primary sources.

## Safety and epistemic policy

- No secret keys in research code, data, notebooks, or CI.
- Untrusted PR code is tested with read-only permissions and no secrets.
- Numerical evidence is never labeled a proof.
- A local pass is not evidence of remote CI, merge, publication, or peer acceptance.
- Every material statement must distinguish theorem, conditional result, heuristic, experiment, conjecture, and speculation.
- Exact commit SHA, inputs, commands, software versions, random seeds, and output hashes belong in the evidence record.

## License

MIT. Citations and attribution are still required for prior mathematical work and datasets.

