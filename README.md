# Exact 0/1 knapsack batch solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lutfailham96/make-fun-entry-knapsack/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lutfailham96/make-fun-entry-knapsack/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

`main.py` (Python 3.13, standard library only) reads the single file in
`/input` and writes `/output/<id>.out`, one optimal value per case. For local
runs: `python3 main.py IN_FILE OUT_FILE`.

## How each case is solved

1. **Everything fits:** if the items of weight `<= W` weigh `<= W` in total,
   the answer is the sum of their values (checked before any sorting).
2. **Reduce the items.** Drop items heavier than `W` and items worth 0. For
   each weight `w`, keep only the `W // w` most valuable items; for each value,
   keep only the lightest items whose combined weight fits in `W`.
3. **Pick the cheapest exact method** by estimated cost:
   * **DP over capacity** (`best[c]` = max value at weight `<= c`), cost about
     `n * W`. The table grows with the reachable weight, items lightest first.
   * **DP over value** (`least[t]` = min weight for value exactly `t`), cost
     about `n * total value`.
   * **Meet in the middle**, cost about `2^(n/2)`: subset sums of each half
     (cut at `W`), one half sorted by weight with prefix maxima of value, the
     other half joined with `bisect`.

   Each DP item update is one slice assignment over `map(max/min, ...)`, so the
   inner loop runs in C.

## Tests

`tests/` is not used by the solver:

* `python3 tests/check.py [seed] [rounds]` checks `solve()` and every method
  (on reduced and unreduced items) against brute force on small random cases,
  and against a plain DP on larger ones.
* `python3 tests/gen.py DIR [seed]` writes ten inputs shaped like the bounty's
  hidden tests.
* `python3 tests/bench.py DIR [repeats]` times `main.py` on every input in `DIR`
  (CPU time, Python start subtracted) and cross-checks each answer with the
  other methods and an independent meet in the middle.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
