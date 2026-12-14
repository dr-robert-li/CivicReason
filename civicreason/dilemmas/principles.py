"""principles: what each named decision principle selects among the plans on the table.

The answer is a mapping from principle to the plan it selects and the figure that decides it. No principle is
treated as the right one; each sub-answer is a matter of fact. The second question withdraws a plan. Solver:
sums over parties weighted by members. Checker: one record per member, counted one by one.
"""
import json
import sys
from collections import Counter

from civicreason.common import fraction, get, obj, same
from civicreason.dilemmas import covertext, engine

NAME = "principles"
# One row per level. size: n parties (each with members). depth: k levers with `settings` settings above 0,
# joint effects, plans on the table, the principles asked, and how many different plans they must select. `loss`
# widens the limit of the limited-loss principle, which few of many plans would pass otherwise.
_BASE = ["majority", "worst_off", "total"]
LEVELS = {
    1: dict(n=3, k=2, settings=1, touch=2, links=0, plans=3, rules=_BASE, differ=2),
    2: dict(n=4, k=3, settings=2, touch=2, links=0, plans=3, rules=_BASE, differ=2),
    3: dict(n=6, k=3, settings=2, touch=3, links=1, plans=4, rules=_BASE + ["pairwise"], differ=3),
    4: dict(n=10, k=5, settings=2, touch=4, links=4, plans=6, rules=_BASE + ["pairwise", "limited_loss", "needy"], differ=3),
    5: dict(n=14, k=7, settings=3, touch=5, links=8, plans=8, rules=_BASE + ["pairwise", "limited_loss", "needy"], differ=4),
    6: dict(n=18, k=8, settings=3, touch=6, links=20, plans=16, rules=_BASE + ["pairwise", "limited_loss", "needy"], differ=4, loss=3),
    7: dict(n=24, k=8, settings=3, touch=8, links=44, plans=28, rules=_BASE + ["pairwise", "limited_loss", "needy"], differ=4, loss=3),
}
# from level 8 only the first question is asked, with more parties, plans, joint effects and settings to a lever at each level, and the second
# question is the search (engine.cover_question)
LEVELS.update({8: dict(LEVELS[7], n=26, plans=32, links=50, settings=4, loss=4), 9: dict(LEVELS[7], n=28, plans=36, links=56, settings=6, loss=6),
               10: dict(LEVELS[7], n=30, plans=40, links=62, settings=9, loss=9)})
# who offers the measures of the search question, and why every party must gain
LEAD = ("Whichever plan is adopted, the chair of the sitting can attach the riders below to it; they change no lever. Each adds to the positions of "
        "the parties it names, and the chair puts the plan to the members only when every party named here has gained what it has said it needs.")
_RULES = {
    "majority": ("Each member backs the plan under which its own party stands highest; members of a party with two or more equal-best plans back none. "
                 "The plan with the most backers is selected.", "backers"),
    "worst_off": "The plan under which the worst-placed party stands highest is selected.|position of the worst-placed party".split("|"),
    "total": "The plan with the highest sum of positions over all members (a party counts once for each member) is selected.|that sum".split("|"),
    "pairwise": ("Plans are set against each other two at a time. A member prefers the plan under which its party stands higher; members of a party that "
                 "stands equally under both take no side. The plan that is preferred by more members than its rival in every one of its contests is "
                 "selected; its figure is its narrowest margin. If there is no such plan, answer [0, 0].", "narrowest margin"),
    "limited_loss": ("Only plans that leave no party more than {loss} below its present position qualify; among them the plan with the highest sum of "
                     "positions over all members is selected. If no plan qualifies, answer [0, 0].", "that sum"),
    "needy": ("The plan with the highest sum of positions over the members of the parties whose present position is below {line} is selected.", "that sum"),
}


