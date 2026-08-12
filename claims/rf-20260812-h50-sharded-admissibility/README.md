# The cited 50-tuple has a mergeable finite admissibility certificate

Claim ID: `rf-20260812-h50-sharded-admissibility`

## Exact statement

Let

`H = {0, 4, 6, 16, 30, 34, 36, 46, 48, 58, 60, 64, 70, 78, 84, 88, 90, 94, 100, 106, 108, 114, 118, 126, 130, 136, 144, 148, 150, 156, 160, 168, 174, 178, 184, 190, 196, 198, 204, 210, 214, 216, 220, 226, 228, 234, 238, 240, 244, 246}`,

the 50-tuple printed in Figure `k50tup` of Polymath8b v4. The computation claim is:

1. `H` has 50 distinct elements and diameter 246.
2. For every prime `p <= 50`, `{h mod p : h in H}` is a proper subset of `Z/pZ`.
3. A merger enforcing one input SHA-256, one code commit, and an exact disjoint cover of those primes accepts the declared shards.
4. Therefore `H` is admissible. For `p > 50`, the residue set has at most 50 elements and cannot cover all `p` classes.

This is a `computation` claim. The finite residue calculation is exact; it is not a heuristic or a universal numerical extrapolation.

## Why this changes a boundary

This does not advance a mathematical bound. It isolates one reproducible combinatorial input of `exp-reproduce-246`: admissibility of the explicit tuple used for the `H(50) = 246` upper-bound witness. It narrows Issue #1 by separating this finite input check from the unperformed optimality and variational computations.

## Argument or method

1. **Source transcription.** `evidence/h50-tuple.json` records the arXiv v4 source bundle hash and exact source locator.
2. **Finite reduction.** A finite set with 50 elements cannot occupy all residue classes modulo a prime greater than 50. It is therefore sufficient to check the 15 primes from 2 through 47.
3. **Exact work units.** `evidence/check_admissibility.py shard` computes sorted residue and omitted-residue sets using exact Python integer remainders.
4. **Merge contract.** `merge` rejects a different tuple hash, different code commit, altered residue record, overlap, or incomplete prime coverage. It sorts accepted records before emitting canonical JSON.
5. **Allocation heuristic.** The observed hosts had 8, 4, and 2 logical CPUs. Assigning 9, 4, and 2 equal-sized prime work units respectively approximates that capacity ratio. This allocation is explicitly a `heuristic`, not part of the mathematical claim.
6. **Conclusion rule.** The claim is supported only if the merged finite check passes and the cardinality and diameter fields match. Exact integer arithmetic gives numerical error bound zero.

## Attack surface

- A transcription error: compare the 50 values and source bundle hash against arXiv v4.
- An omitted or duplicated prime shard: delete or duplicate one artifact and require merge failure.
- Cross-run contamination: change an input hash or code commit and require merge failure.
- A false-positive residue check: replace a tiny test tuple by `{0,1}` modulo 2 and require `proper_subset = false`.
- Scope inflation: the artifact cannot establish tuple optimality, the `M_{50,epsilon}` inequality, `H_1 <= 246`, twin primes, or RH.

## Evidence

See `evidence/index.json`. Large artifacts must use content-addressed pointers.

`agent_run.json.result_commit` records the frozen author-computation code commit. `evidence/index.json` separately records the later exact regression-code commit and script hash that exercise the merger's positive and fail-closed paths. The final metadata commit is reported as the PR head because a tracked file cannot contain its own Git object ID.

## Limitations

The result does not prove the lower-bound half of `H(50) = 246`; Clark and Jarvis is the cited source for that separate fact. It does not reproduce the two-week variational computation or its error bounds. It does not reproduce the analytic implications leading to `H_1 <= 246`. Prime correlations are adjacent to RH, not part of RH or a known consequence of RH. The three server runs and the later merger regression tests were all directed by actor `147229` in the `formalizer` role and remain E2 author evidence, not independent reproduction.
