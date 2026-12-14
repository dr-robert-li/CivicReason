"""The covering search as text (covertext) and the table-reading probe: the words agree with the numbers, every
class of answer is told apart, the baselines score 0, the probe is keyed right, and nothing depends on hash()."""
import itertools
import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

import pytest

from civicreason import common, run, score as scorer
from civicreason.dilemmas import covertext, engine, probe

SIZES = sorted(probe.SHAPES)
CHARS_PER_TOKEN = 2.1  # measured on these prompts with four open tokenizers (Gemma 4, Qwen 3.5, Ministral 3, GLM-4): 2.0 to 2.5
# Two parties, four measures; by hand: {1, 2} costs 610 and is cheapest, {4} costs 700, {1, 3} and {2, 3} leave Tuhol 1 short.
# Greedy takes 3 first (250 for 21) and ends with {1, 2, 3} at 860.
HAND = {"cost": [300, 310, 250, 700], "moves": [[[0, 10], [1, 10]], [[0, 10], [1, 8]], [[1, 12], [0, 9]], [[0, 20], [1, 20]]], "need": [20, 18]}
Q = covertext.question(HAND, ["Tuhol", "Pikrirk"], None, [0, 1], 610)


def _drawn(n, seed):
    """An unfiltered menu of a real size with party names, and a set that meets its needs (all of it)."""
    rng = random.Random(f"test/covertext/{n}/{seed}")
    row = probe.SHAPES[n]
    return probe.menu(rng, n, row["parties"], row["set"]), common.words(rng, row["parties"])


def _parse(text):
    """Throwaway reader of the printed menu and needs -> (instance, party names)."""
    needs = re.findall(r"^- (.+) needs a further (\d+)\.$", text, re.M)
    at = {x: i for i, (x, _) in enumerate(needs)}
    rows = re.findall(r"^\| (\d+) \| (\d+) \| (\d+) to (.+?), (\d+) to (.+?) \|$", text, re.M)
    assert [int(r[0]) for r in rows] == list(range(1, len(rows) + 1))
    return {"cost": [int(r[1]) for r in rows], "moves": [[[at[r[3]], int(r[2])], [at[r[5]], int(r[4])]] for r in rows], "need": [int(v) for _, v in needs]}, [x for x, _ in needs]


def _meets(inst, chosen):
    """Feasibility written out again here, apart from covertext.gained."""
    return all(sum(by for i in chosen for f, by in inst["moves"][i] if f == k) >= v for k, v in enumerate(inst["need"]))


def _solved(seed, n=11, m=3, size=4):
    """A small menu with every feasible set by brute force, cheapest first; only menus with one cheapest set."""
    for attempt in itertools.count():
        inst = probe.menu(random.Random(f"test/solved/{seed}/{attempt}"), n, m, size)
        sets = sorted((sum(inst["cost"][i] for i in s), list(s)) for r in range(n + 1) for s in itertools.combinations(range(n), r) if _meets(inst, s))
        if sets[0][0] < sets[1][0]:
            return inst, sets


@pytest.mark.parametrize("n", SIZES)
def test_round_trip(n):
    """The printed table and needs, read back, are the instance: same rows in the same order, same names."""
    for seed in range(8):
        inst, names = _drawn(n, seed)
        q = covertext.question(inst, names, "A mediator can take any of the steps below.", list(range(n)), sum(inst["cost"]))
        assert _parse(q["q"]) == (inst, names)  # in the order given: nothing sorts the rows
        assert len(inst["cost"]) == n and len(names) == probe.SHAPES[n]["parties"] and re.fullmatch(r"[0-9a-zA-Z|,.:?<>{}\[\]\"\n -]+", q["q"])
        assert json.loads(json.dumps(q)) == q and covertext.score(q, q["final"]) == 1.0 and engine.search_score(q, q["final"]) == 1.0
        assert scorer.classify("so\nFINAL: " + q["final"], "stop", lambda f: covertext.score(q, f))[1:] == ("answered", 1.0)


