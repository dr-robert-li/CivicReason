"""stability: does a proposed settlement hold against what each party and each listed group can secure by walking away?

A settlement can be good for every party taken singly and still fall apart because a group does better outside.
First answer: holds or not; if not, any one party or group that gains by leaving, with its gain (every such
group is accepted). Second answer: top-ups of the lowest cost that leave every party and listed group a
stated margin better off inside; any such top-ups are a full answer, recomputed from what the model states.
Solver: own arithmetic for positions, then a branch on the worst-served group with a memo. Checker: the engine's
plain functions and every way of handing out up to six units.
"""
import functools
import itertools
import json
import sys

from civicreason.common import get, num, obj, same_num
from civicreason.dilemmas import engine

NAME = "stability"
# One row per level. size: n parties and listed groups. depth: k levers behind the settlement, joint effects,
# the largest group, how many outside figures depend on a lever of the settlement, and the share of scenarios
# in which topping up whoever closes most of the gap per unit of cost is not the cheapest way (trap).
LEVELS = {
    1: dict(n=3, k=2, links=0, groups=1, size=2, cond=0, trap=0.3),
    2: dict(n=4, k=3, links=1, groups=2, size=2, cond=0, trap=0.4),
    3: dict(n=6, k=3, links=2, groups=4, size=3, cond=1, trap=0.4),
    4: dict(n=8, k=4, links=3, groups=6, size=3, cond=2, trap=0.4),
    5: dict(n=10, k=4, links=4, groups=8, size=4, cond=3, trap=0.5),
}
_MOST = 6  # scenarios whose cheapest top-ups cost more than this are not used


def draw(rng, level, arch):
    row = LEVELS[level]
    n = row["n"]
    w = engine.pw(rng, engine.frame(rng, arch, n, row["k"]), 2, 2 + (level > 2), row["links"])
    w["settle"] = [rng.randint(0, 2) for _ in range(row["k"])]
    if not any(w["settle"]):
        return None
    pos = engine.position(w, w["settle"])
    hold, slack = arch["lot"] < 0.35, rng.randint(0, 3)  # a settlement meant to hold is drawn with every outside figure `slack` or more below
    single = lambda: -rng.randint(slack, 5) if hold or rng.random() < 0.9 else rng.randint(1, 2)
    out = [{"members": [a], "value": pos[a] + single(), "bonus": None} for a in range(n)]
    pool = [list(c) for size in range(2, row["size"] + 1) for c in itertools.combinations(range(n), size)]
    for members in rng.sample(pool, row["groups"]):
        out.append({"members": members, "value": sum(pos[a] for a in members) + (-rng.randint(slack, 4 + slack) if hold else rng.randint(-4, 3)), "bonus": None})
    for o in rng.sample(out[n:], row["cond"]):
        o["bonus"] = [rng.randrange(row["k"]), rng.randint(1, 2), rng.randint(2, 5)]
    w.update(outside=out, margin=slack * hold + rng.randint(1, 2), price=[rng.randint(1, 2 + (level > 2)) for _ in range(n)])
    s = solve(w)
    if s is None or s["holds"] != hold or len(s["blockers"]) > 3:
        return None
    if arch["lot"] * 7 % 1 < row["trap"] and _bill(w, _greedy(w)) == s["repair"]:
        return None
    return w


