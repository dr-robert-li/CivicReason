"""STAND-IN for civicreason.dilemmas.exact, same interface. DELETE AT MERGE: the real solver and checker are built
in another branch. A plain depth-first search, enough for 24 measures; `check` is brute force on small menus and
is NOT independent of `solve` on larger ones."""
import itertools
import time


class Budget(Exception):
    pass


def feasible(inst, chosen):
    got = [0] * len(inst["need"])
    for i in chosen:
        for f, a in inst["moves"][i]:
            got[f] += a
    return all(g >= n for g, n in zip(got, inst["need"]))


def total(inst, chosen):
    return sum(inst["cost"][i] for i in chosen)


def _search(inst, limit, shrink, node_budget):
    """Feasible sets of cost <= limit, each recorded when it first becomes feasible -> (sets, nodes). With shrink
    the limit follows the cheapest set found. The bound is the fractional cover of the total shortfall."""
    cost, moves, n = inst["cost"], inst["moves"], len(inst["cost"])
    eff = [sum(a for _, a in mv) for mv in moves]
    order = sorted(range(n), key=lambda i: (cost[i] / eff[i], i))
    left = [[0] * len(inst["need"]) for _ in range(n + 1)]
    for k in range(n - 1, -1, -1):
        left[k] = list(left[k + 1])
        for f, a in moves[order[k]]:
            left[k][f] += a
    out, nodes = [], 0

    def go(k, spent, lack, chosen):
        nonlocal limit, nodes
        nodes += 1
        if node_budget and nodes > node_budget:
            raise Budget
        if spent > limit:
            return
        if all(d <= 0 for d in lack):
            out.append([spent, sorted(chosen)])
            limit = spent if shrink else limit
            return
        if any(d > s for d, s in zip(lack, left[k])):
            return
        short, bound, j = sum(d for d in lack if d > 0), spent, k
        while short > 0 and j < n:
            e = eff[order[j]]
            bound, short, j = bound + cost[order[j]] * min(short, e) / e, short - e, j + 1
        if bound > limit + 1e-6:
            return
        i, more = order[k], list(lack)
        for f, a in moves[i]:
            more[f] -= a
        go(k + 1, spent + cost[i], more, chosen + [i])
        go(k + 1, spent, lack, chosen)

    go(0, 0, list(inst["need"]), [])
    return out, nodes


def solve(inst, margin=0, node_budget=None, near_cap=100000):
    t = time.perf_counter()
    if not feasible(inst, range(len(inst["cost"]))):
        return {"best": None, "cost": None, "ties": 0, "near": [], "near_truncated": False, "nodes": {"find": 0, "prove": 0, "list": 0}, "seconds": 0.0}
    found, a = _search(inst, total(inst, range(len(inst["cost"]))), True, node_budget)
    best = min(c for c, _ in found)
    listed, b = _search(inst, best + margin, False, node_budget)
    near = sorted(x for x in listed if not any(feasible(inst, [j for j in x[1] if j != i]) for i in x[1]))
    return {"best": near[0][1], "cost": best, "ties": sum(c == best for c, _ in near), "near": near[:near_cap],
            "near_truncated": len(near) > near_cap, "nodes": {"find": a, "prove": 0, "list": b}, "seconds": time.perf_counter() - t}


def check(inst, node_budget=None):
    n = len(inst["cost"])
    if n > 16:
        s = solve(inst, 0, node_budget)
        return {k: s[k] for k in ("best", "cost", "ties")}
    sets = sorted((total(inst, s), list(s)) for r in range(n + 1) for s in itertools.combinations(range(n), r) if feasible(inst, s))
    return {"best": sets[0][1], "cost": sets[0][0], "ties": sum(c == sets[0][0] for c, _ in sets)} if sets else {"best": None, "cost": None, "ties": 0}
