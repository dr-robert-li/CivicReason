"""rescue: every payment between states and banks is frozen; what is the least public money that gets everyone paid?

A party pays only when it can pay all it owes, so one well-placed grant can do the work of several, and the parties that
need most are not the ones to help first: equal grants waste money. Solver: the least money for every set of parties that
has paid. Checker: the cheapest route from nobody paid to everybody paid, by the set reached next at least cost.
"""
import heapq
import sys

from civicreason.dilemmas import table

NAME = "rescue"
# size: parties n, creditors of each party deg, amounts from lo to hi
LEVELS = {level: dict(n=n, deg=deg, lo=3, hi=9 if level > 2 else 60) for level, (n, deg) in enumerate(((2, 1), (3, 1), (4, 1), (4, 2), (5, 3), (7, 3), (8, 4), (15, 9), (18, 11), (22, 15)), 1)}


def _short(d):
    """What each party lacks before anyone has paid, and what it is owed by whom."""
    n = len(d["cash"])
    lack = [sum(v for a, _, v in d["debts"] if a == i) - d["cash"][i] for i in range(n)]
    return lack, [[(a, v) for a, b, v in d["debts"] if b == i] for i in range(n)]


def solve(d):
    lack, owed = _short(d)
    n, h = len(lack), len(lack) // 2
    low = [[sum(v for a, v in owed[i] if a < h and m >> a & 1) for m in range(1 << h)] for i in range(n)]
    high = [[sum(v for a, v in owed[i] if a >= h and m >> a - h & 1) for m in range(1 << n - h)] for i in range(n)]
    best = [10 ** 9] * (1 << n)
    best[0] = 0
    for m in range((1 << n) - 1):
        c, x, y = best[m], m & (1 << h) - 1, m >> h
        for i in range(n):
            k = m | 1 << i
            if k != m:
                g = lack[i] - low[i][x] - high[i][y]
                v = c + g if g > 0 else c
                if v < best[k]:
                    best[k] = v
    return best[-1]


def check(d):
    lack, owed = _short(d)
    n, full = len(lack), (1 << len(lack)) - 1
    need = [[(1 << a, v) for a, v in owed[i]] for i in range(n)]
    dist, done, heap = {0: 0}, set(), [(0, 0)]
    while heap:
        c, m = heapq.heappop(heap)
        if m == full:
            return c
        if m in done:
            continue
        done.add(m)
        gaps = [(max(0, lack[i] - sum(v for a, v in need[i] if m & a)), i) for i in range(n) if not m >> i & 1]
        free = [i for g, i in gaps if g == 0]  # whoever can pay at once costs nothing and only helps
        for g, i in ([(0, free[0])] if free else gaps):
            k = m | 1 << i
            if k not in done and c + g < dist.get(k, 10 ** 9):
                dist[k] = c + g
                heapq.heappush(heap, (c + g, k))


def _run(d, key):
    """Help one party after another by a rule; the grants."""
    lack, owed = _short(d)
    paid, grants = set(), [0] * len(lack)
    while len(paid) < len(lack):
        gap = {i: max(0, lack[i] - sum(v for a, v in owed[i] if a in paid)) for i in range(len(lack)) if i not in paid}
        i = min(gap, key=lambda i: (gap[i] > 0, key(i, gap[i])))
        grants[i] = gap[i]
        paid.add(i)
    return grants


def draw(rng, row, level):
    n = row["n"]
    debts = [[i, b, rng.randint(row["lo"], row["hi"])] for i in range(n) for b in sorted(rng.sample([x for x in range(n) if x != i], row["deg"]))]
    owe, due = ([sum(x[2] for x in debts if x[side] == i) for i in range(n)] for side in (0, 1))
    if min(due) == 0:
        return None
    d = {"debts": debts, "cash": [o - min(o, max(1, round(u * rng.uniform(.55, .95)))) for o, u in zip(owe, due)]}
    d["best"] = solve(d)
    if level >= table.FILTER:
        rules = [_run(d, lambda i, g: g), _run(d, lambda i, g: g / owe[i]), _run(d, lambda i, g: g - owe[i])]
        if any(sum(g) == d["best"] for g in rules) or sum(sum(_run(d, lambda i, g: g * (1 + rng.random()))) == d["best"] for _ in range(200)) > 2:
            return None
    return d


def text(d):
    n = len(d["cash"])
    N = table.LETTERS[:n]
    return (f"{n} states and banks owe one another money, and every payment is frozen, because each waits for the others. A common fund can break the freeze. Whatever it does, some will be helped with public money and others not. Amounts are in billions.\n\n"
            "Cash in hand: " + ", ".join(f"{N[i]} {c}" for i, c in enumerate(d["cash"])) + ".\nDebts:\n" + "\n".join(f"- {N[i]} owes " + ", ".join(f"{v} to {N[b]}" for a, b, v in d["debts"] if a == i) + "." for i in range(n))
            + "\n\nA party pays nothing until it holds enough to pay all its own debts in full; then it pays all of them at once. What it holds is its cash, any grant from the fund, and the payments it has received. A payment received can be used at once. The fund fixes the grant to each party at the start; a grant is never paid back.\n\n"
            "Question. What grants of the least total make every party pay in the end, and what is that total? If several sets of grants reach it, give one. Leave out parties that get nothing."
            + table.END + '{"grants": {"<letter>": <amount>, ...}, "total": <integer>}')


def final(d):
    g = _back(d)
    return {"grants": {table.LETTERS[i]: v for i, v in enumerate(g) if v}, "total": d["best"]}


def _back(d):
    """Grants that reach the best total: the cheapest route again, this time remembered."""
    lack, owed = _short(d)
    n, full = len(lack), (1 << len(lack)) - 1
    dist, back, done, heap = {0: 0}, {}, set(), [(0, 0)]
    while heap:
        c, m = heapq.heappop(heap)
        if m == full:
            break
        if m in done:
            continue
        done.add(m)
        gaps = [(max(0, lack[i] - sum(v for a, v in owed[i] if m >> a & 1)), i) for i in range(n) if not m >> i & 1]
        free = [x for x in gaps if x[0] == 0]
        for g, i in free[:1] or gaps:
            k = m | 1 << i
            if k not in done and c + g < dist.get(k, 10 ** 9):
                dist[k], back[k] = c + g, (m, i, g)
                heapq.heappush(heap, (c + g, k))
    out = [0] * n
    while full:
        full, i, g = back[full]
        out[i] = g
    return out


def worth(d, a):
    n = len(d["cash"])
    who = table.letters(list(a["grants"]), n)
    given = list(a["grants"].values())
    if not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in given):
        return False
    hold = list(d["cash"])
    for i, v in zip(who, given):
        hold[i] += v
    owe, paid = [sum(v for x, _, v in d["debts"] if x == i) for i in range(n)], set()
    while (new := [i for i in range(n) if i not in paid and hold[i] >= owe[i]]):
        paid.update(new)
        for x, b, v in d["debts"]:
            if x in new:
                hold[b] += v
    return len(paid) == n and sum(given) == d["best"]


def baseline(q, kind, rng):
    if kind not in ("random", "greedy"):
        return None
    g = _run(q["answer"], (lambda i, g: rng.random()) if kind == "random" else (lambda i, g: g))  # greedy: whoever lacks least comes next
    return {"grants": {table.LETTERS[i]: v for i, v in enumerate(g) if v}, "total": sum(g)}


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
