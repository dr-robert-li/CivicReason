"""tradeoff: propose a package of lever settings under hard limits, vetoes and a budget.

A package that passes is judged on two counts, each recomputed from its settings: the position of the worst-placed
party and the sum of positions. Any package no other passing package beats on both is a full answer. A passing
package that is beaten earns partial credit only for what it adds, on both counts, over the average passing
package. Solver: depth-first over the levers with running positions and budget pruning, then one sorted sweep
for the unbeaten set. Checker: every package through the engine's plain functions, compared pair by pair.
"""
import itertools
import json
import sys

from civicreason.common import fraction, get, obj, same_num, same_set
from civicreason.dilemmas import engine

NAME = "tradeoff"
# One row per level. size: n parties. depth: k levers with `settings` settings above 0, parties touched per
# setting, joint effects, floors, vetoes, caps on levers and whether a cap may carry an "unless".
LEVELS = {
    1: dict(n=3, k=3, settings=3, touch=2, links=0, floors=1, blocks=1, caps=0, unless=False),
    2: dict(n=4, k=3, settings=3, touch=2, links=1, floors=1, blocks=1, caps=1, unless=False),
    3: dict(n=6, k=4, settings=3, touch=3, links=2, floors=2, blocks=2, caps=1, unless=True),
    4: dict(n=10, k=6, settings=3, touch=4, links=6, floors=3, blocks=3, caps=3, unless=True),
    5: dict(n=12, k=7, settings=3, touch=5, links=10, floors=4, blocks=4, caps=4, unless=True),
    6: dict(n=14, k=8, settings=3, touch=6, links=16, floors=5, blocks=5, caps=5, unless=True),
    7: dict(n=16, k=8, settings=4, touch=7, links=24, floors=6, blocks=6, caps=6, unless=True),
    # from level 8 every party has a red line and the first question is a search over all packages: the cheapest one that
    # meets every red line. There are too many packages to list for the questions of the lower levels, so the second
    # question is about one stated package.
    8: dict(n=14, k=8, settings=4, touch=6, links=12, search=True),
    9: dict(n=18, k=8, settings=6, touch=7, links=16, search=True),
    10: dict(n=24, k=8, settings=9, touch=8, links=20, search=True),
}
_FULL = 0.06  # at most this share of the passing packages may be full answers, so a random passing package is rarely one
_STEP = 0.2  # the most the step-by-step baseline (engine.greedy) may score on a scenario that is used
_LAST = [None, None]  # the scenario the random baseline was last asked about and its passing packages, which take a while to list at the top levels


