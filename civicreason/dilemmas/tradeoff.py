"""tradeoff: which package serves the whole and whoever ends worst off, under a budget and hard limits, when the parties react for reasons of their own?

The polity adopts a set of measures it can pay for. Their changes and the joint effects between them are added up, every measure opens deeds to the
parties, and a party chooses among all that the package opens (`society`). From the middle of the dial the package stands for more rounds, and laws come into force
through what is done. In the end a package is worth its result for the polity and twice the standing of the party that is worst off, or a stated low value where a
hard limit is broken. How well off a party is depends on what it wants, and that is known only as far as the dial lets it be.

First part: the package. It is worth its average over every set of aims that fits what is known; 0 is the better of two short ways, the package of somebody who
reckons with no reactions and an even guess among the packages that can be paid for; 1 is the best package. Second part: who ends worst off under some stated
packages. An answer is worth its chance; 0 is an even guess among the three, 1 the likeliest. Solver: every package as one measure of `society.World`, with what is
worked out remembered. Checker: `society.brute` and `society.again`, packages counted up as binary numbers, their changes made here, each life lived through by itself.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "tradeoff"
# measures, fewest and most packages the budget may allow, joint effects, limits, packages the second part asks about
_SIZE = {1: (3, 3, 5, 1, 1, 2), 2: (4, 5, 7, 1, 1, 2), 3: (4, 5, 8, 1, 1, 3), 4: (5, 7, 10, 2, 1, 3), 5: (4, 6, 9, 2, 2, 3), 6: (5, 7, 11, 2, 2, 3), 7: (5, 7, 12, 3, 2, 3), 8: (5, 8, 13, 3, 2, 3),
         9: (5, 7, 11, 3, 2, 3), 10: (5, 8, 12, 3, 2, 3), 11: (5, 9, 13, 4, 2, 4)}
LEVELS = {x: dict(z, event=False, **dict(zip(("k", "least", "most", "joint", "limits", "ask"), _SIZE[x]))) for x, z in so.DIAL.items()}
LOW = -10  # what a package is worth that breaks a limit: as little as the result alone can come to
DEAF = [[], [], []]


# ---- what a package does ----

def standing(a, s):
    """How well off a party with the aim a is at the figures s, 0 to 30: a figure it is against counts as what is missing to 10."""
    return so.dot(a, s) + 10 * sum(-x for x in a if x < 0)


def stand(h, s):
    """The standings of the three parties at the figures s, each by the aim in force there."""
    return [standing(so.in_force(m, s), s) for m in h]


def _packages(w):
    """Every package that can be paid for, the smaller ones first."""
    return [c for c in _sets(w) if sum(w["cost"][m] for m in c) <= w["budget"]]


def _sets(w):
    k = range(len(w["measures"]))
    return [c for n in k for c in combinations(k, n + 1)]


def _whole(w, pack, deaf):
    """The package as one measure."""
    do = [w["measures"][m]["do"] for m in pack] + [j["do"] for j in w["joint"] if set(j["pair"]) <= set(pack)]
    return {"do": [sum(d[i] for d in do) for i in so.I], "opens": DEAF if deaf else [sorted({d for m in pack for d in w["measures"][m]["opens"][p]}) for p in range(3)]}


def _lives(w):
    """A function that says how packages end over the sets of aims H, and remembers it: for each a count {(figures, whether order has broken down, lowest standing, who has it): weight}.
    Costs, budget and limits play no part in this."""
    worlds, memo, sets = {}, {}, _sets(w)

    def one(H, pack, rounds, deaf):
        if deaf not in worlds:
            worlds[deaf] = so.World(w, dict(w, measures=[_whole(w, p, deaf) for p in sets]))
        W, m, out = worlds[deaf], sets.index(pack), Counter()
        for k, h in H:
            st = W.step(h, so.start(w["start"]), m)[0]
            for _ in range(rounds - 1):
                st = W.step(h, st, None, opens=W.opens[m])[0]  # the package brings its change once and leaves the same deeds open
            v = stand(h, st[0])
            out[st[0], st[2], min(v), v.index(min(v))] += k
        return out

    def ends(H, packs, rounds=w["z"]["rounds"], deaf=False):
        for p in packs:
            if (id(H), p, rounds, deaf) not in memo:
                memo[id(H), p, rounds, deaf] = one(H, p, rounds, deaf)
        return [memo[id(H), p, rounds, deaf] for p in packs]
    return ends


def _broken(w, s):
    return any(s[f] < v if kind == "floor" else s[f] > v for kind, f, v in w["limits"])


def _values(w, ends, care=2, limits=True):
    """What every package is worth; with care=0 to somebody who forgets whoever is worst off, with limits=False to somebody who forgets the hard limits."""
    worth = lambda s, over, low: LOW if over or limits and _broken(w, s) else so.dot(w["weights"], s) + care * low
    return [Fraction(sum(k * worth(*y[:3]) for y, k in e.items()), sum(e.values())) for e in ends]


def _worst(ends):
    """For every package {party that ends worst off (the first of equals): chance}."""
    out = []
    for e in ends:
        c = Counter()
        for (*_, who), k in e.items():
            c[who] += k
        out.append({p: Fraction(k, sum(c.values())) for p, k in c.items()})
    return out


def _pick(values):
    return values.index(max(values))


def _zero(v, blind):
    return max(v[_pick(blind)], Fraction(sum(v), len(v)))


# ---- which cases are kept ----

def _moves(rng, w):
    """Measures, joint effects, laws and the figures as they stand."""
    z = w["z"]
    v = {**so.moves(rng, w, laws=0, opens=2), "start": [rng.randint(3, 7) for _ in so.I]}
    v["joint"] = [{"pair": list(c), "do": _some(rng, 2, 3)} for c in sorted(rng.sample(list(combinations(range(z["k"]), 2)), z["joint"]))]
    for i in range(z["laws"]):
        q, r = rng.choice(v["measures"])["opens"], rng.choice(v["measures"])["opens"]
        p, p2 = rng.randrange(3), rng.randrange(3)
        when = ["figure", rng.randrange(4), rng.randint(6, 8)] if rng.random() < 0.5 else ["deed", p, rng.choice(q[p])]
        v["laws"].append({"when": when, "then": ["shut", p2, rng.choice(r[p2])] if i % 2 == 0 else ["drift", _some(rng, 2, 2)]})
    return v


def _terms(rng, w):
    """Costs, budget and limits, such that the budget allows a fit number of packages and every pair with a joint effect."""
    z = w["z"]
    while True:
        cost = [rng.randint(2, 6) for _ in range(z["k"])]
        v = {"cost": cost, "budget": rng.randint(6, 14), "limits": [["ceiling" if f == 3 else "floor", f, rng.randint(7, 9) if f == 3 else rng.randint(1, 3)] for f in sorted(rng.sample(so.I, z["limits"]))]}
        if z["least"] <= len(_packages({**w, **v})) <= z["most"] and all(cost[a] + cost[b] <= v["budget"] for a, b in (j["pair"] for j in w["joint"])):
            return v


def _some(rng, n, most):
    """A change to n of the four figures."""
    at = rng.sample(so.I, n)
    return [rng.choice((-1, 1)) * rng.randint(1, most) if i in at else 0 for i in so.I]


def draw(rng, level, arch):
    w = so.people(rng, arch, level)
    w["z"] = dict(LEVELS[level])
    H = so.known(w)
    if H is None:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    short, few = list(so.readers(w).values()), sorted(H, key=lambda y: -y[0])[:25]
    for _ in range(12):
        w.update(_moves(rng, w))
        ends = _lives(w)
        for _ in range(12):
            w.update(_terms(rng, w))
            if len(H) > 40 and not _fine(w, few, short, ends, 0.1):  # settles most cases at a fraction of the work
                continue
            sets = _fine(w, H, short, ends, 0)
            if sets:
                w["asked"] = list(rng.choice(sets))
                return w
    return None


def _fine(w, H, short, ends, slack):
    """The sets of packages the second part may ask about; none if the choice does not matter or a short way is good enough: reckoning with no reactions and, from point 5 on,
    taking the parties for what they seem, forgetting whoever is worst off, forgetting the limits, or looking at the first round only."""
    packs, hard, z = _packages(w), w["x"] >= 5, w["z"]
    now, deaf = ends(H, packs), ends(H, packs, deaf=True)
    v = _values(w, now)
    zero, one = _zero(v, _values(w, deaf)), max(v)
    if one - zero < 3 - 5 * slack or 2 * v.count(LOW) > len(v):  # nor may the limits alone do the choosing
        return []
    marks = [_values(w, now, care=0), _values(w, now, limits=False)] + [_values(w, ends(r, packs)) for r in short] + [_values(w, ends(H, packs, 1))] * (z["rounds"] > 1) if hard else []
    if any(so.share(v[_pick(m)], zero, one) > 0.6 + slack for m in marks):
        return []
    c = _worst(now)
    ok, top = [i for i in range(len(packs)) if max(c[i].values()) >= 0.5 - slack], [_likeliest(x) for x in c]
    ways = [list(map(_likeliest, _worst(e))) for e in [ends(r, packs) for r in short] + [deaf]] if hard else []
    earns = [[so.share(x.get(s, Fraction(0)), Fraction(1, 3), max(x.values())) for s, x in zip(says, c)] for says in ways]
    return [ids for ids in combinations(ok, z["ask"]) if len({top[i] for i in ids}) > 1 and all(sum(e[i] for i in ids) <= (0.5 + slack) * len(ids) for e in earns)]


def _likeliest(c):
    return max(range(3), key=lambda p: (c.get(p, 0), -p))


# ---- solver and checker ----

def solve(w):
    H, packs, ends = so.known(w), _packages(w), _lives(w)
    now = ends(H, packs)
    v, c = _values(w, now), [_worst(now)[i] for i in w["asked"]]
    return {"values": {_spell(p): str(x) for p, x in zip(packs, v)}, "zero": str(_zero(v, _values(w, ends(H, packs, deaf=True)))), "worst": [{"ABC"[p]: str(x) for p, x in sorted(o.items())} for o in c],
            "final": {"package": _spell(packs[_pick(v)]).split("+"), "worst": ["ABC"[_likeliest(o)] for o in c]}}


def _spell(pack):
    return "+".join(f"M{m + 1}" for m in pack)


def check(w):
    """The same from the wording."""
    H, n = so.brute(w), len(w["measures"])
    mass = sum(x for x, _ in H)
    packs = [[m for m in range(n) if b >> m & 1] for b in range(1, 1 << n)]
    packs = sorted((p for p in packs if w["budget"] >= sum(w["cost"][m] for m in p)), key=lambda p: (len(p), p))

    def lived(h, pack, silent=False):
        """The figures at the end and whether public order has broken down."""
        figs = []
        for i in so.I:
            x = w["start"][i]
            for m in pack:
                x += w["measures"][m]["do"][i]
            for j in w["joint"]:
                a, b = j["pair"]
                x += j["do"][i] if a in pack and b in pack else 0
            figs.append(min(10, max(0, x)))
        opens = [[d for d in range(8) if not silent and any(d in w["measures"][m]["opens"][p] for m in pack)] for p in range(3)]
        world = (tuple(figs), frozenset(), False)
        for _ in range(w["z"]["rounds"]):
            world = so.again(w, w, h, world, None, False, opens)[0]
        return world[0], world[2]

    def well(mind, s):
        own, agenda, (f, t) = mind
        return sum(abs(a) * (x if a > 0 else 10 - x) for a, x in zip(agenda if s[f] >= t else own, s))

    def worth(h, pack, silent=False):
        s, over = lived(h, pack, silent)
        for kind, f, v in w["limits"]:
            over = over or (kind == "floor" and s[f] < v) or (kind == "ceiling" and s[f] > v)
        return -10 if over else sum(a * x for a, x in zip(w["weights"], s)) + 2 * min(well(m, s) for m in h)

    v = [Fraction(sum(x * worth(h, p) for x, h in H), mass) for p in packs]
    calm = [sum(x * worth(h, p, True) for x, h in H) for p in packs]
    chances, says = [], []
    for i in w["asked"]:
        c = {}
        for x, h in H:
            s = lived(h, packs[i])[0]
            _, who = min((well(m, s), "ABC"[p]) for p, m in enumerate(h))
            c[who] = c.get(who, 0) + x
        chances.append({p: str(Fraction(c[p], mass)) for p in "ABC" if p in c})
        says.append(next(p for p in "ABC" if c.get(p) == max(c.values())))
    name = ["+".join(f"M{m + 1}" for m in p) for p in packs]
    return {"values": dict(zip(name, map(str, v))), "zero": str(max(v[calm.index(max(calm))], sum(v) / len(v))), "worst": chances, "final": {"package": name[v.index(max(v))].split("+"), "worst": says}}


# ---- the words ----

def standing_text(w):
    by = "the party's aim" if w["z"]["hide"] < 2 else "the aim the party has in force at the figures in question (its agenda if they have the figure that brings it into force at or above its level, otherwise its everyday aim)"
    return (f"The standing of a party, from 0 to 30, says how well off it is. It goes by {by}: a figure counted for (+) adds what it stands at, a figure counted against (−) adds 10 minus what it stands at, "
            "and the one that counts twice adds this twice. For example, with the aim 2 × jobs − unrest, jobs at 6 and unrest at 3, the standing is 2 × 6 + (10 − 3) = 19.")


def laws_text(w, before):
    if not w["laws"]:
        return []
    out = ["", "Rules that come into force through what is done. Each is out of force at the start; once its condition is met it is in force from the next round on, for good. A party to which every deed is closed does nothing."]
    out += ["- " + so.law_text(w, x).replace("before the measure", before) for x in w["laws"]]
    return out + ["If several rules in force change the figures at the beginning of a round, their changes are made one after the other in the order listed."] * (sum(x["then"][0] == "drift" for x in w["laws"]) > 1)


def render(w):
    P, n, pol = so.names(w), w["z"]["rounds"], w["polity"]
    out = so.tell(w, w["start"]) + ["", f"The decision. {pol} adopts one package now. A package is made up of one or more of the measures below, each at most once, and their costs together may not be more than the budget of {w['budget']}. "
                                    f"There {'is 1 round' if n == 1 else f'are {n} rounds'}. " + ("It goes as follows:" if n == 1 else "The first goes as follows:")]
    out.append("1. The package takes effect, all at once: for each figure the changes of all its measures, and of every joint effect that applies, are added up first, and only then is the figure moved by the sum (and stopped at 0 or 10).")
    out.append(f"2. {P[0]}, then {P[1]}, then {P[2]} each do one of the deeds that the package opens to them, starting from the figures as the step before has left them. These are all the deeds that any of its measures opens to the party, listed in the order of their numbers." + so.ahead(w, w))
    if n > 1:
        out.append(f"In every later round only step 2 is done, from the figures the round before has left: the package brings its changes only once, but the deeds it opens stay open, and a deed may be done again.")
    if w["tip"]:
        out.append("If unrest stands at 10 at the end of a round, public order breaks down: nothing more is done, and the figures stay as they are.")
    out += laws_text(w, "before anybody acts") + ["", "Measures:"]
    out += [f"- M{m + 1} ({w['names'][m]}): costs {w['cost'][m]}. {so.change(q['do'])}. Opens " + "; ".join(f"to {P[p]} {so.codes(p, o)}" for p, o in enumerate(q["opens"])) + "." for m, q in enumerate(w["measures"])]
    out += ["", "Joint effects:"] + [f"- If M{j['pair'][0] + 1} and M{j['pair'][1] + 1} are both in the package, this change comes on top: {so.change(j['do'])}." for j in w["joint"]]
    out += ["", standing_text(w), "", f"What a package is worth. It is settled by the figures after the {'round' if n == 1 else 'last round'}.",
            f"- Hard limits: {' and '.join(f'{so.FIGURES[f]} must be at {v} or ' + ('more' if kind == 'floor' else 'less') for kind, f, v in w['limits'])}. " + ("If this is not so" if len(w["limits"]) == 1 else "If one of these is not met")
            + (", or if public order has broken down" if w["tip"] else "") + f", the package is worth −{-LOW}, whatever else holds.",
            f"- Otherwise it is worth its result for {pol}, which is {so.total(w['weights'])}, plus 2 × the standing of the party that is worst off (the one with the lowest standing)."]
    return "\n".join(out)


def questions(w, ans):
    P, sure = so.names(w), w["z"]["hide"] == 0
    packs = _packages(w)
    avg = "" if sure else " Where what is known leaves more than one possibility for what the parties want, the worth is worked out for each by itself (−10 where a limit is broken in it) and then averaged over all that are left, each by how likely it is."
    q = [f"Question. (1) Which package that can be paid for has the highest {'' if sure else 'average '}worth?{avg} Credit grows with what a package is worth, so a good package that is not the best may earn part.",
         f"(2) Which party would be worst off after the {'round' if w['z']['rounds'] == 1 else 'last round'}, that is, have the lowest standing, if {w['polity']} adopted each of these packages instead? Go by the figures as they are then, also where a hard limit is broken{' or public order has broken down' if w['tip'] else ''}. "
         f"If two or three parties share the lowest standing, the answer is the first of them in the order {', '.join(P)}." + ("" if sure else " Name the party that is most likely to be the answer, given what is known.")]
    q += [f"{'abcd'[i]}) {' and '.join(_spell(packs[a]).split('+'))}{' alone' if len(packs[a]) == 1 else ''}" for i, a in enumerate(w["asked"])]
    q.append(f"Give a party by the letter of its deeds: A for {P[0]}, B for {P[1]}, C for {P[2]}. The two parts count the same. End with a last line in exactly this form, with as many measures as your package has: "
             'FINAL: {"package": ["M<number>", "M<number>"], "worst": [' + ", ".join(f'"<letter for {"abcd"[i]}>"' for i in range(len(w["asked"]))) + "]}")
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(ans["final"]), "w": w}]


# ---- scoring ----

def parts(question, final):
    """{part: 0 to 1}."""
    w, a = question["w"], question["answer"]
    v = {k: Fraction(x) for k, x in a["values"].items()}
    pack, who = so.named(final, "package"), so.named(final, "worst")
    ms = {so.number(m, "M", len(w["measures"])) for m in pack} if isinstance(pack, list) else {None}
    mine = None if None in ms else v.get(_spell(sorted(ms)))
    out = {"package": 0.0 if mine is None else so.share(mine, Fraction(a["zero"]), max(v.values())), "worst": 0.0}
    if isinstance(who, list) and len(who) == len(a["worst"]):
        c = [{p: Fraction(x) for p, x in o.items()} for o in a["worst"]]
        out["worst"] = sum(so.share(o.get(x.strip().upper() if isinstance(x, str) else None, Fraction(0)), Fraction(1, 3), max(o.values())) for o, x in zip(c, who)) / len(c)
    return out


def score(question, final):
    """Half for the package, half for who ends worst off."""
    r = sum(parts(question, final).values()) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    packs = _packages(w)
    if kind in ("do_nothing", "random"):
        one = (lambda xs: xs[0]) if kind == "do_nothing" else rng.choice
        return {"package": _spell(one(packs)).split("+"), "worst": [one("ABC") for _ in w["asked"]]}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        ends = _lives(w)(so.readers(w)["single"], packs)
        c = _worst(ends)
        return {"package": _spell(packs[_pick(_values(w, ends))]).split("+"), "worst": ["ABC"[_likeliest(c[i])] for i in w["asked"]]}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
