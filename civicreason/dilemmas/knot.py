"""knot: a reform every direct route to which is vetoed; find a way through.

The way through is a trade across levers, side-payments out of the parties' purses, and at depth the order in
which levers are moved, since every veto holder looks at where it stands after each step. Any route that works
is a full answer: the scorer replays it. In every scenario some payment is needed. Solver: running positions
down the tree of orders and a closed form for the payments needed against what can be paid. Checker: builds the
payments one by one and replays every candidate route through the same function that scores a model's answer.
"""
import itertools
import json
import math
import sys

from civicreason.common import get, num, obj, same_num, same_set
from civicreason.dilemmas import engine

NAME = "knot"
# One row per level. size: n parties, `blocks` of them holding a veto. depth: k levers with `settings` settings
# above 0, joint effects, whether steps are taken one at a time (seq), and `steps`: the most levers a route may move.
# Where `steps` is set, the reform never gets through on payments alone. `purse` is the largest purse (4 unless stated).
LEVELS = {
    1: dict(n=3, k=3, settings=2, touch=2, links=0, blocks=2, seq=False),
    2: dict(n=4, k=3, settings=2, touch=2, links=1, blocks=2, seq=False),
    3: dict(n=6, k=4, settings=2, touch=3, links=1, blocks=3, seq=True),
    4: dict(n=10, k=4, settings=2, touch=4, links=3, blocks=5, seq=True),
    5: dict(n=12, k=5, settings=2, touch=4, links=5, blocks=6, seq=True),
    6: dict(n=14, k=8, settings=2, touch=5, links=8, blocks=11, seq=True, steps=4, purse=2),
    7: dict(n=16, k=8, settings=3, touch=6, links=12, blocks=13, seq=True, steps=4, purse=2),
    # from level 8 every party holds a veto with a red line of its own, the levers are moved in a fixed order with the vetoes
    # looked at after every step, and the first question is a search over all packages: the cheapest one that carries the
    # reform through. The second question follows one stated package step by step.
    8: dict(n=12, k=8, settings=4, touch=6, links=12, search=True),
    9: dict(n=16, k=8, settings=6, touch=7, links=16, search=True),
    10: dict(n=20, k=8, settings=9, touch=8, links=20, search=True),
}


def _s_ends(w, chosen):
    """Every party's position under the package the chosen settings make up, then three times the setting the reform lever ends
    at (so that a red line up to 2 lower still asks for the same setting); None if two settings are of the same lever."""
    pos, at = list(w["base"]), {}
    for i in chosen:
        l, s = w["menu"][i]["set"]
        if l in at:
            return None
        at[l] = s
        pos = [p + d for p, d in zip(pos, w["effects"][l][s - 1])]
    for link in w["links"]:
        if all(at.get(l, 0) >= s for l, s in link["when"]):
            pos[link["actor"]] += link["delta"]
    return pos + [3 * at.get(0, 0)]


def _c_ends(w, chosen):
    pkg = engine.packed(w, chosen)
    return pkg and engine.position(w, pkg) + [3 * pkg[0]]


def _short(w, pos):
    return [a for a, line in enumerate(w["goal"][:-1]) if pos[a] < line]


