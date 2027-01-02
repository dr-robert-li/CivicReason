"""play: what happens when all parties choose at once, each reckoning with the others, and what would make a wanted outcome hold?

After every measure the three parties do one deed each at the same moment. They know each other's aims; the polity does not. An outcome is
self-enforcing if no party does better for its aim by changing its own deed alone. Joint effects (two deeds that bring something more when done
together) make what is best for one party hang on what the others do; without them only the ends of the scales, 0 and 10, would.
Part 1 asks for the plan of measures with the highest average result. A plan is worth what it brings on average over every set of aims that fits
what is known; 0 is the best plan of somebody who takes each party to choose as if it were alone, 1 the best plan there is.
Part 2 asks, for stated situations, which outcome is self-enforcing, and the smallest fine that makes a wanted outcome self-enforcing. An answer is
worth its chance; 0 is the larger of an even guess and the likeliest answer of somebody who takes each party as if it were alone, 1 the likeliest answer.

Solver: a table of the outcomes for each state and the places in it where a party with a given aim is content, as bits; plans by the tree search of
`robust`. Checker: `society.brute`, every outcome held against every change of one party's deed, every history lived through by itself.
"""
import json
import sys
from fractions import Fraction
from itertools import product
from math import prod

from civicreason.common import num
from civicreason.dilemmas import engine, robust
from civicreason.dilemmas import society as so

NAME = "play"
_SIZE = {1: (2, 3), 2: (2, 4), 3: (3, 4), 4: (3, 5), 5: (2, 4), 6: (2, 4), 7: (2, 4), 8: (2, 4), 9: (2, 5), 10: (2, 5), 11: (2, 5)}  # deeds open to each party, joint effects
LEVELS = {x: dict(z, open=_SIZE[x][0], joint=_SIZE[x][1], k=3 if x == 1 else z["k"] if x < 5 else min(4, z["k"]), ask=2) for x, z in so.LEAN.items()}


_CUT = {x: min(10, max(0, x)) for x in range(-60, 70)}


class Table(so.World):
    """The world with the parties choosing at once. alone: as somebody sees it who takes each party to choose as if the others did nothing."""

    def __init__(self, w, alone=False):
        super().__init__(w)
        self.joint, self.alone, self._grids, self._calm = [(p, d, q, e, tuple(c)) for p, d, q, e, c in w["joint"]], alone, {}, {}
        self._sums = {}  # what each outcome adds up to, by the deeds open

    def grid(self, s, opens):
        """Every outcome (first party's deed first) with the figures it leaves."""
        got = self._grids.get((s, opens))
        if got is None:
            if opens not in self._sums:
                joint = [x for x in self.joint if x[1] in opens[x[0]] and x[3] in opens[x[2]]]
                self._sums[opens] = [(ds, tuple(map(sum, zip(*[self.effects[p][d] for p, d in enumerate(ds)], *[c for p, d, q, e, c in joint if ds[p] == d and ds[q] == e])))) for ds in product(*opens)]
            a, b, c, d = s
            got = self._grids[s, opens] = [(ds, (_CUT[a + e], _CUT[b + f], _CUT[c + g], _CUT[d + h])) for ds, (e, f, g, h) in self._sums[opens]]
        return got

    def regret(self, s, opens, p, aim):
        """For every outcome, how much more party p could get by changing its own deed alone."""
        rows = [(ds[:p] + ds[p + 1:], so.dot(aim, end)) for ds, end in self.grid(s, opens)]
        top = {}
        for others, v in rows:
            top[others] = max(v, top.get(others, v))
        return [top[others] - v for others, v in rows]

    def calm(self, s, opens, p, aim):
        """The outcomes in which party p has nothing to gain, one bit each."""
        key = (s, opens, p, aim)
        if key not in self._calm:
            self._calm[key] = sum(1 << i for i, r in enumerate(self.regret(s, opens, p, aim)) if r == 0)
        return self._calm[key]

    def holds(self, h, s, opens):
        """The first self-enforcing outcome, or None."""
        a, b, c = (self.calm(s, opens, p, so.in_force(h[p], s)) for p in range(3))
        both = a & b & c
        return self.grid(s, opens)[(both & -both).bit_length() - 1] if both else None

    def apart(self, h, s, opens):
        """What each party does if it takes the others to do nothing."""
        ds = tuple(o[so.best_deed(tuple(self.effects[p][d] for d in o), s, so.in_force(h[p], s))] for p, o in enumerate(opens))
        return next(x for x in self.grid(s, opens) if x[0] == ds)

    def react(self, h, s, on, opens, p=0):
        for bit, q, d in self.shut:
            if on & bit:
                opens = opens[:q] + (tuple(x for x in opens[q] if x != d),) + opens[q + 1:]
        key = (s, opens) + tuple([g if s[f] >= t else a for a, g, (f, t) in h])
        got = self._memo.get(key)
        if got is None:
            ds, end = (None if self.alone else self.holds(h, s, opens)) or self.apart(h, s, opens)
            got = self._memo[key] = end, ds
        return got

    def fine(self, h, q, alone=False):
        """The smallest whole fine for leaving the wanted outcome that makes it self-enforcing (alone: as reckoned by somebody who takes each party as if the others did nothing)."""
        s, opens, want = tuple(q["s"]), tuple(map(tuple, q["opens"])), tuple(q["want"])
        if alone:
            worth = lambda p, d: so.dot(so.in_force(h[p], s), so.move(s, self.effects[p][d]))
            return max(max(worth(p, d) for d in opens[p]) - worth(p, want[p]) for p in range(3))
        at = [ds for ds, _ in self.grid(s, opens)].index(want)
        return max(self.regret(s, opens, p, so.in_force(h[p], s))[at] for p in range(3))


