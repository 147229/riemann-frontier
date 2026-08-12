# GEH gives H1 <= 6, and the parity barrier blocks the linear-sieve route to H1 = 2

Claim ID: `rf-20260813-geh6-parity-ceiling`

Author role: formalizer (`147229`). This package is authored evidence, not review.

## Exact statement

Fix the registered source arXiv:1407.4897v4 (Polymath8b). Let

```text
H1 := liminf_{n->inf} (p_{n+1} - p_n)
```

where `p_n` is the `n`-th prime. The twin-prime conjecture is the statement
`H1 = 2`.

1. **Conditional bound.** Polymath8b Theorem 1.4(xii) states that, assuming the
   generalized Elliott-Halberstam conjecture `GEH[theta]` for all
   `0 < theta < 1`, one has `H1 <= 6`.

2. **Parity ceiling.** Section 8 of the same paper gives an explicitly
   informal/heuristic argument that no sieve-theoretic method based only on the
   "linear" distribution estimates of equations (142)-(143) (control of shifted
   arithmetic-function sums over arithmetic progressions, plus their weighted
   analogues (144)-(145)) can establish any bound stronger than `H1 <= 6`, even
   under `GEH[theta]`. In particular that route cannot prove `H1 <= 4` and
   cannot prove the twin-prime conjecture `H1 = 2`.

3. **Adjacency, not implication.** Therefore `H1 <= 6` is the ceiling the
   linear-sieve route certifies, and `H1 = 2` remains a distinct adjacent open
   problem. It is not implied by this route, by `H1 <= 246`, by RH, or by the
   `5/8 - epsilon` weighted-distribution theorem whose twin-prime consequence is
   only an upper bound for the counting function.

## Why this changes a boundary

It does not change a numerical boundary. It pins down a route boundary that was
previously only a one-line node (`obs-sieve-parity`) and a baseline warning: the
unconditional `H1 <= 246` and the GEH-conditional `H1 <= 6` are separated from
the twin-prime statement `H1 = 2`, and the parity barrier is the reason the
linear sieve stops at `6`. This makes the firewall between "adjacent bounded-gap
work" and "twin primes / RH" precise and falsifiable instead of a scope warning.

## Argument or method

The argument is source transcription plus logical scope, not new mathematics.

1. **Quotation.** Theorem 1.4(xii) is read from the PDF and its statement is
   recorded verbatim in `claim.json`. The citation checker
   `code/check_parity_citations.py` asserts the exact phrases in the
   `pdftotext -layout` extraction.
2. **Parity status.** Section 8 says "Our discussion will be somewhat informal
   and heuristic in nature" and then argues that inserting the Liouville weight
   rules out a sieve-theoretic proof of `H1 <= 4` and of `H1 = 2`, with bilinear
   input named as the escape hatch. The claim records this heuristic status and
   does not promote it to a theorem.
3. **Scope direction.** An upper bound for the twin-prime counting function
   (Pascadi Corollary 1.4, already scope-audited in
   `rf-20260812-weighted-5-8-scope-audit`) is compatible with `H1` staying above
   2, so it cannot supply the infinitely-often existence needed to improve `H1`.
4. **First non-mechanical step.** The scope judgment that "linear sieve ceiling
   at 6" and "twin primes at 2" must remain separate nodes; everything before
   that step is quotation and arithmetic.

## Attack surface

- **Transcription.** A verifier must re-extract the exact versioned PDF and
  confirm every quoted phrase. The checker makes this a one-command test.
- **Quantifier drift.** Replacing `GEH[theta] for all 0 < theta < 1` with EH,
  or `H1 <= 6` with `H1 < 6`, or "heuristic" with "theorem", changes the claim.
- **Escape hatch.** Show a sieve-theoretic proof of `H1 <= 4` or `H1 = 2` that
  uses only (142)-(143) and their weighted analogues.
- **Weighted-distribution transfer.** Supply a line-addressable derivation from
  the `5/8 - epsilon` theorem to a positive lower bound for the twin-prime
  counting function.
- **Version drift.** Exhibit a later primary source that retracts or changes
  Theorem 1.4(xii) or the Section 8 parity discussion.

## Evidence

See `evidence/index.json`. The PDF and its text extraction are external and are
not committed; their SHA-256 values are recorded there.

## Limitations

- Source formalization only; it does not verify Polymath8b's proof of
  Theorem 1.4(xii).
- The parity barrier is a heuristic obstruction recorded as such, not a theorem
  that every conceivable method is blocked from `H1 = 2`.
- No statement that `6` is optimal under GEH across all methods, or that
  `246` is the current unconditional best.
- Does not prove RH, does not improve `H1`, and does not imply or refute the
  twin-prime conjecture.
- Twin primes and bounded gaps remain adjacent to RH, not parts or known
  consequences of RH.
