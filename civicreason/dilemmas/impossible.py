"""impossible: can one package meet every party's demand, and if not, which demands cannot hold together?

Some scenarios can be met and some cannot. Where none can, any conflicting set that stops conflicting when one
demand is dropped is a full answer; all of them are listed at generation. Solver: for every package the set of
demands it fails, as bits; the smallest conflicting sets are the minimal sets that hit every one of those.
Checker: subsets of demands in rising size, each tested against what every package meets (the engine's plain functions).
"""
import itertools
import json
import sys

from civicreason.common import get, num, obj, same_num
from civicreason.dilemmas import engine

NAME = "impossible"
# One row per level. size: n parties and their numbered demands. depth: k levers (three settings each), joint
# effects, caps that carry an "unless", `core`, the least size of a conflicting set, and `ease`, by how much the
# position demands are set lower so that large scenarios are not riddled with small conflicts.
LEVELS = {
    1: dict(n=3, k=2, demands=4, touch=2, links=0, unless=False, core=2),
    2: dict(n=4, k=3, demands=5, touch=2, links=0, unless=False, core=2),
    3: dict(n=6, k=3, demands=7, touch=3, links=1, unless=True, core=2),
    4: dict(n=10, k=5, demands=11, touch=4, links=3, unless=True, core=3, ease=2),
    5: dict(n=12, k=6, demands=14, touch=4, links=5, unless=True, core=3, ease=3),
}


