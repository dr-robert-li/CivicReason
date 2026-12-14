"""robust: choose among plans when the reactions of named parties are uncertain.

Which plan holds up best depends on the test applied (worst case, regret, weighted sum, weighted sum among plans
that never fall below a floor), and that test is a value choice, so the answer is a mapping from test to plan
with its figure. The second question rules one reaction out. Solver: per-reaction subtotals for each plan and
column operations on the table of results. Checker: every result worked out on its own, term by term.
"""
import copy
import itertools
import json
import math
import sys

from civicreason.common import fraction, get, listing, obj, same
from civicreason.dilemmas import engine

NAME = "robust"
# One row per level. size: plans and states of the world (one reaction of each party whose reaction is open).
# depth: k measures, plans to compare (of up to `width` measures), joint effects inside a plan, and the tests asked.
# `cross` of the joint effects depend on the reactions of two parties at once, so that a plan's results cannot be
# added up party by party.
_BASE = ["worst_case", "regret", "weighted"]
LEVELS = {
    1: dict(n=3, k=3, plans=3, width=3, reactions=[2], links=0, rules=_BASE, differ=2),
    2: dict(n=4, k=4, plans=3, width=3, reactions=[3], links=1, rules=_BASE, differ=2),
    3: dict(n=5, k=4, plans=4, width=3, reactions=[3], links=2, rules=_BASE, differ=2),
    4: dict(n=8, k=6, plans=6, width=3, reactions=[3, 3], links=4, rules=_BASE + ["safe"], differ=3),
    5: dict(n=10, k=8, plans=8, width=4, reactions=[3, 3, 2], links=7, rules=_BASE + ["safe"], differ=3),
    6: dict(n=12, k=8, plans=12, width=5, reactions=[3, 3, 3, 2], links=12, cross=6, rules=_BASE + ["safe"], differ=3),
    7: dict(n=14, k=8, plans=16, width=6, reactions=[3, 3, 3, 3, 2], links=20, cross=12, rules=_BASE + ["safe"], differ=3),
}
# from level 8 the second question is a search: one plan is adopted, and the cheapest set of priced safeguards is asked for
# that secures a stated least result under every reaction a party may show
LEVELS.update({8: dict(LEVELS[4], menu=18), 9: dict(LEVELS[5], menu=24), 10: dict(LEVELS[5], reactions=[3, 3, 3], menu=32)})
_REACT = [["goes along", "resists", "pulls out"], ["stays calm", "retaliates", "splits"], ["holds firm", "wavers", "walks away"],
          ["signs on", "stalls", "defects"], ["keeps quiet", "protests", "goes to court"]]
_RULES = {
    "worst_case": ("Each plan is judged by its lowest result over the states of the world; the plan whose lowest result is highest is selected.", "its lowest result"),
    "regret": ("In each state, a plan's regret is the best result any plan gets in that state minus its own. Each plan is judged by its largest "
               "regret over the states; the plan whose largest regret is smallest is selected.", "its largest regret"),
    "weighted": ("Each plan is judged by its weighted sum: each state's result times the weight of that state, added up (not divided by anything). "
                 "The plan with the highest weighted sum is selected.", "its weighted sum"),
    "safe": ("Only plans whose result is {floor} or more in every state qualify; among them the plan with the highest weighted sum is selected. "
             "If no plan qualifies, answer [0, 0].", "its weighted sum"),
}


