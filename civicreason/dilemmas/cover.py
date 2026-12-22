"""The search item of the Dilemmas tier: the cheapest set of priced measures that brings every figure to its need.

An instance is {"cost": [...], "moves": [[[figure, amount], [figure, amount]], ...], "need": [...]} with 0-based
indices; a set is a sorted list of measure indices. Rows stay in the order drawn.

Generation is filtering, not planting. All measures come from one distribution, the needs come from a random
reference subset less a small slack, the exact solver's optimum is the key whether or not it is that subset, and a
draw is kept only if it passes every gate below. A tied draw is rejected, never repaired. Every number of the
recipe is in PARAMS and nowhere else; all of them are starting values that stage 0 (stage0.py) calibrates.

The solver and the independent checker are in exact.py. Nothing here searches.
"""
import itertools
import time
from fractions import Fraction

from civicreason.dilemmas import exact

_RECIPE = {
    "touch": 2,               # figures each measure adds to
    "amount": [8, 20],        # range of an amount
    "fixed": 100, "rate": 20, "noise": [-10, 10],  # cost = fixed + rate x total amount + noise
    "slack": [0, 4],          # what the reference subset supplies beyond each need
    "refs": 1, "blend": "max",  # reference subsets the needs are taken from; with two, a need starts from the larger
                                # of their two supplies ("max") or from a whole number drawn between them ("between")
    "near_pct": 2, "near_floor": 20,  # at least this many minimal feasible sets within near_pct % of the cheapest
    "gap_min": 1, "gap_pct": 1,       # the runner-up is at least gap_min units and at most gap_pct % dearer
    "reach": 6,               # fewest measures that may add to a figure
    "log_pct": [1, 2],        # near-tie counts that are logged; a wider one costs a second search (option wide_log)
    "ref_share": 0.2,         # cap on the share of kept items whose optimum is the reference subset (a batch audit, not a gate)
}
# Named changes to the recipe that stage 0 measures against it; option() applies one. The recipe above is the default.
OPTIONS = {"wide_log": {"log_pct": [1, 2, 5]}, "wide_slack": {"slack": [0, 7]}, "wider_slack": {"slack": [0, 12]},
           "two_refs": {"refs": 2, "blend": "between"}, "two_refs_max": {"refs": 2, "blend": "max"}}
# size: how many measures the reference subset has, per band. distance: how many measures the best heuristic must be
# from the optimum. menu: fewest measures left once those in every near-optimal set or in none are set aside.
# nodes: the solver's and the checker's node budget.
# Levels 1 to 5 are small menus: within 1 or 2 percent of the cheapest set there is nothing, so their rivals are counted within 5 or 10.
_LOW = {**_RECIPE, "near_pct": 10, "gap_pct": 10, "log_pct": [10]}
_MID = {**_RECIPE, "near_pct": 5, "gap_pct": 5, "log_pct": [5]}
PARAMS = {
    1: {**_LOW, "measures": 4, "figures": 2, "size": {"lead": [2, 2]}, "distance": 1, "menu": 2, "reach": 2, "near_floor": 1, "nodes": 100_000},
    2: {**_LOW, "measures": 5, "figures": 2, "size": {"lead": [2, 3]}, "distance": 1, "menu": 3, "reach": 3, "near_floor": 1, "nodes": 100_000},
    3: {**_LOW, "measures": 7, "figures": 2, "size": {"lead": [3, 3]}, "distance": 1, "menu": 4, "reach": 4, "near_floor": 2, "nodes": 100_000},
    4: {**_LOW, "measures": 10, "figures": 3, "size": {"lead": [3, 4]}, "distance": 1, "menu": 5, "reach": 4, "near_floor": 4, "nodes": 100_000},
    5: {**_MID, "measures": 13, "figures": 3, "size": {"lead": [4, 5]}, "distance": 2, "menu": 7, "reach": 5, "near_floor": 5, "nodes": 500_000},
    6: {**_MID, "measures": 16, "figures": 4, "size": {"lead": [4, 6]}, "distance": 2, "menu": 8, "near_floor": 6, "nodes": 500_000},
    7: {**_RECIPE, "measures": 30, "figures": 5, "size": {"lead": [8, 10]}, "distance": 3, "menu": 15, "nodes": 10_000_000},
    8: {**_RECIPE, "measures": 42, "figures": 7, "size": {"lead": [15, 17], "contrast": [12, 14]}, "distance": 3, "menu": 21, "nodes": 25_000_000},
    9: {**_RECIPE, "measures": 54, "figures": 9, "size": {"lead": [23, 26], "contrast": [19, 22]}, "distance": 3, "menu": 27, "nodes": 120_000_000},
    10: {**_RECIPE, "near_pct": 1, "log_pct": [1], "measures": 72, "figures": 12, "size": {"lead": [25, 30], "contrast": [17, 21]}, "distance": 3, "menu": 36, "nodes": 500_000_000},
}
# Reasons a draw is rejected, in the order they are tested; a draw is counted under the first one it meets.
REASONS = ["infeasible", "dominated", "reach", "alone", "split", "lp_integral", "budget", "near_cap", "tied", "gap", "near", "hit",
           "close", "menu", "lp_roundup", "check_budget", "disagree"]


