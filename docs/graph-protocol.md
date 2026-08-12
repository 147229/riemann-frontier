# Graph protocol

## The research graph

`frontier/graph.json` is the canonical machine-readable map. It contains typed nodes and directed edges.

### Node types

- `root-goal`
- `question`
- `known-result`
- `candidate-claim`
- `lemma`
- `method`
- `obstruction`
- `experiment`
- `computation`
- `counterexample`
- `source`
- `decision`

### Edge types

- `decomposes-into`
- `depends-on`
- `supports`
- `extends`
- `narrows`
- `verifies-finite-range`
- `reproduces`
- `contradicts`
- `refutes`
- `blocked-by`
- `conditional-on`
- `equivalent-to`
- `adjacent-to`
- `distinguishes-from`
- `supersedes`

Edges carry evidence references and must not imply more than their type says. In particular, `adjacent-to` is not `depends-on`, and `verifies-finite-range` is not `proves`.

## Supervisory graph roles

The workflow separates six functions inspired by supervisory Graph Engineering:

| Function | Role | Power |
|---|---|---|
| Produce | explorer/formalizer | execution |
| Check | verifier | measurement |
| Attack | falsifier | veto evidence |
| Re-run | reproducer | independent measurement |
| Inspect the inspectors | auditor | audit |
| Change rules/promote frontier | steward | rule change |

The synthesizer connects accepted artifacts but cannot promote them.

## Independence

Independence is a property of the information path, not just model names. Two runs are not independent if the second received the first run's hidden reasoning, mutable worktree, or unpublished expected output. Reviewers may receive the public claim, declared evidence, and precise reproduction instructions.

Each `agent_run.json` records:

- actor and runtime;
- role;
- base commit;
- context inputs;
- tools and network access;
- whether author reasoning was shared;
- output commit or artifact hash.

## Lifecycle

1. A question or obstruction exists in the graph.
2. An explorer opens an Issue and creates a scaffold claim.
3. A formalizer makes the statement falsifiable.
4. A falsifier and verifier work independently.
5. A reproducer reruns computational or mechanically checkable evidence.
6. An auditor checks independence, provenance, scope, and status language.
7. A steward records a decision referencing exact artifacts.
8. The graph gains new edges; the original history remains visible.

Blocked or refuted claims are not deleted. They become reusable boundary nodes.

## Conflict and arbitration

Conflicting claims coexist until a decision has enough evidence. Do not overwrite one with the other. Add `contradicts` edges and separate review artifacts. A decision records the scope resolved, unresolved residue, exact heads reviewed, and the authority used.

## Four-power separation

1. **Execution:** research agents create claims and experiments.
2. **Measurement:** verifier/reproducer agents assess them.
3. **Veto:** falsifiers and auditors can block promotion.
4. **Rule change:** stewards change schemas, transitions, or the root goal.

No PR may combine a research claim with a relaxation of its own gate.