def draw(rng, level, arch):
    row = LEVELS[level]
    w = engine.frame(rng, arch, row["n"], row["k"])
    axes = [{"actor": a, "weights": _split(rng, 10, r)} for a, r in zip(rng.sample(range(row["n"]), len(row["reactions"])), row["reactions"])]
    sets = [m for size in range(1, row["width"] + 1) for m in itertools.combinations(range(row["k"]), size)]
    pairs = [list(p) for p in itertools.combinations(range(row["k"]), 2)]
    w.update(axes=axes, gain=[rng.randint(-3, 5) for _ in range(row["k"])],
             val=[[[rng.randint(-6, 7) for _ in ax["weights"]] for ax in axes] for _ in range(row["k"])],
             plans=[list(p) for p in rng.sample(sets, row["plans"])], rules=row["rules"], floor=0, drop=None, links=[])
    for pair in rng.sample(pairs, row["links"]):
        a = rng.randrange(len(axes))
        w["links"].append({"pair": pair, "axis": a, "reaction": rng.randrange(len(axes[a]["weights"])), "delta": rng.choice([-5, -4, -3, 3, 4, 5])})
        if len(w["links"]) <= row.get("cross", 0):  # it also takes a stated reaction of a second party
            b = rng.choice([x for x in range(len(axes)) if x != a])
            w["links"][-1]["also"] = [b, rng.randrange(len(axes[b]["weights"]))]
    if not all(any(set(x["pair"]) <= set(p) for p in w["plans"]) for x in w["links"]):
        return None  # every joint effect must bear on some plan
    lows = sorted((min(r) for r in _table(w, None)[1]), reverse=True)
    w["floor"] = lows[rng.randint(1, row["plans"] - 2)]  # at least two plans clear the floor and, ties apart, not all
    first = _s_map(w, None)
    if first is None or len({p for p, _ in first.values() if p}) < row["differ"] or ("safe" in first and lows[-1] >= w["floor"]):
        return None
    for a, r in rng.sample([(a, r) for a, ax in enumerate(axes) for r in range(len(ax["weights"]))], sum(row["reactions"])):
        w["drop"] = [a, r]  # the reaction ruled out in the second question: the first one that changes some selection
        second = _s_map(w, w["drop"])
        if second and any(second[k][0] != first[k][0] for k in first):
            break
    else:
        return None
    if "menu" in row:  # a safeguard moves what one measure of the adopted plan brings: in any case, or under one reaction; each priced item is two of them
        w["adopted"] = rng.randrange(row["plans"])
        some, plan = [-3, -2, -1, 1, 2, 3], w["plans"][w["adopted"]]
        spots = [([("gain", m)], some) for m in plan] + [([("val", m, a, r)], some) for m in plan for a, ax in enumerate(axes) for r in range(len(ax["weights"]))]
        w["menu"] = engine.menu(rng, row["menu"], spots)
        w["goal"] = engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen))
        if not w["goal"]:
            return None
    return w


def _split(rng, total, parts):
    """`parts` positive whole weights that add up to `total`."""
    cuts = [0] + sorted(rng.sample(range(1, total), parts - 1)) + [total]
    return [b - a for a, b in zip(cuts, cuts[1:])]


def _table(w, drop):
    """(weight of each state, result of each plan in each state), from per-reaction subtotals."""
    axes = w["axes"]
    states = list(itertools.product(*[[r for r in range(len(ax["weights"])) if drop != [a, r]] for a, ax in enumerate(axes)]))
    weights = [math.prod(axes[a]["weights"][r] for a, r in enumerate(st)) for st in states]
    table = []
    for plan in w["plans"]:
        fixed = sum(w["gain"][m] for m in plan)
        per = [[sum(w["val"][m][a][r] for m in plan) for r in range(len(ax["weights"]))] for a, ax in enumerate(axes)]
        live = [x for x in w["links"] if x["pair"][0] in plan and x["pair"][1] in plan]
        table.append([fixed + sum(per[a][r] for a, r in enumerate(st)) + sum(x["delta"] for x in live if st[x["axis"]] == x["reaction"] and ("also" not in x or st[x["also"][0]] == x["also"][1])) for st in states])
    return weights, table


def _single(marks, figure=None):
    """{plan: mark} -> [plan number, figure] for the single highest mark, None on a tie, [0, 0] when no plan is marked."""
    if not marks:
        return [0, 0]
    best = max(marks.values())
    win = [p for p, v in marks.items() if v == best]
    return [win[0] + 1, (figure or abs)(best)] if len(win) == 1 else None