def option(name, params=PARAMS):
    """The parameter table with one named option applied at every level."""
    return {level: {**p, **OPTIONS[name]} for level, p in params.items()}


def supply(inst, chosen):
    """What a set adds to each figure."""
    got = [0] * len(inst["need"])
    for i in chosen:
        for f, a in inst["moves"][i]:
            got[f] += a
    return got


def distance(a, b):
    """How many measures must be exchanged to turn one set into the other (the larger of the two differences)."""
    return max(len(set(a) - set(b)), len(set(b) - set(a)))


def within(near, cost, pct):
    """The sets of a solver listing that cost at most pct % more than the cheapest."""
    return [s for c, s in near if 100 * (c - cost) <= pct * cost]


# ---- generation ----

def dominated(inst):
    """Measures that another measure makes pointless: it costs no more and adds at least as much to every figure.
    Two identical measures are both listed."""
    gives = [dict(map(tuple, mv)) for mv in inst["moves"]]
    n = len(gives)
    return [j for j in range(n) if any(i != j and inst["cost"][i] <= inst["cost"][j] and all(gives[i].get(f, 0) >= a for f, a in gives[j].items())
                                       for i in range(n))]


def _measure(rng, p):
    figures = sorted(rng.sample(range(p["figures"]), p["touch"]))
    move = [[f, rng.randint(*p["amount"])] for f in figures]
    return move, p["fixed"] + p["rate"] * sum(a for _, a in move) + rng.randint(*p["noise"])


def menu(rng, p, band):
    """One drawn instance and the reference subsets its needs were taken from. Nothing is tested here beyond
    drawing a dominated measure again."""
    n = p["measures"]
    rows = [_measure(rng, p) for _ in range(n)]
    inst = {"cost": [c for _, c in rows], "moves": [mv for mv, _ in rows], "need": [0] * p["figures"]}
    while bad := dominated(inst):
        inst["moves"][bad[0]], inst["cost"][bad[0]] = _measure(rng, p)
    refs = [sorted(rng.sample(range(n), rng.randint(*p["size"][band]))) for _ in range(p["refs"])]
    for f, got in enumerate(zip(*(supply(inst, r) for r in refs))):
        inst["need"][f] = (max(got) if p["blend"] == "max" else rng.randint(min(got), max(got))) - rng.randint(*p["slack"])
    return inst, refs


# ---- the heuristics a model might imitate ----

def _forward(inst, scarce):
    """Add the measure with the lowest cost per unit of useful effect until every need is met, rating the measures
    again after every pick. Effect beyond what a figure still lacks is not useful. With scarce, a figure's units
    count in proportion to the share of the remaining supply that the figure still needs."""
    cost, moves = inst["cost"], inst["moves"]
    chosen, lack = [], list(inst["need"])
    while any(d > 0 for d in lack):
        rest = [i for i in range(len(cost)) if i not in chosen]
        weight = [Fraction(max(d, 0), s) if scarce and s else 1 for d, s in zip(lack, supply(inst, rest))]
        rated = [(Fraction(cost[i]) / u, i) for i in rest for u in [sum(weight[f] * min(a, max(lack[f], 0)) for f, a in moves[i])] if u]
        chosen.append(min(rated)[1])
        for f, a in moves[chosen[-1]]:
            lack[f] -= a
    return chosen


