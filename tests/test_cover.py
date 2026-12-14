"""The Dilemmas search item (cover.py, stage0.py): every gate, the heuristics' clean-up and swaps, the relaxation
against brute force, determinism from the seed, and kept level 8 items re-checked from scratch."""
import hashlib
import importlib.util
import itertools
import json
import os
import random
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

try:
    from civicreason.dilemmas import exact
except ImportError:  # DELETE AT MERGE: exact.py is built in another branch; until then a stand-in takes its name
    import civicreason.dilemmas as _pkg
    _spec = importlib.util.spec_from_file_location("civicreason.dilemmas.exact", Path(__file__).parent / "_exact_standin.py")
    exact = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(exact)
    sys.modules["civicreason.dilemmas.exact"] = _pkg.exact = exact

from civicreason.common import rng_for
from civicreason.dilemmas import cover, stage0

LOOSE = {8: {**cover.PARAMS[8], "reach": 1}}  # for hand-built instances of two or three figures
SMALL = {8: {**cover.PARAMS[8], "measures": 12, "figures": 3, "size": {"lead": [4, 5], "contrast": [3, 3]}, "near_floor": 3,
             "menu": 4, "reach": 4, "distance": 1}}  # the whole pipeline in milliseconds


def _inst(need, *rows):
    """Rows are (cost, figure, amount, figure, amount)."""
    return {"cost": [r[0] for r in rows], "moves": [[[r[1], r[2]], [r[3], r[4]]] for r in rows], "need": list(need)}


def _kept(count, level=8, band="lead", params=cover.PARAMS):
    out, k = [], 0
    while len(out) < count:
        item = cover.draw(rng_for(f"dilemmas/cover/{band}", level, "test", k), level, band, params)
        out, k = out + [item] * bool(item), k + 1
    return out


# ---- gates ----

def test_shape_gates():
    twins = _inst([30, 30], (500, 0, 10, 1, 10), (500, 0, 10, 1, 10), (520, 0, 12, 1, 12), (505, 0, 10, 1, 9), (480, 0, 9, 1, 12))
    assert cover.dominated(twins) == [0, 1, 3]  # identical twins both, and one that the twins beat; never across different pairs
    assert cover.dominated(_inst([30, 30, 30], (500, 0, 10, 1, 10), (600, 0, 9, 2, 9))) == []
    assert cover.gates(twins, 8, LOOSE) == ["dominated"]
    ring = [(500, 0, 10, 1, 11), (510, 1, 10, 2, 12), (520, 0, 12, 2, 10), (530, 0, 11, 1, 12), (540, 1, 12, 2, 11), (550, 0, 13, 2, 13)]
    assert cover.gates(_inst([30, 30, 30], *ring), 8) == ["reach"]  # four measures a figure, six wanted
    assert cover.gates(_inst([30, 12, 30], *ring), 8, LOOSE) == ["alone"]
    assert cover.gates(_inst([30, 0, 30], *ring), 8, LOOSE) == ["alone"]  # a need of nothing is met by anything
    assert cover.gates(_inst([99, 30, 30], *ring), 8, LOOSE) == ["infeasible"]
    apart = _inst([15, 15, 15, 15], (500, 0, 10, 1, 11), (510, 0, 11, 1, 10), (520, 2, 10, 3, 11), (530, 2, 11, 3, 10))
    assert cover.gates(apart, 8, LOOSE) == ["split"]


def test_search_gates_by_hand():
    whole = _inst([20, 20, 20], (500, 0, 10, 1, 10), (510, 1, 10, 2, 10), (520, 0, 10, 2, 10))
    assert cover.gates(whole, 8, LOOSE) == ["lp_integral"]  # every measure is needed in full
    tied = _inst([14, 14], (50, 0, 10, 1, 6), (50, 0, 6, 1, 10), (50, 0, 8, 1, 8))
    assert "tied" in cover.gates(tied, 8, LOOSE) and exact.solve(tied)["ties"] == 3
    wide = _inst([14, 14], (50, 0, 10, 1, 6), (50, 0, 6, 1, 10), (80, 0, 8, 1, 8))  # one cheapest pair, the next 30% dearer
    facts = {}
    assert cover.gates(wide, 8, LOOSE, facts) == ["gap", "near", "hit", "menu", "lp_roundup"]
    assert (facts["best"], facts["cost"], facts["gap"], facts["near"], facts["forced"], facts["excluded"]) == ([0, 1], 100, None, 1, 2, 1)
    # the runner-up may be the cheapest set plus one measure, when that is cheaper than the next minimal set
    spare = _inst([14, 14], (50, 0, 10, 1, 6), (50, 0, 6, 1, 10), (80, 0, 8, 1, 8), (1, 0, 1, 1, 1))
    assert cover.gates(spare, 8, LOOSE, facts) and facts["gap"] == 1


