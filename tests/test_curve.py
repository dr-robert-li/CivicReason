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