def _cheapest(inst):
    """Cheapest first: take the measures in order of cost, skipping one that adds nothing still lacking."""
    chosen, lack = [], list(inst["need"])
    for i in sorted(range(len(inst["cost"])), key=lambda i: (inst["cost"][i], i)):
        if any(lack[f] > 0 for f, _ in inst["moves"][i]):
            chosen.append(i)
            for f, a in inst["moves"][i]:
                lack[f] -= a
    return chosen


def _drop(inst, chosen, order):
    """Remove, in the given order, every measure the set can do without."""
    for i in order:
        rest = [j for j in chosen if j != i]
        if exact.feasible(inst, rest):
            chosen = rest
    return sorted(chosen)


def _reverse(inst):
    """Start from every measure and drop the least efficient (most cost per unit of effect) while the needs stay met."""
    n = len(inst["cost"])
    return _drop(inst, list(range(n)), sorted(range(n), key=lambda i: (-Fraction(inst["cost"][i], sum(a for _, a in inst["moves"][i])), i)))


def tidy(inst, chosen):
    """Drop the measures a set does not need, dearest first."""
    return _drop(inst, chosen, sorted(chosen, key=lambda i: (-inst["cost"][i], i)))


def swap(inst, chosen):
    """One round of exchanges that keep every need met and lower the cost: each measure of the set in turn for
    the cheapest outside measure that can stand in for it, then each pair of the set for the cheapest single one."""
    cost = inst["cost"]
    for size in (1, 2):
        for out in itertools.combinations(sorted(chosen), size):
            if all(i in chosen for i in out):
                rest = [j for j in chosen if j not in out]
                fits = [(cost[j], j) for j in range(len(cost))
                        if j not in chosen and cost[j] < sum(cost[i] for i in out) and exact.feasible(inst, rest + [j])]
                if fits:
                    chosen = rest + [min(fits)[1]]
    return sorted(chosen)


def portfolio(inst):
    """The set each heuristic ends with, after removing what it does not need and one round of exchanges:
    [{"name", "set", "cost"}]. The instance must have a feasible set."""
    made = [("ratio", _forward(inst, False)), ("scarcity", _forward(inst, True)), ("cheapest", _cheapest(inst)), ("reverse", _reverse(inst))]
    return [{"name": name, "set": s, "cost": exact.total(inst, s)} for name, raw in made for s in [tidy(inst, swap(inst, tidy(inst, raw)))]]


# ---- the relaxation ----

def _lp(inst):
    """The same problem with every measure allowed any share between 0 and 1, solved exactly ->
    (share of each measure, value, reduced cost of each measure). Simplex on the dual, which has an obvious start
    because costs are positive; the dual's multipliers are the shares. Rows are measures; the columns are the m
    figure prices, then one slack per measure. The price of a measure's upper bound is the negative of its slack
    column, so it is not stored. Lowest index enters and leaves, so it cannot cycle."""
    n, m = len(inst["cost"]), len(inst["need"])
    rows = [[Fraction(dict(map(tuple, mv)).get(f, 0)) for f in range(m)] + [Fraction(i == k) for k in range(n)] + [Fraction(inst["cost"][i])]
            for i, mv in enumerate(inst["moves"])]
    top = [Fraction(-b) for b in inst["need"]] + [Fraction(0)] * (n + 1)
    basis = [m + i for i in range(n)]  # a figure's price is f, a measure's slack is m + i, its bound price is m + n + i
    while True:
        col, sign = next((j for j in range(m + n) if top[j] < 0), None), 1
        if col is None:
            col, sign = next((j for j in range(m, m + n) if top[j] > 1), None), -1
            if col is None:
                break
        ratios = [(rows[k][-1] / (sign * rows[k][col]), basis[k], k) for k in range(n) if sign * rows[k][col] > 0]
        if not ratios:
            raise ValueError("no set meets every need")
        r = min(ratios)[2]
        pivot = sign * rows[r][col]
        rows[r] = [v / pivot for v in rows[r]]
        live = [j for j, v in enumerate(rows[r]) if v]
        for row, by in [(rows[k], sign * rows[k][col]) for k in range(n) if k != r] + [(top, top[col] if sign == 1 else 1 - top[col])]:
            if by:
                for j in live:
                    row[j] -= by * rows[r][j]
        basis[r] = col if sign == 1 else col + n
    reduced = [Fraction(0)] * n
    for k, b in enumerate(basis):
        if b >= m:
            reduced[(b - m) % n] = rows[k][-1] if b < m + n else -rows[k][-1]
    return top[m:m + n], top[-1], reduced


