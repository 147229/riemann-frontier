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

Independence has two dimensions and they fail differently.

**Information-path independence** is a gate. Two runs are not independent if the second
received the first run's hidden reasoning, mutable worktree, or unpublished expected
output. Reviewers may receive the public claim, declared evidence, and precise
reproduction instructions. A review that fails this gate is not a review.

**Model-lineage independence** is reported, never gated. Two runs on the same model
family share training data, tokenizer, and failure modes, so agreement between them is
weaker evidence than the role names suggest. The precedent is already in this
repository: Arb's zero counting descends algorithmically from Arias de Reyna's mpmath
implementation, so checking one against the other is self-confirmation rather than
independent measurement. The same argument applies one level up, to the agents.

It is a report and not a gate for two reasons. Same-lineage review is still real work
and often the only review available. And a hard requirement would produce false
declarations rather than diverse reviewers.

What must not happen is that a same-lineage review is silently counted as if it were
fully independent. So a review whose `independence` block declares
`reviewer_model_lineage` overlapping the author's `model_lineage` must also carry
`shared_lineage_note` saying what that leaves unchecked, and a declared
`model_lineage_disjoint` that contradicts the two declared lineages is an error.
Undeclared lineage on either side is a warning: the review still counts, and its
independence is recorded as established for the information path only.

Each `agent_run.json` records:

- actor and runtime;
- role;
- model lineage, as `provider/model` entries;
- base commit;
- context inputs;
- tools and network access;
- whether author reasoning was shared;
- output commit or artifact hash.

Neither dimension is sufficient. A different model reading the author's scratch
reasoning is not independent, and a same-model run in a clean environment from the
published package is independent along the axis that usually matters more.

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
