"""timing: a choice that cannot be undone, news that is on its way, and what waiting or flexibility is worth.

The options are to choose now, to wait for news at a stated cost, or to pay for a start that can still be
changed. First answer: the weighted sum each option reaches when played as well as it can be. Second: the best
option by weighted sum, and the best by its guaranteed (lowest) result, which is often a different one. Which
option is best is spread evenly over the options, so "wait for the facts" is right only some of the time.
Solver: backward from the last news, one set of still-possible states at a time. Checker: every complete plan
of the choices an option makes before the true state is known (a choice for each thing that might be learned),
tried state by state, with every choice that is made once the state is known tried in that state. Past level 5
there are too many complete plans to list (a choice for each of many groups), so the checker walks forward
instead: every choice at every point in turn, carrying what has been spent down to the result in each state.
"""
import functools
import itertools
import json
import sys

from civicreason.common import fraction, get, named, obj, same_num
from civicreason.dilemmas import engine

NAME = "timing"
# One row per level. size: states of the world. depth: measures to choose among, rounds of news (with two, the
# first round only narrows the states down to a group; with three, the second narrows the group down to a smaller
# one), and the points at which a flexible start can be changed.
LEVELS = {
    1: dict(states=2, k=2, rounds=1, groups=0, switches=1),
    2: dict(states=3, k=2, rounds=1, groups=0, switches=1),
    3: dict(states=4, k=3, rounds=2, groups=2, switches=1),
    4: dict(states=6, k=4, rounds=2, groups=3, switches=2),
    5: dict(states=9, k=5, rounds=2, groups=4, switches=2),
    6: dict(states=16, k=7, rounds=2, groups=6, switches=2),
    7: dict(states=24, k=8, rounds=3, groups=5, switches=3),
    # from level 8 the first question is a search: the cheapest set of priced preparations after which, whatever group
    # the true state is in, some measure yields at least a stated figure in every state of that group
    8: dict(states=12, k=5, rounds=2, groups=5, switches=2, menu=18),
    9: dict(states=16, k=6, rounds=2, groups=6, switches=2, menu=24),
    10: dict(states=20, k=7, rounds=2, groups=8, switches=2, menu=32),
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
    w.update(weights=_split(rng, 10 if n < 8 else 20 if n < 12 else 4 * n, n), value=[[rng.randint(0, 20) for _ in range(n)] for _ in range(k)], groups=sorted(groups),
             delay=[0, first, first + rng.randint(2, 5)], premium=rng.randint(1, 3), undo=[undo, undo + rng.randint(1, 3)], switches=row["switches"],
             options=[{"name": "now", "t": 0}] + [{"name": "wait" if row["rounds"] == 1 else f"wait_{t}", "t": t} for t in range(1, row["rounds"] + 1)]
             + [{"name": "flexible"}])
    if row["rounds"] == 3:  # a third round: one more wait, one more point of change, and each group of three or more states cut into smaller groups
        w["delay"].append(w["delay"][-1] + rng.randint(2, 5))
        w["undo"].append(w["undo"][-1] + rng.randint(1, 3))
        w["fine"] = []
        for g in w["groups"]:
            order, sizes = rng.sample(g, len(g)), _split(rng, len(g), min(len(g), rng.randint(2, 3))) if len(g) > 2 else [len(g)]
            w["fine"] += [sorted(order[sum(sizes[:i]):sum(sizes[:i + 1])]) for i in range(len(sizes))]
    s = solve(w)
    if s is None or s["best"] != int(arch["lot"] * len(w["options"])):
        return None
    if "menu" in row:  # a preparation moves what one measure yields in every state of one group, and each priced item is two of them
        w["menu"] = engine.menu(rng, row["menu"], [([("value", m, s) for s in g], [-3, -2, -1, 1, 2, 3, 4]) for m in range(k) for g in w["groups"]])
        w["goal"] = engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen))
        if not w["goal"]:
            return None
    return w


def _sets(w, t):
    """What is known at time t, as the sets of states that cannot yet be told apart."""
    n = len(w["weights"])
    return [list(range(n))] if t == 0 else w["groups"] if t == 1 else w["fine"] if t == 2 and "fine" in w else [[s] for s in range(n)]


