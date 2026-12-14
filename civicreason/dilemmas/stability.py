"""stability: does a proposed settlement hold against what each party and each listed group can secure by walking away?

A settlement can be good for every party taken singly and still fall apart because a group does better outside.
First answer: holds or not, with one party or group that shows it: one that gains by leaving, with its gain, or,
where the settlement holds, one that is closest to leaving, with its margin (every such party or group is
accepted). Second answer: top-ups of the lowest cost that leave every party and listed group a stated margin
better off inside; any such top-ups are a full answer, recomputed from what the model states. Top-ups that work
but cost more earn partial credit only if they cost less than the step-by-step method (_greedy) runs up, and in
every scenario that method ends above the lowest cost. Solver: own arithmetic for positions, then a branch on
the worst-served group with a memo. Checker: the engine's plain functions and every way of spending each total
cost in turn, from 0 up. Past 12 parties those ways are too many to list, so for each total the checker hands out
units party by party and drops a start as soon as some party or group can no longer be given what it is short of
with the money left.
"""
import functools
import itertools
import json
import math
import sys

from civicreason.common import get, num, obj, same_num
from civicreason.dilemmas import engine

NAME = "stability"
# One row per level. size: n parties and listed groups. depth: k levers behind the settlement, joint effects,
# the largest group, how many outside figures depend on a lever of the settlement, and `most`: scenarios whose
# cheapest top-ups cost more than this are not used. walk: where a settlement is not meant to hold, the share of
# groups whose outside figure may lie above what they get inside (all of them unless stated); the rest lie at or
# just below it, so that with many groups listed only a few walk away and many are short of the margin. spread
# widens the range those figures are drawn from, which leaves fewer groups short.
LEVELS = {
    1: dict(n=3, k=2, links=0, groups=1, size=2, cond=0, most=8),
    2: dict(n=4, k=3, links=1, groups=2, size=2, cond=0, most=8),
    3: dict(n=6, k=3, links=2, groups=4, size=3, cond=1, most=8),
    4: dict(n=10, k=5, links=4, groups=10, size=4, cond=4, most=8),
    5: dict(n=12, k=6, links=6, groups=14, size=5, cond=6, most=10),
    6: dict(n=16, k=8, links=10, groups=28, size=6, cond=12, most=14, walk=0.08, spread=2),
    7: dict(n=20, k=8, links=14, groups=48, size=7, cond=20, most=14, walk=0.05, spread=6),
    # from level 8 the second question is a search over all settlements: the cheapest one that holds
    8: dict(n=12, k=8, settings=4, touch=5, links=8, groups=14, size=4, cond=4, search=True),
    9: dict(n=16, k=8, settings=6, touch=6, links=12, groups=20, size=5, cond=6, search=True),
    10: dict(n=20, k=8, settings=9, touch=7, links=16, groups=28, size=6, cond=8, search=True),
}
_LEAST = 5  # scenarios whose cheapest top-ups cost less than this are not used: a few units handed out at random would do