def test_question_refuses_a_wrong_key():
    for best, cost in (([0, 1], 600), ([0, 2], 550)):
        with pytest.raises(AssertionError):
            covertext.question(HAND, ["Tuhol", "Pikrirk"], None, best, cost)
    assert covertext.question(HAND, ["Tuhol", "Pikrirk"], None, [1, 0], 610)["final"] == '{"measures": [1, 2], "cost": 610}'
    assert Q["q"].startswith(covertext.LEAD + "\n\n| Measure | Cost | Adds |\n|---|---|---|\n| 1 | 300 | 10 to Tuhol, 10 to Pikrirk |\n") and "- Tuhol needs a further 20.\n" in Q["q"]
    assert Q["q"].endswith('FINAL: {"measures": [<number>, ...], "cost": <total cost of those measures>}')


ANSWERS = [  # final line, score, class, then the other fields of the outcome that the case is about
    ('{"measures": [2, 1], "cost": 610}', 1, "optimal", dict(size=2, duplicates=0, cost_stated=610, cost_true=610, cost_consistent=True, gap=0, gap_share=0.0)),
    ('{"measures": ["2", " 1 "], "cost": "610"}', 1, "optimal", dict(cost_stated=610, cost_consistent=True)),
    ('{"Measures": [1.0, 2], "COST": 610.0}', 1, "optimal", dict(cost_stated=610, cost_consistent=True)),
    ('{"measures": [1, 2], "cost": 600}', 1, "optimal", dict(cost_stated=600, cost_true=610, cost_consistent=False)),  # the stated cost never changes the score
    ('{"measures": [1, 2]}', 1, "optimal", dict(cost_stated=None, cost_consistent=None)),
    ('{"measures": [1, 2], "cost": NaN}', 1, "optimal", dict(cost_stated=None, cost_consistent=None)),
    ('{"measures": [1, 2, 2, "1"], "cost": 1220}', 1, "optimal", dict(size=2, duplicates=2, cost_true=610, cost_consistent=False)),
    ('`{"measures": [4], "cost": 700}`', 0, "dearer", dict(size=1, gap=90, gap_share=0.1475, cost_consistent=True, short=None)),
    ('{"measures": [3, 2, 1], "cost": 861}', 0, "dearer", dict(size=3, gap=250, gap_share=0.4098, cost_true=860, cost_consistent=False)),
    ('{"measures": [1, 3], "cost": 550}', 0, "infeasible", dict(size=2, short={"Tuhol": 1}, short_total=1, gap=None, cost_consistent=True)),
    ('{"measures": [3, 3], "cost": 250}', 0, "infeasible", dict(size=1, duplicates=1, short={"Tuhol": 11, "Pikrirk": 6}, short_total=17)),
    ('{"measures": [], "cost": 0}', 0, "infeasible", dict(size=0, short={"Tuhol": 20, "Pikrirk": 18}, short_total=38, cost_true=0, cost_consistent=True)),
    ('{"measures": [1, 5], "cost": 610}', 0, "unusable", dict(size=None, cost_stated=610, cost_true=None, cost_consistent=None)),
    ('{"measures": [0, 1, 2]}', 0, "unusable", {}), ('{"measures": [1, 2, -1]}', 0, "unusable", {}), ('{"measures": [1, 2.5]}', 0, "unusable", {}),
    ('{"measures": [1, 2, "three"]}', 0, "unusable", {}), ('{"measures": [1, 2, true]}', 0, "unusable", {}), ('{"measures": [[1, 2]]}', 0, "unusable", {}),
    ('{"measures": [1, 2, null]}', 0, "unusable", {}), ('{"measures": [1, 2, Infinity]}', 0, "unusable", {}), ('{"measures": [1, 2, {"3": 1}]}', 0, "unusable", {}),
    ('{"measures": "1, 2", "cost": 610}', 0, "unusable", dict(cost_stated=610)), ('{"measures": null}', 0, "unusable", {}), ('{"cost": 610}', 0, "unusable", {}),
    ("[1, 2]", 0, "unusable", {}), ("610", 0, "unusable", {}), ('{"measures": [1, 2', 0, "unusable", {}), ("measures 1 and 2", 0, "unusable", {}), ("", 0, "unusable", {}),
    (None, 0, "unusable", dict(size=None, duplicates=None, cost_stated=None, cost_true=None, cost_consistent=None, gap=None, short=None)),  # no FINAL line at all
]


