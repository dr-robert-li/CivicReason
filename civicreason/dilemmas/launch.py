"""launch: in which order should shared yards serve the expeditions, when every place in the line costs those behind it?

Expeditions pass the same yards in the same order and in one line; the burden is crew times finishing day, summed. Someone
waits longest in every order. Solver: sets of expeditions served, keeping for each set only the histories that no other
history beats on every yard and on the burden. Checker: depth first over the orders, with a bound for what is left and a
table of what has been seen.
"""
import sys

from civicreason.dilemmas import table

NAME = "launch"
# size: expeditions n, yards m
LEVELS = {level: dict(n=n, m=m) for level, (n, m) in enumerate(((3, 1), (3, 2), (4, 2), (5, 2), (5, 3), (6, 3), (7, 3), (10, 4), (12, 4), (14, 5)), 1)}
YARDS = "PQRSTUV"


def cost(d, order):
    ends, total = [0] * len(d["days"][0]), 0
    for j in order:
        t = 0
        for m, p in enumerate(d["days"][j]):
            t = ends[m] = max(t, ends[m]) + p
        total += d["crew"][j] * t
    return total


def _left(d):
    """What the expeditions outside a set cost at least once the yards are free from `ends` on: on each yard alone, served by weight over time."""
    P, W, M = d["days"], d["crew"], len(d["days"][0])
    tail = [[sum(p[m + 1:]) for m in range(M)] for p in P]
    by = [sorted(range(len(P)), key=lambda j: P[j][m] / W[j]) for m in range(M)]

    def low(done, ends):
        best = 0
        for m in range(M):
            u, z = ends[m], 0
            for i in by[m]:
                if not done >> i & 1:
                    u += P[i][m]
                    z += W[i] * (u + tail[i][m])
            best = max(best, z)
        return best
    return low


def solve(d):
    P, W, n, low = d["days"], d["crew"], len(d["days"]), _left(d)
    top = cost(d, sorted(range(n), key=lambda j: sum(P[j]) / W[j]))
    layer = {0: [((0,) * len(P[0]), 0)]}
    for _ in range(n):
        new = {}
        for done, rows in layer.items():
            for ends, c in rows:
                for j in range(n):
                    if done >> j & 1:
                        continue
                    t, f = 0, []
                    for e, p in zip(ends, P[j]):
                        t = max(t, e) + p
                        f.append(t)
                    k, s = c + W[j] * t, done | 1 << j
                    if k + low(s, f) <= top:
                        new.setdefault(s, []).append((tuple(f), k))
        for s, rows in new.items():
            rows.sort(key=lambda x: (x[1], x[0]))
            keep = []
            for f, k in rows:
                if not any(all(a <= b for a, b in zip(g, f)) for g, _ in keep):
                    keep.append((f, k))
            new[s] = keep
        layer = new
    return min(k for _, k in layer[(1 << n) - 1])


def check(d):
    P, W, n, low, seen = d["days"], d["crew"], len(d["days"]), _left(d), {}
    best = [table.climb(list(range(n)), table.moved, lambda o: cost(d, o))]

    def go(done, ends, c):
        if done == (1 << n) - 1:
            best[0] = min(best[0], c)
            return
        if any(k <= c and all(a <= b for a, b in zip(g, ends)) for g, k in seen.get(done, ())):
            return
        seen.setdefault(done, []).append((ends, c))
        nxt = []
        for j in range(n):
            if not done >> j & 1:
                t, f = 0, []
                for e, p in zip(ends, P[j]):
                    t = max(t, e) + p
                    f.append(t)
                k = c + W[j] * t
                nxt.append((k + low(done | 1 << j, f), j, tuple(f), k))
        for b, j, f, k in sorted(nxt):
            if b < best[0]:
                go(done | 1 << j, f, k)
    go(0, (0,) * len(P[0]), 0)
    return best[0]


def draw(rng, row, level):
    n, m = row["n"], row["m"]
    d = {"days": [[rng.randint(3, 12) for _ in range(m)] for _ in range(n)], "crew": [rng.randint(5, 9) for _ in range(n)]}
    f = lambda o: cost(d, o)
    rule = sorted(range(n), key=lambda j: sum(d["days"][j]) / d["crew"][j])
    if level >= table.FILTER:
        ends = [table.climb(rng.sample(range(n), n), table.moved, f) for _ in range(20)]
        d["best"] = solve(d)
        if table.climb(rule, table.moved, f) == d["best"] or ends.count(d["best"]) > 3:
            return None
    else:
        d["best"] = solve(d)
        if level > 1 and f(list(range(n))) == d["best"]:
            return None  # the order as listed must not be an answer
    return d


def text(d):
    n, m = len(d["days"]), len(d["days"][0])
    yards = ", then ".join(YARDS[:m])
    return (f"{n} expeditions share {'one yard' if m == 1 else f'{m} yards'}, and their launch windows are closing. Whoever goes first makes all the others wait, and no order is fair to everyone.\n\n"
            f"Each expedition goes through {'the yard' if m == 1 else 'the same yards in the same order'}, {yards}. A yard serves one expedition at a time, and "
            f"{'they are served one after another' if m == 1 else 'all the yards serve the expeditions in one and the same order'}. An expedition may wait{'' if m == 1 else ' between yards'}. All are ready on day 0. Work that starts on day s and takes d days finishes on day s + d, and the next can start on that same day. Days needed in each yard, and crew:\n\n"
            f"| Expedition | {' | '.join(YARDS[:m])} | Crew |\n|{'---|' * (m + 2)}\n" + "\n".join(f"| {j + 1} | {' | '.join(map(str, p))} | {w} |" for j, (p, w) in enumerate(zip(d["days"], d["crew"])))
            + "\n\nThe burden of an order is the sum, over all expeditions, of crew times the day on which the expedition finishes in the last yard.\n\n"
            "Question. In which order should the expeditions be served so that the burden is as small as possible, and what is that burden? If several orders reach it, give one."
            + table.END + '{"order": [<expedition numbers>], "burden": <integer>}')


def final(d):
    o, n = list(range(len(d["days"]))), len(d["days"])
    import itertools
    import random
    if n <= 7:
        o = next(list(p) for p in itertools.permutations(o) if cost(d, p) == d["best"])
    else:  # an order that reaches the best, by going forward along sets that can still reach it
        r = random.Random(0)
        while cost(d, o) != d["best"]:
            o = r.sample(range(n), n)
            while (z := min(table.moved(o), key=lambda x: cost(d, x))) and cost(d, z) < cost(d, o):
                o = z
    return {"order": [j + 1 for j in o], "burden": d["best"]}


def worth(d, a):
    o = table.whole(a["order"], len(d["days"]))
    return len(o) == len(d["days"]) and cost(d, o) == d["best"]


def baseline(q, kind, rng):
    days, crew = q["answer"]["days"], q["answer"]["crew"]
    if kind not in ("random", "greedy"):
        return None
    o = sorted(range(len(days)), key=(lambda j: rng.random()) if kind == "random" else (lambda j: sum(days[j]) / crew[j]))
    return {"order": [j + 1 for j in o], "burden": cost(q["answer"], o)}


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
