"""Time main.py on every .in file of a directory and cross-check its answers.

    python3 tests/bench.py <dir_from_gen.py> [repeats]

CPU time is user+sys of the child process, Python's start included.  Each
answer is checked against a second method (the same exact methods forced in
another order, or a plain DP when small enough).
"""
import os
import resource
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import main as M  # noqa: E402


def simple_mitm(ws, vs, W):
    """Independent meet in the middle: sort + two pointers, no tricks."""
    def sums(items):
        out = [(0, 0)]
        for w, v in items:
            out += [(a + w, b + v) for a, b in out]
        return out
    items = list(zip(ws, vs))
    h = len(items) // 2
    left = sorted(sums(items[:h]))
    right = sorted(sums(items[h:]), reverse=True)
    best_v = []
    run = -1
    for w, v in sorted(left):
        run = max(run, v)
        best_v.append((w, run))
    best = 0
    j = len(best_v) - 1
    for w, v in sorted(right):  # ascending weight -> pointer moves down
        while j >= 0 and best_v[j][0] + w > W:
            j -= 1
        if j < 0:
            break
        best = max(best, best_v[j][1] + v)
    return best


def cross(ws, vs, W):
    """An answer from a method other than the one solve() would pick."""
    rw, rv = M.reduce_items(ws, vs, W)
    if not rw:
        return 0
    if sum(rw) <= W:
        return sum(rv)
    n = len(rw)
    cand = []
    if n <= 26:
        cand.append(("mitm", n * 0))
    if n <= 32:
        cand.append(("simple", 0))
    if n * W <= 3_000_000:
        cand.append(("cap", n * W))
    if n * sum(rv) <= 3_000_000:
        cand.append(("value", n * sum(rv)))
    if not cand:
        return None
    # prefer a method different from solve()'s choice: try them all
    res = set()
    for name, _ in cand:
        f = {"mitm": M.meet_in_middle, "cap": M.dp_capacity,
             "value": M.dp_value, "simple": simple_mitm}[name]
        res.add(f(rw, rv, W))
    assert len(res) == 1, res
    return res.pop()


def read_cases(path):
    nums = list(map(int, open(path).read().split()))
    t, pos, cases = nums[0], 1, []
    for _ in range(t):
        n, W = nums[pos], nums[pos + 1]
        pos += 2
        cases.append((nums[pos:pos + 2 * n:2], nums[pos + 1:pos + 2 * n:2], W))
        pos += 2 * n
    return cases


def cpu_of(cmd):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    subprocess.run(cmd, check=True)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)


def main():
    d = sys.argv[1]
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    main_py = os.path.join(HERE, "..", "main.py")
    base = min(cpu_of([sys.executable, "-c", "pass"]) for _ in range(5))
    print(f"python start: {base * 1000:.0f} ms (subtracted below)")
    total = 0.0
    with tempfile.TemporaryDirectory() as tmp:
        for name in sorted(os.listdir(d)):
            if not name.endswith(".in"):
                continue
            src = os.path.join(d, name)
            dst = os.path.join(tmp, name + ".out")
            t = min(cpu_of([sys.executable, main_py, src, dst])
                    for _ in range(reps)) - base
            total += t
            got = list(map(int, open(dst).read().split()))
            cases = read_cases(src)
            bad = checked = 0
            for (ws, vs, W), g in zip(cases, got):
                want = cross(ws, vs, W)
                if want is not None:
                    checked += 1
                    bad += want != g
            ok = "ok" if len(got) == len(cases) and not bad else "WRONG"
            print(f"{name:18s} {t * 1000:8.1f} ms  {ok}  "
                  f"({checked}/{len(cases)} cross-checked)")
    print(f"{'total':18s} {total * 1000:8.1f} ms")


if __name__ == "__main__":
    main()
