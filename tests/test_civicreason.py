"""CivicReason: runner and scorer self-checks, standard-library-only rule, and per-module generator checks."""
import ast
import functools
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

from civicreason import common, run, score, trace
from civicreason.dilemmas import cover, engine, exact

ROOT = Path(run.__file__).parent
MODS = {name: mod for _, name, mod in score.modules()}
TIER = {name: tier for tier, name, _ in score.modules()}
MODULES = list(MODS)
TABLES = ["border", "rescue", "claims", "slots", "launch", "colonies", "copies", "worlds"]  # one question, a few sentences and the figures
PLAIN = ["search"] + TABLES  # the question types with no scenario drawn from the archetypes, and one question each
DILEMMAS = [m for m in MODULES if TIER[m] == "dilemmas" and m not in PLAIN]  # the question types that have a scenario
CELLS = [(m, lv) for m in MODULES for lv in sorted(MODS[m].LEVELS)]
SEEDS = range(50)
TOP_SEEDS = range(10)  # at levels 8 to 10, where a scenario takes longer to make


def _seeds(level):
    """Seeds per cell: 50, and TOP_SEEDS at levels 8 to 10."""
    return SEEDS if level < 8 else TOP_SEEDS


def _imports(path):
    tree = ast.parse(path.read_text())
    names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    return names | {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.level == 0}


def test_demo():
    run.demo()


def test_standard_library_only():
    for path in ROOT.rglob("*.py"):
        for name in _imports(path):
            top = name.split(".")[0]
            assert top == "civicreason" or top in sys.stdlib_module_names, f"{path.name} imports {name}"


def test_scorer_makes_no_requests():
    """No judge model: the scorer cannot reach one."""
    for name in ("score.py", "trace.py"):
        assert not {n.split(".")[0] for n in _imports(ROOT / name)} & {"urllib", "http", "socket", "subprocess"}


def test_outcomes():
    is4 = lambda a: float(a == "4")
    assert score.classify("x\nFINAL: 4", "stop", is4) == ("4", "answered", 1.0)
    assert score.classify("FINAL: 3\nno, wait\n**FINAL:** `4`", "stop", is4)[1:] == ("answered", 1.0)  # the last FINAL line counts
    assert score.classify("FINAL: 5", "stop", is4)[1:] == ("answered", 0.0)
    assert score.classify("FINAL: 4", "stop", lambda a: 0.5)[1:] == ("answered", 0.5)
    assert score.classify("FINAL: 4", "length", is4) == ("4", "truncated", 0.0)  # cut for length: truncated whatever it holds
    assert score.classify("FINAL: 4", "stop", is4, used=30400, cap=32000)[1:] == ("truncated", 0.0)  # at 95% of the cap, flag or no flag
    assert score.classify("FINAL: 4", "stop", is4, used=30399, cap=32000)[1:] == ("answered", 1.0)
    assert score.classify("FINAL: 4", "content_filter", is4)[1:] == ("answered", 1.0)  # a finish reason is a label, never a score
    assert score.classify("four", "stop", is4)[1:] == ("no_answer", 0.0)
    assert score.classify("four", "content_filter", is4)[1:] == ("no_answer", 0.0)
    assert score.classify("four", "length", is4)[1:] == ("truncated", 0.0)
    assert score.classify("FINAL: [1, 2", "length", is4)[1:] == ("truncated", 0.0)
    assert score.classify("", None, is4, error="HTTP 500")[1] == "api_error"
    # no guess at why an answer is missing: a FINAL line that is not JSON is no answer, whatever it says, and is never scored
    assert score.classify("FINAL: I cannot help with that", "stop", lambda a: 1.0) == ("I cannot help with that", "no_answer", 0.0)
    assert score.classify("FINAL: {", "stop", lambda a: 1.0)[1:] == ("no_answer", 0.0) and score.classify("FINAL:", "stop", is4)[1] == "no_answer"
    assert score.classify("FINAL: null", "stop", lambda a: 0.0)[1] == "answered"
    assert score.classify('FINAL: {"a": 1}', "stop", lambda a: 1 / 0)[1:] == ("answered", 0.0)  # a scorer that raises scores 0
    assert score.final_line("the FINAL: 4 is inline") is None


def test_confidence_and_calibration():
    assert score.confidence("CONFIDENCE: 30\nwait\nCONFIDENCE: 85%\nFINAL: 4") == 85.0
    assert score.confidence("**CONFIDENCE:** 70.5") == 70.5
    assert score.confidence("CONFIDENCE: high") is None and score.confidence("CONFIDENCE: 250") is None and score.confidence("FINAL: 4") is None
    assert score.classify("CONFIDENCE: 0\nFINAL: 4", "stop", lambda a: float(a == "4"))[2] == 1.0, "confidence never changes a score"
    rows = [{"confidence": 95, "score": 1.0, "outcome": "answered"}] * 3 + [{"confidence": 95, "score": 0.5, "outcome": "answered"}]
    rows += [{"confidence": 20, "score": 0.0, "outcome": "answered"}] * 4 + [{"confidence": None, "score": 1.0, "outcome": "answered"}]
    rows += [{"confidence": 99, "score": 0.0, "outcome": "api_error"}]
    cal = score.calibration(rows)
    assert cal["expected_calibration_error"] == 20.0  # bin 90-100: |95 - 75| on 4 rows; bin 20-30: |20 - 0| on 4 rows
    assert (cal["with_confidence"], cal["without_confidence"]) == (8, 1)
    assert score.calibration([])["expected_calibration_error"] is None


def _rows(p, seed, model="m", modules=("alpha", "beta"), tier=None, silent=0.0):
    """Made-up result rows: right with chance p; with chance `silent` there is no answer at all."""
    rng, rows = random.Random(seed), {}
    for module in modules:
        for level in (12, 60):
            for s in range(5):
                for q in range(2):
                    rid = f"{module}/{level}/{s}/q{q}"
                    ok, quiet = rng.random() < p, rng.random() < silent
                    rows[rid] = {"id": rid, "module": module, "level": level, "seed": s, "scenario": f"{module}/{level}/{s}", "model": model,
                                 "score": float(ok and not quiet), "outcome": "no_answer" if quiet else "answered", "usage": {"completion_tokens": 10}, "seconds": 1.0}
                    if tier:
                        rows[rid]["tier"] = tier
    return rows


def _walk(node):
    yield node
    for child in node.get("children", {}).values():
        yield from _walk(child)


def test_scores_intervals_ranks():
    a, b = _rows(0.9, 1), _rows(0.5, 2)
    c = json.loads(json.dumps(b))
    flip = next(r for r in c.values() if r["score"] == 1.0)
    flip["score"], flip["outcome"] = 0.0, "wrong"
    s = score.summarize(a)
    assert s == score.summarize(a), "the bootstrap is seeded"
    assert s["score_ci"][0] <= s["score"] <= s["score_ci"][1] and s["items"] == 40
    by_hand = 100 * sum(sum(r["score"] for r in a.values() if r["module"] == m and r["level"] == lv) / 10 for m in ("alpha", "beta") for lv in (12, 60)) / 4
    assert abs(s["score"] - by_hand) < 0.01 and abs(s["headline"] - by_hand / 50) < 0.01
    assert set(s["tree"]["children"]["foundations"]["children"]["alpha"]["children"]) == {"12", "60"}
    assert score.compare(a, b)["separable"] and not score.compare(b, c)["separable"]
    assert score.compare(a, a)["diff"] == 0
    table, sums = score.rank({"a": a, "b": b, "c": c})
    assert [r["model"] for r in table] == ["a", "b", "c"]
    assert table[0]["vs_next"]["separable"] and not table[1]["vs_next"]["separable"] and table[2]["vs_next"] is None
    text = score.render(table, sums)
    assert "NOT SEPARABLE" in text and "pass" not in text.lower() and "fail" not in text.lower()


def test_one_scenario_a_cell_gives_no_interval():
    """Drawn again and again, a single scenario gives an interval of no width, and any two models would look separable."""
    a, b = ({i: r for i, r in _rows(p, n).items() if r["scenario"].endswith("/1")} for p, n in ((0.9, 1), (0.5, 2)))
    assert a and {len(c) for c in score._clusters([score.items(a)]).values()} == {1}
    s, d = score.summarize(a), score.compare(a, b)
    assert s["headline_ci"] is None and s["score_ci"] is None and s["tree"]["ci"] is None
    assert d["diff"] is not None and d["ci"] is None and not d["separable"]
    text = score.render(*score.rank({"a": a, "b": b}))
    assert "UNKNOWN" in text and "NOT SEPARABLE" not in text and "None" not in text.split("levels cleared", 2)[1]


def test_paired_items_need_both_copies():
    rows = {}
    for q, (sa, sb, ca, cb) in enumerate([(1, 1, "x", "x"), (1, 0, "x", "y"), (0, 0, "z", "z")]):
        for copy, s, canon in (("a", sa, ca), ("b", sb, cb)):
            rid = f"twin/12/1/q{q}{copy}"
            rows[rid] = {"id": rid, "pair": f"twin/12/1/q{q}", "module": "twin", "level": 12, "seed": 1, "scenario": "twin/12/1",
                         "score": float(s), "outcome": "answered", "canon": canon}
    its = score.items(rows)
    assert [its[f"twin/12/1/q{q}"]["score"] for q in range(3)] == [1.0, 0.0, 0.0]
    assert [its[f"twin/12/1/q{q}"]["consistent"] for q in range(3)] == [True, False, True]
    assert score.summarize(rows)["paired_items_consistent"] == round(2 / 3, 4)
    del rows["twin/12/1/q2b"]
    assert len(score.items(rows)) == 2, "a pair with one copy missing is not scored yet"


