"""timing: a choice that cannot be undone, news that is on its way, and what waiting or flexibility is worth.

The options are to choose now, to wait for news at a stated cost, or to pay for a start that can still be
changed. First answer: the weighted sum each option reaches when played as well as it can be. Second: the best
option by weighted sum, and the best by its guaranteed (lowest) result, which is often a different one. Which
option is best is spread evenly over the options, so "wait for the facts" is right only some of the time.
Solver: backward from the last news, one set of still-possible states at a time. Checker: every complete plan
of the choices an option makes before the true state is known (a choice for each thing that might be learned),
tried state by state, with every choice that is made once the state is known tried in that state.
"""
import itertools
import json
import sys

from civicreason.common import fraction, get, named, obj, same_num
from civicreason.dilemmas import engine

NAME = "timing"
# One row per level. size: states of the world. depth: measures to choose among, rounds of news (with two, the
# first round only narrows the states down to a group), and the points at which a flexible start can be changed.
LEVELS = {
    1: dict(states=2, k=2, rounds=1, groups=0, switches=1),
    2: dict(states=3, k=2, rounds=1, groups=0, switches=1),
    3: dict(states=4, k=3, rounds=2, groups=2, switches=1),
    4: dict(states=6, k=4, rounds=2, groups=3, switches=2),
    5: dict(states=9, k=5, rounds=2, groups=4, switches=2),
}


def _split(rng, total, parts):
    cuts = [0] + sorted(rng.sample(range(1, total), parts - 1)) + [total]
    return [b - a for a, b in zip(cuts, cuts[1:])]


def draw(rng, level, arch):
    row = LEVELS[level]
    n, k = row["states"], row["k"]
    w = engine.frame(rng, arch, 2, k)
    if row["rounds"] == 1:
        groups = [[s] for s in range(n)]
    else:
        sizes, order = _split(rng, n, row["groups"]), rng.sample(range(n), n)
        groups = [sorted(order[sum(sizes[:i]):sum(sizes[:i + 1])]) for i in range(len(sizes))]
    first = rng.randint(1, 4)
    undo = rng.randint(1, 4)
    w.update(weights=_split(rng, 10 if n < 8 else 20, n), value=[[rng.randint(0, 20) for _ in range(n)] for _ in range(k)], groups=sorted(groups),
             delay=[0, first, first + rng.randint(2, 5)], premium=rng.randint(1, 3), undo=[undo, undo + rng.randint(1, 3)], switches=row["switches"],
             options=[{"name": "now", "t": 0}] + [{"name": "wait" if row["rounds"] == 1 else f"wait_{t}", "t": t} for t in range(1, row["rounds"] + 1)]
             + [{"name": "flexible"}])
    s = solve(w)
    if s is None or s["best"] != int(arch["lot"] * len(w["options"])):
        return None
    return w


def _sets(w, t):
    """What is known at time t, as the sets of states that cannot yet be told apart."""
    n = len(w["weights"])
    return [list(range(n))] if t == 0 else w["groups"] if t == 1 else [[s] for s in range(n)]


def _s_value(w, opt, worst):
    wt, v, undo = w["weights"], w["value"], w["undo"]
    measures = range(len(v))
    fold = min if worst else sum
    unit = (lambda s, x: x) if worst else (lambda s, x: wt[s] * x)
    if "t" in opt:
        return fold(max(fold(unit(s, v[m][s] - w["delay"][opt["t"]]) for s in known) for m in measures) for known in _sets(w, opt["t"]))
    late = lambda m, s: max(v[x][s] - undo[1] * (x != m) for x in measures) if w["switches"] == 2 else v[m][s]
    return max(fold(max(fold(unit(s, late(m, s) - undo[0] * (m != start) - w["premium"]) for s in known) for m in measures) for known in w["groups"])
               for start in measures)


def _summary(sums, lows):
    best, safe = [i for i, x in enumerate(sums) if x == max(sums)], [i for i, x in enumerate(lows) if x == max(lows)]
    if len(best) > 1 or len(safe) > 1:
        return None
    return {"sums": sums, "best": best[0], "safe": safe[0], "floor": max(lows)}


def solve(w):
    return _summary([_s_value(w, o, False) for o in w["options"]], [_s_value(w, o, True) for o in w["options"]])


