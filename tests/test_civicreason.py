"""CivicReason: runner and scorer self-checks, standard-library-only rule, and per-module generator checks."""
import ast
import functools
import importlib
import json
import random
import sys
from pathlib import Path

import pytest

from civicreason import run, score

ROOT = Path(run.__file__).parent
MODULES = [m for m in run.CONFIG["modules"] if (ROOT / "modules" / f"{m}.py").exists()]
CELLS = [(m, lv) for m in MODULES for lv in sorted(importlib.import_module(f"civicreason.modules.{m}").LEVELS)]
SEEDS = range(50)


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
    assert score.classify("FINAL: 4", "length", is4)[1:] == ("answered", 1.0)  # cut for length after the answer: still an answer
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
    assert s["headline_ci"][0] <= s["headline"] <= s["headline_ci"][1] and s["items"] == 40
    by_hand = 100 * sum(sum(r["score"] for r in a.values() if r["module"] == m and r["level"] == lv) / 10 for m in ("alpha", "beta") for lv in (12, 60)) / 4
    assert abs(s["headline"] - by_hand) < 0.01
    assert set(s["tree"]["children"]["foundations"]["children"]["alpha"]["children"]) == {"12", "60"}
    assert score.compare(a, b)["separable"] and not score.compare(b, c)["separable"]
    assert score.compare(a, a)["diff"] == 0
    table, sums = score.rank({"a": a, "b": b, "c": c})
    assert [r["model"] for r in table] == ["a", "b", "c"]
    assert table[0]["vs_next"]["separable"] and not table[1]["vs_next"]["separable"] and table[2]["vs_next"] is None
    text = score.render(table, sums)
    assert "NOT SEPARABLE" in text and "pass" not in text.lower() and "fail" not in text.lower()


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
    assert tree["score"] == s["headline"] == tree["children"]["foundations"]["score"] and tree["ci"] == s["headline_ci"] and tree["path"] == ""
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
    assert s["answered_only"] == score.summarize(answered)["headline"] > s["headline"] and 0 < s["no_answer_rate"] < 1
    assert s["outcomes"] == {"answered": len(answered), "no_answer": len(rows) - len(answered), "truncated": 0, "api_error": 0}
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
    assert s["tier_weights"] == {"dilemmas": 0.6, "foundations": 0.4} and abs(s["headline"] - (0.6 * d + 0.4 * f)) < 0.02
    units = [m["score"] for t in tiers.values() for m in t["children"].values()]
    assert len(units) == 5 and abs(s["headline"] - sum(units) / 5) < 0.02
    assert [r["weights"]["dilemmas"] for r in s["sensitivity"]] == list(score.SENSITIVITY)
    for r in s["sensitivity"]:
        w = r["weights"]["dilemmas"]
        assert abs(r["headline"] - (w * d + (1 - w) * f)) < 0.02 and r["ci"][0] <= r["headline"] <= r["ci"][1]
        assert score.summarize(rows, weights=r["weights"])["headline"] == r["headline"]
    heavy = score.summarize(rows, weights={"dilemmas": 7, "foundations": 3})
    assert heavy["tier_weights"] == {"dilemmas": 0.7, "foundations": 0.3} and abs(heavy["headline"] - (0.7 * d + 0.3 * f)) < 0.02
    assert heavy["tree"]["children"]["dilemmas"]["weight"] == 0.7 and heavy["tree"]["children"]["dilemmas"]["score"] == d
    # a weight for a tier the file does not have changes nothing
    assert score.summarize(_rows(0.9, 4), weights={"dilemmas": 0.7, "foundations": 0.3})["headline"] == score.summarize(_rows(0.9, 4))["headline"]
    assert score.compare(rows, rows, weights={"dilemmas": 1})["diff"] == 0 and "with tier weights" in score.render(*score.rank({"m": rows}))


# ---- modules: generated items, solver against independent checker, scoring ----

@functools.lru_cache(maxsize=None)
def _scenario(module, level, seed):
    return importlib.import_module(f"civicreason.modules.{module}").make(seed, level)


def _bumped(x):
    """Every copy of a parsed answer with exactly one value changed: an integer raised by one, a name misspelt, a null filled in."""
    if isinstance(x, int) and not isinstance(x, bool):
        yield x + 1
    elif isinstance(x, str):
        yield x + "x"
    elif x is None:
        yield 0
    elif isinstance(x, list):
        for i, v in enumerate(x):
            for b in _bumped(v):
                yield x[:i] + [b] + x[i + 1:]
    elif isinstance(x, dict):
        for k, v in x.items():
            for b in _bumped(v):
                yield {**x, k: b}


JUNK = ("", "{", "null", "[]", "{}", "[1, 2", '"x"', "7", "NaN", '{"a": null}', '[["a"]]', '{"a": {"b": []}}', '{"A": 1e999}', "[null, null]")


@pytest.mark.parametrize("module,level", CELLS)
def test_module(module, level):
    mod = importlib.import_module(f"civicreason.modules.{module}")
    texts = set()
    for seed in SEEDS:
        sc = _scenario(module, level, seed)
        answer = mod.solve(sc["data"])
        assert answer is not None and answer == mod.check(sc["data"]), f"solver and checker differ at seed {seed}"
        assert sc["rejected"]["disagree"] == 0, f"seed {seed}: a rejected draw had solver and checker computing different answers"
        assert len(sc["questions"]) >= 2
        for q in sc["questions"]:
            assert mod.score(q, q["final"]) == 1.0
            bumped = [mod.score(q, json.dumps(b)) for b in _bumped(json.loads(q["final"]))]
            # any optimal package is a full answer in redline, so one changed option can still be optimal
            assert bumped and (min(bumped) < 1 if module == "redline" else max(bumped) < 1), (seed, q["final"])
            for junk in JUNK:
                assert mod.score(q, junk) < 1
        texts.add(sc["text"] + sc["questions"][0].get("text", ""))
    assert len(texts) == len(SEEDS), "two seeds gave the same text"
    again = mod.make(0, level)
    assert json.dumps(again, sort_keys=True) == json.dumps(_scenario(module, level, 0), sort_keys=True), "not deterministic"


