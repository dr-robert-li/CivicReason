"""Batch audits of covering items, on instances made here (the generator is another file's business).

`python tests/test_audit.py OUT.json [items per size]` measures the baseline: the audits on honestly cheapest
answers of unfiltered random instances of 12 to 16 measures.
"""
import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from civicreason.dilemmas import audit  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def draw(rng, n=12, m=4):
    """A random instance in the recipe's cost model, with the reference subset its needs were computed from."""
    while True:
        moves = [[[f, rng.randint(8, 20)], [g, rng.randint(8, 20)]] for f, g in (rng.sample(range(m), 2) for _ in range(n))]
        cost = [100 + 20 * (a + b) + rng.randint(-10, 10) for (_, a), (_, b) in moves]
        ref = sorted(rng.sample(range(n), round(0.4 * n)))
        need = [sum(a for i in ref for f, a in moves[i] if f == j) - rng.randint(0, 4) for j in range(m)]
        if min(need) > 0:
            return {"cost": cost, "moves": moves, "need": need}, ref


def cheapest(inst):
    """(the cheapest feasible set, how many sets cost that) by listing all 2^n sets; set k holds measure i when bit i of k is set."""
    n, m = len(inst["cost"]), len(inst["need"])
    cost, supply = [0], [[0] for _ in range(m)]
    for c, mv in zip(inst["cost"], inst["moves"]):
        cost += [x + c for x in cost]
        for j in range(m):
            a = dict(map(tuple, mv)).get(j, 0)
            supply[j] += [x + a for x in supply[j]]
    ok = range(1 << n)
    for j in range(m):
        ok = [k for k in ok if supply[j][k] >= inst["need"][j]]
    low = min(cost[k] for k in ok)
    best = [k for k in ok if cost[k] == low]
    return [i for i in range(n) if best[0] >> i & 1], len(best)


def honest(rng, count, n=12, tally=None):
    """Items whose answer is the proven cheapest set; an instance with two cheapest sets is drawn again and counted."""
    out = []
    while len(out) < count:
        inst, ref = draw(rng, n)
        best, ties = cheapest(inst)
        if ties == 1:
            out.append({"inst": inst, "best": best, "reference": ref})
        elif tally is not None:
            tally["tied"] = tally.get("tied", 0) + 1
    return out


def arbitrary(rng, count, n=12):
    """Items whose "answer" is a random subset, so that no feature can tell its members by construction."""
    return [{"inst": inst, "best": sorted(rng.sample(range(n), round(0.4 * n)))} for inst, _ in (draw(rng, n) for _ in range(count))]


def verdicts(result):
    return {r["feature"]: r["verdict"] for r in result["rows"]}


def test_auc_and_features():
    assert audit._auc([3, 1, 2, 2], [0, 2], [1, 3]) == 0.875  # 3>1, 3>2, 2>1, and one tie
    assert audit._rank([5, 1, 5, 0]) == [2.5, 1.0, 2.5, 0.0]
    inst = {"cost": [300, 407, 512], "moves": [[[0, 4], [1, 6]], [[1, 10], [2, 5]], [[0, 12], [2, 8]]], "need": [9, 7, 9]}
    f = dict(zip(audit.FEATURES, audit.features(inst)))
    assert f["amount"] == [10, 15, 20] and f["cost_rank"] == [0, 1, 2] and f["last_digit"] == [0, 7, 2] and f["row_norm"] == [0, 0.5, 1]
    assert f["efficiency"] == [30, 407 / 15, 25.6] and f["efficiency_rank"] == [2, 1, 0]
    assert (f["amount_max"], f["amount_min"], f["rivals"], f["need"], f["top_need"]) == ([6, 10, 12], [4, 5, 8], [2, 2, 2], [16, 16, 18], [1, 1, 1])
    assert [round(x, 6) for x in f["noise"]] == [-0.333333, 0.666667, -0.333333]  # the fitted line is cost = 88.33 + 21.2 x amount
    assert set(audit.FEATURES) == set(f) and set(audit.NOTHING) <= set(f)


def test_build():
    inst = {"cost": [300, 300, 300, 300], "moves": [[[0, 5], [1, 5]], [[0, 9], [1, 1]], [[0, 2], [1, 9]], [[0, 9], [1, 9]]], "need": [9, 9]}
    assert audit.build(inst, [4, 3, 2, 1]) == [1, 2]  # measure 0 is taken first and dropped once 1 and 2 cover both figures
    assert audit.build(inst, [1, 2, 3, 4]) == [3]
    assert audit.build(inst, [0, 0, 0, 0]) == [1, 2]  # equal scores: the earlier row first


