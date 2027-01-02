"""delay: who gives way in a standoff in which every turn of holding out costs all, when, and how should the polity step in?

Two of the parties of `society` (all three from point 5) are in a standoff over something one of them must concede. They move in rotation; the side to move concedes or
holds. A turn that is held changes the figures, later turns more than early ones; a concession brings a change that depends on who makes it; after the last turn the talks
collapse. A side concedes if that leaves its aim higher than holding does. Some sides expect no more than that the next one gives way; others look ahead to the end, knowing
what all want. Rules may come into force through what is done. The polity can step in once, before the first turn. The deeds of `society` are only what the record is written in.

First part: which intervention brings the highest average result. 0 is the better of two short ways: the intervention that looks best to somebody who expects the first side to
concede at once, and an even guess; 1 is the best intervention. Second part: in which turn somebody gives way under some of them, which also says who (worth the
chance of the answer; 0 is an even guess among the turns and "nobody", 1 the likeliest) and, from point 5, which intervention makes it most likely that a certain party is the
one that gives way (0 is what the interventions reach on average, 1 the best of them).

Solver: turn by turn as a recursion that asks what comes after holding. Checker: `society.brute`; the course in which all hold is written down first and then read from the
last turn back to the first.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "delay"
# sides. turns: to the deadline. k: interventions. laws. look: sides that look ahead to the end. ask: interventions whose outcome is asked for. push: whether part 2 also asks what makes a party give way.
_SIZE = {1: (2, 3, 3, 0, 0, 1, False), 2: (2, 4, 4, 0, 0, 2, False), 3: (2, 4, 4, 0, 1, 2, False), 4: (2, 5, 5, 0, 1, 2, False), 5: (3, 5, 5, 0, 2, 2, True), 6: (3, 6, 5, 0, 2, 2, True), 7: (3, 6, 5, 1, 3, 2, True),
         8: (3, 7, 6, 1, 3, 2, True), 9: (3, 8, 6, 2, 3, 2, True), 10: (3, 9, 6, 2, 3, 2, True), 11: (3, 10, 7, 3, 3, 2, True)}
LEVELS = {x: dict(z, **dict(zip(("sides", "turns", "k", "laws", "look", "ask", "push"), _SIZE[x]))) for x, z in so.DIAL.items()}


# ---- how a standoff goes ----

def _game(w, O):
    """The standoff as intervention O leaves it."""
    g = {k: w[k] for k in ("turns", "order", "give", "hold", "late", "collapse", "laws", "look", "tip")}
    if O["kind"] in ("turns", "order", "hold"):
        g[O["kind"]] = O["to"]
    if O["kind"] in ("give", "look"):
        g[O["kind"]] = [O["to"] if p == O["side"] else x for p, x in enumerate(g[O["kind"]])]
    return g


def _run(g, h, s, on, t):
    """(figures at the end, whether public order broke down, turn in which a side gave way or 0) from turn t on, which starts from the figures s with the rules `on` in force (one bit each)."""
    force = [x["then"] for i, x in enumerate(g["laws"]) if on >> i & 1]
    collapse = next((x[1] for x in force if x[0] == "collapse"), g["collapse"])
    if t > g["turns"]:
        return so.move(s, collapse), False, 0
    for x in force:
        if x[0] == "drift":
            s = so.move(s, x[1])
    n = len(g["order"])
    p, after = g["order"][(t - 1) % n], g["order"][t % n]
    give = lambda q: next((x[2] for x in force if x[0] == "give" and x[1] == q), g["give"][q])
    yes, held = so.move(s, give(p)), so.move(s, g["hold"][t >= g["late"]])

    def rest():
        if g["tip"] and held[3] == 10:
            return held, True, 0
        new = sum(1 << i for i, x in enumerate(g["laws"]) if not on >> i & 1 and (held[x["when"][1]] >= x["when"][2] if x["when"][0] == "figure" else x["when"][1] == p and (t - 1) // n + 1 == x["when"][2]))
        return _run(g, h, held, on | new, t + 1)

    end = rest() if g["look"][p] else (so.move(held, give(after) if t < g["turns"] else collapse),)
    a = so.in_force(h[p], s)
    return (yes, False, t) if so.dot(a, yes) > so.dot(a, end[0]) else end if g["look"][p] else rest()


def _course(w, O, H, how=_run):
    """How intervention O fares over H: its average result (value), the chance of each turn to be the one in which a side gives way (turns; 0: nobody) and of each party to be that side (who)."""
    g, ev = _game(w, O), w["event"]
    s = so.move(w["start"], O["now"])
    starts = [(m, x) for m, x in ((s[ev["on"]], so.move(s, ev["do"])), (10 - s[ev["on"]], s)) if m] if ev else [(1, s)]
    value, turns, who = 0, Counter(), Counter()
    for k, h in H:
        for m, x in starts:
            end, broken, t = (x, False, 0) if O["kind"] == "settle" else how(g, h, x, 0, 1)
            value += k * m * (-20 if broken else so.dot(w["weights"], end))
            turns[t] += k * m
            if t:
                who[g["order"][(t - 1) % len(g["order"])]] += k * m
    mass = sum(k for k, _ in H) * (10 if ev else 1)
    return {"value": Fraction(value, mass), "turns": {t: Fraction(k, mass) for t, k in turns.items()}, "who": {p: Fraction(k, mass) for p, k in who.items()}}


def _at_once(g, h, s, on, t):
    """What somebody expects who takes the first side to concede at once."""
    return so.move(s, g["give"][g["order"][0]]), False, 1


def _never(g, h, s, on, t):
    """What somebody expects who takes every side to hold to the end."""
    for t in range(1, g["turns"] + 1):
        s = so.move(s, g["hold"][t >= g["late"]])
    return so.move(s, g["collapse"]), False, 0


# ---- drawing a case ----

def _some(rng, n, most=3):
    """A change to n of the four figures."""
    at = rng.sample(so.I, n)
    return [rng.choice((-1, 1)) * rng.randint(1, most) if i in at else 0 for i in so.I]


def _harm(rng, n, most):
    """A change for the worse in n of the four figures; unrest rises by 1 at most, or a long standoff would always end in a breakdown."""
    at = rng.sample(so.I, n)
    return [(1 if i == 3 else -rng.randint(1, most)) if i in at else 0 for i in so.I]


def _standoff(rng, w, few):
    """The standoff before the polity steps in. What a side's own concession brings is the least welcome to it of a few, judged by what is known: nobody holds out over what suits it."""
    z = w["z"]
    order = rng.sample(range(3), z["sides"])
    look = set(rng.sample(order, z["look"]))
    like = lambda p, d: sum(k * so.dot(so.in_force(h[p], w["start"]), so.move(w["start"], d)) for k, h in few)
    w.update(order=order, look=[p in look for p in range(3)], turns=z["turns"], late=rng.randint(2, z["turns"] // 2 + 1), hold=[_harm(rng, rng.choice((1, 2)), 1), _harm(rng, 2, 2)], collapse=_harm(rng, 3, 3),
             give=[min([_some(rng, rng.choice((3, 4))) for _ in range(rng.choice((1, 2, 3)))], key=lambda d: like(p, d)) if p in order else None for p in range(3)])
    w["laws"] = []
    for kind in rng.sample(["drift", "give", "collapse"], z["laws"]):
        p = rng.choice(order)
        when = ["held", rng.choice(order), rng.choice((1, 1, 2))] if rng.random() < 0.6 else ["figure", rng.randrange(4), rng.randint(6, 8)]
        w["laws"].append({"when": when, "then": ["drift", _some(rng, 2, 1)] if kind == "drift" else ["give", p, _some(rng, 3)] if kind == "give" else ["collapse", _some(rng, 3)]})


def _option(rng, w):
    """An intervention. All but the first kind have a price: a change right now."""
    kind = rng.choice(["none", "turns", "give", "give", "give", "hold", "hold", "order", "settle"] + ["look"] * (0 < sum(w["look"]) < len(w["order"])))
    O = {"kind": kind, "now": [0] * 4 if kind == "none" else _some(rng, rng.choice((3, 4))) if kind == "settle" else _harm(rng, 1, 1)}
    if kind == "turns":
        O["to"] = rng.choice([t for t in range(max(2, w["turns"] - 3), w["turns"] + 3) if t != w["turns"]])
    if kind == "order":
        O["to"] = rng.choice([o for o in (rng.sample(w["order"], len(w["order"])) for _ in range(20)) if o != w["order"]])
    if kind == "hold":
        O["to"] = [_harm(rng, 2, 2), _harm(rng, 3, 2)] if rng.random() < 0.7 else [_harm(rng, 1, 1)] * 2
    if kind == "give":
        O["side"] = rng.choice(w["order"])
        O["to"] = [min(3, max(-3, x + y)) for x, y in zip(w["give"][O["side"]], _some(rng, 2))]
    if kind == "look":
        O["side"], O["to"] = rng.choice([p for p in w["order"] if not w["look"][p]]), True
    return O


def _likeliest(c):
    """The likeliest outcome, the lowest of equals."""
    return min(c, key=lambda t: (-c[t], t))


def _facts(w, O, G, few, short):
    """How intervention O fares, and what somebody would take it to be worth who goes a short way, with how far that way may lead."""
    seem = [_course(w, O, r) for r in short]
    t = dict(_course(w, O, G), O=O, naive=_course(w, O, few[:1], _at_once)["value"], seem=seem, ways=[(y["value"], 0.6) for y in seem])
    if w["x"] >= 5:  # nobody looks ahead; nobody ever gives way; no rules
        t["ways"] += [(_course(dict(w, look=[False] * 3), O if O["kind"] != "look" else dict(O, to=False), few)["value"], 0.8), (_course(w, O, few[:1], _never)["value"], 0.8)]
        t["ways"] += [(_course(dict(w, laws=[]), O, few)["value"], 0.8)] if len(w["laws"]) > 1 else []
    return t


def _zero(value, naive):
    """What is worth nothing: the better of the intervention that looks best if the first side concedes at once and an even guess."""
    return max(value[naive.index(max(naive))], Fraction(sum(value), len(value)))


def _good(T, slack):
    """Whether the choice among the interventions T matters and no short way leads far."""
    V = [t["value"] for t in T]
    zero, one = _zero(V, [t["naive"] for t in T]), max(V)
    return one - zero >= 3 - slack and all(so.share(V[max(range(len(T)), key=lambda i: T[i]["ways"][r][0])], zero, one) <= T[0]["ways"][r][1] + slack / 5 for r in range(len(T[0]["ways"])))


def _asked(rng, w, T, want, slack):
    """Interventions whose outcome is a fit question: what is known goes some way to settle it, the short ways of reading the parties mostly miss it, and the outcome wanted is among them. None if there are too few."""
    n, sure = w["z"]["ask"], Fraction(1, 2) if w["x"] < 9 else Fraction(2, 5)
    fit = [i for i, t in enumerate(T) if t["O"]["kind"] != "settle" and max(t["turns"].values()) >= sure - Fraction(slack) / 10]
    says = {i: _likeliest(T[i]["turns"]) for i in fit}
    earn = lambda i, r: _chance(T[i]["turns"], _likeliest(T[i]["seem"][r]["turns"]), _turns(w, T[i]["O"]) + 1)
    kind = lambda t: min(t, 2)  # nobody, at once, later
    ok = [c for c in combinations(fit, n) if want in [kind(says[i]) for i in c] and len({says[i] for i in c}) == n and all(sum(earn(i, r) for i in c) <= 0.6 * n + slack / 5 for r in range(len(T[0]["seem"])))]
    return list(rng.choice(ok)) if ok else None


def _push(rng, w, T, slack):
    """A party for which the interventions differ clearly in how likely they make it the one that gives way, and the short ways of reading do not tell which does most. None if there is none."""
    ok = []
    for p in w["order"]:
        c = [t["who"].get(p, Fraction(0)) for t in T]
        zero, one = Fraction(sum(c), len(c)), max(c)
        seem = [[t["seem"][r]["who"].get(p, 0) for t in T] for r in range(len(T[0]["seem"]))]
        if one - zero >= Fraction(3, 10) - Fraction(slack) / 10 and all(so.share(c[x.index(max(x))], zero, one) <= 0.6 + slack / 5 for x in seem):
            ok.append(p)
    return rng.choice(ok) if ok else None


def _pick(rng, w, pool, want, slack):
    """Interventions from the pool among which the choice matters, short ways fail and the second part has something to ask. None if none are found."""
    calm = w["x"] >= 5 or rng.random() < 0.1  # a settlement asks for no reading of the sides: at the first points it is not to be the answer too often
    # the one that looks best if the first side concedes at once, and the best
    pairs = [(a, b) for a in pool for b in pool if b["value"] - a["value"] >= 3 - slack and b["naive"] < a["naive"] and (calm or b["O"]["kind"] != "settle")]
    for _ in range(150 if pairs else 0):
        a, b = rng.choice(pairs)
        rest = [t for t in pool if t is not a and t is not b and t["naive"] < a["naive"] and t["value"] <= b["value"]]
        if len(rest) < w["z"]["k"] - 2:
            continue
        T = [a, b] + rng.sample(rest, w["z"]["k"] - 2)
        rng.shuffle(T)
        kinds = Counter(t["O"]["kind"] for t in T)
        if kinds["settle"] < 2 and max(kinds.values()) <= 2 and _good(T, slack) and _asked(rng, w, T, want, slack) and (not w["z"]["push"] or _push(rng, w, T, slack) is not None):
            return T
    return None


def draw(rng, level, arch):
    w = so.people(rng, arch, level)
    z = w["z"] = LEVELS[level]
    H = so.known(w)
    if H is None:
        return None
    few, short = sorted(H, key=lambda y: -y[0])[:25], list(so.readers(w).values())
    want = int(arch["lot"] * 1000) % 3  # nobody gives way, the first side at once, or somebody later: settled by the lot, so that no answer is a safe guess
    for _ in range(12):
        v = so.moves(rng, w, 1, 0)
        w.update(event=v["event"], tip=v["tip"], start=[rng.randint(3, 7) for _ in so.I], weights=[1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1])
        _standoff(rng, w, few)
        pool = []
        for _ in range(5 * z["k"]):
            O = _option(rng, w)
            if O not in pool:
                pool.append(O)
        near = len(few) < len(H)  # the likeliest sets of aims alone settle most cases at a fraction of the work
        T = _pick(rng, w, [_facts(w, O, few, few, short) for O in pool], want, 0.5 if near else 0)
        if T and near:
            T = [_facts(w, t["O"], H, H, short) for t in T]
            T = T if _good(T, 0) else None
        asked = T and _asked(rng, w, T, want, 0)
        push = _push(rng, w, T, 0) if asked and z["push"] else None
        if asked and (push is not None or not z["push"]):
            w.update(options=[t["O"] for t in T], asked=asked, push=push)
            return w
    return None


# ---- solver and checker ----

def _turns(w, O):
    return O["to"] if O["kind"] == "turns" else w["turns"]


def solve(w):
    """What each intervention brings, what it brings if the first side concedes at once, the chance of each turn under those asked about, and how likely each makes the party asked about give way."""
    H = so.known(w)
    all_ = [_course(w, O, H) for O in w["options"]]
    out = {"value": [str(t["value"]) for t in all_], "naive": [str(_course(w, O, H[:1], _at_once)["value"]) for O in w["options"]], "turns": [{str(t): str(c) for t, c in all_[i]["turns"].items()} for i in w["asked"]],
           "push": [str(t["who"].get(w["push"], Fraction(0))) for t in all_] if w["push"] is not None else []}
    best = lambda xs: max(range(len(xs)), key=lambda i: (Fraction(xs[i]), -i))
    return dict(out, final={"best": best(out["value"]), "turns": [_likeliest({int(t): Fraction(c) for t, c in x.items()}) for x in out["turns"]], **({"push": best(out["push"])} if out["push"] else {})})


def check(w):
    """The same from the wording: the course in which every side holds to the end is written down, and then read from the last turn back."""
    H = so.brute(w)
    mass = sum(k for k, _ in H)
    add = lambda now, d: [min(10, max(0, x + y)) for x, y in zip(now, d)]
    worth = lambda aim, now: sum(x * y for x, y in zip(aim, now))

    def live(O, minds, now):
        """(figures at the end, result, turn, who) from the first turn on."""
        kind, to = O["kind"], O.get("to")
        order, last = to if kind == "order" else w["order"], to if kind == "turns" else w["turns"]
        gives = {p: to if kind == "give" and O["side"] == p else w["give"][p] for p in order}
        ends, wear, force, held, notes, broken = w["collapse"], to if kind == "hold" else w["hold"], set(), Counter(), [], False
        for t in range(1, last + 1):
            for i in sorted(force):
                if w["laws"][i]["then"][0] == "drift":
                    now = add(now, w["laws"][i]["then"][1])
            side, other = order[(t - 1) % len(order)], order[t % len(order)]
            own, agenda, (f, least) = minds[side]
            aim, then = agenda if now[f] >= least else own, add(now, wear[0] if t < w["late"] else wear[1])
            notes.append((side, t, aim, add(now, gives[side]), add(then, ends if t == last else gives[other])))
            now = then
            held[side] += 1
            if w["tip"] and now[3] == 10:
                broken = True
                break
            for i, law in enumerate(w["laws"]):
                if i not in force and (held[law["when"][1]] >= law["when"][2] if law["when"][0] == "held" else now[law["when"][1]] >= law["when"][2]):
                    force.add(i)
                    if law["then"][0] == "give":
                        gives[law["then"][1]] = law["then"][2]
                    if law["then"][0] == "collapse":
                        ends = law["then"][1]
        end = (now, -20, 0, None) if broken else (lambda x: (x, worth(w["weights"], x), 0, None))(add(now, ends))
        for side, t, aim, gone, hoped in reversed(notes):
            looks = w["look"][side] or (kind == "look" and O["side"] == side)
            if worth(aim, gone) > worth(aim, end[0] if looks else hoped):
                end = gone, worth(w["weights"], gone), t, side
        return end

    def fares(O, naive=False):
        first, value, turns, who = add(w["start"], O["now"]), Fraction(0), {}, {}
        for hit in (True, False) if w["event"] else (False,):
            chance = Fraction(first[w["event"]["on"]] if hit else 10 - first[w["event"]["on"]], 10) if w["event"] else Fraction(1)
            now = add(first, w["event"]["do"]) if hit else first
            for k, minds in H if chance else ():
                c = chance * Fraction(k, mass)
                if O["kind"] == "settle":
                    result, t, side = worth(w["weights"], now), 0, None
                elif naive:
                    p = (O["to"] if O["kind"] == "order" else w["order"])[0]
                    result, t, side = worth(w["weights"], add(now, O["to"] if O["kind"] == "give" and O["side"] == p else w["give"][p])), 1, p
                else:
                    _, result, t, side = live(O, minds, now)
                value, turns[t], who[side] = value + c * result, turns.get(t, 0) + c, who.get(side, 0) + c
        return value, turns, who

    every = [fares(O) for O in w["options"]]
    V, push = [v for v, _, _ in every], [who.get(w["push"], Fraction(0)) for _, _, who in every] if w["push"] is not None else []
    asked = [every[i][1] for i in w["asked"]]
    return {"value": list(map(str, V)), "naive": [str(fares(O, naive=True)[0]) for O in w["options"]], "turns": [{str(t): str(c) for t, c in x.items()} for x in asked], "push": list(map(str, push)),
            "final": {"best": V.index(max(V)), "turns": [min(t for t in x if x[t] == max(x.values())) for x in asked], **({"push": push.index(max(push))} if push else {})}}


# ---- the words ----

def _and(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _hold(w, hold):
    a, b, g = so.change(hold[0]), so.change(hold[1]), w["late"]
    return f"{a} in every turn" if a == b else f"in {'turn 1' if g == 2 else f'turns 1 to {g - 1}'}: {a}; in every turn from turn {g} on, instead: {b}"


def _option_text(w, O):
    P, kind, to = so.names(w), O["kind"], O.get("to")
    if kind == "none":
        return "do nothing. No figure changes now, and the standoff runs as described."
    if kind == "settle":
        return f"impose a settlement. Right now: {so.change(O['now'])}. {'Step 2 still takes place. Then the standoff is over, before the first turn, and nobody gives way.' if w['event'] else 'The standoff is over before the first turn, and nobody gives way.'}"
    return {"turns": lambda: f"move the deadline. The standoff runs for at most {to} turns, not {w['turns']}.", "order": lambda: f"change the order. The sides move in the order {', '.join(P[p] for p in to)}, and then round again.",
            "hold": lambda: f"change what holding costs. Holding brings, instead: {_hold(w, to)}.", "give": lambda: f"change the terms for {P[O['side']]}. If {P[O['side']]} concedes, that brings, in place of the whole list above: {so.change(to)}.",
            "look": lambda: f"send {P[O['side']]} an adviser. {P[O['side']]} then looks ahead as well."}[kind]() + f" Price, right now: {so.change(O['now'])}."


def _law(w, x):
    P, (kind, *a), (then, *b) = so.names(w), x["when"], x["then"]
    first = f"Once {P[a[0]]} has held {'for the first time' if a[1] == 1 else 'twice'}" if kind == "held" else f"Once {so.FIGURES[a[0]]} stands at {a[1]} or more at the end of a turn"
    return f"- {first}, " + {"drift": lambda: f"every turn begins, before the side to move decides, with this change: {so.change(b[0])}.", "give": lambda: f"a concession by {P[b[0]]} brings, instead of anything said before and whatever the intervention: {so.change(b[1])}.",
                             "collapse": lambda: f"a collapse of the talks brings, instead: {so.change(b[0])}."}[then]()


def render(w):
    P, z, A, T = so.names(w), w["z"], w["polity"], w["turns"]
    order, look = [P[p] for p in w["order"]], [P[p] for p in w["order"] if w["look"][p]]
    short = [x for x in order if x not in look]
    out = so.tell(w, w["start"]) + ["", f"The decision. {_and(order)} are in a standoff over {w['levers'][0]} ({w['gloss'][0]}): one of them has to give way. From now on the parties do none of the deeds above" + ("." if len(order) == 3 else f", and {next(x for x in P if x not in order)} takes no part.")
                                    + f" Before the first turn {A} makes exactly one of the interventions below. Every step starts from the figures the step before has left.",
                                    "1. The intervention is made, and what it changes right now is changed."]
    if w["event"]:
        out.append(f"2. It may happen that {w['event']['name']}. The chance is 10 percent times the figure for {so.FIGURES[w['event']['on']]} at that moment. If it happens: {so.change(w['event']['do'])}. After this nothing is left to chance.")
    out += [f"{2 + bool(w['event'])}. The standoff runs for at most {T} turns. The sides move in the order {', '.join(order)}, and then round again. In its turn the side to move either concedes or holds."]
    out += ["- If it concedes, the standoff is over, and the figures change once more, depending on who concedes: " + "; ".join(f"{P[p]}: {so.change(w['give'][p])}" for p in w["order"]) + ".",
            f"- If it holds, the turn is lost, and that brings: {_hold(w, w['hold'])}.",
            f"- If the last turn is held as well, the talks collapse after it and nobody has given way. On top of what holding brings, the collapse brings: {so.change(w['collapse'])}."]
    if w["tip"]:
        out.append("- If unrest stands at 10 at the end of a turn that was held, public order breaks down: the standoff is over, nobody has given way, there is no collapse of the talks on top, and the result is −20 whatever the other figures are.")
    out += ["", "How a side decides. In its turn it compares two sets of figures, by the value of its aim" + (" (for both the aim in force as its turn finds the figures" + (", after any change with which the turn begins)" if w["laws"] else ")") if z["hide"] > 1 else "")
            + ": those right after its own concession, and those it expects if it holds. It concedes if the first is higher, and holds otherwise."]
    if short:
        out.append(f"{_and(short)} {'expects' if len(short) == 1 else 'expect'} that after holding the next side concedes in the next turn: the figures as they stand, then the change of holding in this turn, then the change of the next side's concession. In the last turn "
                   f"{'it reckons' if len(short) == 1 else 'they reckon'} with the change of holding and then the collapse. {'It thinks' if len(short) == 1 else 'They think'} of nothing else that may come.")  # where there are rules, all sides look ahead
    if look:
        out.append(f"{_and(look)} {'looks' if len(look) == 1 else 'look'} ahead: knowing {"the other side's aim and how it decides" if len(order) == 2 else "the other sides' aims" + (", agendas and triggers" if z["hide"] > 1 else "") + " and how each of them decides"}, {'it works' if len(look) == 1 else 'each works'} out how the standoff will really end if it holds now, and expects the figures at that end"
                   + (" (after a breakdown of public order: the figures as they stand then)." if w["tip"] else "."))
    if w["laws"]:
        out += ["", "Rules that come into force through what is done. Each is out of force at the start; once its condition is met at the end of a turn it is in force from then on, for good, also for a collapse that follows at once. A side that looks ahead foresees them."] + [_law(w, x) for x in w["laws"]]
    out += ["", "Interventions. Whatever is not mentioned stays as described."] + [f"- I{i + 1}: {_option_text(w, O)}" for i, O in enumerate(w["options"])]
    return "\n".join(out + ["", f"The result is counted once, at the end of the standoff: {so.total(w['weights'])}, in {w['unit']}."])


def questions(w, ans):
    P, z, sure, asked = so.names(w), w["z"], w["z"]["hide"] == 0 and not w["event"], [f"I{i + 1}" for i in w["asked"]]
    q = [f"Question. (1) Which intervention brings the highest {'' if sure else 'average '}result{', the event being as likely as stated' if w['event'] else ''}?{so.averaged(w)} Credit grows with what an intervention brings, so a good one that is not the best may earn part.",
         f"(2) Under {_and(asked)}{', each taken by itself' if len(asked) > 1 else ''}: in which turn does a side give way? Give the number of the turn, or 0 if nobody gives way." + ("" if sure else " Name the likeliest answer.")]
    if w["push"] is not None:
        q.append(f"And which of all the interventions listed above makes it most likely that {P[w['push']]} is the side that gives way, in whatever turn?")
    n = len(asked) + (w["push"] is not None)
    q.append("The two parts count the same" + (", and so do the questions within (2)" if n > 1 else "") + '. End with a last line in exactly this form: FINAL: {"intervention": "I<number>", "turn": {' + ", ".join(f'"{x}": <number>' for x in asked) + "}"
             + (f', "gives way": "I<number>"' if w["push"] is not None else "") + "}")
    f = ans["final"]
    final = {"intervention": f"I{f['best'] + 1}", "turn": dict(zip(asked, f["turns"])), **({"gives way": f"I{f['push'] + 1}"} if "push" in f else {})}
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(final), "w": w}]