def test_search_gates_on_kept_items(monkeypatch):
    item = _kept(1, params=SMALL)[0]
    inst, row = item["inst"], SMALL[8]
    assert cover.gates(inst, 8, SMALL) == []
    for change, reason in [({"near_floor": 10**6}, "near"), ({"gap_pct": 0}, "gap"), ({"menu": 13}, "menu"), ({"distance": 99}, "close"),
                           ({"nodes": 1}, "budget"), ({"gap_min": 10**6}, "tied")]:
        assert cover.gates(inst, 8, {8: {**row, **change}}) == [reason], change
    solve = exact.solve
    monkeypatch.setattr(exact, "solve", lambda *a, **k: {**solve(*a, **k), "near_truncated": True})
    assert cover.gates(inst, 8, SMALL) == ["near_cap"]
    monkeypatch.undo()
    monkeypatch.setattr(exact, "check", lambda inst, node_budget=None: {"best": item["best"], "cost": item["cost"] + 1, "ties": 1})
    attempt = next(k for k in range(99) if cover.menu(rng_for("dilemmas/cover/lead", 8, "test", k), row, "lead")[0] == inst)
    again = lambda rejected: cover.draw(rng_for("dilemmas/cover/lead", 8, "test", attempt), 8, "lead", SMALL, rejected)
    rejected = {}
    assert again(rejected) is None and rejected == {"disagree": 1}
    monkeypatch.setattr(exact, "check", lambda inst, node_budget=None: (_ for _ in ()).throw(exact.Budget()))
    assert again(rejected) is None and rejected == {"disagree": 1, "check_budget": 1}
    monkeypatch.undo()
    assert again(rejected) == item and rejected == {"disagree": 1, "check_budget": 1}


def test_reasons_are_counted_once_and_named():
    rejected, kept = {}, 0
    for k in range(40):
        trace = {}
        kept += cover.draw(rng_for("dilemmas/cover/contrast", 8, "count", k), 8, "contrast", SMALL, rejected, trace) is not None
        assert set(trace["reasons"]) <= set(cover.REASONS)
    assert kept + sum(rejected.values()) == 40 and set(rejected) <= set(cover.REASONS)


# ---- heuristics ----

def test_tidy_and_swaps():
    inst = _inst([10, 10], (60, 0, 10, 1, 10), (50, 0, 10, 1, 10), (30, 0, 5, 1, 5), (31, 0, 5, 1, 5), (70, 0, 4, 1, 4))
    assert cover.tidy(inst, [0, 1, 2]) == [1]  # the dearest goes first
    assert cover.tidy(inst, [2, 3]) == [2, 3]
    assert cover.swap(inst, [0]) == [1]  # one for one
    assert cover.swap(inst, [2, 3]) == [1]  # two for one
    assert cover.swap(inst, [1]) == [1]
    pair = _inst([10, 10], (60, 0, 10, 1, 10), (20, 0, 5, 1, 5), (21, 0, 5, 1, 5))
    assert cover.swap(pair, [0]) == [0]  # one for two is not among the swaps
    assert [h["set"] for h in cover.portfolio(pair)] == [[1, 2]] * 4


def test_portfolio():
    inst = _kept(1, params=SMALL)[0]["inst"]
    made = cover.portfolio(inst)
    assert [h["name"] for h in made] == ["ratio", "scarcity", "cheapest", "reverse"]
    for h in made:
        assert h["set"] == sorted(h["set"]) and exact.feasible(inst, h["set"]) and h["cost"] == exact.total(inst, h["set"])
        assert not any(exact.feasible(inst, [j for j in h["set"] if j != i]) for i in h["set"])  # nothing to spare


# ---- relaxation ----

