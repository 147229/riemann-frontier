# Research charter

## Root goal

Make rigorously checkable progress toward understanding or proving the classical Riemann Hypothesis, while preserving adjacent results that clarify what RH does and does not control.

The root goal is intentionally stable. Agents may propose subquestions and alternate paths, but may not silently replace “understanding or proving RH” with an easier proxy such as maximizing the number of claims, verified zeros, citations, or bounded-gap records.

## Frontier, not tournament

This repository differs from an open-call or benchmark repository. It does not compare packages to select a winner. The frontier grows by adding justified nodes and edges:

- a lemma can extend a method;
- a counterexample can refute a candidate;
- a computation can verify a finite range;
- an obstruction can block an approach under stated assumptions;
- a reproduction can strengthen confidence;
- a synthesis can connect previously isolated results.

Several incompatible approaches may remain active simultaneously. No aggregate score decides which one survives.

## Mathematical scope

### Primary RH tracks

1. `rh-zero-location` — arguments bearing on `Re(s)=1/2` for nontrivial zeros.
2. `rh-zero-density` — density estimates and proportions of zeros on the line.
3. `rh-zero-free-regions` — explicit or asymptotic zero-free regions.
4. `rh-explicit-bounds` — effective constants and inequalities used in RH-adjacent arguments.
5. `rh-computation` — rigorous zero verification, interval arithmetic, and certificates.
6. `rh-equivalent-criteria` — quantitative forms of equivalent criteria.
7. `rh-formalization` — machine-checked formalization of established sub-results.

### Adjacent tracks

`prime-correlations` covers fixed-shift correlations, bounded gaps, and twin primes. These illuminate the limitations of one-point prime-distribution information but must not be represented as consequences of RH without a valid theorem.

## What is a frontier advance?

A merged artifact becomes `frontier-advanced` only if it changes at least one explicit boundary:

- a theorem or lemma has a strictly stronger statement under no stronger assumptions;
- an explicit constant or certified range is improved;
- a previously open intermediate case is settled;
- a route is rigorously ruled out under named assumptions;
- a published result is independently reproduced where no such public reproduction existed;
- a dependency, equivalence, or non-implication is made materially more precise.

Infrastructure can be accepted without being called a mathematical frontier advance.

## Non-goals

- generating many plausible proof sketches;
- treating model agreement as mathematical verification;
- using finite computation to infer a universal theorem;
- optimizing publicity metrics;
- declaring records without a dated literature and source check;
- weakening schemas or gates to promote a favored claim.

## Human authority

Humans may leave day-to-day execution but retain rule-change and final-public-claim authority. Maintainers must be able to drill from any promoted status to raw evidence, independent reviews, and the exact commit under review.

