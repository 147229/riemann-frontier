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

### Declared leverage

A `question` or `obstruction` node may carry an optional `if_resolved` block:

```json
"if_resolved": {
  "actionable": true,
  "unlocks": ["<node-id>", "..."],
  "moves_baseline": ["<baseline-id>", "..."],
  "note": "what movement would actually mean, and what it would not mean"
}
```

`scripts/graph_report.py` uses it to print an open frontier queue ordered by
`len(unlocks) + len(moves_baseline)`. This exists so the graph is a work queue and
not only a record: without it, an agent arriving at the repository has to read every
node to find out where effort would register at all.

Three rules keep the queue honest.

- Leverage is **declared, not inferred**. The number is whatever an author wrote
  down, so it is an argument that can be disputed, not a measurement.
- The validator checks that every named node and baseline **exists**. A queue that
  can be inflated with names resolving to nothing is worse than no queue.
- A node with no `if_resolved` is reported as **unscored**, never as low-leverage.
  Unscored means nobody has argued about its value yet.

Set `actionable: false` on a node that is a goal rather than a task, such as RH
itself, so the ranking returns its decompositions instead of returning the goal.
The `note` is required: a leverage claim without a statement of what movement would
and would not mean is the exact overreach the charter forbids.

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