def draw(rng, level, arch):
    row = LEVELS[level]
    n = row["n"]
    if "search" in row:
        w = engine.pw(rng, engine.frame(rng, arch, n, row["k"]), row["settings"], row["touch"], row["links"])
        engine.lever_menu(rng, w)
        moved, sizes = rng.sample(range(row["k"]), 4), range(2, row["size"] + 1)
        picked = {}
        while len(picked) < row["groups"]:
            picked[tuple(sorted(rng.sample(range(n), rng.choices(sizes, [math.comb(n, size) for size in sizes])[0])))] = None
        out = [{"members": list(members), "value": 0, "bonus": None} for members in [(a,) for a in range(n)] + list(picked)]
        for o in rng.sample(out[n:], row["cond"]):
            o["bonus"] = [rng.randrange(row["k"]), rng.randint(1, row["settings"]), rng.randint(2, 5)]
        w.update(settle=[rng.randint(1, row["settings"]) * (l in moved) for l in range(row["k"])], outside=out, margin=0, price=[], most=0)
        w["goal"] = engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen))  # the outside figures are what some settlement just meets
        for o, value in zip(out, w["goal"] or []):
            o["value"] = value
        if not w["goal"]:
            return None
        gaps = [o["value"] - e for o, e in zip(out, _s_ends(w, _proposed(w)))]
        # under the proposed settlement it is a group, not a party alone, that gains most by leaving: the party its levers hurt most would be a guess from the words
        return w if max(gaps) > 0 and max(gaps[n:]) > max(gaps[:n]) else None
    w = engine.pw(rng, engine.frame(rng, arch, n, row["k"]), 2, 2 + (level > 2), row["links"])
    w["settle"] = [rng.randint(0, 2) for _ in range(row["k"])]
    if not any(w["settle"]):
        return None
    pos = engine.position(w, w["settle"])
    hold, slack = arch["lot"] < 0.35, rng.randint(0, 3)  # a settlement meant to hold is drawn with every outside figure `slack` or more below
    single = lambda: -rng.randint(slack, 5) if hold or rng.random() < 0.9 else rng.randint(1, 2)
    out = [{"members": [a], "value": pos[a] + single(), "bonus": None} for a in range(n)]
    sizes = range(2, row["size"] + 1)
    if "walk" in row:  # too many possible groups to list (138,000 at level 7): drawn one at a time, each as likely as any other
        picked = {}
        while len(picked) < row["groups"]:
            picked[tuple(sorted(rng.sample(range(n), rng.choices(sizes, [math.comb(n, size) for size in sizes])[0])))] = None
        picked = [list(members) for members in picked]
    else:
        picked = rng.sample([list(c) for size in sizes for c in itertools.combinations(range(n), size)], row["groups"])
    for members in picked:
        near = hold or ("walk" in row and rng.random() >= row["walk"])
        out.append({"members": members, "value": sum(pos[a] for a in members) + (-rng.randint(slack * hold, 4 + slack * hold + row.get("spread", 0)) if near else rng.randint(-4, 3)), "bonus": None})
    for o in rng.sample(out[n:], row["cond"]):
        o["bonus"] = [rng.randrange(row["k"]), rng.randint(1, 2), rng.randint(2, 5)]
    w.update(outside=out, margin=slack * hold + rng.randint(1, 2), price=[rng.randint(1, 2 + (level > 2)) for _ in range(n)], most=row["most"])
    s = solve(w)
    if s is None or s["holds"] != hold or len(s["shown"]) > 3 or s["repair"] < _LEAST:
        return None
    if _bill(w, _greedy(w)) == s["repair"]:
        return None  # topping up whoever closes most of the gap per unit of cost must not be the cheapest way
    return w


def _shown(w, gaps):
    """The parties and groups that show the verdict, each with its figure: those that gain by leaving and their
    gains, or, if none does, those closest to leaving and their margin."""
    worst = max(gaps)
    most = "menu" in w  # from level 8 only the one that gains most by leaving shows that a settlement does not hold
    return sorted([o["members"], abs(g)] for o, g in zip(w["outside"], gaps) if (g > 0 if worst > 0 and not most else g == worst))


def _proposed(w):
    """The proposed settlement as items of the menu."""
    return [i for i, m in enumerate(w["menu"]) if w["settle"][m["set"][0]] == m["set"][1]]


def _s_ends(w, chosen):
    """For every party and every listed group, what its members get between them under the settlement the chosen settings
    make up, less what the group's outside figure gains from that settlement; None if two of them set the same lever."""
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
    return [sum(pos[a] for a in o["members"]) - (o["bonus"][2] if o["bonus"] and at.get(o["bonus"][0], 0) >= o["bonus"][1] else 0) for o in w["outside"]]


def _c_ends(w, chosen):
    pkg = engine.packed(w, chosen)
    if pkg is None:
        return None
    ends, pos = [], engine.position(w, pkg)
    for o in w["outside"]:
        inside = sum(pos[a] for a in o["members"])
        if o["bonus"]:
            lever, setting, more = o["bonus"]
            inside -= more * (pkg[lever] >= setting)
        ends.append(inside)
    return ends


