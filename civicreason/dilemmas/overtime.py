"""overtime: which standing policy ends best, and what becomes of it in the long run?

The polity fixes one standing policy, a plain rule for which measure is taken in a round, and keeps to it. Every round the measure
is taken, the parties react in turn (`society`), and laws come into force through what was done. Nothing is left to chance, so for given
aims every course is certain. The first part asks which policy ends best after a stated number of rounds. The second asks what becomes of
some policies if they are followed for ever: the figures are whole numbers, so every course in the end settles, turns in circles or (from
point 5) breaks down; and, from point 5, the lowest starting unrest with which a policy breaks down, its tipping point.

A policy is worth what it brings on average over every set of aims that fits what is known. 0 is the better of two short ways: the policy
of somebody who reckons with no reactions, and an even guess among the policies; 1 is the best policy. A fate or a tipping point is worth
its chance; 0 is an even guess among the answers offered, 1 the likeliest. Solver: every course is followed until a state comes back, and
everything is read off that one list. Checker: `society.brute` and `society.again`, the policies read afresh, the rounds counted
out one by one, and the long run found by two walkers, one twice as fast as the other.
"""
import json
import sys
from fractions import Fraction

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "overtime"
_ROWS = {  # rounds, policies on offer, measures, laws, fates asked for, whether a tipping point is asked for (and unrest at 10 ends the world)
    1: (2, 3, 3, 0, 2, False), 2: (3, 3, 3, 0, 2, False), 3: (3, 4, 4, 1, 2, False), 4: (4, 4, 4, 1, 2, False), 5: (5, 4, 4, 2, 2, True), 6: (6, 5, 4, 2, 2, True),
    7: (7, 5, 4, 2, 3, True), 8: (8, 5, 4, 3, 3, True), 9: (9, 5, 4, 3, 3, True), 10: (10, 5, 4, 4, 3, True), 11: (11, 5, 4, 4, 3, True)}
SOON = {1: 4, 2: 8}  # at the first points the long run asked for has shown itself after so many rounds
LEVELS = {x: dict(z, event=False, **dict(zip(("rounds", "policies", "k", "laws", "ask", "tip"), _ROWS[x]))) for x, z in so.LEAN.items()}
FATES = ["settles", "circles", "breaks down"]
STARTS = [str(u) for u in range(11)] + ["never"]


# ---- policies ----

def _policies(rng, n, do):
    """n different policies: measures in turn (one, two or three rounds long), by a figure as it stands, or one until a figure has been reached and then another.
    do: what the measures bring. A policy that goes by a figure mostly takes the measure that holds the figure down while it is high."""
    out, k = [], len(do)
    while len(out) < n:
        a, b = rng.sample(range(k), 2)
        kind = rng.choice(["always", "turns", "if", "if", "until"])
        if kind in ("always", "turns"):
            p = {"kind": "turns", "seq": [a] if kind == "always" else rng.choice([[a, b], [a, a, b]])}
        else:
            f = rng.randrange(4)
            if kind == "if" and do[a][f] > do[b][f] and rng.random() < 0.7:
                a, b = b, a
            p = {"kind": kind, "a": a, "b": b, "f": f, "t": rng.randint(4, 8)}
        if p not in out:
            out.append(p)
    return out


def _measure(p, mem, s):
    """The measure the policy takes in a round that starts from the figures s. mem: the place in the turn, or whether the figure has been reached."""
    if p["kind"] == "turns":
        return p["seq"][mem]
    return p["a"] if (s[p["f"]] >= p["t"] if p["kind"] == "if" else not mem) else p["b"]


def _recall(p, mem, s):
    """What the policy remembers after a round that ended with the figures s."""
    return (mem + 1) % len(p["seq"]) if p["kind"] == "turns" else int(mem or s[p["f"]] >= p["t"]) if p["kind"] == "until" else 0


def _course(W, h, p, s):
    """(states, place): the states of the world from the start to the last new one, and the place in that list to which the course then returns."""
    st, mem, seen, past = so.start(s), 0, {}, []
    while (st, mem) not in seen:
        seen[st, mem] = len(past)
        past.append(st)
        st = W.step(h, st, _measure(p, mem, st[0]))[0]
        mem = _recall(p, mem, st[0])
    return past, seen[st, mem]