@pytest.mark.parametrize("final,mark,kind,fields", ANSWERS)
def test_answer_classes(final, mark, kind, fields):
    out = covertext.outcome(Q, final)
    assert covertext.score(Q, final) == mark and out["class"] == kind and {k: out[k] for k in fields} == fields
    assert list(out) == ["class", "size", "duplicates", "cost_stated", "cost_true", "cost_consistent", "gap", "gap_share", "short", "short_total"]
    assert json.loads(json.dumps(out, allow_nan=False)) == out


def test_every_set_of_small_menus():
    """Score and class of every one of the 2,048 sets of a menu, against brute force."""
    for seed in range(3):
        inst, sets = _solved(seed)
        (cost, best), n = sets[0], len(inst["cost"])
        q = covertext.question(inst, [f"P{i}" for i in range(3)], None, best, cost)
        feasible = {tuple(s): c for c, s in sets}
        for r in range(n + 1):
            for s in itertools.combinations(range(n), r):
                final = json.dumps({"measures": [i + 1 for i in reversed(s)], "cost": 1})
                out, want = covertext.outcome(q, final), "optimal" if list(s) == best else "dearer" if s in feasible else "infeasible"
                assert out["class"] == want and covertext.score(q, final) == (want == "optimal") and out["size"] == r
                assert out["gap"] == (feasible[s] - cost if s in feasible else None) and (out["short_total"] is None) == (s in feasible)
        assert sum(c == cost for c in feasible.values()) == 1 and min(c for c in feasible.values() if c != cost) > cost


def test_baselines():
    """do_nothing and greedy score 0 on every menu where greedy is known not to find the cheapest set, and random next to 0."""
    cases = [(Q, [0, 1])]
    for seed in range(40):
        inst, sets = _solved(seed)
        cases.append((covertext.question(inst, ["Aa", "Bb", "Cc"], None, sets[0][1], sets[0][0]), sets[0][1]))
    missed = [(q, best) for q, best in cases if [i - 1 for i in covertext.baseline(q, "greedy", None)["measures"]] != best]
    assert missed[0][0] is Q and covertext.baseline(Q, "greedy", None) == {"measures": [1, 2, 3], "cost": 860} and len(missed) >= 20
    hits = draws = 0
    for k, (q, best) in enumerate(missed):
        for kind, want in (("do_nothing", "infeasible"), ("greedy", "dearer")):
            final = engine.baseline(covertext, q, kind, None)
            out = covertext.outcome(q, final)
            assert covertext.score(q, final) == 0.0 and out["class"] == want and out["cost_consistent"] and out["duplicates"] == 0
        # random has no fixed answer: on menus this small it lands on the cheapest set now and then, so its score is a rate
        for d in range(50 if q is not Q else 0):
            final = engine.baseline(covertext, q, "random", random.Random(f"test/baseline/{k}/{d}"))
            out = covertext.outcome(q, final)
            assert out["class"] in ("optimal", "dearer") and out["cost_consistent"] and out["gap"] >= 0
            hits, draws = hits + covertext.score(q, final), draws + 1
    assert hits / draws < 0.02
    assert json.loads(engine.baseline(covertext, Q, "do_nothing", None)) == {"measures": [], "cost": 0} and engine.baseline(covertext, Q, "words", None) is None
    assert covertext.baseline(Q, "random", random.Random(3)) == covertext.baseline(Q, "random", random.Random(3))
    print(f"\ngreedy misses the cheapest set on {len(missed) - 1} of {len(cases) - 1} small unfiltered menus (11 measures, 3 parties); on those, do_nothing and greedy score 0 "
          f"and random scores {hits:.0f} in {draws} draws")


# ---- the table-reading probe ----

def _asked(prompt):
    """Throwaway reader of what a probe prompt asks for -> (the five measures, the two sets), numbered as printed."""
    five = re.search(r"for each of measures (.+?):", prompt).group(1)
    return [int(x) for x in re.findall(r"\d+", five)], [[int(x) for x in re.findall(r"\d+", line)] for line in re.findall(r"^Set [AB]: measures (.+)\.$", prompt, re.M)]