def solve(w):
    if "menu" in w:
        found = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
        gaps = [o["value"] - e for o, e in zip(w["outside"], _s_ends(w, _proposed(w)))]
        return found and {"holds": max(gaps) <= 0, "shown": _shown(w, gaps), "found": found}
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
    floor = {o["members"][0]: max(0, g + w["margin"]) for o, g in zip(w["outside"], gaps) if len(o["members"]) == 1}  # a single party's need is its own
    needs = [(o["members"], g + w["margin"] - sum(floor[a] for a in o["members"])) for o, g in zip(w["outside"], gaps) if len(o["members"]) > 1]
    groups = [members for members, x in needs if x > 0]  # the groups still short once every party has what it needs for itself
    needs = tuple(x for _, x in needs if x > 0)

    price, most = w["price"], w["most"]
    cheap = [min(price[a] for a in g) for g in groups]
    one = {a: [a in g for g in groups] for g in groups for a in g}  # what a unit to a party takes off each group's need

    @functools.lru_cache(maxsize=None)
    def more(needs, left):
        """Lowest further cost of meeting the groups' remaining needs; over the limit if `left` cannot cover it."""
        worst = max(range(len(needs)), key=needs.__getitem__, default=None)
        if worst is None or needs[worst] <= 0:
            return 0
        spend, taken = 0, set()  # groups with no member in common each need units of their own: no top-ups can cost less than this
        for i in sorted(range(len(needs)), key=lambda i: -needs[i]):
            if needs[i] > 0 and taken.isdisjoint(groups[i]):
                spend += needs[i] * cheap[i]
                taken.update(groups[i])
        if left < spend:
            return most + 1
        return min(price[a] + more(tuple(map(int.__sub__, needs, one[a])), left - price[a]) for a in groups[worst])

    start = sum(units * price[a] for a, units in floor.items())
    repair = start + more(needs, most - start) if start <= most else most + 1
    if not 0 < repair <= most:
        return None
    return {"holds": max(gaps) <= 0, "shown": _shown(w, gaps), "repair": repair}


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


