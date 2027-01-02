"""timing: act now or find out first, and what to find out?

The polity takes one measure that cannot be undone. It may take it now, or hold tests first: put a party on trial in a made-up situation and see
which deed it does, or ask it one more question, which it answers in its own manner of speaking. Every test has a price and takes a round of waiting
in which the figures drift and rules may come into force. Then the measure is taken and the parties react (`society`). The first part asks for the
plan: which test first, if any, and for every outcome what to do next. The second asks how likely some outcomes are, one of them after another test
has come out in a stated way, and which single test is most worth its price.

A plan is worth what it brings on average over every set of aims that fits what is known and over the event, less the prices paid. 0 is the measure
that somebody takes at once who gives every party the one aim that explains most of its record (where the parties have one aim: who reckons with no reactions), 1 the
best plan there is. A percentage loses with its squared distance from the right one; 0 is the better of two blind guesses (50, and an even share for each
outcome), 1 the right figure. The single test: 0 is what the tests on offer bring on average, 1 the best of them. "Find out first" is right in two cases of three.

Solver: a table of results by number of waits, measure and set of aims, then down the tree of tests, splitting the sets of aims by outcome.
Checker: `society.brute` and `society.again`, the tests played afresh, the notes that can have been made (which test gave what, in any order)
valued from the fullest back to the empty one, and the plan printed walked through for every set of aims by itself.
"""
import functools
import json
import sys
from fractions import Fraction
from itertools import combinations, product

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "timing"
_ROWS = {  # measures, rounds after the measure, tests on offer, most tests in a plan, outcomes asked for, occasions left out of each party's record (this type is about sparse records)
    1: (3, 1, 2, 1, 2, (0, 0, 0)), 2: (4, 1, 3, 1, 2, (1, 1, 1)), 3: (4, 1, 3, 1, 2, (1, 1, 1)), 4: (5, 1, 4, 2, 3, (0, 0, 0)), 5: (4, 1, 4, 2, 3, (1, 1, 1)), 6: (5, 1, 5, 2, 3, (1, 1, 1)),
    7: (4, 1, 5, 2, 3, (0, 1, 1)), 8: (4, 1, 5, 2, 3, (0, 1, 1)), 9: (3, 1, 3, 2, 2, (0, 1, 1)), 10: (3, 1, 3, 2, 2, (0, 1, 1)), 11: (3, 1, 3, 2, 2, (0, 1, 1))}
LEVELS = {x: dict(z, cap=400 if x < 9 else 100, **dict(zip(("k", "rounds", "tests", "most", "ask", "cut"), _ROWS[x]))) for x, z in so.LEAN.items()}


# ---- tests ----

def _sees(w, T, h):
    """The outcome of test T if the parties want h: the code of the deed done, or yes or no."""
    p = T["party"]
    if "open" in T:
        return so.code(p, so.does(w, p, T["s"], T["open"], h[p]))
    marks = [(so._true(h[p], a["about"], a["kind"], a["f"]) == a["yes"], a["to"]) for a in w["said"][p]]
    # with an answer to the polity and one to another party only one manner fits; none fits aims that somebody has misread (`readers`), who then takes the party to be straight
    manner = next((m for m in (range(3) if w["z"]["lies"] else (0,)) if all(ok == so._honest(m, to) for ok, to in marks)), 0)
    return "yes" if so._true(h[p], T["about"], T["kind"], T["f"]) == so._honest(manner, None) else "no"


def _offers(T):
    """All outcomes the test can have as far as its wording goes."""
    return [so.code(T["party"], d) for d in T["open"]] if "open" in T else ["yes", "no"]


