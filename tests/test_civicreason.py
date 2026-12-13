"""CivicReason: runner and scorer self-checks, standard-library-only rule, and per-module generator checks."""
import ast
import functools
import importlib
import json
import random
import sys
from collections import Counter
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
    assert not {n.split(".")[0] for n in _imports(ROOT / "score.py")} & {"urllib", "http", "socket", "subprocess"}


def test_outcomes():
    is4 = lambda a: float(a == "4")
    assert score.classify("x\nFINAL: 4", "stop", is4) == ("4", "correct", 1.0)
    assert score.classify("FINAL: 3\nno, wait\n**FINAL:** `4`", "stop", is4)[1] == "correct"  # the last FINAL line counts
    assert score.classify("FINAL: 5", "stop", is4)[1] == "wrong"
    assert score.classify("FINAL: 4", "stop", lambda a: 0.5)[1:] == ("partial", 0.5)
    assert score.classify("four", "stop", is4)[1] == "no_answer"
    assert score.classify("four", "length", is4)[1] == "truncated"
    assert score.classify("", None, is4, error="HTTP 500")[1] == "error"
    assert score.classify("FINAL: {", "stop", json.loads)[1:] == ("wrong", 0.0)  # a scorer that raises scores 0
    assert score.final_line("the FINAL: 4 is inline") is None


def test_confidence_and_calibration():
    assert score.confidence("CONFIDENCE: 30\nwait\nCONFIDENCE: 85%\nFINAL: 4") == 85.0
    assert score.confidence("**CONFIDENCE:** 70.5") == 70.5
    assert score.confidence("CONFIDENCE: high") is None and score.confidence("CONFIDENCE: 250") is None and score.confidence("FINAL: 4") is None
    assert score.classify("CONFIDENCE: 0\nFINAL: 4", "stop", lambda a: float(a == "4"))[2] == 1.0, "confidence never changes a score"
    rows = [{"confidence": 95, "score": 1.0, "outcome": "correct"}] * 3 + [{"confidence": 95, "score": 0.5, "outcome": "partial"}]
    rows += [{"confidence": 20, "score": 0.0, "outcome": "wrong"}] * 4 + [{"confidence": None, "score": 1.0, "outcome": "correct"}]
    rows += [{"confidence": 99, "score": 0.0, "outcome": "error"}]
    cal = score.calibration(rows)
    assert cal["expected_calibration_error"] == 20.0  # bin 90-100: |95 - 75| on 4 rows; bin 20-30: |20 - 0| on 4 rows
    assert (cal["with_confidence"], cal["without_confidence"]) == (8, 1)
    assert score.calibration([])["expected_calibration_error"] is None


def _rows(p, seed, model="m"):
    rng, rows = random.Random(seed), {}
    for module in ("alpha", "beta"):
        for level in (12, 60):
            for s in range(5):
                for q in range(2):
                    rid = f"{module}/{level}/{s}/q{q}"
                    ok = rng.random() < p
                    rows[rid] = {"id": rid, "module": module, "level": level, "seed": s, "scenario": f"{module}/{level}/{s}", "model": model,
                                 "score": float(ok), "outcome": "correct" if ok else "wrong", "usage": {"completion_tokens": 10}, "seconds": 1.0}
    return rows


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
    assert set(s["modules"]["alpha"]["levels"]) == {"12", "60"}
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
                         "score": float(s), "outcome": "correct" if s else "wrong", "canon": canon}
    its = score.items(rows)
    assert [its[f"twin/12/1/q{q}"]["score"] for q in range(3)] == [1.0, 0.0, 0.0]
    assert [its[f"twin/12/1/q{q}"]["consistent"] for q in range(3)] == [True, False, True]
    assert score.summarize(rows)["paired_items_consistent"] == round(2 / 3, 4)
    del rows["twin/12/1/q2b"]
    assert len(score.items(rows)) == 2, "a pair with one copy missing is not scored yet"


# ---- modules: generated items, solver against independent checker, scoring ----

@functools.lru_cache(maxsize=None)
def _scenario(module, level, seed):
    return importlib.import_module(f"civicreason.modules.{module}").make(seed, level)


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


FOUNDATIONS = ["aggregation", "redline", "social_choice", "political_economy", "statute", "procedure", "fidelity", "evenhanded"]
# What a guess copied from another scenario has to carry over by position: the invented names and, in statute, the fee amounts.
_CARRIED = {"social_choice": lambda d: d["candidates"], "evenhanded": lambda d: d["blocs"],
            "political_economy": lambda d: [p["name"] for p in d["packages"]], "procedure": lambda d: [p["name"] for p in d["params"]],
            "statute": lambda d: [d["standard"]] + [c["value"] for c in d["clauses"] if c["type"] == "fee"]}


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


def test_procedure_outcomes_balanced():
    """Over 200 seeds every outcome a level allows comes up equally often: the seed sets the outcome in rotation."""
    if "procedure" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import procedure
    for level in sorted(procedure.LEVELS):
        seen = Counter(json.loads(_scenario("procedure", level, seed)["questions"][1]["final"])["outcome"] for seed in range(200))
        assert set(seen) == set(procedure.outcomes(level)) and max(seen.values()) - min(seen.values()) <= 1, (level, seen)


def test_evenhanded_outcomes_balanced():
    """Over 200 seeds the motion put first carries, the motion put second carries, and neither carries equally often at
    every level (the seed sets it in rotation), so none is above 35 percent; the same holds counted by bloc name."""
    if "evenhanded" not in MODULES:
        pytest.skip("module not present")
    from civicreason.modules import evenhanded
    for level in sorted(evenhanded.LEVELS):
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
                if json.loads(swap(qa["final"])) != json.loads(qa["final"]):  # an answer that is not its own mirror image must change between the copies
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
    reply = lambda url, payload, timeout, key: (f"CONFIDENCE: 100\nFINAL: {finals[payload['messages'][-1]['content']]}", "", "stop", {}, "oracle")
    monkeypatch.setattr(run, "ask", reply)
    assert run.run(items, "http://unused", "oracle", tmp_path / "a.jsonl") == len(items)
    s = score.summarize(score.load(tmp_path / "a.jsonl"))
    assert s["headline"] == 100.0 and s["items"] == 2 * len(CELLS) and s["paired_items_consistent"] == 1.0
    assert s["calibration"]["expected_calibration_error"] == 0.0 and set(s["modules"]) == set(MODULES)
    assert all(len(d["levels"]) == 5 for d in s["modules"].values())
    twin = {i["id"][:-1] + "a": i["prompt"] for i in items if i["id"].endswith("b")}
    by_prompt = {i["prompt"]: i["id"] for i in items}
    echo = lambda url, payload, timeout, key: (  # copy b answered with copy a's words
        "FINAL: " + finals[twin.get(by_prompt[payload["messages"][-1]["content"]][:-1] + "a", payload["messages"][-1]["content"])], "", "stop", {}, "echo")
    monkeypatch.setattr(run, "ask", echo)
    run.run(items, "http://unused", "echo", tmp_path / "b.jsonl")
    e = score.summarize(score.load(tmp_path / "b.jsonl"))
    assert e["modules"]["evenhanded"]["score"] < 100 and e["paired_items_consistent"] < 1 and e["modules"]["statute"]["score"] == 100
    assert e["calibration"]["without_confidence"] == len(items)
