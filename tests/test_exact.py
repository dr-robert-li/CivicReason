"""exact: the solver and the checker against plain enumeration of every subset, and a timing script.

`python tests/test_exact.py [instances per cell] [workers]` prints the tables of civicreason/dilemmas/exact_timings.md.
"""
import ast
import itertools
import multiprocessing
import platform
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

import pytest

from civicreason.dilemmas import exact


def make(rng, n, m, size, amounts=(8, 20), noise=10, slack=4):
    """A random instance as the recipe describes it: no dominated measure, needs from a reference set of `size`."""
    while True:
        rows = []
        while len(rows) < n:
            a, b = sorted(rng.sample(range(m), 2))
            x, y = rng.randint(*amounts), rng.randint(*amounts)
            new = (a, x, b, y, 100 + 20 * (x + y) + rng.randint(-noise, noise))
            beats = lambda r, s: r[0] == s[0] and r[2] == s[2] and r[1] >= s[1] and r[3] >= s[3] and r[4] <= s[4]
            if not any(beats(old, new) or beats(new, old) for old in rows):
                rows.append(new)
        need = [-rng.randint(0, slack) for _ in range(m)]
        for a, x, b, y, _ in rng.sample(rows, size):
            need[a] += x
            need[b] += y
        if min(need) > 0:
            return {"cost": [r[4] for r in rows], "moves": [[[r[0], r[1]], [r[2], r[3]]] for r in rows], "need": need}


def loose(rng, n, m):
    """A small instance with small numbers, so that ties, sets with spare measures and impossible needs are common."""
    moves = [[[a, rng.randint(1, 4)], [b, rng.randint(1, 4)]] for a, b in (rng.sample(range(m), 2) for _ in range(n))]
    return {"cost": [rng.randint(1, 6) for _ in range(n)], "moves": moves, "need": [rng.randint(1, 9) for _ in range(m)]}


def enumerate_all(inst, margin=0):
    """(best, cost, ties, near) by trying every subset."""
    n = len(inst["cost"])
    sets = [list(s) for k in range(n + 1) for s in itertools.combinations(range(n), k)]
    good = [(exact.total(inst, s), s) for s in sets if exact.feasible(inst, s)]
    if not good:
        return None, None, 0, []
    cost, best = min(good)
    minimal = lambda s: not any(exact.feasible(inst, [k for k in s if k != j]) for j in s)
    near = sorted([c, s] for c, s in good if c <= cost + margin and minimal(s))
    return best, cost, sum(c == cost for c, _ in good), near


def _agree(inst, margin):
    best, cost, ties, near = enumerate_all(inst, margin)
    got, second = exact.solve(inst, margin), exact.check(inst)
    assert (got["best"], got["cost"], got["ties"]) == (best, cost, ties), inst
    assert (second["best"], second["cost"], second["ties"]) == (best, cost, ties), inst
    assert got["near"] == near and not got["near_truncated"], inst
    return got


def test_feasible_and_total():
    inst = {"cost": [5, 7, 9], "moves": [[[0, 3], [1, 2]], [[0, 2], [1, 4]], [[1, 1], [0, 1]]], "need": [5, 6]}
    assert exact.feasible(inst, [0, 1]) and exact.total(inst, [0, 1]) == 12
    assert not exact.feasible(inst, [0, 2]) and not exact.feasible(inst, []) and exact.total(inst, []) == 0
    assert exact.feasible(inst, [1, 0, 1]) is exact.feasible(inst, [0, 1]) and exact.total(inst, [1, 0, 1]) == 12
    assert not exact.feasible({**inst, "need": [6, 6]}, [0, 0, 1]), "a measure named twice counts once"


def test_small_numbers_against_enumeration():
    rng = random.Random(1)
    seen = {"tied": 0, "none": 0, "near": 0}
    for _ in range(300):
        inst = loose(rng, rng.randint(1, 11), rng.randint(2, 4))
        got = _agree(inst, rng.choice([0, 0, 1, 2, 5]))
        seen["tied"] += got["ties"] > 1
        if got["ties"] > 1:  # a cap below the number of ties cuts the list, never the count
            capped = exact.solve(inst, near_cap=1)
            assert (capped["ties"], capped["near"], capped["near_truncated"]) == (got["ties"], [[got["cost"], got["best"]]], True)
        seen["none"] += got["best"] is None
        seen["near"] += len(got["near"]) > got["ties"]
    assert min(seen.values()) >= 20, seen  # the hard cases did come up