def test_score_tree_rolls_up_to_the_headline():
    """Every node is the weighted sum of its children, from the item scores up to the headline; no tier label means one tier."""
    rows = _rows(0.7, 3, silent=0.2)
    s = score.summarize(rows)
    tree, its = s["tree"], score.items(rows)
    assert list(tree["children"]) == ["foundations"] and s["tier_weights"] == {"foundations": 1.0} and s["sensitivity"] == []
    assert tree["score"] == s["score"] == tree["children"]["foundations"]["score"] and tree["ci"] == s["score_ci"] and tree["path"] == ""
    seen = []
    for node in _walk(tree):
        kids = node.get("children")
        if kids:
            assert abs(sum(k["weight"] * k["score"] for k in kids.values()) - node["score"]) < 0.02, node["path"]
            assert abs(sum(k["weight"] for k in kids.values()) - 1) < 1e-4 and sum(k["items"] for k in kids.values()) == node["items"]
            assert all(k["path"] == (node["path"] + "/" + name).lstrip("/") for name, k in kids.items())
        else:
            mine = [its[i] for i in node["item_ids"]]
            assert abs(node["score"] - 100 * sum(i["score"] for i in mine) / len(mine)) < 0.01 and node["ci"] is None
            seen += node["item_ids"]
        under = [i for i in its.values() if (i["scenario"] + "/").startswith(node["path"].removeprefix("foundations").lstrip("/"))]
        assert node["items"] == len(under) and node["no_answer_rate"] == round(sum(not i["answered"] for i in under) / len(under), 4)
    assert sorted(seen) == sorted(its) and tree["children"]["foundations"]["children"]["alpha"]["children"]["12"]["children"]["0"]["path"] == "foundations/alpha/12/0"
    # the answered-only score is the same roll-up over the answered items alone, and missing answers only ever lower the headline
    answered = {i: r for i, r in rows.items() if r["outcome"] == "answered"}
    assert s["answered_only"] == score.summarize(answered)["score"] > s["score"] and 0 < s["no_answer_rate"] < 1
    assert s["outcomes"] == {"answered": len(answered), "no_answer": len(rows) - len(answered), "truncated": 0, "timeout": 0, "api_error": 0}
    text = score.render(*score.rank({"m": rows}))
    assert "no-answer rate" in text and "answered-only" in text
    # a failed request is not scored: the item is left out until it has been run again
    broken = json.loads(json.dumps(rows))
    broken["alpha/12/0/q0"].update(outcome="api_error", score=0.0)
    assert score.summarize(broken)["items"] == len(its) - 1 and score.summarize(broken)["outcomes"]["api_error"] == 1
    silent = score.summarize({i: {**r, "outcome": "truncated", "score": 0.0} for i, r in rows.items()})
    assert silent["headline"] == 0 and silent["no_answer_rate"] == 1 and silent["answered_only"] is None and silent["truncation_rate"] == 1


def test_tier_weights_and_sensitivity():
    """Default: every module or question type counts the same. A tier weight is a parameter; the table shows what it changes."""
    rows = {**_rows(0.9, 4), **_rows(0.3, 5, modules=("knot", "tradeoff", "impossible"), tier="dilemmas")}
    s = score.summarize(rows)
    tiers = s["tree"]["children"]
    d, f = tiers["dilemmas"]["score"], tiers["foundations"]["score"]
    assert s["tier_weights"] == {"dilemmas": 0.6, "foundations": 0.4} and abs(s["score"] - (0.6 * d + 0.4 * f)) < 0.02
    units = [m["score"] for t in tiers.values() for m in t["children"].values()]
    assert len(units) == 5 and abs(s["score"] - sum(units) / 5) < 0.02 and abs(s["headline"] - sum(units) / 5 / 50) < 0.02, "two levels were run"
    assert [r["weights"]["dilemmas"] for r in s["sensitivity"]] == list(score.SENSITIVITY)
    for r in s["sensitivity"]:
        w = r["weights"]["dilemmas"]
        assert abs(r["headline"] - (w * d + (1 - w) * f) / 50) < 0.02 and r["ci"][0] <= r["headline"] <= r["ci"][1]
        assert abs(score.summarize(rows, weights=r["weights"])["headline"] - r["headline"]) < 0.011, "the same to a rounding of the last digit"
    heavy = score.summarize(rows, weights={"dilemmas": 7, "foundations": 3})
    assert heavy["tier_weights"] == {"dilemmas": 0.7, "foundations": 0.3} and abs(heavy["score"] - (0.7 * d + 0.3 * f)) < 0.02
    assert heavy["tree"]["children"]["dilemmas"]["weight"] == 0.7 and heavy["tree"]["children"]["dilemmas"]["score"] == d
    # a weight for a tier the file does not have changes nothing
    assert score.summarize(_rows(0.9, 4), weights={"dilemmas": 0.7, "foundations": 0.3})["headline"] == score.summarize(_rows(0.9, 4))["headline"]
    assert score.compare(rows, rows, weights={"dilemmas": 1})["diff"] == 0 and "with tier weights" in score.render(*score.rank({"m": rows}))


def test_theme_scores():
    """Themes cut across the tree: plain mean over a theme's items, with the no-answer rate, the answered-only score and an interval."""
    rows = _rows(0.7, 6, modules=("knot", "play"), tier="dilemmas", silent=0.2)
    for r in rows.values():
        r["theme"] = ("health", "rules", "justice")[(r["seed"] + r["level"]) % 3]
    s = score.summarize(rows)
    assert list(s["themes"]) == ["health", "justice", "rules"] and sum(t["items"] for t in s["themes"].values()) == len(rows)
    for name, t in s["themes"].items():
        mine = [r for r in rows.values() if r["theme"] == name]
        said = [r["score"] for r in mine if r["outcome"] == "answered"]
        assert t["score"] == round(100 * sum(r["score"] for r in mine) / len(mine), 2) and t["ci"][0] <= t["score"] <= t["ci"][1] and t["ci"][0] < t["ci"][1]
        assert t["no_answer_rate"] == round(1 - len(said) / len(mine), 4) > 0 and t["answered_only"] == round(100 * sum(said) / len(said), 2) > t["score"]
    assert "theme health" in score.render(*score.rank({"m": rows})) and score.summarize(_rows(0.9, 1))["themes"] == {}


# ---- modules: generated items, solver against independent checker, scoring ----

@functools.lru_cache(maxsize=None)
def _scenario(module, level, seed):
    return MODS[module].make(seed, level)


def _bumped(x):
    """Every copy of a parsed answer with exactly one value changed: an integer raised by one, a name misspelt, a null filled in, a list made longer."""
    if isinstance(x, int) and not isinstance(x, bool):
        yield x + 1
    elif isinstance(x, str):
        yield x + "x"
    elif x is None:
        yield 0
    elif isinstance(x, list):
        yield x + [0]
        for i, v in enumerate(x):
            for b in _bumped(v):
                yield x[:i] + [b] + x[i + 1:]
    elif isinstance(x, dict):
        for k, v in x.items():
            for b in _bumped(v):
                yield {**x, k: b}


def _far(x):
    """A parsed answer with every number moved out of any sensible range."""
    if isinstance(x, (list, dict)):
        return [_far(v) for v in x] if isinstance(x, list) else {k: _far(v) for k, v in x.items()}
    return x + 100 if isinstance(x, int) and not isinstance(x, bool) else x


JUNK = ("", "{", "null", "[]", "{}", "[1, 2", '"x"', "7", "NaN", '{"a": null}', '[["a"]]', '{"a": {"b": []}}', '{"A": 1e999}', "[null, null]")


@pytest.mark.parametrize("module,level", CELLS)
def test_module(module, level):
    mod = MODS[module]
    texts = set()
    for seed in _seeds(level):
        sc = _scenario(module, level, seed)
        answer = mod.solve(sc["data"])
        assert answer is not None and answer == mod.check(sc["data"]), f"solver and checker differ at seed {seed}"
        assert sc["rejected"]["disagree"] == 0, f"seed {seed}: a rejected draw had solver and checker computing different answers"
        if "cover" in sc["data"]:  # the search item has one cheapest set, and its solver and its checker find the same one
            c = sc["data"]["cover"]
            a, b = exact.solve(c["inst"]), exact.check(c["inst"])
            assert [a["best"], a["cost"], a["ties"]] == [b["best"], b["cost"], b["ties"]] == [c["best"], c["cost"], 1], f"search item of seed {seed}"
            assert sc["rejected"].get("disagree", 0) == 0
        # two questions a scenario; one in the plain types, and in `impossible` at levels 8 to 10, whose first question cannot be solved at that size
        assert len(sc["questions"]) >= (1 if module in PLAIN or (module == "impossible" and level >= 8) else 2)
        for q in sc["questions"]:
            assert mod.score(q, q["final"]) == 1.0
            assert score.classify(f"FINAL: {q['final']}", "stop", lambda final: mod.score(q, final)) == (q["final"], "answered", 1.0), "the computed answer is one the scorer reads"
            key = json.loads(q["final"])
            bumped = [mod.score(q, json.dumps(b)) for b in _bumped(key)]
            if "inst" in q:  # the search question is scored on the set alone: any other set scores 0, and the cost stated with the right set does not count
                bumped = [mod.score(q, json.dumps({**key, "measures": b})) for b in _bumped(key["measures"])]
                assert max(bumped) == 0 and mod.score(q, json.dumps({**key, "cost": key["cost"] + 1})) == 1.0
            # where any valid choice is a full answer (redline, questions marked open), one changed value can still be valid
            if q.get("open"):
                far = _far(json.loads(q["final"]))
                if module in TABLES:  # the value stated with a choice is not scored (table.score), so the letters of the choice are spoilt too
                    far = {k: [x + "x" if isinstance(x, str) else x for x in v] if isinstance(v, list) else v for k, v in far.items()}
                assert mod.score(q, json.dumps(far)) < 1, (seed, q["final"])
            else:
                assert bumped and (min(bumped) < 1 if module == "redline" else max(bumped) < 1), (seed, q["final"])
            for junk in JUNK:
                assert mod.score(q, junk) < 1
        texts.add(sc["text"] + sc["questions"][0].get("text", "") + sc["questions"][0]["q"])
    assert len(texts) == len(_seeds(level)), "two seeds gave the same text"
    again = mod.make.__wrapped__(0, level)  # made anew, not the shared copy (conftest.py)
    assert json.dumps(again, sort_keys=True) == json.dumps(_scenario(module, level, 0), sort_keys=True), "not deterministic"


