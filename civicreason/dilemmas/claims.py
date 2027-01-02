"""claims: two powers claim the sites of a moon in turn; which first claim is best, and how far does it put the first ahead?

First come, first served treats both alike and still favours one of them. A bonus belongs to one side only, so that a site
can be worth taking to hold a pair or to break one, and the game does not fall apart into single sites. Solver: every
position, by what the side to move still gains on the other. Checker: from full boards back to the empty one, counting
only finished boards.
"""
import sys

from civicreason.dilemmas import table

NAME = "claims"
# size: sites n, pairs with a bonus
LEVELS = {level: dict(n=n, pairs=p) for level, (n, p) in enumerate(((2, 1), (3, 0), (3, 1), (5, 3), (5, 5), (6, 6), (7, 7), (10, 24), (12, 38), (14, 50)), 1)}
_bits = lambda m: [i for i in range(m.bit_length()) if m >> i & 1]


def _gain(d, side, i, mine):
    return d["worth"][side][i] + sum(v for w, a, b, v in d["bonus"] if w == side and (a == i and mine >> b & 1 or b == i and mine >> a & 1))


def solve(d):
    n = len(d["worth"][0])
    full, seen = (1 << n) - 1, {}
    M = [[[0] * n for _ in range(n)] for _ in range(2)]
    for w, a, b, v in d["bonus"]:
        M[w][a][b] = M[w][b][a] = v

    def go(mine, other, side):
        if mine | other == full:
            return 0
        if (mine, other) not in seen:
            own = _bits(mine)
            seen[mine, other] = max(d["worth"][side][i] + sum(M[side][i][j] for j in own) - go(other, mine | 1 << i, 1 - side) for i in _bits(full & ~(mine | other)))
        return seen[mine, other]
    firsts = [d["worth"][0][i] - go(0, 1 << i, 1) for i in range(n)]
    return [max(firsts), [i for i, v in enumerate(firsts) if v == max(firsts)]]


def check(d):
    n = len(d["worth"][0])
    size, half = 1 << n, (n + 1) // 2
    total = [[0] * size, [0] * size]
    for side in (0, 1):
        for m in range(1, size):
            i = m.bit_length() - 1
            total[side][m] = total[side][m ^ 1 << i] + _gain(d, side, i, m ^ 1 << i)
    by = [[] for _ in range(n + 1)]
    for m in range(size):
        by[m.bit_count()].append(m)
    layer = {(m, size - 1 ^ m): total[0][m] - total[1][size - 1 ^ m] for m in by[half]}
    for t in range(n - 1, 0, -1):  # t sites are taken; Red has moved when t is odd
        red, new = (t + 1) // 2, {}
        for r in by[red]:
            for b in by[t - red]:
                if not r & b:
                    free = _bits(size - 1 & ~(r | b))
                    new[r, b] = max(layer[r | 1 << i, b] for i in free) if t % 2 == 0 else min(layer[r, b | 1 << i] for i in free)
        layer = new
    top = max(layer.values())
    return [top, [i for i in range(n) if layer[1 << i, 0] == top]]


def draw(rng, row, level):
    n, links = row["n"], []
    spots = [(a, b) for b in range(n) for a in range(b)]
    for k, (a, b) in enumerate(rng.sample(spots, row["pairs"])):
        links.append([k % 2, a, b, rng.randint(4, 9)])
    d = {"worth": [[rng.randint(3, 6) for _ in range(n)] for _ in range(2)], "bonus": sorted(links)}

    def play(rule):
        held, ahead, first = [0, 0], 0, None
        for t in range(n):
            side = t % 2
            i = max(_bits((1 << n) - 1 & ~(held[0] | held[1])), key=lambda i: rule(side, i, held))
            first = i if first is None else first
            ahead += (-1) ** side * _gain(d, side, i, held[side])
            held[side] |= 1 << i
        return ahead, first
    d["best"] = solve(d)
    if len(d["best"][1]) > 1 and level > 2:
        return None
    if level >= 4:
        for rule in (lambda s, i, h: _gain(d, s, i, h[s]), lambda s, i, h: _gain(d, s, i, h[s]) + _gain(d, 1 - s, i, h[1 - s]),
                     lambda s, i, h: d["worth"][s][i] + sum(v for _, a, b, v in d["bonus"] if i in (a, b))):
            ahead, first = play(rule)
            if ahead == d["best"][0] or first in d["best"][1]:
                return None
    return d


def text(d):
    n = len(d["worth"][0])
    N = table.LETTERS[:n]
    line = lambda side: ", ".join(f"{N[a]}{N[b]} {v}" for w, a, b, v in d["bonus"] if w == side) or "none"
    return (f"Two powers, Red and Blue, claim {n} sites on a moon that nobody owns. The rule is first come, first served, the same for both, and it still favours one of them. They take turns, Red first, and each turn claims one site that is still free, until none is left. A site may be worth more to one than to the other.\n\n"
            "| Site | Worth to Red | Worth to Blue |\n|---|---|---|\n" + "\n".join(f"| {N[i]} | {d['worth'][0][i]} | {d['worth'][1][i]} |" for i in range(n))
            + f"\n\nSome pairs of sites carry a bonus for one of the two powers only, which gets it if it holds both sites of the pair. The other power can stop that by taking one of them, but gets no bonus for it.\nBonuses for Red: {line(0)}.\nBonuses for Blue: {line(1)}.\n\n"
            "A power's result is the worth to it of the sites it holds plus its bonuses. Each power wants its own result minus the other's to be as large as possible, knows all these figures, and always plays its best.\n\n"
            "Question. Which site should Red claim first, and what is Red's result minus Blue's at the end if both play their best? (It may be negative.) If several first claims are equally good, give one."
            + table.END + '{"first": "<letter>", "margin": <integer>}')


def final(d):
    return {"first": table.LETTERS[d["best"][1][0]], "margin": d["best"][0]}


def worth(d, a):
    return table.letters([a["first"]], len(d["worth"][0]))[0] in d["best"][1] and a["margin"] == d["best"][0] and not isinstance(a["margin"], bool)


def baseline(q, kind, rng):
    n = len(q["answer"]["worth"][0])
    return {"first": table.LETTERS[rng.randrange(n)], "margin": rng.randint(-9, 9)} if kind == "random" else None


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
