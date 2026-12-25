"""The calibration check (civicreason.curve): the target curves are well formed, and a cell is judged in, near or off."""
import json

from civicreason import curve


def _dial(path, module, marks, cut=()):
    """A result file of version 0.6 with one scenario per mark at every point in `marks`; at the points in `cut` every reply that is not right was cut at the limit."""
    rows = [{"id": f"{module}/p{point}/{seed}/q0", "tier": "dilemmas", "module": module, "level": None, "point": point, "seed": seed, "scenario": f"{module}/p{point}/{seed}",
             "outcome": "truncated" if point in cut and not s else "answered", "score": float(s), "spec_version": "0.6"} for point, ms in marks.items() for seed, s in enumerate(ms)]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return str(path)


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
    """A level above the Core changes the Frontier count and nothing else; a module off the Frontier list is in the Core alone. Files without points have a Core of ten levels."""
    from civicreason import run, score
    assert set(score.CONFIG["frontier"]["modules"]) <= {name for _, name, _ in score.modules()} and run.CONFIG["core"]["levels"] == 6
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


def test_config_names_the_levels_of_every_module():
    from civicreason import score
    points, names = score.choice(), [name for _, name, _ in score.modules()]
    assert set(points["modules"]) <= set(names) and all(len(score.points_of(m, points)) == score.CONFIG["core"]["levels"] == points["core"] for m in names if m not in score.CONFIG["frontier"]["modules"])
    assert all(len(score.points_of(m, points)) >= points["core"] for m in names), "a module of the Frontier may go on past the Core"


def test_one_file_of_points_under_any_choice_of_levels(tmp_path, capsys):
    """The points are the levels that the choice says, whatever choice the file was run under; rows at other points are left out of everything and counted."""
    import pytest
    from civicreason import score
    path = _dial(tmp_path / "a.jsonl", "robust", {p: [1, 1] if p < 6 else [1, 0] if p < 9 else [0, 0] for p in range(1, 12)})
    s = score.summarize(score.load(path), resamples=50)
    assert s["headline"] == 3.5 and s["reach"]["levels"] == [1, 6] and (s["requests"], s["other_points"], s["core_levels"]) == (12, 10, 6), "points 1, 3, 5, 7, 9, 11"
    assert list(s["tree"]["children"]["dilemmas"]["children"]["robust"]["children"]["4"]["children"]) == ["0", "1"]
    for text, cleared, core in (("2,8", 1.5, 2), ("1,2,3,4,5,6,7,8", 6.5, 8), ('{"robust": [1, 9]}', 1.0, 6), ('{"knot": [1]}', 3.5, 6)):
        rows = score.load(path, score.choice(text))
        assert (score.summarize(rows, resamples=50)["headline"], next(iter(rows.values()))["core"]) == (cleared, core), text
    score.main([path, "--points", "9,11", "--out", str(tmp_path / "s.json")])
    assert json.loads((tmp_path / "s.json").read_text())["points"]["default"] == [9, 11] and "18 rows at points of a dial that are no level here" in capsys.readouterr().out
    for bad in ("", "[1", "0,1", "3,2", "2,2", '{"nowhere": [1]}', '{"robust": 3}', '{"robust": []}'):
        with pytest.raises(ValueError):
            score.choice(bad)
    # a Frontier module may have a level past the Core's last; it is in the Frontier's count alone
    path = _dial(tmp_path / "f.jsonl", "search", {p: [1, 1] for p in (1, 2, 3, 5, 7, 10, 11)})
    s = score.summarize(score.load(path, score.choice('{"search": [1, 2, 3, 5, 7, 10, 11]}')), resamples=50)
    assert s["headline"] == 6.0 and s["frontier"]["levels"] == 7.0
    # rows from before version 0.6: as they were run, or by points when points are named; and never compared with new ones without a warning
    old = _file(tmp_path / "o.jsonl", "search", {lv: [1, 1] for lv in range(1, 11)})
    assert score.summarize(score.load(old), resamples=50)["headline"] == 10.0 and score.summarize(score.load(old, score.choice("1,2,3,5,7,10")), resamples=50)["headline"] == 6.0
    assert "do not have the same levels" in score.render(*score.rank({"old": score.load(old), "new": score.load(path)}, resamples=50))


def test_scores_that_rest_on_cut_replies_are_marked(tmp_path, capsys):
    from civicreason import score
    a = _dial(tmp_path / "a.jsonl", "search", {1: [1] * 10, 2: [1] * 9 + [0], 3: [1] * 8 + [0] * 2}, cut=(2, 3))
    b = _dial(tmp_path / "b.jsonl", "search", {1: [1] * 10, 2: [1] * 9 + [0], 3: [1] * 8 + [0] * 2})
    table, sums = score.rank({"a": score.load(a), "b": score.load(b)}, resamples=50)
    assert [r["censored"] for r in table] == [[3], []] == [r["frontier"]["censored"] for r in table], "one in ten is not over 10%"
    text = score.render(table, sums)
    assert text.count("a  CENSORED at level 3") == 2 and "b  CENSORED" not in text and text.count("CENSORED at a level: more than 10%") == 1
    assert "CENSORED at a level" not in score.render(*score.rank({"b": score.load(b)}, resamples=50))
    assert [(r["cut"], r["censored"]) for r in curve.table({"high": [a]})] == [(0, False), (0.1, False), (0.2, True)] and curve.table({"high": [a]})[1]["band"] == [95, 100]
    curve.main([f"high={a}"])
    text = capsys.readouterr().out
    assert "80 off*" in text and "* more than 10%" in text
    curve.main([f"high={b}"])
    assert "*" not in capsys.readouterr().out
    deep = _dial(tmp_path / "d.jsonl", "robust", {11: [0, 0, 0, 0]})
    assert [(r["level"], r["band"]) for r in curve.table({"high": [deep]})] == [(6, [20, 40])], "level 6 has the band of the old level 10"
    old = _file(tmp_path / "o.jsonl", "search", {1: [1]})
    try:
        curve.table({"high": [a, old]})
        assert False, "files with different levels were pooled"
    except ValueError:
        pass
