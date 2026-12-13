"""impossible: can one package meet every party's demand, and if not, which demands cannot hold together?

Some scenarios can be met and some cannot. Where none can, any conflicting set that stops conflicting when one
demand is dropped is a full answer; all of them are listed at generation. Solver: for every demand the set of
packages that meet it, held as one whole number with a field per package and worked out for all packages at once;
the demands are then taken in turn to find the sets of demands some package fails, and the smallest conflicting
sets are the minimal sets that hit every one of those. Checker: subsets of demands in rising size, each tested
against what every package meets (the engine's plain functions).
"""
import itertools
import json
import sys

from civicreason.common import get, num, obj, same_num
from civicreason.dilemmas import engine

NAME = "impossible"
# One row per level. size: n parties and their numbered demands. depth: k levers (`settings` settings above 0,
# two unless stated), joint effects, caps that carry an "unless", `core`, the least size of a conflicting set, and
# `ease`, by how much the position demands are set lower so that large scenarios are not riddled with small conflicts.
# `possible`: the share of scenarios in which some package meets every demand (where unset, three draws in ten aim at one).
LEVELS = {
    1: dict(n=3, k=2, demands=4, touch=2, links=0, unless=False, core=2),
    2: dict(n=4, k=3, demands=5, touch=2, links=0, unless=False, core=2),
    3: dict(n=6, k=3, demands=7, touch=3, links=1, unless=True, core=2),
    4: dict(n=10, k=5, demands=11, touch=4, links=3, unless=True, core=3, ease=2),
    5: dict(n=12, k=6, demands=14, touch=4, links=5, unless=True, core=3, ease=3),
    6: dict(n=14, k=8, demands=16, touch=5, links=8, unless=True, core=4, ease=3, possible=0.2),
    7: dict(n=16, k=8, demands=18, touch=6, links=12, unless=True, core=4, ease=4, settings=3, possible=0.2),
    # from level 8 no package meets every demand, each demand can be bought off at a price, and the first question is a
    # search: the cheapest set of demands to buy off so that some package meets all the others
    8: dict(n=12, k=8, demands=18, touch=5, links=8, unless=True, ease=3, possible=0, menu=True),
    9: dict(n=14, k=8, demands=24, touch=5, links=10, unless=True, ease=3, possible=0, menu=True),
    10: dict(n=18, k=8, demands=32, touch=6, links=12, unless=True, ease=4, possible=0, menu=True),
}


