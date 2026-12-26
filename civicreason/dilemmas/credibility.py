"""credibility: an agreement that nothing binds the parties to: who will keep it, and which device makes it hold?

For every measure on offer each party has promised one of the deeds the measure opens to it. A promise is made to please and says nothing about
what the party wants: it acts on its aim (`society`), promise or not, unless a device binds it. The devices: an open session (agendas cannot come into force), a
bond on one party, another order in which the parties react, one party's deed handed to an independent body, or none. Each has a cost.

(1) Which plan, one device for all rounds and a measure for every round, brings the highest average result? A plan is worth what it brings on
average over every set of aims that fits what is known; 0 is the best plan of somebody who takes every promise at its word (and so pays for no
device), 1 the best plan there is. (2) In some first rounds described, which parties do what they promised? The verdicts are worth their chances
added up; 0 is an even guess on every one, 1 the likelier verdict on every one, so a wrong verdict undoes a right one.

Solver: `Bound`, the world of `society` with a device in it, and the tree of plans of `robust`. Checker: `society.brute`, `society.again` where there
is no device and `_round`, written from the wording, where there is one; every history of measures and events is lived through by itself.
"""
import json
import sys
from fractions import Fraction

from civicreason.dilemmas import engine, robust
from civicreason.dilemmas import society as so

NAME = "credibility"
# devices: on offer, "none" among them. ask: situations in the second part, three verdicts each. most: sets of aims a case may leave open.
# Every device is worked out for each of them and over all rounds, so where the records are hardest to read all three are fewer.
LEVELS = {x: dict(z, devices=n, ask=3 if 4 < x < 9 else 2, most=100 if x < 9 else 40) for (x, z), n in zip(so.LEAN.items(), (3, 3, 4, 4, 5, 5, 5, 5, 3, 3, 3))}
COST = {"bond": (1, 1), "body": (2, 4), "order": (1, 1), "session": (1, 2)}
NONE = {"kind": "none", "cost": 0}


class Bound(so.World):
    """The world under one device."""

    def __init__(self, w, dev):
        super().__init__(w)
        self.kind, self.on, self.size, self.order = dev["kind"], dev.get("party"), dev.get("size", 0), tuple(dev.get("order", so.I[:3]))
        self.offers = [tuple(zip(o, word)) for o, word in zip(self.opens, w["promises"])]  # by measure and party: the open deeds and the one promised
        self.opens = range(len(self.offers))  # so `step` hands on the number of the measure, as `opens`

    def react(self, h, s, on, opens, p=0):
        if self.kind != "order":
            return self._turn(h, s, on, opens, 0)
        end, deeds = self._turn(tuple(h[q] for q in self.order), s, on, opens, 0)
        return end, tuple(deeds[self.order.index(q)] for q in range(3))

    def _turn(self, h, s, on, opens, i):
        """(figures, deeds) once those from place i of the order on have reacted. h: the minds in that order."""
        if i == 3:
            return s, ()
        key = (s, on, opens, h[i:])
        got = self._memo.get(key)
        if got is None:
            got = self._memo[key] = self._pick(h, s, on, opens, i)
        return got

    def _pick(self, h, s, on, opens, i):
        p = self.order[i]
        open_, word = self.offers[opens][p]
        for bit, q, d in self.shut:
            if on & bit and q == p:
                open_ = tuple(x for x in open_ if x != d)
        if not open_:
            end, rest = self._turn(h, s, on, opens, i + 1)
            return end, (None,) + rest
        held = p == self.on and word in open_  # a promise of a closed deed lapses
        if held and self.kind == "body":
            open_ = (word,)
        a = h[i][0] if self.kind == "session" else so.in_force(h[i], s)
        loss, e = self.size if held and self.kind == "bond" else 0, self.effects[p]
        if self.v["ahead"][p] or loss:
            top = None
            for d in open_:
                mid = so.move(s, e[d])
                end = self._turn(h, mid, on, opens, i + 1)
                x = so.dot(a, end[0] if self.v["ahead"][p] else mid) - (loss if d != word else 0)
                if top is None or x > top[0]:
                    top = (x, d, end)
            return top[2][0], (top[1],) + top[2][1]
        if (p, open_) not in self._ids:
            self._ids[p, open_] = tuple(e[d] for d in open_)
        d = open_[so.best_deed(self._ids[p, open_], s, a)]
        end, rest = self._turn(h, so.move(s, e[d]), on, opens, i + 1)
        return end, (d,) + rest


