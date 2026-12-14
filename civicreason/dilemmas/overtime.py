"""overtime: trace stated feedback rules forward, and say which policy ends best.

Each scenario is one of six named loop shapes (_SHAPES), written in one small rule language: every round a
quantity rises or falls by a constant or by a fraction of a quantity, some rules apply only while a condition
holds, and a policy adds rules or ceilings. The first measure of every shape is the remedy the textbook
recommends for that shape; in a decoy the numbers make another policy end better. Solver: integer arithmetic over
lists. Checker: exact fractions over a table of named changes, written separately.
"""
import json
import math
import sys
from fractions import Fraction

from civicreason.common import fraction, get, obj, same_name, same_num
from civicreason.dilemmas import engine

NAME = "overtime"
# One row per level. size: u parties with a quantity of their own, around one shared quantity. depth: rounds,
# policies to compare, and the chance that the item is a decoy (the textbook remedy is not the best policy). A shape
# has four policies; any beyond those are phased: one of the four for a stated number of rounds, then another.
# The shapes run their course in about ten rounds. Past level 5 a scenario is the same course taken `slow` times
# more slowly (every change per round is that many times smaller) in figures `scale` times larger, so that it can
# be followed for `slow` times as many rounds, in whole numbers, without dying out or growing without bound.
LEVELS = {
    1: dict(u=2, rounds=3, policies=2, decoy=0.2),
    2: dict(u=2, rounds=4, policies=3, decoy=0.3),
    3: dict(u=3, rounds=4, policies=3, decoy=0.4),
    4: dict(u=4, rounds=7, policies=4, decoy=0.5),
    5: dict(u=6, rounds=10, policies=4, decoy=0.5),
    6: dict(u=8, rounds=30, policies=6, decoy=0.5, slow=3, scale=12),
    7: dict(u=10, rounds=60, policies=8, decoy=0.5, slow=6, scale=42),
    # from level 8 the first question is a search: the cheapest set of priced measures (each two more rules) under which
    # every party's own quantity ends where that party says it must
    8: dict(u=4, rounds=6, policies=4, decoy=0.5, menu=18),
    9: dict(u=5, rounds=8, policies=4, decoy=0.5, menu=24),
    10: dict(u=6, rounds=8, policies=4, decoy=0.5, menu=32),
}


def R(to, sign, num, den=1, of=None, when=None):
    """One rule: quantity `to` rises (sign 1) or falls (-1) by `num` or by num/den of quantity `of`, rounded down;
    `when` = [quantity, ">=" or "<", bound, bound is a quantity] limits it to rounds that start that way."""
    return {"to": to, "sign": sign, "num": num, "den": den, "of": of, "if": when}


def P(rules=(), caps=()):
    return {"rules": list(rules), "caps": [list(c) for c in caps]}


def _own(text, u):
    """Names of the quantities that belong to parties 0..u-1; the party's name is filled in when the scenario is printed."""
    return [[text, i] for i in range(u)]


# ---- loop shapes. Each returns names, starting values, rules, policies (none, the textbook remedy, others), the
# quantity judged and whether high is good. Quantity 0 is the shared one; 1..u belong to the parties. `long` is 1
# up to four rounds and grows with the rounds: a shared quantity that is drawn down starts that many times larger,
# so that it is not simply used up in every policy before a long scenario ends. ----

def _commons(rng, u, long=1):
    take, landed = [rng.randint(2, 5) for _ in range(u)], u + 1
    stock = sum(take) * rng.randint(2, 5)
    low, high = stock // 3, stock // 2
    rules = [R(0, 1, 1, rng.choice([3, 4, 5]), 0)]
    for i in range(1, u + 1):
        rules += [R(0, -1, 1, 1, i, [0, ">=", low, False]), R(landed, 1, 1, 1, i, [0, ">=", low, False]), R(i, 1, 1, when=[0, ">=", high, False])]
    policies = [P(), P(caps=[[i, max(1, take[i - 1] - rng.randint(0, 2))] for i in range(1, u + 1)]), P([R(0, 1, rng.randint(1, 3))]), P([R(1, -1, 1)])]
    return (["the common stock"] + _own("what {} takes each round", u) + ["everything landed so far"], [stock] + take + [0], rules, policies, landed, True)