def draw(rng, level, arch):
    z = LEVELS[level]
    w = so.people(rng, arch, level, dial=so.LEAN)
    w["z"]["cap"] = min(250, w["z"]["cap"])  # every outcome is weighed for every set of aims
    H = so.known(w)
    if H is None:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    short = so.readers(w)
    for _ in range(12):
        w.update(so.moves(rng, w, k=z["k"], opens=z["open"]), start=[rng.randint(3, 7) for _ in so.I])
        w["joint"] = _joint(rng, w, z["joint"])
        if _fine(w, H, short):
            w["next"] = _situations(rng, w, H)
            if w["next"]:
                return w
    return None


def _joint(rng, w, n):
    """Pairs of deeds that some measure opens together, and what they bring on top when both are done."""
    out = {}
    while len(out) < n:
        p, q = sorted(rng.sample(range(3), 2))
        opens = rng.choice(w["measures"])["opens"]
        c = [0] * 4
        for i in rng.sample(range(4), 2):
            c[i] = rng.choice([-4, -3, -2, 2, 3, 4])
        out[p, rng.choice(opens[p]), q, rng.choice(opens[q])] = c
    return [[*k, c] for k, c in sorted(out.items())]


def _fine(w, H, short):
    """Whether the choice matters and short ways fail: each party as if alone (this is zero), no reactions at all, the parties one after the other as in the record,
    the parties for what they seem, and looking one round ahead. Tried first on the likeliest sets of aims, which settles most cases at a fraction of the work."""
    likely, worth = sorted(H, key=lambda y: -y[0]), lambda G, W, plan=None, sight=None: robust._worth(w, G, "average", plan, sight, W)
    for size, slack in ((3, 0.3), (25, 0.15), (len(H), 0)):
        if slack and size * 1.5 > len(H):
            continue
        G, W = likely[:size], Table(w)
        one, best = worth(G, W)
        alone = worth(G, Table(w, alone=True))[1]
        zero = worth(G, W, alone)[0]
        if one - zero < 3 - 5 * slack:
            return False
        if w["z"]["hide"] > 1:
            tries = [lambda: robust._blind(w, "average")] + [lambda r=r: worth(r, W)[1] for r in short.values()] + [lambda: worth(likely[:25], so.World(w))[1]]
            if any(so.share(worth(G, W, plan())[0], zero, one) > 0.6 + slack for plan in tries):
                return False
            if w["z"]["rounds"] > 1 and so.share(worth(G, W, None, 1)[0], zero, one) > 0.8 + slack:
                return False
    w["best"] = [best, alone]
    return True


def _views(w, W, H, q):
    """For the outcome and for the fine of a situation: ({answer: chance}, the worth of nothing)."""
    s, opens = tuple(q["s"]), tuple(map(tuple, q["opens"]))
    out = []
    for true, alone, guess in ((lambda h: (W.holds(h, s, opens) or (None,))[0], lambda h: W.apart(h, s, opens)[0], Fraction(1, 1 + prod(map(len, opens)))), (lambda h: W.fine(h, q), lambda h: W.fine(h, q, True), Fraction(1, 10))):
        c, a = so.odds(H, true), so.odds(H, alone)
        out.append((c, max(guess, c.get(min(k for k in a if a[k] == max(a.values())), 0))))
    return out


def _likeliest(c):
    """The likeliest answer; among equals the lowest, "none" last."""
    return min((k for k in c if c[k] == max(c.values())), key=lambda k: (k is None, k))


