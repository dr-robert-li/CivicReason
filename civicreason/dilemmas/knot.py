"""knot: in which order do the steps of a reform get past the parties that can veto them, and as far as the target?

The polity puts steps before the parties one after the other, each a measure. Every measure needs the consent of some parties, and one that would see its aim set back
right away blocks it: the measure is not taken and the step is used up. After a step that passes, the parties react (`society`), so what the next veto holders find,
and which of their two aims is in force, hangs on what went before. Part 1 asks for the order with the highest average result, a bonus included if a target figure is
reached. Part 2 asks who blocks a stated step in stated figures.

Part 1: 0 is the order picked by somebody who reckons with no vetoes and no reactions and only adds up the changes listed, 1 the best order there is. Part 2: a set of
blocking parties is worth its chance, 0 being an even guess among all the sets there can be, 1 the likeliest. Solver: down the tree of orders, all sets of aims side by
side (`society.World`). Checker: every order written out and lived through by itself from `society.brute` and `society.again`, with the vote in code of its own.
"""
import functools
import itertools
import json
import sys
from fractions import Fraction

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "knot"
BONUS = 10
NOBODY = ((), (), ())  # the deeds open after a blocked step
# steps: the most steps an order may have. k: measures on offer. vetoes: how many parties may hold a veto on one measure. ask: stated steps in part 2
_ROWS = {1: (2, 4, (1,), 3), 2: (2, 5, (1,), 3), 3: (2, 6, (1, 2), 3), 4: (3, 5, (1, 2), 3), 5: (3, 5, (1, 2), 4), 6: (3, 6, (1, 2), 4),
         7: (3, 6, (2,), 4), 8: (3, 7, (2,), 4), 9: (4, 5, (2,), 4), 10: (4, 5, (2, 3), 4), 11: (4, 5, (2, 3), 4)}
LEVELS = {x: dict(so.DIAL[x], steps=n, k=k, vetoes=v, ask=a) for x, (n, k, v, a) in _ROWS.items()}


def _against(mind, s, after):
    """Whether a party that finds the figures s would be set back by a step that leaves the figures `after`."""
    a = so.in_force(mind, s)
    return so.dot(a, after) < so.dot(a, s)


def _step(w, W, h, st, m):
    """One step put forward: taken, with the reactions, or blocked, and then nothing is taken and nobody reacts."""
    if st[2]:
        return st
    s, after = W.act(st, None), W.act(st, m)
    if any(_against(h[p], s, after) for p in w["measures"][m]["veto"]):
        return W.step(h, st, None, False, NOBODY)[0]
    return W.step(h, st, m)[0]


def _met(w, s):
    f, sign, least = w["target"]
    return s[f] >= least if sign > 0 else s[f] <= least


def _starts(w, H):
    """[(weight, minds, state)] before the first step, the event having happened or not."""
    if not w["event"]:
        return [(k, h, so.start(w["start"])) for k, h in H]
    c = w["start"][w["event"]["on"]]
    return [(k * n, h, so.start(s)) for n, s in ((c, so.move(w["start"], w["event"]["do"])), (10 - c, w["start"])) if n for k, h in H]


def _worth(w, H, order=None, W=None):
    """(value as a whole fraction, order, chance that the target is reached): of the best order, or of the order given."""
    W = W or so.World(w)
    first = _starts(w, H)

    def go(rows, past):
        top = None
        if past and (order is None or len(past) == len(order)):
            good = sum(k for k, _, st in rows if not st[2] and _met(w, st[0]))
            top = (sum(k * W.result(st) for k, _, st in rows) + BONUS * good, past, good)
        if len(past) < w["steps"]:
            for m in range(len(W.do)) if order is None else order[len(past):len(past) + 1]:
                if m not in past:
                    x = go([(k, h, _step(w, W, h, st, m)) for k, h, st in rows], past + (m,))
                    top = x if top is None or x[0] > top[0] else top
        return top

    v, best, good = go(first, ())
    mass = sum(k for k, _, _ in first)
    return Fraction(v, mass), best, Fraction(good, mass)


def _calm(w, veto):
    """The same case as it looks to somebody who reckons with no reactions, and with or without the vetoes."""
    return dict(w, measures=[dict(q, opens=q["opens"] if veto is None else NOBODY, veto=q["veto"] if veto else []) for q in w["measures"]])


