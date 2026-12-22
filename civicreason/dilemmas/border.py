"""border: a federation breaks up into two states of equal size; which border cuts the least?

Every pair of districts is tied, so every border cuts something, and the equal split itself is what forces some of the cuts.
Solver: depth first, a district at a time, against the least each later district must still add. Checker: the same count
from the other end, written as pairs kept together, with another bound and another order of the districts.
"""
import sys

from civicreason.dilemmas import table

NAME = "border"
# size: districts n, strength of a tie from lo to hi
LEVELS = {level: dict(n=n, lo=1, hi=hi) for level, (n, hi) in enumerate(((4, 9), (6, 9), (8, 9), (8, 20), (10, 9), (12, 9), (18, 9), (22, 9), (26, 9), (28, 9)), 1)}


def cut(M, side):
    side = set(side)
    return sum(M[a][b] for a in side for b in range(len(M)) if b not in side)


def solve(d):
    M = d["ties"]
    n, half = len(M), len(M) // 2
    order = sorted(range(n), key=lambda i: -sum(M[i]))
    K = [[M[a][b] for b in order] for a in order]
    best = [d["bound"], None]

    def go(i, left, a, c, to_left, to_right):
        if c + sum(map(min, to_left[i:], to_right[i:])) > best[0] or (best[1] is not None and c + sum(map(min, to_left[i:], to_right[i:])) >= best[0]):
            return
        if i == n:
            best[:] = [c, left]
            return
        for side in ((0, 1) if to_right[i] <= to_left[i] else (1, 0)):
            if side == 0 and a < half:
                go(i + 1, left + (i,), a + 1, c + to_right[i], [x + y for x, y in zip(to_left, K[i])], to_right)
            elif side == 1 and i and i - a < half:
                go(i + 1, left, a, c + to_left[i], to_left, [x + y for x, y in zip(to_right, K[i])])
    go(0, (), 0, 0, [0] * n, [0] * n)
    d["pick"] = sorted(order[i] for i in best[1])
    return best[0]


def check(d):
    """The most that can be kept together, by taking the districts as listed. Bound: a later district keeps at most its ties to
    the better side so far and its strongest ties to as many later ones as can still join it."""
    M = d["ties"]
    n, half, total = len(M), len(M) // 2, sum(map(sum, d["ties"])) // 2
    best = [total - d["bound"] - 1]
    # rest[i][j]: half of the strongest half - 1 ties of j to districts from i on
    rest = [[0] * n for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(i, n):
            rest[i][j] = sum(sorted((M[j][k] for k in range(i, n) if k != j), reverse=True)[:half - 1])

    def go(i, a, kept, A, B):
        if i == n:
            best[0] = max(best[0], kept)
            return
        if 2 * (kept + sum(map(max, A[i:], B[i:]))) + sum(rest[i][i:]) <= 2 * best[0]:
            return
        row = M[i]
        opts = []
        if a < half:
            opts.append((A[i], 0))
        if i and i - a < half:
            opts.append((B[i], 1))
        for gain, side in sorted(opts, reverse=True):
            if side == 0:
                go(i + 1, a + 1, kept + gain, list(map(int.__add__, A, row)), B)
            else:
                go(i + 1, a, kept + gain, A, list(map(int.__add__, B, row)))
    go(0, 0, 0, [0] * n, [0] * n)
    return total - best[0]


def draw(rng, row, level):
    n = row["n"]
    d = {"ties": table.pairs(rng, n, row["lo"], row["hi"])}
    M, half = d["ties"], n // 2

    def swaps(s):
        for a in s:
            for b in range(n):
                if b not in s:
                    yield (s - {a}) | {b}

    def climb(s):
        D = [sum(M[i][j] for j in range(n) if (j in s) != (i in s)) - sum(M[i][j] for j in range(n) if (j in s) == (i in s)) for i in range(n)]
        while True:
            g, a, b = max((D[a] + D[b] - 2 * M[a][b], a, b) for a in s for b in range(n) if b not in s)
            if g <= 0:
                return cut(M, s)
            s = (s - {a}) | {b}
            D = [sum(M[i][j] if (j in s) != (i in s) else -M[i][j] for j in range(n)) for i in range(n)]
    ends = [climb(frozenset(rng.sample(range(n), half))) for _ in range(30)]
    d["bound"] = min(ends)
    if level >= table.FILTER and ends.count(d["bound"]) > 1:
        return None  # two of 30 climbs end at the same border, so it is easy to find or not the best; either way, draw again
    d["best"] = solve(d)
    return d


def text(d):
    n = len(d["ties"])
    N = table.LETTERS[:n]
    return (f"A federation of {n} districts of equal population, {', '.join(N)}, is breaking up into two states of {n // 2} districts each. Families, water and trade tie every pair of districts, so any border will part some of them. Strength of the tie between each pair:\n\n"
            f"{table.grid(N, d['ties'])}\n\nThe border cuts a tie if its two districts end up in different states. The states need not be connected on the map.\n\n"
            f"Question. Which {n // 2} districts should form the state that contains {N[0]}, so that the total strength of the ties cut is as small as possible, and what is that total? If several borders reach it, give one."
            + table.END + '{"state": ["<letter>", ...], "cut": <integer>}')


def final(d):
    s = d["pick"] if 0 in d["pick"] else [i for i in range(len(d["ties"])) if i not in d["pick"]]
    return {"state": [table.LETTERS[i] for i in s], "cut": d["best"]}


def worth(d, a):
    s = table.letters(a["state"], len(d["ties"]))
    return 2 * len(s) == len(d["ties"]) and cut(d["ties"], s) == d["best"]


def baseline(q, kind, rng):
    M = q["answer"]["ties"]
    n = len(M)
    if kind == "random":
        s = rng.sample(range(n), n // 2)
    elif kind == "greedy":  # from the first district, add the one with the strongest ties to those inside
        s = [0]
        while 2 * len(s) < n:
            s.append(max((i for i in range(n) if i not in s), key=lambda i: sum(M[i][j] for j in s)))
    else:
        return None
    return {"state": [table.LETTERS[i] for i in s], "cut": cut(M, s)}


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
