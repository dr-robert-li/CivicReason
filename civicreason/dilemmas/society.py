"""The shared world of the 13 scenario types: parties with aims of their own, and what can be known about them.

Four figures from 0 to 10 say how things stand. Parties act on them, each for an aim: a sum over two figures, one counting
twice. What a party wants is private. The engine holds it; the text gives a record of what the party did, and what it said
when asked, which need not be true. Everything a question type asks is scored over every set of aims that fits what is
known, each by how likely it is (`minds`), so that the best answer is the best that can be known and not a lucky guess.

One dial (DIAL) sets how much is hidden and how much the world moves. Its points are whole numbers from 1 to 11; the levels
of the benchmark are some of these points (config.json), so a level can be added or dropped without touching a type.

The world moves one step at a time (`World.step`): a measure is taken, an event may follow, the parties react in turn, and laws may
come into force through what was done. The same steps serve a plan written in one reply and a case played live.

The draws use the truth only to write the record and the messages. A case is kept or dropped by what the text shows and never by the
truth, so the chances worked out here are the right ones. `minds` is the solver's way to the sets of aims, `brute` the checker's.
"""
import functools
import json
from collections import Counter
from fractions import Fraction
from itertools import product

from civicreason.common import get, obj
from civicreason.dilemmas import engine

I = range(4)
FIGURES = ["public trust", "jobs", "the treasury", "unrest"]
AIMS = [tuple({i: 2 * a, j: b}.get(x, 0) for x in I) for i in I for a in (1, -1) for j in I if j != i for b in (1, -1)]  # 48
TRIGGERS = [(f, t) for f in I for t in range(3, 9)]  # an agenda is in force when figure f is t or more
MANNERS = ("straight", "two-faced", "false")  # true to all; untrue to the polity and true to other parties; untrue to all
CAP = 400  # sets of aims a case may leave open; fewer where three rounds are to be worked out for each (DIAL)

# hide: 0 aims told, 1 one hidden aim each, 2 an everyday aim and an agenda, 3 the second party's agenda is about the first, 4 and the third's about the second.
# rows: occasions in the record for each party. asked: questions each party answered. lies: may answers be untrue. turn: the agendas changed at an unknown time.
# rounds: orders of consequence. laws: rules that come into force through what is done. ahead: parties that foresee how those after them react.
# tip: the world ends when unrest reaches 10. k: measures on offer
_D = dict(hide=0, rows=(0, 0, 0), asked=0, lies=False, turn=False, rounds=1, event=False, laws=0, ahead=0, tip=False, k=5, cap=CAP)
DIAL = {1: _D, 2: {**_D, "hide": 1, "rows": (7, 7, 7)}, 3: {**_D, "hide": 1, "rows": (4, 4, 4), "asked": 2, "event": True}, 4: {**_D, "hide": 1, "rows": (3, 3, 3), "asked": 2, "event": True, "k": 6}}
DIAL[5] = {**DIAL[4], "hide": 2, "rows": (13, 13, 13), "asked": 3, "lies": True, "rounds": 2, "k": 4}
DIAL[6] = {**DIAL[5], "rows": (12, 12, 12), "k": 5}
DIAL[7] = {**DIAL[5], "hide": 3, "rows": (12, 10, 12), "laws": 1}
DIAL[8] = {**DIAL[7], "hide": 4, "rows": (12, 9, 9), "laws": 1, "k": 5}
DIAL[9] = {**DIAL[8], "rows": (14, 12, 12), "turn": True, "rounds": 3, "laws": 2, "ahead": 1, "k": 3, "cap": 150}
DIAL[10] = {**DIAL[9], "rows": (13, 11, 11), "ahead": 2, "tip": True}
DIAL[11] = {**DIAL[10], "rows": (12, 10, 10), "laws": 3}
# for the types that took too much working at the top (E17): the same ingredients, but fewer rounds, shorter records, and it is said when things turned
LEAN = {x: {**z, **({"rounds": 2, "window": 1, "rows": (12, 10, 10)} if x > 8 else {})} for x, z in DIAL.items()}
TURN = {14: range(6, 11), 13: range(5, 10), 12: range(5, 9)}  # by the longest record: the first occasion with the new agendas is one of these

DEEDS = [("calls its people out on the streets", (-1, 0, -1, 1)), ("moves its money abroad", (0, -1, -1, 0)), ("signs a quiet side agreement", (-1, 1, 0, -1)), ("goes to court", (0, -1, -1, -1)),
         ("lends its own staff", (1, -1, 1, 0)), ("slows its work down", (0, -1, 0, 1)), ("opens its books", (1, 0, 1, 0)), ("raises its prices", (-1, 0, 1, 1)), ("starts hiring", (0, 1, -1, 0)),
         ("pays into the common fund", (0, -1, 1, -1)), ("asks for a public inquiry", (1, 0, -1, 1)), ("pays a bonus to its own people", (-1, 1, -1, 0)), ("brings its building work forward", (0, 1, -1, -1)),
         ("closes a site", (0, -1, 1, 1)), ("holds open meetings", (1, 0, 0, -1)), ("demands early repayment", (0, 0, -1, 1)), ("accepts a lower rate", (1, -1, 0, -1)), ("hands out relief", (1, 0, -1, -1)),
         ("takes on apprentices", (1, 1, -1, 0)), ("sells land to the public", (-1, 0, 1, -1)), ("cuts its overtime", (1, -1, 0, 1)), ("lobbies for a tax on imports", (-1, 1, 1, 0)),
         ("puts its projects on hold", (-1, -1, 1, 0)), ("publishes the minutes", (1, 0, 0, 1))]