def _candidate(rng, w):
    p = rng.randrange(3)
    if w["z"]["asked"] and rng.random() < 0.4:
        gone = {(a["about"], a["kind"], a["f"]) for a in w["said"][p]}
        about, kind, f = rng.choice([t for about in ((0, 1) if w["z"]["hide"] >= 2 else (0,)) for kind in ("counts", "double", "for") for f in so.I if (t := (about, kind, f)) not in gone])
        return {"party": p, "about": about, "kind": kind, "f": f}
    return {"party": p, "s": [rng.randint(1, 9) for _ in so.I], "open": sorted(rng.sample(range(8), rng.choice([2, 3, 3])))}


# ---- what a plan is worth ----

def _world(w):
    """The world with one more measure, the last: to wait. It brings the drift and opens nothing."""
    return so.World(w, dict(w, measures=w["measures"] + [{"do": w["drift"], "opens": [[], [], []]}]))


def _waits(w, W, h):
    """The state of the world after 0, 1, ... rounds of waiting. The same whatever the parties want."""
    out = [so.start(w["start"])]
    for _ in range(w["z"]["most"]):
        out.append(W.step(h, out[-1], len(w["measures"]))[0])
    return out


def _result(W, h, st, m, n):
    """10 ** n times the average result over the event, with measure m in force for the n rounds left."""
    if not n or st[2]:
        return W.result(st) * 10 ** n
    c = W.chance(st, m)
    return sum(x * _result(W, h, W.step(h, st, m, hit)[0], m, n - 1) for hit, x in ((True, c), (False, 10 - c)) if x)


class Case:
    """The tables a plan is valued from: results by waits, measure and set of aims, and what every test shows for each of these."""

    def __init__(self, w, H, W=None):
        W = W or _world(w)
        self.n, self.most, self.scale, self.all = [k for k, _ in H], w["z"]["most"], 10 ** w["z"]["rounds"], range(len(H))
        self.mass, self.minds, waits = sum(self.n) * self.scale, [h for _, h in H], _waits(w, W, H[0][1])
        self.value = functools.lru_cache(None)(lambda t: [[k * _result(W, h, waits[t], m, w["z"]["rounds"]) for k, h in H] for m in range(len(w["measures"]))])  # after t waits, by measure

    def offer(self, w, tests, sees=None):
        self.price, self.sees = [T["price"] for T in tests], sees or [[_sees(w, T, h) for h in self.minds] for T in tests]
        return self

    def menu(self, ms):
        """The same with only the measures ms on offer."""
        out = object.__new__(Case)
        out.__dict__.update(self.__dict__, value=functools.lru_cache(None)(lambda t: [self.value(t)[m] for m in ms]))
        return out

    def split(self, j, ids):
        """{outcome of test j: the sets of aims in ids that lead to it}"""
        out = {}
        for i in ids:
            out.setdefault(self.sees[j][i], []).append(i)
        return dict(sorted(out.items()))

    def measure(self, ids, t):
        """[value of each measure after t waits], over the sets of aims in ids."""
        return [sum([v[i] for i in ids]) for v in self.value(t)]

    def go(self, ids, used=(), plan=None, first=None):
        """(value, plan) from here on, the tests in `used` having left the sets of aims `ids`. plan: one to be followed instead of the best (ValueError if it cannot be).
        first: "now" or "test", what the plan has to start with."""
        top, tests = None, [j for j in range(len(self.price)) if j not in used] if len(used) < self.most else []
        if isinstance(plan, dict):
            j, then = so.number(plan.get("test"), "T", len(self.price)), plan.get("then")
            if j not in tests or not isinstance(then, dict):
                raise ValueError
            tests, plans = [j], {str(o).strip().lower(): q for o, q in then.items()}
        elif plan is not None or first != "test":
            v, m = self.measure(ids, len(used)), so.number(plan, "M", len(self.value(0))) if plan is not None else None
            if plan is not None and m is None:
                raise ValueError
            m = v.index(max(v)) if m is None else m
            top = v[m], f"M{m + 1}"
        if (plan is None and first != "now") or isinstance(plan, dict):
            for j in tests:
                parts = self.split(j, ids)
                if plan and any(plans.get(o.lower()) is None for o in parts):
                    raise ValueError
                ends = {o: self.go(x, used + (j,), plans[o.lower()] if plan else None) for o, x in parts.items()}
                value = sum(e[0] for e in ends.values()) - self.price[j] * self.scale * sum([self.n[i] for i in ids])
                if top is None or value > top[0]:
                    top = value, {"test": f"T{j + 1}", "then": {o: e[1] for o, e in ends.items()}}
        return top

    def worth(self, plan=None, first=None):
        v, p = self.go(self.all, (), plan, first)
        return Fraction(v, self.mass), p

    def patient(self):
        """The best that can be had by waiting out the cheapest tests, or none, and taking one measure whatever they show."""
        return max(Fraction(max(self.measure(self.all, t)), self.mass) - sum(sorted(self.price)[:t]) for t in range(self.most + 1))

    def single(self):
        """What each test brings if it alone is held, followed by the best measure for its outcome."""
        return [Fraction(sum(max(self.measure(x, 1)) for x in self.split(j, self.all).values()), self.mass) - c for j, c in enumerate(self.price)]

    def chance(self, j, o, given=None):
        ids = [i for i in self.all if given is None or self.sees[given[0]][i] == given[1]]
        return Fraction(sum(self.n[i] for i in ids if self.sees[j][i] == o), sum(self.n[i] for i in ids) or 1)


