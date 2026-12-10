# Exact 0/1 knapsack batch solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lutfailham96/make-fun-entry-knapsack/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lutfailham96/make-fun-entry-knapsack/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

`main.py` (Python 3.13, standard library only) reads the single file `<id>.in`
from `/input` and writes `/output/<id>.out`, one optimal value per case.
For local runs, `INPUT_DIR` and `OUTPUT_DIR` override the two directories.

## How each case is solved

1. **Reduce the items.** Drop items heavier than `W` and items worth 0. For each
   weight `w`, keep only the `W // w` most valuable items. For each value, keep
   only the lightest items whose combined weight fits in `W`.
2. **Everything fits:** if the remaining items weigh `<= W` in total, the answer
   is the sum of their values.
3. **Pareto lists (Nemhauser–Ullmann)** are the main method. Items are taken in
   order of value per unit weight. Each state is packed into one int,
   `weight << shift | value`, so merging and removing dominated states is done
   with `sort`, `accumulate`, `compress` and `map`, with no per-element Python
   loop. States whose LP upper bound cannot beat the greedy lower bound are
   pruned. On non-adversarial data this keeps the lists tiny.
4. **Fallbacks when the list grows too large:**
   * `n <= 30`: meet in the middle. Build the subset sums of each half (cut at
     `W`), take prefix maxima over one half, and join with `bisect` mapped over
     the other half.
   * otherwise: carry on with a DP over capacity (`dp[c]` = best value at weight
     `<= c`) or over value (`dp[s]` = minimum weight), whichever is smaller.
     Each item update is a single slice assignment over `map(max/min, ...)`.

## Tests

`tests/` is not used by the solver:

* `python3 tests/check.py [seed]` checks every code path against brute force
  on small random cases.
* `python3 tests/check_big.py [seed]` checks cases with `n > 30` against a
  plain DP.
* `python3 tests/e2e.py` checks file input and output end to end.
* `python3 tests/gen.py KIND FILE` generates timing inputs. Kinds: `cap`,
  `cap_small`, `val`, `mitm`, `fit`, `capcorr`, `capeq`, `valcorr`, `mitmeq`,
  `mitm1`, `midcorr`, `valbig`, `mixed`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
