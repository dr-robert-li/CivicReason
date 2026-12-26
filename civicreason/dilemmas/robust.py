"""robust: which course holds up when the parties react for reasons of their own?

The polity takes a measure in every round, an event may follow, and the parties react in turn (`society`). A plan names the measure of the
first round and what to do after it, depending on whether the event happened. Which plan is best depends on the test: the average over the ways
the event can fall out, or the worst of them; that test is a value choice, so both are asked. The second part asks what each party would do in
situations that have not come up yet. What the parties want is known only as far as the dial of `society` lets it be.

A plan is worth what it brings on average over every set of aims that fits what is known; 0 is the best plan of somebody who reckons with no reactions,
1 the best plan there is. Solver: down the tree of measures and events, all sets of aims side by side. Checker: `society.brute` and
`society.again`, every plan of the last round tried under every history on its own.
"""
import json
import sys
from fractions import Fraction

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "robust"
LEVELS = {x: dict(z, tests=["average"] + ["worst"] * z["event"], ask=2 if x < 9 else 1, opens=4 if x < 9 else 3) for x, z in so.LEAN.items()}


def _go(W, test, n, states, plan=None, sight=None):
    """(value, plan) from here on with n rounds left. states: [(weight, minds, state)], the weight carrying the chance of the events so far (test average).
    plan: a plan to be followed instead of the best one. sight: choose as somebody who looks only that many rounds ahead."""
    if not n:
        return sum(k * W.result(st) for k, _, st in states), None
    top = None
    for m in range(len(W.do)) if plan is None else [plan if n == 1 else plan[0]]:
        ends = [_go(W, test, n - 1, s, None if plan is None or n == 1 else plan[1 + i], sight) for i, s in enumerate(_ways(W, test, states, m))]
        value = (min if test == "worst" else sum)(e[0] for e in ends)
        mark = value if sight is None or n <= sight else (min if test == "worst" else sum)(_go(W, test, sight - 1, s)[0] for s in _ways(W, test, states, m))
        if top is None or mark > top[0]:
            top = (mark, value, m if n == 1 else (m, ends[0][1], ends[-1][1]))
    return top[1], top[2]


def _ways(W, test, states, m):
    """What measure m leads to if the event happens and if it does not (without an event: the one way)."""
    if not W.event:
        return [[(k, h, W.step(h, st, m)[0]) for k, h, st in states]]
    if test == "worst":
        return [[(k, h, W.step(h, st, m, hit)[0]) for k, h, st in states] for hit in (True, False)]
    c = [W.chance(st, m) for _, _, st in states]
    return [[(k * (x if hit else 10 - x), h, W.step(h, st, m, hit)[0]) for (k, h, st), x in zip(states, c) if x != (0 if hit else 10)] for hit in (True, False)]


def _worth(w, H, test, plan=None, sight=None, W=None):
    """(value as a whole fraction, plan): of the best plan, of a plan given, or of the plan a short-sighted planner makes."""
    n = w["z"]["rounds"]
    v, p = _go(W or so.World(w), test, n, [(k, h, so.start(w["start"])) for k, h in H], plan, sight)
    return Fraction(v, sum(k for k, _ in H) * (10 ** n if test == "average" and w["event"] else 1)), p


def _blind(w, test):
    """The best plan of somebody who reckons with no reactions at all."""
    v = dict(w, measures=[dict(q, opens=[[], [], []]) for q in w["measures"]])
    return _worth(v, [(1, tuple(map(_t, w["truth"])))], test)[1]


def _t(mind):
    return tuple(tuple(x) for x in mind)


def draw(rng, level, arch):
    w = so.people(rng, arch, level, dial=so.LEAN)
    H = so.known(w)
    if H is None:
        return None
    w["next"] = so.situations(rng, w, H, LEVELS[level]["ask"])
    if w["next"] is None:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    short = so.readers(w)
    for _ in range(12):
        w.update(so.moves(rng, w, opens=LEVELS[level]["opens"]), start=[rng.randint(3, 7) for _ in so.I])
        if _fine(w, H, short, LEVELS[level]["tests"]):
            return w
    return None


