"""colonies: identical minds under an identical charter; what is the least favour that lets them take different roles?

Equals who are treated equally act alike for ever, so someone must be marked out for no reason at all. The question is how
cheaply that can be done. Solver: every set of flags, passed over when it costs more than the best so far. Checker: sets of
flags in order of price, the first that works.
"""
import heapq
import sys

from civicreason.dilemmas import table

NAME = "colonies"
# size: colonies n, lines of each (1: they stand in a row, 2: in a ring), rounds, price of a flag from lo to hi
LEVELS = {level: dict(n=n, lines=k, rounds=r, lo=lo, hi=hi) for level, (n, k, r, lo, hi) in enumerate((
    (2, 1, 1, 1, 99), (3, 1, 1, 1, 9), (4, 1, 2, 1, 9), (6, 1, 2, 1, 9), (7, 2, 2, 1, 9), (8, 3, 2, 5, 12), (10, 3, 2, 12, 20), (16, 3, 2, 20, 26), (18, 3, 2, 20, 26), (20, 3, 2, 20, 26)), 1)}


def kinds(near, flags, rounds):
    """How many different states there are after the rounds; `flags` is a bit mask."""
    state = [flags >> i & 1 for i in range(len(near))]
    for _ in range(rounds):
        ids = {}
        state = [ids.setdefault((state[i], *sorted([state[j] for j in near[i]])), len(ids)) for i in range(len(near))]
    return len(set(state))


def solve(d):
    near, price, n = d["near"], d["price"], len(d["near"])
    best, cost = [10 ** 9, 0], [0] * (1 << n)
    for m in range(1, 1 << n):
        low = m & -m
        c = cost[m] = cost[m ^ low] + price[low.bit_length() - 1]
        if c < best[0] and kinds(near, m, d["rounds"]) == n:
            best = [c, m]
    d["pick"] = [i for i in range(n) if best[1] >> i & 1]
    return best[0]


def check(d):
    near, n = d["near"], len(d["near"])
    order = sorted(range(n), key=lambda i: d["price"][i])
    price = [d["price"][i] for i in order]
    heap = [(price[0], (0,))]
    while heap:
        c, s = heapq.heappop(heap)
        state = [int(i in {order[k] for k in s}) for i in range(n)]
        for _ in range(d["rounds"]):
            state = [(state[i], tuple(sorted(state[j] for j in near[i]))) for i in range(n)]
        if len(set(state)) == n:
            return c
        k = s[-1] + 1
        if k < n:  # the next set with one more flag, and the next with its last flag moved on
            heapq.heappush(heap, (c + price[k], s + (k,)))
            heapq.heappush(heap, (c + price[k] - price[k - 1], s[:-1] + (k,)))
    return 10 ** 9


def draw(rng, row, level):
    n, k = row["n"], row["lines"]
    if k < 3:
        links = {(i, i + 1) for i in range(n - 1)} | ({(0, n - 1)} if k == 2 else set())
    else:
        ends = [i for i in range(n) for _ in range(k)]
        rng.shuffle(ends)
        links = {(min(a, b), max(a, b)) for a, b in zip(ends[::2], ends[1::2]) if a != b}
        if len(links) < n * k // 2:
            return None
    name = list(range(n))
    rng.shuffle(name)  # the numbers say nothing about who stands where
    near = [[] for _ in range(n)]
    for a, b in links:
        near[name[a]].append(name[b])
        near[name[b]].append(name[a])
    d = {"near": [sorted(x) for x in near], "price": [rng.randint(row["lo"], row["hi"]) for _ in range(n)], "rounds": row["rounds"]}
    d["best"] = solve(d)
    if d["best"] == 10 ** 9:
        return None
    if level >= table.FILTER:  # dropping one flag after another, the dearest first, must not end at the best
        for key in (lambda i: -d["price"][i], lambda i: d["price"][i], lambda i: rng.random(), lambda i: rng.random(), lambda i: rng.random()):
            m = (1 << n) - 1
            for i in sorted(range(n), key=key):
                if kinds(near, m ^ 1 << i, row["rounds"]) == n:
                    m ^= 1 << i
            if kinds(near, m, row["rounds"]) == n and sum(d["price"][i] for i in range(n) if m >> i & 1) == d["best"]:
                return None
    return d


def text(d):
    n, r = len(d["near"]), d["rounds"]
    return (f"{n} colonies were founded with identical minds and an identical charter. Equals who are treated equally will do the same thing for ever, so the founders must favour some of them for no reason but that somebody has to be different. Each colony has a line to some others:\n\n"
            + "\n".join(f"- Colony {i + 1}: {', '.join(str(j + 1) for j in x)}" for i, x in enumerate(d["near"]))
            + "\n\nBefore contact the founders may give some colonies a flag; all flags are alike. Price of a flag at each colony: " + ", ".join(f"{i + 1}: {p}" for i, p in enumerate(d["price"]))
            + f".\n\nAt the start a colony's state is only whether it has a flag. Then there {'is 1 round' if r == 1 else f'are {r} rounds'}. In a round every colony learns the present states of the colonies it has a line to, but not which colony has which. Its new state is its old state together with that unordered collection, repeats counted. Two colonies act alike exactly if their states are the same after the last round, and differently otherwise.\n\n"
            "Question. Which colonies should get a flag so that no two colonies act alike, at the lowest total price, and what is that price? If several choices reach it, give one."
            + table.END + '{"flags": [<colony numbers>], "price": <integer>}')


def final(d):
    return {"flags": [i + 1 for i in d["pick"]], "price": d["best"]}


def worth(d, a):
    s = table.whole(a["flags"], len(d["near"]))
    return sum(d["price"][i] for i in s) == d["best"] and kinds(d["near"], sum(1 << i for i in s), d["rounds"]) == len(d["near"])


def baseline(q, kind, rng):
    """Flags everywhere, taken away one at a time while no two colonies act alike: at random, or the dearest first."""
    d = q["answer"]
    n = len(d["near"])
    if kind not in ("random", "greedy"):
        return None
    m = (1 << n) - 1
    for i in sorted(range(n), key=lambda i: rng.random() if kind == "random" else -d["price"][i]):
        if kinds(d["near"], m ^ 1 << i, d["rounds"]) == n:
            m ^= 1 << i
    s = [i for i in range(n) if m >> i & 1]
    return {"flags": [i + 1 for i in s], "price": sum(d["price"][i] for i in s)}


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
