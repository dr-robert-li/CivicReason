"""delay: a standoff in which every round of holding out costs all sides, and someone may have to give way.

The sides move in rotation; the side to move concedes or holds. Conceding has a price that can change at a
stated round, holding costs everyone (more each round, at depth), and at the deadline there is a breakdown.
First answer: who concedes, in which round, and what every side ends with. Second answer: the same after one
stated change (the deadline, a side's cost of delay, or what breakdown means for a side), which usually moves
the outcome. Solver: one backward pass over the rounds on what is still to come. Checker: the tree of rounds
walked forward, carrying what each side has already paid.
"""
import json
import sys

from civicreason.common import fraction, get, obj, same, same_name, same_num
from civicreason.dilemmas import engine

NAME = "delay"
# One row per level. size: sides. depth: rounds to the deadline, whether delay costs rise from round to round,
# and how many sides have a price of conceding that changes at some round.
LEVELS = {
    1: dict(n=2, rounds=3, rise=False, late=0),
    2: dict(n=2, rounds=5, rise=False, late=1),
    3: dict(n=3, rounds=6, rise=True, late=1),
    4: dict(n=4, rounds=12, rise=True, late=3),
    5: dict(n=6, rounds=24, rise=True, late=5),
    6: dict(n=9, rounds=90, rise=True, late=8),
    7: dict(n=12, rounds=360, rise=True, late=11),
    # from level 8 the second question is a search: the cheapest set of priced measures that meets the least that every side says it must end with
    8: dict(n=5, rounds=20, rise=True, late=3, menu=18),
    9: dict(n=6, rounds=30, rise=True, late=4, menu=24),
    10: dict(n=8, rounds=48, rise=True, late=6, menu=32),
}


def draw(rng, level, arch):
    row = LEVELS[level]
    n, T = row["n"], row["rounds"]
    w = engine.frame(rng, arch, n, 1)
    # in a long standoff what is at stake is that many times larger, or the delay costs would settle everything in the first turn;
    # past level 5 it grows with the square of the rounds, as the delay costs of a whole standoff do, so that late rounds still matter
    big = 1 + T // 8 if T <= 24 else T * T // 140
    w.update(rounds=T, concede=[big * rng.randint(4, 14) for _ in range(n)], late=[None] * n, gain=[[big * rng.randint(1, 10) for _ in range(n)] for _ in range(n)],
             delay=[rng.randint(1, 3) for _ in range(n)], rise=[rng.randint(0, 1) if row["rise"] else 0 for _ in range(n)],
             default=[big * rng.randint(-16, 4) for _ in range(n)], change=None)
    for i in rng.sample(range(n), row["late"]):  # a side for which giving way becomes cheap once some round is reached
        w["concede"][i] += big * rng.randint(4, 8)
        w["late"][i] = [rng.randint(n + 1, T), big * rng.randint(1, 4)]
    i = rng.randrange(n)
    w["change"] = rng.choice([{"kind": "deadline", "to": T + rng.choice([-2, -1, 1, 2])}, {"kind": "delay", "side": i, "to": rng.choice([x for x in range(0, 6) if x != w["delay"][i]])},
                              {"kind": "default", "side": i, "to": w["default"][i] + big * rng.choice([-8, -5, 5, 8])}])
    first, second = solve(w)
    lot = arch["lot"]  # fixed per scenario: nobody concedes, a concession only after every side has held once, or one in the first turn
    want = "nobody" if lot < 0.06 and not row["rise"] else "late" if lot > 0.6 and row["late"] else "early"
    kind = "nobody" if first[0] is None else "late" if first[1] > n else "early"
    if kind != want or "menu" not in row and ((first[:2] == second[:2] and rng.random() < 0.85) or (second[0] is None and rng.random() < 0.9)):
        return None  # "nobody concedes" is what answering with nothing says: it is the answer in few scenarios, before the change or after it
    if "menu" in row:
        some = [big, 2 * big, -big, -2 * big]
        spots = [([("delay", i)], [1, 2]) for i in range(n)] + [([("default", i)], some) for i in range(n)] + [([("concede", i)], some) for i in range(n)]
        w["menu"] = engine.menu(rng, row["menu"], spots + [([("gain", j, i) for j in range(n) if j != i], some) for i in range(n)])
        w["goal"] = engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen))
        if not w["goal"]:
            return None
    return w


