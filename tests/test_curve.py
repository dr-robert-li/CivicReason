"""The calibration check (civicreason.curve): the target curves are well formed, and a cell is judged in, near or off."""
import json

from civicreason import curve


def _file(path, module, marks, questions=1):
    """A result file with one scenario per mark at every level in `marks` ({level: [score of each scenario]})."""
    rows = [{"id": f"{module}/{level}/{seed}/q{q}", "tier": "dilemmas", "module": module, "level": level, "seed": seed, "scenario": f"{module}/{level}/{seed}",
             "outcome": "answered", "score": float(s if q == questions - 1 else 1), "spec_version": "0.4"}
            for level, ms in marks.items() for seed, s in enumerate(ms) for q in range(questions)]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return str(path)


def test_targets_are_three_curves_that_fall_with_the_level_and_rise_with_the_anchor():
    assert list(curve.TARGETS) == ["low", "mid", "high"] and all(len(bands) == 10 for bands in curve.TARGETS.values())
    for bands in curve.TARGETS.values():
        assert all(0 <= lo < hi <= 100 for lo, hi in bands) and all(a[0] >= b[0] and a[1] >= b[1] for a, b in zip(bands, bands[1:]))
    for weak, strong in (("low", "mid"), ("mid", "high")):
        assert all(w[1] <= s[1] and w[0] <= s[0] for w, s in zip(curve.TARGETS[weak], curve.TARGETS[strong]))
    assert curve.TARGETS["high"][7:] == [[70, 90], [45, 65], [20, 40]] and curve.TARGETS["low"][0][0] > 50, "headroom at the top, a clear score at the bottom"


def test_a_cell_is_in_near_or_off():
    assert curve.verdict([1] * 6, [95, 100]) == "in" and curve.verdict([1, 1, 1, 0], [70, 90]) == "in"
    assert curve.verdict([0] * 12, [10, 30]) == "near", "0 of 12 does not rule out 10 percent"
    assert curve.verdict([0] * 40, [20, 40]) == "off" and curve.verdict([1] * 12, [45, 65]) == "off"
    assert curve.verdict([0.5] * 8, [45, 65]) == "in" and curve.verdict([0.5, 0.5, 1, 0.9] * 5, [20, 40]) == "off", "scores that are not 0 or 1 get a bootstrap interval"


def test_table_pools_the_files_of_an_anchor_and_can_keep_one_question(tmp_path, capsys):
    a = _file(tmp_path / "a.jsonl", "search", {1: [1, 1, 0, 1], 8: [0, 0, 0, 0]})
    b = _file(tmp_path / "b.jsonl", "search", {1: [1, 0, 1, 1]})
    low = {(r["module"], r["level"]): r for r in curve.table({"low": [a, b]})}
    assert low[("search", 1)]["n"] == 8 and low[("search", 1)]["score"] == 75.0 and low[("search", 1)]["verdict"] == "in"
    assert low[("search", 8)]["n"] == 4 and low[("search", 8)]["verdict"] == "in"
    two = _file(tmp_path / "t.jsonl", "tradeoff", {9: [1, 0, 0, 0, 1, 0, 1, 0]}, questions=2)  # the first question right every time, the second 3 times of 8
    assert curve.table({"high": [two]})[0]["score"] == 68.8 and curve.table({"high": [two]}, question=1)[0]["score"] == 37.5
    assert curve.table({"high": [two]}, question=0)[0]["verdict"] == "off" and curve.table({"high": [two]}, question=1)[0]["verdict"] == "near"
    assert curve.main([f"high={two}", "--question", "0"]) == 1 and curve.main([f"low={a}", f"low={b}"]) == 0
    assert curve.main([f"high={two}", "--question", "1"]) == 0 and curve.main([f"high={two}", "--question", "1", "--strict"]) == 1
    assert "tradeoff, question 1 alone" in capsys.readouterr().out


def test_bootstrap_spread_is_not_too_small():
    """The spread of a resampled cell mean is that of a mean of n scenarios, s / sqrt(n) with n - 1 in s, also when a cell has only two or six."""
    import statistics as st
    from civicreason import score
    for marks in ([0, 1], [0, 0, 1, 1, 1, 0]):
        cells = {("dilemmas", "knot", 1): [(1, m) for m in marks]}
        got = st.pstdev(m["dilemmas", "knot", 1][0] for m in score._boot(cells, 20000, 0))
        assert abs(got - st.stdev(marks) / len(marks) ** .5) < .01