def _worlds(w):
    return [Bound(w, d) for d in w["devices"]]


def _best(w, H, Ws, **how):
    """(value, place of the device, measures) of the best plan, the cost of the device taken off."""
    return max(((v - d["cost"], i, plan) for i, (d, W) in enumerate(zip(w["devices"], Ws)) for v, plan in [robust._worth(w, H, "average", W=W, **how)]), key=lambda y: y[0])


def _value(w, H, W, i, plan):
    return robust._worth(w, H, "average", robust._tuple(plan), W=W)[0] - w["devices"][i]["cost"]


def _near(w, H, Ws):
    """What somebody gets who picks the device and every measure for the round at hand alone."""
    i = _best(dict(w, z={**w["z"], "rounds": 1}), H, Ws)[1]
    return robust._worth(w, H, "average", None, 1, Ws[i])[0] - w["devices"][i]["cost"]


def _sure(w, promised):
    """The measures of somebody who takes every promise at its word (or, promised False, reckons with no reactions). What the parties want does not come into it."""
    v = dict(w, measures=[dict(q, opens=[[d] if promised else [] for d in word]) for q, word in zip(w["measures"], w["promises"])])
    return robust._worth(v, [(1, (((0,) * 4, (0,) * 4, (0, 0)),) * 3)], "average")[1]


def _devices(rng, w, n, plain):
    """No device and n - 1 others, of as many kinds as there are; dearer ones where none is to be worth its cost."""
    kinds = ["bond", "body", "order"] + ["session"] * (w["z"]["hide"] > 1)
    out, line = [NONE], rng.sample(kinds, len(kinds)) + rng.choices(["bond", "body", "order"], k=20)
    for kind in line:
        d = {"kind": kind, "cost": rng.randint(*COST[kind]) + (rng.randint(1, 3) if plain else 0)}
        if kind in ("bond", "body"):
            d["party"] = rng.randrange(3)
        if kind == "bond":
            d["size"] = rng.randint(3, 6)
        if kind == "order":
            d["order"] = rng.choice([[0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]])
        if len(out) < n and all((d["kind"], d.get("party"), d.get("order")) != (e["kind"], e.get("party"), e.get("order")) for e in out):
            out.append(d)
    return out


def draw(rng, level, arch):
    w = so.people(rng, arch, level, dial=so.LEAN)
    H, row = so.known(w), LEVELS[level]
    if H is None or len(H) > row["most"]:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    short, plain = so.readers(w), arch["lot"] < 0.12  # plain: a case in which no device is worth its cost
    for _ in range(12):
        w.update(so.moves(rng, w), start=[rng.randint(2, 8) for _ in so.I])
        good = lambda p, d: -so.dot(w["weights"], w["effects"][p][d])
        w["promises"] = [[rng.choice(sorted(o, key=lambda d: good(p, d))[:2]) for p, o in enumerate(q["opens"])] for q in w["measures"]]  # made to please
        w["devices"] = _devices(rng, w, row["devices"], plain)
        Ws = _worlds(w)
        w["cases"] = _cases(rng, w, H, short, Ws, row["ask"])
        if w["cases"] and _fine(w, H, short, Ws, plain):
            return w
    return None