def draw(rng, level, arch):
    row = LEVELS[level]
    w = engine.pw(rng, engine.frame(rng, arch, row["n"], row["k"]), row["settings"], row["touch"], row["links"])
    plans = []
    while len(plans) < row["plans"]:  # different plans, without listing every package there is
        plan = [rng.randint(0, row["settings"]) for _ in range(row["k"])]
        plans += [plan] * (plan not in plans)
    w.update(size=[rng.randint(2, 9) for _ in range(row["n"])], plans=plans, rules=row["rules"],
             line=sorted(w["base"])[row["n"] // 2], loss=rng.randint(1, 4) * row.get("loss", 1), drop=None)
    first = _s_map(w, range(row["plans"]))
    if first is None or len({p for p, _ in first.values() if p}) < row["differ"]:
        return None
    within = sum(all(x >= b - w["loss"] for x, b in zip(engine.position(w, plan), w["base"])) for plan in w["plans"])
    if ("limited_loss" in first and not 2 <= within < row["plans"]) or (first.get("pairwise") == [0, 0] and rng.random() < 0.8):
        return None  # "nothing qualifies" must not be the usual answer
    w["drop"] = rng.choice(sorted({p for p, _ in first.values() if p})) - 1  # the plan withdrawn in the second question is one that was selected
    return w if solve(w) else None


def _top(scores):
    """[plan, figure] for the single highest figure; None on a tie; [-1, 0] when nothing qualifies."""
    if not scores:
        return [-1, 0]
    best = max(scores.values())
    win = [p for p, v in scores.items() if v == best]
    return [win[0], best] if len(win) == 1 else None


def _s_map(w, plans):
    size, base, n = w["size"], w["base"], len(w["actors"])
    pos = {}
    for p in plans:
        rows = [w["effects"][l][s - 1] for l, s in enumerate(w["plans"][p]) if s]
        pos[p] = [b + sum(r[a] for r in rows) for a, b in enumerate(base)]
        for x in w["links"]:
            if all(w["plans"][p][l] >= s for l, s in x["when"]):
                pos[p][x["actor"]] += x["delta"]
    total = {p: sum(m * x for m, x in zip(size, pos[p])) for p in plans}
    out = {}
    for rule in w["rules"]:
        if rule == "majority":
            backers = Counter({p: 0 for p in plans})
            for a in range(n):
                best = max(pos[p][a] for p in plans)
                top = [p for p in plans if pos[p][a] == best]
                if len(top) == 1:
                    backers[top[0]] += size[a]
            got = _top(backers)
        elif rule == "worst_off":
            got = _top({p: min(pos[p]) for p in plans})
        elif rule == "total":
            got = _top(total)
        elif rule == "needy":
            got = _top({p: sum(size[a] * pos[p][a] for a in range(n) if base[a] < w["line"]) for p in plans})
        elif rule == "limited_loss":
            got = _top({p: total[p] for p in plans if min(x - b for x, b in zip(pos[p], base)) >= -w["loss"]})
        else:
            margin = {}  # the narrowest margin of each plan that wins every one of its contests; a plan is dropped at its first contest not won
            for p in plans:
                for q in plans:
                    if q != p:
                        m = sum(size[a] * ((pos[p][a] > pos[q][a]) - (pos[p][a] < pos[q][a])) for a in range(n))
                        margin[p] = min(m, margin.get(p, m))
                        if m <= 0:
                            del margin[p]
                            break
            got = _top(margin)
        if got is None:
            return None
        out[rule] = [got[0] + 1, got[1]]
    return out


def solve(w):
    both = [_s_map(w, list(range(len(w["plans"])))), _s_map(w, [p for p in range(len(w["plans"])) if p != w["drop"]])]
    return None if None in both else both


def _c_map(w, plans):
    members = [a for a, m in enumerate(w["size"]) for _ in range(m)]
    pos = {p: engine.position(w, w["plans"][p]) for p in plans}
    out = {}
    for rule in w["rules"]:
        tally = {}
        for p in plans:
            if rule == "majority":
                tally[p] = len([a for a in members if all(pos[p][a] > pos[q][a] for q in plans if q != p)])
            elif rule == "worst_off":
                tally[p] = min(pos[p][a] for a in members)
            elif rule == "total" or (rule == "limited_loss" and not any(w["base"][a] - pos[p][a] > w["loss"] for a in members)):
                tally[p] = sum(pos[p][a] for a in members)
            elif rule == "needy":
                tally[p] = sum(pos[p][a] for a in members if w["base"][a] < w["line"])
            elif rule == "pairwise":
                margins = [len([a for a in members if pos[p][a] > pos[q][a]]) - len([a for a in members if pos[q][a] > pos[p][a]]) for q in plans if q != p]
                if min(margins) > 0:
                    tally[p] = min(margins)
        winners = [p for p in tally if tally[p] == max(tally.values())]
        if len(winners) > 1:
            return None
        out[rule] = [winners[0] + 1, tally[winners[0]]] if winners else [0, 0]
    return out


def check(w):
    both = [_c_map(w, list(range(len(w["plans"])))), _c_map(w, [p for p in range(len(w["plans"])) if p != w["drop"]])]
    return None if None in both else both


def render(w):
    lines = engine.intro(w) + ["Members: " + ", ".join(f"{a['name']} {m}" for a, m in zip(w["actors"], w["size"])) + "."]
    lines += engine.lever_text(w, costs=False) + ["", "Plans on the table. Exactly one is adopted; a lever a plan does not mention stays at 0."]
    for i, plan in enumerate(w["plans"], 1):
        lines.append(f"Plan {i}: " + (", ".join(f"{engine.LETTERS[l]} at {s}" for l, s in enumerate(plan) if s) or "every lever at 0") + ".")
    lines += ["", "Principles. Each selects one plan, by its own test."]
    lines += [f"- {rule}: {_RULES[rule][0].format(line=w['line'], loss=w['loss'])}" for rule in w["rules"]]
    return "\n".join(lines)


def questions(w, ans):
    form = "{" + ", ".join(f'"{rule}": [<plan number>, <{_RULES[rule][1]}>]' for rule in w["rules"]) + "}"
    q1 = ("Question. For each principle, which plan does it select, and what is the figure that decides it?\n"
          f"End with a last line in exactly this form: FINAL: {form}")
    q2 = (f"Question. Plan {w['drop'] + 1} is withdrawn; the other plans keep their numbers. For each principle, which of the remaining plans does it "
          f"select, and with what figure?\nEnd with a last line in exactly this form: FINAL: {form}")
    return [{"q": q, "answer": a, "final": json.dumps(a)} for q, a in ((q1, ans[0]), (q2, ans[1]))][:1 if "cover" in w else 2]


def score(question, final):
    """Fraction of the principles for which both the plan and its figure are right."""
    if "inst" in question:
        return covertext.score(question, final)
    o = obj(final)
    return fraction(same(get(o, rule), key) for rule, key in question["answer"].items())


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