def _at_once(w, H, bare=False):
    """What each measure seems to bring, taken now, to somebody who takes H for what the parties want. bare: to somebody who reckons with no reactions at all."""
    v = dict(w, z=dict(w["z"], most=0), measures=[dict(q, opens=[[], [], []]) if bare else q for q in w["measures"]])
    return Case(v, H).measure(range(len(H)), 0)


def _spread(w, plan):
    """The plan of somebody who is sure of every outcome, made to hold whatever the outcome."""
    return plan if isinstance(plan, str) else {"test": plan["test"], "then": {o: _spread(w, q) for q in plan["then"].values() for o in _offers(w["tests"][so.number(plan["test"], "T", len(w["tests"]))])}}


@functools.lru_cache(maxsize=16)
def _kept(key):
    w = json.loads(key)
    return Case(w, so.known(w)).offer(w, w["tests"])


def _case(w):
    """The tables of a finished scenario, remembered."""
    return _kept(json.dumps({k: w.get(k) for k in ("z", "effects", "record", "said", "truth", "told", "measures", "event", "laws", "ahead", "tip", "start", "drift", "weights", "tests")}, sort_keys=True))


# ---- which cases are kept ----

def draw(rng, level, arch):
    w = so.people(rng, arch, level, dial=so.LEAN)
    z = w["z"] = dict(LEVELS[level])
    w["record"] = [r[:len(r) - c] for r, c in zip(w["record"], z["cut"])]
    z["rows"] = [len(r) for r in w["record"]]
    H = so.known(w)
    if H is None:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    want = "now" if arch["lot"] < 1 / 3 else "test"
    short, few = list(so.readers(w).values()), _sample(H, 20)
    slack, pool = 0.1 if len(few) < len(H) else 0, _pool(rng, w, H)
    if not pool:
        return None
    seen = [[_sees(w, T, h) for _, h in few] for T in pool]
    for _ in range(10):
        # more measures are drawn than are put on the menu, and a menu is sought on which the choice matters
        w.update(so.moves(rng, w, z["k"] + 4, z["laws"]), start=[rng.randint(3, 7) for _ in so.I], drift=[rng.choice([-1, -1, 0, 0, 1]) for _ in so.I])
        W = _world(w)
        if not any(w["drift"]) or _waits(w, W, H[0][1])[-1][2]:  # waiting alone never brings the breakdown
            continue
        now, seem = Case(dict(w, z=dict(z, most=0)), few, W), [_at_once(w, r) for r in short] + [_at_once(w, H[:1], True)]
        worn = {x["then"][1] for x in w["laws"] if x["then"][0] == "wear"}
        menus = [ms for ms in combinations(range(z["k"] + 4), z["k"]) if worn <= set(ms)]
        menus = [ms for ms in rng.sample(menus, len(menus)) if _matters(now, seem, ms, want, slack, level)][:3]
        C = Case(w, few, W).offer(w, [dict(T, price=0) for T in pool], seen) if menus else None
        for ms in menus:
            v = dict(w, measures=[w["measures"][m] for m in ms], names=[w["names"][m] for m in ms], laws=[_moved(x, ms) for x in w["laws"]])
            v["zero"], *v["ways"] = [f"M{1 + max(range(len(ms)), key=lambda i: x[ms[i]])}" for x in seem]
            if _offer(rng, v, C.menu(ms), pool, seen, short, want, slack):
                C2 = Case(v, H).offer(v, v["tests"])
                v["asked"] = _ask(rng, v, C2, short) if _fine(v, C2, short, want, 0) else None
                if v["asked"]:
                    v["plan"] = C2.worth()[1]
                    return v
    return None