def draw(rng, level, arch):
    row = LEVELS[level]
    w = engine.pw(rng, engine.frame(rng, arch, row["n"], row["k"]), row["settings"], row["touch"], row["links"])
    if "search" in row:
        engine.lever_menu(rng, w)
        moved = rng.sample(range(row["k"]), 4)  # the package the second question is about moves four levers
        w.update(limits=[], goal=engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen)), shown=[rng.randint(1, row["settings"]) * (l in moved) for l in range(row["k"])])
        return w if w["goal"] and _short(w, engine.position(w, w["shown"])) else None
    engine.limits(rng, w, row["floors"], row["blocks"], row["caps"], unless=row["unless"])
    total = sum(c[-1] for c in w["cost"])
    w["budget"] = rng.randint(total // 3, total // 2)
    a = rng.randrange(row["n"])  # the present state is not an answer: one party will not stay where it stands
    w["limits"].append({"kind": "floor", "actor": a, "min": w["base"][a] + rng.randint(1, 3)})
    s = solve(w)
    if s is None or s["full"] > _FULL * s["passing"]:
        return None  # a guess would do well: too many of the packages that pass are full answers
    g = engine.greedy(w)
    if engine.passes(w, g) and _credit(_counts(w, g), s) > _STEP:
        return None  # improving one lever at a time from the present state must end short of a full answer
    return w


def _beaten(mine, front):
    return any(f != mine and all(x >= y for x, y in zip(f, mine)) for f in front)


def _result(found):
    """The answer from every passing package as (worst-placed position, sum of positions, cost, package), in the order of the packages."""
    if not found:
        return None
    points = sorted({f[:2] for f in found}, reverse=True)  # anything that beats a point sorts before it
    front = []
    for p in points:
        if not any(f[1] >= p[1] for f in front):
            front.append(p)
    return {"front": sorted(list(f) for f in front), "best": [max(f[0] for f in found), max(f[1] for f in found), min(f[2] for f in found)],
            "sums": [sum(f[0] for f in found), sum(f[1] for f in found)], "passing": len(found), "full": sum(f[:2] in front for f in found),
            "pick": next(list(f[3]) for f in found if f[:2] in front)}


def _s_ends(w, chosen):
    """Every party's position under the package the chosen settings make up; None if two of them set the same lever."""
    pos, at = list(w["base"]), {}
    for i in chosen:
        l, s = w["menu"][i]["set"]
        if l in at:
            return None
        at[l] = s
        pos = [p + d for p, d in zip(pos, w["effects"][l][s - 1])]
    for link in w["links"]:
        if all(at.get(l, 0) >= s for l, s in link["when"]):
            pos[link["actor"]] += link["delta"]
    return pos


def _c_ends(w, chosen):
    pkg = engine.packed(w, chosen)
    return pkg and engine.position(w, pkg)


def _short(w, pos):
    return [a for a, (p, line) in enumerate(zip(pos, w["goal"])) if p < line]


def solve(w):
    if "menu" in w:
        found = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
        shown = [i for i, m in enumerate(w["menu"]) if w["shown"][m["set"][0]] == m["set"][1]]
        return found and {"found": found, "short": _short(w, _s_ends(w, shown)), "cost": sum(w["menu"][i]["cost"] for i in shown)}
    k, budget, lims, base = len(w["levers"]), w["budget"], w["limits"], w["base"]
    found = []
    # A branch is cut when a party with a floor or a veto can no longer be brought up to it: reach[l][a] is the most
    # that levers l onwards and every joint effect could still add to party a.
    reach = [[sum(x["delta"] for x in w["links"] if x["actor"] == a and x["delta"] > 0) for a in range(len(base))]]
    for rows in reversed(w["effects"]):
        reach.insert(0, [r + max(0, *(row[a] for row in rows)) for a, r in enumerate(reach[0])])
    need = [(lim["actor"], lim["min"] if lim["kind"] == "floor" else base[lim["actor"]]) for lim in lims if lim["kind"] in ("floor", "block")]

    def go(l, pkg, pos, spent):
        if spent > budget or any(pos[a] + reach[l][a] < least for a, least in need):
            return
        if l < k:
            go(l + 1, pkg + [0], pos, spent)
            for s, (row, c) in enumerate(zip(w["effects"][l], w["cost"][l]), 1):
                go(l + 1, pkg + [s], [p + d for p, d in zip(pos, row)], spent + c)
            return
        pos = list(pos)
        for link in w["links"]:
            (a, s), (b, t) = link["when"]
            if pkg[a] >= s and pkg[b] >= t:
                pos[link["actor"]] += link["delta"]
        for lim in lims:
            kind, who = lim["kind"], lim["actor"]
            if kind in ("floor", "block"):
                if pos[who] < (lim["min"] if kind == "floor" else base[who]):
                    return
            elif pkg[lim["lever"]] > lim["max"] and not (lim["unless"] and pkg[lim["unless"][0]] >= lim["unless"][1]):
                return
        found.append((min(pos), sum(pos), spent, pkg))

    go(0, [], base, 0)
    return _result(found)


def _counts(w, pkg):
    pos = engine.position(w, pkg)
    return [min(pos), sum(pos)]


def _passing(w):
    """Every package that passes. The cost and the limits on lever settings are looked at first: they need no positions."""
    caps = [lim for lim in w["limits"] if lim["kind"] == "cap"]
    return [p for p in itertools.product(*[range(len(e) + 1) for e in w["effects"]])
            if engine.cost(w, p) <= w["budget"] and all(engine.holds(w, lim, p, None) for lim in caps) and engine.passes(w, p)]


def check(w):
    if "menu" in w:
        found = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
        return found and {"found": found, "short": _short(w, engine.position(w, w["shown"])), "cost": engine.cost(w, w["shown"])}
    rows = [(*_counts(w, pkg), engine.cost(w, pkg), pkg) for pkg in _passing(w)]
    if not rows:
        return None
    front = {r[:2] for r in rows if not any(o[:2] != r[:2] and o[0] >= r[0] and o[1] >= r[1] for o in rows)}
    return {"front": sorted(list(f) for f in front), "best": [max(r[0] for r in rows), max(r[1] for r in rows), min(r[2] for r in rows)],
            "sums": [sum(r[0] for r in rows), sum(r[1] for r in rows)], "passing": len(rows), "full": sum(r[:2] in front for r in rows),
            "pick": next(list(r[3]) for r in rows if r[:2] in front)}


def _credit(mine, a):
    """Score of a passing package with these counts: 1 if unbeaten; otherwise half the square of the share of the
    way from the average passing package to the best one that it covers, on whichever count it covers less."""
    if not _beaten(mine, a["front"]):
        return 1.0
    part = []
    for m, total, best in zip(mine, a["sums"], a["best"]):
        mean = total / a["passing"]
        part.append(min(1.0, max(0.0, (m - mean) / (best - mean))) if best > mean else 1.0)
    return 0.5 * min(part) ** 2


def render(w):
    if "menu" in w:
        return "\n".join(engine.intro(w) + engine.lever_text(w) + ["", "Red lines. A party accepts a package only if it leaves that party's position at or above its red line: "
                                                                    + ", ".join(f"{a['name']} {v}" for a, v in zip(w["actors"], w["goal"])) + "."])
    return "\n".join(engine.intro(w) + engine.lever_text(w) + engine.limits_text(w, "Hard limits. A package that breaks any of them fails."))


def questions(w, ans):
    if "menu" in w:
        names = [a["name"] for a in w["actors"]]
        a2 = {"below": [names[a] for a in ans["short"]], "cost": ans["cost"]}
        shown = ", ".join(f"{engine.LETTERS[l]} at setting {s}" for l, s in enumerate(w["shown"]))
        return [engine.package_question(w | ans, "A package is one setting for every lever. Which package does every party accept at the lowest total cost of its settings?"),
                {"q": f"Question. Take this package: {shown}. Which parties does it leave below their red lines, and what do its settings cost in total?\n"
                      'End with a last line in exactly this form: FINAL: {"below": ["<party>", ...], "cost": <integer>}', "answer": a2, "final": json.dumps(a2), "names": names}]
    q1 = ("Question. Propose a package: one setting for every lever. It must stay within the budget and break no hard limit. A package that passes "
          "is judged, from its settings alone, on two counts: the position of the worst-placed party and the sum of all parties' positions (higher is "
          "better on both). It is a full answer if no other passing package is at least as good on both counts and better on one. Several packages "
          "may qualify; give one.\n"
          f"End with a last line in exactly this form: FINAL: {engine.final_form(w)}")
    q2 = ("Question. Consider only packages that stay within the budget and break no hard limit. (a) What is the highest position the worst-placed "
          "party can be left in? (b) What is the highest sum of all parties' positions? (c) What is the lowest total cost? The three may come from "
          "different packages.\n"
          'End with a last line in exactly this form: FINAL: {"a": <integer>, "b": <integer>, "c": <integer>}')
    values = ans["best"]
    return [{"q": q1, "answer": dict(ans, world=w), "final": json.dumps(engine.lettered(ans["pick"])), "open": True},
            {"q": q2, "answer": {"values": values}, "final": json.dumps(dict(zip("abc", values)))}]


def score(question, final):
    """Package: 0 if it fails; 1 if no passing package beats it; otherwise up to 0.5, by how far it is above the
    average passing package on both counts (nothing if it is at or below the average on either; half the square
    of the share of the way to the best that it covers, on the count where that share is smaller). Numbers:
    fraction exactly right."""
    o, a = obj(final), question["answer"]
    if "package" in a:
        return engine.search_score(question, final)
    if "below" in a:
        return fraction([same_set(get(o, "below"), a["below"]), same_num(get(o, "cost"), a["cost"])])
    if "values" in a:
        return fraction(same_num(get(o, k), v) for k, v in zip("abc", a["values"]))
    w = a["world"]
    pkg = engine.package(w, o)
    if pkg is None or not engine.passes(w, pkg):
        return 0.0
    return _credit(_counts(w, pkg), a)


def baseline(q, kind, rng):
    if "world" not in q["answer"]:
        return None
    w = q["answer"]["world"]
    if kind == "greedy":
        return engine.lettered(engine.greedy(w))
    if kind == "words":
        return engine.lettered(engine.wordy(w))
    if kind == "random":  # random among the packages that pass
        if _LAST[0] is not w:
            _LAST[:] = [w, _passing(w)]
        return engine.lettered(rng.choice(_LAST[1]))
    return engine.lettered([0] * len(w["levers"]))


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
