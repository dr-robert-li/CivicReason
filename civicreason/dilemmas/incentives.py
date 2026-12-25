"""incentives: which reward works when only reports can be paid for, and who games it?

The polity wants one of the four figures of `society` to rise and pays the parties for it, by what their deeds report. Some deeds look better than they are.
Under a scheme a party adds its pay to the value of its aim, so a scheme can buy good work, buy nothing but good reports, or pay for what would have been
done anyway. In every round an event may follow and the parties act in turn; from point 5 rules respond: once a scheme has been gamed, or has become dear,
reports are audited, the others learn the trick, pay is cut or people lose patience.

First part: which scheme brings the highest average result, the pay taken off. 0 is the better of two short ways: the scheme that looks best to somebody who believes the
reports (every deed does what it reports), and an even guess among the schemes; 1 is the best scheme. Second part: which parties game some of the schemes in round 1
(worth the chance of exactly that answer; 0 is an even guess among the eight there are, 1 the likeliest) and, from point 5, in which round a rule is first
set off under one scheme (0 is an even guess among the rounds and never).

Solver: one spread of states per set of aims, with a table of what every deed is paid under the rules in force. Checker: `society.brute`, every history of the event
lived through by itself, the pay worked out from the wording for each deed as it is weighed.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "incentives"
# rounds. k: schemes. open: deeds open to a party in a round. laws: rules that respond. ask: schemes the second part asks about.
_SIZE = {1: (1, 3, 3, 0, 1), 2: (1, 4, 3, 0, 2), 3: (1, 4, 4, 0, 2), 4: (1, 5, 4, 0, 2), 5: (2, 5, 4, 1, 2), 6: (2, 5, 4, 1, 2), 7: (2, 6, 4, 2, 2), 8: (2, 6, 4, 2, 2), 9: (3, 6, 4, 3, 2), 10: (3, 7, 4, 3, 2), 11: (3, 7, 4, 4, 2)}
LEVELS = {x: dict(z, **dict(zip(("rounds", "k", "open", "laws", "ask"), _SIZE[x]))) for x, z in so.DIAL.items()}
PER = 4  # so many points of pay cost the polity one point of its result
SETS = [frozenset(c) for n in range(4) for c in combinations(range(3), n)]


# ---- how a scheme fares ----

def _pay(S, p, shown, true, other):
    """What scheme S pays party p for a deed that shows and truly brings such a change of the figure paid for; other: the change of the other figure a scheme may pay for."""
    if p not in S["to"]:
        return 0
    x = true if S["kind"] == "checked" else other if S["kind"] == "other" else shown
    if S["kind"] == "bonus":
        return S["sum"] if x >= S["at"] else 0
    return S["rate"] * (x if S["kind"] == "both" else min(max(x, 0), S["at"] if S["kind"] == "cap" else 99))


def _table(w, S, on, opens):
    """(pay, gamed), each {deed: value} by party for the deeds open, under scheme S with the rules in force (one bit each)."""
    force = [x["then"] for i, x in enumerate(w["laws"]) if on >> i & 1]
    cut, pay, gamed = sum(t[1] for t in force if t[0] == "cut"), [], []

    def due(p, d, shown, true):
        x = _pay(S, p, shown, true, w["effects"][p][d][S["fig"]])
        return max(0, x - cut) if x > 0 else x

    for p in range(3):
        more, checked = sum(t[2] for t in force if t[0] == "learn" and t[1] == p), any(t[0] == "audit" and t[1] in (None, p) for t in force)
        true = {d: w["effects"][p][d][w["paid"]] for d in opens[p]}
        fair = {d: due(p, d, x, x) for d, x in true.items()}
        pay.append(fair if checked else {d: due(p, d, w["report"][p][d] + more, x) for d, x in true.items()})
        gamed.append({d: pay[p][d] > fair[d] for d in fair})
    return pay, gamed


def _react(c, h, s, p=0):
    """(figures, deeds) once the parties from p on have acted. c: effects, open deeds, pay, who looks ahead, and memos (own: for parties that look no further than their own deed)."""
    if p == 3:
        return s, ()
    key = (s, h[p:])
    if key in c["memo"]:
        return c["memo"][key]
    a, top = so.in_force(h[p], s), None
    if c["ahead"][p]:
        for d in c["open"][p]:
            end = _react(c, h, so.move(s, c["effects"][p][d]), p + 1)
            x = so.dot(a, end[0]) + c["pay"][p][d]
            if top is None or x > top[0]:
                top = x, d, end
        _, d, end = top
    else:
        if (p, a, s) not in c["own"]:
            for d in c["open"][p]:
                s2 = so.move(s, c["effects"][p][d])
                x = so.dot(a, s2) + c["pay"][p][d]
                if top is None or x > top[0]:
                    top = x, d, s2
            c["own"][p, a, s] = top[1:]
        d, s2 = c["own"][p, a, s]
        end = _react(c, h, s2, p + 1)
    c["memo"][key] = end[0], (d,) + end[1]
    return c["memo"][key]


def _course(w, S, H):
    """How scheme S fares over H: its average result (value), the result if all ended after round 1 (soon), the chance of each set of parties to game it in
    round 1 (sets), and for each rule the chance of each round to be the one in which it is first set off (met; None: never)."""
    n, laws, event, e = w["z"]["rounds"], w["laws"], w["event"], 10 if w["event"] else 1
    worth = lambda s, over: PER * (-20 if over else so.dot(w["weights"], s))
    value, soon, sets, met, cs = 0, 0, Counter(), [Counter() for _ in laws], {}
    for weight, h in H:
        states = {(tuple(w["start"]), 0, False): weight}
        for r in range(n):
            new = Counter()
            for (s, on, over), k in states.items():
                if over:
                    new[s, on, over] += k * e
                    continue
                if (r, on) not in cs:
                    pay, gamed = _table(w, S, on, w["opens"][r])
                    cs[r, on] = {"open": w["opens"][r], "effects": w["effects"], "ahead": w["ahead"], "pay": pay, "gamed": gamed, "memo": {}, "own": {}}
                c = cs[r, on]
                for i, x in enumerate(laws):
                    if on >> i & 1 and x["then"][0] == "drift":
                        s = so.move(s, x["then"][1])
                for hit, m in ((True, s[event["on"]]), (False, 10 - s[event["on"]])) if event else ((False, 1),):
                    if not m:
                        continue
                    s2, deeds = _react(c, h, so.move(s, event["do"]) if hit else s)
                    paid, who = sum(c["pay"][p][d] for p, d in enumerate(deeds)) + S["fee"], frozenset(p for p, d in enumerate(deeds) if c["gamed"][p][d])
                    on2, left = on, e ** (n - 1 - r)
                    for i, x in enumerate(laws):
                        kind, *a = x["when"]
                        if not on >> i & 1 and (who and a[0] in (None, *who) if kind == "gamed" else s2[a[0]] >= a[1] if kind == "figure" else paid >= a[0]):
                            on2 |= 1 << i
                            met[i][r + 1] += k * m * left
                    new[s2, on2, w["tip"] and s2[3] == 10] += k * m
                    value -= k * m * left * paid
                    if not r:
                        sets[who] += k * m
                        soon += k * m * (worth(s2, w["tip"] and s2[3] == 10) - paid)
            states = new
        value += sum(k * worth(s, over) for (s, _, over), k in states.items())
    mass = sum(k for k, _ in H)
    for c in met:
        c[None] = mass * e ** n - sum(c.values())
    return {"value": Fraction(value, mass * e ** n * PER), "soon": Fraction(soon, mass * e * PER), "sets": {g: Fraction(k, mass * e) for g, k in sets.items()},
            "met": [{r: Fraction(k, mass * e ** n) for r, k in c.items() if k} for c in met]}


def _believed(w):
    """The world of somebody who believes the reports: every deed does what it reports."""
    return dict(w, effects=[[[w["report"][p][d] if i == w["paid"] else x for i, x in enumerate(e)] for d, e in enumerate(es)] for p, es in enumerate(w["effects"])])


# ---- drawing a case ----

def _scheme(rng, w):
    kind = rng.choice(["rate", "rate", "both", "bonus", "bonus", "cap", "other", "checked", "none"])
    S = {"kind": kind, "to": [0, 1, 2] if rng.random() < 0.4 else sorted(rng.sample(range(3), rng.choice((1, 2)))), "rate": rng.randint(1, 3), "at": 0, "sum": 0, "fig": rng.choice([f for f in range(3) if f != w["paid"]]), "fee": 0}
    if kind == "none":
        S.update(to=[], rate=0)
    if kind == "bonus":
        S.update(at=rng.randint(2, 4), sum=rng.randint(3, 8))
    if kind == "cap":
        S.update(at=rng.randint(1, 3), rate=rng.randint(2, 3))
    if kind == "checked":
        S.update(fee=rng.randint(4, 12) if w["z"]["rounds"] == 1 else rng.randint(2, 5))  # over one round the change of a few figures is all there is to pay for
    return S


def _laws(rng, w):
    out, drift = [], lambda: [rng.randint(-2, 1), rng.randint(-1, 1), rng.randint(-1, 1), rng.randint(0, 2)]
    for kind in rng.sample(["audit", "learn", "cut", "drift"], w["z"]["laws"]):
        when = rng.choice([["gamed", None], ["gamed", rng.randrange(3)], ["gamed", rng.randrange(3)], ["spent", rng.randint(6, 12)], ["figure", rng.randrange(4), rng.randint(6, 8)]])
        then = {"audit": lambda: ["audit", rng.choice([None, 0, 1, 2])], "learn": lambda: ["learn", rng.choice([p for p in range(3) if [p] != when[1:]]), rng.randint(2, 3)],
                "cut": lambda: ["cut", rng.randint(1, 3)], "drift": lambda: ["drift", drift()]}[kind]()
        if kind == "drift" and not any(then[1]):
            then[1][0] = -1
        out.append({"when": when, "then": then})
    return out


def _likeliest(c):
    """The likeliest outcome, by a fixed order among equals."""
    return max(c, key=lambda g: (c[g], str(sorted(g) if isinstance(g, frozenset) else g)))


def _facts(w, S, G, few, short, t=None):
    """How scheme S fares (t, if that is known), and what somebody would take it to be worth who goes a short way, with how far that way may lead."""
    t, seem = t or _course(w, S, G), [_course(w, S, r) for r in short]
    t = dict(t, S=S, naive=_course(_believed(w), S, few)["value"], seem=seem, ways=[(y["value"], 0.6) for y in seem])
    if w["laws"]:
        t["ways"].append((t["soon"], 0.6))
    if len(w["laws"]) > 1:
        t["ways"].append((_course(dict(w, laws=[]), S, few)["value"], 0.8))
    return t


def _zero(value, naive):
    """What is worth nothing: the better of the scheme that looks best if the reports are believed and an even guess."""
    return max(value[naive.index(max(naive))], Fraction(sum(value), len(value)))


def _good(T, slack):
    """Whether the choice among the schemes T matters and no short way leads far."""
    V = [t["value"] for t in T]
    zero, one = _zero(V, [t["naive"] for t in T]), max(V)
    return one - zero >= 3 - slack and all(so.share(V[max(range(len(T)), key=lambda i: T[i]["ways"][r][0])], zero, one) <= T[0]["ways"][r][1] + slack / 5 for r in range(len(T[0]["ways"])))


def _fit(w, T, slack):
    sure = (Fraction(1, 2) if w["x"] < 9 else Fraction(2, 5)) - Fraction(slack) / 10
    return [i for i, t in enumerate(T) if t["S"]["kind"] in ("rate", "both", "bonus", "cap") and max(t["sets"].values()) >= sure]


def _asked(rng, w, T, slack):
    """Schemes whose gaming in round 1 is a fit question: what is known goes some way to settle it, and the short ways of reading the parties mostly miss it. None if there are too few."""
    n, fit = w["z"]["ask"], _fit(w, T, slack)
    says = {i: _likeliest(T[i]["sets"]) for i in fit}
    earn = lambda i, r: so.share(T[i]["sets"].get(_likeliest(T[i]["seem"][r]["sets"]), Fraction(0)), Fraction(1, 8), max(T[i]["sets"].values()))
    ok = [c for c in combinations(fit, n) if sum(not says[i] for i in c) <= n // 2 and all(sum(earn(i, r) for i in c) <= 0.6 * n + slack / 5 for r in range(len(T[0]["seem"])))]
    many = max((len({says[i] for i in c}) for c in ok), default=0)
    return list(rng.choice([c for c in ok if len({says[i] for i in c}) == many])) if ok and (many > 1 or n == 1) else None


def _shows(t, j, want, slack):
    return t["met"][j].get(want, 0) >= Fraction(1, 2) - Fraction(slack) / 10 and _likeliest(t["met"][j]) == want


def _rule(rng, w, T, want, slack):
    """[scheme, rule] such that the rule is most likely first set off in the round wanted (None: never), mostly one where a short way of reading the parties says another. None if there is none."""
    ok = [[i, j] for i, t in enumerate(T) for j in range(len(w["laws"])) if _shows(t, j, want, slack) and (w["laws"][j]["when"][0] != "gamed" or t["S"]["to"] and w["laws"][j]["when"][1] in (None, *t["S"]["to"]))]
    hard = [[i, j] for i, j in ok if any(_likeliest(y["met"][j]) != want for y in T[i]["seem"])]
    ok = hard if w["strict"] else hard or ok
    return rng.choice(ok) if ok else None


def draw(rng, level, arch):
    w = so.people(rng, arch, level)
    z = w["z"] = LEVELS[level]
    H = so.known(w)
    if H is None:
        return None
    few, short = sorted(H, key=lambda y: -y[0])[:15 if z["rounds"] == 1 else 10], list(so.readers(w).values())
    want = ([None] + [*range(1, z["rounds"] + 1)])[int(arch["lot"] * 1000) % (z["rounds"] + 1)]  # settled by the lot, so that no answer is a safe guess
    w["strict"] = int(arch["lot"] * 10 ** 6) % 5 < 3  # cases in which a short reading of the parties gets the rule wrong are rare: only so many are made to be such
    for _ in range(12):
        v = so.moves(rng, w, 1, 0)
        f = rng.randrange(3)
        w.update(event=v["event"], ahead=v["ahead"], tip=v["tip"], paid=f, start=[rng.randint(3, 7) for _ in so.I], weights=[2 if i == f else 1 if i < 3 else -1 for i in so.I])
        w["report"] = [[rng.randint(max(e[f], 0) + 1, max(e[f], 0) + 4) if rng.random() < (0.6 if e[f] < 1 else 0.25) else e[f] for e in es] for es in w["effects"]]
        w["opens"] = [[sorted(rng.sample(range(8), z["open"])) for _ in range(3)] for _ in range(z["rounds"])]
        w["laws"] = _laws(rng, w)
        pool = []
        for _ in range(3 * z["k"]):
            S = _scheme(rng, w)
            if S not in pool:
                pool.append(S)
        near, slack = [dict(_course(w, S, few), S=S) for S in pool], 0.5 if len(few) < len(H) else 0
        V = [t["value"] for t in near]
        if max(V) - min(V) < 4 or len({_likeliest(near[i]["sets"]) for i in _fit(w, near, slack)}) < z["ask"] or w["laws"] and not any(_shows(t, j, want, slack) for t in near for j in range(len(w["laws"]))):
            continue
        T = _pick(rng, w, [_facts(w, S, few, few, short, t) for S, t in zip(pool, near)], want, slack)
        if T and len(few) < len(H):  # the likeliest sets of aims alone settle most cases at a fraction of the work
            T = [_facts(w, t["S"], H, H, short) for t in T]
            T = T if _good(T, 0) else None
        asked = T and _asked(rng, w, T, 0)
        rule = _rule(rng, w, T, want, 0) if asked and w["laws"] else None
        if asked and (rule or not w["laws"]):
            w.update(schemes=[t["S"] for t in T], asked=asked, rule=rule)
            return w
    return None


def _pick(rng, w, pool, want, slack):
    """Schemes from the pool among which the choice matters, short ways fail and the second part has something to ask. None if none are found."""
    check = w["z"]["rounds"] > 1 or rng.random() < 0.2  # over one round, checking every report would too often be the answer
    # the one that looks best if the reports are believed, and the best
    pairs = [(a, b) for a in pool for b in pool if b["value"] - a["value"] >= 3 - slack and b["naive"] < a["naive"] and (check or b["S"]["kind"] != "checked")]
    for _ in range(100 if pairs else 0):
        a, b = rng.choice(pairs)
        rest = [t for t in pool if t is not a and t is not b and t["naive"] < a["naive"] and t["value"] <= b["value"]]
        if len(rest) < w["z"]["k"] - 2:
            continue
        T = [a, b] + rng.sample(rest, w["z"]["k"] - 2)
        rng.shuffle(T)
        if _good(T, slack) and _asked(rng, w, T, slack) and (not w["laws"] or _rule(rng, w, T, want, slack)):
            return T
    return None


# ---- solver and checker ----

def solve(w):
    """What each scheme brings, what it brings to somebody who believes the reports, who games it in round 1 with what chance, and when the rule asked about is set off."""
    H, r = so.known(w), w["rule"]
    all_ = [_course(w, S, H) for S in w["schemes"]]
    out = {"value": [str(t["value"]) for t in all_], "naive": [str(_course(_believed(w), S, H)["value"]) for S in w["schemes"]],
           "gamed": [{_set(g): str(c) for g, c in all_[i]["sets"].items()} for i in w["asked"]], "rule": {_round(x): str(c) for x, c in all_[r[0]]["met"][r[1]].items()} if r else {}}
    return dict(out, final=_final(w, out))


def _set(g):
    return "".join("ABC"[p] for p in sorted(g))


def _round(x):
    return "never" if x is None else str(x)


def _first(c):
    """The likeliest answer, the first in the order of the alphabet among equals."""
    return max(sorted(c), key=lambda g: Fraction(c[g]))


def _final(w, out):
    V = [Fraction(x) for x in out["value"]]
    return {"scheme": V.index(max(V)), "gamed": [_first(c) for c in out["gamed"]], **({"round": _first(out["rule"])} if out["rule"] else {})}


def check(w):
    """The same from the wording: every history of the event is lived through by itself, for every set of aims."""
    H, n, fig = so.brute(w), w["z"]["rounds"], w["paid"]
    mass = sum(k for k, _ in H)
    add = lambda now, d: [min(10, max(0, x + y)) for x, y in zip(now, d)]

    def due(S, p, d, force, effects, honest=False):
        """The pay for a deed; honest: what it would have been on the true change."""
        if p not in S["to"]:
            return 0
        true = says = effects[p][d][fig]
        thens = [w["laws"][i]["then"] for i in force]
        if not honest and S["kind"] != "checked" and not any(t[0] == "audit" and (t[1] is None or t[1] == p) for t in thens):
            says = w["report"][p][d] + sum(t[2] for t in thens if t[0] == "learn" and t[1] == p)
        if S["kind"] == "other":
            says = effects[p][d][S["fig"]]
        if S["kind"] == "both":
            pay = S["rate"] * says
        elif S["kind"] == "bonus":
            pay = S["sum"] if says >= S["at"] else 0
        elif says <= 0:
            pay = 0
        else:
            pay = sum(S["rate"] for point in range(1, says + 1) if S["kind"] != "cap" or point <= S["at"])
        for t in thens:
            if t[0] == "cut" and pay > 0:
                pay = max(0, pay - t[1])
        return pay

    def act(S, minds, now, r, force, effects, p, memo):
        """The deeds of the parties from p on and the figures they leave."""
        if p == 3:
            return [], now
        key = (minds[p:], tuple(now), r, tuple(sorted(force)), p)
        if key not in memo:
            own, agenda, (f, least) = minds[p]
            aim, marks = agenda if now[f] >= least else own, {}
            for d in w["opens"][r][p]:
                seen = add(now, effects[p][d])
                if w["ahead"][p]:
                    seen = act(S, minds, seen, r, force, effects, p + 1, memo)[1]
                marks[d] = sum(x * y for x, y in zip(aim, seen)) + due(S, p, d, force, effects)
            d = min(d for d in marks if marks[d] == max(marks.values()))
            rest, end = act(S, minds, add(now, effects[p][d]), r, force, effects, p + 1, memo)
            memo[key] = [d] + rest, end
        return memo[key]

    def live(S, minds, hits, effects, memo):
        """(chance, result, who games in round 1, {rule: round in which it was set off}) of one history."""
        now, force, chance, bill, who, since = list(w["start"]), set(), Fraction(1), Fraction(0), "", {}
        for r, hit in enumerate(hits):
            for i in sorted(force):
                if w["laws"][i]["then"][0] == "drift":
                    now = add(now, w["laws"][i]["then"][1])
            if w["event"]:
                chance *= Fraction(now[w["event"]["on"]] if hit else 10 - now[w["event"]["on"]], 10)
                if not chance:
                    return 0, 0, who, since
                if hit:
                    now = add(now, w["event"]["do"])
            deeds, now = act(S, minds, now, r, force, effects, 0, memo)
            pays = [due(S, p, d, force, effects) for p, d in enumerate(deeds)]
            tricks = "".join("ABC"[p] for p, d in enumerate(deeds) if pays[p] > due(S, p, d, force, effects, honest=True))
            cost = sum(pays) + S["fee"]
            bill += Fraction(cost, PER)
            who = tricks if r == 0 else who
            for i, law in enumerate(w["laws"]):
                kind = law["when"][0]
                if kind == "gamed":
                    yes = tricks != "" if law["when"][1] is None else "ABC"[law["when"][1]] in tricks
                else:
                    yes = now[law["when"][1]] >= law["when"][2] if kind == "figure" else cost >= law["when"][1]
                if yes:
                    since.setdefault(i, r + 1)
            force = set(since)
            if w["tip"] and now[3] == 10:  # what is left of the history is the same whether the event happens or not: counted once
                return (0 if any(hits[r + 1:]) else chance), -20 - bill, who, since
        return chance, sum(x * y for x, y in zip(w["weights"], now)) - bill, who, since

    def fares(S, effects):
        value, sets, rule, memo = Fraction(0), {}, {}, {}
        for k, minds in H:
            for hits in product((True, False), repeat=n) if w["event"] else [(False,) * n]:
                chance, result, who, since = live(S, minds, hits, effects, memo)
                if chance:
                    c = Fraction(k, mass) * chance
                    value += c * result
                    sets[who] = sets.get(who, 0) + c
                    if w["rule"]:
                        x = str(since.get(w["rule"][1], "never"))
                        rule[x] = rule.get(x, 0) + c
        return value, sets, rule

    trusting = [[[w["report"][p][d] if i == fig else x for i, x in enumerate(e)] for d, e in enumerate(es)] for p, es in enumerate(w["effects"])]
    every, text = [fares(S, w["effects"]) for S in w["schemes"]], lambda c: {g: str(x) for g, x in c.items()}
    V = [v for v, _, _ in every]
    top = lambda c: min(g for g in c if c[g] == max(c.values()))
    asked, rule = [every[i][1] for i in w["asked"]], every[w["rule"][0]][2] if w["rule"] else {}
    return {"value": list(map(str, V)), "naive": [str(fares(S, trusting)[0]) for S in w["schemes"]], "gamed": list(map(text, asked)), "rule": text(rule),
            "final": {"scheme": next(i for i, v in enumerate(V) if v == max(V)), "gamed": list(map(top, asked)), **({"round": top(rule)} if rule else {})}}


# ---- the words ----

def _and(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _signed(x):
    return f"{'+' if x > 0 else '−' if x else ''}{abs(x)}"


def _scheme_text(w, S):
    P, X, r = so.names(w), so.FIGURES[w["paid"]], S["rate"]
    if S["kind"] == "none":
        return "nobody is paid anything."
    to = "every party" if len(S["to"]) == 3 else f"{P[S['to'][0]]} alone" if len(S["to"]) == 1 else _and([P[p] for p in S["to"]]) + " only"
    return f"pays {to} " + {
        "rate": f"{r} for every point by which its deed's report says that {X} rises.",
        "both": f"{r} for every point by which its deed's report says that {X} rises, and takes {r} from it for every point by which the report says that {X} falls (a pay below 0).",
        "bonus": f"{S['sum']} if its deed's report says that {X} rises by {S['at']} or more, and nothing otherwise.",
        "cap": f"{r} for every point by which its deed's report says that {X} rises, but for no more than {S['at']} point{'s' * (S['at'] > 1)}.",
        "other": f"{r} for every point by which its deed raises {so.FIGURES[S['fig']]} (as listed; this figure is never misreported).",
        "checked": f"{r} for every point by which its deed truly raises {X}: every report is checked. The checks cost as much as {S['fee']} points of pay in every round."}[S["kind"]]


def _law(w, x):
    P, X, (kind, *a), (then, *b) = so.names(w), so.FIGURES[w["paid"]], x["when"], x["then"]
    first = {"gamed": lambda: f"Once {'any party' if a[0] is None else P[a[0]]} has gamed the scheme", "figure": lambda: f"Once {so.FIGURES[a[0]]} stands at {a[1]} or more at the end of a round",
             "spent": lambda: f"Once the pay of all parties in one round, with the cost of checks if there is one, comes to {a[0]} or more"}[kind]()
    return f"{first}, " + {"audit": lambda: f"every report of {'every party' if b[0] is None else P[b[0]]} is audited: pay for {X} goes by the true change of the deed, whatever is reported.",
                           "learn": lambda: f"{P[b[0]]} has learned to dress up its reports: each of its deeds, also those whose report was true, reports a change of {X} that is {b[1]} higher than stated here.",
                           "cut": lambda: f"pay is cut: every pay above 0 is {b[0]} less, but not less than 0.",
                           "drift": lambda: f"every round begins, before anything else, with this change: {so.change(b[0])}."}[then]()


def render(w):
    P, z, n, X, A = so.names(w), w["z"], w["z"]["rounds"], so.FIGURES[w["paid"]], w["polity"]
    who, false = [P[p] for p in range(3) if w["ahead"][p]], []
    for p in range(3):
        used = sorted({d for o in w["opens"] for d in o[p] if w["report"][p][d] != w["effects"][p][d][w["paid"]]})
        false += [f"- {P[p]}: " + ("; ".join(f"{so.code(p, d)} reports {_signed(w['report'][p][d])} (in truth {_signed(w['effects'][p][d][w['paid']])})" for d in used) if used else "none") + "."]
    out = so.tell(w, w["start"]) + ["", f"The decision. {A} wants {X} to rise and offers the parties pay for it. It puts one of the schemes below into force" + (", and the scheme stays in force in every round." if n > 1 else "."),
                                    f"Pay goes by reports. Every deed comes with a report of how much it changes {X}. Most reports are true and give the change listed above. Of the deeds that will be open, these report a higher change of {X} than the true one:"] + false
    out += ["Whatever is reported, the figures move by the true changes, and the parties know them.", "",
            f"There {'is 1 round. It goes' if n == 1 else f'are {n} rounds. Each goes'} as follows, every step starting from the figures the step before has left."]
    steps = [f"It may happen that {w['event']['name']}. The chance is 10 percent times the figure for {so.FIGURES[w['event']['on']]} at that moment. If it happens: {so.change(w['event']['do'])}."] if w["event"] else []
    steps += [f"{P[0]}, then {P[1]}, then {P[2]} each do one of the deeds open to them.", "Each party gets the pay that the scheme gives for its own deed of this round. Pay changes none of the four figures."]
    out += [f"{i + 1}. {x}" for i, x in enumerate(steps)] + ["Open deeds" + (":" if n == 1 else " by round:")]
    out += ["- " + (f"round {r + 1}: " if n > 1 else "") + "; ".join(f"{P[p]} {so.codes(p, o)}" for p, o in enumerate(os)) + "." for r, os in enumerate(w["opens"])]
    out += ["", f"How a party chooses under a scheme. It adds two numbers for each deed open to it: the value of its aim right after the deed, and its pay for the deed. It does the deed with the highest sum (the first listed of equals)."
            + (" The aim is the one in force when it acts." if z["hide"] > 1 else "") + (" In the record above nobody was paid." if z["hide"] else "")]
    if who:
        one = len(who) == 1
        out.append(f"{_and(who)} {'has' if one else 'have'} learned to look ahead: {'it' if one else 'each of them'} knows every other party's aims, agenda, trigger and pay and how it chooses, and takes the value of its aim not right after its own deed but once all those after it in the round have acted, "
                   "and adds its own pay to that. The others look no further than their own deed.")
    out.append(f"A party games the scheme in a round if its pay for the deed it does is higher than it would have been, everything else the same, had the deed's report been true.")
    if w["tip"]:
        out.append("If unrest stands at 10 at the end of a round, public order breaks down: no further round takes place and nothing more is paid.")
    if w["laws"]:
        out += ["", "Rules that respond. Each is out of force at the start; once its condition is met it is in force from the next round on, for good."] + [f"- R{i + 1}: {_law(w, x)}" for i, x in enumerate(w["laws"])]
    out += ["", "Schemes:"] + [f"- S{i + 1}: {_scheme_text(w, S)}" for i, S in enumerate(w["schemes"])]
    return "\n".join(out + ["", f"The result is counted once, {'at the end' if n == 1 else 'after the last round'}: {so.total(w['weights'])}, in {w['unit']}. Then the cost of pay is taken off: a quarter of a point for every point of pay"
                            + (" and every point that checks cost" if any(S["fee"] for S in w["schemes"]) else "") + ", all parties" + (" and rounds" if n > 1 else "") + " added up"
                            + (" (pay below 0 with its minus sign)" if any(S["kind"] == "both" for S in w["schemes"]) else "") + "."
                            + (" If public order has broken down, −20 takes the place of the sum of the figures; the pay up to then is still taken off." if w["tip"] else "")])


def questions(w, ans):
    P, z, r = so.names(w), w["z"], w["rule"]
    sure, asked = z["hide"] == 0 and not w["event"], [f"S{i + 1}" for i in w["asked"]]
    q = [f"Question. (1) Which scheme brings the highest {'' if sure else 'average '}result after the cost of pay{', the event being as likely in each round as stated' if w['event'] else ''}?{so.averaged(w)} Credit grows with what a scheme brings, so a good one that is not the best may earn part.",
         f"(2) Under {_and(asked)}{', each taken by itself' if len(asked) > 1 else ''}: which parties game the scheme in round 1? Give every one that does; there may be none." + ("" if sure else " Name the likeliest answer; it counts as a whole, by the chance that exactly these parties do.")]
    if r:
        q.append(f"And under S{r[0] + 1}: in which round is the condition of R{r[1] + 1} met for the first time, from 1 to {z['rounds']}, or never (within these {z['rounds']} rounds)? Name the likeliest answer.")
    q.append("The two parts count the same" + (", and so do the questions within (2)" if len(asked) + bool(r) > 1 else "") + '. End with a last line in exactly this form: FINAL: {"scheme": "S<number>", "gamed": {' + ", ".join(f'"{s}": [<names of parties, or nothing>]' for s in asked) + "}"
             + (', "round": "<number or never>"' if r else "") + "}")
    f = ans["final"]
    final = {"scheme": f"S{f['scheme'] + 1}", "gamed": {s: [P["ABC".index(c)] for c in g] for s, g in zip(asked, f["gamed"])}, **({"round": f["round"]} if r else {})}
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(final), "w": w}]


# ---- scoring ----

def _chance(c, x, among):
    return so.share(Fraction(c.get(x, 0)), Fraction(1, among), max(map(Fraction, c.values())))


def parts(question, final):
    """{part: 0 to 1}."""
    w, a, P, out = question["w"], question["answer"], [x.lower() for x in so.names(question["w"])], {}
    V, i = [Fraction(x) for x in a["value"]], so.number(so.named(final, "scheme"), "S", len(a["value"]))
    out["scheme"] = 0.0 if i is None else so.share(V[i], _zero(V, [Fraction(x) for x in a["naive"]]), max(V))
    gamed = so.named(final, "gamed")
    for i, c in zip(w["asked"], a["gamed"]):
        x = so.get(gamed, f"S{i + 1}")
        x = [str(y).strip().lower() for y in x] if isinstance(x, list) else None
        out[f"gamed S{i + 1}"] = _chance(c, _set({P.index(y) for y in x}), len(SETS)) if x is not None and set(x) <= set(P) else 0.0
    if w["rule"]:
        x = so.named(final, "round")
        out["round"] = _chance(a["rule"], str(x).strip().lower() if isinstance(x, (str, int)) and not isinstance(x, bool) else "", w["z"]["rounds"] + 1)
    return out


def score(question, final):
    """Half for the scheme, half for who games and when a rule is set off."""
    p = parts(question, final)
    rest = [v for k, v in p.items() if k != "scheme"]
    r = (p["scheme"] + sum(rest) / len(rest)) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    P, asked = so.names(w), [f"S{i + 1}" for i in w["asked"]]
    if kind == "do_nothing":
        return {"scheme": "S1", "gamed": {s: [] for s in asked}, "round": "never"}
    if kind == "random":
        return {"scheme": f"S{rng.randint(1, len(w['schemes']))}", "gamed": {s: [P[p] for p in rng.choice(SETS)] for s in asked}, "round": rng.choice(["never", *map(str, range(1, w["z"]["rounds"] + 1))])}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        T = [_course(w, S, so.readers(w)["single"]) for S in w["schemes"]]
        V = [t["value"] for t in T]
        return {"scheme": f"S{V.index(max(V)) + 1}", "gamed": {s: [P[p] for p in sorted(_likeliest(T[i]["sets"]))] for s, i in zip(asked, w["asked"])}, **({"round": _round(_likeliest(T[w["rule"][0]]["met"][w["rule"][1]]))} if w["rule"] else {})}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
