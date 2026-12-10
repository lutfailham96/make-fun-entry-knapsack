"""Cross-check solve() on n>30 cases against a plain reference DP."""
import random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main

def ref(W, items):
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            if dp[c - w] + v > dp[c]: dp[c] = dp[c - w] + v
    return dp[W]

def refv(W, items):
    S = sum(v for _, v in items); INF = float('inf')
    dp = [0] + [INF] * S
    for w, v in items:
        for s in range(S, v - 1, -1):
            if dp[s - v] + w < dp[s]: dp[s] = dp[s - v] + w
    return max(s for s in range(S + 1) if dp[s] <= W)

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
for it in range(400):
    n = rng.randint(31, 150)
    kind = rng.randint(0, 3)
    if kind == 0:
        W = rng.randint(0, 600); items = [(rng.randint(1, 300), rng.randint(0, 10**9)) for _ in range(n)]
    elif kind == 1:
        W = rng.randint(0, 600); items = [(w, w + 50) for w in (rng.randint(1, 300) for _ in range(n))]
    elif kind == 2:
        W = rng.randint(0, 600); items = [(rng.randint(1, 20), rng.randint(0, 5)) for _ in range(n)]
    else:
        items = [(rng.randint(1, 10**12), rng.randint(0, 8)) for _ in range(n)]
        W = rng.randint(0, sum(w for w, _ in items))
        exp = refv(W, items)
    if kind != 3:
        exp = ref(W, items)
    got = main.solve(W, list(items))
    if got != exp:
        print("MISMATCH", kind, W, items, exp, got); sys.exit(1)
print("ok")
