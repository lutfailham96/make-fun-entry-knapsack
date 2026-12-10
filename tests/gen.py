"""Write test files shaped like the bounty's 10 hidden tests (from its rules).

    python3 tests/gen.py <out_dir> [seed]
"""
import os
import random
import sys


def write(path, cases):
    lines = [str(len(cases))]
    for W, items in cases:
        lines.append(f"{len(items)} {W}")
        lines.extend(f"{w} {v}" for w, v in items)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


def gen(rng):
    T = {}
    # f01: hand-made edge cases
    T["edges"] = [
        (0, []), (7, []), (0, [(1, 5), (2, 3)]), (5, [(6, 9), (9, 9)]),
        (5, [(5, 4)]), (4, [(1, 0), (2, 0)]), (8, [(2, 3)] * 4),
        (10, [(6, 30), (5, 20), (5, 20)]), (10, [(5, 9), (6, 10)]),
        (10**18, [(10**12, 10**9)] * 5),
        (3 * 10**12, [(10**12, 10**9)] * 4 + [(10**12 - 1, 10**9 - 1)]),
        (100, [(rng.randint(1, 60), rng.randint(0, 3)) for _ in range(30)]),
        (10**12, [(rng.randint(10**10, 10**11), rng.randint(1, 10**9))
                  for _ in range(20)]),
        (1, [(1, 1)]), (2, [(1, 1), (1, 1), (1, 1)]), (3, [(4, 100)]),
    ]
    # f02: 1500 small random
    T["small"] = [(rng.randint(0, 60),
                   [(rng.randint(1, 40), rng.randint(0, 100))
                    for _ in range(rng.randint(1, 12))]) for _ in range(1500)]
    # f03: 3 x 15000, everything usable fits
    a = [(rng.randint(1, 10**12), rng.randint(0, 10**9)) for _ in range(15000)]
    b = [(rng.randint(1, 10**12), rng.randint(0, 10**9)) for _ in range(15000)]
    c = [(rng.randint(1, 9 * 10**11 // 10000), rng.randint(0, 10**9))
         for _ in range(10000)]
    c += [(rng.randint(9 * 10**11 + 1, 10**12), rng.randint(0, 10**9))
          for _ in range(5000)]
    rng.shuffle(c)
    T["allfit"] = [(sum(w for w, _ in a), a), (10**18, b), (9 * 10**11, c)]
    # f04: N=20000, W=4000, 250 usable
    it = [(rng.randint(1, 4000), rng.randint(0, 10**9)) for _ in range(250)]
    it += [(rng.randint(4001, 10**12), rng.randint(0, 10**9))
           for _ in range(19750)]
    rng.shuffle(it)
    T["sparse"] = [(4000, it)]
    # f05: 40 mixed
    m = []
    for _ in range(10):
        n = rng.randint(40, 80)
        m.append((rng.randint(200, 500),
                  [(rng.randint(1, 500), rng.randint(0, 10**9))
                   for _ in range(n)]))
    for _ in range(10):
        n = rng.randint(40, 80)
        its = [(rng.randint(10**8, 10**12), rng.randint(0, 10))
               for _ in range(n)]
        m.append((sum(w for w, _ in its) // 3, its))
    for _ in range(10):
        n = rng.randint(12, 26)
        its = [(rng.randint(10**10, 10**12), rng.randint(10**7, 10**9))
               for _ in range(n)]
        m.append((sum(w for w, _ in its) // 2, its))
    for _ in range(10):
        n = rng.randint(50, 300)
        its = [(rng.randint(1, 10**15), rng.randint(0, 10**9))
               for _ in range(n)]
        m.append((10**18, its))
    rng.shuffle(m)
    T["mixed"] = m
    # f06: MITM N=26,28,30
    mm = []
    for k, n in enumerate((26, 28, 30)):
        its = []
        for _ in range(n):
            w = rng.randint(10**11, 10**12)
            v = (w // 1000 + rng.randint(-5, 5) if k == 2
                 else rng.randint(10**8, 10**9))
            its.append((w, v))
        tw = sum(w for w, _ in its)
        mm.append((rng.randint(tw * 2 // 5, tw * 3 // 5), its))
    T["mitm"] = mm
    # f07: N=150, W=8000, value = weight + 800 +- 5
    it = []
    for _ in range(150):
        w = rng.randint(1, 4000)
        it.append((w, w + 800 + rng.randint(-5, 5)))
    T["corr"] = [(8000, it)]
    # f08: N=20000, W=60
    T["wide"] = [(60, [(rng.randint(1, 60), rng.randint(0, 10**9))
                       for _ in range(20000)])]
    # f09: 20 cases N 80-120, W 500-800
    p = []
    for _ in range(20):
        W = rng.randint(500, 800)
        p.append((W, [(rng.randint(1, W // 2), rng.randint(0, 10**6))
                      for _ in range(rng.randint(80, 120))]))
    T["practice"] = p
    # f10: 2 x N=500, values 1-4
    q = []
    for _ in range(2):
        its = [(rng.randint(10**9, 10**12), rng.randint(1, 4))
               for _ in range(500)]
        q.append((sum(w for w, _ in its) * 3 // 10, its))
    T["tiny_values"] = q
    return T


def main():
    out = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    os.makedirs(out, exist_ok=True)
    for name, cases in gen(random.Random(seed)).items():
        write(os.path.join(out, name + ".in"), cases)
        print(name, len(cases))


if __name__ == "__main__":
    main()