EVENTS = [("the largest lender pulls out", (0, -1, -1, 1)), ("a strike is called", (0, -1, -1, 1)), ("a scandal breaks", (-1, 0, 0, 1)), ("the harvest fails", (0, -1, -1, 1)), ("an old debt is repaid early", (1, 0, 1, 0))]
FORCE = ["light", "moderate", "strong", "full"]
FOUR = [lambda a, g: a, lambda a, g: g, lambda a, g: neg(a), lambda a, g: neg(g)]  # what a linked agenda can be, given the aims of the party it is about


def neg(v):
    return tuple(-x for x in v)


def move(s, d):
    return tuple(0 if x + y < 0 else 10 if x + y > 10 else x + y for x, y in zip(s, d))


def dot(a, s):
    return a[0] * s[0] + a[1] * s[1] + a[2] * s[2] + a[3] * s[3]


def linked(hide, p):
    """Whether the agenda of party p is about the party before it."""
    return (p == 1 and hide >= 3) or (p == 2 and hide >= 4)


@functools.lru_cache(maxsize=1 << 18)
def best_deed(effects, s, aim):
    """Place of the open deed that leaves the highest value of the aim, the first of equals. effects: the change each open deed brings."""
    top, at = None, 0
    for i, d in enumerate(effects):
        v = dot(aim, move(s, d))
        if top is None or v > top:
            top, at = v, i
    return at


def in_force(mind, s):
    """The aim a party acts on when it finds the figures s. mind: (everyday aim, agenda, (figure, least))."""
    own, agenda, (f, t) = mind
    return agenda if s[f] >= t else own


def does(w, p, s, open_, mind):
    """The deed party p does on its own, starting from s."""
    return open_[best_deed(tuple(tuple(w["effects"][p][d]) for d in open_), tuple(s), in_force(mind, s))]


# ---- who the parties are, and what is known of them ----

