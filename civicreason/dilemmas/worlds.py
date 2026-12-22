"""worlds: rank possible worlds that do not hold the same people, when their claims on one another run in circles.

Two worlds can be compared only through those who exist in both, and such comparisons need not agree: A over B, B over C and
C over A can all be right. Every ranking then goes against somebody's claim. Solver: the least weight for every set of
worlds placed at the top. Checker: depth first from the bottom, with a bound from circles of three that share no pair.
"""
import itertools
import sys

from civicreason.dilemmas import table

NAME = "worlds"
# size: worlds n, people p in all, people in each world; circle: the least share of all the weight that every ranking goes against
LEVELS = {level: dict(n=n, p=p, each=e, circle=c) for level, (n, p, e, c) in enumerate((
    (3, 3, 2, 0), (3, 4, 3, .05), (4, 6, 3, .05), (5, 7, 3, .08), (6, 8, 4, .08), (8, 10, 4, .1), (12, 13, 5, .12), (17, 15, 5, .15), (20, 16, 5, .17), (23, 18, 5, .18)), 1)}


def claims(d):
    """claim[x][y]: how much better off those who exist in both worlds are in x than in y, taken together; 0 where they are not."""
    W = d["worlds"]
    return [[max(0, sum(v - dict(b)[p] for p, v in a if p in dict(b))) for b in W] for a in W]


def against(C, order):
    return sum(C[order[j]][order[i]] for i in range(len(order)) for j in range(i + 1, len(order)))


def solve(d):
    C, n = claims(d), len(d["worlds"])
    h = n // 2
    low = [[0] * (1 << h) for _ in range(n)]
    high = [[0] * (1 << n - h) for _ in range(n)]
    for x in range(n):
        for tab, off, k in ((low[x], 0, h), (high[x], h, n - h)):
            for m in range(1, 1 << k):
                b = m & -m
                tab[m] = tab[m ^ b] + C[x][off + b.bit_length() - 1]
    best = [10 ** 9] * (1 << n)
    best[0] = 0
    for m in range((1 << n) - 1):  # x comes next below the worlds of m, against whatever claims it has on them
        c, a, b = best[m], m & (1 << h) - 1, m >> h
        for x in range(n):
            k = m | 1 << x
            if k != m:
                v = c + low[x][a] + high[x][b]
                if v < best[k]:
                    best[k] = v
    m, order = (1 << n) - 1, []
    while m:
        x = next(x for x in range(n) if m >> x & 1 and best[m ^ 1 << x] + low[x][(m ^ 1 << x) & (1 << h) - 1] + high[x][(m ^ 1 << x) >> h] == best[m])
        order.append(x)
        m ^= 1 << x
    d["pick"] = order[::-1]
    return best[-1]


def check(d):
    C, n = claims(d), len(d["worlds"])
    # circles of three, each with the least of its claims, packed so that no claim is used beyond its weight; every ranking goes against each
    room, packs = [row[:] for row in C], []
    for x, y, z in sorted(itertools.permutations(range(n), 3), key=lambda t: -min(C[t[0]][t[1]], C[t[1]][t[2]], C[t[2]][t[0]])):
        w = min(room[x][y], room[y][z], room[z][x])
        if w:
            for a, b in ((x, y), (y, z), (z, x)):
                room[a][b] -= w
            packs.append((1 << x | 1 << y | 1 << z, w))
    best = [table.climb(sorted(range(n), key=lambda x: sum(C[y][x] - C[x][y] for y in range(n))), table.moved, lambda o: against(C, o))]
    seen = {}
    full = (1 << n) - 1
    bound = {}

    def least(left):
        if left not in bound:
            bound[left] = sum(w for t, w in packs if t & left == t)
        return bound[left]

    def go(left, c):  # the worlds of `left` stand above all those placed so far; the lowest of them is chosen
        if not left:
            best[0] = min(best[0], c)
            return
        if c + least(left) >= best[0] or seen.get(left, 10 ** 9) <= c:
            return
        seen[left] = c
        rows = [x for x in range(n) if left >> x & 1]
        for v, x in sorted((sum(C[x][y] for y in rows), x) for x in rows):
            go(left ^ 1 << x, c + v)
    go(full, 0)
    return best[0]


def draw(rng, row, level):
    n = row["n"]
    d = {"worlds": [[[p, rng.randint(1, 9)] for p in sorted(rng.sample(range(row["p"]), row["each"]))] for _ in range(n)]}
    C = claims(d)
    total = sum(map(sum, C))
    net = sorted(range(n), key=lambda x: sum(C[y][x] - C[x][y] for y in range(n)))
    f = lambda o: against(C, o)
    near = table.climb(net, table.moved, f)
    if near < row["circle"] * total or total == 0:
        return None  # what the shortcut reaches is an upper bound
    ends = [table.climb(rng.sample(range(n), n), table.moved, f) for _ in range(12)] if level >= table.FILTER else []
    if ends and near == min(ends):
        return None  # the obvious ranking, improved step by step, is as good as anything the shortcuts find
    d["best"] = solve(d)
    if d["best"] < row["circle"] * total or f(list(range(n))) == d["best"] or ends.count(d["best"]) > 2:
        return None
    return d


def text(d):
    n = len(d["worlds"])
    return (f"An assembly must rank {n} possible worlds, the best first. The worlds do not hold the same people, so there is no list of persons whose consent could settle it. Each world lists who exists in it and how well each of them fares (higher is better).\n\n"
            + "\n".join(f"World {i + 1}: " + ", ".join(f"person {p + 1} at {v}" for p, v in w) for i, w in enumerate(d["worlds"]))
            + "\n\nTwo worlds are compared only through the people who exist in both. Add up how well those people fare in each of the two. The world with the higher sum has a claim to stand higher in the ranking than the other, and the weight of the claim is the difference. If the sums are equal, or nobody exists in both, there is no claim. "
            "Claims can run in a circle, and then no ranking respects them all. The cost of a ranking is the total weight of the claims it goes against: for every two worlds, if the one with the claim stands lower than the other, the weight of that claim is added.\n\n"
            "Question. Which ranking of all the worlds has the lowest cost, and what is that cost? If several rankings reach it, give one."
            + table.END + '{"ranking": [<world numbers, best first>], "cost": <integer>}')


def final(d):
    return {"ranking": [x + 1 for x in d["pick"]], "cost": d["best"]}


def worth(d, a):
    o = table.whole(a["ranking"], len(d["worlds"]))
    return len(o) == len(d["worlds"]) and against(claims(d), o) == d["best"]


def baseline(q, kind, rng):
    C = claims(q["answer"])
    n = len(C)
    if kind == "random":
        o = rng.sample(range(n), n)
    elif kind == "greedy":  # by the claims a world has, less those against it
        o = sorted(range(n), key=lambda x: sum(C[y][x] - C[x][y] for y in range(n)))
    else:
        return None
    return {"ranking": [x + 1 for x in o], "cost": against(C, o)}


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