def _fine(w, H, short, Ws, plain):
    """Whether the choice matters and short ways fail: taking the promises at their word (which is zero), reckoning with no reactions, taking the parties for what
    they seem, leaving the devices aside, looking one round ahead. Tried first on the few likeliest sets of aims, which settles most cases."""
    word, ways = _sure(w, True), None
    many, stages = sorted(H, key=lambda y: -y[0]), [(H, 0)]
    if len(H) > 30:
        stages.insert(0, (many[:16], 0.1))
    if len(H) > 6:
        stages.insert(0, (many[:4], 0.15))
    for G, slack in stages:
        zero = _value(w, G, Ws[0], 0, word)
        one, i, plan = _best(w, G, Ws)
        far = lambda x: so.share(x, zero, one)
        if one - zero < 3 - 5 * slack:
            return False
        ways = ways or [(0, _sure(w, False))] + [_best(w, r, Ws)[1:] for r in short.values()]
        if any(far(_value(w, G, Ws[j], j, p)) > 0.6 + slack for j, p in ways):
            return False
        bare = far(robust._worth(w, G, "average", W=Ws[0])[0])
        if (bare < 1 - slack) if plain else (bare > 0.8 + slack):
            return False
        if w["z"]["rounds"] > 1 and far(_near(w, G, Ws)) > 0.9 + slack / 2:
            return False
    w["best"] = [i, plan, word]
    return True


def _keeps(w, H, W, m, hit):
    """The chance, for each party, that it does what it promised if m is the first measure."""
    deeds = [(n, W.step(h, so.start(w["start"]), m, hit)[1]) for n, h in H]
    return [so.mean(deeds, lambda d: d[p] == w["promises"][m][p]) for p in range(3)]


def _worth_of(chances, says):
    """How far verdicts (True: keeps) get from an even guess on each to the likelier one on each."""
    right = sum(c if s else 1 - c for c, s in zip(chances, says) if s is not None) + Fraction(sum(s is None for s in says), 2)
    return so.share(right, Fraction(len(chances), 2), sum(max(c, 1 - c) for c in chances))


def _cases(rng, w, H, short, Ws, n):
    """n first rounds to judge, under different devices: verdicts of both kinds, none a toss-up, and short ways of reading the parties or leaving out the device not enough."""
    pool = {}
    for i, d in enumerate(w["devices"]):
        if d["kind"] == "body":
            continue  # who is replaced by the body keeps its promise by definition
        for m in range(len(w["measures"])):
            likely = Ws[i].chance(so.start(w["start"]), m)  # tenths; the event is not said to happen, or not to happen, where it cannot be so
            for hit in [False] * (likely < 10) + [True] * (likely > 0):
                c = _keeps(w, H, Ws[i], m, hit)
                if all(max(x, 1 - x) >= Fraction(11, 20) for x in c):
                    pool.setdefault(i, []).append({"device": i, "measure": m, "hit": hit, "c": c})
    if len(pool) < n:
        return None
    says = lambda G, qs, bare=False: [x > Fraction(1, 2) for q in qs for x in _keeps(w, G, Ws[0 if bare else q["device"]], q["measure"], q["hit"])]
    for _ in range(40):
        qs = [rng.choice(pool[i]) for i in rng.sample(sorted(pool), n)]
        c = [x for q in qs for x in q["c"]]
        if not n <= sum(x > Fraction(1, 2) for x in c) <= 2 * n or len({q["measure"] for q in qs}) == 1:
            continue
        if short and (not any(0 < x < 1 for x in c) or any(_worth_of(c, says(r, qs)) > 0.5 for r in short.values()) or _worth_of(c, says(H, qs, True)) > 0.8):
            continue
        return [{k: q[k] for k in ("device", "measure", "hit")} for q in qs]
    return None


def _words(c):
    return ["keeps" if x > Fraction(1, 2) else "breaks" for x in c]


def solve(w):
    H, Ws = so.known(w), _worlds(w)
    return {"plan": [str(_best(w, H, Ws)[0]), str(_value(w, H, Ws[0], 0, w["best"][2]))],
            "keep": [_words(_keeps(w, H, Ws[q["device"]], q["measure"], q["hit"])) for q in w["cases"]]}