def solve(w):
    pkg, pos = w["settle"], list(w["base"])
    for l, s in enumerate(pkg):
        if s:
            pos = [p + d for p, d in zip(pos, w["effects"][l][s - 1])]
    for link in w["links"]:
        (a, s), (b, t) = link["when"]
        if pkg[a] >= s and pkg[b] >= t:
            pos[link["actor"]] += link["delta"]
    gaps = []  # outside figure minus what the members get inside
    for o in w["outside"]:
        bonus = o["bonus"][2] if o["bonus"] and pkg[o["bonus"][0]] >= o["bonus"][1] else 0
        gaps.append(o["value"] + bonus - sum(pos[a] for a in o["members"]))
    blockers = sorted([o["members"], g] for o, g in zip(w["outside"], gaps) if g > 0)
    floor = {o["members"][0]: max(0, g + w["margin"]) for o, g in zip(w["outside"], gaps) if len(o["members"]) == 1}  # a single party's need is its own
    groups = [o["members"] for o in w["outside"] if len(o["members"]) > 1]
    needs = tuple(g + w["margin"] - sum(floor[a] for a in o["members"]) for o, g in zip(w["outside"], gaps) if len(o["members"]) > 1)

    price = w["price"]

    @functools.lru_cache(maxsize=None)
    def more(needs, left):
        """Lowest further cost of meeting the groups' remaining needs; over the limit if `left` cannot cover it."""
        worst = max(range(len(needs)), key=needs.__getitem__, default=None)
        if worst is None or needs[worst] <= 0:
            return 0
        if left < needs[worst]:
            return _MOST + 1
        return min(price[a] + more(tuple(x - (a in g) for x, g in zip(needs, groups)), left - price[a]) for a in groups[worst])

    start = sum(units * price[a] for a, units in floor.items())
    repair = start + more(needs, _MOST - start) if start <= _MOST else _MOST + 1
    if not 0 < repair <= _MOST:
        return None
    return {"holds": not blockers, "blockers": blockers, "margin": -max(gaps), "repair": repair}


def _gap(w, o, pos):
    """How much more a party or group gets outside than its members get at `pos`."""
    value = o["value"] + (o["bonus"][2] if o["bonus"] and w["settle"][o["bonus"][0]] >= o["bonus"][1] else 0)
    return value - sum(pos[a] for a in o["members"])


def _enough(w, extra, pos=None):
    """Do these top-ups leave every party and listed group the stated margin better off inside?"""
    pos = [p + e for p, e in zip(pos or engine.position(w, w["settle"]), extra)]
    return all(_gap(w, o, pos) + w["margin"] <= 0 for o in w["outside"])


def _bill(w, extra):
    return sum(e * c for e, c in zip(extra, w["price"]))


def _cheapest(w):
    """Top-ups of the lowest cost, trying every way of giving up to _MOST units (a unit costs 1 or more) to the
    parties that are short themselves or sit in a group that is. None if nothing within the cost limit will do."""
    n, pos = len(w["actors"]), engine.position(w, w["settle"])
    short = sorted({a for o in w["outside"] if _gap(w, o, pos) + w["margin"] > 0 for a in o["members"]})
    ways = ([c.count(a) for a in range(n)] for total in range(_MOST + 1) for c in itertools.combinations_with_replacement(short, total))
    best = min((x for x in ways if _bill(w, x) <= _MOST and _enough(w, x, pos)), key=lambda x: _bill(w, x), default=None)
    return best


def check(w):
    pos = engine.position(w, w["settle"])
    gaps = [_gap(w, o, pos) for o in w["outside"]]
    extra = _cheapest(w)
    if extra is None or not any(extra):
        return None
    blockers = sorted([o["members"], g] for o, g in zip(w["outside"], gaps) if g > 0)
    return {"holds": not blockers, "blockers": blockers, "margin": min(-g for g in gaps), "repair": _bill(w, extra)}


def _names(w, members):
    return [w["actors"][a]["name"] for a in members]


def render(w):
    lines = engine.intro(w) + engine.lever_text(w, costs=False)
    lines += ["", "The proposed settlement: " + ", ".join(f"{engine.LETTERS[l]} at setting {s}" for l, s in enumerate(w["settle"])) + "."]
    lines += ["", "Walking away. A party that leaves the settlement gets, instead of its position under the settlement, the figure stated for it alone. "
              "A listed group that leaves together gets the figure stated for the group, as a total for its members to share as they like."]
    for o in w["outside"]:
        who = f"{_names(w, o['members'])[0]} alone" if len(o["members"]) == 1 else " and ".join(_names(w, o["members"])) + " together"
        b = o["bonus"]
        lines.append(f"- {who}: {o['value']}" + (f" ({o['value'] + b[2]} if the settlement has {engine.LETTERS[b[0]]} at setting {b[1]} or higher)" if b else "") + ".")
    lines += ["", "The settlement holds if no party's position under it is below the figure for that party alone, and no listed group's members have "
              "positions under it that add up to less than the figure for that group."]
    return "\n".join(lines)