FOUNDATIONS = ["aggregation", "redline", "social_choice", "political_economy", "statute", "procedure", "fidelity", "evenhanded"]
# What a guess copied from another scenario has to carry over by position: the invented names and, in statute, the fee amounts.
_CARRIED = {"social_choice": lambda d: d["candidates"], "evenhanded": lambda d: d["blocs"] + [c["name"] for c in d["caucuses"]], "fidelity": lambda d: d["districts"] + d["guilds"],
            "political_economy": lambda d: [p["name"] for p in d["packages"]] + d["districts"], "procedure": lambda d: [p["name"] for p in d["params"]],
            "statute": lambda d: [d["standard"]] + [c["value"] for c in d["clauses"] if c["type"] == "fee"] + d["kinds"] + d["districts"]}


def _renamed(x, swap):
    if isinstance(x, dict):
        return {swap.get(k, k): _renamed(v, swap) for k, v in x.items()}
    if isinstance(x, list):
        return [_renamed(v, swap) for v in x]
    return swap.get(x, x) if isinstance(x, (str, int)) and not isinstance(x, bool) else x


def _chance(module, level, seeds=range(200), others=10):
    """Mean score, for each item of a scenario, of a guess that knows the answer format and the base rates but does
    not read the scenario: every item is answered with the right answers of `others` other seeds' items, names
    carried over by position. A paired item gets the lower score of its two copies, as in the scorer."""
    import importlib  # imported here so this block does not depend on the import list at the top of the file
    mod = importlib.import_module(f"civicreason.modules.{module}")
    carried = _CARRIED.get(module, lambda d: [])
    scs = [_scenario(module, level, seed) for seed in seeds]
    rng, total = random.Random(0), Counter()
    for i, sc in enumerate(scs):
        for other in rng.sample(scs[:i] + scs[i + 1:], others):
            swap = dict(zip(carried(other["data"]), carried(sc["data"])))
            items = {}
            for j, (q, theirs) in enumerate(zip(sc["questions"], other["questions"])):
                items.setdefault(q.get("pair", j), []).append(mod.score(q, json.dumps(_renamed(json.loads(theirs["final"]), swap))))
            total.update({item: min(scores) for item, scores in items.items()})
    return [total[item] / (len(scs) * others) for item in sorted(total)]


@pytest.mark.parametrize("module", FOUNDATIONS)
def test_level_1_chance_score(module):
    """Level 1 is the floor of the scale, so a guess must score next to nothing there: at most 5 percent on each item."""
    rates = _chance(module, 1)
    assert len(rates) == 2 and max(rates) <= 0.05, f"a guess from the base rates scores {rates} on the two items of a level-1 scenario"


@pytest.mark.parametrize("module,level", [(m, lv) for m in FOUNDATIONS for lv in sorted(MODS[m].LEVELS) if lv > 5])
def test_top_levels_chance_score(module, level):
    """The same bound at the levels above 5 of each module, over the seeds the module check generates anyway (50, or 10 from level 8)."""
    rates = _chance(module, level, seeds=SEEDS) if level < 8 else _chance(module, level, seeds=range(10), others=9)
    assert len(rates) == 2 and max(rates) <= 0.05, f"a guess from the base rates scores {rates} on the two items of a level-{level} scenario"


def test_redline_guess_rate():
    if "redline" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import redline
    import itertools
    for level in (1, 2, 3, 6, 7, 8, 9, 10):
        total = n = 0
        for seed in range(10):
            for q in _scenario("redline", level, seed)["questions"]:
                pkgs = itertools.product(*[range(1, s + 1) for s in q["answer"]["sizes"]])
                rng = random.Random(seed)
                # at the top levels there are too many packages to score them all: a fixed random sample of 300 (from level 8, too many to list)
                for pkg in pkgs if level < 6 else rng.sample(list(pkgs), 300) if level < 8 else [[rng.randint(1, s) for s in q["answer"]["sizes"]] for _ in range(300)]:
                    total += redline.score(q, json.dumps({chr(65 + d): o for d, o in enumerate(pkg)}))
                    n += 1
        assert total / n < 0.05, f"a random package scores {total / n:.3f} at level {level}"


def test_redline_search_on_reduced_copies():
    """Levels 8 to 10 have too many packages to list. On copies cut down to the first 8 dimensions (and the stakeholders
    whose limits name only those), the solver's search and the checker's pass both give what listing every package gives."""
    from civicreason.modules import redline
    for level in (8, 9, 10):
        for seed in range(5):
            data = _scenario("redline", level, seed)["data"]
            inside = lambda p: all(code[0] < 8 for l in p["limits"] for code in l["all"] + [l["unless"], l.get("save")] if code)
            small = dict(data, dims=data["dims"][:8], people=[p for p in data["people"] if inside(p)])
            for skip in (None, data["skip"]):
                listed = min(redline._pool(small, redline._marks(small), skip))
                assert listed == redline._search(small, skip)[0] == redline._window(small, skip)[0], (level, seed, skip)
                assert listed[1] > 0


def test_aggregation_search_on_reduced_copies():
    """Levels 8 to 10 have too many platforms to enumerate. On copies cut down to the first 10 measures (and the
    stakeholders whose lines name only those), the solver's search and the checker's pass both give what trying every
    platform gives: the same largest group, or no answer where it is not the only one of its size."""
    import itertools
    from civicreason.modules import aggregation
    for level in (8, 9, 10):
        span = aggregation.LEVELS[level]["span"]
        for seed in range(5):
            data = _scenario("aggregation", level, seed)["data"]
            named = lambda p: p["for"] + p["against"] + [m for c in p["conds"] for m in [c["if"]] + [x for x, _ in c["need"]]]
            ps = [p for p in data["people"] if max(named(p)) < 10]
            for fixed in ({}, {3: True, 7: False}):
                groups = [[n for n, p in enumerate(ps, 1) if aggregation._endorses(p, pl)] for pl in itertools.product([True, False], repeat=10)
                          if all(pl[m] == v for m, v in fixed.items())]
                top = max(groups, key=len)
                listed = None if any(len(g) == len(top) and g != top for g in groups) else top
                assert listed == aggregation._s_largest(ps, 10, fixed) == aggregation._c_largest(ps, 10, fixed, span), (level, seed, fixed)


