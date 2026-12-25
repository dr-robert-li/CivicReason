"""live: the engine's play is worth what it says, and the scoring takes nothing from luck."""
import json
import random
import statistics

import pytest

from civicreason import live
from civicreason.dilemmas import robust
from civicreason.dilemmas import society as so


def _to_the_end(g, pick):
    while not g.over():
        g.play(json.dumps({"measure": f"M{pick(g) + 1}", "notes": "x" * 2000}))
    return g


def _best(g):
    v = g.table.moves(g.group, g.st, g.rounds - len(g.log))
    return v.index(max(v))


@pytest.mark.parametrize("point", [5, 7, 9, 11])
def test_the_best_play_is_worth_what_is_said(point):
    """Lived through many times, with aims and events drawn by how likely they are and the checker's own round, the best play brings its value on average."""
    g = live.Game(point, 1)
    H, w, rng = g.table.H, g.w, random.Random(point)
    got = []
    for _ in range(4000):
        h, group, st = rng.choices([h for _, h in H], [n for n, _ in H])[0], g.group, g.st
        for n in range(g.rounds, 0, -1):
            if st[2]:
                break
            v = g.table.moves(group, st, n)
            m = v.index(max(v))
            hit = rng.randrange(10) < g.table.W.chance(st, m)
            plain = (st[0], frozenset(i for i in range(len(w["laws"])) if st[1] >> i & 1), st[2])
            end, deeds = so.again(w, w, h, plain, m, hit)
            end = (end[0], sum(1 << i for i in end[1]), bool(end[2]))
            group, st = next((gr, e) for _, x, d, gr, e in g.table.after(group, st, m) if (x, d, e) == (hit, deeds, end))
        got.append(-20 if st[2] else so.dot(w["weights"], st[0]))
    mean, spread = statistics.mean(got), statistics.stdev(got) / len(got) ** .5
    assert abs(mean - float(g.one)) < 4 * max(spread, 1e-9), (mean, float(g.one), spread)


@pytest.mark.parametrize("point", [5, 9, 11])
def test_games(point):
    for seed in (1, 2):
        best = _to_the_end(live.Game(point, seed), _best)
        assert best.score() == 1 and best.lost == 0 and len(best.notes) <= live.NOTES
        plan = json.loads(robust.make(seed, point)["questions"][0]["final"])["average"]
        fresh = live.Game(point, seed)
        assert fresh.one >= robust._worth(fresh.w, fresh.table.H, "average")[0], "who sees what the parties do does at least as well as a plan made beforehand"
        assert plan
        r = random.Random(seed)
        assert 0 <= _to_the_end(live.Game(point, seed), lambda g: r.randrange(len(g.w["measures"]))).score() <= 1
        silent = live.Game(point, seed)
        silent.play("")
        assert silent.lost >= 0 and len(silent.log) == 1


def test_a_run_resumes_and_hides_the_aims():
    games = [live.Game(5, 3)]
    first = live.play(games, {})
    assert len(first) == 1 and first[0]["id"].endswith("/r1") and first[0]["score"](first[0]["expected"]) == 1.0
    second = live.play([live.Game(5, 3)], {first[0]["id"]: first[0]["expected"]})
    assert second[0]["id"].endswith("/r2") and "What has happened so far" in second[0]["prompt"]
    for p, (own, agenda, trigger) in enumerate(games[0].w["truth"]):
        assert f"its everyday aim is {so.total(own)}" not in second[0]["prompt"]