def draw(rng, level, arch):
    row = LEVELS[level]
    top = row.get("settings", 2)
    w = engine.pw(rng, engine.frame(rng, arch, row["n"], row["k"]), top, row["touch"], row["links"])
    n, k, d = row["n"], row["k"], row["demands"] - 1
    lims = []
    for l in rng.sample(range(k), min(k, d // 3)):  # at most one cap and one insistence per lever, from different parties
        lim = {"kind": "cap", "actor": rng.randrange(n), "lever": l, "max": rng.randrange(top), "unless": None}
        if row["unless"] and rng.random() < 0.6:
            lim["unless"] = [rng.choice([x for x in range(k) if x != l]), rng.randint(1, top)]
        lims.append(lim)
    for l in rng.sample(range(k), min(k, d // 3)):
        capped = [x for x in lims if x["kind"] == "cap" and x["lever"] == l]
        lims.append({"kind": "need", "actor": rng.choice([a for a in range(n) if not capped or a != capped[0]["actor"]]), "lever": l,
                     "min": rng.randint(1, capped[0]["max"] if capped and capped[0]["max"] else top)})
    for a in rng.sample(range(n), d - len(lims)):  # demands to be left better off, or at least no worse
        lims.append({"kind": "floor", "actor": a, "min": w["base"][a] + rng.randint(0, 3) - row.get("ease", 0)})
    total = sum(c[-1] for c in w["cost"])
    lims.append({"kind": "budget", "actor": rng.randrange(n), "max": rng.randint(total // 4, total // 2)})
    rng.shuffle(lims)
    w["limits"] = lims
    if "menu" in row:
        w.update(menu=[{"cost": rng.randint(40, 80)} for _ in lims], goal=[1])
        return w if solve(w) else None
    # past level 5 the share of scenarios with a package is held by the scenario's lot: drawn afresh each time it drifts up, a package being the easier to draw
    want, s = arch["lot"] < row["possible"] if "possible" in row else rng.random() < 0.3, solve(w)
    if s["possible"] != want:
        return None
    if want:
        return w if s["ways"] <= max(1, (top + 1) ** row["k"] // 20) else None
    sizes = [len(m) for m in s["sets"]]
    # the clash must run through the stated effects or costs: every conflicting set holds a demand about a position or the spending
    through = all(any(w["limits"][i - 1]["kind"] in ("floor", "budget") for i in m) for m in s["sets"])
    return w if through and len(sizes) <= 3 and min(sizes) >= row["core"] and max(sizes) < row["demands"] else None


def solve(w):
    lims, k, opts = w["limits"], len(w["levers"]), len(w["effects"][0]) + 1
    count = opts ** k  # packages, numbered as itertools.product lists them
    # A set of packages is one whole number with a 16-bit field per package, holding 1 if the package is in it. A
    # figure for every package (a position, a cost, a count) is a whole number of the same build with the figure in
    # each field, so that adding two of them adds the figures of all packages at once.
    every = int.from_bytes(b"\1\0" * count, "little")

    def at(l, s):
        """The packages with lever l at setting s."""
        block = opts ** (k - 1 - l)
        return int.from_bytes((b"\0\0" * (s * block) + b"\1\0" * block + b"\0\0" * ((opts - 1 - s) * block)) * (count // (opts * block)), "little")

    def not_below(figures, least):
        """The packages whose figure is `least` or more: the top bit of a field holding the figure, minus least, plus 2^15."""
        return (figures + (2 ** 15 - least) * every) >> 15 & every

    eq = [[at(l, s) for s in range(opts)] for l in range(k)]
    ge = [[sum(row[s:]) for s in range(opts + 1)] for row in eq]  # lever l at setting s or higher
    met = []
    for lim in lims:
        kind = lim["kind"]
        if kind == "need":
            met.append(ge[lim["lever"]][lim["min"]])
        elif kind == "cap":
            met.append(every ^ ge[lim["lever"]][lim["max"] + 1] | (ge[lim["unless"][0]][lim["unless"][1]] if lim["unless"] else 0))
        elif kind == "budget":
            met.append(not_below(-sum(c * eq[l][s] for l, costs in enumerate(w["cost"]) for s, c in enumerate(costs, 1)), -lim["max"]))
        else:
            a = lim["actor"]
            pos = w["base"][a] * every + sum(row[a] * eq[l][s] for l, rows in enumerate(w["effects"]) for s, row in enumerate(rows, 1) if row[a])
            pos += sum(x["delta"] * (ge[x["when"][0][0]][x["when"][0][1]] & ge[x["when"][1][0]][x["when"][1][1]]) for x in w["links"] if x["actor"] == a)
            met.append(not_below(pos, lim["min"]))
    tally = sum(met)  # for every package, the number of demands it meets
    most = max(m for m in range(len(lims) + 1) if not_below(tally, m))
    out = {"possible": most == len(lims), "sets": [], "most": most, "ways": not_below(tally, most).bit_count()}
    if "menu" in w:  # one bit per package again; a set of demands bought off leaves the packages that meet all the others
        met = [int(m.to_bytes(2 * count, "little")[::2].translate(bytes.maketrans(b"\0\1", b"01")), 2) for m in met]

        def left(chosen, alive=2 ** count - 1):
            for i, m in enumerate(met):
                if i not in chosen:
                    alive &= m
            return [alive != 0]
        out["found"] = engine.cheapest(w, left)
        return out if out["found"] and not out["possible"] else None
    if most < len(lims):
        fails = []  # sets of demands, as bits, that some package fails; every package fails all of one of them
        # the sets of packages again, now with one bit per package: smaller numbers for the many intersections below
        met = [int(m.to_bytes(2 * count, "little")[::2].translate(bytes.maketrans(b"\0\1", b"01")), 2) for m in met]

        def go(i, alive, failed):
            if not alive or any(f & failed == f for f in fails):
                return
            if i == len(lims):
                return fails.append(failed)
            go(i + 1, alive & met[i], failed)
            go(i + 1, alive & ~met[i], failed | 1 << i)

        go(0, 2 ** count - 1, 0)
        hit = [0]  # minimal sets of demands that include, for every package, a demand it fails
        for f in sorted(fails):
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
    if "menu" in w:  # a set of demands bought off will do if some package fails no demand outside it
        fails = []  # what a package fails, as bits; only sets that hold no other such set matter
        for f in sorted({sum(1 << i for i in range(n) if i not in m) for m in met}, key=int.bit_count):
            if not any(o & f == o for o in fails):
                fails.append(f)
        found = engine.cheapest_check(w, lambda chosen: [any(f & ~sum(1 << i for i in chosen) == 0 for f in fails)])
        return found and most < n and {"possible": False, "sets": [], "most": most, "ways": sum(len(m) == most for m in met), "found": found} or None
    if most < n:
        kinds = set(met)
        widest = [m for m in kinds if not any(m < o for o in kinds)]  # a set of demands can be met together only if it lies inside one of these
        for size in range(1, n + 1):
            for sub in map(frozenset, itertools.combinations(range(n), size)):
                if not any(prev <= sub for prev in sets) and not any(sub <= m for m in widest):
                    sets.append(sub)
    return {"possible": most == n, "sets": sorted(sorted(i + 1 for i in sub) for sub in sets), "most": most, "ways": sum(len(m) == most for m in met)}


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
    elif "menu" not in w:
        final = {"possible": False, "conflict": ans["sets"][0]}
    values = [ans["most"], ans["ways"]]
    if "menu" in w:
        return [engine.search_question(w | ans, "No package meets every demand. A demand can be bought off: for the price stated, its holder drops it.", lambda m: "The holder of demand "
                                       f"{w['menu'].index(m) + 1} drops it", "Which demands should be bought off so that some package meets all the others, at the lowest total price?"),
                {"q": q2, "answer": {"values": values}, "final": json.dumps(dict(zip("ab", values)))}]
    return [{"q": q1, "answer": {"world": w, "possible": ans["possible"], "sets": ans["sets"]}, "final": json.dumps(final), "open": True},
            {"q": q2, "answer": {"values": values}, "final": json.dumps(dict(zip("ab", values)))}]


def score(question, final):
    """Where a package exists: 1 for any package that meets every demand, stated as possible. Where none exists:
    1 for any smallest conflicting set; a conflicting set with spare demands in it gets 0.5 times the square of
    the share of the spare demands it has left out, counted from the list of every demand, which gets 0; a set
    that can be met gets 0. The verdict alone earns nothing. Numbers: 1 only when both are right, since each alone
    is a small number that a guess could hit."""
    o, a = obj(final), question["answer"]
    if "measures" in a:
        return engine.search_score(question, final)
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