def _sample(H, n):
    """n sets of aims at even distances through H, by weight: most cases are settled on these alone, at a fraction of the work."""
    if len(H) <= 2 * n:
        return H
    marks, out, past = [(2 * i + 1) * sum(k for k, _ in H) / (2 * n) for i in range(n)], [], 0
    for k, h in H:
        past += k
        hits = sum(m < past for m in marks)
        marks = marks[hits:]
        out += [(hits, h)] * (hits > 0)
    return out


def _moved(law, ms):
    """The law with the numbers of the measures as they are on the menu ms."""
    (kind, a, *b), then = law["when"], law["then"]
    return {"when": [kind, ms.index(a) if kind == "measure" else a, *b], "then": [then[0], ms.index(then[1]), then[2]] if then[0] == "wear" else then}


def _matters(C, seem, ms, want, slack, level):
    """Whether on the menu ms it matters what is done now (or, where a test is to come first, what is known), and short ways to choose now fail."""
    v = C.measure(C.all, 0)
    now, (zero, *ways) = max(v[m] for m in ms), [v[max(ms, key=lambda m: x[m])] for x in seem]
    one = now if want == "now" else sum(max(C.value(0)[m][i] for m in ms) for i in C.all)
    return one - zero >= (3 - 5 * slack) * C.mass and (level < 5 or all(so.share(x, zero, one) <= 0.6 + slack for x in ways)) and (level == 1 or want == "now" or so.share(now, zero, one) <= 0.7)


def _offer(rng, w, C, pool, seen, short, want, slack):
    """Puts tests on offer, some of them telling, with which the case is worth asking. False if none are found."""
    gain = C.offer(w, [dict(T, price=0) for T in pool], seen).single()
    telling = sorted(range(len(pool)), key=lambda j: -gain[j])[:5]
    for _ in range(30):
        ids = rng.sample(telling, 2 if want == "test" else 1)
        ids += rng.sample([j for j in range(len(pool)) if j not in ids], w["z"]["tests"] - len(ids))
        rng.shuffle(ids)
        w["tests"] = [dict(pool[i], price=rng.randint(1, 3)) for i in ids]
        if _fine(w, C.offer(w, w["tests"], [seen[i] for i in ids]), short, want, slack):
            return True
    return False


def _pool(rng, w, H):
    """Tests to choose from, all different; from point 2 on none whose outcome is as good as known. None if there are too few."""
    out = []
    for _ in range(60):
        T = _candidate(rng, w)
        if T not in out and (w["x"] == 1 or max(so.odds(H, lambda h: _sees(w, T, h)).values()) <= Fraction(9, 10)):
            out.append(T)
            if len(out) == 16:
                break
    return out if len(out) >= 2 * w["z"]["tests"] else None