def _ways(parties, price, total):
    """Every way of buying whole units for these parties at a total cost of exactly `total`, as {party: units}."""
    if not parties:
        if total == 0:
            yield {}
        return
    a = parties[0]
    for units in range(total // price[a] + 1):
        for rest in _ways(parties[1:], price, total - units * price[a]):
            yield {a: units, **rest}


def _within(w, need, short, total):
    """Top-ups as {party: units} that cost `total` or less and meet every need, or None. The parties in `short` are taken in turn and each
    is given every number of units the money left pays for; a start is dropped once the money left cannot buy some group what it still lacks."""
    price = w["price"]

    def go(i, left, way):
        for members, x in need:
            x -= sum(way.get(a, 0) for a in members)
            if x > 0 and x * min((price[a] for a in members if a in short[i:]), default=left + 1) > left:
                return None
        if i == len(short):
            return way
        for units in range(left // price[short[i]] + 1):
            found = go(i + 1, left - units * price[short[i]], {**way, short[i]: units})
            if found is not None:
                return found

    return go(0, total, {})


def _cheapest(w):
    """Top-ups of the lowest cost: every total cost in turn from 0 up to the limit, and at each every way of
    spending exactly that much on the parties that are short themselves or sit in a group that is. None if nothing
    within the cost limit will do."""
    n, pos = len(w["actors"]), engine.position(w, w["settle"])
    need = [(o["members"], _gap(w, o, pos) + w["margin"]) for o in w["outside"]]
    short = sorted({a for members, x in need if x > 0 for a in members})
    for total in range(w["most"] + 1):
        if n > 12:  # too many ways of spending the total to list
            way = _within(w, [x for x in need if x[1] > 0], short, total)
            if way is not None:
                return [way.get(a, 0) for a in range(n)]
            continue
        for way in _ways(short, w["price"], total):
            if all(sum(way.get(a, 0) for a in members) >= x for members, x in need):
                return [way.get(a, 0) for a in range(n)]
    return None


def check(w):
    pos = engine.position(w, w["settle"])
    gaps = [_gap(w, o, pos) for o in w["outside"]]
    if "menu" in w:
        found = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
        return found and {"holds": not any(g > 0 for g in gaps), "shown": _shown(w, gaps), "found": found}
    extra = _cheapest(w)
    if extra is None or not any(extra):
        return None
    return {"holds": not any(g > 0 for g in gaps), "shown": _shown(w, gaps), "repair": _bill(w, extra)}


def _names(w, members):
    return [w["actors"][a]["name"] for a in members]


def render(w):
    lines = engine.intro(w) + engine.lever_text(w, costs="menu" in w)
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
          "give one, as the list of its members) and by how much its outside figure exceeds what its members get under the settlement. If it holds, name "
          "the party or listed group that is closest to walking away, the one whose members get the least more under the settlement than its outside "
          "figure (several may be level; give one, as the list of its members), and that amount (0 if it is exactly level).\n"
          'End with a last line in exactly this form: FINAL: {"holds": <true or false>, "walks": ["<party>", ...], "by": <integer>}')
    q2 = (f"Question. Keep the proposed settlement and add top-ups: whole units added to the positions of the parties you choose. A unit added to a "
          f"party costs that party's rate: {', '.join(f'{x} {c}' for x, c in zip(names, w['price']))}. Find top-ups of the lowest total cost such that "
          f"every party ends at least {w['margin']} above its figure alone, and every listed group's members end, in total, at least {w['margin']} above "
          "the figure for the group. Several answers may qualify; give one, leaving out parties that get nothing.\n"
          'End with a last line in exactly this form: FINAL: {"topups": {"<party>": <units>, ...}}')
    members, by = ans["shown"][0]
    a1 = {"holds": ans["holds"], "walks": _names(w, members), "by": by}
    if "menu" in w:
        q1 = q1.replace("name one party or one listed group that does better by walking away (several may; give one, as the list of its members)",
                        "name the party or listed group that gains most by walking away (several may be level; give one, as the list of its members)")
        return [{"q": q1, "answer": dict(ans, world=w, ask="holds"), "final": json.dumps(a1), "open": len(ans["shown"]) > 1, "names": names},
                engine.package_question(w | ans, "Set the proposed settlement aside. A settlement is one setting for every lever, and it costs what its settings cost. Which settlement "
                                        "holds, with no party and no listed group better off walking away, at the lowest total cost?")]
    a2 = {"topups": {names[a]: e for a, e in enumerate(_cheapest(w)) if e}}
    return [{"q": q1, "answer": dict(ans, world=w, ask="holds"), "final": json.dumps(a1), "open": len(ans["shown"]) > 1, "names": names},
            {"q": q2, "answer": dict(ans, world=w, ask="topups", step=_bill(w, _greedy(w))), "final": json.dumps(a2), "open": True, "names": names}]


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
    """Holds or not: 0 if that is wrong, and 0 for the verdict alone. With a party or group that shows it (one that
    gains by leaving, or one closest to leaving where the settlement holds): 0.6, and 1 with its figure as well.
    Top-ups: 0 unless they give every party and group the margin; 1 at the lowest cost; above it, up to 0.5 for the
    share saved of what the step-by-step method spends over the lowest cost (nothing at or above that method's cost)."""
    o, a = obj(final), question["answer"]
    if "package" in a:
        return engine.search_score(question, final)
    w = a["world"]
    if a["ask"] == "topups":
        extra = _topups(w, get(o, "topups"))
        if extra is None or not _enough(w, extra):
            return 0.0
        bill = _bill(w, extra)
        return 1.0 if bill == a["repair"] else 0.5 * max(0, a["step"] - bill) / (a["step"] - a["repair"])
    walks, by = get(o, "walks"), get(o, "by")
    if get(o, "holds") is not a["holds"] or not isinstance(walks, list):
        return 0.0
    members = sorted((engine.who(w, x) for x in walks), key=lambda i: -1 if i is None else i)
    hit = next((figure for m, figure in a["shown"] if m == members), None)
    return 0.0 if hit is None else 1.0 if same_num(by, hit) else 0.6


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
    if "package" in a:
        return None
    w = a["world"]
    if kind == "words":  # whoever the settlement's levers are said to hurt most walks away, or gets a unit
        hurt = [sum(signs[p] < 0 for signs, s in zip(engine.said(w), w["settle"]) if s) for p in range(len(w["actors"]))]
        if a["ask"] != "topups":
            return {"holds": False, "walks": [w["actors"][hurt.index(max(hurt))]["name"]], "by": 0}
        return {"topups": {w["actors"][p]["name"]: 1 for p, h in enumerate(hurt) if h}}
    if a["ask"] != "topups":
        return None
    extra = _greedy(w) if kind == "greedy" else [0] * len(w["actors"])
    while kind == "random" and not _enough(w, extra):
        extra[rng.randrange(len(extra))] += 1
    return {"topups": {w["actors"][i]["name"]: e for i, e in enumerate(extra) if e}}


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