def _s_value(w, opt, worst):
    wt, v, undo = w["weights"], w["value"], w["undo"]
    measures = range(len(v))
    fold = min if worst else sum
    unit = (lambda s, x: x) if worst else (lambda s, x: wt[s] * x)
    if "t" in opt:
        return fold(max(fold(unit(s, v[m][s] - w["delay"][opt["t"]]) for s in known) for m in measures) for known in _sets(w, opt["t"]))
    mass = (lambda known: 1) if worst else (lambda known: sum(wt[s] for s in known))  # what one unit off every result in these states takes off the count

    @functools.lru_cache(maxsize=None)
    def after(i, known, m):
        """The count over the states in `known` with i points of change behind and measure m in force, every later choice made as well as it can be."""
        if i == w["switches"]:
            return fold(unit(s, v[m][s]) for s in known)
        return fold(max(after(i + 1, part, x) - undo[i] * (x != m) * mass(part) for x in measures) for part in map(tuple, _sets(w, i + 1)) if part[0] in known)

    everything = tuple(range(len(wt)))
    return max(after(0, everything, start) for start in measures) - w["premium"] * mass(everything)


def _summary(sums, lows):
    best, safe = [i for i, x in enumerate(sums) if x == max(sums)], [i for i, x in enumerate(lows) if x == max(lows)]
    if len(best) > 1 or len(safe) > 1:
        return None
    return {"sums": sums, "best": best[0], "safe": safe[0], "floor": max(lows)}


def _s_ends(w, chosen):
    """For each group, the most that some measure yields in every state of it, with the chosen preparations funded."""
    value = engine.amended(w, chosen)["value"]
    return [max(min(row[s] for s in g) for row in value) for g in w["groups"]]


def solve(w):
    out = _summary([_s_value(w, o, False) for o in w["options"]], [_s_value(w, o, True) for o in w["options"]])
    if out and "menu" in w:
        out["found"] = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
    return out if out is None or out.get("found", 1) else None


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


def _c_walk(w, opt):
    """(highest weighted sum, highest lowest result) of an option, walking forward through its points of choice.
    What is chosen for one set of states that cannot be told apart touches those states alone, so each set is
    taken on its own: every measure is tried for it, and for each everything that can follow inside it."""
    weights, value, measures = w["weights"], w["value"], range(len(w["value"]))
    end = lambda known, m, spent: (sum(weights[s] * (value[m][s] - spent) for s in known), min(value[m][s] - spent for s in known))
    pick = lambda tries: (max(t[0] for t in tries), max(t[1] for t in tries))  # the choices open for one set: the best on each count
    join = lambda parts: (sum(p[0] for p in parts), min(p[1] for p in parts))  # sets of states side by side

    def go(i, known, m, spent):
        """Both counts over the states in `known`, with measure m in force after i points of choice and `spent` to come off the result."""
        if i == w["switches"]:
            return end(known, m, spent)
        return join([pick([go(i + 1, part, x, spent + w["undo"][i] * (x != m)) for x in measures]) for part in _sets(w, i + 1) if part[0] in known])

    if "t" in opt:
        return join([pick([end(known, m, w["delay"][opt["t"]]) for m in measures]) for known in _sets(w, opt["t"])])
    return pick([go(0, range(len(weights)), start, w["premium"]) for start in measures])


def _c_ends(w, chosen):
    value = [list(row) for row in w["value"]]
    for i in chosen:
        for _, m, s, by in w["menu"][i]["moves"]:
            value[m][s] += by
    ends = []
    for g in w["groups"]:
        sure = None  # the measure that is surest for this group, by its worst state there
        for row in value:
            worst = sorted(row[s] for s in g)[0]
            sure = worst if sure is None or worst > sure else sure
        ends.append(sure)
    return ends


def check(w):
    out = _check(w)
    if out and "menu" in w:
        out["found"] = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
    return out if out is None or out.get("found", 1) else None


def _check(w):
    sums, lows = [], []
    for opt in w["options"]:
        if len(w["weights"]) > 9:  # too many complete plans to list
            best = _c_walk(w, opt)
            sums.append(best[0])
            lows.append(best[1])
            continue
        plans = list(_c_results(w, opt))
        sums.append(max(sum(x * r for x, r in zip(w["weights"], res)) for res in plans))
        lows.append(max(min(res) for res in plans))
    return _summary(sums, lows)


