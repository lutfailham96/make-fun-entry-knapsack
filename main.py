import os
from bisect import bisect_right
from itertools import accumulate, chain, compress, repeat
from operator import add, and_, gt, mul, rshift, sub



def reduce_items(W, items):
    """Drop unusable/zero items; keep only items that can matter per equal weight/value."""
    items = [it for it in items if it[0] <= W and it[1] > 0]
    if not items:
        return items
    # Same weight w: at most W//w of them fit, take the most valuable.
    byw = {}
    for w, v in items:
        byw.setdefault(w, []).append(v)
    items = []
    for w, lst in byw.items():
        k = W // w
        if len(lst) > k:
            lst.sort(reverse=True)
            del lst[k:]
        items.extend(zip(repeat(w), lst))
    # Same value v: only the lightest ones whose total weight <= W can be used.
    byv = {}
    for w, v in items:
        byv.setdefault(v, []).append(w)
    items = []
    for v, lst in byv.items():
        if len(lst) > 1:
            lst.sort()
            s = 0
            for i, w in enumerate(lst):
                s += w
                if s > W:
                    del lst[i:]
                    break
        items.extend(zip(lst, repeat(v)))
    return items


def pareto(W, items, shift, limit=None, bound=None):
    """Nemhauser-Ullmann: sorted list of Pareto-optimal (weight<<shift | value) keys.

    Values strictly increase along the list.  If limit is given and the list
    grows beyond it, stop and return (keys, index of first unprocessed item).
    If bound = (LB, suffix) is given, states whose LP upper bound
    v + (W - w) * sv/sw (sv/sw = best ratio among the remaining items) cannot
    beat LB are dropped; the caller must then take max(LB, result).
    """
    mask = (1 << shift) - 1
    keys = [0]
    n = len(items)
    for i, (w, v) in enumerate(items):
        cut = bisect_right(keys, ((W - w) << shift) | mask)
        if not cut:
            continue
        keys += map(add, keys[:cut], repeat((w << shift) | v))
        keys.sort()
        vals = list(map(and_, keys, repeat(mask)))
        keys = list(compress(keys, map(gt, vals, chain((-1,), accumulate(vals, max)))))
        if bound is not None and len(keys) > 8 and i + 1 < n:
            lb, suffix = bound
            sv, sw = suffix[i + 1]
            # keep iff v*sw + (W - w)*sv > lb*sw  <=>  v*sw - w*sv > lb*sw - W*sv
            thr = lb * sw - W * sv
            vals = map(and_, keys, repeat(mask))
            ws = map(rshift, keys, repeat(shift))
            keys = list(compress(keys, map(gt, map(sub, map(mul, vals, repeat(sw)),
                                                   map(mul, ws, repeat(sv))),
                                           repeat(thr))))
            if not keys:
                return [0], n
        if limit is not None and len(keys) > limit:
            return keys, i + 1
    return keys, n


def dp_capacity(W, items, keys, shift, pre):
    """Finish with DP over capacity: dp[c] = best value of a subset weighing <= c."""
    mask = (1 << shift) - 1
    dp = [0] * (W + 1)
    for k in keys:
        dp[k >> shift] = k & mask
    dp = list(accumulate(dp, max))
    for w, v in items:
        pre += w
        hi = (pre if pre < W else W) + 1
        dp[w:hi] = map(max, dp[w:hi], map(add, dp[:hi - w], repeat(v)))
    return max(dp)


def dp_value(W, items, keys, shift, pre, S):
    """Finish with DP over value: dp[s] = min weight of some subset worth >= s."""
    mask = (1 << shift) - 1
    inf = W + 1
    dp = [inf] * (S + 1)
    for k in keys:
        dp[k & mask] = k >> shift
    for w, v in items:
        pre += v
        hi = pre + 1
        dp[v:hi] = map(min, dp[v:hi], map(add, dp[:hi - v], repeat(w)))
    for s in range(S, -1, -1):
        if dp[s] <= W:
            return s
    return 0


def subset_keys(W, items, shift):
    """Sorted (weight<<shift | value) keys of all subsets with weight <= W."""
    mask = (1 << shift) - 1
    keys = [0]
    for w, v in items:
        cut = bisect_right(keys, ((W - w) << shift) | mask)
        if cut:
            keys += map(add, keys[:cut], repeat((w << shift) | v))
            keys.sort()
    return keys


def mitm(W, items, shift):
    mask = (1 << shift) - 1
    h = len(items) // 2
    ka = subset_keys(W, items[:h], shift)
    kb = subset_keys(W, items[h:], shift)
    if len(ka) > len(kb):
        ka, kb = kb, ka
    wb = list(map(rshift, kb, repeat(shift)))
    vb = [0]
    vb += accumulate(map(and_, kb, repeat(mask)), max)
    wa = map(rshift, ka, repeat(shift))
    va = map(and_, ka, repeat(mask))
    # bisect_right(wb, W - wa) >= 1 because wb[0] == 0 and every wa <= W
    idx = map(bisect_right, repeat(wb), map(sub, repeat(W), wa))
    return max(map(add, va, map(vb.__getitem__, idx)))


def solve(W, items):
    items = reduce_items(W, items)
    if not items:
        return 0
    tw = 0
    S = 0
    for w, v in items:
        tw += w
        S += v
    if tw <= W:
        return S
    shift = S.bit_length()
    n = len(items)
    items.sort(key=lambda it: it[1] / it[0], reverse=True)
    # greedy lower bound
    lb = 0
    cap = W
    for w, v in items:
        if w <= cap:
            cap -= w
            lb += v
    # exact suffix maxima of the value/weight ratio
    suffix = [None] * n
    bv, bw = 0, 1
    for j in range(n - 1, -1, -1):
        w, v = items[j]
        if v * bw > bv * w:
            bv, bw = v, w
        suffix[j] = (bv, bw)
    m = W if W < S else S
    limit = m // 2
    if n <= 30 and limit > 1000:
        limit = 1000
    keys, i = pareto(W, items, shift, limit, (lb, suffix))
    if i < n and n <= 30 and limit == 1000:
        return mitm(W, items, shift)
    if i == n:
        return max(lb, keys[-1] & ((1 << shift) - 1))
    done = items[:i]
    rest = items[i:]
    if W <= S:
        r = dp_capacity(W, rest, keys, shift, sum(w for w, _ in done))
    else:
        r = dp_value(W, rest, keys, shift, sum(v for _, v in done), S)
    return max(lb, r)


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = next(f for f in sorted(os.listdir(in_dir))
                if os.path.isfile(os.path.join(in_dir, f)))
    with open(os.path.join(in_dir, name), "rb") as f:
        data = list(map(int, f.read().split()))
    stem = name[:-3] if name.endswith(".in") else name
    T = data[0]
    pos = 1
    out = []
    for _ in range(T):
        n = data[pos]
        W = data[pos + 1]
        pos += 2
        end = pos + 2 * n
        items = list(zip(data[pos:end:2], data[pos + 1:end:2]))
        pos = end
        out.append(solve(W, items))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(map(str, out)) + "\n")


if __name__ == "__main__":
    main()