def relaxation(inst):
    """The linear relaxation (each measure between 0 and 1): its value, how many measures it takes in part, and
    the set of every measure it takes at all."""
    x, value, _ = _lp(inst)
    return {"value": float(value), "fractional": sum(0 < v < 1 for v in x), "rounded_up": [i for i, v in enumerate(x) if v > 0]}


# ---- the gates ----

def _shape(inst, p):
    """The gates that need no search."""
    need, m = inst["need"], len(inst["need"])
    if not exact.feasible(inst, range(len(inst["cost"]))):
        return ["infeasible"]
    reach = [[a for mv in inst["moves"] for f, a in mv if f == g] for g in range(m)]
    joined, grew = {0}, True
    while grew:  # figures are joined when one measure adds to both
        grew = False
        for mv in inst["moves"]:
            figures = {f for f, _ in mv}
            if figures & joined and not figures <= joined:
                joined, grew = joined | figures, True
    tests = [("dominated", dominated(inst)), ("reach", any(len(r) < p["reach"] for r in reach)),
             ("alone", any(max(r, default=0) >= need[g] for g, r in enumerate(reach))), ("split", len(joined) < m)]
    return [name for name, failed in tests if failed]


def gates(inst, level, params=PARAMS, facts=None):
    """The reasons to reject an instance; [] means it is kept. Tested cheapest first in three stages (shape,
    relaxation, exact search), and a stage is not run once an earlier one has rejected, so the list holds every
    failed gate of the first failing stage. What was measured on the way is left in facts."""
    p, n = params[level], len(inst["cost"])
    facts = {} if facts is None else facts
    seconds = facts.setdefault("seconds", {})
    bad = _shape(inst, p)
    if bad:
        return bad
    t = time.perf_counter()
    x, value, reduced = _lp(inst)
    up = [i for i, v in enumerate(x) if v > 0]
    facts["lp"] = {"value": float(value), "fractional": sum(0 < v < 1 for v in x), "rounded_up": up}
    seconds["lp"] = time.perf_counter() - t
    if not facts["lp"]["fractional"]:
        return ["lp_integral"]
    t = time.perf_counter()
    port = facts["heuristics"] = portfolio(inst)
    seconds["portfolio"] = time.perf_counter() - t
    # the margin is taken from a heuristic's cost, which is no less than the cheapest, so the listing covers both percentages
    margin = max(p["near_pct"], p["gap_pct"]) * min(h["cost"] for h in port) // 100
    try:
        sol = facts["sol"] = exact.solve(inst, margin=margin, node_budget=p["nodes"])
    except exact.Budget:
        return ["budget"]
    seconds["solve"] = sol["seconds"]
    if sol["near_truncated"]:
        return ["near_cap"]
    best, cost = sol["best"], sol["cost"]
    near = within(sol["near"], cost, p["near_pct"])
    # the next cheapest feasible set is the next minimal one or the cheapest plus one more measure; beyond the margin it is not known
    gap = min([c - cost for c, _ in sol["near"][1:2]] + [inst["cost"][i] for i in range(n) if i not in best], default=None)
    gap = None if gap is None or gap > margin else gap
    forced = sum(all(i in s for s in near) for i in range(n))
    excluded = sum(not any(i in s for s in near) for i in range(n))
    for h in port:
        h["gap"], h["distance"] = h["cost"] - cost, distance(h["set"], best)
    lead = min((h["cost"], h["distance"]) for h in port)[1]  # the cheapest heuristic; of equals, the nearer
    facts.update(best=best, cost=cost, ties=sol["ties"], gap=gap, near=len(near), forced=forced, excluded=excluded, lead=lead,
                 nodes=sol["nodes"])
    facts["lp"].update(gap=float(cost - value), unfixed=sum(abs(r) < cost - value for r in reduced),
                       roundup_gap=exact.total(inst, up) - cost, roundup_distance=distance(up, best))
    tests = [("tied", sol["ties"] != 1 or gap is not None and gap < p["gap_min"]),
             ("gap", gap is None or 100 * gap > p["gap_pct"] * cost),
             ("near", len(near) < p["near_floor"]),
             ("hit", any(h["distance"] == 0 for h in port)),
             ("close", 0 < lead < p["distance"]),
             ("menu", n - forced - excluded < p["menu"]),
             ("lp_integral", value == cost),
             ("lp_roundup", up == best)]
    return [name for name, failed in tests if failed]


