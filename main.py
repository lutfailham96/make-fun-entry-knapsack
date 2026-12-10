"""Exact 0/1 knapsack, batch mode.

Reads the only file in /input (or argv[1]) and writes one answer per case to
/output/<id>.out (or argv[2]).  Python 3.13, standard library only.

Per case:
  1. keep usable items (0 < value, weight <= W) and drop items that can never
     be in an optimal set: for each weight keep only the W // weight most
     valuable, for each value keep only the lightest ones that fit together;
  2. if everything left fits, answer the sum of the values;
  3. otherwise run whichever exact method is estimated cheapest:
       - DP over capacity  (cost ~ n * min(W, total weight))
       - DP over value     (cost ~ n * total value)
       - meet in the middle (cost ~ 2^(n/2)), for small n.
"""
import sys
from bisect import bisect_right
from itertools import accumulate, compress, repeat
from operator import add

# Relative per-unit costs of the three methods (measured, CPU time).
C_CAP = 1.0      # one cell of the capacity DP
C_VAL = 1.0      # one cell of the value DP
C_MITM = 9.0     # one subset in meet in the middle (generate + sort + search)
MITM_MAX_N = 44


def reduce_items(ws, vs, W):
    """Drop unusable and provably useless items; return (ws, vs)."""
    # usable, worth something
    pairs = [(w, v) for w, v in zip(ws, vs) if w <= W and v]
    if not pairs:
        return [], []
    # same weight: only the W // w most valuable can appear together
    pairs.sort(key=lambda p: (p[0], -p[1]))
    kept = []
    prev = -1
    cnt = lim = 0
    for w, v in pairs:
        if w != prev:
            prev = w
            cnt = 0
            lim = W // w
        if cnt < lim:
            kept.append((v, w))
            cnt += 1
    # same value: only the lightest ones whose sum fits can appear together
    if len(kept) > 1:
        kept.sort()
        out_w = []
        out_v = []
        prev = -1
        tot = 0
        for v, w in kept:
            if v != prev:
                prev = v
                tot = 0
            tot += w
            if tot <= W:
                out_w.append(w)
                out_v.append(v)
        return out_w, out_v
    return [kept[0][1]], [kept[0][0]]


def dp_capacity(ws, vs, W):
    """best[c] = max value with weight <= c, grown with the reachable weight."""
    order = sorted(range(len(ws)), key=ws.__getitem__)
    best = [0]
    cap = 0
    for i in order:
        w = ws[i]
        v = vs[i]
        new = cap + w
        if new > W:
            new = W
        if new > cap:
            best.extend(repeat(best[-1], new - cap))
            cap = new
        # best[c] = max(best[c], best[c - w] + v) for c in [w, cap]
        best[w:] = map(max, best[w:], map(v.__add__, best[:cap + 1 - w]))
    return best[-1]


def dp_value(ws, vs, W):
    """least[t] = min weight reaching value exactly t."""
    INF = W + 1
    order = sorted(range(len(vs)), key=vs.__getitem__)
    least = [0]
    tot = 0
    for i in order:
        w = ws[i]
        v = vs[i]
        tot += v
        least.extend(repeat(INF, v))
        least[v:] = map(min, least[v:], map(w.__add__, least[:tot + 1 - v]))
    # largest t with least[t] <= W
    ok = list(compress(range(tot + 1), map(W.__ge__, least)))
    return ok[-1]


def subset_sums(ws, vs, W):
    sw = [0]
    sv = [0]
    for w, v in zip(ws, vs):
        # only extend subsets that still fit
        keep = [x <= W - w for x in sw]
        sw += [x + w for x in compress(sw, keep)]
        sv += [x + v for x in compress(sv, keep)]
    return sw, sv


def meet_in_middle(ws, vs, W):
    n = len(ws)
    h = n // 2
    aw, av = subset_sums(ws[:h], vs[:h], W)
    bw, bv = subset_sums(ws[h:], vs[h:], W)
    if len(aw) > len(bw):
        aw, av, bw, bv = bw, bv, aw, av
    # sort the bigger half by weight; prefix max of value
    shift = max(bv).bit_length() + 1
    keys = sorted([w << shift | v for w, v in zip(bw, bv)])
    mask = (1 << shift) - 1
    sw = [k >> shift for k in keys]
    pm = [-1]
    pm += accumulate([k & mask for k in keys], max)
    rem = map(W.__sub__, aw)
    return max(map(add, av, map(pm.__getitem__,
                                map(bisect_right, repeat(sw), rem))))


def solve(ws, vs, W):
    # quick exit before any sorting: every usable item fits
    uw = 0
    uv = 0
    for w, v in zip(ws, vs):
        if w <= W:
            uw += w
            uv += v
    if uw <= W:
        return uv
    ws, vs = reduce_items(ws, vs, W)
    n = len(ws)
    if n == 0:
        return 0
    tw = sum(ws)
    tv = sum(vs)
    if tw <= W:
        return tv
    if n == 1:
        return vs[0]  # it fits, since weight <= W
    cost_cap = C_CAP * n * W  # W < tw here
    cost_val = C_VAL * n * tv
    cost_mitm = C_MITM * (1 << ((n + 1) // 2)) if n <= MITM_MAX_N else None
    best = min(cost_cap, cost_val)
    if cost_mitm is not None and cost_mitm < best:
        return meet_in_middle(ws, vs, W)
    if cost_cap <= cost_val:
        return dp_capacity(ws, vs, W)
    return dp_value(ws, vs, W)


def main():
    import os
    if len(sys.argv) >= 3:
        src, dst = sys.argv[1], sys.argv[2]
    else:
        name = os.listdir("/input")[0]
        src = "/input/" + name
        base = name[:-3] if name.endswith(".in") else name
        dst = "/output/" + base + ".out"
    with open(src, "rb") as f:
        data = f.read().split()
    nums = list(map(int, data))
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        end = pos + 2 * n
        out.append(solve(nums[pos:end:2], nums[pos + 1:end:2], W))
        pos = end
    with open(dst, "w") as f:
        f.write("\n".join(map(str, out)))
        f.write("\n")


if __name__ == "__main__":
    main()