def _fixes(rng, u, long=1):
    cap, d, sore = u + 1, rng.choice([1, 2]), rng.randint(4, 30)  # the strain feeds the backlogs once it passes `sore`
    rules = [x for i in range(1, u + 1) for x in (R(i, 1, rng.randint(2, 4)), R(i, 1, 1, d, 0, [0, ">=", sore, False]))]
    slow = P([R(cap, 1, 1)] + [R(i, -1, 1, 1, cap) for i in range(1, u + 1)])
    f, s = rng.randint(3, 6), rng.randint(1, 2)
    quick = P([R(i, -1, f) for i in range(1, u + 1)] + [R(0, 1, s * u)])
    return (["the strain on the service"] + _own("the backlog of {}", u) + ["capacity built"],
            [rng.randint(0, 3)] + [rng.randint(10, 25) for _ in range(u)] + [0], rules, [P(), slow, quick, P(slow["rules"] + quick["rules"])], 1, False)


def _success(rng, u, long=1):
    hold, g = rng.sample(range(10, 31), u), rng.randint(3, 6)
    rules = [R(i, 1, 1, rng.randint(4, 6), i) for i in range(u)]
    for i in range(u - 1):
        rules += [R(i, 1, g, when=[i, ">=", i + 1, True]), R(i + 1, 1, g, when=[i, "<", i + 1, True])]
    last, first = hold.index(min(hold)), hold.index(max(hold))
    g2 = rng.randint(2, 6)  # third policy: a second grant that goes to the smaller holding of each pair
    turn = [x for i in range(u - 1) for x in (R(i, 1, g2, when=[i, "<", i + 1, True]), R(i + 1, 1, g2, when=[i, ">=", i + 1, True]))]
    policies = [P(), P([R(last, 1, rng.randint(2, 6))]), P(turn), P([R(first, -1, 1, rng.randint(4, 7), first)])]
    return (_own("the holding of {}", u), hold, rules, policies, last, True)