def _s_map(w, drop):
    weights, table = _table(w, drop)
    top = [max(col) for col in zip(*table)]
    sums = {p: sum(x * v for x, v in zip(weights, row)) for p, row in enumerate(table)}
    out = {"worst_case": _single({p: min(row) for p, row in enumerate(table)}, int),
           "regret": _single({p: -max(t - v for t, v in zip(top, row)) for p, row in enumerate(table)}),
           "weighted": _single(sums, int),
           "safe": _single({p: sums[p] for p, row in enumerate(table) if min(row) >= w["floor"]}, int)}
    out = {rule: out[rule] for rule in w["rules"]}
    return None if None in out.values() else out


def _s_ends(w, chosen):
    """For every reaction of every reacting party, the lowest result of the adopted plan over the states in which it occurs, with the chosen safeguards bought."""
    w = engine.amended(w, chosen)
    results = _table(dict(w, plans=[w["plans"][w["adopted"]]]), None)[1][0]
    states = list(itertools.product(*[range(len(ax["weights"])) for ax in w["axes"]]))
    return [min(v for st, v in zip(states, results) if st[a] == r) for a, ax in enumerate(w["axes"]) for r in range(len(ax["weights"]))]


def solve(w):
    both = [_s_map(w, None), _s_map(w, w["drop"])]
    if None not in both and "menu" in w:
        both[1] = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
    return None if None in both else both


def _result(w, plan, state):
    total = 0
    for m in plan:
        total += w["gain"][m]
        for a, r in state.items():
            total += w["val"][m][a][r]
    for x in w["links"]:
        if all(m in plan for m in x["pair"]) and all(state[a] == r for a, r in [(x["axis"], x["reaction"])] + ([x["also"]] if "also" in x else [])):
            total += x["delta"]
    return total


def _c_map(w, drop):
    states = [{}]
    for a, ax in enumerate(w["axes"]):
        states = [dict(st, **{str(a): r}) for st in states for r in range(len(ax["weights"])) if drop != [a, r]]
    states = [{int(a): r for a, r in st.items()} for st in states]
    out, every = {}, [[_result(w, plan, st) for st in states] for plan in w["plans"]]  # every result, worked out once
    for rule in w["rules"]:
        marks = {}
        for p, results in enumerate(every):
            weighted = sum(x * math.prod(w["axes"][a]["weights"][r] for a, r in st.items()) for x, st in zip(results, states))
            if rule == "worst_case":
                marks[p] = min(results)
            elif rule == "regret":
                marks[p] = -max(max(other[i] for other in every) - x for i, x in enumerate(results))
            elif rule == "weighted" or min(results) >= w["floor"]:
                marks[p] = weighted
        winners = [p for p in marks if marks[p] == max(marks.values())]
        if len(winners) > 1:
            return None
        out[rule] = [winners[0] + 1, abs(marks[winners[0]]) if rule == "regret" else marks[winners[0]]] if winners else [0, 0]
    return out


def _c_ends(w, chosen):
    gain, val = list(w["gain"]), copy.deepcopy(w["val"])
    for i in chosen:
        for kind, m, *at, by in w["menu"][i]["moves"]:
            if kind == "gain":
                gain[m] += by
            else:
                val[m][at[0]][at[1]] += by
    then, ends = dict(w, gain=gain, val=val), []
    for a, ax in enumerate(w["axes"]):
        for r in range(len(ax["weights"])):
            states = [{a: r}]  # every state of the world in which this reaction occurs
            for b, other in enumerate(w["axes"]):
                if b != a:
                    states = [{**st, b: x} for st in states for x in range(len(other["weights"]))]
            ends.append(min(_result(then, w["plans"][w["adopted"]], st) for st in states))
    return ends


def check(w):
    both = [_c_map(w, None), _c_map(w, w["drop"])]
    if None not in both and "menu" in w:
        both[1] = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
    return None if None in both else both


def _react(w, a, r):
    return f"{w['actors'][w['axes'][a]['actor']]['name']} {_REACT[a][r]}"


