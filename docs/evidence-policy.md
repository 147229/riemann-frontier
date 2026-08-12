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
- “independent” requires the information-path declaration.

