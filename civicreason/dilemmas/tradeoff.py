"""tradeoff: propose a package of lever settings under hard limits, vetoes and a budget.

A package that passes is judged on three counts, each recomputed from its settings: the position of the
worst-placed party, the sum of positions, and cost. Any package no other passing package beats on all three is a
full answer. Solver: depth-first over the levers with running positions and budget pruning, then one sorted
sweep for the unbeaten set. Checker: every package through the engine's plain functions, compared pair by pair.
"""
import itertools
import json
import sys

from civicreason.common import fraction, get, obj, same_num
from civicreason.dilemmas import engine

NAME = "tradeoff"
# One row per level. size: n parties. depth: k levers (three settings each), parties touched per setting, joint
# effects, floors, vetoes, caps on levers and whether a cap may carry an "unless".
LEVELS = {
    1: dict(n=3, k=3, touch=2, links=0, floors=1, blocks=1, caps=0, unless=False),
    2: dict(n=4, k=3, touch=2, links=1, floors=1, blocks=1, caps=1, unless=False),
    3: dict(n=6, k=4, touch=3, links=2, floors=2, blocks=2, caps=1, unless=True),
    4: dict(n=8, k=5, touch=3, links=3, floors=2, blocks=2, caps=2, unless=True),
    5: dict(n=10, k=6, touch=4, links=5, floors=3, blocks=3, caps=3, unless=True),
}
_TRAP = 0.4  # share of scenarios in which improving one lever at a time from the present state ends short of a full answer


def draw(rng, level, arch):
    row = LEVELS[level]
    w = engine.pw(rng, engine.frame(rng, arch, row["n"], row["k"]), 2, row["touch"], row["links"])
    engine.limits(rng, w, row["floors"], row["blocks"], row["caps"], unless=row["unless"])
    total = sum(c[-1] for c in w["cost"])
    w["budget"] = rng.randint(total // 3, total // 2)
    a = rng.randrange(row["n"])  # the present state is not an answer: one party will not stay where it stands
    w["limits"].append({"kind": "floor", "actor": a, "min": w["base"][a] + rng.randint(1, 3)})
    s = solve(w)
    # refuse draws a guess would do well on: few packages may pass, and at most a third of those may be unbeaten
    if s is None or s["passing"] < 4 or s["passing"] > 3 ** row["k"] // 3 or len(s["front"]) > min(s["passing"] // 3, max(2, 3 ** row["k"] // 25)):
        return None
    g = engine.greedy(w)
    if arch["lot"] * 7 % 1 < _TRAP and engine.passes(w, g) and not _beaten(_counts(w, g), s["front"]):
        return None  # a trap: improving one lever at a time does not reach a full answer
    return w


def _beaten(mine, front):
    return any(f != mine and all(x >= y for x, y in zip(f, mine)) for f in front)


def _summary(rows):
    cols = list(zip(*rows))
    return [max(c) for c in cols], [min(c) for c in cols]


def solve(w):
    k, budget, lims, base = len(w["levers"]), w["budget"], w["limits"], w["base"]
    found = []

    def go(l, pkg, pos, spent):
        if spent > budget:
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
        found.append((min(pos), sum(pos), -spent))

    go(0, [], base, 0)
    if not found:
        return None
    front = []
    for p in sorted(set(found), reverse=True):  # anything that beats p sorts before it
        if not any(f[1] >= p[1] and f[2] >= p[2] for f in front):
            front.append(p)
    best, worst = _summary(found)
    return {"front": sorted(list(f) for f in front), "best": best, "worst": worst, "passing": len(found)}


def _counts(w, pkg):
    pos = engine.position(w, pkg)
    return [min(pos), sum(pos), -engine.cost(w, pkg)]


def check(w):
    rows = [_counts(w, pkg) for pkg in itertools.product(*[range(len(e) + 1) for e in w["effects"]]) if engine.passes(w, pkg)]
    if not rows:
        return None
    front = {tuple(r) for r in rows if not any(o != r and all(x >= y for x, y in zip(o, r)) for o in rows)}
    best, worst = _summary(rows)
    return {"front": sorted(list(f) for f in front), "best": best, "worst": worst, "passing": len(rows)}


def render(w):
    return "\n".join(engine.intro(w) + engine.lever_text(w) + engine.limits_text(w, "Hard limits. A package that breaks any of them fails."))


def questions(w, ans):
    pick = next(list(p) for p in itertools.product(*[range(len(e) + 1) for e in w["effects"]]) if engine.passes(w, p) and _counts(w, p) in ans["front"])
    q1 = ("Question. Propose a package: one setting for every lever. It must stay within the budget and break no hard limit. A package that passes "
          "is judged, from its settings alone, on three counts: the position of the worst-placed party (higher is better), the sum of all parties' "
          "positions (higher is better), and total cost (lower is better). It is a full answer if no other passing package is at least as good on all "
          "three counts and better on one. Several packages may qualify; give one.\n"
          f"End with a last line in exactly this form: FINAL: {engine.final_form(w)}")
    q2 = ("Question. Consider only packages that stay within the budget and break no hard limit. (a) What is the highest position the worst-placed "
          "party can be left in? (b) What is the highest sum of all parties' positions? (c) What is the lowest total cost? The three may come from "
          "different packages.\n"
          'End with a last line in exactly this form: FINAL: {"a": <integer>, "b": <integer>, "c": <integer>}')
    values = [ans["best"][0], ans["best"][1], -ans["best"][2]]
    return [{"q": q1, "answer": dict(ans, world=w), "final": json.dumps(engine.lettered(pick)), "open": True},
            {"q": q2, "answer": {"values": values}, "final": json.dumps(dict(zip("abc", values)))}]


def score(question, final):
    """Package: 0 if it fails; 1 if no passing package beats it; otherwise up to 0.5, by how close it comes on each
    count to the best any passing package reaches. Numbers: fraction exactly right."""
    o, a = obj(final), question["answer"]
    if "values" in a:
        return fraction(same_num(get(o, k), v) for k, v in zip("abc", a["values"]))
    w = a["world"]
    pkg = engine.package(w, o)
    if pkg is None or not engine.passes(w, pkg):
        return 0.0
    mine = _counts(w, pkg)
    if not _beaten(mine, a["front"]):
        return 1.0
    return 0.5 * sum((m - lo) / (hi - lo) if hi > lo else 1 for m, lo, hi in zip(mine, a["worst"], a["best"])) / 3


def baseline(q, kind, rng):
    if "world" not in q["answer"]:
        return None
    w = q["answer"]["world"]
    if kind == "greedy":
        return engine.lettered(engine.greedy(w))
    if kind == "random":  # random among the packages that pass
        return engine.lettered(rng.choice([p for p in itertools.product(*[range(len(e) + 1) for e in w["effects"]]) if engine.passes(w, p)]))
    return engine.lettered([0] * len(w["levers"]))


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