def _fine(w, C, short, want, slack):
    """Whether the choice matters, the best plan begins as wanted, and short ways fail."""
    single, hard = C.single(), w["x"] >= 5
    mean, top = sum(single) / len(single), max(single)
    if top - mean < 0.5 - slack or (w["x"] > 1 and so.share(single[C.price.index(min(C.price))], mean, top) > 0.6 + slack):
        return False
    now, zero = C.worth(first="now")[0], C.worth(w["zero"])[0]
    if w["x"] > 1 and (so.share(top, zero, now) > 0.75 + slack if want == "now" else top < now - 0.5 or top - zero < 1.5):  # seen at a glance, before the tables for more waits are made
        return False
    test = C.worth(first="test")[0]
    one = max(now, test)
    if one - zero < 3 - 5 * slack or so.share(*((now, zero, one) if want == "test" else (test, zero, one))) > 0.75 + slack:
        return False
    if w["x"] > 1 and want == "test" and so.share(C.patient(), zero, one) > 0.75 + slack:
        return False
    if not hard:
        return True
    ways = w["ways"] + [_spread(w, Case(w, r).offer(w, w["tests"]).worth()[1]) for r in short]
    return all(so.share(C.worth(p)[0], zero, one) <= 0.6 + slack for p in ways)


def _ask(rng, w, C, short):
    """The outcomes whose chances are asked for: [test, outcome, None or [test held before, its outcome]], the last of three after another test. None if there are none that fit."""
    tests, n = w["tests"], w["z"]["ask"]
    reads = [Case(w, r).offer(w, tests) for r in short]
    all_ = [[j, o, None] for j, T in enumerate(tests) for o in _offers(T)]
    right = {str(q): C.chance(*q) for q in all_}
    clear = lambda q: w["x"] == 1 or (0.04 <= right[str(q)] <= 0.96 and abs(right[str(q)] - _even(w, q, right[str(q)])) >= 0.15)
    plain, after = [q for q in all_ if clear(q)], []
    for i, oi, _ in all_ if n > 2 else []:
        for j, o, _ in all_:
            if i != j and right[str([i, oi, None])] >= 0.15:
                q = [j, o, [i, oi]]
                right[str(q)] = C.chance(*q)
                after += [q] * (clear(q) and abs(right[str(q)] - right[str([j, o, None])]) >= 0.1)
    if len({q[0] for q in plain}) < 2 or (n > 2 and not after):
        return None
    for _ in range(60):
        out = rng.sample(plain, 2) + ([rng.choice(after)] if n > 2 else [])
        if out[0][0] != out[1][0] and (right[str(out[0])] > 0.5) != (right[str(out[1])] > 0.5) and (w["x"] < 5 or all(sum(_near(w, q, right[str(q)], 100 * r.chance(*q[:2])) for q in out) <= 0.5 * n for r in reads)):
            return out
    return None


def _even(w, q, p):
    """The nearer to p of two blind guesses: one half, and an even share for each outcome of the test."""
    return min(Fraction(1, 2), Fraction(1, len(_offers(w["tests"][q[0]]))), key=lambda e: abs(e - p))


def _near(w, q, p, x):
    """What x percent earns for q, whose chance is p: 1 within one point of it, else less with the squared distance, 0 from the blind guess on."""
    off = abs(float(x) / 100 - float(p))
    return 1.0 if off <= 0.01 + 1e-9 else max(0.0, 1 - (off / float(abs(p - _even(w, q, p)))) ** 2)


# ---- solver and checker ----

def solve(w):
    C = _case(w)
    return {"best": str(C.worth()[0]), "zero": str(C.worth(w["zero"])[0]), "chance": [str(C.chance(*q)) for q in w["asked"]], "single": [str(x) for x in C.single()]}


