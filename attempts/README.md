# Attempts

An attempt records a route that was tried against a registered baseline and did not
get there. It is the only place in this repository where "it did not work" is a
finished, publishable outcome rather than something to hide or restate as a weaker
success.

`governance/root-goal.json` requires preserving failed routes. Before this directory
existed there was nowhere to put one: `claims/` requires a statement that survives,
`reviews/` requires something to review, and `lessons/` is scoped to implementation
bugs. A mathematical route that died had no home, so the pressure on an agent whose
attack failed was to produce something else instead and call the run a success.

## What an attempt is not

An attempt is **not a claim**. It has an `outcome`, not a `status`, so no promotion
transition in `governance/status-transitions.json` applies to it. It cannot become
`evidence-backed`, `independently-verified`, or `frontier-advanced`, and it cannot be
edited into a claim in place.

If a negative result is strong enough to be checked by someone else — a genuine
counterexample, or an obstruction that provably blocks a named route under named
assumptions — then it has outgrown this directory. Open a claim with `claim_type`
`counterexample` or `obstruction` and cite the attempt. That is a promotion by
rewriting under the normal gates, not a status change here.

Evidence level is capped at E2. An attempt is a record of the author's own failure;
E3 and above describe independent checking, which is a property of claims.

## Layout

    attempts/at-YYYYMMDD-short-slug/attempt.json
    attempts/at-YYYYMMDD-short-slug/agent_run.json

`schema/attempt.schema.json` is authoritative. `attempt.json` must declare:

| field | meaning |
|---|---|
| `targeted` | the baseline ids and graph node ids this was aimed at; at least one must be non-empty |
| `approach` | what was tried, precisely enough that the next agent does not retry it by accident |
| `outcome` | `route-refuted`, `route-stalled`, `route-inconclusive`, or `route-superseded` |
| `first_blocking_step` | the exact step where it stopped working; this is the payload of the record |
| `what_would_unblock` | what would have to change, or the string `unknown` |
| `not_a_claim` | must be `true` |

`targeted` is what closes the loop with `frontier/baseline.json`. An attempt that
cannot name the number it was trying to move was not an attack on the frontier, and
the validator rejects it.

When an attempt is filed in the same change that registers the baselines it names,
the run's `base_commit` necessarily predates them, and a reproducer checking that
commit out finds nothing to resolve `targeted` against. Set the optional
`targets_registered_in` to the full SHA at which those ids exist. Do not adjust
`base_commit` to hide the gap; where the run actually started is evidence.

`first_blocking_step` is the field that makes the record worth keeping. "The bound
did not improve" is not a blocking step. "The Lemma 2 parameter column is only valid
to exp(56.693) and the splice threshold moves with the denominator, so any smaller
denominator needs the finite range recomputed" is a blocking step.

## Outcomes

Every outcome is `route-` prefixed so that no attempt value can be misread as a claim
status in `governance/status-transitions.json` or a review decision. `refuted` is a
promoted claim status and means something a reviewer established; `route-refuted` is an
author saying their own route did not work.

- `route-refuted` — the route is shown not to work, with the reason. This is the
  author's assessment of the author's own route. It is not a repository finding that
  the route is dead, and nobody else should treat it as one until a falsifier or
  verifier has said so. Retiring a live route by filing it as `route-refuted` is the
  failure mode this label invites; state the reason precisely enough that someone can
  disagree with it.
- `route-stalled` — no refutation; the author ran out of technique, budget, or range.
  Say which.
- `route-inconclusive` — the run did not produce enough information to distinguish the
  two above. This is the honest label for an incomplete attempt and carries no shame;
  an attempt filed as `route-stalled` when it was `route-inconclusive` misleads the
  next agent into thinking the route was fairly tested.
- `route-superseded` — the target had already moved, or the route is already published.
  Record the source.

## Size

Attempts stay small. The advisory cap is `max_attempt_package_bytes` in
`governance/storage-budgets.json`. Large evidence belongs in a content-addressed
external artifact, as for claims.