# ---- scoring ----

def _chance(c, x, among):
    return so.share(Fraction(c.get(x, 0)), Fraction(1, among), max(map(Fraction, c.values())))


def parts(question, final):
    """{part: 0 to 1}."""
    w, a, out = question["w"], question["answer"], {}
    V, i = [Fraction(x) for x in a["value"]], so.number(so.named(final, "intervention"), "I", len(a["value"]))
    out["intervention"] = 0.0 if i is None else so.share(V[i], _zero(V, [Fraction(x) for x in a["naive"]]), max(V))
    turn = so.named(final, "turn")
    for i, c in zip(w["asked"], a["turns"]):
        x = so.get(turn, f"I{i + 1}")
        out[f"turn I{i + 1}"] = _chance(c, str(x).strip() if isinstance(x, (int, str)) and not isinstance(x, bool) else "", _turns(w, w["options"][i]) + 1)
    if a["push"]:
        c, i = [Fraction(x) for x in a["push"]], so.number(so.named(final, "gives way"), "I", len(a["push"]))
        out["gives way"] = 0.0 if i is None else so.share(c[i], sum(c) / len(c), max(c))
    return out


def score(question, final):
    """Half for the intervention, half for who gives way and when."""
    p = parts(question, final)
    rest = [v for k, v in p.items() if k != "intervention"]
    r = (p["intervention"] + sum(rest) / len(rest)) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    k, any_ = len(w["options"]), lambda i: f"I{i + 1}"
    if kind == "do_nothing":
        return {"intervention": "I1", "turn": {any_(i): 0 for i in w["asked"]}, "gives way": "I1"}
    if kind == "random":
        return {"intervention": any_(rng.randrange(k)), "turn": {any_(i): rng.randint(0, _turns(w, w["options"][i])) for i in w["asked"]}, "gives way": any_(rng.randrange(k))}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        T = [_course(w, O, so.readers(w)["single"]) for O in w["options"]]
        V, c = [t["value"] for t in T], [t["who"].get(w["push"], 0) for t in T]
        return {"intervention": any_(V.index(max(V))), "turn": {any_(i): _likeliest(T[i]["turns"]) for i in w["asked"]}, "gives way": any_(c.index(max(c)))}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