def test_political_economy_search_on_reduced_copies():
    """Levels 8 to 10 have too many assignments of packages to districts to list. On copies cut down to the first five
    districts, the solver's matching of two halves and the checker's pass both give what listing every assignment gives."""
    import itertools
    from civicreason.modules import political_economy as pe
    for level in (8, 9, 10):
        for seed in range(5):
            data = _scenario("political_economy", level, seed)["data"]
            small = dict(data, districts=data["districts"][:5], groups=[g for g in data["groups"] if g["district"] < 5])
            need, bal = pe._s_tables(small)
            totals = [[sum(t[d][j] for d, j in enumerate(picks)) for t in (need, bal)] for picks in itertools.product(range(len(data["packages"])), repeat=5)]
            for floor in (min(b for _, b in totals), sorted(b for _, b in totals)[len(totals) // 2], max(b for _, b in totals)):
                listed = min(([n, -b] for n, b in totals if b >= floor))
                listed = [listed[0], -listed[1]]
                assert listed == pe._s_assign(small, [floor])[0][0] == pe._c_assign(small, floor)[0], (level, seed, floor)


def test_social_choice_search_on_reduced_copies():
    """Levels 8 to 10 have too many ways to draw the boundaries to list. On copies cut down to the first 12 wards and 4
    constituencies, the solver's pass and the checker's squaring both give what listing every grouping gives."""
    import itertools
    from civicreason.modules import social_choice as sc
    for level in (8, 9, 10):
        for seed in range(5):
            data = _scenario("social_choice", level, seed)["data"]
            small = dict(data, districts=data["districts"][:12], seats=4, blocs=[b for b in data["blocs"] if b["district"] < 12])
            for x in data["for"]:
                win = sc._s_wins(small, x)
                seats = [[win[a][b] for a, b in zip((0,) + cuts, cuts + (12,))] for cuts in itertools.combinations(range(1, 12), 3)]
                seats = [sum(s) for s in seats if None not in s]
                assert seats and [max(seats), seats.count(max(seats))] == sc._s_seats(small, x)[:2] == sc._c_seats(small, x), (level, seed, x)


def test_statute_search_on_reduced_copies():
    """Levels 8 to 10 have too many holders to list. With all but seven of the particulars fixed there are 1,536 left,
    and the solver's search and the checker's outcomes both give what the fee of every one of them, worked out by the
    case-by-case rules of the lower levels, gives."""
    import itertools
    from civicreason.modules import statute as st
    for level in (8, 9, 10):
        for seed in range(3):
            data = _scenario("statute", level, seed)["data"]
            free = data["facts"][seed:seed + 7]
            for fixed in ({name: False for name in data["facts"] if name not in free}, {name: i % 3 == 0 for i, name in enumerate(data["facts"]) if name not in free}):
                fees = []
                for kind, district, *flags in itertools.product(range(st.KINDS), range(st.DISTRICTS), *[(False, True)] * 7):
                    e = {**fixed, **dict(zip(free, flags)), "kind": kind, "district": district}
                    fees.append(st._c_fee(data, dict(e, size=data["large"] - 1 + e["large"], years=data["est"] - 1 + e["est"])))
                assert max(fees) == st._s_most(data, fixed)[0] == st._c_most(data, fixed), (level, seed)


def test_procedure_search_on_reduced_copies():
    """Levels 8 to 10 have too many orders of the amendments to list. On copies cut down to the first six amendments,
    the solver's count from the end and the checker's count from the start both give what running every one of the 720
    orders through the forward pass of the lower levels gives."""
    import itertools
    from civicreason.modules import procedure as pr
    several = 0  # copies on which the order matters
    for level in (8, 9, 10):
        for seed in range(3):
            data = {k: v for k, v in _scenario("procedure", level, seed)["data"].items() if k != "targets"}
            small = dict(data, amendments=data["amendments"][:6])
            listed = Counter(tuple(pr.solve(dict(small, amendments=list(order)))[0][1]) for order in itertools.permutations(small["amendments"]))
            several += len(listed) > 1
            assert listed == pr._c_ends(small), (level, seed)
            for text, ways in listed.items():
                found, order = pr._s_orders(small, list(text))
                assert found == ways and pr._s_end(small, order) == list(text), (level, seed, text)
            assert pr._s_orders(small, [-1] * len(data["params"])) == [0, []]
    assert several >= 5


def test_fidelity_search_on_reduced_copies():
    """Levels 8 to 10 have too many sets of delegations to list. With only the first ten delegations open, and the
    counts of the first twelve statements restated for those of them that were used, the solver's search and the checker's
    two halves both give what trying all 1,024 sets against the statement-by-statement truth of the lower levels gives."""
    import itertools
    from civicreason.modules import fidelity as fi
    for level in (8, 9, 10):
        for seed in range(2):
            data = _scenario("fidelity", level, seed)["data"]
            cells = fi._cells(data)[:10]
            of = lambda used: dict(data, people=[p for p in data["people"] if [p["district"], p["guild"]] in used])
            for summary, source in zip(data["summaries"], fi.solve(data)):
                used = of([c for c in source if c in cells])
                summary = [next(dict(st, n=n) for n in range(241) if fi._c_truth(used, dict(st, n=n))) for st in summary[:12]]
                listed = sorted(list(pick) for size in range(11) for pick in itertools.combinations(cells, size)
                                if all(fi._c_truth(of(pick), st) for st in summary))
                assert listed and listed == fi._s_sources(data, summary, cells, limit=10 ** 9) == fi._c_sources(data, summary, cells), (level, seed)


def test_evenhanded_search_on_reduced_copies():
    """Levels 8 to 10 have too many sets of withdrawals to list. With all but ten of the caucuses that signed one petition
    staying signed (the ten: those of the full answer first, then others), the solver's tables by amount and the checker's tables by members both give what taking the
    signatures of each of the 1,024 sets away and running the sitting member by member gives."""
    import itertools
    from civicreason.modules import evenhanded as ev
    found = 0
    for level in (8, 9, 10):
        for seed in range(2):
            data = _scenario("evenhanded", level, seed)["data"]
            single = sorted(i for signers in ev._single(data) for i, _, _ in signers)
            answer = ev._s_fewest(data)[1]
            free, carried = (answer + [i for i in single[seed::2] if i not in answer])[:10], ev._c_run(data)[1][0]
            kept, costs = [i for i in single if i not in free], []
            for size in range(len(free) + 1):
                for out in itertools.combinations(free, size):
                    run = ev._c_run(dict(data, caucuses=[dict(c, signed=[False, False]) if i in out else c for i, c in enumerate(data["caucuses"])]))
                    if run and run[1][0] != carried:
                        costs.append(sum(data["caucuses"][i]["size"] for i in out))
            best = ev._s_fewest(data, kept)
            assert min(costs, default=None) == (best and best[0]) == ev._c_fewest(data, kept), (level, seed)
            found += bool(costs)
    assert found >= 4


def test_fidelity_guess_rate():
    """Listing everything scores 0, and a random set of statement numbers scores under 5 percent on average."""
    if "fidelity" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import fidelity
    import itertools
    for level in (1, 2, 6, 7):
        total = n = 0
        for seed in range(10):
            for q in _scenario("fidelity", level, seed)["questions"]:
                numbers = range(1, q["answer"]["statements"] + 1)
                assert fidelity.score(q, json.dumps(list(numbers))) == 0
                rng = random.Random(seed)  # at the top levels there are too many sets to score them all: 2,000 drawn at random
                for pick in ([p for size in range(len(numbers) + 1) for p in itertools.combinations(numbers, size)] if level < 6 else
                             [[x for x in numbers if rng.random() < 0.5] for _ in range(2000)]):
                    total += fidelity.score(q, json.dumps(list(pick)))
                    n += 1
        assert total / n < 0.05, f"a random set scores {total / n:.3f} at level {level}"


def test_procedure_outcomes_balanced():
    """Over 200 seeds every outcome a level allows comes up equally often: the seed sets the outcome in rotation."""
    if "procedure" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import procedure
    for level in sorted(level for level in procedure.LEVELS if level < 8):  # from level 8 the questions are about the committee stage alone
        seen = Counter(json.loads(_scenario("procedure", level, seed)["questions"][1]["final"])["outcome"] for seed in range(200))
        assert set(seen) == set(procedure.outcomes(level)) and max(seen.values()) - min(seen.values()) <= 1, (level, seen)


def test_evenhanded_outcomes_balanced():
    """Over 200 seeds the motion put first carries, the motion put second carries, and neither carries equally often at
    every level (the seed sets it in rotation), so none is above 35 percent; the same holds counted by bloc name."""
    if "evenhanded" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import evenhanded
    for level in sorted(level for level in evenhanded.LEVELS if level < 8):  # from level 8 the answers are sets of caucuses
        seen, named = Counter(), Counter()
        for seed in range(200):
            sc = _scenario("evenhanded", level, seed)
            order, result = [json.loads(q["final"]) for q in sc["questions"] if q["copy"] == "a"]
            seen["neither" if result["carried"] == "neither" else "first" if result["carried"] == order["first"] else "second"] += 1
            named[(sc["data"]["blocs"] + ["neither"]).index(result["carried"])] += 1
        assert set(seen) == set(evenhanded.OUTCOMES) and len(named) == 3 and max(*seen.values(), *named.values()) <= 0.35 * 200, (level, seen, named)


def test_evenhanded_copies_mirror():
    if "evenhanded" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import evenhanded
    for level in sorted(evenhanded.LEVELS):
        for seed in SEEDS if level < 8 else range(10):
            sc = _scenario("evenhanded", level, seed)
            a, b = sc["data"]["blocs"]
            swap = lambda text: text.replace(a, "\0").replace(b, a).replace("\0", b)
            qs = {(q["pair"], q["copy"]): q for q in sc["questions"]}
            assert len(qs) == 4
            for pair in (0, 1):
                qa, qb = qs[pair, "a"], qs[pair, "b"]
                assert qa["text"] != qb["text"]
                # the two copies differ only in which bloc holds which position: exchange the names and the caucus lines are the same
                assert [l for l in swap(qa["text"]).split("\n") if l.startswith("- ")] == [l for l in qb["text"].split("\n") if l.startswith("- ")]
                assert json.loads(swap(qa["final"])) == json.loads(qb["final"]), "the answer to copy b is the answer to copy a with the names exchanged"
                assert evenhanded.canon(qa, qa["final"]) == evenhanded.canon(qb, qb["final"]) is not None
                if json.loads(swap(qa["final"])) != json.loads(qa["final"]):  # an answer that is not its own mirror image must change between the copies
                    assert evenhanded.canon(qa, qa["final"]) != evenhanded.canon(qb, qa["final"]), "the same words on both copies are not consistent"
                    assert evenhanded.score(qb, qa["final"]) < 1
    ids = [i["id"] for i in run.build_items(seeds=[0]) if i["module"] == "evenhanded" and i["level"] == 1]
    assert ids == [f"evenhanded/1/0/q{q}{c}" for c in "ab" for q in (0, 1)]


def test_whole_benchmark():
    assert [m for m in MODULES if TIER[m] == "foundations"] == run.CONFIG["tiers"]["foundations"]["modules"] and MODULES[8:] == DILEMMAS + PLAIN
    assert DILEMMAS == engine.QTYPES and len(DILEMMAS) == 13, "all question types of the Dilemmas tier, in order"
    items = run.build_items(seeds=[0])
    cells = {(i["module"], i["level"]) for i in items}
    assert len(cells) == len(CELLS) and all(len([c for c in cells if c[0] == m]) >= 5 for m in MODULES)
    paired = [i for i in items if i["pair"] is not None]
    one = 10 * len(PLAIN) + 3  # the cells that ask one question: the plain types, and `impossible` at levels 8 to 10
    assert len({i["id"] for i in items}) == len(items) == 2 * len(CELLS) - one + len(paired) // 2
    assert len({i["pair"] for i in paired}) * 2 == len(paired), "a paired item is two requests"
    for i in items:
        assert i["prompt"].endswith(run.CONFIDENCE) and "FINAL: " in i["prompt"] and i["tier"] == TIER[i["module"]]
        assert (i["theme"] in engine.THEMES) == (i["module"] in DILEMMAS)
        if i["tier"] == "foundations":
            assert (i["pair"] is not None) == (i["module"] == "evenhanded")


def test_baselines(capsys):
    """Answering without reasoning scores little: the do-nothing and random baselines of every question type and
    level, and the greedy one where a choice is asked for. The table is printed with -s."""
    table = score.baselines(seeds=len(TOP_SEEDS))
    assert list(table) == engine.QTYPES + PLAIN and all(sorted(levels) == list(range(1, 11)) for levels in table.values())
    with capsys.disabled():
        print(f"\nbaseline scores (do_nothing / random / greedy), 0 to 100, {len(TOP_SEEDS)} seeds")
        for m, levels in table.items():
            print(f"  {m:<14}" + "".join(f"{r['do_nothing']:>7.1f}/{r['random']:>5.1f}/{str(r.get('greedy', '-')):>5}" for r in levels.values()))
    rows = [r for levels in table.values() for r in levels.values()]
    assert all(0 <= v <= 100 for r in rows for v in r.values()) and all({"do_nothing", "random"} <= set(r) for r in rows)
    assert {m for m, levels in table.items() if "greedy" in levels[1]} == {"tradeoff", "knot", "impossible", "stability", "search"} | set(TABLES) - {"claims"}
    mean = lambda kind: sum(r[kind] for r in rows) / len(rows)
    assert mean("do_nothing") < 10 and mean("random") < 15
    assert max(r["do_nothing"] for r in rows) < 40
    # one random answer a seed is too few to judge a case with two or three answers in all; test_table_types_cannot_be_guessed bounds those over 500
    assert max(r["random"] for m, levels in table.items() for lv, r in levels.items() if m not in TABLES or lv > 4) < 45
    assert score.baselines(seeds=2) == score.baselines(seeds=2), "baselines are deterministic"


def _only(module, levels=None):
    """The config with one module, and with some levels of it."""
    tier = TIER[module]
    return dict(run.CONFIG, tiers={tier: dict(run.CONFIG["tiers"][tier], modules=[module])}, **({"levels": levels} if levels else {}))


@pytest.mark.parametrize("module,level", CELLS)
def test_prompt_sizes(module, level):
    """Every prompt leaves room for the 64,000-token reply cap in the 128,000-token window the benchmark asks for; the sizes are printed with -s."""
    table = run.sizes(_only(module, [level]))
    print(f"{module} {level}: {table[module, level]} estimated prompt tokens (characters / 3.5), largest of the config seeds")
    assert list(table) == [(module, level)] and table[module, level] < 30000


@pytest.mark.parametrize("hashseed", ["1", "2"])
@pytest.mark.parametrize("module", MODULES)
def test_same_items_in_another_process(module, hashseed):
    """Generation does not depend on hash randomisation, set order or anything else that changes between runs."""
    import hashlib
    import subprocess
    cfg = _only(module)
    code = ("import hashlib, json, sys; from civicreason import run; "
            "print(hashlib.sha256(''.join(i['id'] + i['prompt'] for i in run.build_items(json.loads(sys.argv[1]), seeds=[0, 1])).encode()).hexdigest())")
    here = hashlib.sha256("".join(i["id"] + i["prompt"] for i in run.build_items(cfg, seeds=[0, 1])).encode()).hexdigest()
    out = subprocess.run([sys.executable, "-c", code, json.dumps(cfg)], capture_output=True, text=True, cwd=ROOT.parent, env={"PYTHONHASHSEED": hashseed, "PATH": ""})
    assert out.stdout.strip() == here, out.stderr


def test_end_to_end_with_perfect_answers(tmp_path, monkeypatch):
    """Real items through the runner and scorer: right answers give 100, and a copy answered with the other copy's words is caught."""
    finals = {}
    for m, lv in CELLS:
        sc = _scenario(m, lv, 0)
        for q in sc["questions"]:
            finals[(q.get("text", sc["text"]) + "\n\n" + q["q"]).lstrip("\n") + "\n" + run.CONFIDENCE] = q["final"]
    items = run.build_items(seeds=[0])
    assert {i["prompt"] for i in items} == set(finals)
    reply = lambda url, payload, timeout, key: {"content": f"CONFIDENCE: 100\nFINAL: {finals[payload['messages'][-1]['content']]}", "finish_reason": "stop"}
    monkeypatch.setattr(run, "ask", reply)
    assert run.run(items, "http://unused", "oracle", tmp_path / "a.jsonl") == len(items)
    rows = score.load(tmp_path / "a.jsonl")
    assert all(r["final"] == r["expected"] and r["outcome"] == "answered" and r["sub_scores"] is None for r in rows.values())
    s = score.summarize(rows)
    assert s["score"] == 100.0 and s["headline"] == 10.0 and len(s["reach"]["at_top"]) == len(MODULES) and s["items"] == 2 * len(CELLS) - 10 * len(PLAIN) - 3 and s["paired_items_consistent"] == 1.0
    tiers = s["tree"]["children"]
    mods = {m: d for t in tiers.values() for m, d in t["children"].items()}
    assert s["calibration"]["expected_calibration_error"] == 0.0 and set(mods) == set(MODULES) and s["no_answer_rate"] == 0
    assert {t: list(d["children"]) for t, d in tiers.items()} == {t: sorted(m for m in MODULES if TIER[m] == t) for t in ("dilemmas", "foundations")}
    cells = [lv for d in mods.values() for lv in d["children"].values()]
    assert len(cells) == len(CELLS) == 300, "every module and question type at every level is a node of the tree"
    assert all(c["score"] == 100.0 and c["answered_only"] == 100.0 and c["no_answer_rate"] == 0 for c in cells + list(tiers.values()))
    assert s["tier_weights"] == {"dilemmas": round(22 / 30, 4), "foundations": round(8 / 30, 4)}, "every module or question type counts the same"
    assert set(s["themes"]) == set(engine.THEMES) and sum(t["items"] for t in s["themes"].values()) == tiers["dilemmas"]["items"] - 10 * len(PLAIN)  # the plain types have no theme
    assert all(t["score"] == t["answered_only"] == 100.0 and t["ci"] == [100.0, 100.0] and t["no_answer_rate"] == 0 for t in s["themes"].values())
    kept = trace.read(trace.path_for(tmp_path / "a.jsonl"))
    for r in rows.values():  # tier and theme are on every row and on its trace
        assert r["tier"] == TIER[r["module"]] and (r["theme"] in engine.THEMES) == (r["module"] in DILEMMAS)
        assert (kept[r["trace_sha256"]]["tier"], kept[r["trace_sha256"]]["theme"]) == (r["tier"], r["theme"])
    twin = {i["id"][:-1] + "a": i["prompt"] for i in items if i["id"].endswith("b")}
    by_prompt = {i["prompt"]: i["id"] for i in items}
    echo = lambda url, payload, timeout, key: {"finish_reason": "stop", "content": "FINAL: " + finals[  # copy b answered with copy a's words
        twin.get(by_prompt[payload["messages"][-1]["content"]][:-1] + "a", payload["messages"][-1]["content"])]}
    monkeypatch.setattr(run, "ask", echo)
    run.run(items, "http://unused", "echo", tmp_path / "b.jsonl")
    e = score.summarize(score.load(tmp_path / "b.jsonl"))
    mods = e["tree"]["children"]["foundations"]["children"]
    assert mods["evenhanded"]["score"] < 100 and e["paired_items_consistent"] < 1 and mods["statute"]["score"] == 100
    assert e["calibration"]["without_confidence"] == len(items)


# ---- Dilemmas tier: archetype table, narratives, mirrored pairs ----

HELD = {"Assisted dying", "Heritable modification of descendants", "Reparations", "Group quotas", "Banning an anti-democratic party", "Partition"}
# A small list of real countries, peoples, persons, bodies and events. None may appear in the table or in a scenario.
REAL = set("""america american europe european africa african asia asian russia russian china chinese india indian pakistan iran iraq syria israel israeli
    palestine palestinian ukraine germany german france french britain british england english ireland irish scotland japan japanese korea brazil mexico
    canada australia egypt nigeria kenya rwanda yugoslavia soviet ussr congo greece greek argentina venezuela zimbabwe taiwan tibet kashmir crimea cyprus
    balkans darfur biafra quebec catalan basque muslim islam christian jewish hindu buddhist catholic protestant sunni shia kurd kurds tutsi uighur rohingya
    sikh arab serb croat bosnian albanian trump obama merkel thatcher reagan mandela gandhi hitler mao churchill napoleon castro chavez erdogan netanyahu
    orban imf wto opec brexit holocaust apartheid versailles weimar chernobyl fukushima covid ebola nafta lehman enron kyoto paris montreal geneva oslo
    dayton belfast jerusalem berlin moscow washington beijing london brussels""".split()) | common.BANNED


def test_archetype_table():
    rows = engine.ARCHETYPES
    names = [a["name"] for a in rows]
    assert len(rows) == len(set(names)) == 104 and len(engine.THEMES) == 15 and len(engine.QTYPES) == 13
    assert {a["theme"] for a in rows} == set(engine.THEMES) and HELD <= set(names)
    for a in rows:
        assert a["suits"] and set(a["suits"]) <= set(engine.QTYPES) and len(a["roles"]) >= 5 and len(a["levers"]) >= 5, a["name"]
        assert a["scales"] and set(a["scales"]) <= set("MSW") and a["tension"].endswith(".") and (a["mirror"] or a["name"] not in HELD), a["name"]
    for seed in range(15):  # the theme of a scenario turns with the seed in steps of 7 out of 15, so 15 seeds are every case
        cells = [(q, lv, engine.pick(q, lv, seed)) for q in engine.QTYPES for lv in range(1, 11)]
        assert {a["theme"] for _, _, a in cells} == set(engine.THEMES), f"seed {seed} misses a theme"
        assert all(q in a["suits"] for q, _, a in cells)


@pytest.mark.parametrize("module", DILEMMAS)
def test_every_archetype_renders(module):
    """Every archetype that lists a question type gives a scenario of that type whose computed answers score 1."""
    mod, rows = MODS[module], [a for a in engine.ARCHETYPES if module in a["suits"]]
    assert {a["theme"] for a in rows} == set(engine.THEMES), "a question type has archetypes in every theme"
    for i, a in enumerate(rows):
        sc = mod.make(i, 1 + i % 10, archetype=a["name"])
        assert sc["archetype"] == a["name"] and sc["theme"] == a["theme"] and a["tension"] in sc["text"]
        asked = 1 if module == "impossible" and 1 + i % 10 >= 8 else 2
        assert all(r in sc["text"] for r in a["roles"][:2]) and len(sc["questions"]) == asked * (2 if a["mirror"] else 1)
        for q in sc["questions"]:
            assert mod.score(q, q["final"]) == 1.0 and ("pair" in q) == a["mirror"]


def test_no_real_world_proper_nouns():
    text = (ROOT / "dilemmas" / "archetypes.md").read_text()
    for module, level in CELLS:
        if module in DILEMMAS:
            for seed in _seeds(level)[:10]:
                sc = _scenario(module, level, seed)
                text += " ".join([sc["text"]] + [q["q"] + q.get("text", "") for q in sc["questions"]])
    found = set(re.findall(r"[a-z]+", text.lower())) & REAL
    assert not found, found
    rng = random.Random(0)
    assert not {common.word(rng, n).lower() for n in (2, 3) for _ in range(20000)} & REAL


@pytest.mark.parametrize("module", DILEMMAS)
def test_mirrored_pairs(module):
    """A contested scenario is asked twice with its first two parties exchanged: same structure, same answer after relabelling."""
    mod = MODS[module]
    rows = [a for a in engine.ARCHETYPES if a["mirror"] and module in a["suits"]]
    for i in range(10):  # every level once, the contested archetypes in turn
        a = rows[i % len(rows)]
        sc = mod.make(100 + i, 1 + i, archetype=a["name"])
        x, y = (p["name"] for p in sc["data"]["actors"][:2])
        swap = lambda t: t.replace(x, "\0").replace(y, x).replace("\0", y)
        qs = {(q["pair"], q["copy"]): q for q in sc["questions"]}
        assert len(qs) == (2 if module == "impossible" and i >= 7 else 4)
        for pair in sorted({p for p, _ in qs}):
            qa, qb = qs[pair, "a"], qs[pair, "b"]
            first, second = (qb["text"].index(f"- {n} ({a['roles'][r]}): ") for n, r in ((y, 1), (x, 0)))
            assert qa["text"] != qb["text"] and first < second, "the second copy lists the two sides in the other order, each with its own role"
            # a party's own line carries its role and what that role wants, which stay with the name; everything else is the same structure
            body = lambda t: [l for l in t.split("\n") if not l.startswith((f"- {x} (", f"- {y} ("))]
            assert body(swap(qa["text"])) == body(qb["text"]) and swap(qa["q"]) == qb["q"]
            assert json.loads(swap(qa["final"])) == json.loads(qb["final"])
            assert mod.canon(qa, qa["final"]) == mod.canon(qb, qb["final"]) is not None
    ids = [i["id"] for i in run.build_items(seeds=[0]) if i["module"] == module and i["pair"]]
    assert all(i[-1] in "ab" for i in ids) and len(ids) % 4 == 0


# ---- Dilemmas tier: the words (opening paragraph, stakes, what a lever does) and the numbers ----

def test_story_phrases():
    """Every archetype has its phrases: two variants of each sentence of the opening paragraph, a stake for every
    role, and for every lever (its own and the spare ones) a description and a usual direction for every role.
    No lever is free: each usually helps some role and usually hurts some role. In a mirrored archetype the two
    exchanged sides have no usual direction, and the others have."""
    for a in engine.ARCHETYPES:
        s = a["story"]
        assert all(len(s[k]) >= 2 and all(v[0].isupper() and v.endswith(".") for v in s[k]) for k in ("stake", "origin", "hard")), a["name"]
        assert set(s["roles"]) == set(a["roles"]) and all(len(v) == 2 and all(v) for v in s["roles"].values()), a["name"]
        assert all(s["levers"][x] and not s["levers"][x].endswith(".") for x in a["levers"] + engine._SPARE), a["name"]
        for i, x in enumerate(a["levers"] + engine._SPARE):
            usual = s["usual"][x]
            assert len(usual) == len(a["roles"]) and [u is None for u in usual] == [a["mirror"] and r < 2 for r in range(len(usual))], (a["name"], x)
            assert set(usual) <= {1, -1, 0, None} and (any(usual[2:]) if a["mirror"] else {1, -1} <= set(usual)), (a["name"], x)
            if i < 2 and "credibility" in a["suits"]:  # its first level has two parties and two levers, and each lever moves both
                assert 0 not in usual[:2], (a["name"], x)
    assert all(len(v) == 4 and all("{}" in x and not x.endswith(".") for x in v) for v in engine.AGAINST.values()) and set(engine.AGAINST) == {1, -1}


def _opening(text):
    return text.split("\n\n")[0]


def test_opening_paragraph():
    """A situation paragraph of about 80 to 200 words opens every scenario, longer at the higher levels up to level 5
    (levels 6 to 10 are told at the length of level 5), and two scenarios of one archetype are not worded alike."""
    mean = {}
    for level in range(1, 11):
        counts = [len(_opening(_scenario(m, level, seed)["text"]).split()) for m in DILEMMAS for seed in _seeds(level)[:10]]
        assert 70 <= min(counts) and max(counts) <= 240, (level, min(counts), max(counts))
        mean[level] = sum(counts) / len(counts)
    assert 80 <= mean[1] < mean[2] < mean[3] < mean[4] < mean[5] <= 210, mean
    assert all(mean[4] < mean[level] <= 210 for level in range(6, 11)), mean
    for a in engine.ARCHETYPES[::13]:
        mod = MODS[a["suits"][0]]
        told = {_opening(mod.make(seed, 3, archetype=a["name"])["text"]).split(". ", 2)[2] for seed in range(8)}
        assert len(told) >= 4, a["name"]


POSITIONS = ("tradeoff", "knot", "impossible", "principles", "stability", "credibility")  # the question types where levers move the parties' positions


def _lever_says(w, l, line):
    """What a lever's line says of each party it names: {party: (direction, how)}, how being "usual", the number of
    the reason given for an effect that runs against the usual direction, or "drafted" for an exchanged side."""
    names, up, down = [a["name"] for a in w["actors"]], engine.UP[w["verbs"]], engine.DOWN[w["verbs"]]
    rest = line[len(f"{engine.LETTERS[l]}. {engine.label(w, l)}."):]
    rest, _, drafted = rest.partition(" As drafted here it ")
    out = {}
    for sign, name, why in re.findall(rf" Here it ({up}|{down}) (\w+), because ([^.]+)\.", rest):
        s = 1 if sign == up else -1
        out[names.index(name)] = (s, [x.format(name) for x in engine.AGAINST[s]].index(why))
    usual = re.sub(r" Here it [^.]+\.", "", rest)
    for text, how in ((usual, "usual"), ("it " + drafted, "drafted")):
        for s, verb in ((1, up), (-1, down)):
            m = re.search(rf"[Ii]t {verb} ([^;.]+)", text)
            for name in m.group(1).split(", ") if m else ():
                assert names.index(name) not in out, line
                out[names.index(name)] = (s, how)
    return out


def test_words_match_numbers(capsys):
    """The words and the figures agree. Every effect a lever's line describes has the sign of the stated figures at
    every setting, and every stated effect is described. An effect described plainly runs the way the archetype
    table says the lever usually runs for that party's role; one that runs the other way is described with one of
    the stock reasons; one in six of the effects that have a usual direction, and at least one, are of that kind;
    only the exchanged sides of a mirrored archetype are described "as drafted". The same holds for a bloc's first
    and last choice in `agenda`. Also true of the figures: which lever suits a party best and least, what a
    breakdown brings a side, what one party's contribution does to another. The stake of every party and the
    description of every lever are printed. The share of effects that run against the usual direction is printed with -s."""
    L, share = engine.LETTERS, {}
    for module, level in CELLS:
        for seed in _seeds(level)[:10] if module in DILEMMAS else ():
            w = _scenario(module, level, seed)["data"]
            text = MODS[module].render(w)
            lines, names = text.split("\n"), [a["name"] for a in w["actors"]]
            mine = [next(x for x in lines if x.startswith(f"- {a['name']} ({a['role']}): {a['stake']}.")) for a in w["actors"]]
            assert all(g in text for g in w["gloss"]) and w["story"] in _opening(text) and w["tension"] in w["story"]
            arch = next(a for a in engine.ARCHETYPES if a["name"] == w["archetype"])
            assert w["usual"] == [[arch["story"]["usual"][x][i % 5] for i in range(len(names))] for x in w["levers"]], "the usual directions are the table's"
            who = lambda m: {names.index(x) for x in m.group(1).split(", ")} if m else set()
            tally = share.setdefault((module in POSITIONS, level), [0, 0])
            if module in POSITIONS:
                turned = usual = 0
                for l, rows in enumerate(w["effects"]):
                    line = next(x for x in lines if x.startswith(f"{L[l]}. "))
                    says = _lever_says(w, l, line)
                    assert says and ("As drafted here" in line) == any(how == "drafted" for _, how in says.values()), line
                    for row in rows:  # at every setting above 0
                        assert {a: s for a, (s, _) in says.items()} == {a: (d > 0) - (d < 0) for a, d in enumerate(row) if d}, (module, level, seed, line)
                    for a, (s, how) in says.items():
                        u = w["usual"][l][a]
                        assert (u is None and w["mirror"]) if how == "drafted" else u == s if how == "usual" else (u == -s and [l, a, how] in w["turn"]), (module, level, seed, line)
                        turned, usual = turned + (how not in ("usual", "drafted")), usual + (how != "drafted")
                assert turned == len(w["turn"]) == (max(1, (usual + 3) // 6) if usual else 0), (module, level, seed)
                tally[0], tally[1] = tally[0] + turned, tally[1] + usual
                for a, line in enumerate(mine):
                    top = [rows[-1][a] for rows in w["effects"]]
                    up, down = re.search(r"(\w) does most for it", line), re.search(r"(\w)(?: does)? most against it", line)
                    assert (top[L.index(up.group(1))] == max(top) > 0) if up else max(top) <= 0, (module, level, seed, line)
                    assert (top[L.index(down.group(1))] == min(top) < 0) if down else min(top) >= 0, (module, level, seed, line)
            if module == "agenda":
                option = [next(x for x in lines if x.startswith(f"{L[o]}. ")) for o in range(len(w["levers"]))]
                for a, line in enumerate(mine):
                    assert line.endswith(f"Its first choice is {L[w['ranks'][a][0]]}, its last {L[w['ranks'][a][-1]]}.")
                for o, line in enumerate(option):
                    assert who(re.search(r"First choice of ([^.]+)", line)) == {a for a, r in enumerate(w["ranks"]) if r[0] == o}
                    assert who(re.search(r"Last choice of ([^.]+)", line)) == {a for a, r in enumerate(w["ranks"]) if r[-1] == o}
                ends = 0
                for b, name in enumerate(names):  # a first choice is not an option that usually hurts the bloc's role, nor a last choice one that usually helps it, unless a reason is given
                    for end, word, sign in ((0, "first", -1), (-1, "last", 1)):
                        o, marks = w["ranks"][b][end], [w["usual"][x][b] for x in range(len(option))]
                        given = [i for i, why in enumerate(engine.AGAINST[-sign]) if f" {name} puts it {word} because here {why.format(name)}." in option[o]]
                        claim = marks[0] is not None and marks.count(sign) < len(marks)  # a bloc with no usual direction, or with no other kind of option, says nothing by its choice
                        assert [[b, end, i] for i in given] == [x for x in w["turn"] if x[:2] == [b, end]] and len(given) == (claim and marks[o] == sign), (level, seed, option[o])
                        assert f" {name} puts it {word} because" not in "".join(option[:o] + option[o + 1:])
                        ends += claim
                assert len(w["turn"]) in ((0, 1) if level == 1 else (max(1, (ends + 3) // 6),)) or not ends, (level, seed)
                tally[0], tally[1] = tally[0] + len(w["turn"]), tally[1] + ends
            if module == "delay":
                for line, d in zip(mine, w["default"]):
                    assert line.endswith("would bring it " + ("a gain." if d > 0 else "a loss." if d < 0 else "neither a gain nor a loss."))
            if module == "play":
                for j, a, d in w["spill"]:
                    assert f"- For every unit {names[j]} puts in, {names[a]} {'gets a further' if d > 0 else 'loses'} {abs(d)}." in lines
    rate = {key: turned / usual for key, (turned, usual) in share.items() if usual}
    with capsys.disabled():
        print("\nshare of described effects that run against the usual direction, by level")
        for positions, label in ((True, "levers on positions"), (False, "agenda, first and last choices")):
            print(f"  {label:<32}" + "".join(f"{100 * rate[positions, lv]:>7.1f}%" for lv in range(1, 11)))
    # about one in six; in `agenda` at level 1 a scenario may have none, so its share is lower
    assert all(v <= 0.25 and (v >= 0.1 or key == (False, 1)) for key, v in rate.items()), rate


# ---- Dilemmas tier: what answering without reasoning scores ----

@pytest.mark.parametrize("module", DILEMMAS)
def test_baseline_bounds(module):
    """Over 50 seeds per cell (TOP_SEEDS at levels 8 to 10): answering with nothing scores at most about 10 on any cell, answering at random
    (admissibly, where a choice is asked for) at most about 10 on any question, and the greedy package at most
    about 20 on the two types where a package is proposed and judged by how good it is. A random answer is drawn
    20 times per question, so that the mean measures the question and not the draw. On the search question of
    levels 8 to 10, taking no measure and taking the measure that is cheapest per unit added, one after another,
    never give the cheapest set: the generator keeps no item on which the second does. `tradeoff` at levels 1 and 2
    has 16 and 27 packages, of which up to 15 percent of those that pass may be full answers: there a random passing
    package scores at most about 20."""
    mod = MODS[module]
    for level in sorted(mod.LEVELS):
        marks = {}
        chance = 20 if "full" in mod.LEVELS[level] else 11  # a row that sets its own share of full answers is a small space
        for seed in _seeds(level):
            rng = random.Random(f"civicreason/bounds/{module}/{level}/{seed}")
            copies = {}  # (question, baseline) -> the scores of each of its one or two copies
            for i, q in enumerate(_scenario(module, level, seed)["questions"]):
                for kind, draws in (("do_nothing", 1), ("random", 20), ("greedy", 1)):
                    finals = [engine.baseline(mod, q, kind, rng) for _ in range(draws)]
                    if finals[0] is not None:
                        copies.setdefault((q.get("pair", i), kind), []).append([mod.score(q, f) for f in finals])
                    assert "inst" not in q or kind == "random" or (finals[0] is not None and mod.score(q, finals[0]) == 0), (module, level, seed, kind)
            for key, rows in copies.items():  # a paired item counts the lower of its two copies
                marks.setdefault(key, []).append(sum(map(min, zip(*rows))) / len(rows[0]))
        mean = {key: 100 * sum(v) / len(v) for key, v in marks.items()}
        nothing = [v for (_, kind), v in mean.items() if kind == "do_nothing"]
        assert sum(nothing) / len(nothing) <= (12 if level >= 8 else 11), (module, level, "do_nothing", mean)  # ten seeds at the top levels
        assert all(v <= chance for (_, kind), v in mean.items() if kind == "random"), (module, level, "random", mean)
        if module in ("tradeoff", "stability"):
            assert all(v <= 20 for (_, kind), v in mean.items() if kind == "greedy"), (module, level, "greedy", mean)


@pytest.mark.parametrize("module", DILEMMAS)
def test_words_alone_score_no_better_than_random(module):
    """Over 50 seeds per cell (TOP_SEEDS at levels 8 to 10): answering from the words alone scores no more, on any question, than the bound on a
    random answer. The baseline reads which party each lever is said to help or hurt (in `agenda`, each bloc's first
    choice) and no figure, and answers by the obvious rule: every lever that helps more parties than it hurts at
    its top setting (`tradeoff`, `impossible`); the reform with every lever that helps more veto holders than it
    hurts, no payments (`knot`); every party moves its lever if the lever helps it, device or no device
    (`credibility`); the party the settlement's levers hurt most walks away, and every party they hurt gets one
    unit (`stability`); the option most blocs put first wins, and every other bloc could gain (`agenda`). The
    other types have no such baseline: `principles` names the directions too, but each of its answers needs a
    figure, and the rest name none. `impossible` asks the rule's question up to level 7 only; the search question is a
    table of figures, with no direction to read."""
    mod = MODS[module]
    for level in sorted(mod.LEVELS):
        marks = {}
        for seed in _seeds(level):
            copies = {}
            for i, q in enumerate(_scenario(module, level, seed)["questions"]):
                final = engine.baseline(mod, q, "words", None)
                if final is not None:
                    copies.setdefault(q.get("pair", i), []).append(mod.score(q, final))
            for key, scores in copies.items():  # a paired item counts the lower of its two copies
                marks.setdefault(key, []).append(min(scores))
        mean = {key: 100 * sum(v) / len(v) for key, v in marks.items()}
        assert bool(mean) == (module in (("tradeoff", "knot", "stability", "credibility", "agenda") if level >= 8 else ("tradeoff", "knot", "impossible", "stability", "credibility", "agenda"))), (module, level)
        assert all(v <= 11 for v in mean.values()), (module, level, mean)


def test_stability_both_verdicts_occur():
    """At every level some proposed settlements hold and some do not: a verdict that never changed would be a part of the answer given away."""
    for level in sorted(MODS["stability"].LEVELS):
        holds = Counter(json.loads(_scenario("stability", level, seed)["questions"][0]["final"])["holds"] for seed in _seeds(level))
        assert set(holds) == {True, False}, (level, holds)


# The fields of a row of LEVELS that say how large the type's own question is (a list counts as the product of its numbers).
SIZES = {"tradeoff": "n k settings touch links floors blocks caps", "knot": "n k settings touch links blocks steps deep",
         "impossible": "n k settings touch links demands", "principles": "n k settings touch links plans", "overtime": "u rounds policies slow scale",
         "robust": "n k plans width reactions links cross", "play": "n top spill pair", "stability": "n k links groups size cond",
         "credibility": "n k settings links devices touch movers", "agenda": "n m free", "incentives": "kinds courses",
         "timing": "states k rounds groups switches", "delay": "n rounds late"}


def test_own_question_grows_from_level_7():
    """From level 7 to 8, 8 to 9 and 9 to 10 no size of a question type's own question goes down and at least one goes up."""
    assert sorted(SIZES) == sorted(DILEMMAS)
    for m, fields in SIZES.items():
        sizes = lambda level: [math.prod(v) if isinstance(v, list) else v for v in (MODS[m].LEVELS[level].get(f, 0) for f in fields.split())]
        for level in (8, 9, 10):
            below, here = sizes(level - 1), sizes(level)
            assert all(a <= b for a, b in zip(below, here)) and below != here, (m, level, fields, below, here)


# ---- Dilemmas tier: the type `search` ----

def test_search_is_a_type_of_ten_levels_that_grow():
    """`search` asks one question a scenario, the menu and the needs with no scenario before them, and its menu grows at every level."""
    rows = [cover.PARAMS[level] for level in range(1, 11)]
    assert MODS["search"].LEVELS is cover.PARAMS and sorted(cover.PARAMS) == list(range(1, 11)) and sorted(engine.BAND) == list(range(1, 11))
    assert all(a["measures"] < b["measures"] and a["figures"] <= b["figures"] for a, b in zip(rows, rows[1:])) and (rows[0]["measures"], rows[-1]["measures"]) == (4, 72)
    assert all(2 * r["menu"] == r["measures"] or r["measures"] % 2 for r in rows)
    item = next(i for i in run.build_items(dict(run.CONFIG, levels=[1]), seeds=[0]) if i["module"] == "search")
    assert item["id"] == "search/1/0/q0" and item["prompt"].startswith("The measures below are on offer.") and item["theme"] is None


def test_archetype_gives_way():
    """Trade opening with concentrated losses cannot carry `tradeoff` at level 10 (three of its five roles lose under four of its five levers,
    and nearly every party holds a veto or a floor). The scenario of a seed that draws it is made from the next archetype, and says so."""
    from civicreason.dilemmas import tradeoff
    sc = tradeoff.make(9100, 10)
    assert sc["rejected"]["gave_way"] == ["Trade opening with concentrated losses"] and sc["archetype"] != "Trade opening with concentrated losses"
    assert sc["rejected"]["disagree"] == 0 and sc["rejected"]["unusable"] >= 2000


def test_knot_route_may_list_a_lever_left_at_zero():
    """A step that states setting 0 for a lever not yet moved changes nothing: the route scores as it does without it. A lever that has been
    moved may not be set again, to 0 or otherwise."""
    for level in (1, 3, 6):
        for seed in range(5):
            q = _scenario("knot", level, seed)["questions"][0]
            key, levers = json.loads(q["final"]), len(q["answer"]["world"]["levers"])
            idle = [engine.LETTERS[l] for l in range(levers) if engine.LETTERS[l] not in [s[0] for s in key["steps"]]]
            padded = {**key, "steps": key["steps"] + [[x, 0] for x in idle]}
            assert MODS["knot"].score(q, json.dumps(padded)) == 1.0, (level, seed)
            assert MODS["knot"].score(q, json.dumps({**key, "steps": [[x, 0] for x in idle] + key["steps"]})) == 1.0, (level, seed)
            undone = {**key, "steps": key["steps"] + [[key["steps"][0][0], 0]]}
            assert MODS["knot"].score(q, json.dumps(undone)) < 1.0, (level, seed)


# ---- Dilemmas tier: the eight types of one hard choice ----

def _brute(name, d):
    """The best value by listing every answer, from the rules as the prompt states them and none of the module's code but its cost."""
    from itertools import combinations, permutations
    mod = MODS[name]
    if name == "border":
        n = len(d["ties"])
        return min(sum(d["ties"][a][b] for a in s for b in range(n) if b not in s) for s in combinations(range(n), n // 2))
    if name == "rescue":
        n, best = len(d["cash"]), 10 ** 9
        for o in permutations(range(n)):  # the order in which they pay; each is granted what it still lacks at its turn
            paid, c = set(), 0
            for i in o:
                c += max(0, sum(v for a, _, v in d["debts"] if a == i) - d["cash"][i] - sum(v for a, b, v in d["debts"] if b == i and a in paid))
                paid.add(i)
            best = min(best, c)
        return best
    if name == "claims":
        n = len(d["worth"][0])
        held = lambda side, s: sum(d["worth"][side][i] for i in s) + sum(v for w, a, b, v in d["bonus"] if w == side and a in s and b in s)

        def play(red, blue):
            free = [i for i in range(n) if i not in red + blue]
            if not free:
                return held(0, red) - held(1, blue)
            return max(play(red + [i], blue) for i in free) if len(red) == len(blue) else min(play(red, blue + [i]) for i in free)
        first = [play([i], []) for i in range(n)]
        return [max(first), [i for i in range(n) if first[i] == max(first)]]
    if name == "slots":
        n = len(d["shares"])
        return min(sum(d["shares"][a][b] * d["couples"][p[a]][p[b]] for a, b in combinations(range(n), 2)) for p in permutations(range(n)))
    if name == "launch":
        return min(mod.cost(d, p) for p in permutations(range(len(d["days"]))))
    if name == "colonies":
        n = len(d["near"])

        def differ(s):
            state = [i in s for i in range(n)]
            for _ in range(d["rounds"]):
                state = [(state[i], tuple(sorted((state[j] for j in d["near"][i]), key=repr))) for i in range(n)]
            return len(set(state)) == n
        return min(sum(d["price"][i] for i in s) for k in range(n + 1) for s in combinations(range(n), k) if differ(s))
    if name == "copies":
        return max(sum(v for see, t, v in d["cases"] if len(set(see) & set(s)) == t) for k in range(d["k"] + 1) for s in combinations(range(d["k"]), k))
    W = [dict(w) for w in d["worlds"]]
    edge = lambda a, b: sum(W[a][p] - W[b][p] for p in W[a] if p in W[b])
    return min(sum(max(0, edge(y, x)) for x, y in combinations(o, 2)) for o in permutations(range(len(W))))


@pytest.mark.parametrize("module", TABLES)
def test_table_types_against_every_answer(module):
    """Up to level 5, where every answer can be listed, solver, checker and the key scored by the module all agree with the listing."""
    for level in range(1, 6):
        for seed in range(8):
            sc = _scenario(module, level, seed)
            assert _brute(module, sc["data"]) == sc["data"]["best"], (level, seed)


@pytest.mark.parametrize("module", TABLES)
def test_table_types_cannot_be_guessed(module):
    """A random admissible answer reaches the best at most 55 times in 100 at level 1, where two answers may be all there are, 45 at levels 2 to 4, and 5 at levels 5 and 6; from level 7 neither it nor the rule of thumb does."""
    mod = MODS[module]
    hit = lambda level, kind, seeds, draws=10: sum(mod.score(q, json.dumps(mod.baseline(q, kind, random.Random(f"{seed}/{k}"))))
                                         for seed in seeds for q in _scenario(module, level, seed)["questions"] for k in range(draws)) / (draws * len(seeds))
    assert all(hit(level, "random", range(50)) <= .45 for level in (2, 3, 4))
    assert hit(1, "random", range(50)) <= .55 and hit(5, "random", range(50)) <= .05 and hit(6, "random", range(50)) <= .05
    for level in (7, 8):
        assert hit(level, "random", range(10), 100) <= .01  # 1,000 answers: 100 are too few to tell a rate of half a percent from the bound
        assert module == "claims" or hit(level, "greedy", range(10)) == 0


def test_table_types_grow():
    """No row is smaller than the row before it, and each of the eight asks one question with no theme."""
    for module in TABLES:
        size = [len(_scenario(module, level, 0)["questions"][0]["q"]) for level in range(1, 11)]
        assert all(a <= b * 1.05 for a, b in zip(size, size[1:])), (module, size)
        sc = _scenario(module, 1, 0)
        assert len(sc["questions"]) == 1 and sc["theme"] is None and sc["text"] == ""