def test_planted_signal_is_found():
    def plant(seed, how):
        rng, items = random.Random(seed), arbitrary(random.Random(7), 300)
        for it in items:
            inst, inside = it["inst"], set(it["best"])
            if how == "digit":  # members' costs end in 0 to 7, the others' in 0 to 9
                inst["cost"] = [c - c % 10 + rng.randrange(8 if i in inside else 10) for i, c in enumerate(inst["cost"])]
            if how == "row":  # members drift toward the top of the table
                order = sorted(range(len(inst["cost"])), key=lambda i: rng.random() - 0.25 * (i in inside))
                inst["cost"], inst["moves"] = [inst["cost"][i] for i in order], [inst["moves"][i] for i in order]
                it["best"] = sorted(order.index(i) for i in inside)
        return audit.battery(items, boot=300)

    clean, digit, row = plant(1, None), plant(1, "digit"), plant(1, "row")
    assert clean["flagged_nothing"] == [] and verdicts(clean)["last_digit"] != "signal"
    assert digit["flagged_nothing"] == ["last_digit"] and verdicts(digit)["row"] != "signal"
    assert row["flagged_nothing"] == ["row", "row_norm"] and verdicts(row)["last_digit"] != "signal"
    for res, name in ((digit, "last_digit"), (row, "row")):  # members have the lower digit and the earlier row
        r = next(r for r in res["rows"] if r["feature"] == name)
        assert r["hi"] < 0.5 and r["auc"] <= 0.5 - r["threshold"] and (r["group"], r["threshold"]) == ("nothing", 0.02)
    assert audit.battery(arbitrary(random.Random(7), 300), tight=0.4, boot=300, nothing=("cost",))["rows"][0]["threshold"] == 0.4


def test_no_false_alarm():
    """Random "answers": an interval at 95% excludes 0.5 about one time in twenty, and a flag needs more than that."""
    rng, outside, flags, trials = random.Random(11), 0, 0, 0
    for _ in range(60):
        res = audit.battery(arbitrary(rng, 40), boot=200)
        for r in res["rows"]:
            if r["feature"] in ("row", "last_digit", "cost", "amount", "need"):
                trials, outside, flags = trials + 1, outside + (r["lo"] > 0.5 or r["hi"] < 0.5), flags + (r["verdict"] == "signal")
    assert trials == 300 and outside <= 30 and flags <= outside, (outside, flags)
    # with enough items every feature is cleared at its threshold, the tight one included
    big = audit.battery(arbitrary(random.Random(12), 2500, n=16), boot=200)
    assert set(verdicts(big).values()) == {"clear"}, verdicts(big)
    assert audit.reference_share(arbitrary(rng, 5)) == {"items": 0}


def test_reference_share():
    items = honest(random.Random(3), 60, n=10)
    res = audit.reference_share(items, boot=200)
    same = sum(it["best"] == it["reference"] for it in items)
    assert (res["items"], res["same"], res["share"]) == (60, same, round(same / 60, 4)) and res["share_lo"] <= res["share"] <= res["share_hi"]
    assert res["overlap_by_chance"] == 0.4 and res["overlap"] > 0.4 and len(res["leftover"]) == len(audit.FEATURES)
    forced = [dict(it, best=it["reference"]) for it in items]
    res = audit.reference_share(forced, boot=200)
    assert (res["share"], res["overlap"], res["verdict"]) == (1.0, 1.0, "over") and "auc" not in res["leftover"][0]  # nothing is left over


def test_cross_validation_never_splits_an_item(monkeypatch):
    for n, folds in ((23, 5), (5, 5), (40, 3)):
        parts = audit._folds(n, folds, seed=4)
        assert sorted(i for p in parts for i in p) == list(range(n)) and len(parts) == folds
    items, seen = arbitrary(random.Random(5), 23), []
    fit = audit._fit
    monkeypatch.setattr(audit, "_fit", lambda xs, ys, *a: seen.append({json.dumps(x) for x in xs}) or fit(xs, ys, *a))
    res = audit.classifier(items, folds=5, seed=4, epochs=2, boot=50)
    mine = [json.dumps(audit._standard(audit.features(it["inst"]))) for it in items]
    assert len(set(mine)) == 23 and len(seen) == 5 and sorted(set(res["fold"])) == [0, 1, 2, 3, 4]
    for i, k in enumerate(res["fold"]):
        assert mine[i] not in seen[k] and all(mine[i] in seen[j] for j in range(5) if j != k)
    assert audit.classifier(items[:3], folds=5, epochs=1, boot=10)["folds"] == 3
    with pytest.raises(ValueError):
        audit.classifier(items[:1])


def test_classifier_recovers_a_readable_answer_and_not_a_random_one():
    rng = random.Random(6)
    # an "answer" a reader can rebuild from the table alone: the cheapest rows first until every need is met
    readable = [{"inst": inst, "best": audit.build(inst, [-c for c in inst["cost"]])} for inst, _ in (draw(rng, 12) for _ in range(120))]
    res = audit.classifier(readable, boot=100)
    assert res["rules"]["classifier"]["exact"] > 0.5 and res["rules"]["best_feature"]["exact"] > 0.9 and res["verdict"] == "recoverable"
    assert set(res["rules"]["best_feature"]["picked"]) <= {"cost", "cost_rank"} and res["auc"]["lo"] > 0.8
    best, shuffled = res["rules"]["best_feature"], res["rules"]["random"]
    assert shuffled["exact"] < 0.1 and shuffled["measures_different"] > 3 and best["measures_different"] < 0.3 and abs(best["cost_gap"]) < 5
    assert res["reader"] == "best_feature" and "recovers the answer in 100.0% of items (120 of 120; 96.9-100.0%), building it from one feature" in res["statement"]
    assert "not by itself a failure" in res["note"]
    res = audit.classifier(arbitrary(rng, 200), boot=100)
    assert res["auc"]["lo"] < 0.5 < res["auc"]["hi"] and res["rules"]["classifier"]["exact"] < 0.05


