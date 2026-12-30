"""impossible: which package meets every party's demand, and which demands cannot be met together?

Every party has a demand: its standing at the end, the value of its aim in force then, must reach a stated number. What the aim is has to be found out, here more
than elsewhere from what the parties say in private: their records are shorter and more of their talk is known (`_talk`). A package is a measure for every round and
a split of a purse of side-payments among the parties. The parties react to every measure (`society`). Part 1 asks for the package with the highest chance of meeting
all three demands. Part 2 states other demands and asks whether any package on offer could meet them together.

Part 1: a package is worth its chance; 0 is the best that three short ways get with the package they pick (reckoning with no reactions; giving each party the one aim
that explains most of its record; also believing what it said), 1 the best package there is. Part 2: yes and no are worth their chance, 0 being an even guess, 1 the
likelier. Solver: down the tree of measures and events, all sets of aims side by side, what each party falls short of set against every split of the purse. Checker:
every package written out and lived through by itself, from `society.brute` and `society.again`, with every payment tried.
"""
import functools
import itertools
import json
import sys
from collections import Counter
from fractions import Fraction

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "impossible"
# near: the largest share of all packages that may earn 90 or more. purse: units for side-payments. talk: answers known of each party beyond those of the dial. cut: occasions left out at the end of each record
_ROWS = {1: (2, 0, 0), 2: (2, 0, 0), 3: (3, 2, 1), 4: (3, 2, 1), 5: (4, 3, 2), 6: (4, 3, 2), 7: (4, 3, 2), 8: (4, 3, 2), 9: (5, 3, 2), 10: (5, 3, 2), 11: (5, 3, 2)}
LEVELS = {x: dict(so.DIAL[x], purse=p, talk=t, cut=c, ask=4, near=Fraction(1, 4) if x < 5 else Fraction(1, 20)) for x, (p, t, c) in _ROWS.items()}
OVER = 99  # what every party falls short of once public order has broken down: more than any purse
SETS = [(0, 1), (0, 2), (1, 2), (0, 1, 2)]


def _talk(rng, w, more):
    """More answers of each party, drawn as `society.people` draws them: the topics without regard to the truth, every other answer to another party, in the manner the party has."""
    z = w["z"]
    for p in range(3):
        said = w["said"][p]
        had = {(a["about"], a["kind"], a["f"]) for a in said}
        left = [y for y in itertools.product((0, 1) if z["hide"] >= 2 else (0,), ("counts", "double", "for"), so.I) if y not in had]
        for about, kind, f in rng.sample(left, more):
            to = rng.choice([q for q in range(3) if q != p]) if z["lies"] and len(said) % 2 else None
            said.append({"about": about, "kind": kind, "f": f, "to": to, "yes": so._true(w["truth"][p], about, kind, f) == so._honest(w["manner"][p], to)})


# ---- what the packages lead to ----

def _runs(w, H, W=None, event=True):
    """{measures of the rounds: [(weight, minds, state at the end)]}, the weight carrying the chance of the events. event False: the event never happens."""
    W, rows = W or so.World(w), {(): [(k, h, so.start(w["start"])) for k, h in H]}
    for _ in range(w["z"]["rounds"]):
        grown = {}
        for past, now in rows.items():
            for m in range(len(W.do)):
                out = grown[past + (m,)] = []
                for k, h, st in now:
                    if not (event and W.event):
                        out.append((k, h, W.step(h, st, m)[0]))
                        continue
                    c = W.chance(st, m)
                    out += [(k * n, h, W.step(h, st, m, hit)[0]) for hit, n in ((True, c), (False, 10 - c)) if n]
        rows = grown
    return rows


def _standing(h, st):
    """The value of each party's aim in force at the end, or None if public order has broken down."""
    return None if st[2] else tuple(so.dot(so.in_force(mind, st[0]), st[0]) for mind in h)


def _splits(purse):
    return [(a, b, purse - a - b) for a in range(purse + 1) for b in range(purse + 1 - a)]


def _ends(w, H, W=None):
    """{measures: {the parties' standings at the end: weight}}."""
    out = {}
    for ms, rows in _runs(w, H, W).items():
        c = out[ms] = Counter()
        for k, h, st in rows:
            c[_standing(h, st)] += k
    return out


def _short(w, ends):
    """{measures: {what each party falls short of its demand by: weight}}."""
    out, (a, b, d) = {}, w["demands"]
    for ms, row in ends.items():
        c = out[ms] = Counter()
        for v, k in row.items():
            c[(max(0, a - v[0]), max(0, b - v[1]), max(0, d - v[2])) if v else (OVER,) * 3] += k
    return out


