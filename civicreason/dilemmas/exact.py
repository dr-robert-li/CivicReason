"""exact: the cheapest set of measures that brings every figure to its need, proved, and checked a second way.

An instance is {"cost": [...], "moves": [[[figure, amount], [figure, amount]], ...], "need": [...]}: every measure
adds a positive whole amount to two different figures, and a set of measures is feasible when every figure gains
at least its need. `solve` is a depth-first search that takes the measures in order of cost per unit of effect and
cuts a branch when what is spent plus a floor on what is still to be spent passes the limit. `check` shares nothing
with it: it sweeps the measures figure by figure and keeps, for every vector of amounts still missing, the cheapest
way to have reached it. Both are exact: they prove the cheapest cost and count the sets that reach it.
"""
import time

INF = float("inf")
RISE = 400  # the first pass starts at the floor on the cost and raises its limit by 1/RISE of it until a set is found


class Budget(Exception):
    """A search opened more nodes than its node_budget."""


def feasible(inst, chosen):
    """Whether the measures in `chosen` bring every figure to its need."""
    got = [0] * len(inst["need"])
    for j in set(chosen):
        for figure, amount in inst["moves"][j]:
            got[figure] += amount
    return all(g >= need for g, need in zip(got, inst["need"]))


def total(inst, chosen):
    """The cost of the measures in `chosen`."""
    return sum(inst["cost"][j] for j in set(chosen))


def _floors(rows, need, share):
    """floor[p][i][r]: the least that rows p, p+1, ... can charge figure i to add r to it (INF if they cannot add r).

    `rows` are (figure, amount, figure, amount, cost) and `share[p]` is the part of row p's cost charged to its
    first figure; the rest is charged to its second. A set that closes every figure is charged its whole cost, so
    the floors of the figures add up to a floor on the cost of any set that closes them all.
    """
    floor = [None] * len(rows) + [[[0] + [INF] * r for r in need]]
    for p in range(len(rows) - 1, -1, -1):
        a, x, b, y, c = rows[p]
        floor[p] = list(floor[p + 1])  # the figures row p does not touch keep their list
        for i, amount, part in ((a, x, share[p]), (b, y, c - share[p])):
            old = floor[p + 1][i]
            floor[p][i] = [0] + [min(old[r], part + old[max(0, r - amount)]) for r in range(1, need[i] + 1)]
    return floor


def _minimal(rows, need, picked):
    """Whether no measure can be taken out of the feasible set `picked` (positions in `rows`)."""
    got = [0] * len(need)
    for p in picked:
        a, x, b, y, _ = rows[p]
        got[a] += x
        got[b] += y
    return not any(got[a] - x >= need[a] and got[b] - y >= need[b] for a, x, b, y, _ in (rows[p] for p in picked))