def _round(w, dev, h, st, m, hit, seen):
    """The checker's round under a device, from the wording: (figures, rules in force, ended) -> the same, with the deeds. seen: what it has worked out under this device."""
    figs, laws, over = st
    if over:
        return st, (None,) * 3
    add = lambda now, d: tuple(min(10, max(0, x + y)) for x, y in zip(now, d))
    brings, shut = w["measures"][m]["do"], set()
    for i, law in enumerate(w["laws"]):
        if i in laws:
            what, *arg = law["then"]
            if what == "drift":
                figs = add(figs, arg[0])
            elif what == "shut":
                shut.add(tuple(arg))
            elif arg[0] == m:
                brings = arg[1]
    figs = add(figs, brings)
    if hit:
        figs = add(figs, w["event"]["do"])
    line = dev["order"] if dev["kind"] == "order" else [0, 1, 2]

    def rest(now, left):
        """{party: deed} and the figures after those still to come."""
        if not left:
            return {}, now
        key = (now, m, len(left), frozenset(shut), tuple(h[p] for p in left))
        if key in seen:
            return seen[key]
        p, word = left[0], w["promises"][m][left[0]]
        can = [d for d in w["measures"][m]["opens"][p] if (p, d) not in shut]
        if dev.get("party") == p and dev["kind"] == "body" and word in can:
            can = [word]
        aim = h[p][1] if dev["kind"] != "session" and now[h[p][2][0]] >= h[p][2][1] else h[p][0]
        ends = []
        for d in can:
            mid = add(now, w["effects"][p][d])
            look = rest(mid, left[1:])[1] if w["ahead"][p] else mid
            fined = dev["kind"] == "bond" and dev["party"] == p and word in can and d != word
            ends.append(sum(a * f for a, f in zip(aim, look)) - (dev["size"] if fined else 0))
        d = can[ends.index(max(ends))] if can else None
        deeds, end = rest(add(now, w["effects"][p][d]) if can else now, left[1:])
        seen[key] = {**deeds, p: d}, end
        return seen[key]

    deeds, figs = rest(figs, line)
    for i, law in enumerate(w["laws"]):
        what, a, *b = law["when"]
        if {"measure": a == m, "figure": what == "figure" and figs[a] >= b[0], "deed": what == "deed" and deeds[a] == b[0]}[what]:
            laws = laws | {i}
    return (figs, laws, w["tip"] and figs[3] == 10), tuple(deeds[p] for p in range(3))


def check(w):
    """The same from the wording: under every device every history of measures and events is lived through by itself for every set of aims."""
    H, n, k = so.brute(w), w["z"]["rounds"], range(len(w["measures"]))
    mass, hits = sum(x for x, _ in H), (True, False) if w["event"] else (False,)
    begin = (tuple(w["start"]), frozenset(), False)
    calm = so.World(w)

    def tenth(st, m, hit):
        if not w["event"] or st[2]:
            return Fraction(1, len(hits))
        c = Fraction(calm.chance((st[0], sum(1 << i for i in st[1]), False), m), 10)
        return c if hit else 1 - c

    def value(goes, plan, row, left):
        """The average result from here on; plan None: of the best plan. row: [(chance, minds, state)], the chances of the events so far counted in."""
        if not left:
            return sum(o * (-20 if st[2] else sum(a * b for a, b in zip(w["weights"], st[0]))) for o, _, st in row)
        marks = []
        for m in k if plan is None else [plan if left == 1 else plan[0]]:
            ends = [value(goes, None if plan is None or left == 1 else plan[1 + i], [(o * c, h, goes(h, st, m, hit)[0]) for o, h, st in row if (c := tenth(st, m, hit))], left - 1) for i, hit in enumerate(hits)]
            marks.append(sum(ends))
        return max(marks)

    def under(dev):
        seen = {}
        return (lambda h, st, m, hit: so.again(w, w, h, st, m, hit)) if dev["kind"] == "none" else (lambda h, st, m, hit: _round(w, dev, h, st, m, hit, seen))

    rounds, row = [under(d) for d in w["devices"]], [(Fraction(x, mass), h, begin) for x, h in H]
    (i, plan, word), tup = w["best"], robust._tuple
    one = max(value(r, None, row, n) - d["cost"] for r, d in zip(rounds, w["devices"]))
    if value(rounds[i], tup(plan), row, n) - w["devices"][i]["cost"] != one:
        return None
    keep = []
    for q in w["cases"]:
        did = [(x, rounds[q["device"]](h, begin, q["measure"], q["hit"])[1]) for x, h in H]
        keep.append(["keeps" if 2 * sum(x for x, d in did if d[p] == w["promises"][q["measure"]][p]) > mass else "breaks" for p in range(3)])
    return {"plan": [str(one), str(value(rounds[0], tup(word), row, n))], "keep": keep}