def _met(c, pay):
    """The chance that a package meets all the demands. c: a row of `_short`."""
    return Fraction(sum(k for s, k in c.items() if s[0] <= pay[0] and s[1] <= pay[1] and s[2] <= pay[2]), sum(c.values()))


def _pick(w, short):
    """(chance, measures, payments) of the package that looks best: the highest chance of meeting all, among equals the most demands met on average, among equals the first."""
    top = None
    for ms, c in short.items():
        for pay in _splits(w["purse"]):
            x = (_met(c, pay), sum(k * sum(a <= b for a, b in zip(s, pay)) for s, k in c.items()))
            if top is None or x > top[0]:
                top = x, ms, pay
    return top[0][0], top[1], top[2]


def _calm(w):
    return dict(w, measures=[dict(q, opens=[[], [], []]) for q in w["measures"]])


# ---- part 2: can these demands be met together? ----

def _table(w, H, W=None):
    """[(weight, what the parties' standings can come to over all measures if the event never happens)], one row for each set of aims."""
    at = {}
    for rows in _runs(w, H, W, event=False).values():
        for i, (_, h, st) in enumerate(rows):
            if v := _standing(h, st):
                at.setdefault(i, set()).add(v)
    return [(k, at.get(i, set())) for i, (k, _) in enumerate(H)]


def _together(w, q, ends):
    return any(sum(d - v[p] for p, d in q if v[p] < d) <= w["purse"] for v in ends)


def _yes(w, q, table):
    """The chance that some package meets the demands q = [(party, demand)] together."""
    return Fraction(sum(k for k, ends in table if _together(w, q, ends)), sum(k for k, _ in table))