def _after(w):
    """The scenario with its stated change made."""
    c = w["change"]
    if c["kind"] == "deadline":
        return dict(w, rounds=c["to"])
    key = c["kind"]
    return dict(w, **{key: [c["to"] if i == c["side"] else x for i, x in enumerate(w[key])]})


def _s_play(w):
    n = len(w["actors"])
    ahead, who, when = list(w["default"]), None, 0  # what each side still has coming if the round after this one is reached
    for t in range(w["rounds"], 0, -1):
        m = (t - 1) % n
        price = w["late"][m][1] if w["late"][m] and t >= w["late"][m][0] else w["concede"][m]
        hold = [v - d - e * (t - 1) for v, d, e in zip(ahead, w["delay"], w["rise"])]
        if -price > hold[m]:
            ahead, who, when = [-price if i == m else g for i, g in enumerate(w["gain"][m])], m, t
        else:
            ahead = hold
    return [who, when, ahead]


def _s_ends(w, chosen):
    """What each side ends with when the chosen measures are taken."""
    return _s_play(engine.amended(w, chosen))[2]


def solve(w):
    if "menu" not in w:
        return [_s_play(w), _s_play(_after(w))]
    found = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
    return found and [_s_play(w), found]


def _c_play(w, t, paid):
    """[who concedes, in which round, what each side ends with], from round t on with `paid` already spent on delay."""
    n = len(paid)
    if t > w["rounds"]:
        return [None, 0, [d - p for d, p in zip(w["default"], paid)]]
    m = (t - 1) % n
    price = w["concede"][m]
    if w["late"][m] is not None and w["late"][m][0] <= t:
        price = w["late"][m][1]
    give = [(-price if i == m else w["gain"][m][i]) - paid[i] for i in range(n)]
    held = _c_play(w, t + 1, [p + w["delay"][i] + w["rise"][i] * (t - 1) for i, p in enumerate(paid)])
    return [m, t, give] if give[m] > held[2][m] else held


def _c_ends(w, chosen):
    return _c_play(engine.amended(w, chosen), 1, [0] * len(w["actors"]))[2]


def check(w):
    start = [0] * len(w["actors"])
    if "menu" not in w:
        return [_c_play(w, 1, start), _c_play(_after(w), 1, start)]
    found = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
    return found and [_c_play(w, 1, start), found]


def render(w):
    names, n = [a["name"] for a in w["actors"]], len(w["actors"])
    per = lambda values: ", ".join(f"{x} {v}" for x, v in zip(names, values))
    lines = engine.intro(w, positions=False, notes=[f"A breakdown of the standoff would bring it {'a gain' if d > 0 else 'a loss' if d < 0 else 'neither a gain nor a loss'}." for d in w["default"]])
    lines += ["", f"The sides are in a standoff over {w['levers'][0]} ({w['gloss'][0]}). It runs for at most {w['rounds']} rounds. The sides take turns to move, in the order "
              + ", ".join(names) + ", and then round again: " + "; ".join(f"{x} moves in round" + ("s " if len(r) > 1 else " ") + ", ".join(map(str, r))
                                                                         for x, r in ((names[i], range(i + 1, w["rounds"] + 1, n)) for i in range(n)) if r) + ".",
              "", "In its round, the side to move either concedes or holds.",
              "Conceding ends the standoff at once. The side that concedes bears its price of conceding, and every other side receives a gain:"]
    for i, x in enumerate(names):
        late = f" ({w['late'][i][1]} if it concedes in round {w['late'][i][0]} or later)" if w["late"][i] else ""
        lines.append(f"- If {x} concedes: {x} bears {w['concede'][i]}{late}; " + ", ".join(f"{y} gains {w['gain'][i][j]}" for j, y in enumerate(names) if j != i) + ".")
    lines.append(f"Holding means the round is lost, and every side pays its cost of delay for that round. In round 1 these are: {per(w['delay'])}.")
    if any(w["rise"]):
        lines.append(f"Each later round costs a side more than the round before it, by: {per(w['rise'])}.")
    lines += [f"If the side to move in round {w['rounds']} holds as well, the standoff breaks down, and on top of the delay costs paid the sides get: {per(w['default'])}.",
              "", "What a side ends with is what it gains or gets, minus what it bears, minus all the delay costs it has paid. Each side concedes in its round only "
              "if that leaves it strictly better off in the end than holding would, knowing that every side will decide in the same way in every later round."]
    return "\n".join(lines)