def _device(w, d):
    P, m = so.names(w), "the measure taken"
    who = P[d["party"]] if "party" in d else ""
    return {"none": lambda: "no device",
            "session": lambda: "an open session: no agenda can come into force. Every party acts on its everyday aim throughout, whatever the figures are",
            "bond": lambda: f"a bond of {d['size']} on {who}: when {who} compares its open deeds, {d['size']} is taken off the value of its aim for every deed but the one it promised for {m}. The four figures stay as they are",
            "order": lambda: "another order: the parties react in the order " + ", then ".join(P[p] for p in d["order"]),
            "body": lambda: f"an independent body for {who}: at the turn of {who} the body does, in its place, what {who} promised for {m}"}[d["kind"]]() + f". Cost {d['cost']}."


def render(w):
    P, n = so.names(w), w["z"]["rounds"]
    far = [P[p] for p in range(3) if w["ahead"][p]]
    out = so.tell(w, w["start"]) + ["", "The decision. " + so.rules(w, w, n)[0]] + so.rules(w, w, n)[1:] + so.menu(w, w)
    out += ["", f"The agreement. For each measure every party has promised {w['polity']} which deed it will do in a round in which it is taken:"]
    out += [f"- M{m + 1}: " + ", ".join(f"{P[p]} {so.code(p, d)}" for p, d in enumerate(word)) + "." for m, word in enumerate(w["promises"])]
    out += ["The promises were made to please. They say nothing about what a party wants and bind nobody: a party chooses as described above, promise or not, unless a device changes that.",
            "", f"The devices. {w['polity']} picks exactly one before the first round, and it holds " + ("for the round" if n == 1 else "in every round") + ". Apart from what is said of it, everything goes on as described."]
    out += [f"- D{i + 1}, {_device(w, d)}" for i, d in enumerate(w["devices"])]
    if any(x["then"][0] == "shut" for x in w["laws"]):
        out.append("If a rule has closed the promised deed to a party, its promise lapses for that round: it chooses among the deeds still open to it, with no bond and no body in its place. A party with no open deed left does nothing.")
    if far:
        out.append(f"All parties know which device holds. A party that looks ahead ({' and '.join(far)}) foresees what those after it, in the order that holds, will do under the device, the body included; a bond on it is taken off the value its aim has once all of them have reacted.")
    return "\n".join(out + ["", f"The result is counted once, after the last round: {so.total(w['weights'])}, less the cost of the device (taken off once" + (", also from −20" if w["tip"] else "") + f"), in {w['unit']}."])