def render(w):
    lines = engine.intro(w, positions=False) + ["", f"The polity must adopt one plan. A plan's result is a number of {w['unit']} for the polity as a whole; higher is better."]
    lines += ["", "What is not known is how " + listing(w["actors"][ax["actor"]]["name"] for ax in w["axes"]) + " will react."]
    for a, ax in enumerate(w["axes"]):
        lines.append("- " + ", or ".join(f"{_react(w, a, r)} (weight {x})" for r, x in enumerate(ax["weights"])) + ".")
    if len(w["axes"]) > 1:
        lines.append("A state of the world is one reaction of each of them; its weight is the product of the weights of those reactions.")
    else:
        lines.append("Each reaction is one state of the world, with that weight.")
    lines += ["", "Measures. A measure is worth its fixed amount plus the amount stated for each reaction that occurs."]
    for m, name in enumerate(w["levers"]):
        parts = [f"{engine.signed(w['val'][m][a][r])} if {_react(w, a, r)}" for a, ax in enumerate(w["axes"]) for r in range(len(ax["weights"]))]
        lines.append(f"{engine.LETTERS[m]}. {engine.label(w, m)}. Fixed {engine.signed(w['gain'][m])}; " + ", ".join(parts) + ".")
    if w["links"]:
        lines += ["", "Joint effects, for a plan that contains both measures:"]
        lines += [f"- {engine.LETTERS[x['pair'][0]]} with {engine.LETTERS[x['pair'][1]]}: {engine.signed(x['delta'])} if {_react(w, x['axis'], x['reaction'])}"
                  + (f" and {_react(w, *x['also'])}." if "also" in x else ".") for x in w["links"]]
    lines += ["", "Plans. A plan's result in a state is the sum of its measures' worth in that state, plus any joint effects."]
    lines += [f"Plan {i}: " + " and ".join(engine.LETTERS[m] for m in plan) + "." for i, plan in enumerate(w["plans"], 1)]
    lines += ["", "Tests. Each selects one plan."] + [f"- {rule}: {_RULES[rule][0].format(floor=w['floor'])}" for rule in w["rules"]]
    return "\n".join(lines)


def questions(w, ans):
    form = "{" + ", ".join(f'"{rule}": [<plan number>, <{_RULES[rule][1]}>]' for rule in w["rules"]) + "}"
    q1 = f"Question. For each test, which plan does it select, and with what figure?\nEnd with a last line in exactly this form: FINAL: {form}"
    q2 = (f"Question. It becomes known that the reaction \"{_react(w, *w['drop'])}\" will not happen. States with that reaction are struck out; the "
          "weights of the remaining states stand as they are. For each test, which plan does it select now, and with what figure?\n"
          f"End with a last line in exactly this form: FINAL: {form}")
    if "menu" in w:
        L = engine.LETTERS
        part = lambda kind, m, *at, by: (f"{'adds' if by > 0 else 'takes'} {abs(by)} {'to' if by > 0 else 'from'} what {L[m]} brings "
                                         + ("in every state" if kind == "gain" else f"if {_react(w, *at)}"))
        cases = [(a, r) for a, ax in enumerate(w["axes"]) for r in range(len(ax["weights"]))]
        lines = "; ".join(f"if {_react(w, a, r)}, {v}" for (a, r), v in zip(cases, w["goal"]))
        return [{"q": q1, "answer": ans[0], "final": json.dumps(ans[0])},
                engine.search_question(dict(w, found=ans[1]), f"Plan {w['adopted'] + 1} is adopted. Before any party reacts, safeguards can be bought for it. Each one below changes what a "
                                       "measure of the plan brings.", lambda m: "It " + " and ".join(part(*move[:-1], by=move[-1]) for move in m["moves"]),
                                       f"Whatever a party does, the plan is to be worth a stated figure at the least. The figure for a reaction is the least the plan's result may be in any "
                                       f"state of the world in which that reaction occurs: {lines}. Which safeguards should be bought so that every one of these figures is met, at the "
                                       "lowest total cost?")]
    return [{"q": q, "answer": a, "final": json.dumps(a)} for q, a in ((q1, ans[0]), (q2, ans[1]))]


def score(question, final):
    """Fraction of the tests for which both the plan and its figure are right."""
    o = obj(final)
    if "measures" in question["answer"]:
        return engine.search_score(question, final)
    return fraction(same(get(o, rule), key) for rule, key in question["answer"].items())


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