def _final(w, play):
    names = [a["name"] for a in w["actors"]]
    return {"concedes": "nobody" if play[0] is None else names[play[0]], "round": play[1], "ends_with": dict(zip(names, play[2]))}


def questions(w, ans):
    names, c, n = [a["name"] for a in w["actors"]], w["change"], len(w["actors"])
    form = ('FINAL: {"concedes": "<side, or nobody>", "round": <round of the concession, or 0>, "ends_with": {'
            + ", ".join(f'"{x}": <integer>' for x in names) + "}}")
    q1 = f"Question. Who concedes, in which round, and what does each side end with?\nEnd with a last line in exactly this form: {form}"
    if c["kind"] == "deadline":
        change = f"the standoff runs for at most {c['to']} rounds instead of {w['rounds']}, with the turns continuing in the same order and breakdown after round {c['to']}"
    elif c["kind"] == "delay":
        change = f"the cost of delay to {names[c['side']]} in round 1 is {c['to']} instead of {w['delay'][c['side']]}"
    else:
        change = f"breakdown leaves {names[c['side']]} with {c['to']} instead of {w['default'][c['side']]}"
    q2 = (f"Question. Suppose that {change}, and everything else is as stated. Who concedes then, in which round, and what does each side end with?\n"
          f"End with a last line in exactly this form: {form}")
    if "menu" in w:
        say = {"delay": ("charges {0} a further {1} for every round lost", ""), "default": ("guarantees {0} a further {1} if the standoff breaks down", "takes {1} from {0} if the standoff breaks down"),
               "concede": ("adds {1} to the price {0} bears if it concedes{2}", "covers {1} of the price {0} bears if it concedes{2}"),
               "gain": ("pays {0} a further {1} if another side concedes", "takes {1} from what {0} gains if another side concedes")}
        part = lambda kind, i, by: say[kind][by < 0].format(names[i], abs(by), f" before round {w['late'][i][0]}" if w["late"][i] else "")
        tell = lambda m: "The mediator " + " and ".join(part(kind, i, by) for kind, *_, i, by in m["moves"] if kind != "gain" or _ == [(i + 1) % n])
        lines = ", ".join(f"{x} {v}" for x, v in zip(names, w["goal"]))
        return [{"q": q1, "answer": _final(w, ans[0]), "final": json.dumps(_final(w, ans[0])), "names": names + ["nobody"]},
                engine.search_question(dict(w, found=ans[1]), "A mediator is asked to find terms that every side can live with, and can change the terms before round 1 with the offers and penalties below.", tell,
                                       f"Each side has told the mediator the least it must end with: {lines}. Which of the offers and penalties should the mediator take so that every side ends with "
                                       "at least that, at the lowest total cost to the mediator?")]
    return [{"q": q, "answer": a, "final": json.dumps(a), "names": names + ["nobody"]} for q, a in ((q1, _final(w, ans[0])), (q2, _final(w, ans[1])))]


def score(question, final):
    """Fraction of three parts right: who concedes, the round, and what every side ends with (all of them). Who
    and the round count only together: each alone is one of a few names or a small number."""
    o, a = obj(final), question["answer"]
    if "measures" in a:
        return engine.search_score(question, final)
    met = same_name(get(o, "concedes"), a["concedes"]) and same_num(get(o, "round"), a["round"])
    return fraction([met, met, same(get(o, "ends_with"), a["ends_with"])])


def baseline(q, kind, rng):
    return {"concedes": "nobody", "round": 0, "ends_with": {k: 0 for k in q["answer"]["ends_with"]}} if kind == "do_nothing" and "ends_with" in q["answer"] else None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