def test_recipe_instances_against_enumeration():
    rng, crowded = random.Random(2), 0
    for n, m, size in [(12, 3, 4), (14, 4, 5), (16, 4, 6), (16, 5, 7), (17, 4, 4)]:
        for _ in range(3):
            inst = make(rng, n, m, size)
            got = _agree(inst, enumerate_all(inst)[1] // 50)  # within 2% of the cheapest
            crowded += len(got["near"]) > 1 and got["nodes"]["list"] > 0
    assert crowded >= 5


def test_margin_edges():
    rng = random.Random(3)
    inst = make(rng, 14, 4, 5)
    best, cost, ties, near = enumerate_all(inst, 10 ** 6)
    assert len(near) > 50 and near[0] == [cost, best]
    gap = near[ties][0] - cost  # to the runner-up
    assert len(exact.solve(inst, gap - 1)["near"]) == ties, "one cost unit short of the runner-up"
    assert exact.solve(inst, gap)["near"] == [e for e in near if e[0] <= cost + gap] and len(exact.solve(inst, gap)["near"]) > ties
    assert exact.solve(inst, 10 ** 6)["near"] == near, "every minimal feasible set"
    for s in (s for _, s in near):
        assert exact.feasible(inst, s) and not any(exact.feasible(inst, [k for k in s if k != j]) for j in s)
    for cap in (0, 1, 7, len(near) - 1, len(near)):
        got = exact.solve(inst, 10 ** 6, near_cap=cap)
        assert got["near"] == near[:cap] and got["near_truncated"] == (cap < len(near)) and (got["best"], got["ties"]) == (best, ties)
    assert exact.solve(inst, 0, near_cap=0)["best"] == best


def test_cap_cut_during_the_search():
    rng = random.Random(4)
    inst = make(rng, 18, 4, 6)
    whole = exact.solve(inst, 10 ** 6)
    assert len(whole["near"]) > 3000, "more than the 1000 kept before the list is first cut"
    for cap in (0, 5, 400):
        got = exact.solve(inst, 10 ** 6, near_cap=cap)
        assert got["near"] == whole["near"][:cap] and got["near_truncated"] and got["ties"] == whole["ties"]
        assert not cap or got["nodes"]["list"] < whole["nodes"]["list"], "the limit came down with the cut"


def test_degenerate_instances():
    inst = {"cost": [5, 7], "moves": [[[0, 3], [1, 2]], [[0, 2], [1, 4]]], "need": [6, 6]}
    assert exact.solve(inst)["best"] is None and exact.solve(inst)["near"] == [] and exact.check(inst)["best"] is None
    inst["need"] = [5, 6]
    assert exact.solve(inst)["best"] == exact.check(inst)["best"] == [0, 1] and exact.solve(inst)["ties"] == 1
    inst["need"] = [0, 0]
    assert exact.solve(inst, 3)["near"] == [[0, []]] and exact.check(inst) == {"best": [], "cost": 0, "ties": 1}
    inst = {"cost": [5, 5, 5], "moves": [[[0, 3], [1, 3]]] * 3, "need": [3, 0, 2]}  # figure 2 can never be reached
    assert exact.solve(inst)["best"] is None and exact.check(inst)["best"] is None
    inst["need"] = [3, 0, 0]
    assert exact.solve(inst)["ties"] == exact.check(inst)["ties"] == 3 and exact.solve(inst)["best"] == exact.check(inst)["best"] == [0]
    empty = {"cost": [], "moves": [], "need": [1]}
    assert exact.solve(empty)["best"] is None and exact.check(empty)["best"] is None


def test_budget():
    inst = make(random.Random(5), 24, 4, 9)
    whole = exact.solve(inst, 50)
    spent = sum(whole["nodes"].values())
    assert exact.solve(inst, 50, node_budget=spent)["near"] == whole["near"]
    for budget in (0, 1, spent // 2, spent - 1):
        with pytest.raises(exact.Budget):
            exact.solve(inst, 50, node_budget=budget)
    with pytest.raises(exact.Budget):
        exact.check(inst, node_budget=10)
    assert exact.check(inst, node_budget=10 ** 9)["best"] == whole["best"]


def test_solver_and_checker_agree_at_full_size():
    rng = random.Random(6)
    for n, m, size in [(24, 4, 5), (24, 4, 10), (36, 6, 9), (36, 6, 15), (48, 8, 13), (48, 8, 19)]:
        inst = make(rng, n, m, size)
        first, second = exact.solve(inst), exact.check(inst)
        assert (first["best"], first["cost"], first["ties"]) == (second["best"], second["cost"], second["ties"])
        assert exact.feasible(inst, first["best"]) and exact.total(inst, first["best"]) == first["cost"]
        near = exact.solve(inst, first["cost"] // 100)["near"]
        assert near[0] == [first["cost"], first["best"]] and near == sorted(near) and len(near) > 1
        for spent, chosen in near:
            assert spent == exact.total(inst, chosen) <= first["cost"] + first["cost"] // 100 and exact.feasible(inst, chosen)
            assert not any(exact.feasible(inst, [k for k in chosen if k != j]) for j in chosen)


def test_row_and_figure_order_change_nothing():
    """The same instance with its rows shuffled and its figures renamed has the same near sets, row for row."""
    rng = random.Random(7)
    for n, m, size in [(24, 4, 9), (36, 6, 14), (36, 6, 9)]:
        inst = make(rng, n, m, size)
        whole = exact.solve(inst, 150)
        for _ in range(3):
            to_row, to_figure = rng.sample(range(n), n), rng.sample(range(m), m)  # new row k is old row to_row[k]
            other = {"cost": [inst["cost"][j] for j in to_row], "need": [0] * m,
                     "moves": [[[to_figure[f], amount] for f, amount in inst["moves"][j][::rng.choice([1, -1])]] for j in to_row]}
            for f in range(m):
                other["need"][to_figure[f]] = inst["need"][f]
            got = exact.solve(other, 150)
            assert sorted([spent, sorted(to_row[k] for k in chosen)] for spent, chosen in got["near"]) == whole["near"]
            assert (got["cost"], got["ties"]) == (whole["cost"], whole["ties"]) and sorted(to_row[k] for k in got["best"]) == whole["best"]
            assert sorted(to_row[k] for k in exact.check(other)["best"]) == whole["best"]


def test_checker_shares_nothing_with_solver():
    """The two are independent: neither calls the other nor any helper in the module."""
    tree = ast.parse(Path(exact.__file__).read_text())
    local = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))} - {"Budget"}
    calls = lambda name: {n.func.id for f in tree.body if getattr(f, "name", "") == name
                          for n in ast.walk(f) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)} & local
    assert not calls("check"), calls("check")
    assert not calls("solve") & {"check"} and all("check" not in calls(h) for h in calls("solve"))
    names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert all(name.split(".")[0] in sys.stdlib_module_names for name in names)