def _escalation(rng, u, long=1):
    arms, a, d = [rng.randint(4, 10) for _ in range(u)], rng.randint(3, 5), rng.choice([2, 3])
    rules = [R(0, 1, rng.randint(2, 6))]
    for i in range(1, u + 1):  # each party answers the next one's build-up while that is at or above its own
        rules += [R(i, 1, 1, a, 1 + i % u, [1 + i % u, ">=", i, True]), R(i, 1, 1), R(0, -1, 1, d, i)]
    policies = [P(), P(caps=[[i, arms[i - 1] + rng.randint(2, 5)] for i in range(1, u + 1)]), P([R(1, -1, 1, 3, 1), R(0, 1, rng.randint(0, 2))]), P([R(0, 1, rng.randint(2, 5))])]
    return (["the common purse"] + _own("the build-up of {}", u), [rng.randint(40, 80) * long * max(1, u // 3)] + arms, rules, policies, 0, True)


def _limits(rng, u, long=1):
    act, g = [rng.randint(4, 9) for _ in range(u)], rng.randint(2, 4)
    reserve = sum(act) * rng.randint(2, 5) * long
    low, rules = reserve // 3, [R(0, 1, rng.randint(1, 4))]
    for i in range(1, u + 1):
        rules += [R(i, 1, 1, g, i, [0, ">=", low, False]), R(i, -1, 1, 2, i, [0, "<", low, False]), R(0, -1, 1, 1, i)]
    policies = [P(), P([R(i, -1, 1, g + 2, i) for i in range(1, u + 1)]), P([R(0, 1, rng.randint(1, 3))]), P([R(1, -1, 1, 3, 1)])]
    return (["the shared reserve"] + _own("the activity of {}", u), [reserve] + act, rules, policies, 1, True)


def _goals(rng, u, long=1):
    goal, a, e = rng.randint(30, 50), rng.randint(4, 6), rng.randint(1, 3)
    rules = []
    for i in range(1, u + 1):
        rules += [R(i, 1, 1, a, 0), R(i, -1, 1, a, i), R(i, -1, rng.randint(1, 3)), R(0, -1, e, when=[i, "<", 0, True])]
    policies = [P(), P([R(0, 1, e, when=[i, "<", 0, True]) for i in range(1, u + 1)]), P([R(i, 1, rng.randint(1, 3)) for i in range(1, u + 1)]), P([R(0, 1, 1)])]
    return (["the standard"] + _own("the performance of {}", u), [goal] + [goal - rng.randint(2, 8) for _ in range(u)], rules, policies, 1, True)


_SHAPES = {"tragedy of the commons": _commons, "fixes that fail": _fixes, "success to the successful": _success, "escalation": _escalation,
           "limits to growth": _limits, "eroding goals": _goals}


def draw(rng, level, arch):
    row = LEVELS[level]
    w = engine.frame(rng, arch, row["u"], min(row["policies"], 4) - 1)
    lot = arch["lot"] * len(_SHAPES)  # the shape and whether it is a decoy are fixed for the scenario, not redrawn with each attempt
    shape = sorted(_SHAPES)[int(lot)]
    slow, scale = row.get("slow", 1), row.get("scale", 1)
    long = 1 + row["rounds"] // slow // 5
    names, init, rules, policies, target, high = _SHAPES[shape](rng, row["u"], long)
    if scale > 1:
        init = [v * scale + rng.randrange(scale) if v else 0 for v in init]
        for r in {id(r): r for p in [P(rules)] + policies for r in p["rules"]}.values():  # each rule once: policies share some
            if r["of"] is None:
                r["num"] *= scale // slow
            else:
                r["den"] *= slow
            if r["if"] and not r["if"][3]:
                r["if"][2] *= scale
        for p in policies:
            p["caps"] = [[v, cap * scale] for v, cap in p["caps"]]
    for _ in range(row["policies"] - 4):  # a phased policy: [the policy in force first, for how many rounds, the policy in force after that]
        a, b = rng.sample(range(4), 2)
        policies.append(dict(P(), first=[a, rng.randint(row["rounds"] // 3, 2 * row["rounds"] // 3), b]))
    w.update(shape=shape, vars=names, init=init, rules=rules, policies=policies[:row["policies"]], target=target, high=high, rounds=row["rounds"],
             decoy=lot % 1 < row["decoy"], ask=rng.randrange(row["policies"]) if level > 2 else 0)
    s = solve(w)
    want = w["decoy"] if rng.random() < 0.98 else not w["decoy"]  # one attempt in fifty tries the other kind, in case the wanted kind cannot be drawn
    w["decoy"] = s is not None and s["best"] != 1
    if s is None or w["decoy"] != want or max(map(max, s["end"])) > 400 * long * scale:
        return None
    if level > 1 and all(_switches(w, p) == 0 for p in w["policies"]):
        return None  # past level 1 some conditional rule must switch on or off along the way
    if "menu" in row:
        more = lambda v: rng.choice([R(v, 1, rng.randint(1, 3)), R(v, -1, rng.randint(1, 3)), R(v, -1, 1, rng.choice([4, 5, 6]), v)])
        w["menu"] = [{"cost": rng.randint(40, 80), "rules": [more(v) for v in rng.sample(range(len(init)), 2)]} for _ in range(row["menu"])]
        w["goal"] = engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen))
        if not w["goal"]:
            return None
    return w


def _live(x, rule):
    c = rule["if"]
    return c is None or (x[c[0]] >= (x[c[2]] if c[3] else c[2])) == (c[1] == ">=")


def _step(w, policy, x):
    new = list(x)
    for r in w["rules"] + policy["rules"]:
        if _live(x, r):
            new[r["to"]] += r["sign"] * (r["num"] if r["of"] is None else r["num"] * x[r["of"]] // r["den"])
    new = [max(0, v) for v in new]
    for v, cap in policy["caps"]:
        new[v] = min(new[v], cap)
    return new


def _switches(w, policy):
    x, seen = w["init"], []
    for _ in range(w["rounds"]):
        seen.append([_live(x, r) for r in w["rules"] + policy["rules"]])
        x = _step(w, policy, x)
    return sum(len(set(col)) > 1 for col in zip(*seen))


def _best(w, end):
    marks = [e[w["target"]] for e in end]
    top = max(marks) if w["high"] else min(marks)
    return marks.index(top) if marks.count(top) == 1 else None


def _own_quantities(w):
    return [i for i, v in enumerate(w["vars"]) if not isinstance(v, str)]


def _s_ends(w, chosen):
    """Where each party's own quantity stands after the rounds with things left as they are and the chosen measures
    agreed (counted downwards where low is good, so that a red line is always a least figure)."""
    x, rules = w["init"], dict(w, rules=w["rules"] + [r for i in chosen for r in w["menu"][i]["rules"]])
    for _ in range(w["rounds"]):
        x = _step(rules, w["policies"][0], x)
    return [x[i] if w["high"] else -x[i] for i in _own_quantities(w)]


def solve(w):
    s = _solve(w)
    if s and "menu" in w:
        s["found"] = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
    return s if s is None or s.get("found", 1) else None


def _solve(w):
    end = []
    for policy in w["policies"]:
        x, (a, h, b) = w["init"], policy.get("first", [None, 0, None])
        for r in range(w["rounds"]):
            x = _step(w, policy if a is None else w["policies"][a if r < h else b], x)
        end.append(x)
    best = _best(w, end)
    return None if best is None else {"end": end, "best": best}


def _c_run(w, plan, rules):
    """The quantities after one round under each policy of `plan` in turn, with `rules` in force throughout."""
    state = dict(enumerate(w["init"]))
    for policy in plan:
        change = {v: 0 for v in state}
        for rule in rules + policy["rules"]:
            if rule["if"]:
                v, op, bound, is_quantity = rule["if"]
                bound = state[bound] if is_quantity else bound
                if (op == ">=" and state[v] < bound) or (op == "<" and not state[v] < bound):
                    continue
            amount = rule["num"] if rule["of"] is None else math.floor(Fraction(rule["num"], rule["den"]) * state[rule["of"]])
            change[rule["to"]] += amount if rule["sign"] > 0 else -amount
        state = {v: max(0, state[v] + change[v]) for v in state}
        for v, cap in policy["caps"]:
            if state[v] > cap:
                state[v] = cap
    return [state[v] for v in sorted(state)]


def _c_ends(w, chosen):
    end = _c_run(w, [w["policies"][0]] * w["rounds"], w["rules"] + sum((w["menu"][i]["rules"] for i in chosen), []))
    return [v if w["high"] else -v for v, name in zip(end, w["vars"]) if not isinstance(name, str)]


def check(w):
    end = []
    for policy in w["policies"]:
        plan = [policy] * w["rounds"]  # the policy in force in each round
        if "first" in policy:
            a, h, b = policy["first"]
            plan = [w["policies"][a]] * h + [w["policies"][b]] * (w["rounds"] - h)
        end.append(_c_run(w, plan, w["rules"]))
    best = _best(w, end)
    if best is None:
        return None
    if "menu" not in w:
        return {"end": end, "best": best}
    found = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
    return found and {"end": end, "best": best, "found": found}


def _q(i):
    return f"Q{i + 1}"


def _name(w, i):
    v = w["vars"][i]
    return v if isinstance(v, str) else v[0].format(w["actors"][v[1]]["name"])


def _rule_text(r):
    if r["of"] is None:
        amount = str(r["num"])
    else:
        amount = (f"{r['num']}/{r['den']} of " if r["den"] > 1 else "" if r["num"] == 1 else f"{r['num']} times ") + _q(r["of"])
    text = f"{_q(r['to'])} {'rises' if r['sign'] > 0 else 'falls'} by {amount}"
    if r["if"]:
        v, op, bound, is_quantity = r["if"]
        text += f", but only in a round that starts with {_q(v)} {'at or above' if op == '>=' else 'below'} {_q(bound) if is_quantity else bound}"
    return text + "."


def render(w):
    lines = engine.intro(w, positions=False) + ["", "The matter is followed through these quantities, with their values now:"]
    lines += [f"{_q(i)}. {_name(w, i)}: {v}" for i, v in enumerate(w["init"])]
    lines += ["", "What happens each round. Every change in a round is worked out from the values at the start of that round, and all are applied together. "
              "A fraction of a quantity is rounded down to a whole number. A quantity that would fall below 0 is set to 0."]
    lines += [f"{i}. {_rule_text(r)}" for i, r in enumerate(w["rules"], 1)]
    lines += ["", f"Policies. Exactly one is in force for all {w['rounds']} rounds."]
    for i, policy in enumerate(w["policies"]):
        if i == 0:
            lines.append("A. Leave things as they are: nothing is added to the rules above.")
            continue
        if "first" in policy:
            a, h, b = policy["first"]
            lines.append(f"{engine.LETTERS[i]}. Policy {engine.LETTERS[a]} is in force for the first {h} rounds, then policy {engine.LETTERS[b]} for the other {w['rounds'] - h}.")
            continue
        parts = [_rule_text(r)[:-1] for r in policy["rules"]]
        parts += [f"{_q(v)} is held at no more than {cap} (if it would end a round higher, it is set to {cap})" for v, cap in policy["caps"]]
        lines.append(f"{engine.LETTERS[i]}. {engine.label(w, i - 1)}. As drafted here it means that, in addition, each round, " + "; ".join(parts) + ".")
    return "\n".join(lines)


def questions(w, ans):
    letters = engine.LETTERS[:len(w["policies"])]
    q1 = (f"Question. Policy {letters[w['ask']]} is in force. What does each quantity stand at after {w['rounds']} rounds?\n"
          "End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{_q(i)}": <integer>' for i in range(len(w["vars"]))) + "}")
    q2 = (f"Question. For each policy, what does {_q(w['target'])} ({_name(w, w['target'])}) stand at after {w['rounds']} rounds? Under which policy is it "
          f"{'highest' if w['high'] else 'lowest'}?\n"
          "End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{x}": <integer>' for x in letters) + ', "best": "<policy letter>"}')
    a1 = {_q(i): v for i, v in enumerate(ans["end"][w["ask"]])}
    a2 = dict({x: e[w["target"]] for x, e in zip(letters, ans["end"])}, best=letters[ans["best"]])
    if "menu" in w:
        tell = lambda m: "Each round, in addition, " + "; ".join(_rule_text(r)[:-1] for r in m["rules"])
        lines = ", ".join(f"{_q(i)} at {'least' if w['high'] else 'most'} {abs(v)}" for i, v in zip(_own_quantities(w), w["goal"]))
        return [engine.search_question(w | ans, "The parties can also agree on any of the measures below. They would be in force for all the rounds, on top of the rules above, with policy A "
                                       "(things otherwise left as they are).", tell,
                                       f"Each party has said where its own quantity must stand after {w['rounds']} rounds: {lines}. Which measures should be agreed so that every one of "
                                       "these is met, at the lowest total cost?"), {"q": q2, "answer": a2, "final": json.dumps(a2), "names": list(letters)}]
    return [{"q": q1, "answer": a1, "final": json.dumps(a1)}, {"q": q2, "answer": a2, "final": json.dumps(a2), "names": list(letters)}]


def score(question, final):
    """Fraction of the stated values that are right; the best policy counts as one more value, and only when every
    value beside it is right (alone it is one of a few letters)."""
    o, a = obj(final), question["answer"]
    if "measures" in a:
        return engine.search_score(question, final)
    values = [same_num(get(o, k), v) for k, v in a.items() if k != "best"]
    return fraction(values + ([all(values) and same_name(get(o, "best"), a["best"])] if "best" in a else []))


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