def _near(w, H, W):
    """The value of the order made one step at a time, each the best if it were the last, until none helps."""
    past, top = (), None
    while len(past) < w["steps"]:
        v, m = max((_worth(w, H, past + (m,), W)[0], -m) for m in range(len(W.do)) if m not in past)
        if top is not None and v <= top:
            break
        past, top = past + (-m,), v
    return top


def draw(rng, level, arch):
    row = LEVELS[level]
    w = so.people(rng, arch, level)
    H = so.known(w)
    if H is None:
        return None
    w["blocks"] = _asked(rng, w, H, row["ask"], row["vetoes"][-1])
    if w["blocks"] is None:
        return None
    w["steps"], w["weights"] = row["steps"], [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    for _ in range(12):
        w.update(so.moves(rng, w, row["k"]), start=[rng.randint(3, 7) for _ in so.I])
        for q in w["measures"]:
            q["veto"] = sorted(rng.sample(range(3), rng.choice(row["vetoes"])))
        for law in w["laws"]:
            if law["then"][0] == "wear":  # no measure is taken twice here: one step changes what another brings
                law["then"][1] = rng.choice([m for m in range(row["k"]) if m != law["when"][1]])
        f = rng.randrange(4)
        w["target"] = [f, -1, 2] if f == 3 else [f, 1, 8]
        if _fine(w, H, level):
            return w
    return None


def _fine(w, H, level):
    """Whether there is a way through that matters and that short cuts miss: no vetoes, no reactions, parties taken for what they seem, one step looked ahead. First on the likeliest sets of aims alone."""
    if _met(w, w["start"]):
        return False
    few, blind, short = sorted(H, key=lambda y: -y[0])[:12], _worth(_calm(w, False), [(1, H[0][1])])[1], []
    for G, slack in ((few, 0.15), (H, 0)) if len(H) > 20 else ((H, 0),):
        W = so.World(w)
        zero, (one, order, good) = _worth(w, G, blind, W)[0], _worth(w, G, None, W)
        if one - zero < 3 - 5 * slack or good < Fraction(1, 2) - Fraction(slack) or len(order) < 2:
            return False
        for i, (v, who) in enumerate([(w, r) for r in so.readers(w).values()] + ([(_calm(w, None), few), (_calm(w, True), few)] if level >= 5 else [])):
            if i == len(short):  # what this short way picks, worked out only if the case has got so far
                short.append(_worth(v, who)[1])
            if so.share(_worth(w, G, short[i], W)[0], zero, one) > 0.6 + slack:
                return False
        if level >= 5 and so.share(_near(w, G, W), zero, one) > 0.6 + slack:
            return False
    w["best"] = [list(order), list(blind)]
    return True


# ---- part 2: who blocks a stated step? ----

def _blockers(q, h):
    after = so.move(q["s"], q["do"])
    return tuple(p for p in q["veto"] if _against(h[p], q["s"], after))


def _asked(rng, w, H, n, most):
    """n stated steps whose blockers can be told fairly well from what is known, no answer coming twice, and that short ways of reading the parties mostly get wrong."""
    short, got, seen = [r[0][1] for r in so.readers(w).values()], [], set()
    for _ in range(150):
        q = {"s": [rng.randint(1, 9) for _ in so.I], "do": [rng.randint(-3, 3) for _ in so.I], "veto": sorted(rng.sample(range(3), max(2, most)))}
        c = so.odds(H, lambda h: _blockers(q, h))
        top = max(c.values())
        best = [b for b in c if c[b] == top]
        miss = sum(c.get(_blockers(q, h), 0) < top for h in short)
        if top >= Fraction(1, 2) and len(best) == 1 and best[0] not in seen and (miss == len(short) or (len(got) == n - 1 and miss)):
            got.append(q)
            seen.add(best[0])
            if len(got) == n:
                return rng.sample(got, n)
    return None


def _likeliest(H, qs):
    out = []
    for q in qs:
        c = so.odds(H, lambda h: _blockers(q, h))
        out.append(_say(min(c, key=lambda b: (-c[b], b))))
    return out


def _say(ps):
    return "".join("ABC"[p] for p in ps) or "nobody"


def _hear(x):
    """"AC" -> (0, 2); "nobody" -> (); None for anything else."""
    x = "".join(x) if isinstance(x, list) and all(isinstance(y, str) for y in x) else x
    if not isinstance(x, str):
        return None
    x = x.strip().upper()
    if x in ("NOBODY", "NONE", ""):
        return ()
    x = x.replace("AND", "").replace(",", "").replace("+", "").replace(" ", "")
    return tuple(sorted("ABC".index(y) for y in x)) if x and set(x) <= set("ABC") and len(set(x)) == len(x) else None


# ---- solver and checker ----

def solve(w):
    H = so.known(w)
    return {"order": [str(_worth(w, H)[0]), str(_worth(w, H, w["best"][1])[0])], "blocks": _likeliest(H, w["blocks"])}


def check(w):
    """The same from the wording: every order is written out, and every set of aims lives through it step by step."""
    H, n = so.brute(w), len(w["measures"])
    mass, add = sum(x for x, _ in H), lambda s, d: [min(10, max(0, a + b)) for a, b in zip(s, d)]

    def blocks(mind, s, after):
        own, agenda, (f, least) = mind
        aim = agenda if s[f] >= least else own
        return sum(a * (y - x) for a, x, y in zip(aim, s, after)) < 0

    @functools.cache
    def put(h, st, m):
        """A step from the wording: laws that open a round, the vote, and the measure with its reactions or nothing."""
        now, brings = list(st[0]), w["measures"][m]["do"]
        for i in sorted(st[1]):
            kind, *what = w["laws"][i]["then"]
            if kind == "drift":
                now = add(now, what[0])
            elif kind == "wear" and what[0] == m:
                brings = what[1]
        if any(blocks(h[p], now, add(now, brings)) for p in w["measures"][m]["veto"]):
            return so.again(w, w, h, st, None, False, [[], [], []])[0]
        return so.again(w, w, h, st, m, False)[0]

    first = [(Fraction(1), w["start"])]
    if w["event"]:
        c = Fraction(w["start"][w["event"]["on"]], 10)
        first = [(c, add(w["start"], w["event"]["do"])), (1 - c, w["start"])]
    lives = {(): [(x * c, h, (tuple(s), frozenset(), False)) for c, s in first if c for x, h in H]}
    f, sign, least = w["target"]
    worth = {}
    for size in range(1, w["steps"] + 1):
        for order in itertools.permutations(range(n), size):
            lives[order] = [(x, h, st if st[2] else put(h, st, order[-1])) for x, h, st in lives[order[:-1]]]
            worth[order] = sum(x * (-20 if st[2] else sum(a * b for a, b in zip(w["weights"], st[0])) + (BONUS if sign * st[0][f] >= sign * least else 0)) for x, _, st in lives[order]) / mass
    best, blind = map(tuple, w["best"])
    if worth[best] != max(worth.values()):
        return None
    out = []
    for q in w["blocks"]:
        c = {}
        for x, h in H:
            who = "".join("ABC"[p] for p in q["veto"] if blocks(h[p], q["s"], add(q["s"], q["do"])))
            c[who] = c.get(who, 0) + x
        out.append(min(b for b in c if c[b] == max(c.values())) or "nobody")
    return {"order": [str(max(worth.values())), str(worth[blind])], "blocks": out}


# ---- the words ----

def _target(w, at="at"):
    f, sign, least = w["target"]
    return f"{so.FIGURES[f]} {at} {least} or {'more' if sign > 0 else 'less'}"


def _law(w, law):
    if law["then"][0] == "wear":
        return f"Once M{law['when'][1] + 1} has been taken, the ground has shifted, and M{law['then'][1] + 1} brings instead: {so.change(law['then'][2])}. It opens the same deeds and is subject to the same vetoes as before."
    return so.law_text(w, law)


def render(w):
    P, e = so.names(w), w["event"]
    out = so.tell(w, w["start"]) + ["", f"The reform. {w['polity']} wants to bring {_target(w, 'to')}. It puts from 1 to {w['steps']} steps before the parties, one after the other, in an order settled beforehand. A step is one of the measures below, and none is put forward twice."]
    if e:
        out.append(f"Before the first step it may happen that {e['name']}; the chance is {10 * w['start'][e['on']]} percent. If it happens: {so.change(e['do'])}. It cannot happen later.")
    out += ["Every step goes as follows, each stage starting from the figures the stage before has left:",
            "1. The parties that hold a veto on the measure (listed with it) decide. Each takes the aim that is in force on the figures as it finds them, and compares the value of that same aim on those figures and on the figures the measure's own change would leave. "
            "If the second value is lower, it blocks the step; if it is equal or higher, it does not. What would follow after the measure is left out of account.",
            "2. If any party blocks the step, the measure is not taken and nobody reacts. The step is used up, and the next in the order follows.",
            f"3. Otherwise the measure is taken and brings its change. Then {P[0]}, then {P[1]}, then {P[2]} each do one of the deeds that the measure opens to them, veto or not." + so.ahead(w, w)]
    if w["tip"]:
        out.append("If unrest stands at 10 at the end of a step, blocked or not, public order breaks down: nothing more is done, and the result is −20, whatever else holds.")
    if w["laws"]:
        out += ["", "Rules that come into force through what is done. A round is one step, blocked or not; a blocked measure has not been taken. Each rule is out of force at the start; once its condition is met it is in force from the next round on, for good."
                + (" A change with which a round begins comes before stage 1, so the parties find the figures it has left." if any(x["then"][0] == "drift" for x in w["laws"]) else "")] + [f"- {_law(w, x)}" for x in w["laws"]]
    menu = so.menu(w, w)
    out += menu[:2] + [f"{line} Veto: {' and '.join(P[p] for p in q['veto']) if len(q['veto']) < 3 else 'all three parties'}." for line, q in zip(menu[2:], w["measures"])]
    return "\n".join(out + ["", f"The result is counted once, after the last step of the order: {so.total(w['weights'])}, in {w['unit']}, and {BONUS} more if the target is reached then ({_target(w)})."])


def questions(w, ans):
    P = so.names(w)
    q = [f"Question. (1) Which steps should {w['polity']} put forward, and in which order, for the highest {'average ' if w['event'] else ''}result?" + (" The average is taken over the event happening or not, by its chance." if w["event"] else "") + so.averaged(w)
         + f" An order has from 1 to {w['steps']} different measures. Credit grows with what an order brings, so a good order that is not the best earns part.",
         "(2) Now take each of these steps by itself, apart from the reform. The parties named hold the veto and find the figures stated; they decide as in stage 1. Which of them block it?"
         + ("" if w["z"]["hide"] == 0 else " For each step by itself, name the set of blocking parties that is likeliest as a whole.") + f" Write A for {P[0]}, B for {P[1]} and C for {P[2]}: for example \"AC\" if {P[0]} and {P[2]} block it and no other party does, \"nobody\" if none does."]
    q += [f"{'abcd'[i]}) The step brings {so.change(x['do'])}. Veto: {', '.join(P[p] for p in x['veto'])}. They find {so.figures(x['s'])}." for i, x in enumerate(w["blocks"])]
    q.append('The two parts count the same. End with a last line in exactly this form: FINAL: {"order": ["M<number>", ...], "blocks": [' + ", ".join(f'"<{"abcd"[i]}>"' for i in range(len(w["blocks"]))) + "]}")
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps({"order": [f"M{m + 1}" for m in w["best"][0]], "blocks": ans["blocks"]}), "w": w}]