def questions(w, ans):
    names = _names(w, range(len(w["actors"])))
    q1 = ("Question. Does the proposed settlement hold? If it does not, name one party or one listed group that does better by walking away (several may; "
          "give one, as the list of its members) and by how much its outside figure exceeds what its members get under the settlement. If it holds, give "
          "an empty list and the smallest amount by which any party or listed group is better off inside than outside (0 if one of them is exactly level).\n"
          'End with a last line in exactly this form: FINAL: {"holds": <true or false>, "walks": ["<party>", ...], "by": <integer>}')
    q2 = (f"Question. Keep the proposed settlement and add top-ups: whole units added to the positions of the parties you choose. A unit added to a "
          f"party costs that party's rate: {', '.join(f'{x} {c}' for x, c in zip(names, w['price']))}. Find top-ups of the lowest total cost such that "
          f"every party ends at least {w['margin']} above its figure alone, and every listed group's members end, in total, at least {w['margin']} above "
          "the figure for the group. Several answers may qualify; give one, leaving out parties that get nothing.\n"
          'End with a last line in exactly this form: FINAL: {"topups": {"<party>": <units>, ...}}')
    members, short = ans["blockers"][0] if ans["blockers"] else ([], ans["margin"])
    a1 = {"holds": ans["holds"], "walks": _names(w, members), "by": short}
    a2 = {"topups": {names[a]: e for a, e in enumerate(_cheapest(w)) if e}}
    return [{"q": q1, "answer": dict(ans, world=w, ask="holds"), "final": json.dumps(a1), "open": not ans["holds"], "names": names},
            {"q": q2, "answer": dict(ans, world=w, ask="topups"), "final": json.dumps(a2), "open": True, "names": names}]


def _topups(w, o):
    """Top-ups a model states, as units per party; None if a name is not a party or an amount is not a whole number of 0 or more."""
    extra = [0] * len(w["actors"])
    for name, units in o.items() if isinstance(o, dict) else [(None, None)]:
        a, u = engine.who(w, name), num(units)
        if a is None or u is None or u < 0 or u != int(u) or u > 10 ** 6:
            return None
        extra[a] += int(u)
    return extra


def score(question, final):
    """Holds or not: 0 if that is wrong. A settlement that fails: 0.25, 0.6 with a party or group that does gain by
    leaving, 1 with its gain as well. One that holds: 0.25, 1 with the smallest margin. Top-ups: 0 unless they give
    every party and group the margin; 1 at the lowest cost, otherwise half of lowest cost over the cost given."""
    o, a = obj(final), question["answer"]
    w = a["world"]
    if a["ask"] == "topups":
        extra = _topups(w, get(o, "topups"))
        if extra is None or not _enough(w, extra):
            return 0.0
        return 1.0 if _bill(w, extra) == a["repair"] else 0.5 * a["repair"] / _bill(w, extra)
    walks, by = get(o, "walks"), get(o, "by")
    if get(o, "holds") is not a["holds"] or not isinstance(walks, list):
        return 0.0
    if a["holds"]:
        return 1.0 if not walks and same_num(by, a["margin"]) else 0.25
    members = sorted((engine.who(w, x) for x in walks), key=lambda i: -1 if i is None else i)
    hit = next((short for m, short in a["blockers"] if m == members), None)
    return 0.25 if hit is None else 1.0 if same_num(by, hit) else 0.6


def _greedy(w):
    """Top-ups built one unit at a time, each the unit that removes the most of what is still missing per unit of cost."""
    pos, extra = engine.position(w, w["settle"]), [0] * len(w["actors"])
    missing = lambda e: sum(max(0, _gap(w, o, [p + x for p, x in zip(pos, e)]) + w["margin"]) for o in w["outside"])
    while missing(extra):
        now = missing(extra)
        a = max(range(len(extra)), key=lambda a: (now - missing([x + (i == a) for i, x in enumerate(extra)])) / w["price"][a])
        extra[a] += 1
    return extra


def baseline(q, kind, rng):
    a = q["answer"]
    w = a["world"]
    if a["ask"] != "topups":
        return None
    extra = _greedy(w) if kind == "greedy" else [0] * len(w["actors"])
    while kind == "random" and not _enough(w, extra):
        extra[rng.randrange(len(extra))] += 1
    return {"topups": {w["actors"][i]["name"]: e for i, e in enumerate(extra) if e}}


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