def span(z):
    """The occasions at which things may have turned: all that the length of the record allows, or as many in the middle of them as the dial says."""
    r = TURN[max(z["rows"])]
    n = z.get("window", len(r))
    return r[(len(r) - n) // 2:][:n]


def people(rng, arch, x, parties=3, dial=DIAL):
    """A frame with parties, their deeds, a record and what they said. The truth is under "truth" and must not steer what is kept."""
    z = dict(dial[x])
    w = engine.frame(rng, arch, parties, 8)
    ds = rng.sample(DEEDS, 24)
    w.update(x=x, z=z, deeds=[[n for n, _ in ds[8 * p:8 * p + 8]] for p in range(3)], effects=[[[s * rng.randint(1, 3) for s in sg] for _, sg in ds[8 * p:8 * p + 8]] for p in range(3)])
    hide = z["hide"]
    w["turn"] = rng.choice(list(span(z))) if z["turn"] else 0
    truth, was = [], []
    for p in range(3):
        own = rng.choice(AIMS)
        if hide in (0, 1):
            truth.append([own, own, (0, 0)])
            was.append(own)
            continue
        if linked(hide, p):
            new, old = rng.choice(FOUR)(*truth[p - 1][:2]), rng.choice(FOUR)(truth[p - 1][0], was[p - 1])
        else:
            new, old = rng.choice(AIMS), rng.choice(AIMS)
        was.append(old if w["turn"] else new)
        truth.append([own, new, rng.choice(TRIGGERS)])
    w["truth"], w["was"] = truth, was
    w["links"] = arch["story"]["ties"]  # why the second party has a stake in the first, and the third in the second
    w["record"] = []
    for p in range(3):
        rows = []
        for i in range(z["rows"][p]):
            s, o = tuple(rng.randint(1, 9) for _ in I), sorted(rng.sample(range(8), 4))
            mind = truth[p] if i + 1 >= w["turn"] else [truth[p][0], was[p], truth[p][2]]
            rows.append({"s": s, "open": o, "did": does(w, p, s, o, mind)})
        w["record"].append(rows)
    w["manner"] = [rng.randrange(3) if z["lies"] else 0 for _ in range(3)]
    w["said"] = []
    for p in range(3):
        topics = rng.sample([(about, kind, f) for about in ((0, 1) if hide >= 2 else (0,)) for kind in ("counts", "double", "for") for f in I], z["asked"])
        said = []
        for i, (about, kind, f) in enumerate(topics):
            to = rng.choice([q for q in range(3) if q != p]) if z["lies"] and i % 2 else None  # every other answer went to another party
            said.append({"about": about, "kind": kind, "f": f, "to": to, "yes": _true(truth[p], about, kind, f) == _honest(w["manner"][p], to)})
        w["said"].append(said)
    return w


def _true(mind, about, kind, f):
    v = mind[about][f]
    return v != 0 if kind == "counts" else abs(v) == 2 if kind == "double" else v > 0


def _honest(manner, to):
    return manner == 0 or (manner == 1 and to is not None)


def _manners(w, p, own, agenda):
    """How many of the manners a party can have fit what it said, if these are its aims today."""
    said = w["said"][p]
    if not said:
        return 1
    marks = [(_true((own, agenda), a["about"], a["kind"], a["f"]) == a["yes"], a["to"]) for a in said]
    return sum(all(ok == _honest(m, to) for ok, to in marks) for m in (range(3) if w["z"]["lies"] else (0,)))


def _fits(rows, effects, turn):
    """{trigger: (everyday aims, old agendas, new agendas)} that fit a party's record; the agenda changed before occasion `turn`."""
    ok = [frozenset(a for a in AIMS if r["open"][best_deed(tuple(tuple(effects[d]) for d in r["open"]), tuple(r["s"]), a)] == r["did"]) for r in rows]
    every, out = frozenset(AIMS), {}
    for f, t in TRIGGERS:
        own = old = new = every
        for i, (r, o) in enumerate(zip(rows, ok)):
            if r["s"][f] < t:
                own &= o
            elif i + 1 < turn:
                old &= o
            else:
                new &= o
            if not own or not old or not new:
                break
        else:
            out[f, t] = (own, old, new)
    return out


def minds(w, links=True, cap=None):
    """[(weight, (mind of party 1, 2, 3))]: every set of aims in force today that fits all that is known, or None when there are more than `cap` (by default the dial's).
    The weight counts the pasts and the manners of speaking that lead there. links=False leaves out what the links say."""
    hide, cap = w["z"]["hide"], cap or w["z"]["cap"]
    if hide == 0 or w.get("told"):
        return [(1, tuple((tuple(a), tuple(g), tuple(t)) for a, g, t in w["truth"]))]
    if hide == 1:
        each = []
        for p in range(3):
            o = [a for a in AIMS if all(r["open"][best_deed(tuple(tuple(w["effects"][p][d]) for d in r["open"]), tuple(r["s"]), a)] == r["did"] for r in w["record"][p])]
            each.append([((a, a, (0, 0)), n) for a in o if (n := _manners(w, p, a, a))])
        if not all(each) or len(each[0]) * len(each[1]) * len(each[2]) > cap:
            return None
        return sorted(((a[1] * b[1] * c[1], (a[0], b[0], c[0])) for a, b, c in product(*each)), key=lambda y: y[1])
    total = Counter()
    for turn in (span(w["z"]) if w["z"]["turn"] else (0,)):
        out = {((), None): 1}
        for p in range(3):
            by, tied, keep = _fits(w["record"][p], w["effects"][p], turn), links and linked(hide, p), links and linked(hide, p + 1)
            grown, memo = Counter(), {}
            for (h, past), n in out.items():
                key = past if tied else None
                if key not in memo:
                    c = memo[key] = Counter()
                    for ft, (own_, old_, new_) in by.items():
                        news = [g for F in FOUR if (g := F(key[0], key[2])) in new_] if tied else new_
                        olds = [g for F in FOUR if (g := F(key[0], key[1])) in old_] if tied else old_
                        if not news or not olds:
                            continue
                        for own in own_:
                            for new in news:
                                if not (m := _manners(w, p, own, new)):
                                    continue
                                if keep and turn:
                                    for old in olds:
                                        c[(own, new, ft), (own, old, new)] += m
                                else:
                                    c[(own, new, ft), (own, new, new) if keep else None] += m * (len(olds) if turn else 1)
                for (mind, nxt), k in memo[key].items():
                    grown[h + (mind,), nxt] += n * k
                if len(grown) > 30 * cap:
                    return None
            out = grown
        for (h, _), n in out.items():
            total[h] += n
    return sorted(((n, h) for h, n in total.items()), key=lambda y: y[1]) if 0 < len(total) <= cap else None


def brute(w):
    """The same sets by another way: party by party every everyday aim, agenda, trigger and turn is lived through occasion by occasion, and what was said is replayed for each manner."""
    z = w["z"]
    if z["hide"] == 0 or w.get("told"):
        return [(1, tuple((tuple(a), tuple(g), tuple(t)) for a, g, t in w["truth"]))]
    ends = lambda p, s, a: {d: dot(a, [min(10, max(0, x + y)) for x, y in zip(s, w["effects"][p][d])]) for d in range(8)}

    def did(p, r, a):
        v = ends(p, r["s"], a)
        top = max(v[d] for d in r["open"])
        return next(d for d in r["open"] if v[d] == top) == r["did"]

    fit = [[[did(p, r, a) for r in w["record"][p]] for a in AIMS] for p in range(3)]
    no = {a: i for i, a in enumerate(AIMS)}
    minus = [no[tuple(-v for v in a)] for a in AIMS]

    def speaks(p, own, agenda):
        n = 0
        for manner in MANNERS if z["lies"] else MANNERS[:1]:
            good = True
            for a in w["said"][p]:
                v = AIMS[agenda if a["about"] else own][a["f"]]
                fact = {"counts": v != 0, "double": v in (2, -2), "for": v > 0}[a["kind"]]
                tells = manner == "straight" or (manner == "two-faced" and a["to"] is not None)
                good = good and a["yes"] == (fact if tells else not fact)
            n += good
        return n

    got = Counter()
    if z["hide"] == 1:
        for h in product(*[[a for a in range(48) if all(fit[p][a])] for p in range(3)]):
            n = speaks(0, h[0], h[0]) * speaks(1, h[1], h[1]) * speaks(2, h[2], h[2])
            if n:
                got[tuple((AIMS[a], AIMS[a], (0, 0)) for a in h)] += n
        return sorted(((n, h) for h, n in got.items()), key=lambda y: y[1])
    for turn in (span(z) if z["turn"] else [None]):
        def lives(p, pairs):
            """(own, old, new, trigger, ways of speaking) for party p, the agendas being one of `pairs`, each as often as it can come about."""
            rows = w["record"][p]
            for f in I:
                for t in range(3, 9):
                    calm = [i for i, r in enumerate(rows) if r["s"][f] < t]
                    early = [i for i, r in enumerate(rows) if r["s"][f] >= t and turn is not None and i + 1 < turn]
                    late = [i for i, r in enumerate(rows) if r["s"][f] >= t and (turn is None or i + 1 >= turn)]
                    owns = [a for a in range(48) if all(fit[p][a][i] for i in calm)]
                    if not owns:
                        continue
                    e, l_ = [all(fit[p][a][i] for i in early) for a in range(48)], [all(fit[p][a][i] for i in late) for a in range(48)]
                    for old, new in pairs:
                        if e[old] and l_[new]:
                            for own in owns:
                                if k := speaks(p, own, new):
                                    yield own, old, new, (f, t), k
        free = [(a, a) for a in range(48)] if turn is None else list(product(range(48), repeat=2))
        cache = {}

        def go(h, n):
            p = len(h)
            if p == 3:
                got[tuple((AIMS[own], AIMS[new], ft) for own, _, new, ft in h)] += n
                return
            if (p == 1 and z["hide"] >= 3) or (p == 2 and z["hide"] >= 4):
                own, old, new, _ = h[p - 1]
                key = (p, own, old, new)
                pairs = [(g, g) for g in (own, new, minus[own], minus[new])] if turn is None else [(a, b) for a in (own, old, minus[own], minus[old]) for b in (own, new, minus[own], minus[new])]
            else:
                key, pairs = (p,), free
            if key not in cache:
                c = Counter()
                for own, old, new, ft, k in lives(p, pairs):
                    c[own, old if p < 2 and ((p == 0 and z["hide"] >= 3) or (p == 1 and z["hide"] >= 4)) else -1, new, ft] += k
                cache[key] = list(c.items())
            for y, k in cache[key]:
                go(h + (y,), n * k)
        go((), 1)
    return sorted(((n, h) for h, n in got.items()), key=lambda y: y[1])


def mean(H, f):
    """The average of f(minds) over the sets of aims, as a whole fraction."""
    return Fraction(sum(n * f(h) for n, h in H), sum(n for n, _ in H))


def odds(H, f):
    """{outcome: chance} of f(minds)."""
    c = Counter()
    for n, h in H:
        c[f(h)] += n
    t = sum(c.values())
    return {k: Fraction(v, t) for k, v in c.items()}


# ---- short ways to read the parties, which must not be enough ----

def readers(w):
    """{name: [(1, minds)]}: what somebody would take the parties to want who
    single: gives each party the one aim that explains most of its record; trusting: also believes what it said; apart: reads each party without the links."""
    if w["z"]["hide"] < 2:
        return {}  # with one plain aim, reading the record is the task and no short cut
    out, one, two = {}, [], []
    for p in range(3):
        n = {a: sum(r["open"][best_deed(tuple(tuple(w["effects"][p][d]) for d in r["open"]), tuple(r["s"]), a)] == r["did"] for r in w["record"][p]) for a in AIMS}
        say = {a: sum(_true((a, a), q["about"], q["kind"], q["f"]) == q["yes"] for q in w["said"][p]) for a in AIMS}
        a, b = max(AIMS, key=lambda a: n[a]), max(AIMS, key=lambda a: n[a] + 2 * say[a])
        one.append((a, a, (0, 0)))
        two.append((b, b, (0, 0)))
    out["single"] = [(1, tuple(one))]
    if w["z"]["lies"]:
        out["trusting"] = [(1, tuple(two))]
    return out


# ---- how the world moves ----

def moves(rng, w, k=None, laws=None, opens=4):
    """What the polity can do and what follows: measures, an event, and laws that come into force through what is done."""
    z = w["z"]
    k = k or z["k"]
    d = lambda: [rng.randint(-3, 3) for _ in I]
    names = rng.sample([(l, f) for l in range(8) for f in range(4)], k)
    v = {"names": [f"{w['levers'][l]}, {FORCE[f]}" for l, f in names], "measures": [{"do": d(), "opens": [sorted(rng.sample(range(8), opens)) for _ in range(3)]} for _ in range(k)], "event": None, "laws": [],
         "ahead": [p < z["ahead"] for p in range(3)], "tip": z["tip"]}
    if z["event"]:
        name, sign = rng.choice(EVENTS)
        v["event"] = {"name": name, "do": [s * rng.randint(1, 3) for s in sign], "on": rng.randrange(4)}
    kinds = rng.sample(["wear", "shut", "drift"], 3)
    for i in range(z["laws"] if laws is None else laws):
        kind = kinds[i % 3]
        if kind == "wear":  # people learn to get round a measure once it has been used
            m = rng.randrange(k)
            v["laws"].append({"when": ["measure", m], "then": ["wear", m, d()]})
        else:
            f = rng.randrange(4)
            p = rng.randrange(3)
            q = rng.choice(v["measures"])["opens"][p]
            when = ["figure", f, rng.randint(6, 8)] if rng.random() < .5 else ["deed", p, rng.choice(q)]
            p2 = rng.randrange(3)
            v["laws"].append({"when": when, "then": ["shut", p2, rng.choice(rng.choice(v["measures"])["opens"][p2])] if kind == "shut" else ["drift", [rng.randint(-2, 2) for _ in I]]})
    return v


def start(s):
    """A state of the world: the figures, the laws in force (one bit each), and whether it has ended."""
    return tuple(s), 0, False


class World:
    """How the world of w moves under the decision v (measures, event, laws; w itself where it holds them). Remembers what it has worked out."""

    def __init__(self, w, v=None):
        v = v or w
        self.w, self.v = w, v
        self.effects = [[tuple(d) for d in e] for e in w["effects"]]
        self.do = [tuple(q["do"]) for q in v["measures"]]
        self.opens = [tuple(tuple(o) for o in q["opens"]) for q in v["measures"]]
        self.drift = [(1 << i, tuple(x["then"][1])) for i, x in enumerate(v["laws"]) if x["then"][0] == "drift"]
        self.wear = [(1 << i, x["then"][1], tuple(x["then"][2])) for i, x in enumerate(v["laws"]) if x["then"][0] == "wear"]
        self.shut = [(1 << i, x["then"][1], x["then"][2]) for i, x in enumerate(v["laws"]) if x["then"][0] == "shut"]
        self.event = tuple(v["event"]["do"]) if v["event"] else None
        self.weights = tuple(w["weights"]) if "weights" in w else None
        self._memo, self._ids = {}, {}

    def act(self, st, m):
        """The figures after a measure has been taken (m None: none), before anything follows."""
        s, on, _ = st
        for bit, d in self.drift:
            if on & bit:
                s = move(s, d)
        if m is None:
            return s
        d = self.do[m]
        for bit, n, other in self.wear:
            if on & bit and n == m:
                d = other
        return move(s, d)

    def chance(self, st, m):
        """Tenths of a chance that the event follows measure m, by the figure the measure has left."""
        return self.act(st, m)[self.v["event"]["on"]] if self.v["event"] else 0

    def react(self, h, s, on, opens, p=0):
        """(figures, deeds) once the parties from p on have reacted in turn. A party that looks ahead knows what the others want and picks the deed that leaves it best once those after it have reacted."""
        if p == 3:
            return s, ()
        key = (s, on, opens, h[p:])
        got = self._memo.get(key)
        if got is None:
            got = self._memo[key] = self._react(h, s, on, opens, p)
        return got

    def _react(self, h, s, on, opens, p):
        open_ = opens[p]
        for bit, q, d in self.shut:
            if on & bit and q == p:
                open_ = tuple(x for x in open_ if x != d)
        if not open_:
            s2, rest = self.react(h, s, on, opens, p + 1)
            return s2, (None,) + rest
        own, agenda, (f, least) = h[p]
        a, e = agenda if s[f] >= least else own, self.effects[p]
        if self.v["ahead"][p]:
            top = None
            for d in open_:
                end, rest = self.react(h, move(s, e[d]), on, opens, p + 1)
                x = dot(a, end)
                if top is None or x > top[0]:
                    top = (x, end, (d,) + rest)
            return top[1], top[2]
        top = None
        for d in open_:
            s2 = move(s, e[d])
            x = dot(a, s2)
            if top is None or x > top[0]:
                top = (x, s2, d)
        s2, rest = self.react(h, top[1], on, opens, p + 1)
        return s2, (top[2],) + rest

    def step(self, h, st, m, hit=False, opens=None):
        """One round -> (state, deeds). hit: whether the event happened. opens: the deeds open to each party, if not those of the measure."""
        if st[2]:
            return st, (None, None, None)
        s, on = self.act(st, m), st[1]
        if hit:
            s = move(s, self.event)
        s, deeds = self.react(h, s, on, tuple(map(tuple, opens)) if opens else self.opens[m])
        for i, law in enumerate(self.v["laws"]):
            kind, a, *b = law["when"]
            if not on >> i & 1 and ((kind == "measure" and m == a) or (kind == "figure" and s[a] >= b[0]) or (kind == "deed" and deeds[a] == b[0])):
                on |= 1 << i  # in force from the next round on
        return (s, on, bool(self.v["tip"] and s[3] >= 10)), deeds

    def result(self, st):
        """What a state is worth to the polity. A world that has ended is worth less than any other."""
        return -20 if st[2] else dot(self.weights, st[0])


def again(w, v, h, st, m, hit, opens=None):
    """The checker's own round, from the wording: (figures, laws in force, ended) -> the same, with the deeds. Written apart from `World`."""
    figs, laws, over = dict(enumerate(st[0])), set(st[1]) if not isinstance(st[1], int) else {i for i in range(len(v["laws"])) if st[1] & (1 << i)}, st[2]
    if over:
        return st, (None,) * 3
    add = lambda now, d: {i: min(10, max(0, now[i] + d[i])) for i in now}
    for i in sorted(laws):
        if v["laws"][i]["then"][0] == "drift":
            figs = add(figs, v["laws"][i]["then"][1])
    if m is not None:
        brings = v["measures"][m]["do"]
        for i in sorted(laws):
            t = v["laws"][i]["then"]
            if t[0] == "wear" and t[1] == m:
                brings = t[2]
        figs = add(figs, brings)
    if hit:
        figs = add(figs, v["event"]["do"])
    opens = opens or v["measures"][m]["opens"]
    closed = {(t[1], t[2]) for t in (v["laws"][i]["then"] for i in laws) if t[0] == "shut"}

    def rest(now, p):
        """What the parties from p on do, each trying its deeds in the order listed."""
        if p > 2:
            return now, []
        own, agenda, (f, least) = h[p]
        aim, tries = agenda if now[f] >= least else own, []
        for d in opens[p]:
            if (p, d) not in closed:
                mid = add(now, w["effects"][p][d])
                seen = rest(mid, p + 1)[0] if v["ahead"][p] else mid
                tries.append((sum(aim[i] * seen[i] for i in I), d, mid))
        if not tries:
            end, others = rest(now, p + 1)
            return end, [None] + others
        value = max(t[0] for t in tries)
        _, d, mid = next(t for t in tries if t[0] == value)
        end, others = rest(mid, p + 1)
        return end, [d] + others

    figs, deeds = rest(figs, 0)
    for i, law in enumerate(v["laws"]):
        what = law["when"]
        if (what[0] == "measure" and what[1] == m) or (what[0] == "figure" and figs[what[1]] >= what[2]) or (what[0] == "deed" and deeds[what[1]] == what[2]):
            laws = laws | {i}
    return (tuple(figs[i] for i in I), frozenset(laws), v["tip"] and figs[3] == 10), tuple(deeds)


@functools.lru_cache(maxsize=64)
def _known(key):
    return minds(json.loads(key))


def known(w):
    """`minds`, remembered."""
    return _known(json.dumps({k: w.get(k) for k in ("z", "effects", "record", "said", "truth", "told")}, sort_keys=True))


def twin(w):
    """The same case with the aims told, the record and all else as they were: what hiding them costs is the difference. For calibration only."""
    return dict(w, told=True)


# ---- the words ----

def change(d):
    return ", ".join(f"{FIGURES[i]} {'+' if x > 0 else '−'}{abs(x)}" for i, x in enumerate(d) if x) or "no change"


def total(a):
    return " ".join(f"{'+' if x > 0 else '−'} {'' if abs(x) == 1 else str(abs(x)) + ' × '}{FIGURES[i]}" for i, x in enumerate(a) if x).removeprefix("+ ")


def figures(s):
    return ", ".join(f"{FIGURES[i]} {s[i]}" for i in I)


def code(p, d):
    return f"{'ABC'[p]}{d + 1}"


def codes(p, ds):
    return ", ".join(code(p, d) for d in ds)


def names(w):
    return [a["name"] for a in w["actors"]]


def tell(w, now):
    """The common part of every scenario: the opening, the figures as they stand (now), what each party can do, how it chooses, and all that is known of what it wants."""
    P, z, L = names(w), w["z"], w["z"]["hide"]
    out = engine.intro(w, positions=False) + ["", f"How things stand is told by four figures, each a whole number from 0 to 10: {figures(now)}. Whenever a change would take a figure below 0 or above 10, it stops there.", "",
          "What each party can do. On any occasion only some of these are open to it, and it does exactly one of them:"]
    out += [f"- {P[p]}: " + "; ".join(f"{code(p, d)} it {n} ({change(w['effects'][p][d])})" for d, n in enumerate(w["deeds"][p])) + "." for p in range(3)]
    out += ["", "How a party chooses. An aim is a sum over two different figures: one of them counts twice and the other once, and each is counted either for (+) or against (−), for example 2 × jobs − unrest. "
            "A party does the open deed that leaves the highest value of its aim right after it (the first listed of equals), starting from the figures as it finds them."]
    if L < 2:
        out += ["Each party has one aim, and it never changes."]
    else:
        out += ["Each party has two aims, which may by chance be the same. Its everyday aim is the one it lives by. Its agenda takes the place of the everyday aim whenever one certain figure, as the party finds it, is at or above a certain level (a whole number from 3 to 8). Each party has its own figure and level, and these never change; two parties may have the same."]
        t = lambda p, q: (f"{w['links'][p - 1].format(a=P[0], b=P[1], c=P[2])}, and {P[p]}'s agenda is about {P[q]}: it is either exactly {P[q]}'s everyday aim, or exactly {P[q]}'s agenda, or the exact opposite of one of these two (every + and − turned round). These four are equally likely, also where two of them come to the same aim.")
        out += [t(p, p - 1) for p in (1, 2) if linked(L, p)]
        if z["turn"]:
            when, about = span(z), [P[p] for p in (1, 2) if linked(L, p)]
            out += [f"The occasions in the record are numbered in order of time. Occasions with the same number took place at the same time, but each party faced figures of its own; some records end earlier. {f'At one of the occasions from {when[0]} to {when[-1]} (each equally likely)' if len(when) > 1 else f'At occasion {when[0]}'} things turned for all three parties at once, and from that occasion on they had new agendas. "
                    + ", and ".join([f"{P[p]}'s agenda was drawn anew from all possible aims (by chance it may have come out the same)" for p in range(3) if not linked(L, p)] + ([f"for {' and '.join(about)} it was settled anew which of the four {'their agendas are' if len(about) > 1 else 'its agenda is'}, counted from the aims the other party has from then on (this too may come out as before)"] if about else []))
                    + ". So a party that worked for another may since have worked against it. Everyday aims, and the figure and the level that bring an agenda into force, stayed as they were. The parties do not mention that anything changed; what they say below is about their aims as they are today. Nothing has turned since, and nothing will during what is asked below."]
    if L == 0:
        return out + ["", "What the parties want is known:"] + [f"- {P[p]}: its aim is {total(m[0])}." for p, m in enumerate(w["truth"])]
    if w.get("told"):
        out += ["", "What the parties want today is known:"] + [f"- {P[p]}: its {'aim' if L < 2 else 'everyday aim'} is {total(a)}" + ("" if L < 2 else f"; its agenda is {total(g)}, in force whenever {FIGURES[f]} is {t} or more") + "." for p, (a, g, (f, t)) in enumerate(w["truth"])]
    hidden = "what the parties want" + ("" if L < 2 else ", nor when an agenda is in force") + (", nor when things turned" if z["turn"] and len(span(z)) > 1 else "") + (", nor who tells the truth" if z["lies"] else "")
    out += [] if w.get("told") else ["", f"Nobody has told {w['polity']} {hidden}. Beforehand every possibility described here is equally likely, and what holds for one party says nothing about the others{', except where an agenda is said to be about another party' if any(linked(L, p) for p in range(3)) else ''}; what is known below rules out those that do not fit it. Those that are left keep their likelihoods relative to one another, and together they add up to certainty."]
    out += ["", "The record: the figures as the party found them, the deeds open to it, and what it did. On these occasions it acted alone, with nobody after it."]
    for p in range(3):
        out += [f"{P[p]}:"] + ["- " + (f"occasion {i + 1}: " if z["turn"] else "") + f"{figures(r['s'])}; open {codes(p, r['open'])}; did {code(p, r['did'])}" for i, r in enumerate(w["record"][p])]
    if z["asked"]:
        if z["lies"]:
            out += ["", f"What the parties said lately of their aims as they are today. Each has one manner of speaking and keeps to it: straight (all its answers are true), two-faced (what it tells {w['polity']} is untrue, what it tells another party is true) or false (all its answers are untrue). "
                    f"Talks are private: nobody else hears what is said in them, and of what the parties told one another {w['polity']} has only these letters, which reached it by chance."]
        else:
            out += ["", f"What the parties said when {w['polity']} asked each of them in private. All of it is true."]
        for p in range(3):
            for a in w["said"][p]:
                aim = f"{P[p]}'s own " + ("aim" if L < 2 else ["everyday aim", "agenda"][a["about"]])
                asks = {"counts": f"{FIGURES[a['f']]} counts at all in {aim}", "double": f"{FIGURES[a['f']]} counts twice in {aim}", "for": f"{aim} counts {FIGURES[a['f']]} for (+)"}[a["kind"]]
                out.append(f"- Asked " + (f"by {P[a['to']]}, in a letter that reached {w['polity']}," if a["to"] is not None else f"by {w['polity']}") + f" whether {asks}, {P[p]} said {'yes' if a['yes'] else 'no'}.")
    return out


def rules(w, v, rounds):
    """How a round goes, with all that can happen in it."""
    P, z = names(w), w["z"]
    out = [f"There {'is 1 round' if rounds == 1 else f'are {rounds} rounds'}. Each round goes as follows, every step starting from the figures the step before has left."]
    n = 1
    out.append(f"{n}. {w['polity']} takes exactly one of the measures below." + ("" if rounds == 1 else " A measure may be taken again in a later round."))
    if v["event"]:
        n += 1
        out.append(f"{n}. It may happen that {v['event']['name']}. The chance is 10 percent times the figure for {FIGURES[v['event']['on']]} at that moment. If it happens: {change(v['event']['do'])}.")
    n += 1
    out.append(f"{n}. {P[0]}, then {P[1]}, then {P[2]} each do one of the deeds that the measure opens to them." + ahead(w, v))
    if v["tip"]:
        out.append(f"If unrest stands at 10 at the end of a round, public order breaks down: nothing more is done, and the result is −20 whatever the other figures are.")
    if v["laws"]:
        out += ["", "Rules that come into force through what is done. Each is out of force at the start; once its condition is met it is in force from the next round on, for good."] + [f"- {law_text(w, x)}" for x in v["laws"]]
    return out


def ahead(w, v):
    P = names(w)
    who = [P[p] for p in range(3) if v["ahead"][p]]
    if not who:
        return ""
    return (f" {' and '.join(who)} {'has' if len(who) == 1 else 'have'} learned to look ahead: a party that looks ahead knows every other party's aims, agenda and trigger and how it chooses, and {'it picks' if len(who) == 1 else 'each of these picks'} the open deed that leaves the highest value of its aim "
            "once all those after it in the round have reacted (the first listed of equals), the aim being the one in force when it acts. The others look no further than their own deed.")


def law_text(w, law):
    P = names(w)
    kind, *arg = law["when"]
    when = {"measure": lambda: f"Once M{arg[0] + 1} has been taken", "figure": lambda: f"Once {FIGURES[arg[0]]} stands at {arg[1]} or more at the end of a round", "deed": lambda: f"Once {P[arg[0]]} has done {code(arg[0], arg[1])}"}[kind]()
    kind, *arg = law["then"]
    then = {"wear": lambda: f"people have learned to get round it, and M{arg[0] + 1} brings instead: {change(arg[1])}", "shut": lambda: f"{code(arg[0], arg[1])} is closed to {P[arg[0]]}",
            "drift": lambda: f"every round begins, before the measure, with this change: {change(arg[0])}"}[kind]()
    keep = " It opens the same deeds as before." if kind == "wear" and any(q.get("opens") for q in w.get("measures") or []) else ""
    return f"{when}, {then}.{keep}"


def menu(w, v):
    P = names(w)
    return ["", "Measures:"] + [f"- M{m + 1} ({v['names'][m]}): {change(q['do'])}. Opens " + "; ".join(f"to {P[p]} {codes(p, o)}" for p, o in enumerate(q["opens"])) + "." for m, q in enumerate(v["measures"])]


def averaged(w):
    return "" if w["z"]["hide"] == 0 or w.get("told") else " Where what is known leaves more than one possibility for what the parties want, this is averaged over all that are left, each by how likely it is."


# ---- scoring ----

def share(value, zero, one):
    """How far a value lies on the way from zero to one, 0 to 1."""
    if one <= zero:
        return 0.0
    r = float((value - zero) / (one - zero))
    return 1.0 if r > 1 - 1e-9 else 0.0 if r < 1e-9 else r


def named(final, key):
    """The part of an answer under `key`, or None."""
    return get(obj(final), key)


def number(x, letter, n):
    """"M3" -> 2, for a letter with a number from 1 to n; None for anything else."""
    x = x.strip().upper() if isinstance(x, str) else ""
    return int(x[len(letter):]) - 1 if x.startswith(letter) and x[len(letter):].isdigit() and 1 <= int(x[len(letter):]) <= n else None


# ---- situations: what would a party do? ----

def situations(rng, w, H, n=2):
    """n situations for each party that what is known goes some way to settle, and that no short way of reading the party gets right too often. None if none are found."""
    short = list(readers(w).values())
    out = []
    for p in range(3):
        got = []
        for _ in range(60):
            s, o = tuple(rng.randint(1, 9) for _ in I), sorted(rng.sample(range(8), 4))
            c = odds(H, lambda h: does(w, p, s, o, h[p]))
            top = max(c.values())
            miss = sum(c.get(does(w, p, s, o, r[0][1][p]), 0) < top for r in short)
            if top >= Fraction(1, 2) and list(c.values()).count(top) == 1 and (not short or miss == len(short) or (len(got) and miss)):
                got.append({"party": p, "s": s, "open": o})
                if len(got) == n:
                    break
        if len(got) < n:
            return None
        out += got
    return rng.sample(out, len(out))


def situation_value(w, H, q, d):
    return odds(H, lambda h: does(w, q["party"], q["s"], q["open"], h[q["party"]])).get(d, Fraction(0))


def situation_text(w, qs):
    P = names(w)
    return [f"{'abcdefgh'[i]}) {P[q['party']]} finds {figures(q['s'])}; open {codes(q['party'], q['open'])}" for i, q in enumerate(qs)]


def situation_score(w, H, qs, answer):
    """The mean over the situations of how far the chance of the deed named lies from an even guess to the likeliest."""
    if not isinstance(answer, list) or len(answer) != len(qs):
        return 0.0
    out = 0.0
    for q, x in zip(qs, answer):
        c = odds(H, lambda h: does(w, q["party"], q["s"], q["open"], h[q["party"]]))
        d = number(x, "ABC"[q["party"]], 8)
        if d in q["open"]:
            out += share(c.get(d, Fraction(0)), Fraction(1, 4), max(c.values()))
    return out / len(qs)


def situation_best(w, H, qs):
    out = []
    for q in qs:
        c = odds(H, lambda h: does(w, q["party"], q["s"], q["open"], h[q["party"]]))
        out.append(code(q["party"], max(c, key=lambda d: (c[d], -d))))
    return out