def record(inst, refs, level, band, params, facts):
    """The log of one kept item (JSON-able, the same for the same draw: no times). facts is what gates left."""
    p, best, cost = params[level], facts["best"], facts["cost"]
    wide = None
    if max(p["log_pct"]) > max(p["near_pct"], p["gap_pct"]):  # a wider listing than the gates need, for the logged counts only
        try:
            wide = exact.solve(inst, margin=max(p["log_pct"]) * cost // 100, node_budget=p["nodes"])
            facts["seconds"]["wide"] = wide["seconds"]
        except exact.Budget:
            pass
    listed = {pct: within((wide or facts["sol"])["near"], cost, pct) if wide or pct <= p["near_pct"] else None for pct in p["log_pct"]}
    full = bool(wide) and not wide["near_truncated"]
    sizes = lambda sets: {str(k): sum(len(s) == k for s in sets) for k in sorted({len(s) for s in sets})}
    rank = lambda h: 1 + sum(c < h["cost"] for c, _ in wide["near"]) if full and 100 * h["gap"] <= max(p["log_pct"]) * cost else None
    return {"level": level, "band": band, "params": p, "measures": len(inst["cost"]), "figures": len(inst["need"]),
            "size": len(best), "reference": refs[0], "references": refs, "need": inst["need"],
            "slack": [g - b for g, b in zip(supply(inst, best), inst["need"])],
            "ref_slack": [[g - b for g, b in zip(supply(inst, r), inst["need"])] for r in refs],
            "cost": cost, "gap": facts["gap"],
            "near": {str(pct): None if sets is None else len(sets) for pct, sets in listed.items()},
            "near_sizes": {str(pct): None if sets is None else sizes(sets) for pct, sets in listed.items()},
            "near_truncated": None if wide is None else wide["near_truncated"],
            "heuristics": [{**h, "rank": rank(h)} for h in facts["heuristics"]],
            "lp": {k: v for k, v in facts["lp"].items() if k != "rounded_up"},
            "forced": facts["forced"], "excluded": facts["excluded"], "menu": len(inst["cost"]) - facts["forced"] - facts["excluded"],
            "is_ref": best in refs, "ref_overlap": max(len(set(best) & set(r)) for r in refs),
            "ref_gap": [exact.total(inst, r) - cost for r in refs],
            "nodes": facts["nodes"], "nodes_wide": wide and wide["nodes"], "agree": True}


def draw(rng, level, band="lead", params=PARAMS, rejected=None, trace=None):
    """One attempt at an item -> {"inst", "best", "cost", "record"}, or None for a draw that fails a gate. The
    reason is counted in rejected. trace, if given, receives what the attempt measured, kept or not: the
    reference subsets, every failed gate of the failing stage under "reasons", times, and what gates found."""
    p = params[level]
    facts = {} if trace is None else trace
    inst, refs = menu(rng, p, band)
    facts["refs"] = refs
    reasons = facts["reasons"] = gates(inst, level, params, facts)
    if not reasons:
        try:
            t = time.perf_counter()
            other = exact.check(inst, node_budget=p["nodes"])
            facts["seconds"]["check"] = time.perf_counter() - t
            if [other["best"], other["cost"], other["ties"]] != [facts["best"], facts["cost"], 1]:
                reasons.append("disagree")
        except exact.Budget:
            reasons.append("check_budget")
    if reasons:
        if rejected is not None:
            rejected[reasons[0]] = rejected.get(reasons[0], 0) + 1
        return None
    return {"inst": inst, "best": facts["best"], "cost": facts["cost"], "record": record(inst, refs, level, band, params, facts)}