def _cases(rng, table, short, w, n, lot):
    """n sets of demands, some that can be met together and some that cannot though each of them can be met alone. short: the tables of the short ways, which get half of them right at most.
    lot settles how many can be met, so that it does not drift from attempt to attempt towards what is easy to draw."""
    pool, found, sure = [v for _, ends in table for v in ends], [], Fraction(2, 3)
    if not pool:
        return None
    for _ in range(120):
        q = [[p, max(1, rng.choice(pool)[p] + rng.randint(0, w["purse"]))] for p in rng.choice(SETS)]
        c = _yes(w, q, table)
        if max(c, 1 - c) >= sure and all(_yes(w, [one], table) >= sure for one in q):
            yes = c >= sure
            found.append((q, yes, [(_yes(w, q, t) > Fraction(1, 2)) == yes for t in short]))
    want = [1, 2, 2, 3][int(4 * lot)]
    by = [[y for y in found if y[1]], [y for y in found if not y[1]]]
    if len(by[0]) < want or len(by[1]) < n - want:
        return None
    for _ in range(100):
        got = rng.sample(by[0], want) + rng.sample(by[1], n - want)
        if all(sum(y[2][i] for y in got) <= n // 2 for i in range(len(short))) and len({json.dumps(y[0]) for y in got}) == n:
            return [y[0] for y in rng.sample(got, n)]
    return None


# ---- drawing a case ----

def draw(rng, level, arch):
    row = LEVELS[level]
    w = so.people(rng, arch, level)
    _talk(rng, w, row["talk"])
    for r in w["record"]:
        del r[len(r) - row["cut"]:]
    H = so.known(w)
    if H is None:
        return None
    w["purse"], short = row["purse"], list(so.readers(w).values())
    for _ in range(8):
        w.update(so.moves(rng, w), start=[rng.randint(3, 7) for _ in so.I])
        if _fine(rng, w, H, short, row["ask"], arch["lot"], row["near"]):
            return w
    return None


def _near(w, short, zero, one):
    """The share of all packages that earn 90 or more: where it is large, almost any package will do and nothing has to be worked out."""
    good = [so.share(_met(c, pay), zero, one) >= Fraction(9, 10) for c in short.values() for pay in _splits(w["purse"])]
    return Fraction(sum(good), len(good))


def _fine(rng, w, H, readers, ask, lot, near):
    """Whether the choice matters and short cuts fail. The demands are set by what is known of the parties and never by what is true: each is a standing that comes up fairly often."""
    W, calm = so.World(w), _calm(w)
    ends, blind, seem = _ends(w, H, W), _ends(calm, H), [_ends(w, r) for r in readers]
    pool = Counter()
    for row in ends.values():
        pool.update(row)
    pool.pop(None, None)
    if not pool:
        return False
    seen = rng.choices(list(pool), list(pool.values()), k=200)
    for _ in range(6):
        w["demands"] = [max(1, sorted(v[p] for v in seen)[int(len(seen) * rng.uniform(0.4, 0.8))]) for p in range(3)]
        short = _short(w, ends)
        one, *best = _pick(w, short)
        if one < Fraction(2, 5):
            continue
        picks = [_pick(w, _short(w, r))[1:] for r in [blind] + seem]
        worth = [_met(short[ms], pay) for ms, pay in picks]
        zero = max(worth)
        if one - zero < Fraction(1, 4) or zero > one * Fraction(3, 5) or _near(w, short, zero, one) > near:
            continue
        w["cases"] = _cases(rng, _table(w, H, W), [_table(w, r) for r in readers] + ([_table(calm, H)] if readers else []), w, ask, lot)
        if w["cases"] is None:
            return False
        w["best"] = [_plain(*best), _plain(*picks[worth.index(zero)])]
        return True
    return False


def _plain(ms, pay):
    return [list(ms), list(pay)]


# ---- solver and checker ----

def _say(c):
    return "yes" if c > Fraction(1, 2) else "no"


def solve(w):
    H, W = so.known(w), so.World(w)
    short, table = _short(w, _ends(w, H, W)), _table(w, H, W)
    ms, pay = w["best"][1]
    return {"package": [str(_pick(w, short)[0]), str(_met(short[tuple(ms)], pay))], "together": [_say(_yes(w, q, table)) for q in w["cases"]]}


def check(w):
    """The same from the wording: every row of measures is lived through by itself, with and without the event, and every payment within the purse is tried."""
    H, n, e = so.brute(w), w["z"]["rounds"], w["event"]
    mass, add = sum(x for x, _ in H), lambda s, d: [min(10, max(0, a + b)) for a, b in zip(s, d)]

    @functools.cache
    def after(h, st, m, hit):
        return so.again(w, w, h, st, m, hit)[0]

    def tenths(st, m):
        """The chance of the event in tenths: the figure it hangs on once the measure has been taken."""
        now, brings = list(st[0]), w["measures"][m]["do"]
        for kind, *what in (w["laws"][i]["then"] for i in sorted(st[1])):
            if kind == "drift":
                now = add(now, what[0])
            elif kind == "wear" and what[0] == m:
                brings = what[1]
        return add(now, brings)[e["on"]]

    def stands(h, st):
        """What each party's aim in force comes to."""
        return tuple(sum(a * x for a, x in zip(agenda if st[0][f] >= least else own, st[0])) for own, agenda, (f, least) in h)

    pays = [y for y in itertools.product(range(w["purse"] + 1), repeat=3) if sum(y) <= w["purse"]]
    worth, can = {}, [set() for _ in w["cases"]]
    for ms in itertools.product(range(len(w["measures"])), repeat=n):
        ends = Counter()
        for i, (x, h) in enumerate(H):
            for hits in itertools.product((False, True) if e else (False,), repeat=n):
                st, chance = (tuple(w["start"]), frozenset(), False), x
                for m, hit in zip(ms, hits):
                    c = tenths(st, m) if e and not st[2] else 0
                    chance *= c if hit else 10 - c
                    st = after(h, st, m, hit) if chance or not any(hits) else st
                if st[2]:
                    continue
                if chance:
                    ends[stands(h, st)] += chance
                if not any(hits):
                    has = stands(h, st)
                    for j, q in enumerate(w["cases"]):
                        left = w["purse"]
                        for p, d in q:
                            left -= max(0, d - has[p])
                        if left >= 0:
                            can[j].add(i)
        for pay in pays:
            worth[ms, pay] = sum(x for has, x in ends.items() if all(a + b >= d for a, b, d in zip(has, pay, w["demands"])))
    best, short = [(tuple(ms), tuple(pay)) for ms, pay in w["best"]]
    if worth[best] != max(worth.values()):
        return None
    whole = mass * 10 ** n
    return {"package": [str(Fraction(worth[best], whole)), str(Fraction(worth[short], whole))], "together": ["yes" if 2 * sum(H[i][0] for i in c) > mass else "no" for c in can]}


# ---- the words ----

def render(w):
    P, n = so.names(w), w["z"]["rounds"]
    rules = [x.replace("the result is −20 whatever the other figures are", "no demand is met, whatever is paid") for x in so.rules(w, w, n)]
    two = w["z"]["hide"] >= 2
    return "\n".join(so.tell(w, w["start"]) + ["", "The package. " + rules[0]] + rules[1:] + so.menu(w, w) + [
        "", f"The demands. A party's standing is worked out once, on the figures as they stand after the last round: it is the value there of {'the aim that is in force on these figures' if two else 'its aim'}, plus what the party has been paid. Its demand is met if its standing is at least the number stated. "
        + ", ".join(f"{P[p]} demands {d}" for p, d in enumerate(w["demands"])) + ". The numbers were set by an outsider who knows no more of the parties than is told here, so they say nothing about their aims.",
        "", f"Side-payments. {w['polity']} has a purse of {w['purse']} {w['unit']}. It may split it among the parties in whole numbers, and need not spend it all. A payment adds its amount to the standing of the party that gets it. Payments are made after the last round; they change no figure, and no party reckons with them when it acts.",
        "", f"A package is {'the measure taken' if n == 1 else f'a measure for each of the {n} rounds'} and the split of the purse, all settled beforehand."])


def questions(w, ans):
    P, n, k = so.names(w), w["z"]["rounds"], len(w["cases"])
    hidden = w["z"]["hide"] and not w.get("told")
    q = ["Question. (1) " + ("Which package has the highest chance of meeting all three demands together?" if hidden or w["event"] else "Which package meets all three demands together?") + (" The chance is taken over the event happening or not in each round, as stated." if w["event"] else "") + so.averaged(w).replace("this is averaged", "the chance is averaged")
         + (" Credit grows with the chance, so a good package that is not the best earns part." if hidden or w["event"] else ""),
         f"(2) Now suppose other demands instead of those above, with the same start, measures, rules and purse{', and leave out the event altogether, whatever its chance would be' if w['event'] else ''}. For each line below: is there a package that meets all the demands in that line together (a party that is not named demands nothing)? Take each line by itself; these numbers too say nothing about the aims."
         + (" Reckon as if the package could be chosen knowing what the parties want: the question is whether one exists. Name the likelier answer, yes or no." if hidden else " Answer yes or no.")]
    q += [f"{'abcd'[i]}) " + ", ".join(f"{P[p]} at least {d}" for p, d in c) for i, c in enumerate(w["cases"])]
    q.append(f'"measures" lists the measure of each round in order, "pay" what {P[0]}, {P[1]} and {P[2]} are paid, in this order. The two parts count the same. End with a last line in exactly this form: FINAL: {{"measures": [' + ", ".join(['"M<number>"'] * n)
             + '], "pay": [<number>, <number>, <number>], "together": [' + ", ".join(f'"<{"abcd"[i]}>"' for i in range(k)) + "]}")
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(_final(w["best"][0], ans["together"])), "w": w}]