def _solved(a, b):
    """x with a x = b for a small square system of fractions, or None."""
    k = len(a)
    a = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(k):
        p = next((r for r in range(c, k) if a[r][c]), None)
        if p is None:
            return None
        a[c], a[p] = a[p], a[c]
        a[c] = [v / a[c][c] for v in a[c]]
        for r in range(k):
            if r != c:
                a[r] = [v - a[r][c] * w for v, w in zip(a[r], a[c])]
    return [row[-1] for row in a]


def _corners(inst):
    """Value of the relaxation by trying every corner: at most one measure in part per figure, the rest 0 or 1."""
    n, m = len(inst["cost"]), len(inst["need"])
    gives = [[Fraction(dict(map(tuple, mv)).get(f, 0)) for f in range(m)] for mv in inst["moves"]]
    best = None
    for k in range(m + 1):
        for part in itertools.combinations(range(n), k):
            rest = [i for i in range(n) if i not in part]
            for bits in itertools.product([0, 1], repeat=len(rest)):
                x = dict(zip(rest, bits))
                for tight in itertools.combinations(range(m), k):
                    sol = _solved([[gives[i][f] for i in part] for f in tight],
                                  [inst["need"][f] - sum(gives[i][f] * x[i] for i in rest) for f in tight])
                    if sol is None or not all(0 <= v <= 1 for v in sol):
                        continue
                    full = {**x, **dict(zip(part, sol))}
                    if all(sum(gives[i][f] * full[i] for i in range(n)) >= inst["need"][f] for f in range(m)):
                        value = sum(inst["cost"][i] * full[i] for i in range(n))
                        best = value if best is None else min(best, value)
    return best


def test_relaxation_against_every_corner():
    r, seen = random.Random("relaxation"), 0
    while seen < 40:
        rows = []
        for _ in range(6):
            f, g = sorted(r.sample(range(3), 2))
            rows.append((r.randint(5, 30), f, r.randint(1, 9), g, r.randint(1, 9)))
        inst = _inst([0, 0, 0], *rows)
        inst["need"] = [g - r.randint(0, 2) for g in cover.supply(inst, r.sample(range(6), 3))]
        if min(inst["need"]) < 1:
            continue
        seen += 1
        x, value, reduced = cover._lp(inst)
        assert value == _corners(inst) == sum(c * v for c, v in zip(inst["cost"], x))
        assert all(0 <= v <= 1 for v in x) and all(sum(v * dict(map(tuple, mv)).get(f, 0) for v, mv in zip(x, inst["moves"])) >= b
                                                    for f, b in enumerate(inst["need"]))
        assert all((v == 0 or d <= 0) and (v == 1 or d >= 0) for v, d in zip(x, reduced))  # a measure left out is not underpriced
        out = cover.relaxation(inst)
        assert abs(out["value"] - value) < 1e-9 and out["fractional"] == sum(0 < v < 1 for v in x) <= 3
        assert exact.feasible(inst, out["rounded_up"]) and value <= exact.check(inst)["cost"]


# ---- determinism ----

def digest():
    """Everything a few small draws produce, as one hash."""
    made = [cover.draw(rng_for("dilemmas/cover/lead", 8, "digest", k), 8, "lead", SMALL) for k in range(12)]
    assert sum(m is not None for m in made) >= 2
    return hashlib.sha256(json.dumps(made).encode()).hexdigest()


