"""exact: the cheapest set of measures that brings every figure to its need, proved, and checked a second way.

An instance is {"cost": [...], "moves": [[[figure, amount], [figure, amount]], ...], "need": [...]}: every measure
adds a positive whole amount to two different figures, and a set of measures is feasible when every figure gains
at least its need. `solve` is a depth-first search that takes the measures figure by figure, each one in or out,
and cuts a branch when what is spent plus a floor on what is still to be spent passes the limit; the floor is also
what tells it that the measures still to come cannot close a figure. `check` shares no code with it: it keeps, for
every vector of amounts still missing, the cheapest way to have reached it, measure after measure. Both are exact:
they prove the cheapest cost and count the sets that reach it.
"""
import time

INF = float("inf")
RISE = 100  # solve starts its limit at the floor on the cost and raises it by 1/RISE of the floor until a set is found
CLIMB = 400  # the same for the ceiling of check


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


def _figure_by_figure(cost, moves):
    """The measures in the order the search takes them: all those on the figure that the fewest measures not yet
    placed touch, cheapest per unit of effect first, then the same again among the measures that are left."""
    todo, order = list(range(len(cost))), []
    while todo:
        touch = {}
        for j in todo:
            for figure, _ in moves[j]:
                touch[figure] = touch.get(figure, 0) + 1
        figure = min(touch, key=lambda f: (touch[f], f))
        group = [j for j in todo if figure in (moves[j][0][0], moves[j][1][0])]
        order += sorted(group, key=lambda j: (cost[j] / (moves[j][0][1] + moves[j][1][1]), j))
        todo = [j for j in todo if j not in group]
    return order


def _floors(rows, need):
    """floor[p][i][r]: the least that rows p, p+1, ... can charge figure i to add r to it (INF if they cannot add r).

    `rows` are (figure, amount, figure, amount, cost). A row charges its cost to its two figures in proportion to
    the two amounts. A set that closes every figure is charged its whole cost, and its rows on figure i add at
    least what i is missing, so the floors of the figures add up to a floor on the cost of any such set.
    """
    floor = [None] * len(rows) + [[[0] + [INF] * r for r in need]]
    for p in range(len(rows) - 1, -1, -1):
        a, x, b, y, c = rows[p]
        floor[p] = list(floor[p + 1])  # the figures row p does not touch keep their list
        for i, amount, part in ((a, x, c * x // (x + y)), (b, y, c - c * x // (x + y))):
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
    order = _figure_by_figure(inst["cost"], inst["moves"])
    rows = [(*inst["moves"][j][0], *inst["moves"][j][1], inst["cost"][j]) for j in order]
    floor = _floors(rows, need)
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
                limit, at_best, cut = spent, nodes, False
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
        limit, shrink, top, cut = cheapest + margin, False, None, False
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
    cost that reaches it, how many sets do so at that cost, and one of them. An entry is dropped when its cost plus
    the least the later measures must still cost is over a ceiling; for that least cost each figure is taken alone
    and a measure charges its cost to its two figures in proportion to its two amounts. The ceiling starts at that
    least cost for the whole instance and rises until the table comes out non-empty: every set within the ceiling
    is then in it. Raises Budget when more than `node_budget` table entries have been made.
    """
    cost, moves, n = inst["cost"], inst["moves"], len(inst["cost"])
    need = tuple(max(0, r) for r in inst["need"])
    order = sorted(range(n), key=lambda j: (sorted(figure for figure, _ in moves[j]), j))
    # least[step][i][r]: the least that the measures from `step` on can charge figure i for an amount r
    least = [None] * n + [[[0] + [INF] * r for r in need]]
    for step in range(n - 1, -1, -1):
        (a, x), (b, y) = moves[order[step]]
        to_a = cost[order[step]] * x // (x + y)
        least[step] = list(least[step + 1])
        for i, amount, part in ((a, x, to_a), (b, y, cost[order[step]] - to_a)):
            later = least[step + 1][i]
            least[step][i] = [min(later[r], part + later[max(0, r - amount)]) for r in range(need[i] + 1)]
    ceiling = sum(least[0][i][r] for i, r in enumerate(need))
    made = 0
    while ceiling < INF:
        table = {need: (0, 1, 0)}  # missing -> (cost, sets at that cost, one of them as bits, measure 0 the highest)
        for step, j in enumerate(order):
            (a, x), (b, y) = moves[j]
            bit, later = 1 << (n - 1 - j), least[step + 1]
            after = {}
            for missing, (spent, ways, members) in table.items():
                for new, entry in ((missing, (spent, ways, members)), (None, (spent + cost[j], ways, members | bit))):
                    if new is None:  # the measure is taken
                        if not missing[a] and not missing[b]:
                            continue
                        new = list(missing)
                        new[a], new[b] = max(0, missing[a] - x), max(0, missing[b] - y)
                        new = tuple(new)
                    if entry[0] + sum(later[i][r] for i, r in enumerate(new)) > ceiling:
                        continue
                    old = after.get(new)
                    if old is not None and old[0] == entry[0]:  # a tie: count both, keep the first in list order
                        entry = (old[0], old[1] + entry[1], max(old[2], entry[2]))
                    if old is None or entry[0] <= old[0]:
                        after[new] = entry
            made += len(after)
            if node_budget is not None and made > node_budget:
                raise Budget(made)
            table = after
        if table:
            (spent, ways, members), = table.values()
            return {"best": [j for j in range(n) if members >> (n - 1 - j) & 1], "cost": spent, "ties": ways}
        ceiling += max(1, ceiling // CLIMB)
    return {"best": None, "cost": None, "ties": 0}