def solve(inst, margin=0, node_budget=None, near_cap=100000):
    """The cheapest feasible set, how many sets tie with it, and every minimal feasible set within `margin` of it.

    Returns {"best", "cost", "ties", "near", "near_truncated", "nodes", "seconds"}. `best` is the cheapest set, the
    first in list order if several tie, or None if no set is feasible. `near` is [[cost, set], ...] in ascending
    order: every feasible set with cost <= cheapest + margin from which no measure can be taken out. If there are
    more than `near_cap` it holds the first `near_cap` and `near_truncated` is True; `ties` is exact either way.
    `nodes` counts search nodes up to the first cheapest set (find), from there to the end of the first pass
    (prove), and in the second pass that lists the near sets (list; 0 when margin is 0). Raises Budget when the
    three together pass `node_budget`.
    """
    started = time.perf_counter()
    need = [max(0, r) for r in inst["need"]]
    n, m = len(inst["cost"]), len(need)
    order = sorted(range(n), key=lambda j: (inst["cost"][j] / sum(amount for _, amount in inst["moves"][j]), j))
    rows = [(*inst["moves"][j][0], *inst["moves"][j][1], inst["cost"][j]) for j in order]
    floor = _floors(rows, need, [c * x // (x + y) for _, x, _, y, c in rows])
    budget = INF if node_budget is None else node_budget
    left, picked, found = list(need), [], []
    limit, shrink, nodes, cut, at_best = INF, True, 0, False, 0
    top, ties = None, 0  # the first set in (cost, set) order met in this pass, and how many sets have its cost

    def record(spent):
        """A minimal feasible set within the limit. In the first pass a cheaper one lowers the limit."""
        nonlocal limit, top, ties, cut, at_best
        entry = [spent, sorted(order[p] for p in picked)]
        if top is None or spent < top[0]:
            top, ties = entry, 0
            if shrink:
                limit, at_best = spent, nodes
                found.clear()
        top = min(top, entry)
        ties += spent == top[0]
        found.append(entry)
        if len(found) > max(2 * near_cap, near_cap + 1000):
            found.sort()
            del found[near_cap:]
            cut = True
            if not shrink and found:  # nothing dearer than the last one kept can be among the first near_cap
                limit = found[-1][0]

    def search(p, spent, rest):
        """Every way to go on from row p with `spent` spent and `rest` still missing over all figures."""
        nonlocal nodes
        for q in range(p, n):  # rows p..q-1 are left out, row q is taken
            nodes += 1
            if nodes > budget:
                raise Budget(nodes)
            least = spent
            for per_figure, r in zip(floor[q], left):
                least += per_figure[r]
            if least > limit:  # the floors only rise with q
                return
            a, x, b, y, c = rows[q]
            ra, rb = left[a], left[b]
            if not ra and not rb:
                continue
            na, nb = max(0, ra - x), max(0, rb - y)
            gain = ra - na + rb - nb
            picked.append(q)
            if gain == rest:
                if spent + c <= limit and _minimal(rows, need, picked):
                    record(spent + c)
            else:
                left[a], left[b] = na, nb
                search(q + 1, spent + c, rest - gain)
                left[a], left[b] = ra, rb
            picked.pop()

    low = sum(per_figure[r] for per_figure, r in zip(floor[0], need))
    if not sum(need):
        record(0)
    elif low < INF:  # then the whole menu is feasible, and the limit rises until a pass finds a set
        limit = low
        while top is None:
            search(0, 0, sum(need))
            limit += 0 if top else max(1, low // RISE)
    first = nodes
    if top is None:
        return {"best": None, "cost": None, "ties": 0, "near": [], "near_truncated": False,
                "nodes": {"find": 0, "prove": first, "list": 0}, "seconds": time.perf_counter() - started}
    (cheapest, best), tied = top, ties
    if margin > 0 and sum(need):
        found.clear()
        limit, shrink, top = cheapest + margin, False, None
        search(0, 0, sum(need))
        assert top == [cheapest, best] and ties == tied, "the two passes disagree on the cheapest sets"
    found.sort()
    cut = cut or len(found) > near_cap
    del found[near_cap:]
    return {"best": best, "cost": cheapest, "ties": tied, "near": found, "near_truncated": cut,
            "nodes": {"find": at_best, "prove": first - at_best, "list": nodes - first},
            "seconds": time.perf_counter() - started}


def check(inst, node_budget=None):
    """The cheapest feasible set, its cost and the number of sets with that cost, without a search tree.

    Returns {"best", "cost", "ties"}, `best` being the first cheapest set in list order (None if no set is
    feasible). The measures are taken figure by figure: first all those on figure 0, then the others on figure 1,
    and so on. After each measure a table holds, for every reachable vector of amounts still missing, the least
    cost that reaches it, how many sets do so at that cost, and one of them. A figure whose measures have all been
    taken must be missing nothing. Raises Budget when more than `node_budget` table entries have been made.
    """
    cost, moves, n = inst["cost"], inst["moves"], len(inst["cost"])
    need = tuple(max(0, r) for r in inst["need"])
    order = sorted(range(n), key=lambda j: (sorted(figure for figure, _ in moves[j]), j))
    last = {figure: step for step, j in enumerate(order) for figure, _ in moves[j]}
    made = 0
    table = {need: (0, 1, 0)}  # missing -> (cost, sets at that cost, one of them as bits, measure 0 the highest)
    for step, j in enumerate(order):
        (a, x), (b, y) = moves[j]
        bit = 1 << (n - 1 - j)
        after = dict(table)
        for missing, (spent, ways, members) in table.items():
            if not missing[a] and not missing[b]:
                continue
            new = list(missing)
            new[a], new[b] = max(0, missing[a] - x), max(0, missing[b] - y)
            new, entry = tuple(new), (spent + cost[j], ways, members | bit)
            old = after.get(new)
            if old is not None and old[0] == entry[0]:  # a tie: count both, keep the one first in list order
                entry = (old[0], old[1] + ways, max(old[2], members | bit))
            if old is None or entry[0] <= old[0]:
                after[new] = entry
        made += len(after)
        if node_budget is not None and made > node_budget:
            raise Budget(made)
        closed = [figure for figure in (a, b) if last[figure] == step]
        table = {missing: entry for missing, entry in after.items() if not any(missing[i] for i in closed)}
    if any(need[i] for i in range(len(need)) if i not in last):
        table = {}
    if not table:
        return {"best": None, "cost": None, "ties": 0}
    (spent, ways, members), = table.values()
    return {"best": [j for j in range(n) if members >> (n - 1 - j) & 1], "cost": spent, "ties": ways}