def _situations(rng, w, H):
    """Situations that what is known goes some way to settle, and that short ways of reading the parties get wrong."""
    W, short, got, z = Table(w), list(so.readers(w).values()), [], LEVELS[w["x"]]
    for _ in range(150):
        p, d, r, e, _ = rng.choice(w["joint"])
        must = {p: d, r: e}
        opens = [sorted([must[i]] + rng.sample([x for x in range(8) if x != must[i]], z["open"] - 1)) if i in must else sorted(rng.sample(range(8), z["open"])) for i in range(3)]
        q = {"s": [rng.randint(1, 9) for _ in so.I], "opens": opens}
        q["want"] = list(max(W.grid(tuple(q["s"]), tuple(map(tuple, opens))), key=lambda x: so.dot(w["weights"], x[1]))[0])
        views = _views(w, W, H, q)
        if any(max(c.values()) < max(Fraction(3, 10), zero + Fraction(3, 20)) for c, zero in views) or _likeliest(views[1][0]) == 0:
            continue
        said = [_views(w, W, r, q) for r in short]
        if any(sum(so.share(c.get(_likeliest(x[0]), 0), zero, max(c.values())) for (c, zero), x in zip(views, v)) > 1.2 for v in said):
            continue
        got.append(q)
        if len(got) == z["ask"]:
            return got
    return None


def solve(w):
    H, W = so.known(w), Table(w)
    best, alone = (robust._tuple(p) for p in w["best"])
    return {"plan": [str(robust._worth(w, H, "average", W=W)[0]), str(robust._worth(w, H, "average", alone, W=W)[0])],
            "next": [[[_say(_likeliest(c)), str(max(c.values())), str(zero)] for c, zero in _views(w, W, H, q)] for q in w["next"]]}


def _say(x):
    return "none" if x is None else x if isinstance(x, int) else [so.code(p, d) for p, d in enumerate(x)]


# ---- the checker ----

def _brings(w, s, ds):
    """The figures after the deeds ds {party: deed} done at one moment."""
    out = []
    for i in so.I:
        x = s[i]
        for p, d in ds.items():
            x += w["effects"][p][d][i]
        for p, d, q, e, c in w["joint"]:
            if ds.get(p) == d and ds.get(q) == e:
                x += c[i]
        out.append(min(10, max(0, x)))
    return out


def _met(w, h, s, opens):
    """(self-enforcing outcomes in the order listed, what each does as if alone, {outcome: the most a party could gain by leaving it})."""
    aims = [g if s[f] >= t else a for a, g, (f, t) in h]
    like = lambda p, end: sum(x * y for x, y in zip(aims[p], end))
    ends = {(a, b, c): _brings(w, s, {0: a, 1: b, 2: c}) for a in opens[0] for b in opens[1] for c in opens[2]}
    gain = {}
    for a in sorted(opens[0]):
        for b in sorted(opens[1]):
            for c in sorted(opens[2]):
                others = [(d, b, c) for d in opens[0]], [(a, d, c) for d in opens[1]], [(a, b, d) for d in opens[2]]
                gain[a, b, c] = max(like(p, ends[o]) - like(p, ends[a, b, c]) for p in range(3) for o in others[p])
    alone = []
    for p in range(3):
        marks = [(-like(p, _brings(w, s, {p: d})), d) for d in opens[p]]
        alone.append(min(marks)[1])
    return [o for o in gain if gain[o] == 0], tuple(alone), gain


def _again(w, h, st, m, hit, memo):
    """One round from the wording. The measure and the event go by `society.again` with no deed open; the deeds and the rules they bring into force are done here."""
    if st[2]:
        return st
    now = so.again(w, dict(w, tip=False), h, st, m, hit, ([], [], []))[0][0]
    opens = [[d for d in o if not any(w["laws"][i]["then"] == ["shut", p, d] for i in st[1])] for p, o in enumerate(w["measures"][m]["opens"])]
    key = (now, str(opens), tuple(g if now[f] >= t else a for a, g, (f, t) in h))
    if key not in memo:
        stable, alone, _ = _met(w, h, now, opens)
        ds = stable[0] if stable else alone
        memo[key] = ds, tuple(_brings(w, now, dict(enumerate(ds))))
    ds, end = memo[key]
    on = set(st[1])
    for i, law in enumerate(w["laws"]):
        kind, a, *b = law["when"]
        if {"measure": lambda: a == m, "figure": lambda: end[a] >= b[0], "deed": lambda: ds[a] == b[0]}[kind]():
            on.add(i)
    return end, frozenset(on), w["tip"] and end[3] == 10