def check(w):
    """The same from the wording. None if the plan printed is not a best one."""
    H, k, n, most, tests = so.brute(w), len(w["measures"]), w["z"]["rounds"], w["z"]["most"], w["tests"]
    mass, shut = sum(x for x, _ in H), [[], [], []]
    v = dict(w, measures=[*w["measures"], {"do": w["drift"], "opens": shut}])
    past = [(tuple(w["start"]), frozenset(), False)]
    while len(past) <= most:
        past.append(so.again(w, v, H[0][1], past[-1], k, False)[0])

    def outcome(T, h):
        own, agenda, (f, t) = h[T["party"]]
        if "open" in T:
            a = agenda if T["s"][f] >= t else own
            ends = [sum(a[i] * min(10, max(0, T["s"][i] + w["effects"][T["party"]][d][i])) for i in so.I) for d in T["open"]]
            return f"{'ABC'[T['party']]}{T['open'][ends.index(max(ends))] + 1}"
        fact = lambda q: {"counts": (agenda if q["about"] else own)[q["f"]] != 0, "double": abs((agenda if q["about"] else own)[q["f"]]) == 2, "for": (agenda if q["about"] else own)[q["f"]] > 0}[q["kind"]]
        for true_here, true_there in ((True, True), (False, True), (False, False)) if w["z"]["lies"] else ((True, True),):
            if all(q["yes"] == (fact(q) if (true_here if q["to"] is None else true_there) else not fact(q)) for q in w["said"][T["party"]]):
                return "yes" if fact(T) == true_here else "no"

    level = functools.lru_cache(None)(lambda st, m: so.again(w, v, H[0][1], st, m, False, shut)[0][0][w["event"]["on"]])  # the figure the event goes by, once the measure has brought its change

    def result(h, st, m):
        """Average over every way the event can fall out in the rounds with the measure."""
        total, live = Fraction(0), functools.lru_cache(None)(lambda now, hit: so.again(w, v, h, now, m, hit)[0])
        for hits in product((True, False), repeat=n) if w["event"] else [(False,) * n]:
            now, c = st, Fraction(1)
            for hit in hits:
                if w["event"]:
                    x = Fraction(1, 2) if now[2] else Fraction(level(now, m), 10)
                    c *= x if hit else 1 - x
                    if not c:
                        break
                now = live(now, hit)
            total += c and c * (-20 if now[2] else sum(a * b for a, b in zip(w["weights"], now[0])))
        return total

    shows = [[outcome(T, h) for T in tests] for _, h in H]
    brings = [[[x * result(h, st, m) for m in range(k)] for st in past] for x, h in H]  # by set of aims, waits and measure
    acts = lambda ids, t: max(sum(brings[i][t][m] for i in ids) for m in range(k))
    best, groups = {}, {}
    for held in range(most, -1, -1):  # from the fullest notes back to the empty ones
        for which in combinations(range(len(tests)), held):
            rows = {}
            for i, s in enumerate(shows):
                rows.setdefault(frozenset((j, s[j]) for j in which), []).append(i)
            for notes, ids in rows.items():
                groups[notes] = ids
                more = [sum(best[notes | {(j, o)}] for o in {shows[i][j] for i in ids}) - T["price"] * sum(H[i][0] for i in ids) for j, T in enumerate(tests) if j not in which] if held < most else []
                best[notes] = max([acts(ids, held), *more])

    def follow(plan):
        total = Fraction(0)
        for i, (x, _) in enumerate(H):
            at, held = plan, []
            while isinstance(at, dict):
                held.append(int(at["test"][1:]) - 1)
                at = at["then"][shows[i][held[-1]]]
            total += brings[i][len(held)][int(at[1:]) - 1] - x * sum(tests[j]["price"] for j in held)
        return total

    def chance(j, o, given):
        ids = [i for i in range(len(H)) if given is None or shows[i][given[0]] == given[1]]
        return Fraction(sum(H[i][0] for i in ids if shows[i][j] == o), sum(H[i][0] for i in ids) or 1)

    if follow(w["plan"]) != best[frozenset()]:
        return None
    return {"best": str(best[frozenset()] / mass), "zero": str(follow(w["zero"]) / mass), "chance": [str(chance(*q)) for q in w["asked"]],
            "single": [str(sum(acts(ids, 1) for notes, ids in groups.items() if len(notes) == 1 and dict(notes).get(j)) / mass - T["price"]) for j, T in enumerate(tests)]}