def _after(course, n):
    """The state after n rounds."""
    past, i = course
    return past[n if n < len(past) else i + (n - i) % (len(past) - i)]


def _fate(course):
    past, i = course
    return "breaks down" if past[-1][2] else "settles" if len({st[0] for st in past[i:]}) == 1 else "circles"


def _rows(w, W, H, p):
    """[(weight, course)] of policy p over the sets of aims H."""
    return [(k, _course(W, h, p, w["start"])) for k, h in H]


def _worth(W, rows, n):
    """The average result after n rounds."""
    return so.mean(rows, lambda c: W.result(_after(c, n)))


def _tips(w, W, H, p):
    """{lowest starting unrest with which p breaks down: chance}"""
    return so.odds(H, lambda h: next((str(u) for u in range(11) if _fate(_course(W, h, p, w["start"][:3] + [u])) == "breaks down"), "never"))


def _pick(values):
    return values.index(max(values))


def _deaf(w):
    """The world of somebody who reckons with no reactions at all."""
    return so.World(dict(w, measures=[dict(q, opens=[[], [], []]) for q in w["measures"]]))


def _top(c, order):
    """The likeliest outcome, the first of equals."""
    return max(order, key=lambda x: (c.get(x, 0), -order.index(x)))


# ---- which cases are kept ----

def draw(rng, level, arch):
    w = so.people(rng, arch, level, dial=so.LEAN)
    z = w["z"] = dict(LEVELS[level])
    H = so.known(w)
    if H is None:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    offer = FATES if z["tip"] else FATES[:2]
    # the fates to be asked for are settled by the lot of the scenario, so that each comes up as often as the others and none is a safe guess
    want = [offer[int(arch["lot"] * len(offer) ** (i + 1)) % len(offer)] for i in range(z["ask"])]
    if z["ask"] == 3 and len(set(want)) == 1:
        want[2] = offer[(offer.index(want[2]) + 1) % 3]  # three times the same is too rare to be found
    never = z["tip"] and int(arch["lot"] * 10 ** 6) % 6 == 0  # one tipping point in six is that there is none
    short = so.readers(w)
    for _ in range(12):
        w.update(so.moves(rng, w, z["k"], z["laws"]), start=[rng.randint(3, 7) for _ in so.I])
        worn = [x["then"][1] for x in w["laws"] if x["then"][0] == "wear"]
        if len(set(worn)) == len(worn) and _offer(rng, w, H, short, want, never):
            return w
    return None


def _offer(rng, w, H, short, want, never):
    """Puts together policies among which the choice matters and short cuts fail, some of them with the fates wanted. False if this world has none.
    Sought on the likeliest sets of aims alone, which takes a fraction of the work, and then tried on all."""
    z, W = w["z"], so.World(w)
    few = sorted(H, key=lambda y: -y[0])[:5]
    slack = 0.1 if len(few) < len(H) else 0
    pool = _policies(rng, 3 * z["policies"], [q["do"] for q in w["measures"]])
    rows = [_rows(w, W, few, p) for p in pool]
    # measures in turn nearly always circle or break down, so the fate of such a policy is no question
    fates = lambda rows, ps: {i: so.odds(rows[i], _fate) for i, p in enumerate(ps) if len(p.get("seq", "1")) == 1 and max(len(c[0]) for _, c in rows[i]) <= SOON.get(w["x"], 999)}
    asked = _choose(rng, fates(rows, pool), want, slack)
    if asked is None:
        return False
    fixed = set(asked)
    if z["tip"]:
        tipping = next((i for i in rng.sample(range(len(pool)), 6) if _tells(_tips(w, W, few, pool[i]), never, slack)), None)
        if tipping is None:
            return False
        fixed.add(tipping)
    others = [i for i in range(len(pool)) if i not in fixed]
    marks = _marks(w, W, few, short, pool, rows)
    mix = lambda ids: rng.sample(ids, len(ids))  # settled before the tests: the order decides between equals
    ids = next((ids for ids in (mix([*fixed, *rng.sample(others, z["policies"] - len(fixed))]) for _ in range(100)) if _matters(marks, ids, slack)), None)
    if ids is None:
        return False
    ps = w["policies"] = [pool[i] for i in ids]
    w["asked"], w["tipping"] = sorted(map(ids.index, asked)), ids.index(tipping) if z["tip"] else None
    if not slack:
        return True
    rows = [_rows(w, W, H, p) for p in ps]
    return (_matters(_marks(w, W, H, short, ps, rows), range(len(ps)), 0) and _choose(rng, {i: c for i, c in fates(rows, ps).items() if i in w["asked"]}, want, 0) is not None
            and (not z["tip"] or _tells(_tips(w, W, H, ps[w["tipping"]]), never, 0)))