# ---- scoring ----

def parts(question, final):
    """{part: 0 to 1}."""
    w, out = question["w"], {"order": 0.0, "blocks": 0.0}
    H, order, blocks = so.known(w), so.named(final, "order"), so.named(final, "blocks")
    if isinstance(order, list) and 1 <= len(order) <= w["steps"]:
        order = [so.number(x, "M", len(w["measures"])) for x in order]
        if None not in order and len(set(order)) == len(order):
            one, zero = map(Fraction, question["answer"]["order"])
            out["order"] = so.share(_worth(w, H, order)[0], zero, one)
    if isinstance(blocks, list) and len(blocks) == len(w["blocks"]):
        for q, x in zip(w["blocks"], blocks):
            c = so.odds(H, lambda h: _blockers(q, h))
            out["blocks"] += so.share(c.get(_hear(x), Fraction(0)), Fraction(1, 2 ** len(q["veto"])), max(c.values())) / len(blocks)
    return out


def score(question, final):
    """Half for the order, half for who blocks."""
    p = parts(question, final)
    r = (p["order"] + p["blocks"]) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    if kind == "do_nothing":
        return {"order": ["M1"], "blocks": ["nobody"] * len(w["blocks"])}
    if kind == "random":
        return {"order": [f"M{m + 1}" for m in rng.sample(range(len(w["measures"])), rng.randint(1, w["steps"]))], "blocks": [_say([p for p in x["veto"] if rng.random() < 0.5]) for x in w["blocks"]]}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r = so.readers(w)["single"]
        return {"order": [f"M{m + 1}" for m in _worth(w, r)[1]], "blocks": _likeliest(r, w["blocks"])}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