# ---- the words ----

def _times(n):
    return ["no", "one", "two", "three"][n]


def _test_text(w, T):
    P = so.names(w)[T["party"]]
    if "open" in T:
        return f"trial of {P}, which finds {so.figures(T['s'])}; open {so.codes(T['party'], T['open'])}"
    aim, f = f"{P}'s own " + ("aim" if w["z"]["hide"] < 2 else ["everyday aim", "agenda"][T["about"]]), so.FIGURES[T["f"]]
    return f"question to {P}: whether " + {"counts": f"{f} counts at all in {aim}", "double": f"{f} counts twice in {aim}", "for": f"{aim} counts {f} for (+)"}[T["kind"]]


def render(w):
    X, z, n, asks = w["polity"], w["z"], w["z"]["rounds"], any("open" not in T for T in w["tests"])
    out = so.tell(w, w["start"]) + ["", f"The decision. {X} takes one of the measures below, once and for all. It may take it now, or first find out more by holding "
           + ("one of the tests below, and choose the measure by the outcome." if z["most"] == 1 else f"tests, one after the other, none twice and at most {_times(z['most'])} in all, deciding after each outcome how to go on.")]
    out += ["", f"Tests. In a trial a party is put before a made-up situation, alone and with nobody after it: it finds the figures stated and does one of the deeds stated as open, chosen as always" + (", by its aims as they are today. " if z["turn"] else ". ")
            + ("A question is put in private, and the party answers yes or no" + (", in its manner of speaking. " if z["lies"] else ", truthfully. ") if asks else "")
            + "Tests change none of the real figures" + (", do not count as something done for the rules below and are not touched by them" if w["laws"] else "") + ". No party acts differently because it is tested.",
            f"Every test has a price, which comes off the result, and takes one round of waiting: {X} holds the test and learns the outcome, and then the figures change by themselves: {so.change(w['drift'])}. In such a round no measure is taken, no party does a deed" + (" and no event happens." if w["event"] else ".")]
    out += [f"- T{j + 1} (price {T['price']}): {_test_text(w, T)}." for j, T in enumerate(w["tests"])]
    first, _, *rest = so.rules(w, w, n)
    out += ["", f"The measure. {X} takes it as soon as it holds no further test, starting from the figures as they then stand. " + first, "1. The measure brings its change" + ("." if n == 1 else " (the same measure in every round).")] + rest
    if w["laws"]:
        out.append("A round of waiting counts as a round for these rules: a condition on the figures can be met at its end, and a change that begins every round comes in it too.")
    out += so.menu(w, w)
    return "\n".join(out + ["", f"The result is counted once, after the last round: {so.total(w['weights'])}, in {w['unit']}. Then the prices of the tests held come off" + (", also after a breakdown." if w["tip"] else ".")])


