"""Correctness: every method against brute force / a plain DP on random cases.

    python3 tests/check.py [seed] [rounds]
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main as M  # noqa: E402


def brute(ws, vs, W):
    n = len(ws)
    best = 0
    for mask in range(1 << n):
        tw = tv = 0
        for i in range(n):
            if mask >> i & 1:
                tw += ws[i]
                tv += vs[i]
        if tw <= W and tv > best:
            best = tv
    return best


def plain_dp(ws, vs, W):
    dp = [0] * (W + 1)
    for w, v in zip(ws, vs):
        for c in range(W, w - 1, -1):
            if dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v
    return dp[W]


def run_methods(ws, vs, W):
    """Answer of solve() and of every exact method on the reduced items."""
    got = {"solve": M.solve(ws, vs, W)}
    rw, rv = M.reduce_items(ws, vs, W)
    if rw:
        got["mitm"] = M.meet_in_middle(rw, rv, W)
        if sum(rv) <= 200000:
            got["value"] = M.dp_value(rw, rv, W)
        if W <= 5000:
            got["cap"] = M.dp_capacity(rw, rv, W)
    # methods on unreduced (but usable) items too
    uw = [w for w, v in zip(ws, vs) if w <= W]
    uv = [v for w, v in zip(ws, vs) if w <= W]
    if uw:
        got["mitm_raw"] = M.meet_in_middle(uw, uv, W)
        if sum(uv) <= 20000:
            got["value_raw"] = M.dp_value(uw, uv, W)
    return got


def random_case(rng):
    kind = rng.randrange(6)
    n = rng.randint(0, 14)
    if kind == 0:     # small everything
        W = rng.randint(0, 40)
        ws = [rng.randint(1, 20) for _ in range(n)]
        vs = [rng.randint(0, 30) for _ in range(n)]
    elif kind == 1:   # many duplicates
        W = rng.randint(0, 30)
        ws = [rng.choice([1, 2, 3, 5]) for _ in range(n)]
        vs = [rng.choice([0, 1, 4, 7]) for _ in range(n)]
    elif kind == 2:   # big weights, small values
        W = rng.randint(0, 10**12)
        ws = [rng.randint(1, 10**12) for _ in range(n)]
        vs = [rng.randint(0, 10) for _ in range(n)]
    elif kind == 3:   # big everything
        W = rng.randint(0, 5 * 10**12)
        ws = [rng.randint(1, 10**12) for _ in range(n)]
        vs = [rng.randint(0, 10**9) for _ in range(n)]
    elif kind == 4:   # weight ~ value (hard, nothing dominates)
        W = rng.randint(0, 300)
        ws = [rng.randint(1, 60) for _ in range(n)]
        vs = [w + rng.randint(-2, 2) if w > 2 else w for w in ws]
    else:             # exact fills
        ws = [rng.randint(1, 30) for _ in range(n)]
        vs = [rng.randint(0, 50) for _ in range(n)]
        W = sum(rng.sample(ws, k=rng.randint(0, n))) if n else rng.randint(0, 5)
    return ws, vs, W


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    rng = random.Random(seed)
    for r in range(rounds):
        ws, vs, W = random_case(rng)
        want = brute(ws, vs, W)
        if W <= 5000:
            assert plain_dp(ws, vs, W) == want
        for name, got in run_methods(ws, vs, W).items():
            if got != want:
                print("MISMATCH", name, got, want, ws, vs, W)
                sys.exit(1)
    # larger cases: capacity DP vs value DP vs plain DP
    for r in range(300):
        n = rng.randint(15, 80)
        W = rng.randint(0, 600)
        ws = [rng.randint(1, 80) for _ in range(n)]
        vs = [rng.randint(0, 40) if r % 2 else w + rng.randint(0, 3)
              for w in ws]
        want = plain_dp(ws, vs, W)
        rw, rv = M.reduce_items(ws, vs, W)
        got = [M.solve(ws, vs, W)]
        if rw:
            got += [M.dp_capacity(rw, rv, W), M.dp_value(rw, rv, W)]
            if len(rw) <= 24:
                got.append(M.meet_in_middle(rw, rv, W))
        if any(g != want for g in got):
            print("MISMATCH big", got, want, n, W)
            sys.exit(1)
    print("ok", seed, rounds)


if __name__ == "__main__":
    main()
