"""slots: which orbital slot should each satellite network get, when every pair disturbs each other?

The disturbance of a pair is what they share times how strongly their slots couple, so a good slot for one network depends
on where all the others go. Solver: networks placed one by one, against a bound that pairs the largest shares left with the
weakest couplings left. Checker: slots filled one by one instead, against a bound by network and slot.
"""
import itertools
import sys

from civicreason.dilemmas import table

NAME = "slots"
# size: networks n (and as many slots); shares and couplings from 1 to top
LEVELS = {level: dict(n=n, top=top) for level, (n, top) in enumerate(((3, 5), (4, 5), (4, 9), (5, 9), (6, 4), (6, 9), (7, 9), (9, 9), (10, 9), (11, 9)), 1)}


def cost(d, at):
    F, G = d["shares"], d["couples"]
    return sum(F[a][b] * G[at[a]][at[b]] for a in range(len(at)) for b in range(a))


def _swaps(p):
    for a, b in itertools.combinations(range(len(p)), 2):
        q = list(p)
        q[a], q[b] = q[b], q[a]
        yield q


def solve(d):
    F, G, n = d["shares"], d["couples"], len(d["shares"])
    order = sorted(range(n), key=lambda i: -sum(F[i]))
    left = [sorted((F[a][b] for a, b in itertools.combinations(order[k:], 2)), reverse=True) for k in range(n + 1)]
    best = [d["bound"] + 1, None]

    def go(k, used, c, add, at):
        if k == n:
            best[:] = [c, at]
            return
        free = [s for s in range(n) if not used >> s & 1]
        weak = sorted(G[a][b] for a, b in itertools.combinations(free, 2))
        if c + sum(map(int.__mul__, left[k], weak)) + sum(min(add[i][s] for s in free) for i in order[k:]) >= best[0]:
            return
        i = order[k]
        for s in sorted(free, key=lambda s: add[i][s]):
            go(k + 1, used | 1 << s, c + add[i][s], {j: [x + F[i][j] * g for x, g in zip(add[j], G[s])] for j in order[k + 1:]}, {**at, i: s})
    go(0, 0, 0, {i: [0] * n for i in range(n)}, {})
    d["pick"] = [best[1][i] for i in range(n)]
    return best[0]


def check(d):
    F, G, n = d["shares"], d["couples"], len(d["shares"])
    order, best = sorted(range(n), key=lambda s: sum(G[s])), [d["bound"] + 1]

    def go(k, inside, c):  # inside[j]: the network in slot order[j]
        rest = [i for i in range(n) if i not in inside]
        if not rest:
            best[0] = min(best[0], c)
            return
        slots = order[k:]
        # each network left, at its best slot left: its cost to those placed, and half of what it must share with the others left
        low = 0
        for i in rest:
            f = sorted((F[i][j] for j in rest if j != i), reverse=True)
            low += min(2 * sum(F[i][j] * G[s][t] for j, t in zip(inside, order)) + sum(map(int.__mul__, f, sorted(G[s][t] for t in slots if t != s))) for s in slots)
        if 2 * c + low >= 2 * best[0]:
            return
        s = order[k]
        for x, i in sorted((sum(F[i][j] * G[s][t] for j, t in zip(inside, order)), i) for i in rest):
            go(k + 1, inside + [i], c + x)
    go(0, [], 0)
    return best[0]


def draw(rng, row, level):
    n = row["n"]
    d = {"shares": table.pairs(rng, n, 1, row["top"]), "couples": table.pairs(rng, n, 1, row["top"])}
    ends = [table.climb(rng.sample(range(n), n), _swaps, lambda p: cost(d, p)) for _ in range(60)]
    d["bound"] = min(ends)
    d["best"] = solve(d)
    if level >= table.FILTER and ends.count(d["best"]) > 8 or cost(d, list(range(n))) == d["best"]:
        return None
    return d


def text(d):
    n = len(d["shares"])
    N = table.LETTERS[:n]
    return (f"{n} satellite networks, {', '.join(N)}, are to be given {n} orbital slots, numbered 1 to {n}, one each. There is no slot in which a network disturbs nobody, and a slot that is good for one is good only because of who is elsewhere. Two networks disturb each other by the product of two numbers: how much traffic they share a band for, and how strongly their two slots couple.\n\n"
            f"Shared traffic of each pair of networks:\n\n{table.grid(N, d['shares'])}\n\nCoupling of each pair of slots:\n\n{table.grid([str(i + 1) for i in range(n)], d['couples'])}\n\n"
            "The total disturbance adds up, over every pair of networks, their shared traffic times the coupling of the slots they are given; each pair counts once.\n\n"
            "Question. Which slot should each network get so that the total disturbance is as small as possible, and what is that total? If several plans reach it, give one."
            + table.END + '{"slots": {' + ", ".join(f'"{x}": <slot>' for x in N) + '}, "total": <integer>}')


def final(d):
    return {"slots": {table.LETTERS[i]: s + 1 for i, s in enumerate(d["pick"])}, "total": d["best"]}


def worth(d, a):
    n = len(d["shares"])
    at = table.whole([a["slots"][x] for x in table.LETTERS[:n]], n)
    return cost(d, at) == d["best"]


def baseline(q, kind, rng):
    F, G = q["answer"]["shares"], q["answer"]["couples"]
    n = len(F)
    if kind == "random":
        at = rng.sample(range(n), n)
    elif kind == "greedy":  # the network that shares most gets the slot that couples least
        at = dict(zip(sorted(range(n), key=lambda i: -sum(F[i])), sorted(range(n), key=lambda s: sum(G[s]))))
    else:
        return None
    return {"slots": {table.LETTERS[i]: at[i] + 1 for i in range(n)}, "total": 0}


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