def test_deterministic(tmp_path):
    items = honest(random.Random(8), 30, n=10)
    one, two = audit.report(items), audit.report(json.loads(json.dumps(items)))
    assert json.dumps(one) == json.dumps(two) and one["items"] == 30
    assert audit.classifier(items, seed=1, boot=50)["fold"] != one["classifier"]["fold"]
    path = tmp_path / "items.jsonl"
    path.write_text("".join(json.dumps(it) + "\n" for it in items))
    outs = []
    for hashseed in ("1", "2"):
        env = dict(os.environ, PYTHONHASHSEED=hashseed, PYTHONPATH=str(ROOT))
        subprocess.run([sys.executable, "-m", "civicreason.dilemmas.audit", str(path)], check=True, env=env, capture_output=True)
        outs.append(path.with_suffix(".audit.json").read_text())
    assert outs[0] == outs[1] and json.loads(outs[0]) == json.loads(json.dumps(one))


def test_command_line_reads_both_layouts(tmp_path, capsys):
    items = honest(random.Random(9), 12, n=10)
    flat, nested, mixed = tmp_path / "flat.jsonl", tmp_path / "nested.jsonl", tmp_path / "mixed.jsonl"
    flat.write_text("".join(json.dumps(it) + "\n" for it in items))
    nested.write_text("\n".join(json.dumps({"seed": i, "record": it}) for i, it in enumerate(items)) + "\n\n")
    mixed.write_text("".join(json.dumps({"inst": it["inst"], "best": it["best"], "cost": 1, "record": {"reference": it["reference"], "nodes": 9}}) + "\n" for it in items))
    audit.main([str(flat)])
    shown = capsys.readouterr().out
    assert "12 accepted items" in shown and "last_digit" in shown and "recovers the answer in" in shown and "Reference subset: it is the answer" in shown
    want = json.loads(flat.with_suffix(".audit.json").read_text())
    assert want == json.loads(json.dumps(audit.report(items))) and set(want) == {"items", "battery", "reference", "classifier"}
    for path in (nested, mixed):
        audit.main([str(path)])
        assert json.loads(path.with_suffix(".audit.json").read_text()) == want
    bare = tmp_path / "bare.jsonl"  # no reference subset recorded: the other two audits still run
    bare.write_text("".join(json.dumps({"inst": it["inst"], "best": it["best"]}) + "\n" for it in items))
    audit.main([str(bare)])
    assert "Reference subset: not recorded" in capsys.readouterr().out
    for broken, key in (({"record": {"inst": items[0]["inst"]}}, "best"), ({"best": [0]}, "inst"), ({"best": [0], "inst": {"cost": [1], "need": [1]}}, "moves")):
        bad = tmp_path / "bad.jsonl"
        bad.write_text(json.dumps(items[0]) + "\n" + json.dumps(broken) + "\n")
        with pytest.raises(SystemExit) as err:
            audit.main([str(bad)])
        assert f'"{key}"' in str(err.value) and "line 2" in str(err.value)


def baseline(out, per_size=200):
    """The audits on honest answers of unfiltered random instances of 12 to 16 measures, written to `out`."""
    rng, tally, items, sizes = random.Random(2026), {}, [], {}
    for n in range(12, 17):
        made = honest(rng, per_size, n, tally)
        ref, cls = audit.reference_share(made), audit.classifier(made)
        sizes[n] = {"items": per_size, "answer_size": round(sum(len(it["best"]) for it in made) / per_size, 2), "answer_is_reference": ref["share"],
                    "classifier_auc": cls["auc"]["auc"], "exact": {name: r["exact"] for name, r in cls["rules"].items()}}
        items += made
    rep = audit.report(items)
    rep["maker"] = {"seed": 2026, "figures": 4, "by_size": sizes, "drawn_again_for_a_tie": tally.get("tied", 0),
                    "note": "amounts 8-20 on two figures, cost 100 + 20 x amount + noise -10..10, needs from a random subset of 40% less 0-4; no rejection gate except a unique cheapest set"}
    Path(out).write_text(json.dumps(rep, indent=1) + "\n")
    print(audit.table(rep))
    print("\nby size:", *(f"{n}: {v}" for n, v in sizes.items()), f"drawn again for a tie: {tally.get('tied', 0)}", sep="\n")


if __name__ == "__main__":
    baseline(sys.argv[1], *map(int, sys.argv[2:3]))