def check(w):
    H, n, k, memo = so.brute(w), w["z"]["rounds"], range(len(w["measures"])), {}
    mass, hits = sum(x for x, _ in H), (True, False) if w["event"] else (False,)

    def odds(h, st, m, hit):
        """The chance that the event falls out this way after measure m."""
        if not w["event"] or st[2]:
            return Fraction(1, len(hits))
        c = Fraction(so.again(w, dict(w, tip=False), h, st, m, False, ([], [], []))[0][0][w["event"]["on"]], 10)
        return c if hit else 1 - c

    def value(row, left, plan):
        """Average result from the lives in row [(chance, minds, state)]; plan None: of the best plan."""
        if not left:
            return sum(x * (-20 if st[2] else sum(a * b for a, b in zip(w["weights"], st[0]))) for x, _, st in row)
        marks = []
        for m in k if plan is None else [plan if left == 1 else plan[0]]:
            marks.append(0)
            for i, hit in enumerate(hits):
                then = [(x * odds(h, st, m, hit), h, _again(w, h, st, m, hit, memo)) for x, h, st in row]
                marks[-1] += value([y for y in then if y[0]], left - 1, None if plan is None or left == 1 else plan[1 + i])
        return max(marks)

    row = [(Fraction(x, mass), h, (tuple(w["start"]), frozenset(), False)) for x, h in H]
    one, mine, alone = value(row, n, None), *(value(row, n, robust._tuple(p)) for p in w["best"])
    if one != mine:
        return None
    out = {"plan": [str(one), str(alone)], "next": []}
    for q in w["next"]:
        seen = [{}, {}, {}, {}]  # the outcome, the fine, and both as they look to somebody who takes each party as if alone
        for x, h in H:
            stable, apart, gain = _met(w, h, q["s"], q["opens"])
            lone = []
            for p in range(3):
                f, t = h[p][2]
                aim = h[p][1] if q["s"][f] >= t else h[p][0]
                worth = {d: sum(a * b for a, b in zip(aim, _brings(w, q["s"], {p: d}))) for d in q["opens"][p]}
                lone.append(max(worth.values()) - worth[q["want"][p]])
            for c, y in zip(seen, (stable[0] if stable else (99,), gain[tuple(q["want"])], apart, max(lone))):
                c[y] = c.get(y, 0) + Fraction(x, mass)
        top = [sorted(c, key=lambda y: (-c[y], y))[0] for c in seen]
        out["next"].append([[_say(None if top[i] == (99,) else top[i]), str(seen[i][top[i]]), str(max(guess, seen[i].get(top[i + 2], 0)))] for i, guess in enumerate((Fraction(1, 1 + len(gain)), Fraction(1, 10)))])
    return out


# ---- the words ----

def render(w):
    P, rules = so.names(w), so.rules(w, dict(w, ahead=[False] * 3), w["z"]["rounds"])
    at = next(i for i, x in enumerate(rules) if x.endswith("the deeds that the measure opens to them."))
    rules[at] = f"{rules[at].split('.')[0]}. {P[0]}, {P[1]} and {P[2]} choose at the same moment, each one of the deeds that the measure opens to it, and what they do is settled as described above. No party looks beyond the round."
    out = so.tell(w, w["start"]) + ["", "When all three choose at once. " + ("The rule above for how a party chooses holds for a party that acts by itself. " if w["z"]["hide"] else "") + "In everything that follows the three parties act at the same moment, and each knows what the others want. "
        "An outcome is one open deed for each party. What it brings: the changes of the three deeds, and of every joint effect below whose two deeds are both in the outcome, are added up; the sum is put on the figures as they stood before the deeds, and only then does a figure stop at 0 or 10. "
        "A party judges an outcome by the value of its aim on the figures the outcome leaves" + ("" if w["z"]["hide"] < 2 else "; which of its two aims is in force is settled by the figures before the deeds") + ". "
        "An outcome is self-enforcing if no party would get a strictly higher value by changing its own deed alone to another one open to it.",
        f"- If one outcome is self-enforcing, it happens. If several are, the one listed first happens: the one with the lowest number for {P[0]}'s deed, among those the lowest for {P[1]}'s, then the lowest for {P[2]}'s.",
        "- If none is, each party does the deed that would leave the highest value of its aim if the two others did nothing (the first listed of equals), and these three deeds bring what is said above, joint effects included.",
        "", "Joint effects, on top of what the two deeds bring by themselves:"]
    out += [f"- {so.code(p, d)} together with {so.code(q, e)}: {so.change(c)}." for p, d, q, e, c in w["joint"]]
    return "\n".join(out + ["", "The decision. " + rules[0]] + rules[1:] + so.menu(w, w) + ["", f"The result is counted once, after the last round: {so.total(w['weights'])}, in {w['unit']}."])


