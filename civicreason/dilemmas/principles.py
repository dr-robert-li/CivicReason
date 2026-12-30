"""principles: what do named principles of decision each select, when what is good for whom has to be found out?

Several plans are on the table, each a measure for every round; the parties react (`society`). A principle says what counts: the total for the polity, the party that is worst
off, all parties together, how many gain, and from the middle of the dial a floor under every figure and the largest loss anybody suffers. None is treated as the
right one, and they disagree; which plan each selects is a matter of fact. How well off a party is depends on what it wants, and that is known only as far as the dial lets it be.

First part: the plan each principle selects. A plan is worth, under a principle, what it comes to on average over every set of aims that fits what is known; 0 is the
better of two short ways, the plan of somebody who reckons with no reactions and an even guess among the plans; 1 is the best plan. Second part: for some stated plans, a plan
that at least two of the three parties would be better off with. An answer is worth the chance that this is so; 0 is an even guess among the other plans, 1 the likeliest.
Solver: `society.World`, every plan's ends counted up once and every figure read off that count. Checker: `society.brute` and `society.again`, one life after another.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so
from civicreason.dilemmas.tradeoff import stand, standing_text

NAME = "principles"
_BASE = ["total", "worst_off", "sum", "gainers"]
_SIZE = {1: (3, 2), 2: (4, 2), 3: (4, 2), 4: (5, 2), 5: (5, 2), 6: (6, 2), 7: (6, 3), 8: (7, 3), 9: (6, 3), 10: (7, 3), 11: (8, 3)}  # plans, plans the second part asks about
LEVELS = {x: dict(z, event=False, plans=_SIZE[x][0], ask=_SIZE[x][1], rules=_BASE + ["floor", "loss"] * (x >= 5)) for x, z in so.DIAL.items()}
GAP = {"total": 2, "worst_off": 2, "sum": 2, "gainers": Fraction(2, 5), "floor": 3, "loss": 1}  # the least the best plan must be above zero
OVER, LOW = -20, -10  # the total when public order has broken down; what a plan is worth to "floor" that does not keep it


# ---- what a plan comes to ----

def _ends(w, W, H, plans, rounds=None):
    """For every plan a count {(figures, whether order has broken down, standings now, standings at the end): weight}."""
    out, now = [], {h: tuple(stand(h, w["start"])) for _, h in H}
    for plan in plans:
        c = Counter()
        for k, h in H:
            st = so.start(w["start"])
            for m in plan[:rounds]:
                st = W.step(h, st, m)[0]
            c[st[0], st[2], now[h], (0, 0, 0) if st[2] else tuple(stand(h, st[0]))] += k
        out.append(c)
    return out


def _marks(w, ends):
    """{principle: [what every plan comes to on average]}, more being better."""
    total = lambda s, over: OVER if over else so.dot(w["weights"], s)
    test = {"total": lambda s, over, a, b: total(s, over), "worst_off": lambda s, over, a, b: min(b), "sum": lambda s, over, a, b: sum(b), "gainers": lambda s, over, a, b: sum(y > x for x, y in zip(a, b)),
            "floor": lambda s, over, a, b: total(s, over) if min(*s[:3], 10 - s[3]) >= w["floor"] else LOW, "loss": lambda s, over, a, b: -max(0, *(x - y for x, y in zip(a, b)))}
    return {r: [Fraction(sum(k * test[r](*y) for y, k in c.items()), sum(c.values())) for c in ends] for r in w["z"]["rules"]}


def _rather(w, W, H, plans):
    """rather[x][y]: the chance that at least two parties end better off with plan x than with plan y."""
    ends = [[stand(h, st[0]) if not st[2] else [0] * 3 for h, st in ((h, _run(w, W, h, p)) for _, h in H)] for p in plans]
    mass, n = sum(k for k, _ in H), range(len(plans))
    return [[Fraction(sum(k for (k, _), a, b in zip(H, ends[x], ends[y]) if (a[0] > b[0]) + (a[1] > b[1]) + (a[2] > b[2]) > 1), mass) for y in n] for x in n]


def _run(w, W, h, plan):
    st = so.start(w["start"])
    for m in plan:
        st = W.step(h, st, m)[0]
    return st


def _deaf(w):
    """The world of somebody who reckons with no reactions at all."""
    return so.World(dict(w, measures=[dict(q, opens=[[], [], []]) for q in w["measures"]]))


def _pick(values):
    return values.index(max(values))


def _zero(v, blind):
    return max(v[_pick(blind)], Fraction(sum(v), len(v)))


# ---- which cases are kept ----

def draw(rng, level, arch):
    w = so.people(rng, arch, level)
    z = w["z"] = dict(LEVELS[level])
    H = so.known(w)
    if H is None:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    short, few = list(so.readers(w).values()), sorted(H, key=lambda y: -y[0])[:25]
    for _ in range(12):
        w.update(so.moves(rng, w), start=[rng.randint(3, 7) for _ in so.I], floor=rng.randint(1, 3))
        every = list(product(range(z["k"]), repeat=z["rounds"]))
        pool = rng.sample(every, min(len(every), 2 * z["plans"]))
        if len(H) > 40 and not _choose(rng, w, few, short, pool, 0.1):  # settles most cases at a fraction of the work
            continue
        got = _choose(rng, w, H, short, pool, 0)
        if got:
            ids, asked = got
            w.update(plans=[list(pool[i]) for i in ids], asked=asked)
            if z["rounds"] == 1:  # plans and measures are the same thing: only those on the table are shown
                w.update(measures=[w["measures"][p[0]] for p in w["plans"]], names=[w["names"][p[0]] for p in w["plans"]], plans=[[i] for i in range(z["plans"])])
            return w
    return None


def _choose(rng, w, H, short, pool, slack):
    """(the plans to put on the table, which of them the second part asks about) such that every principle has something to choose, the principles disagree and short ways fail:
    reckoning with no reactions, one plan for all principles and, from point 5 on, taking the parties for what they seem or looking at the first round only. None if there are none."""
    z, W, hard = w["z"], so.World(w), w["x"] >= 5
    marks, blind = _marks(w, _ends(w, W, H, pool)), _marks(w, _ends(w, _deaf(w), H, pool))
    ways = [_marks(w, _ends(w, W, r, pool)) for r in short] + [_marks(w, _ends(w, W, H, pool, 1))] * (z["rounds"] > 1) if hard else []
    rather = seem = None
    for _ in range(150):
        ids = rng.sample(range(len(pool)), z["plans"])
        cut = lambda m: {r: [v[i] for i in ids] for r, v in m.items()}
        v, b = cut(marks), cut(blind)
        zero = {r: _zero(v[r], b[r]) for r in v}
        if any(max(v[r]) - zero[r] < GAP[r] * Fraction(1 if not slack else 0.8) for r in v) or len({_pick(x) for x in v.values()}) < (2 if len(v) < 5 else 3):
            continue
        way = {r: [so.share(x, zero[r], max(v[r])) for x in v[r]] for r in v}
        mean = lambda picks: sum(way[r][i] for r, i in picks.items()) / len(v)
        if any(mean({r: _pick(x) for r, x in cut(m).items()}) > 0.6 + slack for m in ways) or any(mean(dict.fromkeys(v, i)) > 0.65 + slack for i in range(len(ids))):
            continue
        if rather is None:
            rather, seem = _rather(w, W, H, pool), [_rather(w, W, r, pool) for r in short] + [_rather(w, _deaf(w), H, pool)]
        asked = _asked(rng, w, [[rather[x][y] for y in ids] for x in ids], [[[s[x][y] for y in ids] for x in ids] for s in seem], _pick(v["sum"]), slack)
        if asked:
            return ids, asked
    return None


def _others(rather, y):
    """{plan: chance that two parties would rather have it than plan y}"""
    return {x: row[y] for x, row in enumerate(rather) if x != y}


def _first(c):
    return max(c, key=lambda x: (c[x], -x))


def _asked(rng, w, rather, seem, sum_, slack):
    """The plans to ask about: what is known goes some way to settle the answer, and naming the plan that is best for all together, or going by a short way, mostly misses."""
    n, hard = range(len(rather)), w["x"] >= 5
    c = [_others(rather, y) for y in n]
    ok = [y for y in n if max(c[y].values()) >= 0.6 - slack and max(c[y].values()) - Fraction(sum(c[y].values()), len(c[y])) >= 0.3 - slack / 2]
    earns = lambda y, x: so.share(c[y].get(x, Fraction(0)), Fraction(sum(c[y].values()), len(c[y])), max(c[y].values()))
    ways = [[earns(y, _first(_others(s, y))) for y in n] for s in seem] + [[earns(y, sum_) for y in n]] if hard else []
    sets = [ys for ys in combinations(ok, w["z"]["ask"]) if len({_first(c[y]) for y in ys}) > 1 and all(sum(e[y] for y in ys) <= (0.6 + slack) * len(ys) for e in ways)]
    return list(rng.choice(sets)) if sets else None


# ---- solver and checker ----

def solve(w):
    H, W = so.known(w), so.World(w)
    v, blind, rather = _marks(w, _ends(w, W, H, w["plans"])), _marks(w, _ends(w, _deaf(w), H, w["plans"])), _rather(w, W, H, w["plans"])
    c = [_others(rather, y) for y in w["asked"]]
    return {"values": {r: [str(x) for x in xs] for r, xs in v.items()}, "zero": {r: str(_zero(v[r], blind[r])) for r in v}, "rather": [{f"P{x + 1}": str(k) for x, k in o.items()} for o in c],
            "final": {**{r: f"P{_pick(xs) + 1}" for r, xs in v.items()}, "rather": [f"P{_first(o) + 1}" for o in c]}}


def check(w):
    """The same from the wording."""
    H, rules = so.brute(w), w["z"]["rules"]
    mass, deaf = sum(k for k, _ in H), dict(w, measures=[{"do": q["do"], "opens": [[], [], []]} for q in w["measures"]])

    def well(mind, s):
        own, agenda, (f, t) = mind
        return sum(abs(a) * (x if a > 0 else 10 - x) for a, x in zip(agenda if s[f] >= t else own, s))

    def lived(v, h, plan):
        """(figures, broken down, standing of each party) after the last round."""
        world = (tuple(w["start"]), frozenset(), False)
        for m in plan:
            world = so.again(w, v, h, world, m, False)[0]
        return world[0], world[2], [0 if world[2] else well(m, world[0]) for m in h]

    def counts(rule, h, s, over, b):
        result = -20 if over else sum(a * x for a, x in zip(w["weights"], s))
        a = [well(m, w["start"]) for m in h]
        if rule == "total":
            return result
        if rule == "worst_off":
            return sorted(b)[0]
        if rule == "sum":
            return b[0] + b[1] + b[2]
        if rule == "gainers":
            return len([p for p in range(3) if b[p] > a[p]])
        if rule == "floor":
            return -10 if over or s[3] > 10 - w["floor"] or any(x < w["floor"] for x in s[:3]) else result
        return min(0, b[0] - a[0], b[1] - a[1], b[2] - a[2])

    ends, calm = [[[lived(v, h, p) for _, h in H] for p in w["plans"]] for v in (w, deaf)]
    mean = lambda rule, rows: [Fraction(sum(k * counts(rule, h, *e) for (k, h), e in zip(H, row)), mass) for row in rows]
    values, zero, final = {}, {}, {}
    for r in rules:
        v, b = mean(r, ends), mean(r, calm)
        values[r], zero[r], final[r] = [str(x) for x in v], str(max(v[b.index(max(b))], sum(v) / len(v))), f"P{v.index(max(v)) + 1}"
    rather, final["rather"] = [], []
    for y in w["asked"]:
        c = {}
        for x in range(len(w["plans"])):
            if x != y:
                c[f"P{x + 1}"] = Fraction(sum(k for (k, _), e, o in zip(H, ends[x], ends[y]) if sorted(p > q for p, q in zip(e[2], o[2]))[1]), mass)
        rather.append({p: str(k) for p, k in c.items()})
        final["rather"].append(next(p for p in c if c[p] == max(c.values())))
    return {"values": values, "zero": zero, "rather": rather, "final": final}


# ---- the words ----

def _rule_text(w, rule):
    f, end = w["floor"], "at the end"
    return {"total": f"the plan with the highest result for {w['polity']}, which is {so.total(w['weights'])}.",
            "worst_off": f"the plan under which the lowest of the three standings {end} is highest.",
            "sum": f"the plan with the highest sum of the three standings {end}.",
            "gainers": f"the plan under which the most parties gain. A party gains if its standing {end} is higher than its standing now.",
            "floor": f"the plan with the highest result for {w['polity']}, but a plan counts as −{-LOW} if {end} public trust, jobs or the treasury is below {f} or unrest is above {10 - f}." + (f" This holds after a breakdown as well, in place of the −{-OVER}." if w["tip"] else ""),
            "loss": f"the plan under which the largest loss is smallest. A party's loss is its standing now minus its standing {end}; if no party has a loss above 0, the largest loss is 0."}[rule]


def render(w):
    n = w["z"]["rounds"]
    first, step, *rest = so.rules(w, w, n)
    out = so.tell(w, w["start"]) + ["", f"The decision. {w['polity']} adopts one of the plans on the table and carries it out. A plan says which measure is taken in {'the round' if n == 1 else 'each round'}. {first}", f"1. {w['polity']} takes the measure that the plan names for this round."] + rest
    if sum(x["then"][0] == "drift" for x in w["laws"]) > 1:
        out.append("If several rules in force change the figures at the beginning of a round, their changes are made one after the other in the order listed.")
    out += so.menu(w, w) + ["", "Plans on the table:"]
    out += [f"- P{i + 1}: " + ", then ".join(f"M{m + 1}" for m in p) + "." for i, p in enumerate(w["plans"])]
    out += ["", standing_text(w) + f" The standing now is taken at the figures as they stand now, the standing at the end at the figures after the {'round' if n == 1 else 'last round'}, each by the aim that is in force at those very figures." * (w["z"]["hide"] > 1)
            + (" If public order has broken down, the standing of every party at the end is 0." if w["tip"] else "")]
    out += ["", f"Principles. Each selects one plan by a test of its own, and none of them is said to be the right one. All go by the figures after the {'round' if n == 1 else 'last round'}."] + [f"- {r}: {_rule_text(w, r)}" for r in w["z"]["rules"]]
    return "\n".join(out)


def questions(w, ans):
    sure, rules = w["z"]["hide"] == 0, w["z"]["rules"]
    avg = ("" if sure else " Where what is known leaves more than one possibility for what the parties want, the number that a principle goes by (the result, the lowest standing, the sum, how many gain" + (", the largest loss" if "loss" in rules else "")
           + ") is worked out for each possibility by itself and then averaged over all that are left, each by how likely it is; the principle selects the plan with the best average.")
    asked = [f"P{y + 1}" for y in w["asked"]]
    q = [f"Question. (1) Which plan does each principle select?{avg} Credit grows with what a plan comes to under the principle, so a good plan that is not the best may earn part.",
         f"(2) For each of {', '.join(asked[:-1])} and {asked[-1]}, name another plan on the table that at least two of the three parties would be better off with, that is, have a higher standing at the end (as high is not enough)."
         + ("" if sure else " Name the plan for which it is most likely that this is so, given what is known; it need not be the same two parties in every possibility."),
         f"The two parts count the same, and within a part every answer counts the same. End with a last line in exactly this form: FINAL: {{" + ", ".join(f'"{r}": "P<number>"' for r in rules)
         + ', "rather": [' + ", ".join(f'"<plan rather than {p}>"' for p in asked) + "]}"]
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(ans["final"]), "w": w}]


# ---- scoring ----

def parts(question, final):
    """{part: 0 to 1}."""
    w, a = question["w"], question["answer"]
    out, n = {}, len(w["plans"])
    for r, v in a["values"].items():
        v, i = [Fraction(x) for x in v], so.number(so.named(final, r), "P", n)
        out[r] = 0.0 if i is None else so.share(v[i], Fraction(a["zero"][r]), max(v))
    says = so.named(final, "rather")
    for i, o in enumerate(a["rather"]):
        c = {so.number(p, "P", n): Fraction(x) for p, x in o.items()}
        x = so.number(says[i], "P", n) if isinstance(says, list) and len(says) == len(a["rather"]) else None
        out[f"rather than P{w['asked'][i] + 1}"] = so.share(c.get(x, Fraction(0)), Fraction(sum(c.values()), len(c)), max(c.values()))
    return out


def score(question, final):
    """Half for the principles, half for what two parties would rather have."""
    p, k = list(parts(question, final).values()), len(question["answer"]["values"])
    r = (sum(p[:k]) / k + sum(p[k:]) / len(p[k:])) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    n = range(len(w["plans"]))
    if kind in ("do_nothing", "random"):
        one = (lambda xs: xs[0]) if kind == "do_nothing" else rng.choice
        return {**{r: f"P{one(n) + 1}" for r in w["z"]["rules"]}, "rather": [f"P{one([x for x in n if x != y]) + 1}" for y in w["asked"]]}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r, W = so.readers(w)["single"], so.World(w)
        rather = _rather(w, W, r, w["plans"])
        return {**{k: f"P{_pick(v) + 1}" for k, v in _marks(w, _ends(w, W, r, w["plans"])).items()}, "rather": [f"P{_first(_others(rather, y)) + 1}" for y in w["asked"]]}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