def test_probe_items():
    items = probe.items(range(12))
    assert len(items) == 36 and len({it["id"] for it in items}) == 36 and [it["level"] for it in items[::12]] == SIZES
    for it in items:
        assert set(it) == {"id", "pair", "tier", "theme", "module", "level", "seed", "scenario", "prompt", "expected", "score", "parts", "canon"}
        assert it["id"] == f"probe/{it['level']}/{it['seed']}/q0" and run.request_body(it, "m")["messages"][1]["content"] == it["prompt"]
        (inst, names), (five, sets), row = _parse(it["prompt"]), _asked(it["prompt"]), probe.SHAPES[it["level"]]
        assert len(inst["cost"]) == it["level"] and len(names) == row["parties"] and len(set(five)) == 5 and [len(s) for s in sets] == [row["set"]] * 2
        assert all(410 <= c <= 910 and 8 <= a <= 20 and 8 <= b <= 20 and f != g and abs(c - 100 - 20 * (a + b)) <= 10 for c, ((f, a), (g, b)) in zip(inst["cost"], inst["moves"]))
        assert all(s == sorted(set(s)) and 1 <= s[0] and s[-1] <= it["level"] for s in sets) and min(inst["need"]) >= 1
        # the key, worked out again from the printed text alone
        key = {"measures": {str(i): {"cost": inst["cost"][i - 1], "adds": {names[f]: by for f, by in inst["moves"][i - 1]}} for i in five},
               "sets": {x: {"cost": sum(inst["cost"][i - 1] for i in s), "gains": {p: sum(by for i in s for f, by in inst["moves"][i - 1] if f == k) for k, p in enumerate(names)}}
                        for x, s in zip("AB", sets)}}
        assert json.loads(it["expected"]) == key and it["score"](it["expected"]) == 1.0
        assert scorer.classify("FINAL: " + it["expected"], "stop", it["score"])[1:] == ("answered", 1.0)
        assert it["parts"](it["expected"]) == {"lookups": 5, "sets": 2, **dict.fromkeys(probe.KINDS, 0)}
        form = it["prompt"].rsplit("FINAL: ", 1)[1]  # the form asked for is the form of the key
        blank = lambda x: {k: blank(v) for k, v in x.items()} if isinstance(x, dict) else 0
        assert blank(json.loads(re.sub(r"<[a-z ]+>", "0", form.replace('"<party>": <amount>, "<party>": <amount>', '"a": 0, "b": 0')))) == blank({**key, "measures": {k: {"cost": 0, "adds": {"a": 0, "b": 0}} for k in key["measures"]}})
    assert [it["level"] for it in probe.items([3], sizes=(36,))] == [36]
    assert [len(x) for x in _asked(probe.items([0], sizes=(24,), set_size={24: 6})[0]["prompt"])[1]] == [6, 6]