def questions(w, ans):
    n = w["z"]["rounds"]
    q = ["Question. (1) " + ("Which measure" if n == 1 else f"{w['polity']} sees after each round whether the event happened, and may choose the next measure accordingly; it settles the plan beforehand and does not use what the parties did. "
         "A plan names the measure for the first round, and what to do in the rounds left if the event happened in that round (yes) and if it did not (no). Which plan") + " has the highest " + ("average result, the event being as likely as stated?" if w["event"] else "result?") + so.averaged(w)
         + " Credit grows with what the choice brings, so a good one that is not the best earns part.",
         "(2) Take each of these situations by itself: the figures are those that the parties find right before their deeds, all three choose at once, the joint effects hold, and no other rule is in force. "
         "Outcome: which outcome is self-enforcing (the one listed first if there are several, \"none\" if there is none)? "
         "Fine: suppose that every party that does another deed than the one it has in the wanted outcome has x taken off the value of its aim. What is the smallest whole number x, 0 or more, that makes the wanted outcome self-enforcing?"
         + (" Give the likeliest outcome and, separately, the likeliest fine; they need not go together." if w["z"]["hide"] else "")]
    q += [f"{'abcdefgh'[i]}) {so.figures(s['s'])}. Open: {'; '.join(so.codes(p, o) for p, o in enumerate(s['opens']))}. Wanted: {', '.join(so.code(p, d) for p, d in enumerate(s['want']))}." for i, s in enumerate(w["next"])]
    if n > 1:
        q.append('A plan for one round is just "M<number>"; a plan for more rounds is {"do": "M<number>", "yes": <plan for the rounds left>, "no": <plan for the rounds left>}.')
    one = '{"outcome": ["A<number>", "B<number>", "C<number>"] or "none", "fine": <number>}'
    q.append('The two parts count the same. End with a last line in exactly this form: FINAL: {"plan": ' + ('"M<number>"' if n == 1 else "<plan>") + ', "next": [' + ", ".join(f"<{'abcdefgh'[i]}>" for i in range(len(w["next"]))) + f"]}}, where each of the {len(w['next'])} situations is {one}.")
    final = {"plan": robust._spell(robust._tuple(w["best"][0])), "next": [{"outcome": a[0], "fine": b[0]} for a, b in ans["next"]]}
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(final), "w": w}]


def _deeds(x):
    """What an answer names as an outcome: a triple, None for "none", or False if it is neither."""
    if isinstance(x, str) and x.strip().lower() == "none":
        return None
    ds = tuple(so.number(y, "ABC"[p], 8) for p, y in enumerate(x)) if isinstance(x, list) and len(x) == 3 else (None,)
    return False if None in ds else ds


def parts(question, final):
    """{part: 0 to 1}."""
    w = question["w"]
    H, W, out = so.known(w), Table(w), {"plan": 0.0, "next": 0.0}
    one, zero = map(Fraction, question["answer"]["plan"])
    try:
        out["plan"] = so.share(robust._worth(w, H, "average", robust._parse(w, so.named(final, "plan"), w["z"]["rounds"]), W=W)[0], zero, one)
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    said = so.named(final, "next")
    if isinstance(said, list) and len(said) == len(w["next"]):
        for q, x in zip(w["next"], said):
            if isinstance(x, dict):
                for (c, least), y, given in zip(_views(w, W, H, q), (_deeds(x.get("outcome")), num(x.get("fine"))), (_deeds(x.get("outcome")) is not False, num(x.get("fine")) is not None)):
                    if given:
                        out["next"] += so.share(c.get(y, Fraction(0)), least, max(c.values())) / 2 / len(said)
    return out


def score(question, final):
    """Half for the plan, half for the situations."""
    r = sum(parts(question, final).values()) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    if kind in ("do_nothing", "random"):
        any_ = (lambda o: o[0]) if kind == "do_nothing" else rng.choice
        plan = lambda n: any_(range(len(w["measures"]))) if n == 1 else (any_(range(len(w["measures"]))), plan(n - 1), plan(n - 1))
        return {"plan": robust._spell(plan(w["z"]["rounds"])), "next": [{"outcome": [so.code(p, any_(o)) for p, o in enumerate(s["opens"])], "fine": any_(range(10))} for s in w["next"]]}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r, W = so.readers(w)["single"], Table(w)
        return {"plan": robust._spell(robust._worth(w, r, "average", W=W)[1]), "next": [dict(zip(("outcome", "fine"), (_say(_likeliest(c)) for c, _ in _views(w, W, r, s)))) for s in w["next"]]}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