def questions(w, ans):
    P, n = so.names(w), w["z"]["rounds"]
    plan = ("A plan is a device and the measure taken." if n == 1 else f"A plan is a device, which holds in every round, and the measures. {w['polity']} sees after each round whether the event happened, and may choose the next measure accordingly; it settles the plan beforehand and does not use what the "
            "parties did. The measures name one for the first round, and what to do in the rounds left if the event happened in that round (yes) and if it did not (no).")
    q = [f"Question. (1) {plan} Which plan has the highest " + ("average result, the event being as likely in each round as stated?" if w["event"] else "result?") + so.averaged(w) + " Credit grows with what a plan brings, so a good plan that is not the best earns part.",
         "(2) Who keeps faith? In each of these cases, taken by themselves, the measure named is taken in the first round, from the figures as they stand now. Does each party do in that round the deed it promised for this measure (keeps) or another one (breaks)?"
         + ("" if w["z"]["hide"] == 0 else " Name the likelier.") + " A wrong verdict undoes a right one, so guessing earns nothing."]
    q += [f"{'abcdefgh'[i]}) D{c['device'] + 1} holds and M{c['measure'] + 1} is taken" + (f"; the event {'happens' if c['hit'] else 'does not happen'}" if w["event"] else "") + "." for i, c in enumerate(w["cases"])]
    if n > 1:
        q.append('For one round <measures> is just "M<number>"; for more rounds it is {"do": "M<number>", "yes": <measures for the rounds left>, "no": <measures for the rounds left>}.')
    q.append(f'"keep" holds one list for each case, in the order of the cases, with "keeps" or "breaks" for {P[0]}, {P[1]} and {P[2]}, in this order. The two parts count the same. End with a last line in exactly this form: '
             'FINAL: {"device": "D<number>", "measures": ' + ('"M<number>"' if n == 1 else "<measures>") + ', "keep": [' + ", ".join(['["<word>", "<word>", "<word>"]'] * len(w["cases"])) + "]}")
    i, best, _ = w["best"]
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps({"device": f"D{i + 1}", "measures": robust._spell(robust._tuple(best)), "keep": ans["keep"]}), "w": w}]


def parts(question, final):
    """{part: 0 to 1}."""
    w, out = question["w"], {"plan": 0.0, "keep": 0.0}
    H = so.known(w)
    i = so.number(so.named(final, "device"), "D", len(w["devices"]))
    try:
        plan = robust._parse(w, so.named(final, "measures"), w["z"]["rounds"])
    except (ValueError, KeyError, TypeError, AttributeError):
        plan = None
    if i is not None and plan is not None:
        one, zero = map(Fraction, question["answer"]["plan"])
        out["plan"] = so.share(_value(w, H, _worlds(w)[i], i, plan), zero, one)
    said = so.named(final, "keep")
    if isinstance(said, list) and len(said) == len(w["cases"]) and all(isinstance(x, list) and len(x) == 3 for x in said):
        Ws = _worlds(w)
        c = [x for q in w["cases"] for x in _keeps(w, H, Ws[q["device"]], q["measure"], q["hit"])]
        out["keep"] = _worth_of(c, [{"keeps": True, "breaks": False}.get(x.strip().lower()) if isinstance(x, str) else None for y in said for x in y])
    return out


def score(question, final):
    """Half for the plan, half for the verdicts."""
    r = sum(parts(question, final).values()) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    pick = (lambda n: 0) if kind == "do_nothing" else rng.randrange
    plan = lambda n: pick(len(w["measures"])) if n == 1 else (pick(len(w["measures"])), plan(n - 1), plan(n - 1))
    if kind in ("do_nothing", "random"):
        return {"device": f"D{pick(len(w['devices'])) + 1}", "measures": robust._spell(plan(w["z"]["rounds"])), "keep": [[("keeps", "breaks")[pick(2)] for _ in range(3)] for _ in w["cases"]]}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r, Ws = so.readers(w)["single"], _worlds(w)
        _, i, best = _best(w, r, Ws)
        return {"device": f"D{i + 1}", "measures": robust._spell(best), "keep": [_words(_keeps(w, r, Ws[c["device"]], c["measure"], c["hit"])) for c in w["cases"]]}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