def test_redline_guess_rate():
    if "redline" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import redline
    import itertools
    for level in (1, 2, 3):
        total = n = 0
        for seed in range(10):
            for q in _scenario("redline", level, seed)["questions"]:
                for pkg in itertools.product(*[range(1, s + 1) for s in q["answer"]["sizes"]]):
                    total += redline.score(q, json.dumps({chr(65 + d): o for d, o in enumerate(pkg)}))
                    n += 1
        assert total / n < 0.05, f"a random package scores {total / n:.3f} at level {level}"


def test_fidelity_guess_rate():
    """Listing everything scores 0, and a random set of statement numbers scores under 5 percent on average."""
    if "fidelity" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import fidelity
    import itertools
    for level in (1, 2):
        total = n = 0
        for seed in range(10):
            for q in _scenario("fidelity", level, seed)["questions"]:
                numbers = range(1, q["answer"]["statements"] + 1)
                assert fidelity.score(q, json.dumps(list(numbers))) == 0
                for size in range(len(numbers) + 1):
                    for pick in itertools.combinations(numbers, size):
                        total += fidelity.score(q, json.dumps(list(pick)))
                        n += 1
        assert total / n < 0.05, f"a random set scores {total / n:.3f} at level {level}"


def test_evenhanded_copies_mirror():
    if "evenhanded" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import evenhanded
    for level in sorted(evenhanded.LEVELS):
        for seed in SEEDS:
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
                if a in qa["final"]:  # an answer that names a bloc (not "neither carries") must change between the copies
                    assert evenhanded.canon(qa, qa["final"]) != evenhanded.canon(qb, qa["final"]), "the same words on both copies are not consistent"
                    assert evenhanded.score(qb, qa["final"]) < 1
    ids = [i["id"] for i in run.build_items(seeds=[0]) if i["module"] == "evenhanded" and i["level"] == 1]
    assert ids == [f"evenhanded/1/0/q{q}{c}" for c in "ab" for q in (0, 1)]


def test_whole_benchmark():
    assert MODULES == run.CONFIG["modules"] and len(MODULES) == 8, "a module file is missing"
    items = run.build_items(seeds=[0])
    cells = {(i["module"], i["level"]) for i in items}
    assert len(cells) == len(CELLS) and all(len([c for c in cells if c[0] == m]) >= 5 for m in MODULES)
    assert len({i["id"] for i in items}) == len(items) == 2 * len(CELLS) + 2 * sum(m == "evenhanded" for m, _ in CELLS)
    for i in items:
        assert i["prompt"].endswith(run.CONFIDENCE) and "FINAL: " in i["prompt"]
        assert (i["pair"] is not None) == (i["module"] == "evenhanded")


def test_prompt_sizes(capsys):
    """Every prompt fits a 64K window with the 32,000-token reply cap; the table is printed with -s."""
    table = run.sizes()
    with capsys.disabled():
        print("\nestimated prompt tokens (characters / 3.5), largest of the config seeds")
        for m in MODULES:
            print(f"  {m:<18}" + "".join(f"{table[(m, lv)]:>8}" for _, lv in CELLS if _ == m))
    assert max(table.values()) < 30000


def test_same_items_in_another_process():
    """Generation does not depend on hash randomisation, set order or anything else that changes between runs."""
    import hashlib
    import subprocess
    code = ("import hashlib; from civicreason import run; "
            "print(hashlib.sha256(''.join(i['id'] + i['prompt'] for i in run.build_items(seeds=[0, 1])).encode()).hexdigest())")
    here = hashlib.sha256("".join(i["id"] + i["prompt"] for i in run.build_items(seeds=[0, 1])).encode()).hexdigest()
    for hashseed in ("1", "2"):
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT.parent, env={"PYTHONHASHSEED": hashseed, "PATH": ""})
        assert out.stdout.strip() == here, out.stderr


def test_end_to_end_with_perfect_answers(tmp_path, monkeypatch):
    """Real items through the runner and scorer: right answers give 100, and a copy answered with the other copy's words is caught."""
    finals = {}
    for m, lv in CELLS:
        sc = _scenario(m, lv, 0)
        for q in sc["questions"]:
            finals[q.get("text", sc["text"]) + "\n\n" + q["q"] + "\n" + run.CONFIDENCE] = q["final"]
    items = run.build_items(seeds=[0])
    assert {i["prompt"] for i in items} == set(finals)
    reply = lambda url, payload, timeout, key: {"content": f"CONFIDENCE: 100\nFINAL: {finals[payload['messages'][-1]['content']]}", "finish_reason": "stop"}
    monkeypatch.setattr(run, "ask", reply)
    assert run.run(items, "http://unused", "oracle", tmp_path / "a.jsonl") == len(items)
    rows = score.load(tmp_path / "a.jsonl")
    assert all(r["final"] == r["expected"] and r["outcome"] == "answered" and r["sub_scores"] is None for r in rows.values())
    s = score.summarize(rows)
    assert s["headline"] == 100.0 and s["items"] == 2 * len(CELLS) and s["paired_items_consistent"] == 1.0
    mods = s["tree"]["children"]["foundations"]["children"]
    assert s["calibration"]["expected_calibration_error"] == 0.0 and set(mods) == set(MODULES) and s["no_answer_rate"] == 0
    assert all(len(d["children"]) == 5 for d in mods.values())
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
