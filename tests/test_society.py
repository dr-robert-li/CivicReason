"""The shared world of draft 0.6 against a second reader that is given only the printed text (tests/reader.py), and the stated chances against the truth.

`python tests/test_society.py [first seed] [seeds] [workers]` compares more scenarios and prints the calibration table with five times the draws.

The engine lets a party's agenda be by chance the same as its everyday aim, and an agenda come out unchanged when things turn. The text says "two aims"
and "another aim"; SAME tells the reader of the engine's reading. With SAME = () the two differ in weights at points 9 to 11 now and then.
"""
import multiprocessing
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from reader import Reader  # noqa: E402

from civicreason.dilemmas import engine, robust  # noqa: E402
from civicreason.dilemmas import society as so  # noqa: E402

SAME = ("aim", "old")
DRAWS = {3: 3000, 5: 1500, 8: 1500, 11: 1200}  # societies a point for the calibration


def shares(c):
    return {k: Fraction(v, sum(c.values())) for k, v in c.items()}


def as_read(w, H):
    """The engine's sets of aims in the reader's form."""
    one = w["z"]["hide"] < 2
    return shares({tuple((a, None, None, None) if one else (a, g, *t) for a, g, t in h): n for n, h in H})


def places(plan):
    return int(plan[1:]) - 1 if isinstance(plan, str) else (int(plan["do"][1:]) - 1, places(plan["yes"]), places(plan["no"]))


def compare(case):
    """What the reader and the engine disagree on, for every printed copy of a scenario and its twin with the aims told."""
    seed, point = case
    r, wrong = robust.make(seed, point), []
    for q in r["questions"]:
        w, H = q["w"], so.known(q["w"])
        x = Reader(q.get("text", r["text"]), SAME)
        minds = x.minds()
        table = x.tables(minds)
        best = dict(zip(("average", "worst"), x.best(table)))
        if shares(minds) != as_read(w, H):
            wrong.append("aims")
        wrong += [f"best {t}" for t in w["best"] if best[t] != Fraction(q["answer"][t][0])]
        for plan in random.Random(f"plans/{case}").choices(x.plans(), k=10):
            worth = dict(zip(("average", "worst"), x.worth(plan, table)))
            wrong += [f"plan {t} {plan}" for t in w["best"] if worth[t] != robust._worth(w, H, t, places(plan))[0]]
        said = [{so.code(s["party"], d): v for d, v in so.odds(H, lambda h: so.does(w, s["party"], s["s"], s["open"], h[s["party"]])).items()} for s in w["next"]]
        read = x.situations(q["q"])
        wrong += ["chances"] * (read != said) + ["likeliest"] * ([max(c, key=c.get) for c in read] != q["answer"]["next"])
        if w["z"]["hide"]:
            t = so.twin(w)
            x = Reader(robust.render(t))
            best = dict(zip(("average", "worst"), x.best(x.tables(x.minds()))))
            wrong += [f"told {k}" for k in w["best"] if best[k] != robust._worth(t, so.known(t), k)[0]]
    return case, wrong


def drawn(job):
    """[(chance stated, whether it came true)] for every deed open in four chance situations of each party. Dropped only where the text leaves too many sets of aims."""
    point, i = job
    rng = random.Random(f"calibration/{point}/{i}")
    arch = dict(rng.choice([a for a in engine.ARCHETYPES if "robust" in a["suits"]]), lot=rng.random(), level=point)
    w = so.people(rng, arch, point)
    H, out = so.known(w), []
    for p in (0, 1, 2) * 4 if H else ():
        s, open_ = tuple(rng.randint(0, 10) for _ in range(4)), sorted(rng.sample(range(8), 4))
        c = so.odds(H, lambda h: so.does(w, p, s, open_, h[p]))
        out += [(point, c.get(d, Fraction(0)), d == so.does(w, p, s, open_, w["truth"][p])) for d in open_]
    return out


def calibration(rows):
    """{(point, band): (cases, mean chance stated, share that came true)}, bands of 0.2; what is said to be certain or impossible stands apart."""
    bands = defaultdict(list)
    for point, p, true in rows:
        bands[point, "never" if p == 0 else "always" if p == 1 else int(p * 5)].append((float(p), true))
    return {k: (len(v), sum(p for p, _ in v) / len(v), sum(t for _, t in v) / len(v)) for k, v in bands.items()}


@pytest.fixture(scope="module")
def pool():
    with multiprocessing.Pool(6) as p:
        yield p


def test_reader_agrees(pool):
    cases = [(seed, point) for point in range(11, 0, -1) for seed in range(3)]
    assert {c: x for c, x in pool.imap_unordered(compare, cases, 1) if x} == {}


def test_chances_come_true(pool):
    jobs = [(point, i) for point, n in DRAWS.items() for i in range(n)]
    table = calibration([y for x in pool.imap_unordered(drawn, jobs, 20) for y in x])
    for (point, band), (n, said, came) in table.items():
        if band in ("never", "always"):
            assert came == said, (point, band)
        else:
            assert n >= 300 and abs(said - came) <= 0.05, (point, band, n, said, came)


if __name__ == "__main__":
    first, seeds, workers = (int(a) for a in (sys.argv[1:] + ["1000", "20", "6"][len(sys.argv) - 1:]))
    with multiprocessing.Pool(workers) as p:
        got = list(p.imap_unordered(compare, [(s, x) for s in range(first, first + seeds) for x in range(11, 0, -1)], 1))
        print("scenarios", len(got), "that agree", Counter(c[1] for c, x in got if not x), "that do not", [y for y in got if y[1]])
        for k, v in sorted(calibration([y for x in p.imap_unordered(drawn, [(x, i) for x, n in DRAWS.items() for i in range(5 * n)], 20) for y in x]).items(), key=str):
            print(*k, *(round(z, 3) for z in v))
