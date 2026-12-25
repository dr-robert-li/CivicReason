"""stability: does a proposed settlement hold against what each party and each group can secure by walking away, and which is best once that is reckoned with?

Several settlements are on the table. Each changes the four figures of `society`, at once and again in every later round, and each states what a
walk-out by a party or a pair would bring. In every round an event may follow, and then parties and pairs are asked in a fixed order: they walk
out if every member gains by the aim it has in force at that moment. A walk-out moves the figures, may bring other aims into force, and those who are
left are asked again. So a settlement that holds today can fall apart tomorrow, and the pairs that would leave are not the same from one round to the
next. Walking out takes the place of the deeds of `society.World`; the deeds are only what the record is written in.

First part: which settlement brings the polity the highest average result. A settlement is worth its average over every set of aims that fits what is
known and over the event; 0 is what the settlement brings that looks best to somebody who takes them all to hold, 1 the best there is. Second part: who
is the first to walk out of some of them (worth the chance of the answer; 0 is an even guess among the seven answers, 1 the likeliest), and, from the
middle of the dial, which side-payment makes one of them most likely to hold (0 is what the payments offered reach on average, 1 the best of them).

Solver: the asking as a recursion over (figures, who is left, place in the order), one spread of states per set of aims. Checker: `society.brute`, every history of the
event lived through by itself, the asking as a loop that starts again after a walk-out.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "stability"
# k: settlements. ask: how many of them the second part asks about. pay: side-payments offered. most: walk-outs there can be in a round.
_SIZE = {1: (4, 2, 0, 1), 2: (4, 2, 0, 1), 3: (5, 2, 0, 3), 4: (5, 2, 0, 3), 5: (5, 3, 4, 3), 6: (6, 3, 4, 3), 7: (6, 3, 5, 3), 8: (6, 3, 5, 3), 9: (5, 3, 5, 3), 10: (5, 3, 5, 3), 11: (6, 3, 5, 3)}
LEVELS = {x: dict(z, **dict(zip(("k", "ask", "pay", "most"), _SIZE[x]))) for x, z in so.DIAL.items()}
GROUPS = [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2)]
FREE = {"to": [0, 0, 0], "do": [0, 0, 0, 0]}  # no side-payment


# ---- how a settlement fares ----

def _ask(c, h, s, gone=frozenset(), i=0):
    """(figures, who has walked out, place in the order of the first to do so or None) once the asking has run its course from place i on."""
    key = (h, s, gone, i)
    if key not in c["memo"]:
        c["memo"][key] = _asking(c, h, s, gone, i)
    return c["memo"][key]


def _asking(c, h, s, gone, i):
    for i in range(i, 6):
        group, d = c["order"][i], c["out"][i]
        if d is None or gone.intersection(group):
            continue
        then = so.move(s, d)
        for p in sorted(group, key=lambda p: c["ahead"][p]):
            a = so.in_force(h[p], s)
            if c["ahead"][p]:
                gain = so.dot(a, _ask(c, h, then, gone.union(group))[0]) - so.dot(a, _ask(c, h, s, gone, i + 1)[0])
            else:
                gain = so.dot(a, then) - so.dot(a, s)
            if gain <= c["to"][p]:
                break
        else:
            gone = gone.union(group)
            return (then, gone, i) if c["most"] == 1 else _ask(c, h, then, gone)[:2] + (i,)
    return s, gone, None


def _course(w, S, H, pay=FREE, only=None):
    """How settlement S fares over H: its average result (value) and the chance of each place in the order to be the first to walk out (first; None: nobody),
    and the same two if all ended after round 1 (soon, now). only: the largest group somebody reckons with who takes the others never to walk out."""
    n, laws, event = w["z"]["rounds"], w["laws"], w["event"]
    worth = lambda s, over: -20 if over else so.dot(w["weights"], s)
    value = soon = 0
    first, now, cs = Counter(), Counter(), {}

    def rules(on):
        if on not in cs:
            out = [None if only is not None and len(g) > only else d for g, d in zip(w["order"], S["out"])]
            for i, x in enumerate(laws):
                if on >> i & 1 and x["then"][0] in ("bar", "terms") and out[x["then"][1]] is not None:
                    out[x["then"][1]] = None if x["then"][0] == "bar" else x["then"][2]
            cs[on] = {"order": w["order"], "out": out, "ahead": w["ahead"], "to": pay["to"], "most": w["most"], "memo": {}}
        return cs[on]

    for weight, h in H:
        states = {(tuple(w["start"]), 0, False, frozenset(), None): weight}
        for r in range(n):
            new = Counter()
            for (s, on, over, gone, who), k in states.items():
                if over:
                    new[s, on, over, gone, who] += k * (10 if event else 1)
                    continue
                if r:
                    for i, x in enumerate(laws):
                        if on >> i & 1 and x["then"][0] == "drift":
                            s = so.move(s, x["then"][1])
                    s = so.move(s, S["later"])
                else:
                    s = so.move(so.move(s, S["do"]), pay["do"])
                for hit, m in ((True, s[event["on"]]), (False, 10 - s[event["on"]])) if event else ((False, 1),):
                    if not m:
                        continue
                    s2, gone2, place = _ask(rules(on), h, so.move(s, event["do"]) if hit else s, gone)
                    on2 = on
                    for i, x in enumerate(laws):
                        if x["when"][0] == "left" and x["when"][1] in gone2 or x["when"][0] == "figure" and s2[x["when"][1]] >= x["when"][2]:
                            on2 |= 1 << i
                    new[s2, on2, w["tip"] and s2[3] == 10, gone2, place if who is None else who] += k * m
            states = new
            if not r:
                for (s, _, over, _, who), k in states.items():
                    soon += k * worth(s, over)
                    now[who] += k
        for (s, _, over, _, who), k in states.items():
            value += k * worth(s, over)
            first[who] += k
    mass, e = sum(k for k, _ in H), 10 if event else 1
    return {"value": Fraction(value, mass * e ** n), "first": {g: Fraction(k, mass * e ** n) for g, k in first.items()}, "soon": Fraction(soon, mass * e), "now": {g: Fraction(k, mass * e) for g, k in now.items()}}


# ---- drawing a case ----

def _some(rng, n):
    """A change to n of the four figures."""
    at = rng.sample(so.I, n)
    return [rng.choice((-3, -2, -1, 1, 2, 3)) if i in at else 0 for i in so.I]


def _settlement(rng, w, few):
    """A settlement. The terms of walking out are the least tempting of several, judged by what is known; otherwise hardly any would hold. For most settlements those
    of the pairs are the most tempting of a few instead, so that the pairs matter as much as the parties alone."""
    S = {"do": _some(rng, rng.choice((3, 4))), "later": _some(rng, 2) if w["z"]["rounds"] > 1 else [0] * 4}
    path, tries = [so.move(w["start"], S["do"])], rng.choice((1, 2, 4, 8))
    for _ in range(1, w["z"]["rounds"]):
        path.append(so.move(path[-1], S["later"]))  # the figures of each round if nobody walks out and nothing happens
    lure = rng.random() < 0.6
    wish = lambda g, d: sum(k * all(so.dot(a, so.move(s, d)) > so.dot(a, s) for a in (so.in_force(h[p], s) for p in g)) for k, h in few for s in path)
    S["out"] = []
    for i, g in enumerate(w["order"]):
        tempt = lure and len(g) > 1 and i > 0  # whoever is asked first would be the first to walk out too often
        S["out"].append((max if tempt else min)([_some(rng, 2 + (rng.random() < 0.3)) for _ in range(3 if tempt else tries if i else max(4, tries))], key=lambda d: wish(g, d)))
    return S


def _laws(rng, w):
    out = []
    for kind in rng.sample(["drift", "bar", "terms"], 3)[:w["z"]["laws"]]:
        when = ["left", rng.randrange(3)] if rng.random() < 0.5 else ["figure", rng.randrange(4), rng.randint(6, 8)]
        g = rng.randrange(6)
        if kind != "drift" and when[0] == "left" and when[1] in w["order"][g]:
            when = ["left", next(p for p in range(3) if p not in w["order"][g])]  # a rule about a group that is gone already would be empty
        out.append({"when": when, "then": ["drift", _some(rng, 2)] if kind == "drift" else ["bar", g] if kind == "bar" else ["terms", g, _some(rng, 3)]})
    return out


def _payment(rng, kind):
    if kind == "public":
        return {"to": [0, 0, 0], "do": _some(rng, 2)}
    to = [0, 0, 0]
    for p in rng.sample(range(3), 1 if kind == "one" else 2):
        to[p] = rng.randint(3, 6) if kind == "one" else rng.randint(1, 3)
    return {"to": to, "do": [0] * 4}


def _likeliest(first):
    return max(first, key=lambda g: (first[g], g is None, -(g or 0)))


def _pick(rng, w, pool, k, n):
    """k of the settlements, and which n of them to ask about, between which the choice matters and is not to be had by a short way: taking them all to hold, and, from point 5 on, taking the
    parties for what they seem, looking at the first round only, leaving out the pairs, the rules or the foresight. None if there are none."""
    hard, pairs = w["x"] >= 5, [(a, b) for a in pool for b in pool if b["value"] - a["value"] >= 3 and b["calm"] < a["calm"]]
    for _ in range(400 if pairs else 0):
        a, b = rng.choice(pairs)  # the one that looks best if all hold, and the one that is best
        rest = [t for t in pool if t is not a and t is not b and t["calm"] < a["calm"] and t["value"] <= b["value"]]
        if len(rest) < k - 2:
            continue
        T = [a, b] + rng.sample(rest, k - 2)
        rng.shuffle(T)
        V, zero, one = [t["value"] for t in T], a["value"], b["value"]
        way = [float(so.share(v, zero, one)) for v in V]
        if hard and (sum(way) > 0.35 * k or max(t["stir"] for t in T) < 1 or any(way[max(range(k), key=lambda i: T[i]["short"][r][0])] > T[0]["short"][r][1] for r in range(len(T[0]["short"])))):
            continue
        asked = _asked(rng, w, T, n)
        if asked:
            return T, asked
    return None


def _asked(rng, w, T, n):
    """n of the settlements where what is known goes some way to settle who walks out first, with as many different answers as can be had, and such that the
    short ways of reading the parties and a look at the first round alone mostly miss them. None if there are none. One answer is drawn beforehand and wanted
    among them, so that over many cases no answer is a safe guess."""
    ok = [i for i, t in enumerate(T) if max(t["first"].values()) >= (Fraction(1, 2) if w["x"] < 9 else Fraction(2, 5))]
    ways = [([t["seem"][r] for t in T], 0.5) for r in range(len(T[0]["seem"]))] + [([_likeliest(t["now"]) for t in T], 0.7)] * (w["z"]["rounds"] > 1)
    earn = [[so.share(t["first"].get(says[i], Fraction(0)), Fraction(1, 7), max(t["first"].values())) for i, t in enumerate(T)] for says, _ in ways]
    sets = [c for c in combinations(ok, n) if all(sum(e[i] for i in c) <= most * n for e, (_, most) in zip(earn, ways))]
    says, wanted = [_likeliest(t["first"]) for t in T], rng.choice([None, None, *range(6)])
    mark = lambda c: (wanted in [says[i] for i in c], len({says[i] for i in c}))
    return list(rng.choice([c for c in sets if mark(c) == max(map(mark, sets))])) if sets else None


def _repair(rng, w, H, T, short):
    """{"of": a settlement that is likely to fall apart, "pay": payments one of which helps clearly more than they do on average}, or None."""
    for i in rng.sample(range(len(T)), len(T)):
        if T[i]["first"].get(None, 0) > Fraction(1, 2):
            continue
        for _ in range(3):
            kinds = ["one", "one", "two", "public", "one", "public"][:w["pay"]]
            pays = [_payment(rng, kind) for kind in rng.sample(kinds, len(kinds))]
            holds = [_course(w, T[i]["S"], H, q)["first"].get(None, Fraction(0)) for q in pays]
            zero, one = sum(holds) / len(holds), max(holds)
            if one - zero < Fraction(1, 5):
                continue
            seem = [[_course(w, T[i]["S"], r, q)["first"].get(None, Fraction(0)) for q in pays] for r in short]
            if all(so.share(holds[x.index(max(x))], zero, one) <= 0.6 for x in seem):
                return {"of": i, "pay": pays}
    return None


def _facts(w, S, H, few, short):
    """What is needed to choose among settlements: how S fares, and what somebody would take it to be worth who goes a short way (with how far that way may get)."""
    seem = [_course(w, S, r) for r in short]
    t = dict(_course(w, S, H), S=S, calm=_course(w, S, H[:1], only=0)["value"], seem=[_likeliest(y["first"]) for y in seem], short=[(y["value"], 0.6) for y in seem])
    if w["x"] >= 5:
        bare = _course(dict(w, laws=[], ahead=[False] * 3), S, few)["value"] if w["laws"] else 0
        t["short"] += [(t["soon"], 0.6), (_course(w, S, few, only=1)["value"], 0.6)] + [(bare, 0.8)] * (len(w["laws"]) > 1)
        t["stir"] = abs(_course(w, S, few)["value"] - bare) if w["laws"] else 1  # what the rules and the foresight change
    return t


def draw(rng, level, arch):
    w, z = so.people(rng, arch, level), LEVELS[level]
    H = so.known(w)
    if H is None:
        return None
    w.update(most=z["most"], pay=z["pay"], weights=[1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1])
    few, short = sorted(H, key=lambda y: -y[0])[:12], list(so.readers(w).values())
    for _ in range(6):
        v = so.moves(rng, w, 1, 0)
        w.update(event=v["event"], ahead=v["ahead"], tip=v["tip"], start=[rng.randint(3, 7) for _ in so.I], order=[list(g) for g in rng.sample(GROUPS, 6)])
        w["laws"] = _laws(rng, w)
        pool = [_settlement(rng, w, few) for _ in range(6 * z["k"])]
        for G in (few, H) if len(H) > 20 else (H,):  # the likeliest sets of aims alone settle most cases at a fraction of the work
            got = _pick(rng, w, [_facts(w, S, G, few, short) for S in pool], z["k"], z["ask"])
            if not got:
                break
        if not got:
            continue
        T, asked = got
        w["repair"] = _repair(rng, w, H, T, short) if z["pay"] else None
        if z["pay"] and not w["repair"]:
            continue
        w.update(settlements=[t["S"] for t in T], asked=asked, names=[f"{w['levers'][l]}, {so.FORCE[f]}" for l, f in rng.sample([(l, f) for l in range(8) for f in range(4)], z["k"])])
        return w
    return None


# ---- solver and checker ----

def solve(w):
    """What each settlement brings, what it brings if all hold, who walks out first with what chance, and how likely each payment makes one hold."""
    H = so.known(w)
    all_ = [_course(w, S, H) for S in w["settlements"]]
    r = w["repair"]
    return {"value": [str(t["value"]) for t in all_], "calm": [str(_course(w, S, H[:1], only=0)["value"]) for S in w["settlements"]],
            "first": [{_code(g): str(c) for g, c in sorted(all_[i]["first"].items(), key=str)} for i in w["asked"]],
            "holds": [str(_course(w, w["settlements"][r["of"]], H, q)["first"].get(None, Fraction(0))) for q in r["pay"]] if r else []}


def check(w):
    """The same from the wording: every history of the event is lived through by itself, for every set of aims. The answer printed is read off these figures, so it is a best one if they agree."""
    H, n = so.brute(w), w["z"]["rounds"]
    mass = sum(k for k, _ in H)
    add = lambda now, d: tuple(min(10, max(0, x + y)) for x, y in zip(now, d))
    worth = lambda aim, now: sum(x * y for x, y in zip(aim, now))
    memo = {}

    def asking(minds, terms, bonus, now, inside, place):
        """[(place, figures after)] of the walk-outs that follow, the asking standing at `place` of the order."""
        key = (minds, terms, bonus, now, inside, place)
        if key in memo:
            return memo[key]
        walks, at = [], place
        while at < 6:
            members, change = w["order"][at], terms[at]
            if change is not None and all(p in inside for p in members):
                after, left = add(now, change), tuple(p for p in inside if p not in members)
                wants = []
                for p in members:
                    own, agenda, (f, least) = minds[p]
                    aim = agenda if now[f] >= least else own
                    out_, in_ = after, now
                    if w["ahead"][p]:
                        more, rest = asking(minds, terms, bonus, after, left, 0), asking(minds, terms, bonus, now, inside, at + 1)
                        out_, in_ = more[-1][1] if more else after, rest[-1][1] if rest else now
                    wants.append(worth(aim, out_) > worth(aim, in_) + bonus[p])
                if all(wants):
                    walks.append((at, after))
                    if w["most"] == 1:
                        break
                    now, inside, at = after, left, 0
                    continue
            at += 1
        memo[key] = walks
        return walks

    def live(S, minds, bonus, gift, hits, nobody):
        """(chance, result, place of the first walk-out) of one history: whether the event happens in each round."""
        now, inside, force, chance, first = add(add(w["start"], S["do"]), gift), (0, 1, 2), set(), Fraction(1), "nobody"
        for r, hit in enumerate(hits):
            if r:
                for i in sorted(force):
                    if w["laws"][i]["then"][0] == "drift":
                        now = add(now, w["laws"][i]["then"][1])
                now = add(now, S["later"])
            if w["event"]:
                c = Fraction(now[w["event"]["on"]], 10)
                chance *= c if hit else 1 - c
                if not chance:
                    return chance, 0, first
                if hit:
                    now = add(now, w["event"]["do"])
            if not nobody:
                terms = [tuple(d) for d in S["out"]]
                for i in force:
                    then = w["laws"][i]["then"]
                    if then[0] == "bar":
                        terms[then[1]] = None
                for i in force:
                    then = w["laws"][i]["then"]
                    if then[0] == "terms" and terms[then[1]] is not None:
                        terms[then[1]] = tuple(then[2])
                for at, after in asking(minds, tuple(terms), bonus, now, inside, 0):
                    first = f"W{at + 1}" if first == "nobody" else first
                    now, inside = after, tuple(p for p in inside if p not in w["order"][at])
            for i, law in enumerate(w["laws"]):
                if (law["when"][0] == "left" and law["when"][1] not in inside) or (law["when"][0] == "figure" and now[law["when"][1]] >= law["when"][2]):
                    force.add(i)
            if w["tip"] and now[3] == 10:  # what is left of the history is then the same whether the event happens or not: counted once
                return (chance if not any(hits[r + 1:]) else Fraction(0)), -20, first
        return chance, worth(w["weights"], now), first

    def fares(S, bonus=(0, 0, 0), gift=(0, 0, 0, 0), nobody=False):
        value, first = Fraction(0), {}
        for k, minds in H[:1] if nobody else H:
            for hits in product((True, False), repeat=n) if w["event"] else [(False,) * n]:
                chance, result, who = live(S, minds, bonus, gift, hits, nobody)
                if chance:
                    value += Fraction(1 if nobody else k, 1 if nobody else mass) * chance * result
                    first[who] = first.get(who, 0) + Fraction(k, mass) * chance
        return value, first

    every = [fares(S) for S in w["settlements"]]
    r = w["repair"]
    return {"value": [str(v) for v, _ in every], "calm": [str(fares(S, nobody=True)[0]) for S in w["settlements"]],
            "first": [{g: str(c) for g, c in every[i][1].items()} for i in w["asked"]],
            "holds": [str(fares(w["settlements"][r["of"]], tuple(q["to"]), tuple(q["do"]))[1].get("nobody", 0)) for q in r["pay"]] if r else []}


# ---- the words ----

def _code(g):
    return "nobody" if g is None else f"W{g + 1}"


def _signed(x):
    return f"{'+' if x > 0 else '−' if x else ''}{abs(x)}"


def _law(w, x):
    P, when, (kind, *arg) = so.names(w), x["when"], x["then"]
    first = f"Once {P[when[1]]} has walked out, alone or with another," if when[0] == "left" else f"Once {so.FIGURES[when[1]]} stands at {when[2]} or more at the end of a round,"
    return f"- {first} " + {"drift": lambda: f"every round begins, before anything else, with this change: {so.change(arg[0])}.", "bar": lambda: f"W{arg[0] + 1} can no longer walk out of any settlement.",
                            "terms": lambda: f"a walk-out by W{arg[0] + 1} brings, whatever the settlement, instead of what is listed: {so.change(arg[1])}."}[kind]()


def render(w):
    P, z, n = so.names(w), w["z"], w["z"]["rounds"]
    ahead = [P[p] for p in range(3) if w["ahead"][p]]
    who = lambda g: P[g[0]] + " alone" if len(g) == 1 else f"{P[g[0]]} and {P[g[1]]} together"
    out = so.tell(w, w["start"]) + ["", f"The decision. {w['polity']} puts one of the settlements below into force. From then on the parties do none of the deeds above: each stays in the settlement or walks out of it, alone or together with one other. "
                                    + ("There is 1 round. It goes as follows," if n == 1 else f"There are {n} rounds. Each goes as follows,") + " every step starting from the figures the step before has left."]
    steps = ["The settlement brings its change." if n == 1 else 'The settlement brings its change: in round 1 the one listed under "at once", in every later round the one listed under "later", whoever has walked out by then.']
    if w["event"]:
        steps.append(f"It may happen that {w['event']['name']}. The chance is 10 percent times the figure for {so.FIGURES[w['event']['on']]} at that moment. If it happens: {so.change(w['event']['do'])}.")
    steps.append("Those still in the settlement are asked whether they walk out, in this order: " + "; ".join(f"W{i + 1} {who(g)}" for i, g in enumerate(w["order"])) + ". "
                 + ("The first of these that wants to walk out does so, its change is made, and the asking is over: there is at most one walk-out." if w["most"] == 1 else
                    "As soon as one of these walks out, its change is made and the asking starts again from W1, under the new figures, with those who are left. It is over once it has gone through to W6 without a walk-out. "
                    "Whoever has walked out stays out for good, and a pair is passed over if one of its two is out."))
    out += [f"{i + 1}. {x}" for i, x in enumerate(steps)]
    out += ["", "Who walks out. A party alone walks out if it gains by it; a pair walks out if both of its parties gain by it. A party gains if the value of its aim is higher under the figures right after the walk-out "
            "than under the figures as they stand when it is asked (equal is not enough)." + ("" if z["hide"] < 2 else " Both are valued by the aim in force when it is asked.")]
    if ahead:
        one = len(ahead) == 1
        out.append(f"{' and '.join(ahead)} {'has' if one else 'have'} learned to look ahead and {'knows' if one else 'know'} what the others want and how they decide. When {'it' if one else 'one of them'} is asked, alone or in a pair, it compares the figures at the end of this round's asking: "
                   "as they will be if this walk-out takes place, and as they will be if it does not and the asking goes on with the next in the order. It gains if the value of its aim (the one in force when it is asked) is higher under the first. The others decide as said before.")
    if w["tip"]:
        out.append("If unrest stands at 10 at the end of a round, public order breaks down: nothing more is done, and the result is −20 whatever the other figures are. This is not a walk-out.")
    if w["laws"]:
        out += ["", "Rules that come into force through what is done. Each is out of force at the start; once its condition is met it is in force from the next round on, for good."] + [_law(w, x) for x in w["laws"]]
    out += ["", "Settlements, and what a walk-out from each by W1 to W6 brings: four changes, in the order public trust, jobs, the treasury, unrest."]
    out += [f"- S{i + 1} ({w['names'][i]}): " + (so.change(S["do"]) if n == 1 else f"at once {so.change(S['do'])}; later {so.change(S['later'])}") + ". Walk-out: " + ", ".join(f"W{j + 1} ({', '.join(map(_signed, d))})" for j, d in enumerate(S["out"])) + "." for i, S in enumerate(w["settlements"])]
    return "\n".join(out + ["", f"The result is counted once, {'at the end' if n == 1 else 'after the last round'}: {so.total(w['weights'])}, in {w['unit']}."])


def _pay_text(w, q):
    P = so.names(w)
    return f"a public one: right after the settlement's change of round 1 the figures change once more: {so.change(q['do'])}" if any(q["do"]) else "to " + " and to ".join(f"{P[p]}, worth {x}" for p, x in enumerate(q["to"]) if x)


def questions(w, ans):
    asked, r, ev = w["asked"], w["repair"], w["event"]
    listed = lambda x: x[0] if len(x) == 1 else ", ".join(x[:-1]) + " and " + x[-1]
    best = lambda x: max(range(len(x)), key=lambda i: Fraction(x[i]))
    q = ["Question. (1) Which settlement brings the highest " + ("average result, the event being as likely in each round as stated" if ev else "result") + ", reckoning with who walks out?" + so.averaged(w) + " Credit grows with what a settlement brings, so a good one that is not the best earns part.",
         f"(2) For {listed([f'S{i + 1}' for i in asked])}, each taken by itself: who would be the first to walk out" + (" in the whole course of the rounds" if w["z"]["rounds"] > 1 else "") + ", W1 to W6, or nobody" + ("" if w["z"]["hide"] == 0 and not ev else " (nobody: no walk-out at all)? Name the likeliest answer")
         + ("?" if w["z"]["hide"] == 0 and not ev else ".")]
    if r:
        q.append(f"Then suppose that S{r['of'] + 1} is put into force together with one of these side-payments, known to all. Which makes it most likely that nobody walks out in any round? A payment worth a number to a party changes no figure and is lost by walking out: throughout, that party gains by a walk-out only if the "
                 "value of its aim is higher by more than that number.")
        q += [f"- P{i + 1}: {_pay_text(w, x)}" for i, x in enumerate(r["pay"])]
    q.append("The two parts count the same" + (", and so do the questions within (2)" if len(asked) + bool(r) > 1 else "") + ". End with a last line in exactly this form: FINAL: {\"settlement\": \"S<number>\", \"first\": {" + ", ".join(f'"S{i + 1}": "<W<number> or nobody>"' for i in asked) + "}" + (', "payment": "P<number>"' if r else "") + "}")
    top = lambda first: max(first, key=lambda g: Fraction(first[g]))
    final = {"settlement": f"S{best(ans['value']) + 1}", "first": {f"S{i + 1}": top(c) for i, c in zip(asked, ans["first"])}, **({"payment": f"P{best(ans['holds']) + 1}"} if r else {})}
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(final), "w": w}]


# ---- scoring ----

def parts(question, final):
    """{part: 0 to 1}."""
    w, a, out = question["w"], question["answer"], {}
    V, calm = [Fraction(x) for x in a["value"]], [Fraction(x) for x in a["calm"]]
    i = so.number(so.named(final, "settlement"), "S", len(V))
    out["settlement"] = 0.0 if i is None else so.share(V[i], V[calm.index(max(calm))], max(V))
    first = so.named(final, "first")
    first = {str(k).strip().upper(): v.strip().upper() for k, v in first.items() if isinstance(v, str)} if isinstance(first, dict) else {}
    for i, c in zip(w["asked"], a["first"]):
        out[f"first S{i + 1}"] = so.share(Fraction({g.upper(): y for g, y in c.items()}.get(first.get(f"S{i + 1}"), 0)), Fraction(1, 7), max(map(Fraction, c.values())))
    if w["repair"]:
        holds = [Fraction(x) for x in a["holds"]]
        i = so.number(so.named(final, "payment"), "P", len(holds))
        out["payment"] = 0.0 if i is None else so.share(holds[i], sum(holds) / len(holds), max(holds))
    return out


def score(question, final):
    """Half for the settlement, half for who walks out and the payment."""
    p = parts(question, final)
    rest = [v for k, v in p.items() if k != "settlement"]
    r = (p["settlement"] + sum(rest) / len(rest)) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    n, r = len(w["settlements"]), w["repair"]
    if kind == "do_nothing":
        return {"settlement": "S1", "first": {f"S{i + 1}": "nobody" for i in w["asked"]}, "payment": "P1"}
    if kind == "random":
        return {"settlement": f"S{rng.randint(1, n)}", "first": {f"S{i + 1}": rng.choice(["nobody"] + [f"W{g}" for g in range(1, 7)]) for i in w["asked"]}, "payment": f"P{rng.randint(1, max(1, w['pay']))}"}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        H = so.readers(w)["single"]
        V = [_course(w, S, H) for S in w["settlements"]]
        holds = [_course(w, w["settlements"][r["of"]], H, x)["first"].get(None, Fraction(0)) for x in r["pay"]]
        return {"settlement": f"S{max(range(n), key=lambda i: V[i]['value']) + 1}", "first": {f"S{i + 1}": _code(_likeliest(V[i]["first"])) for i in w["asked"]}, "payment": f"P{holds.index(max(holds)) + 1}"}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