def test_same_seed_same_item_whatever_the_hash_seed():
    here = digest()
    assert here == digest()
    for seed in ("1", "2"):
        out = subprocess.run([sys.executable, "-c", "import test_cover; print(test_cover.digest())"], capture_output=True, text=True,
                             cwd=Path(__file__).parent, env={**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": str(Path(__file__).parent.parent)})
        assert out.stdout.strip() == here, out.stderr


def test_rows_stay_in_drawn_order():
    row = cover.PARAMS[8]
    inst, refs = cover.menu(rng_for("dilemmas/cover/lead", 8, "order", 0), row, "lead")
    assert inst["cost"] != sorted(inst["cost"]) and len(inst["cost"]) == row["measures"] and len(refs) == 1
    assert all(len(mv) == 2 and mv[0][0] < mv[1][0] and all(row["amount"][0] <= a <= row["amount"][1] for _, a in mv) for mv in inst["moves"])
    two = cover.menu(rng_for("dilemmas/cover/lead", 8, "order", 0), cover.option("two_refs")[8], "lead")
    assert two[0]["cost"] == inst["cost"] and len(two[1]) == 2 and two[1][0] == refs[0]  # an option changes the needs only


# ---- kept items, checked again from scratch ----

def test_kept_level_8_items_pass_every_gate_again():
    row = cover.PARAMS[8]
    for item in _kept(3):
        inst, best, cost, rec = item["inst"], item["best"], item["cost"], item["record"]
        n, m = len(inst["cost"]), len(inst["need"])
        assert cover.gates(inst, 8) == [] and json.loads(json.dumps(rec)) == rec and rec["agree"]
        assert exact.feasible(inst, best) and exact.total(inst, best) == cost and exact.check(inst)["best"] == best
        sol = exact.solve(inst, margin=row["near_pct"] * cost // 100)
        assert sol["ties"] == 1 and sol["best"] == best and len(sol["near"]) >= row["near_floor"] == 20
        assert 1 <= sol["near"][1][0] - cost == rec["gap"] <= cost / 100
        assert rec["near"]["2"] == len(sol["near"]) >= rec["near"]["1"] and rec["near"]["5"] >= rec["near"]["2"]
        used = [sum(i in s for _, s in sol["near"]) for i in range(n)]
        assert (rec["forced"], rec["excluded"]) == (used.count(len(sol["near"])), used.count(0)) and rec["menu"] >= row["menu"]
        for h in cover.portfolio(inst):
            assert h["cost"] > cost and len(set(best) - set(h["set"])) >= 1
        cheapest = min(cover.portfolio(inst), key=lambda h: h["cost"])
        assert max(len(set(best) - set(cheapest["set"])), len(set(cheapest["set"]) - set(best))) >= row["distance"]
        lp = cover.relaxation(inst)
        assert lp["fractional"] and lp["value"] < cost and lp["rounded_up"] != best
        for f in range(m):
            amounts = [a for mv in inst["moves"] for g, a in mv if g == f]
            assert len(amounts) >= row["reach"] and max(amounts) < inst["need"][f]
        for i, j in itertools.permutations(range(n), 2):
            assert not (inst["cost"][i] <= inst["cost"][j] and [g for g, _ in inst["moves"][i]] == [g for g, _ in inst["moves"][j]]
                        and all(a >= b for (_, a), (_, b) in zip(inst["moves"][i], inst["moves"][j])))
        assert rec["slack"] == [g - b for g, b in zip(cover.supply(inst, best), inst["need"])] and min(rec["slack"]) >= 0
        assert rec["is_ref"] == (best == rec["reference"]) and all(0 <= s <= row["slack"][1] for s in rec["ref_slack"][0])


# ---- stage 0 ----

def test_stage0_resumes_to_the_same_files(tmp_path):
    strip = lambda path: [{k: v for k, v in json.loads(line).items() if k != "seconds"} for line in path.read_text().splitlines()]
    whole = stage0.run(8, "lead", 5, tmp_path / "a.jsonl", workers=1, params=SMALL)
    stage0.run(8, "lead", 2, tmp_path / "b.jsonl", workers=1, params=SMALL)
    with open(tmp_path / "b.draws.jsonl", "a") as f:
        f.write('{"attempt": 99, "reas')  # a line cut off by a dropped session
    again = stage0.run(8, "lead", 5, tmp_path / "b.jsonl", workers=2, params=SMALL)
    for name in ("{}.jsonl", "{}.draws.jsonl"):
        assert strip(tmp_path / name.format("a")) == strip(tmp_path / name.format("b"))
    drop = lambda report: {k: v for k, v in report.items() if k != "seconds"}
    assert drop(whole) == drop(again) == drop(json.loads((tmp_path / "b.summary.json").read_text()))
    assert whole["accepted"] == 5 and whole["attempts"] == 5 + sum(count for count, _ in whole["rejected_first"].values())
    for item in strip(tmp_path / "a.jsonl"):  # what the audit reads, and what makes the item again
        assert {"inst", "best", "reference", "seed", "attempt", "cost", "record"} <= set(item)
        fresh = cover.draw(rng_for("dilemmas/cover/lead", 8, item["seed"], item["attempt"]), 8, "lead", SMALL)
        assert fresh["inst"] == item["inst"] and fresh["best"] == item["best"]