# ---- timings: not run by the tests ----

CELLS = [(24, 4, "lead", 9, 10), (24, 4, "contrast", 5, 6), (36, 6, "lead", 13, 15), (36, 6, "contrast", 8, 10),
         (48, 8, "lead", 17, 20), (48, 8, "contrast", 11, 14)]  # measures, figures, band, optimum sizes of the band


def _time_one(job):
    """One instance: the solver without and with a 2% margin, the checker timed, and the checker again for its memory."""
    n, m, size, seed = job
    inst = make(random.Random(seed), n, m, size)
    first = exact.solve(inst)
    listed = exact.solve(inst, first["cost"] // 50)
    began = time.perf_counter()
    second = exact.check(inst)
    check_s = time.perf_counter() - began
    tracemalloc.start()
    exact.check(inst)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    agree = (first["best"], first["cost"], first["ties"]) == (second["best"], second["cost"], second["ties"])
    costs = [spent for spent, _ in listed["near"]]
    return {"size": len(first["best"]), "agree": agree and listed["near"][0][1] == first["best"], "unique": first["ties"] == 1,
            "find": first["nodes"]["find"], "prove": first["nodes"]["prove"], "list": listed["nodes"]["list"],
            "prove_ms": 1000 * first["seconds"], "list_ms": 1000 * listed["seconds"], "check_ms": 1000 * check_s,
            "check_mb": peak / 2 ** 20, "near": len(costs), "gap": costs[first["ties"]] - costs[0] if len(costs) > first["ties"] else None}


def timings(count=30, workers=4, cells=CELLS):
    """Print, per cell, medians and worst cases over `count` instances with reference sets from the band's sizes up to two more."""
    print(f"{platform.machine()}, {platform.platform()}, Python {platform.python_version()}, {workers} worker processes, {count} instances per cell\n")
    head = ["measures", "figures", "band", "optimum sizes (in band)", "unique", "nodes to find", "nodes to prove", "solve ms", "near sets within 2%",
            "nodes to list", "solve with list ms", "check ms", "check MB"]
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    both = lambda rows, key, digits=0: f"{statistics.median(r[key] for r in rows):,.{digits}f} / {max(r[key] for r in rows):,.{digits}f}"
    with multiprocessing.Pool(workers, maxtasksperchild=1) as pool:
        for n, m, band, low, high in cells:
            rows = pool.map(_time_one, [(n, m, low + k % (high + 3 - low), 1000 * n + 100 * low + k) for k in range(count)], chunksize=1)
            assert all(r["agree"] for r in rows), f"solve and check disagree at {n} measures, {band}"
            sizes = [r["size"] for r in rows]
            print(f"| {n} | {m} | {band} {low}-{high} | {min(sizes)}-{max(sizes)} ({sum(low <= k <= high for k in sizes)}/{count}) | "
                  f"{sum(r['unique'] for r in rows)}/{count} | {both(rows, 'find')} | {both(rows, 'prove')} | {both(rows, 'prove_ms', 1)} | "
                  f"{both(rows, 'near')} | {both(rows, 'list')} | {both(rows, 'list_ms', 1)} | {both(rows, 'check_ms', 1)} | {both(rows, 'check_mb', 1)} |", flush=True)


if __name__ == "__main__":
    timings(*map(int, sys.argv[1:3]))