def _fine(w, H, short, tests):
    """Whether the choice matters and short cuts fail: ignoring the reactions, taking the parties for what they seem, and (from two rounds on) looking one round ahead.
    Tried first on the likeliest sets of aims alone, which settles most cases at a fraction of the work."""
    few = sorted(H, key=lambda y: -y[0])[:25]
    plans = {t: [_blind(w, t)] + [_worth(w, r, t)[1] for r in short.values()] for t in tests}
    for G, slack in ((few, 0.15), (H, 0)) if len(H) > 40 else ((H, 0),):
        W, w["best"] = so.World(w), {}
        for test in tests:
            zero, (one, plan) = _worth(w, G, test, plans[test][0], W=W)[0], _worth(w, G, test, W=W)
            if one - zero < 3 - 5 * slack or any(so.share(_worth(w, G, test, p, W=W)[0], zero, one) > 0.6 + slack for p in plans[test][1:]):
                return False
            if w["z"]["rounds"] > 1 and so.share(_worth(w, G, test, None, 1, W)[0], zero, one) > 0.8 + slack:
                return False
            w["best"][test] = [plan, plans[test][0]]
    return True


def _tuple(p):
    return p if isinstance(p, int) else (p[0], _tuple(p[1]), _tuple(p[2]))


def solve(w):
    H, out = so.known(w), {}
    for test, (plan, blind) in w["best"].items():
        out[test] = [str(_worth(w, H, test)[0]), str(_worth(w, H, test, _tuple(blind))[0])]
    out["next"] = so.situation_best(w, H, w["next"])
    return out


def check(w):
    """The same from the wording: every history of measures and events is lived through by itself for every set of aims."""
    H, n, k = so.brute(w), w["z"]["rounds"], range(len(w["measures"]))
    hits, mass, out = (True, False) if w["event"] else (False,), sum(x for x, _ in H), {}
    lives = {(): [(Fraction(x, mass), h, (tuple(w["start"]), frozenset(), False)) for x, h in H]}  # {(measure, event, measure, event ...): what every set of aims has come to}
    for _ in range(n):
        grown = {}
        for past, row in lives.items():
            for m in k:
                for hit in hits:
                    grown[past + (m, hit)] = [(x, h, so.again(w, w, h, st, m, hit)[0]) for x, h, st in row]
        lives.update(grown)

    calm = so.World(w)

    def tenth(st, m, hit):
        if not w["event"] or st[2]:
            return Fraction(1, len(hits))
        c = Fraction(calm.chance((st[0], sum(1 << i for i in st[1]), False), m), 10)
        return c if hit else 1 - c

    def value(test, past, plan, odds):
        """Average (or worst) result after `past`; plan None: the best."""
        left = n - len(past) // 2
        if not left:
            return sum(o * (-20 if st[2] else sum(a * b for a, b in zip(w["weights"], st[0]))) for o, (_, _, st) in zip(odds, lives[past]))
        marks = []
        for m in k if plan is None else [plan if left == 1 else plan[0]]:
            ends = []
            for i, hit in enumerate(hits):
                then = odds if test == "worst" else [o * tenth(st, m, hit) for o, (_, _, st) in zip(odds, lives[past])]
                ends.append(value(test, past + (m, hit), None if plan is None or left == 1 else plan[1 + i], then))
            marks.append(min(ends) if test == "worst" else sum(ends))
        return max(marks)

    for test, (plan, blind) in w["best"].items():
        first = [x for x, _, _ in lives[()]]
        one = value(test, (), None, first)
        if value(test, (), _tuple(plan), first) != one:
            return None
        out[test] = [str(one), str(value(test, (), _tuple(blind), first))]
    out["next"] = []
    for q in w["next"]:
        c = {}
        for x, h in H:
            own, agenda, (f, t) = h[q["party"]]
            a = agenda if q["s"][f] >= t else own
            v = {d: sum(a[i] * min(10, max(0, q["s"][i] + w["effects"][q["party"]][d][i])) for i in so.I) for d in q["open"]}
            d = next(d for d in q["open"] if v[d] == max(v.values()))
            c[d] = c.get(d, 0) + x
        out["next"].append(so.code(q["party"], min(d for d in c if c[d] == max(c.values()))))
    return out


