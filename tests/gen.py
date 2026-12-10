"""Generate worst-case-ish inputs: python3 tests/gen.py KIND OUTFILE"""
import random, sys
rng = random.Random(7)
kind, path = sys.argv[1], sys.argv[2]
cases = []
if kind == "cap":      # 150 items W=8000 (distinct-ish weights), x many cases up to 60000 items
    for _ in range(400):
        cases.append((8000, [(rng.randint(1, 8000), rng.randint(0, 10**9)) for _ in range(150)]))
elif kind == "cap_small":  # 20000 items W=60
    for _ in range(3):
        cases.append((60, [(rng.randint(1, 60), rng.randint(0, 10**9)) for _ in range(20000)]))
elif kind == "val":   # value DP: n=1000, values sum <=2000
    for _ in range(60):
        cases.append((10**15, [(rng.randint(10**11, 10**12), rng.randint(0, 3)) for _ in range(1000)]))
elif kind == "mitm":  # 30 items huge weights, 2000 cases
    for _ in range(2000):
        n = 30
        cases.append((15 * 10**11, [(rng.randint(10**11, 10**12), rng.randint(0, 10**9)) for _ in range(n)]))
elif kind == "fit":
    for _ in range(4):
        cases.append((10**18, [(rng.randint(1, 10**12), rng.randint(0, 10**9)) for _ in range(15000)]))
elif kind == "capcorr":  # strongly correlated, one big case n*W = 2e6
    cases.append((13333, [(w, w + 1000) for w in (rng.randint(1, 13333) for _ in range(150))]))
elif kind == "capeq":  # w == v (subset-sum like), n*W ~ 2e6
    cases.append((20000, [(w, w) for w in (rng.randint(1, 20000) for _ in range(100))]))
elif kind == "valcorr":  # value DP, n*S ~ 2e6
    vs = [rng.randint(1, 200) for _ in range(100)]
    cases.append((10**17, [(v * 10**10 + 7, v) for v in vs]))
elif kind == "mitmeq":  # 30 items w == v huge: Pareto halves are full 2^15
    for _ in range(20):
        it = [(w, w) for w in (rng.randint(10**8, 10**9) for _ in range(30))]
        cases.append((sum(w for w, _ in it) // 2, it))
elif kind == "mitm1":
    it = [(w, w) for w in (rng.randint(10**8, 10**9) for _ in range(30))]
    cases.append((sum(w for w, _ in it) // 2, it))
elif kind == "midcorr":  # n=1000, W=2000, strongly correlated -> DP fallback
    cases.append((2000, [(w, w + 100) for w in (rng.randint(1, 2000) for _ in range(1000))]))
elif kind == "valbig":  # 20000 items, tiny values, huge weights
    cases.append((10**16, [(rng.randint(10**11, 10**12), rng.randint(0, 3)) for _ in range(20000)]))
elif kind == "mixed":  # many small mixed cases
    for _ in range(1500):
        n = rng.randint(0, 40)
        W = rng.choice([0, rng.randint(1, 100), rng.randint(1, 10**12)])
        cases.append((W, [(rng.randint(1, 10**rng.randint(1, 12)), rng.randint(0, 10**9)) for _ in range(n)]))
with open(path, "w") as f:
    f.write(f"{len(cases)}\n")
    for W, items in cases:
        f.write(f"{len(items)} {W}\n")
        f.write("".join(f"{w} {v}\n" for w, v in items))