def test_probe_wrong_answers():
    q = probe.make(1, 36)
    inst, names, a = q["inst"], q["parties"], q["answer"]
    first, second = (str(i + 1) for i in q["asked"][:2])
    assert len(set(a["measures"][first]["adds"].values())) == 2 and len(set(a["sets"]["A"]["gains"].values())) == 6  # so that names exchanged is an error
    other = next(j for j in range(36) if j not in q["asked"])

    def said(change):
        o = json.loads(q["final"])
        change(o)
        final = json.dumps(o)
        return round(probe.score(q, final) * 7), {k: v for k, v in probe.parts(q, final).items() if v}

    def swap(o):
        (x, u), (y, v) = o["measures"][first]["adds"].items()
        o["measures"][first]["adds"] = {x: v, y: u}

    def drop(o):
        rest = q["sets"][0][1:]
        o["sets"]["A"] = {"cost": sum(inst["cost"][i] for i in rest), "gains": dict(zip(names, covertext.gained(inst, rest)))}

    def turned(o):
        o["sets"]["B"]["gains"] = dict(zip(names, list(o["sets"]["B"]["gains"].values())[::-1]))

    assert said(lambda o: None) == (7, {"lookups": 5, "sets": 2})
    assert said(lambda o: o["measures"].update({first: probe._row(q, other)})) == (6, {"lookups": 4, "sets": 2, "lookup_wrong_row": 1})
    assert said(swap) == (6, {"lookups": 4, "sets": 2, "lookup_wrong_party": 1})
    assert said(lambda o: o["measures"][first].update(cost=o["measures"][first]["cost"] + 1)) == (6, {"lookups": 4, "sets": 2, "lookup_other": 1})
    assert said(lambda o: o["measures"].pop(second)) == (6, {"lookups": 4, "sets": 2, "lookup_other": 1})
    assert said(drop) == (6, {"lookups": 5, "sets": 1, "set_wrong_row": 1})
    assert said(turned) == (6, {"lookups": 5, "sets": 1, "set_wrong_party": 1})
    assert said(lambda o: o["sets"]["A"].update(cost=o["sets"]["A"]["cost"] + 10)) == (6, {"lookups": 5, "sets": 1, "set_arithmetic": 1})
    assert said(lambda o: o["sets"]["B"]["gains"].update({names[0]: o["sets"]["B"]["gains"][names[0]] - 2})) == (6, {"lookups": 5, "sets": 1, "set_arithmetic": 1})
    assert said(lambda o: o["sets"]["B"]["gains"].pop(names[2])) == (6, {"lookups": 5, "sets": 1, "set_other": 1})
    assert said(lambda o: o.pop("sets")) == (5, {"lookups": 5, "set_other": 2})
    assert said(lambda o: (swap(o), drop(o), turned(o))) == (4, {"lookups": 4, "lookup_wrong_party": 1, "set_wrong_row": 1, "set_wrong_party": 1})
    # read with the same tolerance as every other answer: numbers as text, keys in any case, a party that gets nothing stated as 0
    loose = {"MEASURES": {k: {"Cost": str(v["cost"]), "adds": {**{p.upper(): str(x) for p, x in v["adds"].items()}, "Nobody": 0}} for k, v in a["measures"].items()},
             "Sets": {k: {"cost": float(v["cost"]), "gains": v["gains"]} for k, v in a["sets"].items()}}
    assert probe.score(q, json.dumps(loose)) == 1.0
    for junk in (None, "", "[]", "{}", '{"measures": [1, 2], "sets": 3}', '{"measures": {"1": 5}, "sets": {"A": [1], "B": null}}', "not an answer"):
        assert probe.score(q, junk) == 0.0 and probe.parts(q, junk) == {"lookups": 0, "sets": 0, **dict.fromkeys(probe.KINDS, 0), "lookup_other": 5, "set_other": 2}


def _digest():
    """Everything the seed decides, in one string."""
    out = [(it["id"], it["prompt"], it["expected"], it["parts"](it["expected"])) for it in probe.items(range(3))]
    for kind in ("do_nothing", "random", "greedy"):
        out.append([covertext.baseline(Q, kind, random.Random(5)), covertext.outcome(Q, '{"measures": [3, 1], "cost": 1}')])
    return json.dumps(out)


def test_deterministic_whatever_the_hash_seed():
    root = Path(covertext.__file__).parents[2]
    code = "import sys; sys.path[:0] = [%r, %r]; import test_covertext as t; sys.stdout.write(t._digest())" % (str(root), str(Path(__file__).parent))
    seen = {subprocess.run([sys.executable, "-c", code], env={**os.environ, "PYTHONHASHSEED": h}, capture_output=True, text=True, check=True).stdout for h in ("1", "2", "77")}
    assert seen == {_digest()}


def test_prompt_sizes():
    """Printed for the report (run with -s): length of the question alone, without the scenario text before it."""
    print()
    for n in SIZES:
        search, read = [], []
        for seed in range(12):
            inst, names = _drawn(n, seed)
            search.append(len(covertext.question(inst, names, None, list(range(n)), sum(inst["cost"]))["q"]))
            read.append(len(probe.make(seed, n)["q"]))
        mean = lambda xs: round(sum(xs) / len(xs))
        print(f"{n} measures, {probe.SHAPES[n]['parties']} parties: search question {mean(search)} characters ({min(search)}-{max(search)}), about {round(mean(search) / CHARS_PER_TOKEN)} tokens; "
              f"probe item {mean(read)} characters, about {round(mean(read) / CHARS_PER_TOKEN)} tokens")
        assert max(search) < 3200 and max(read) < 4400
