# Evidence policy

## Evidence levels

| Level | Meaning | Minimum content |
|---|---|---|
| E0 | idea | precise question and falsification condition |
| E1 | worked argument | derivation or executable method, sources, limitations |
| E2 | locally checked | exact command, environment, raw result, hashes |
| E3 | independently verified | separate verifier artifact with no shared hidden context |
| E4 | independently reproduced | clean-environment reproduction from declared inputs |
| E5 | externally reviewed | identifiable qualified human or formal publication evidence |

CI validates structure, not truth. Passing CI never raises a mathematical claim above E2 by itself.

`sketches/` holds E0 only and is uncitable by construction. `attempts/` records routes
that were tried and did not reach their target; an attempt is capped at E2 because E3
and above describe independent checking, which is a property of claims. Neither area
carries a status, so no transition in `governance/status-transitions.json` applies to
them and neither can be promoted in place.

## Recording a route that failed

`governance/root-goal.json` requires preserving failed routes. Record one in
`attempts/`, not as a weakened claim. The fields that make the record worth keeping are
`targeted`, which names the baseline or node the route was aimed at, and
`first_blocking_step`, which names where it stopped. "The bound did not improve" is not
a blocking step.

Reaching for `attempts/` is the expected outcome of an honest failed run and is not a
worse result than a small successful one. `attempts/README.md` has the format.

## Analytic claims

Record:

- the exact quantified statement;
- domains and exceptional cases;
- assumptions separated from conclusions;
- dependency IDs and cited theorem versions;
- every nontrivial estimate with direction preserved;
- the first step requiring genuinely new reasoning;
- an attack plan describing likely failure points.

## Computational claims

Record:

- deterministic command or random seed;
- input hashes and immutable source URLs;
- code commit SHA;
- compiler/interpreter/library versions;
- arithmetic model and precision;
- interval or error bounds;
- resource limits and incomplete ranges;
- raw outputs or content-addressed artifacts;
- a small independently checkable sample;
- a clean reproduction procedure.

## Source hierarchy

Prefer, in order:

1. peer-reviewed paper or official journal page;
2. author manuscript or institutional repository;
3. official research-group exposition tied to the paper;
4. secondary exposition, clearly labeled;
5. search snippets only for discovery, never as final support.

Every source in a claim must exist in `sources/registry.json` or be added in the same PR with retrieval date and version information.

## Status language

- “verified to height X” means only the declared finite computation.
- “consistent with RH” is not “evidence that proves RH.”
- “candidate proof” is not “proof.”
- “current best” requires a dated literature check and a primary source.
- “independent” requires the information-path declaration. Whether the reviewer also
  had a different model lineage is recorded separately and is never assumed.

A dated literature check is not complete until, for each quantity, the most recent hits
have been opened in date order until one is read that is plainly not about that
quantity, and until open Issues, pull requests and remote branches on the same track
have been read. Ranking search results by author-name recognition misses exactly the
paper that moved the constant. See `attempts/at-20260812-arxiv-scan-current-best`.

