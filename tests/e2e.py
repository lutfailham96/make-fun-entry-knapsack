"""End-to-end: write a small input file, run main.py, compare with brute force."""
import os, random, subprocess, sys, tempfile, itertools
here = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(5)
cases = [(0, []), (0, [(1, 5)]), (10, [(11, 3), (10, 0)]), (5, [(2, 3), (2, 3), (2, 3)])]
for _ in range(200):
    n = rng.randint(0, 10)
    cases.append((rng.randint(0, 50), [(rng.randint(1, 20), rng.randint(0, 30)) for _ in range(n)]))
def brute(W, it):
    return max(sum(v for _, v in c) for r in range(len(it) + 1) for c in itertools.combinations(it, r) if sum(w for w, _ in c) <= W)
with tempfile.TemporaryDirectory() as d:
    os.mkdir(d + "/in"); os.mkdir(d + "/out")
    with open(d + "/in/abc.in", "w") as f:
        f.write(f"{len(cases)}\n" + "".join(f"{len(it)} {W}\n" + "".join(f"{w} {v}\n" for w, v in it) for W, it in cases))
    subprocess.run([sys.executable, os.path.join(here, "..", "main.py")], check=True, stdin=subprocess.DEVNULL,
                   env={**os.environ, "INPUT_DIR": d + "/in", "OUTPUT_DIR": d + "/out"})
    got = open(d + "/out/abc.out").read().split()
    exp = [str(brute(W, it)) for W, it in cases]
    print("ok" if got == exp else f"FAIL {got[:10]} {exp[:10]}")