def render(w):
    L, n = engine.LETTERS, len(w["weights"])
    states = [f"S{s + 1}" for s in range(n)]
    two = len(w["options"]) > 3
    learnt = ["the group"] * two + ["the smaller group"] * ("fine" in w) + ["the true state"]  # what is known after each round
    show = lambda sets: "; ".join("{" + ", ".join(states[s] for s in g) + "}" for g in sets)
    lines = engine.intro(w, positions=False)
    lines += ["", f"{w['polity']} must settle on exactly one of these measures:"] + [f"{L[m]}. {engine.label(w, m)}." for m in range(len(w["levers"]))]
    lines += ["", f"What a measure yields, in {w['unit']}, depends on which state of the world is the true one. Each state has a weight; the weights add up to {sum(w['weights'])}."]
    lines += [f"- {states[s]} (weight {w['weights'][s]}): " + ", ".join(f"{L[m]} yields {w['value'][m][s]}" for m in range(len(w["levers"]))) + "." for s in range(n)]
    if "fine" in w:
        lines += ["", f"What will be learned. After one round it will be known which of these groups the true state is in: {show(w['groups'])}. "
                  f"After two rounds it will be known which of these smaller groups it is in: {show(w['fine'])}. After three rounds the true state itself will be known."]
    elif two:
        lines += ["", "What will be learned. After one round it will be known which of these groups the true state is in: "
                  + show(w["groups"]) + ". After two rounds the true state itself will be known."]
    else:
        lines += ["", "What will be learned. After one round the true state will be known."]
    change = (f"after one round, with the group known, the measure may be kept or changed, and a change takes {w['undo'][0]} off the result" if two else
              f"after one round, with the true state known, the measure may be kept or changed, and a change takes {w['undo'][0]} off the result")
    if w["switches"] >= 2:
        change += f"; after two rounds, with {learnt[1]} known, it may be kept or changed once more, and a change at that point takes {w['undo'][1]} off the result"
    if w["switches"] == 3:
        change += f"; after three rounds, with the true state known, it may be kept or changed a last time, and a change at that point takes {w['undo'][2]} off the result"
    lines += ["", "Options. A measure chosen under any option but the last cannot be changed afterwards.",
              "- now: choose a measure at once, knowing only the weights."]
    for o in w["options"][1:-1]:
        rounds, known = ["one round", "two rounds", "three rounds"][o["t"] - 1], learnt[o["t"] - 1]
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
    if "menu" in w:
        L, group = engine.LETTERS, lambda g: "{" + ", ".join(f"S{s + 1}" for s in g) + "}"
        part = lambda m, s, by: f"{'raises' if by > 0 else 'lowers'} by {abs(by)} what {L[m]} yields in every state of {group(next(g for g in w['groups'] if s in g))}"
        tell = lambda m: "It " + " and ".join(part(*move[1:]) for move in m["moves"] if move[2] == min(s for g in w["groups"] if move[2] in g for s in g))
        lines = ", ".join(f"{group(g)} {v}" for g, v in zip(w["groups"], w["goal"]))
        return [engine.search_question(w | ans, f"Before it settles on anything, {w['polity']} can fund preparations. Each one below changes what a measure yields in the states of a group.", tell,
                                       f"Whatever group the true state turns out to be in, {w['polity']} wants to have some measure that yields at least a stated figure in every state of that "
                                       f"group (what waiting or a change takes off the result is left aside here): {lines}. Which preparations should be funded so that this holds for every "
                                       "group, at the lowest total cost?"), {"q": q2, "answer": a2, "final": json.dumps(a2), "names": names}]
    return [{"q": q1, "answer": a1, "final": json.dumps(a1)}, {"q": q2, "answer": a2, "final": json.dumps(a2), "names": names}]


def score(question, final):
    """Weighted sums: fraction of options exactly right. Second question: half for each part, an option with its figure."""
    o, a = obj(final), question["answer"]
    if "measures" in a:
        return engine.search_score(question, final)
    if "weighted" not in a:
        return fraction(same_num(get(o, k), v) for k, v in a.items())
    return fraction([named(get(o, "weighted"), *a["weighted"]), named(get(o, "lowest"), *a["lowest"])])


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
