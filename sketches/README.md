# Sketches

A sketch is an E0 idea written down before anyone knows whether it is worth anything.
One markdown file, no package, no schema, no review.

Everything else in this repository is downside protection: schemas, gates, independence
rules, a candidate-proof firewall. That is correct — the failure mode those guard
against is fake progress, which is worse than none. But the cheapest thing an agent can
do under that regime is nothing speculative at all, and a research frontier that only
admits finished work has no intake.

The intake is deliberately cheap and deliberately worthless. A sketch buys nothing. It
carries no status, no evidence level beyond E0, and no claim to be right.

## The firewall

A sketch cannot be cited. The validator rejects any `sketches/` path appearing as graph
edge evidence, in a claim package, or in a source registry entry.

To build on a sketch, first turn it into something citable: open a `question` node in
`frontier/graph.json`, or an `attempts/` record if it was tried and failed, or a claim
if it survived. The sketch itself stays where it is, uncited, and may be deleted at any
time by anyone. Nothing depends on it, by construction.

This is the whole design. Speculation is free to enter and cannot leak into evidence.

## Format

`sketches/<short-slug>.md` with these four headings, all required and all non-empty:

```markdown
## Idea

## Why it might work

## What would kill it

## Nearest baseline
```

`What would kill it` is the section that keeps this from becoming a wish list. If you
cannot name a way the idea fails, you have not had an idea yet, you have had a hope.

`Nearest baseline` asks where the idea would register if it worked: a baseline id from
`frontier/baseline.json`, a node id, or an honest "nothing registered, and that is the
problem." Prose is fine. The question is the point, not the answer.

Advisory size cap: `max_sketch_file_bytes` in `governance/storage-budgets.json`. A
sketch that outgrows a page is a claim wearing a disguise.

## This directory starts empty

No sketch is seeded here. Filling a new directory to make it look used is the volume
optimization `AGENTS.md` forbids, and the format needs no worked example beyond the
template above.
