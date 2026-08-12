# Greedy magnitude-first refinement tunnels into one gap

- Context: certifying sign changes of Hardy `Z` on a height block by bisecting the gaps
  where consecutive grid samples share a sign, until the block reaches the Turing count.
  A priority order was added to reach the target sooner than plain level-by-level
  bisection.
- Symptom: the priority order was slower than the order it was meant to beat. On the
  block `(40000, 41000]` it used 60740 Hardy `Z` evaluations against 27839 for plain
  level-by-level bisection, and hit the depth-14 cap. The certified result was unchanged;
  only cost regressed.
- Root cause: the heap key was the certified `min |Z|` at the gap endpoints alone. Small
  `|Z|` is what a gap looks like both when it hides a close zero pair and when `Z` merely
  grazes zero without crossing. With depth absent from the key, one non-crossing gap kept
  producing children that were still the smallest in the heap, so the search descended a
  single branch to the depth cap while thousands of shallow gaps went untouched.
- Evidence that isolated it: same block, same grid, same precision ladder, one-line change
  to the key. Evaluations fell from 60740 to 14642 and maximum depth used fell from 14 to
  3. Across the full range to height 1e5, refinement cost fell 79 %, from 749017 to 157168
  evaluations, and the aggregate certificate digest was unchanged, confirming the
  regression was cost-only.
- Fix principle: make depth the primary key and the heuristic the tiebreaker, so the
  search stays breadth-first across levels and the heuristic only orders work within a
  level. A magnitude heuristic ranks candidates; it must not be allowed to choose depth.
- Regression check: run both orders over the same range and assert that the aggregate
  digest and the per-block bracket sets are identical while evaluation counts differ.
  Identical brackets with different cost is exactly the signature of a correct reordering.
  `claims/rf-20260812-blockwise-zeta-zero-certificate/code/allocation_stats.py` performs
  this comparison.
- Scope limits: measured only at heights up to 1e5, where the precision ladder never left
  its first rung of 64 bits and bisection never went below depth 3. Where close pairs are
  denser or cancellation is worse, the depth cap becomes reachable for honest reasons and
  the tradeoff must be re-measured rather than assumed.