def _choose(rng, chances, want, slack):
    """For each fate wanted a policy of its own that most likely comes to it, or None. chances: {policy: {fate: chance}}"""
    out = []
    for f in want:
        ids = [i for i, c in chances.items() if i not in out and c.get(f, 0) >= 0.6 - slack]
        if not ids:
            return None
        out.append(rng.choice(ids))
    return out


def _tells(tips, never, slack):
    """Whether a tipping point is a fit question: what is known goes some way to settle it, and it is not at 0."""
    top = _top(tips, STARTS)
    return tips[top] >= 0.4 - slack and top != "0" and (top == "never") == never


def _marks(w, W, G, short, ps, rows):
    """What every policy is worth, and then what it seems worth on each short way: with no reactions, by the first rounds, without the laws, the parties taken for what they seem."""
    n, deaf, free = w["z"]["rounds"], _deaf(w), so.World(dict(w, laws=[]))
    out = [[_worth(W, r, n) for r in rows], [_worth(deaf, _rows(w, deaf, G[:1], p), n) for p in ps]]
    if w["z"]["hide"] > 1:
        out += [[_worth(W, r, max(1, n // 4)) for r in rows], [_worth(free, _rows(w, free, G, p), n) for p in ps]] + [[_worth(W, _rows(w, W, r, p), n) for p in ps] for r in short.values()]
    return out


def _matters(marks, ids, slack):
    v, blind, *ways = [[m[i] for i in ids] for m in marks]
    zero, one = _zero(v, blind), max(v)
    return v.count(one) == 1 and one - zero >= 3 - 5 * slack and all(so.share(v[_pick(m)], zero, one) <= 0.6 + slack for m in ways)


def _zero(v, blind):
    """What is worth nothing: the better of the policy that looks best with no reactions and an even guess."""
    return max(v[_pick(blind)], Fraction(sum(v), len(v)))


# ---- solver and checker ----

def solve(w):
    H, W, deaf, n, ps = so.known(w), so.World(w), _deaf(w), w["z"]["rounds"], w["policies"]
    rows = [_rows(w, W, H, p) for p in ps]
    v = [_worth(W, r, n) for r in rows]
    fates = {f"P{i + 1}": so.odds(rows[i], _fate) for i in w["asked"]}
    tips = _tips(w, W, H, ps[w["tipping"]]) if w["z"]["tip"] else {}
    text = lambda c: {k: str(x) for k, x in c.items()}
    return {"values": [str(x) for x in v], "zero": str(_zero(v, [_worth(deaf, _rows(w, deaf, H[:1], p), n) for p in ps])), "fates": {p: text(c) for p, c in fates.items()}, "tips": text(tips),
            "final": _final(v, fates, tips)}


def _final(v, fates, tips):
    return {"best": f"P{_pick(v) + 1}", "fate": {p: _top(c, FATES) for p, c in fates.items()}, **({"tipping": _top(tips, STARTS)} if tips else {})}


def check(w):
    """The same from the wording."""
    H, n = so.brute(w), w["z"]["rounds"]
    mass = sum(x for x, _ in H)

    def walker(h, p, v):
        """One round of policy p as a function: (what the world is like, what the policy has to bear in mind) -> the same a round later."""
        been = {}

        def go(at):
            if at not in been:
                world, note = at
                if "seq" in p:
                    m, note = p["seq"][note], 0 if note + 1 == len(p["seq"]) else note + 1
                elif p["kind"] == "if":
                    m = p["b"] if world[0][p["f"]] < p["t"] else p["a"]
                else:
                    m = [p["a"], p["b"]][note]
                world = so.again(w, v, h, world, m, False)[0]
                if p["kind"] == "until" and world[0][p["f"]] >= p["t"]:
                    note = 1
                been[at] = world, note
            return been[at]
        return go

    begin = lambda u=None: (((*w["start"][:3], w["start"][3] if u is None else u), frozenset(), False), 0)

    def ends(p, hs, v):
        total = 0
        for x, h in hs:
            go, at = walker(h, p, v), begin()
            for _ in range(n):
                at = go(at)
            total += x * (-20 if at[0][2] else sum(a * b for a, b in zip(w["weights"], at[0][0])))
        return total

    def fate(go, at):
        slow, fast = go(at), go(go(at))
        while slow != fast:
            slow, fast = go(slow), go(go(fast))
        if slow[0][2]:
            return "breaks down"
        moved, x = False, go(slow)
        while x != slow:
            moved, x = moved or x[0][0] != slow[0][0], go(x)
        return "circles" if moved else "settles"

    def chances(outcome):
        c = {}
        for x, h in H:
            y = outcome(h)
            c[y] = c.get(y, 0) + x
        return c

    def tipping(h):
        go = walker(h, w["policies"][w["tipping"]], w)
        low = [u for u in range(11) if fate(go, begin(u)) == "breaks down"]
        return str(low[0]) if low else "never"

    v = [Fraction(ends(p, H, w), mass) for p in w["policies"]]
    deaf = dict(w, measures=[{"do": q["do"], "opens": [[], [], []]} for q in w["measures"]])
    calm = [ends(p, [(1, H[0][1])], deaf) for p in w["policies"]]
    fates = {f"P{i + 1}": chances(lambda h: fate(walker(h, w["policies"][i], w), begin())) for i in w["asked"]}
    tips = chances(tipping) if w["z"]["tip"] else {}
    first = lambda c, order: next(x for x in order if c.get(x) == max(c.values()))
    text = lambda c: {k: str(Fraction(x, mass)) for k, x in c.items()}
    final = {"best": next(f"P{i + 1}" for i, x in enumerate(v) if x == max(v)), "fate": {p: first(c, ("settles", "circles", "breaks down")) for p, c in fates.items()}}
    if tips:
        final["tipping"] = first(tips, [*map(str, range(11)), "never"])
    return {"values": list(map(str, v)), "zero": str(max(v[calm.index(max(calm))], Fraction(sum(v), len(v)))), "fates": {p: text(c) for p, c in fates.items()}, "tips": text(tips), "final": final}


# ---- the words ----

def _policy_text(p):
    if p["kind"] == "turns":
        q = [f"M{m + 1}" for m in p["seq"]]
        return f"{q[0]} in every round." if len(q) == 1 else f"{', then '.join(q)}, then from the beginning again ({', '.join((q * 3)[:6])} and so on)."
    a, b, f = f"M{p['a'] + 1}", f"M{p['b'] + 1}", so.FIGURES[p["f"]]
    if p["kind"] == "if":
        return f"{a} in every round that starts with {f} at {p['t']} or more, {b} in every other round."
    return f"{a} until {f} has once stood at {p['t']} or more at the end of a round; from the next round on {b}, for good."


def render(w):
    n = w["z"]["rounds"]
    first, *rest = so.rules(w, w, n)
    out = so.tell(w, w["start"]) + ["", f"The decision. {w['polity']} does not decide round by round. It fixes one standing policy now, and the policy says which measure is taken in each round. {first}"] + rest
    if sum(x["then"][0] == "drift" for x in w["laws"]) > 1:
        out.append("If several rules in force change the figures at the beginning of a round, their changes are applied one after the other in the order listed.")
    out += so.menu(w, w) + ["", "Policies on offer. A policy goes by the figures as the round before has left them (in the first round: by the figures as they stand now), before anything else happens in the round."]
    out += [f"- P{i + 1}: {_policy_text(p)}" for i, p in enumerate(w["policies"])]
    return "\n".join(out + ["", f"The result is counted once, after round {n}: {so.total(w['weights'])}, in {w['unit']}."])


def _and(xs):
    return ", ".join(xs[:-1]) + " and " + xs[-1]


def questions(w, ans):
    n, z, asked = w["z"]["rounds"], w["z"], [f"P{i + 1}" for i in w["asked"]]
    likely = "" if z["hide"] == 0 else " Name the likeliest, given what is known."
    q = [f"Question. (1) Which policy has the highest {'' if z['hide'] == 0 else 'average '}result after {n} rounds?{so.averaged(w)} Credit grows with what a policy brings, so a good policy that is not the best may earn part.",
         f"(2) Now suppose that a policy is followed not for {n} rounds but for ever, with everything else as described. Its course then has one of these fates:",
         "- settles: from some round on, all four figures at the end of a round are the same as at the end of the round before, for good (whichever measures are taken)" + (", and public order never breaks down." if z["tip"] else "."),
         "- circles: the figures never come to rest like that" + (", and public order never breaks down either" if z["tip"] else "") + ". They keep changing, and in the end they run through the same series of rounds again and again."]
    if z["tip"]:
        q.append("- breaks down: at the end of some round, however late, unrest stands at 10 and public order breaks down.")
    q.append(f"What is the fate of {_and(asked)}, each starting from the figures as they stand now?" + likely.replace("likeliest", "likeliest fate for each"))
    if z["tip"]:
        q.append(f"And the tipping point of P{w['tipping'] + 1}: suppose unrest stood at another figure now, with the other three figures as stated. What is the lowest starting figure for unrest, from 0 to 10, with which P{w['tipping'] + 1} breaks down if followed for ever? "
                 "Only the end of a round counts, so a start at 10 is not yet a breakdown; and a policy that breaks down from one figure need not do so from every higher one. If it breaks down from none of them, the answer is \"never\"." + likely)
    form = '{"best": "P<number>", "fate": {' + ", ".join(f'"{p}": "<fate>"' for p in asked) + "}" + (', "tipping": "<number or never>"' if z["tip"] else "") + "}"
    q.append(f"Parts (1) and (2) count the same{', and within (2) every answer counts the same' if len(asked) + z['tip'] > 1 else ''}. End with a last line in exactly this form: FINAL: {form}")
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(ans["final"]), "w": w}]


# ---- scoring ----

def _chance(c, x, among):
    c = {k: Fraction(v) for k, v in c.items()}
    x = " ".join(str(x).lower().split()) if isinstance(x, (str, int)) and not isinstance(x, bool) else ""
    return so.share(c.get(x, Fraction(0)), Fraction(1, among), max(c.values()))


def parts(question, final):
    """{part: 0 to 1}."""
    w, a = question["w"], question["answer"]
    v, i = [Fraction(x) for x in a["values"]], so.number(so.named(final, "best"), "P", len(w["policies"]))
    fate = so.named(final, "fate")
    out = {"best": 0.0 if i is None else so.share(v[i], Fraction(a["zero"]), max(v))}
    out.update({p: _chance(c, so.get(fate, p), 3 if w["z"]["tip"] else 2) for p, c in a["fates"].items()})
    if a["tips"]:
        out["tipping"] = _chance(a["tips"], so.named(final, "tipping"), len(STARTS))
    return out


def score(question, final):
    """Half for the policy, half for the long run."""
    p = parts(question, final)
    run = [v for k, v in p.items() if k != "best"]
    r = (p["best"] + sum(run) / len(run)) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    offer = FATES if w["z"]["tip"] else FATES[:2]
    if kind in ("do_nothing", "random"):
        one = (lambda xs: xs[0]) if kind == "do_nothing" else rng.choice
        return {"best": f"P{one(range(len(w['policies']))) + 1}", "fate": {f"P{i + 1}": one(offer) for i in w["asked"]}, **({"tipping": one(STARTS[::-1])} if w["z"]["tip"] else {})}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r, W, ps = so.readers(w)["single"], so.World(w), w["policies"]
        rows = [_rows(w, W, r, p) for p in ps]
        return _final([_worth(W, x, w["z"]["rounds"]) for x in rows], {f"P{i + 1}": so.odds(rows[i], _fate) for i in w["asked"]}, _tips(w, W, r, ps[w["tipping"]]) if w["z"]["tip"] else {})
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