def render(w):
    return "\n".join(so.tell(w, w["start"]) + ["", "The decision. " + so.rules(w, w, w["z"]["rounds"])[0]] + so.rules(w, w, w["z"]["rounds"])[1:] + so.menu(w, w)
                     + ["", f"The result is counted once, after the last round: {so.total(w['weights'])}, in {w['unit']}."])


def _spell(p):
    return f"M{p + 1}" if isinstance(p, int) else {"do": f"M{p[0] + 1}", "yes": _spell(p[1]), "no": _spell(p[2])}


def questions(w, ans):
    n, tests = w["z"]["rounds"], list(w["best"])
    a_plan = ("A plan is the measure taken." if n == 1 else f"{w['polity']} sees after each round whether the event happened, and may choose the next measure accordingly; it settles the plan beforehand and does not use what the parties did. "
              "A plan names the measure for the first round, and what to do in the rounds left if the event happened in that round (yes) and if it did not (no).")
    test = {"average": "the highest result" if not w["event"] else "the highest average result, the event being as likely in each round as stated (worked out for each possibility of what the parties want by itself, as the figures differ)",
            "worst": "the highest result if the event falls out in every round in the worst way for that plan (in any round it may happen or not, even where its chance is 0 or 100 percent: for every way the event can fall out over the rounds, take the plan's result, averaged as said next; the plan is worth the lowest of these)"}
    q = [f"Question. (1) {a_plan} " + ("Which plan has " + test["average"] + "?" if len(tests) == 1 else f"Which plan has (average) {test['average']}, and which has (worst) {test['worst']}?") + so.averaged(w)
         + " Credit grows with what a plan brings, so a good plan that is not the best earns part.",
         "(2) What would the party do in each of these situations, taken by themselves, with its aims as they are today, nobody after it, and none of the rules above closing a deed?" + ("" if w["z"]["hide"] == 0 else " Name the likeliest deed.")] + so.situation_text(w, w["next"])
    form = '"M<number>"' if n == 1 else "<plan>"
    if n > 1:
        q.append('A plan for one round is just "M<number>"; a plan for more rounds is {"do": "M<number>", "yes": <plan for the rounds left>, "no": <plan for the rounds left>}.')
    q.append("The two parts count the same. End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{t}": {form}' for t in tests) + ', "next": [' + ", ".join(f'"<deed in {"abcdefgh"[i]}>"' for i in range(len(w["next"]))) + "]}")
    final = {**{t: _spell(_tuple(p[0])) for t, p in w["best"].items()}, "next": ans["next"]}
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(final), "w": w}]


def _parse(w, o, n):
    if n == 1:
        m = so.number(o.get("do") if isinstance(o, dict) else o, "M", len(w["measures"]))
        if m is None:
            raise ValueError
        return m
    m = so.number(o["do"], "M", len(w["measures"]))
    if m is None:
        raise ValueError
    return m, _parse(w, o["yes"], n - 1), _parse(w, o["no"], n - 1)


def parts(question, final):
    """{part: 0 to 1}."""
    w, out = question["w"], {}
    H = so.known(w)
    for test in w["best"]:
        try:
            plan = _parse(w, so.named(final, test), w["z"]["rounds"])
        except (ValueError, KeyError, TypeError, AttributeError):
            out[test] = 0.0
            continue
        one, zero = map(Fraction, question["answer"][test])
        out[test] = so.share(_worth(w, H, test, plan)[0], zero, one)
    out["next"] = so.situation_score(w, H, w["next"], so.named(final, "next"))
    return out


def score(question, final):
    """Half for the plans, half for the situations."""
    p = parts(question, final)
    plans = [v for k, v in p.items() if k != "next"]
    r = (sum(plans) / len(plans) + p["next"]) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    any_ = (lambda: 0) if kind == "do_nothing" else (lambda: rng.randrange(len(w["measures"])))
    plan = lambda n: any_() if n == 1 else (any_(), plan(n - 1), plan(n - 1))
    if kind in ("do_nothing", "random"):
        return {**{t: _spell(plan(w["z"]["rounds"])) for t in w["best"]}, "next": [so.code(s["party"], s["open"][0] if kind == "do_nothing" else rng.choice(s["open"])) for s in w["next"]]}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r = so.readers(w)["single"]
        return {**{t: _spell(_worth(w, r, t)[1]) for t in w["best"]}, "next": so.situation_best(w, r, w["next"])}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