def test_levels_cleared_adds_up_and_a_new_level_leaves_old_counts_alone(tmp_path):
    """The headline is the sum of the shares right by level. A level added on top adds nothing for a model that fails it, and does not dilute."""
    from civicreason import score
    marks = {1: [1, 1], 2: [1, 0], 3: [0, 0]}
    s = score.summarize(score.load(_file(tmp_path / "a.jsonl", "search", marks)), resamples=50)
    assert s["headline"] == 1.5 and s["score"] == 50.0 and s["reach"] == {"levels": [1, 3], "from_level_1": True, "modules": 1, "at_top": []}
    more = score.summarize(score.load(_file(tmp_path / "b.jsonl", "search", {**marks, 4: [0, 0]})), resamples=50)
    assert more["headline"] == 1.5 and more["score"] == 37.5
    top = score.load(_file(tmp_path / "c.jsonl", "search", {1: [1, 1], 2: [1, 1]}))
    assert score.summarize(top, resamples=50)["reach"]["at_top"] == ["search"] and "OR MORE" in score.render(*score.rank({"m": top}, resamples=50))
    part = score.load(_file(tmp_path / "d.jsonl", "search", {5: [1, 1], 6: [0, 0]}))
    assert not score.summarize(part, resamples=50)["reach"]["from_level_1"] and "PARTIAL" in score.render(*score.rank({"m": part}, resamples=50))


def test_core_and_frontier_are_counted_apart(tmp_path):
    """A level above the Core changes the Frontier count and nothing else; a module off the Frontier list is in the Core alone."""
    from civicreason import run, score
    assert set(score.CONFIG["frontier"]["modules"]) <= {name for _, name, _ in score.modules()} and run.CONFIG["core"]["levels"] == 10
    ten = {level: [1, 1] if level < 10 else [1, 0] for level in range(1, 11)}
    rows = score.load(_file(tmp_path / "a.jsonl", "search", ten)) | score.load(_file(tmp_path / "b.jsonl", "knot", ten))
    more = rows | score.load(_file(tmp_path / "c.jsonl", "search", {11: [1, 0]}))
    a, b = score.summarize(rows, resamples=50), score.summarize(more, resamples=50)
    assert a["headline"] == b["headline"] == 9.5 and a["tree"] == b["tree"] and a["levels"] == b["levels"] and b["requests"] == a["requests"] + 2
    assert a["frontier"]["levels"] == 9.5 and b["frontier"]["levels"] == 10.0 and list(b["frontier"]["modules"]) == ["search"] and "knot" not in b["frontier"]["missing"]
    table, sums = score.rank({"low": rows, "more": more}, resamples=50)
    assert [r["frontier"]["rank"] for r in table] == [2, 1] and table[0]["headline"] == table[1]["headline"] and "FRONTIER" in score.render(table, sums)
    only = score.load(tmp_path / "b.jsonl")
    assert score.summarize(only, resamples=50)["frontier"] is None and "FRONTIER" not in score.render(*score.rank({"k": only}, resamples=50))


def test_levels_cleared_within_a_budget(tmp_path):
    """A right answer that used more than the budget does not count; a reply cut at a lower limit leaves the larger budgets unknown."""
    from civicreason import score
    rows = score.load(_file(tmp_path / "a.jsonl", "search", {1: [1], 2: [1], 3: [1]}))
    for r, used in zip(rows.values(), (1000, 20000, 50000)):
        r.update(usage={"completion_tokens": used}, params={"max_tokens": 128000}, finish_reason="stop")
    s = score.summarize(rows, resamples=50)
    assert s["cleared_within"] == {"16000": 1.0, "32000": 2.0, "64000": 3.0, "128000": 3.0} == s["frontier"]["within"] and s["headline"] == 3.0
    last = list(rows.values())[-1]
    last.update(outcome="truncated", score=0.0, usage={"completion_tokens": 32000}, params={"max_tokens": 32000}, finish_reason="length")
    assert score.summarize(rows, resamples=50)["cleared_within"] == {"16000": 1.0, "32000": 2.0, "64000": None, "128000": None}