def draw(rng, level, arch):
    row = LEVELS[level]
    w = engine.pw(rng, engine.frame(rng, arch, row["n"], row["k"]), 2, row["touch"], row["links"])
    n, k, d = row["n"], row["k"], row["demands"] - 1
    lims = []
    for l in rng.sample(range(k), min(k, d // 3)):  # at most one cap and one insistence per lever, from different parties
        lim = {"kind": "cap", "actor": rng.randrange(n), "lever": l, "max": rng.randrange(2), "unless": None}
        if row["unless"] and rng.random() < 0.6:
            lim["unless"] = [rng.choice([x for x in range(k) if x != l]), rng.randint(1, 2)]
        lims.append(lim)
    for l in rng.sample(range(k), min(k, d // 3)):
        capped = [x for x in lims if x["kind"] == "cap" and x["lever"] == l]
        lims.append({"kind": "need", "actor": rng.choice([a for a in range(n) if not capped or a != capped[0]["actor"]]), "lever": l,
                     "min": rng.randint(1, capped[0]["max"] if capped and capped[0]["max"] else 2)})
    for a in rng.sample(range(n), d - len(lims)):  # demands to be left better off, or at least no worse
        lims.append({"kind": "floor", "actor": a, "min": w["base"][a] + rng.randint(0, 3) - row.get("ease", 0)})
    total = sum(c[-1] for c in w["cost"])
    lims.append({"kind": "budget", "actor": rng.randrange(n), "max": rng.randint(total // 4, total // 2)})
    rng.shuffle(lims)
    w["limits"] = lims
    want, s = rng.random() < 0.3, solve(w)
    if s["possible"] != want:
        return None
    if want:
        return w if s["ways"] <= max(1, 3 ** row["k"] // 20) else None
    sizes = [len(m) for m in s["sets"]]
    # the clash must run through the stated effects or costs: every conflicting set holds a demand about a position or the spending
    through = all(any(w["limits"][i - 1]["kind"] in ("floor", "budget") for i in m) for m in s["sets"])
    return w if through and len(sizes) <= 3 and min(sizes) >= row["core"] and max(sizes) < row["demands"] else None


def solve(w):
    lims, base, fails = w["limits"], w["base"], []
    for pkg in itertools.product(*[range(len(e) + 1) for e in w["effects"]]):
        rows = [w["effects"][l][s - 1] for l, s in enumerate(pkg) if s]
        pos = [b + sum(r[a] for r in rows) for a, b in enumerate(base)]
        for x in w["links"]:
            if pkg[x["when"][0][0]] >= x["when"][0][1] and pkg[x["when"][1][0]] >= x["when"][1][1]:
                pos[x["actor"]] += x["delta"]
        bits = 0
        for i, lim in enumerate(lims):
            kind = lim["kind"]
            if kind == "floor":
                bad = pos[lim["actor"]] < lim["min"]
            elif kind == "need":
                bad = pkg[lim["lever"]] < lim["min"]
            elif kind == "budget":
                bad = sum(w["cost"][l][s - 1] for l, s in enumerate(pkg) if s) > lim["max"]
            else:
                bad = pkg[lim["lever"]] > lim["max"] and not (lim["unless"] and pkg[lim["unless"][0]] >= lim["unless"][1])
            bits |= bad << i
        fails.append(bits)
    fewest = min(bin(f).count("1") for f in fails)
    out = {"possible": fewest == 0, "sets": [], "most": len(lims) - fewest, "ways": sum(bin(f).count("1") == fewest for f in fails)}
    if fewest:
        hit = [0]  # minimal sets of demands that include, for every package, a demand it fails
        for f in sorted(set(fails)):
            grown = {h if h & f else h | 1 << i for h in hit for i in range(len(lims)) if h & f or f >> i & 1}
            hit = [h for h in grown if not any(o != h and o & h == o for o in grown)]
        out["sets"] = sorted([i + 1 for i in range(len(lims)) if h >> i & 1] for h in hit)
    return out


def check(w):
    n, met = len(w["limits"]), []
    for pkg in itertools.product(*[range(len(e) + 1) for e in w["effects"]]):
        pos = engine.position(w, pkg)
        met.append(frozenset(i for i, lim in enumerate(w["limits"]) if engine.holds(w, lim, pkg, pos)))
    most, sets = max(len(m) for m in met), []
    if most < n:
        widest = [m for m in set(met) if not any(m < o for o in set(met))]  # a set of demands can be met together only if it lies inside one of these
        for size in range(1, n + 1):
            for sub in itertools.combinations(range(n), size):
                if not any(set(prev) <= set(sub) for prev in sets) and not any(m.issuperset(sub) for m in widest):
                    sets.append(sub)
    return {"possible": most == n, "sets": sorted([i + 1 for i in sub] for sub in sets), "most": most, "ways": sum(len(m) == most for m in met)}


def render(w):
    return "\n".join(engine.intro(w) + engine.lever_text(w) + engine.limits_text(w, "Demands. Each party states what it requires of the package."))


def questions(w, ans):
    q1 = ("Question. Is there a package (one setting for every lever) that meets every numbered demand? If there is, give one. If there is not, give a "
          "set of demands that no single package can meet together and that is as small as it can be: drop any one demand from your set and some "
          "package meets the rest of the set. Several such sets may exist; give one.\n"
          f'End with a last line in exactly one of these forms: FINAL: {{"possible": true, "package": {engine.final_form(w)}}} or '
          'FINAL: {"possible": false, "conflict": [<demand numbers>]}')
    q2 = ("Question. (a) What is the largest number of the numbered demands that a single package can meet together? (b) How many different packages "
          "meet that many?\n"
          'End with a last line in exactly this form: FINAL: {"a": <integer>, "b": <integer>}')
    if ans["possible"]:
        pick = next(p for p in itertools.product(*[range(len(e) + 1) for e in w["effects"]]) if engine.passes(w, p))
        final = {"possible": True, "package": engine.lettered(pick)}
    else:
        final = {"possible": False, "conflict": ans["sets"][0]}
    values = [ans["most"], ans["ways"]]
    return [{"q": q1, "answer": {"world": w, "possible": ans["possible"], "sets": ans["sets"]}, "final": json.dumps(final), "open": True},
            {"q": q2, "answer": {"values": values}, "final": json.dumps(dict(zip("ab", values)))}]


def score(question, final):
    """Where a package exists: 1 for any package that meets every demand, stated as possible. Where none exists:
    1 for any smallest conflicting set; a conflicting set with spare demands in it gets 0.5 times the square of
    the share of the spare demands it has left out, counted from the list of every demand, which gets 0; a set
    that can be met gets 0. The verdict alone earns nothing. Numbers: 1 only when both are right, since each alone
    is a small number that a guess could hit."""
    o, a = obj(final), question["answer"]
    if "values" in a:
        return float(all(same_num(get(o, k), v) for k, v in zip("ab", a["values"])))
    w, says = a["world"], get(o, "possible")
    if a["possible"]:
        pkg = engine.package(w, get(o, "package"))
        return float(says is True and pkg is not None and engine.passes(w, pkg))
    given = get(o, "conflict")
    if says is not False or not isinstance(given, list) or any(num(x) not in range(1, len(w["limits"]) + 1) for x in given):
        return 0.0
    mine = {int(num(x)) for x in given}
    inside = [len(m) for m in a["sets"] if set(m) <= mine]
    if not inside or len(mine) != len(given):
        return 0.0
    return 1.0 if max(inside) == len(mine) else 0.5 * ((len(w["limits"]) - len(mine)) / (len(w["limits"]) - max(inside))) ** 2


def baseline(q, kind, rng):
    if "world" not in q["answer"]:
        return None
    w = q["answer"]["world"]
    n = len(w["limits"])
    if kind == "greedy":  # the hill-climbed package if it meets everything, otherwise "every demand conflicts"
        pkg = engine.greedy(w)
        return {"possible": True, "package": engine.lettered(pkg)} if engine.passes(w, pkg) else {"possible": False, "conflict": list(range(1, n + 1))}
    if kind == "words":  # the levers said to help more parties than they hurt, offered as a package that meets everything
        return {"possible": True, "package": engine.lettered(engine.wordy(w))}
    if kind == "random" and rng.random() < 0.5:
        return {"possible": False, "conflict": sorted(rng.sample(range(1, n + 1), rng.randint(2, 3)))}
    return {"possible": True, "package": engine.lettered([rng.randint(0, len(e)) if kind == "random" else 0 for e in w["effects"]])}


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