def questions(w, ans):
    X, z, tests, most = w["polity"], w["z"], w["tests"], w["z"]["most"]
    tell = lambda j, o: f"{so.names(w)[tests[j]['party']]} {'does' if 'open' in tests[j] else 'says'} {o} in T{j + 1}"
    top = f"highest {'average ' if z['hide'] or w['event'] else ''}result"
    q = [f"Question. (1) What should {X} do? A plan is a measure, or a test with what to do next for each outcome, which is again a plan" + (" (here a measure)" if most == 1 else f" (at most {_times(most)} tests on any way through it, none twice)")
         + f". Which plan has the {top}, prices taken off{', the event being as likely in each round as stated' if w['event'] else ''}?{so.averaged(w)} Credit grows with what a plan brings, so a good plan that is not the best may earn part.",
         'Write a measure as "M<number>" and a test as {"test": "T<number>", "then": {"<outcome>": <plan>, ...}}; an outcome is the deed done (such as "A1"), "yes" or "no". Outcomes that what is known rules out may be left out; if any other is missing, the plan earns nothing.',
         "(2) By what is known now, how likely is each of these, in percent from 0 to 100? A figure within one point of the right one counts in full." + (" A figure earns more the nearer it is to the right one, and nothing if it is no nearer than a blind guess." if z["hide"] else "")]
    q += [f"{'abc'[i]}) {tell(j, o)}" + ("" if g is None else f", if T{g[0] + 1} was held before and {tell(*g)}") + "." for i, (j, o, g) in enumerate(w["asked"])]
    q.append(f"Then suppose that {X} has to hold exactly one test, now, and then takes the measure that is best{' on average' if z['hide'] or w['event'] else ''} for its outcome. Which test gives the {top}, its price taken off?")
    q.append("The two parts count the same, and so do the questions within (2). End with a last line in exactly this form: FINAL: {\"plan\": <plan>, \"percent\": [" + ", ".join(f"<number for {'abc'[i]}>" for i in range(len(w["asked"]))) + "], \"test\": \"T<number>\"}")
    single = [Fraction(x) for x in ans["single"]]
    final = {"plan": w["plan"], "percent": [round(100 * Fraction(c)) for c in ans["chance"]], "test": f"T{single.index(max(single)) + 1}"}
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(final), "w": w}]


# ---- scoring ----

def parts(question, final):
    """{part: 0 to 1}."""
    w, a, out = question["w"], question["answer"], {}
    try:
        out["plan"] = so.share(_case(w).worth(so.named(final, "plan") or "")[0], Fraction(a["zero"]), Fraction(a["best"]))
    except ValueError:
        out["plan"] = 0.0
    said = so.named(final, "percent")
    said = said if isinstance(said, list) and len(said) == len(w["asked"]) else []  # a list of another length answers nothing
    for i, (q, c) in enumerate(zip(w["asked"], a["chance"])):
        try:
            x = float(str(said[i]).strip().rstrip("%"))
            out[f"percent {'abc'[i]}"] = _near(w, q, Fraction(c), x) if 0 <= x <= 100 and not isinstance(said[i], bool) else 0.0
        except (ValueError, TypeError, IndexError, KeyError):
            out[f"percent {'abc'[i]}"] = 0.0
    single, j = [Fraction(x) for x in a["single"]], so.number(so.named(final, "test"), "T", len(w["tests"]))
    out["test"] = 0.0 if j is None else so.share(single[j], sum(single) / len(single), max(single))
    return out


def score(question, final):
    """Half for the plan, half for the chances and the single test."""
    p = parts(question, final)
    rest = [v for k, v in p.items() if k != "plan"]
    r = (p["plan"] + sum(rest) / len(rest)) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    k, tests, most = len(w["measures"]), w["tests"], w["z"]["most"]
    if kind == "do_nothing":
        return {"plan": "M1", "percent": [50] * len(w["asked"]), "test": "T1"}
    if kind == "random":
        def plan(used=()):
            j = rng.randrange(-1, len(tests)) if len(used) < most else -1
            return f"M{rng.randint(1, k)}" if j < 0 or j in used else {"test": f"T{j + 1}", "then": {o: plan(used + (j,)) for o in _offers(tests[j])}}
        return {"plan": plan(), "percent": [rng.randint(0, 100) for _ in w["asked"]], "test": f"T{rng.randint(1, len(tests))}"}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        C = Case(w, so.readers(w)["single"]).offer(w, tests)
        single = C.single()
        return {"plan": _spread(w, C.worth()[1]), "percent": [round(100 * C.chance(*x[:2])) for x in w["asked"]], "test": f"T{single.index(max(single)) + 1}"}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