def _final(best, together):
    return {"measures": [f"M{m + 1}" for m in best[0]], "pay": list(best[1]), "together": together}


# ---- scoring ----

def parts(question, final):
    """{part: 0 to 1}."""
    w, out = question["w"], {"package": 0.0, "together": 0.0}
    H, ms, pay, says = so.known(w), so.named(final, "measures"), so.named(final, "pay"), so.named(final, "together")
    if isinstance(ms, list) and len(ms) == w["z"]["rounds"] and isinstance(pay, list) and len(pay) == 3:
        ms = tuple(so.number(x, "M", len(w["measures"])) for x in ms)
        if None not in ms and all(type(x) in (int, float) and x >= 0 and x == int(x) for x in pay) and sum(pay) <= w["purse"]:
            one, zero = map(Fraction, question["answer"]["package"])
            out["package"] = so.share(_met(_short(w, _ends(w, H))[ms], pay), zero, one)
    if isinstance(says, list) and len(says) == len(w["cases"]):
        table = _table(w, H)
        for q, x in zip(w["cases"], says):
            c, x = _yes(w, q, table), {True: "yes", False: "no"}.get(x, x) if isinstance(x, (bool, str)) else ""
            if x.strip().lower() in ("yes", "no"):
                out["together"] += so.share(c if x.strip().lower() == "yes" else 1 - c, Fraction(1, 2), max(c, 1 - c)) / len(says)
    return out


def score(question, final):
    """Half for the package, half for what can be met together."""
    p = parts(question, final)
    r = (p["package"] + p["together"]) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    if kind == "do_nothing":
        return _final([[0] * w["z"]["rounds"], [0, 0, 0]], ["no"] * len(w["cases"]))
    if kind == "random":
        return _final([[rng.randrange(len(w["measures"])) for _ in range(w["z"]["rounds"])], rng.choice(_splits(w["purse"]))], [rng.choice(["yes", "no"]) for _ in w["cases"]])
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r = so.readers(w)["single"]
        t = _table(w, r)
        return _final(_pick(w, _short(w, _ends(w, r)))[1:], [_say(_yes(w, c, t)) for c in w["cases"]])
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
