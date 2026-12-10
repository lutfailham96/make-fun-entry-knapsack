"""Random cross-check of main.solve against brute force / reference DPs."""
import random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main

def brute(W, items):
    best = 0
    n = len(items)
    for m in range(1 << n):
        w = v = 0
        for i in range(n):
            if m >> i & 1:
                w += items[i][0]; v += items[i][1]
        if w <= W and v > best: best = v
    return best

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
for it in range(20000):
    n = rng.randint(0, 12)
    mode = rng.randint(0, 3)
    if mode == 0:
        items = [(rng.randint(1, 10), rng.randint(0, 10)) for _ in range(n)]; W = rng.randint(0, 40)
    elif mode == 1:
        items = [(rng.randint(1, 10**12), rng.randint(0, 10**9)) for _ in range(n)]; W = rng.randint(0, 3 * 10**12)
    elif mode == 2:
        items = [(rng.randint(1, 4), rng.randint(0, 3)) for _ in range(n)]; W = rng.randint(0, 12)
    else:
        items = [(rng.randint(1, 1000), rng.randint(0, 5)) for _ in range(n)]; W = rng.randint(0, 3000)
    exp = brute(W, items)
    got = main.solve(W, list(items))
    red = main.reduce_items(W, list(items))
    tw = sum(w for w, _ in red); S = sum(v for _, v in red)
    alts = [got]
    if red and tw > W:
        sh = S.bit_length()
        alts.append(main.pareto(W, list(red), sh)[0][-1] & ((1 << sh) - 1))
        alts.append(main.mitm(W, list(red), sh))
        for lim in (0, 2, 5):
            keys, i = main.pareto(W, list(red), sh, lim)
            done = red[:i]; rest = red[i:]
            if W <= 5000:
                alts.append(main.dp_capacity(W, rest, keys, sh, sum(w for w, _ in done)))
            if S <= 5000:
                alts.append(main.dp_value(W, rest, keys, sh, sum(v for _, v in done), S))
    if any(a != exp for a in alts):
        print("MISMATCH", W, items, exp, alts); sys.exit(1)
print("ok")