def _c_results(w, opt):
    """For every plan of the choices made before the true state is known (one choice for each thing that might be
    learned), its result in each state. A choice made once the true state is known touches that state alone, so
    every measure is tried for it there and the best is taken: that is best for the plan on either count."""
    n, measures, value = len(w["weights"]), range(len(w["value"])), w["value"]
    sets = _sets(w, opt["t"]) if "t" in opt else w["groups"]
    blind = [g for g in sets if len(g) > 1]  # what is chosen for these is chosen without knowing the state
    for start in ([None] if "t" in opt else measures):
        for plan in itertools.product(measures, repeat=len(blind)):
            out = [0] * n
            for g in sets:
                for s in g:
                    firsts = [plan[blind.index(g)]] if len(g) > 1 else measures
                    if "t" in opt:
                        out[s] = max(value[m][s] for m in firsts) - w["delay"][opt["t"]]
                        continue
                    ends = []
                    for m1 in firsts:
                        last = max(value[m2][s] - w["undo"][1] * (m2 != m1) for m2 in (measures if w["switches"] == 2 else [m1]))
                        ends.append(last - w["undo"][0] * (m1 != start))
                    out[s] = max(ends) - w["premium"]
            yield out


def check(w):
    sums, lows = [], []
    for opt in w["options"]:
        plans = list(_c_results(w, opt))
        sums.append(max(sum(x * r for x, r in zip(w["weights"], res)) for res in plans))
        lows.append(max(min(res) for res in plans))
    return _summary(sums, lows)


def render(w):
    L, n = engine.LETTERS, len(w["weights"])
    states = [f"S{s + 1}" for s in range(n)]
    two = len(w["options"]) == 4
    lines = engine.intro(w, positions=False)
    lines += ["", f"{w['polity']} must settle on exactly one of these measures:"] + [f"{L[m]}. {x[0].upper() + x[1:]}." for m, x in enumerate(w["levers"])]
    lines += ["", f"What a measure yields, in {w['unit']}, depends on which state of the world is the true one. Each state has a weight; the weights add up to {sum(w['weights'])}."]
    lines += [f"- {states[s]} (weight {w['weights'][s]}): " + ", ".join(f"{L[m]} yields {w['value'][m][s]}" for m in range(len(w["levers"]))) + "." for s in range(n)]
    if two:
        lines += ["", "What will be learned. After one round it will be known which of these groups the true state is in: "
                  + "; ".join("{" + ", ".join(states[s] for s in g) + "}" for g in w["groups"]) + ". After two rounds the true state itself will be known."]
    else:
        lines += ["", "What will be learned. After one round the true state will be known."]
    change = (f"after one round, with the group known, the measure may be kept or changed, and a change takes {w['undo'][0]} off the result" if two else
              f"after one round, with the true state known, the measure may be kept or changed, and a change takes {w['undo'][0]} off the result")
    if w["switches"] == 2:
        change += f"; after two rounds, with the true state known, it may be kept or changed once more, and a change at that point takes {w['undo'][1]} off the result"
    lines += ["", "Options. A measure chosen under any option but the last cannot be changed afterwards.",
              "- now: choose a measure at once, knowing only the weights."]
    for o in w["options"][1:-1]:
        rounds, known = ("one round", "the group" if two else "the true state") if o["t"] == 1 else ("two rounds", "the true state")
        lines.append(f"- {o['name']}: wait {rounds}, then choose a measure, knowing {known}. The wait takes {w['delay'][o['t']]} off the result, whatever is chosen.")
    lines.append(f"- flexible: pay {w['premium']}, which comes off the result, for a start that can still be changed. A measure is chosen at once; {change}.")
    return "\n".join(lines)


def questions(w, ans):
    names = [o["name"] for o in w["options"]]
    q1 = ("Question. An option's weighted sum is its result in each state times that state's weight, added up over the states (not divided by anything). "
          "For each option, what is its weighted sum when every choice under it is made so as to make that sum as high as possible?\n"
          "End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{x}": <integer>' for x in names) + "}")
    q2 = ("Question. (a) Which option has the highest weighted sum, when every choice under it is made so as to make that sum as high as possible "
          "(the sum being each state's result times its weight, added up), and what is that sum? (b) Judge each option instead by its lowest result over "
          "the states, with every choice under it made so as to make that lowest result as high as possible. Which option is best on that count, and what "
          "is its lowest result?\n"
          'End with a last line in exactly this form: FINAL: {"weighted": ["<option>", <integer>], "lowest": ["<option>", <integer>]}')
    a1 = dict(zip(names, ans["sums"]))
    a2 = {"weighted": [names[ans["best"]], ans["sums"][ans["best"]]], "lowest": [names[ans["safe"]], ans["floor"]]}
    return [{"q": q1, "answer": a1, "final": json.dumps(a1)}, {"q": q2, "answer": a2, "final": json.dumps(a2), "names": names}]


def score(question, final):
    """Weighted sums: fraction of options exactly right. Second question: half for each part, an option with its figure."""
    o, a = obj(final), question["answer"]
    if "weighted" not in a:
        return fraction(same_num(get(o, k), v) for k, v in a.items())
    return fraction([named(get(o, "weighted"), *a["weighted"]), named(get(o, "lowest"), *a["lowest"])])


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