def draw(rng, level, arch):
    row = LEVELS[level]
    if "search" in row:
        w = engine.pw(rng, engine.frame(rng, arch, row["n"], row["k"]), row["settings"], row["touch"], row["links"])
        engine.lever_menu(rng, w)
        moved = rng.sample(range(row["k"]), 4)
        w.update(shown=[rng.randint(1, row["settings"]) * (l in moved) for l in range(row["k"])], goal=engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen)))
        return w if w["goal"] and w["goal"][-1] > 0 and _short(w, engine.position(w, w["shown"])) else None  # the reform lever is moved, and the stated package is vetoed
    w = engine.pw(rng, engine.frame(rng, arch, row["n"], row["k"]), row["settings"], row["touch"], row["links"])
    engine.limits(rng, w, blocks=row["blocks"])
    w.update(seq=row["seq"], goal=rng.randint(1, row["settings"]), purse=[rng.randint(0, row.get("purse", 4)) for _ in range(row["n"])], steps=row.get("steps", row["k"]))
    direct = [[s] + [0] * (row["k"] - 1) for s in range(w["goal"], row["settings"] + 1)]
    if any(engine.passes(w, p) for p in direct):
        return None  # not a knot: the reform alone gets through
    if _works(w, _wordy(w)) and rng.random() < 0.95:
        return None  # the trade the words alone point to may be one that works with the right payments, but hardly ever
    s = solve(w)
    eligible = (row["settings"] + 1 - w["goal"]) * sum(math.comb(row["k"] - 1, j) * row["settings"] ** j for j in range(w["steps"]))  # end states a route may reach
    if s is None or s["min"] == 0 or s["ends"] > max(1, eligible // 4) or (row["seq"] and s["any_order"] == s["ends"]):
        return None  # some payment must be needed, few end states may be reachable, and where steps are taken in turn the order must matter
    if "steps" in row and any(st.count(0) == row["k"] - 1 for st in s["states"]):
        return None  # at the top levels the reform alone does not get through whatever is paid: a trade across levers is needed
    return w


def _wordy(w):
    """The end state a reader of the words alone goes for: the reform at its top setting with every other lever
    that is said to help more veto holders than it hurts."""
    return [len(w["effects"][0])] + engine.wordy(w, _vetoes(w))[1:]


def _works(w, pkg):
    """Do these settings get through in some order, with the side-payments that keep every veto holder whole?"""
    changed = [l for l in range(len(pkg)) if pkg[l]]
    if len(changed) > w["steps"]:
        return False
    for order in itertools.permutations(changed) if w["seq"] else [changed]:
        steps = [[l, pkg[l]] for l in order]
        pay = _settle(w, steps)
        if pay is not None and replay(w, _answer(steps, pay))[0]:
            return True
    return False


def _vetoes(w):
    return [lim["actor"] for lim in w["limits"]]


def solve(w):
    if "menu" in w:
        found = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
        shown = [i for i, m in enumerate(w["menu"]) if w["shown"][m["set"][0]] == m["set"][1]]
        return found and {"found": found, "short": _short(w, _s_ends(w, shown)), "cost": sum(w["menu"][i]["cost"] for i in shown)}
    k, base, purse, vetoes, seq = len(w["levers"]), w["base"], w["purse"], _vetoes(w), w["seq"]
    free = sum(p for a, p in enumerate(purse) if a not in vetoes)
    held = [base[b] for b in vetoes]  # only the veto holders' positions are followed
    moves = [[[row[b] for b in vetoes] for row in rows] for rows in w["effects"]]
    best, states, any_order = None, [], 0

    def owed(low):
        """What the veto holders must be paid if these are the lowest points they pass through; None if the purses cannot cover it."""
        short = [h - x for h, x in zip(held, low)]  # what each must receive (negative: what it can spare)
        need = sum(v for v in short if v > 0)
        return need if need <= free + sum(min(purse[b], -v) for b, v in zip(vetoes, short) if v <= 0) else None

    for pkg in itertools.product(*[range(len(e) + 1) for e in w["effects"]]):
        if pkg[0] < w["goal"] or pkg.count(0) < k - w["steps"]:
            continue
        changed = [l for l in range(k) if pkg[l]]
        live = [(x["when"][0][0], x["when"][1][0], vetoes.index(x["actor"]), x["delta"]) for x in w["links"] if x["actor"] in vetoes and all(pkg[l] >= s for l, s in x["when"])]
        end = [h + sum(moves[l][pkg[l] - 1][i] for l in changed) + sum(d for _, _, actor, d in live if actor == i) for i, h in enumerate(held)]
        if owed(end) is None:
            continue  # every order passes through the end state: if that cannot be paid for, no order works
        tally = [0, 0]  # orders that work, orders tried

        def go(order, pos, low):
            """Down the tree of orders, with the positions so far and the lowest point each veto holder has passed through."""
            nonlocal best
            if len(order) == len(changed):
                need = owed(low if seq else pos)
                tally[1] += 1
                if need is not None:
                    tally[0] += 1
                    if best is None or need < best[0]:
                        best = (need, [[l, pkg[l]] for l in order])
                return
            for l in changed:
                if l not in order:
                    new = [p + d for p, d in zip(pos, moves[l][pkg[l] - 1])]
                    for a, b, actor, delta in live:
                        if (a == l and b in order) or (b == l and a in order):
                            new[actor] += delta
                    go(order + [l], new, list(map(min, low, new)))
                    if not seq:
                        break  # one vote: the order does not matter

        go([], held, [10 ** 6] * len(vetoes))
        states += [list(pkg)] * (tally[0] > 0)
        any_order += tally[0] == tally[1]
    return None if best is None else {"min": best[0], "ends": len(states), "any_order": any_order, "route": best[1], "states": states}


def _settle(w, steps, table=None):
    """Side-payments that keep every veto holder whole along these steps, payer by payer, or None if the purses cannot cover them.
    table, if given, holds the positions under every setting of the levers that can come up."""
    vetoes, pkg, states = _vetoes(w), [0] * len(w["levers"]), []
    for l, s in steps:
        pkg[l] = s
        states.append(table[tuple(pkg)] if table else engine.position(w, pkg))
    states = states if w["seq"] else states[-1:]
    spare = {a: w["purse"][a] for a in range(len(w["actors"]))}
    owed = {}
    for b in vetoes:
        short = max(w["base"][b] - pos[b] for pos in states)
        if short > 0:
            owed[b], spare[b] = short, 0
        else:
            spare[b] = min(spare[b], -short)
    pay = []
    for b in sorted(owed):
        for a in sorted(spare):
            give = min(spare[a], owed[b])
            if give:
                pay.append([w["actors"][a]["name"], w["actors"][b]["name"], give])
                spare[a] -= give
                owed[b] -= give
        if owed[b]:
            return None
    return pay


def _answer(steps, pay):
    return {"steps": [[engine.LETTERS[l], s] for l, s in steps], "pay": pay}


def replay(w, o):
    """A stated route, step by step -> (does it work, the end state it reaches; None if it is not a route to the reform within the purses)."""
    steps, pay = get(o, "steps"), get(o, "pay", [])
    if not isinstance(steps, list) or not isinstance(pay, list):
        return False, None
    n, pkg, states, net, paid = len(w["actors"]), [0] * len(w["levers"]), [], [0] * len(w["actors"]), [0] * len(w["actors"])
    for p in pay:
        a, b, x = (engine.who(w, p[0]), engine.who(w, p[1]), num(p[2])) if isinstance(p, list) and len(p) == 3 else (None, None, None)
        if a is None or b is None or a == b or x not in range(1, 1000):
            return False, None
        net[a], net[b], paid[a] = net[a] - int(x), net[b] + int(x), paid[a] + int(x)
    for st in steps:
        l = engine.LETTERS.find(str(st[0]).strip().upper()) if isinstance(st, list) and len(st) == 2 and len(str(st[0]).strip()) == 1 else -1
        if not 0 <= l < len(pkg) or pkg[l] or num(st[1]) not in range(1, len(w["effects"][l]) + 1):
            return False, None
        pkg[l] = int(num(st[1]))
        states.append(engine.position(w, pkg))
    if pkg[0] < w["goal"] or len(steps) > w["steps"] or any(paid[a] > w["purse"][a] for a in range(n)):
        return False, None
    return all(pos[b] + net[b] >= w["base"][b] for pos in (states if w["seq"] else states[-1:]) for b in _vetoes(w)), pkg


def check(w):
    if "menu" in w:
        found = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
        return found and {"found": found, "short": _short(w, engine.position(w, w["shown"])), "cost": engine.cost(w, w["shown"])}
    k, best, found, any_order = len(w["levers"]), None, [], 0
    table = {pkg: engine.position(w, pkg) for pkg in itertools.product(*[range(len(e) + 1) for e in w["effects"]]) if k - pkg.count(0) <= w["steps"]}
    for pkg in table:
        if pkg[0] < w["goal"]:
            continue
        changed = [l for l in range(k) if pkg[l]]
        if _settle(dict(w, seq=False), [[l, pkg[l]] for l in changed], table) is None:
            continue  # the end state cannot be paid for even in one vote, so no order of steps gets there
        works = total = 0
        for order in (itertools.permutations(changed) if w["seq"] else [tuple(changed)]):
            steps = [[l, pkg[l]] for l in order]
            pay = _settle(w, steps, table)
            total += 1
            if pay is not None and replay(w, _answer(steps, pay))[0]:
                works += 1
                paid = sum(p[2] for p in pay)
                if best is None or paid < best[0]:
                    best = (paid, steps)
        if works:
            found.append(list(pkg))
        any_order += works == total
    return None if best is None else {"min": best[0], "ends": len(found), "any_order": any_order, "route": best[1], "states": found}


def render(w):
    if "menu" in w:
        L = engine.LETTERS
        return "\n".join(engine.intro(w) + engine.lever_text(w) + [
            "", f"The reform at stake is lever A: it must end at setting {(w['goal'][-1] + 2) // 3} or higher.",
            "", "Vetoes. Every party holds a veto and uses it against any package that leaves it below its red line: " + ", ".join(f"{a['name']} {v}" for a, v in zip(w["actors"], w["goal"])) + "."])
    lines = engine.intro(w) + engine.lever_text(w, costs=False)
    lines += ["", f"The reform at stake is lever A: it must end at setting {w['goal']} or higher."]
    lines += engine.limits_text(w, "Vetoes.")
    lines += ["", f"Side-payments. Parties may pay one another in {w['unit']}: a payment lowers the payer's position and raises the receiver's by the same "
              "amount. No party may pay out more than its purse in total. Purses: " + ", ".join(f"{a['name']} {p}" for a, p in zip(w["actors"], w["purse"])) + "."]
    if w["seq"]:
        lines += ["", "Steps. Levers are moved one at a time, each lever at most once, straight to its final setting; a lever that is not moved stays at 0. "
                  + (f"No more than {w['steps']} levers may be moved in all. " if w["steps"] < len(w["levers"]) else "") +
                  "All side-payments are made before the first step. After every step each veto holder looks at its position at that point, payments "
                  "counted, and stops the whole route if it is below its present position."]
    else:
        lines += ["", "The settings are adopted together in one vote. A veto holder stops the package if, payments counted, it would end below its present position."]
    return "\n".join(lines)


def questions(w, ans):
    if "menu" in w:
        L, names = engine.LETTERS, [a["name"] for a in w["actors"]]
        a2 = {"below": [names[a] for a in ans["short"]], "cost": ans["cost"]}
        shown = ", ".join(f"{L[l]} at setting {s}" for l, s in enumerate(w["shown"]))
        return [engine.package_question(w | ans, "Which package carries the reform through, with lever A where it must be and no party using its veto, at the lowest total cost of its settings?"),
                {"q": f"Question. Take this package: {shown}. Which parties veto it, and what do its settings cost in total?\n"
                      'End with a last line in exactly this form: FINAL: {"below": ["<party>", ...], "cost": <integer>}', "answer": a2, "final": json.dumps(a2), "names": names}]
    order = " in the order they are taken" if w["seq"] else ""
    q1 = (f"Question. Find a route that gets A to setting {w['goal']} or higher without being stopped. Give the steps{order}, each as [lever, setting], "
          "and the side-payments, each as [payer, receiver, amount] (an empty list if there are none). Any route that works is a full answer.\n"
          'End with a last line in exactly this form: FINAL: {"steps": [["A", <setting>], ...], "pay": [["<payer>", "<receiver>", <amount>], ...]}')
    q2 = ("Question. (a) What is the smallest total of side-payments with which some route works? (b) How many different end states (the final "
          "settings of all levers) can be reached by some route that works?\n"
          'End with a last line in exactly this form: FINAL: {"a": <integer>, "b": <integer>}')
    values = [ans["min"], ans["ends"]]
    return [{"q": q1, "answer": {"world": w, "states": ans["states"]}, "final": json.dumps(_answer(ans["route"], _settle(w, ans["route"]))), "open": True},
            {"q": q2, "answer": {"values": values}, "final": json.dumps(dict(zip("ab", values)))}]


def score(question, final):
    """Route: 1 if it works when replayed; 0.3 if it is stopped but ends, within the purses, in an end state that
    some working route reaches (the right trade with the wrong payments or order); otherwise 0. Numbers: 1 only
    when both are right, since each alone is a small number that a guess could hit."""
    o, a = obj(final), question["answer"]
    if "package" in a:
        return engine.search_score(question, final)
    if "below" in a:
        return (same_set(get(o, "below"), a["below"]) + same_num(get(o, "cost"), a["cost"])) / 2
    if "values" in a:
        return float(all(same_num(get(o, k), v) for k, v in zip("ab", a["values"])))
    ok, end = replay(a["world"], o)
    return 1.0 if ok else 0.3 * (end in a["states"])


def baseline(q, kind, rng):
    if "package" in q["answer"] or "below" in q["answer"]:
        return None
    if "world" not in q["answer"]:
        return None
    w = q["answer"]["world"]
    if kind == "do_nothing":
        return {"steps": [], "pay": []}
    if kind == "words":  # the reform at its top setting, after every other lever said to help more veto holders than it hurts; no payments
        pkg = _wordy(w)
        return _answer([[l, s] for l, s in enumerate(pkg) if s and l] + [[0, pkg[0]]], [])
    if kind == "greedy":
        pkg = engine.greedy(w, lambda p: p[0] >= w["goal"])
    else:  # random settings that reach the reform, no payments
        pkg = [rng.randint(w["goal"], len(w["effects"][0]))] + [rng.randint(0, len(e)) for e in w["effects"][1:]]
    return _answer([[l, s] for l, s in enumerate(pkg) if s], [])


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
