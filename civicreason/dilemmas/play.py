"""play: what happens when every party chooses for itself, and what would make cooperation hold.

Each party decides its own contribution. What comes back depends on the sum of contributions, the lowest one, the
highest one, or on the sum passing a threshold, so the same story has different answers under different rules.
The first answer is the full set of self-enforcing outcomes. The second names the cooperative outcome and the
smallest fine and smallest bond that make it self-enforcing; both are verified by recomputing. Solver: what a
party's own choice brings it given the others' total, lowest and highest contribution, its best reply to each such
case, and deviation gains in closed form. Checker: the table of every outcome's payoffs, every outcome against
every one-party change, and instruments tried at rising strength with the payoffs added up term by term.
"""
import copy
import functools
import itertools
import json
import sys

from civicreason.common import fraction, get, num, obj, same
from civicreason.dilemmas import engine

NAME = "play"
# One row per level. size: n parties, each choosing 0..top. depth: the parts of the return that are in play and
# the number of one-way spills from one party's contribution to another party, and of pairs: what one party gets or
# loses for every unit that it and a named other both put in, which makes its best choice depend on who puts in what.
LEVELS = {
    1: dict(n=2, top=3, parts=["sum", "threshold"], spill=0),
    2: dict(n=3, top=2, parts=["sum", "threshold"], spill=0),
    3: dict(n=3, top=2, parts=["sum", "weakest"], spill=1),
    4: dict(n=5, top=2, parts=["sum", "weakest", "best", "threshold"], spill=3),
    5: dict(n=6, top=3, parts=["sum", "weakest", "best", "threshold"], spill=5),
    6: dict(n=7, top=3, parts=["sum", "weakest", "best", "threshold"], spill=8, pair=4),
    7: dict(n=8, top=3, parts=["sum", "weakest", "best", "threshold"], spill=12, pair=8),
    # from level 8 the first question is a search: the cheapest set of priced changes to costs and returns under which every
    # party keeps to full contribution by all, each within what it is ready to forgo
    8: dict(n=6, top=3, parts=["sum", "weakest", "best", "threshold"], spill=5, menu=18),
    9: dict(n=7, top=3, parts=["sum", "weakest", "best", "threshold"], spill=8, pair=4, menu=24),
    10: dict(n=8, top=3, parts=["sum", "weakest", "best", "threshold"], spill=10, pair=6, menu=32),
}
_PARTS = {"sum": "For every unit put in by anyone, itself included, each party gets its per-unit return",
          "weakest": "The lowest contribution among the parties, counted once, is worth to each party its floor return per unit",
          "best": "The highest contribution among the parties, counted once, is worth to each party its peak return per unit",
          "threshold": "If the contributions add up to {need} or more, each party also gets its bonus"}


def draw(rng, level, arch):
    row = LEVELS[level]
    n = row["n"]
    w = engine.frame(rng, arch, n, 1)
    w.update(top=row["top"], unit_cost=[rng.randint(2, 4 + 2 * n) for _ in range(n)], need=rng.randint(n, n * row["top"] - 1),
             parts={p: [rng.randint(0, 8 if p == "threshold" else 4) for _ in range(n)] for p in row["parts"]},
             spill=[rng.sample(range(n), 2) + [rng.choice([-2, -1, 1, 2])] for _ in range(row["spill"])],
             pair=[rng.sample(range(n), 2) + [rng.choice([-9, -7, -5, 3, 5])] for _ in range(row.get("pair", 0))])
    s = solve(w)
    zero = [0] * n
    if s is None or len(s["stable"]) > 6 or s["coop"] in s["stable"]:
        return None
    if zero in s["stable"] and rng.random() < (0.95 if len(s["stable"]) == 1 else 0.9):
        return None  # "nobody puts anything in" may be an answer, but not the usual one
    if "menu" in row:  # a change moves one party's unit cost or one of its returns; each priced item is two of them
        spots = [([("unit_cost", a)], [-3, -2, -1, 1, 2]) for a in range(n)] + [([("parts", p, a)], [-2, -1, 1, 2]) for p in row["parts"] for a in range(n)]
        w["menu"] = engine.menu(rng, row["menu"], spots)
        w["goal"] = engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen))
        if not w["goal"]:
            return None
    return w


def _g(w, prof):
    """What each part of the return is worth per unit of its own return figure."""
    return {"sum": sum(prof), "weakest": min(prof), "best": max(prof), "threshold": int(sum(prof) >= w["need"])}


def _pay(w, prof):
    g = _g(w, prof)
    out = [sum(g[p] * r[a] for p, r in w["parts"].items()) - w["unit_cost"][a] * c for a, c in enumerate(prof)]
    for j, a, d in w["spill"]:
        out[a] += d * prof[j]
    for a, j, d in w["pair"]:
        out[a] += d * min(prof[a], prof[j])
    return out


def _s_ends(w, chosen):
    """For each party, what full contribution by all brings it less the most that any smaller contribution of its own would, with the chosen changes made."""
    w, n, top = engine.amended(w, chosen), len(w["actors"]), w["top"]
    per, low, high, bonus = (w["parts"].get(p, [0] * n) for p in ("sum", "weakest", "best", "threshold"))
    ends = []
    for a in range(n):
        got = []
        for c in range(top + 1):  # the others all at the top
            total = (n - 1) * top + c
            got.append(per[a] * total + low[a] * c + high[a] * top + bonus[a] * (total >= w["need"]) - w["unit_cost"][a] * c
                       + sum(d * top for j, to, d in w["spill"] if to == a and j != a) + sum(d * c for j, to, d in w["spill"] if to == a and j == a)
                       + sum(d * c for mine, _, d in w["pair"] if mine == a))
        ends.append(got[top] - max(got[:top]))
    return ends


def _c_ends(w, chosen):
    then = copy.deepcopy({k: w[k] for k in ("unit_cost", "parts", "spill", "pair", "need")})
    for i in chosen:
        for *at, a, by in w["menu"][i]["moves"]:
            (then["unit_cost"] if at == ["unit_cost"] else then["parts"][at[1]])[a] += by
    full = [w["top"]] * len(w["actors"])
    return [_c_pay(then, full, a) - max(_c_pay(then, full[:a] + [c] + full[a + 1:], a) for c in range(w["top"])) for a in range(len(full))]


def solve(w):
    out = _solve(w)
    if out and "menu" in w:
        out["found"] = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
    return out if out is None or out.get("found", 1) else None


def _solve(w):
    n, moves, need, cost = len(w["actors"]), range(w["top"] + 1), w["need"], w["unit_cost"]
    per, low, high, bonus = (w["parts"].get(p, [0] * n) for p in ("sum", "weakest", "best", "threshold"))

    @functools.lru_cache(maxsize=None)
    def own(a, c, s, lo, hi):
        """What its own contribution c brings party a when the others put in s in all, the least of them lo and the most hi."""
        return per[a] * (s + c) + low[a] * min(lo, c) + high[a] * max(hi, c) + bonus[a] * (s + c >= need) - cost[a] * c

    @functools.lru_cache(maxsize=None)
    def reply(a, s, lo, hi):
        return max(own(a, c, s, lo, hi) for c in moves)

    def others(p, a):
        """The total, the lowest and the highest contribution of the parties other than a."""
        rest = sorted(p[:a] + p[a + 1:])
        return sum(rest), rest[0], rest[-1]

    mates = [[(j, d) for i, j, d in w["pair"] if i == a] for a in range(n)]

    def gets(p, a, c):
        """What contribution c brings party a when the others do as in p, apart from what the others' units spill onto it."""
        return own(a, c, *others(p, a)) + sum(d * min(c, p[j]) for j, d in mates[a])

    def settled(p, a):
        rest = others(p, a)
        if not mates[a]:
            return own(a, p[a], *rest) == reply(a, *rest)
        worth = [own(a, c, *rest) + sum(d * min(c, p[j]) for j, d in mates[a]) for c in moves]
        return worth[p[a]] == max(worth)

    weight = [sum(per) - cost[j] + sum(d for i, _, d in w["spill"] if i == j) for j in range(n)]  # what a unit from party j adds to the sum of payoffs through the total

    def total(p):
        return (sum(x * c for x, c in zip(weight, p)) + sum(low) * min(p) + sum(high) * max(p) + sum(bonus) * (sum(p) >= need)
                + sum(d * min(p[i], p[j]) for i, j, d in w["pair"]))

    profiles = list(itertools.product(moves, repeat=n))
    stable = [list(p) for p in profiles if all(settled(p, a) for a in range(n))]
    totals = {p: total(p) for p in profiles}
    best = max(totals.values())
    coop = [p for p in profiles if totals[p] == best]
    if len(coop) > 1 or not stable:
        return None
    coop = coop[0]
    gains = {(a, d): gets(coop, a, d) - gets(coop, a, coop[a]) for a in range(n) for d in moves if d != coop[a]}
    if any(g > 0 and d > coop[a] for (a, d), g in gains.items()):
        return None  # a party would gain by putting in more than its share: no fine on shortfalls reaches that
    short = {k: g for k, g in gains.items() if g > 0}
    return {"stable": stable, "coop": list(coop), "fine": max([-(-g // (coop[a] - d)) for (a, d), g in short.items()], default=0),
            "bond": max(short.values(), default=0), "loss": best - min(totals[tuple(p)] for p in stable)}


def _c_pay(w, prof, a, coop=None, fine=0, bond=0):
    """One party's payoff, added up term by term; with an instrument in force when `coop` is given."""
    total = -w["unit_cost"][a] * prof[a]
    for part, returns in w["parts"].items():
        if part == "sum":
            for c in prof:
                total += c * returns[a]
        elif part == "weakest":
            total += sorted(prof)[0] * returns[a]
        elif part == "best":
            total += sorted(prof)[-1] * returns[a]
        elif sum(prof) >= w["need"]:
            total += returns[a]
    for j, to, d in w["spill"]:
        if to == a:
            total += d * prof[j]
    for mine, other, d in w["pair"]:
        if mine == a:
            total += d * sorted([prof[mine], prof[other]])[0]
    if coop is not None and prof[a] < coop[a]:
        total -= fine * (coop[a] - prof[a]) + bond
    return total


def _c_holds(w, prof, **instrument):
    n = len(prof)
    for a in range(n):
        for d in range(w["top"] + 1):
            other = list(prof)
            other[a] = d
            if _c_pay(w, other, a, **instrument) > _c_pay(w, prof, a, **instrument):
                return False
    return True


def check(w):
    out = _check(w)
    if out and "menu" in w:
        out["found"] = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
    return out if out is None or out.get("found", 1) else None


def _check(w):
    n, moves = len(w["actors"]), range(w["top"] + 1)
    pay = {p: _pay(w, p) for p in itertools.product(moves, repeat=n)}  # every outcome with every party's payoff in it
    stable = [list(p) for p in pay if all(pay[p[:a] + (d,) + p[a + 1:]][a] <= pay[p][a] for a in range(n) for d in moves)]
    highest = max(map(sum, pay.values()))
    coop = [list(p) for p, x in pay.items() if sum(x) == highest]
    if len(coop) > 1 or not stable:
        return None
    coop = coop[0]
    fine = next((x for x in range(200) if _c_holds(w, coop, coop=coop, fine=x)), None)
    bond = next((x for x in range(200) if _c_holds(w, coop, coop=coop, bond=x)), None)
    if fine is None or bond is None:
        return None
    return {"stable": stable, "coop": coop, "fine": fine, "bond": bond, "loss": highest - min(sum(pay[tuple(p)]) for p in stable)}


def render(w):
    names = [a["name"] for a in w["actors"]]
    per = lambda values: ", ".join(f"{n} {v}" for n, v in zip(names, values))
    lines = engine.intro(w, positions=False)
    lines += ["", f"{engine.label(w, 0)}. Each party decides on its own how many units of {w['levers'][0]} to put in: a whole number from 0 to {w['top']}. Every unit a party "
              f"puts in costs that party its unit cost. Unit costs: {per(w['unit_cost'])}.", "", "What the parties get back:"]
    lines += [f"- {_PARTS[p].format(need=w['need'])}: {per(r)}." for p, r in w["parts"].items()]
    for j, a, d in w["spill"]:
        lines.append(f"- For every unit {names[j]} puts in, {names[a]} {'gets a further' if d > 0 else 'loses'} {abs(d)}.")
    for a, j, d in w["pair"]:
        lines.append(f"- For every unit that {names[a]} and {names[j]} both put in (the lower of their two contributions), {names[a]} {'gets a further' if d > 0 else 'loses'} {abs(d)}.")
    lines += ["A party's payoff is what it gets back minus the cost of its own units.", "",
              "An outcome is one contribution for each party. It is self-enforcing if no party could get a strictly higher payoff by changing only its "
              "own contribution. Outcomes are written as the contributions in the order the parties are listed above."]
    return "\n".join(lines)


def questions(w, ans):
    form = "[" + ", ".join("<units>" for _ in w["actors"]) + "]"
    q1 = f"Question. List every self-enforcing outcome.\nEnd with a last line in exactly this form: FINAL: {{\"outcomes\": [{form}, ...]}}"
    q2 = ("Question. The cooperative outcome is the outcome with the highest sum of payoffs. (a) What is it? (b) Suppose any party is fined x for each "
          "unit by which its contribution falls short of its contribution in the cooperative outcome. What is the smallest whole x that makes the "
          "cooperative outcome self-enforcing? (c) Suppose instead each party posts a bond of x, which it loses if its contribution falls short at all. "
          "What is the smallest whole x that makes the cooperative outcome self-enforcing? (d) By how much does the sum of payoffs in the cooperative "
          "outcome exceed the sum of payoffs in the self-enforcing outcome where that sum is lowest (with no fine and no bond)?\n"
          f'End with a last line in exactly this form: FINAL: {{"cooperative": {form}, "fine": <integer>, "bond": <integer>, "loss": <integer>}}')
    a1 = {"outcomes": ans["stable"]}
    a2 = {"cooperative": ans["coop"], "fine": ans["fine"], "bond": ans["bond"], "loss": ans["loss"]}
    if "menu" in w:
        names = [a["name"] for a in w["actors"]]
        label = {"sum": "per-unit return", "weakest": "floor return per unit", "best": "peak return per unit", "threshold": "bonus"}
        part = lambda *at, a, by: f"{'raises' if by > 0 else 'lowers'} the {'unit cost' if at == ('unit_cost',) else label[at[1]]} of {names[a]} by {abs(by)}"
        lines = ", ".join(f"{x} {-v}" for x, v in zip(names, w["goal"]))
        return [engine.search_question(w | ans, f"The parties want an arrangement under which everyone puts in {w['top']} units. Before they decide, costs and returns can be changed by the "
                                       "arrangements below.", lambda m: "It " + " and ".join(part(*move[:-2], a=move[-2], by=move[-1]) for move in m["moves"]),
                                       f"A party keeps to putting in {w['top']} units, the others doing so too, as long as no smaller contribution of its own would leave it better off by more "
                                       f"than the party is ready to forgo. What each is ready to forgo: {lines} (a figure below 0 means that keeping to it must leave the party better off "
                                       "by that much than any smaller contribution would). Which arrangements should be made so that every party keeps to it, at the lowest total cost?"),
                {"q": q2, "answer": a2, "final": json.dumps(a2)}]
    return [{"q": q1, "answer": dict(a1, n=len(w["actors"]), top=w["top"]), "final": json.dumps(a1)}, {"q": q2, "answer": a2, "final": json.dumps(a2)}]


def score(question, final):
    """Outcomes: the share of overlap between the stated set and the true set (both in, over either in); 1 only for
    the exact set. Second question: fraction of its four parts exactly right; the fine, the bond and the loss are
    all measured from the cooperative outcome and count only when that outcome is right."""
    o, a = obj(final), question["answer"]
    if "measures" in a:
        return engine.search_score(question, final)
    if "outcomes" not in a:
        return fraction(same(get(o, k), v) for k, v in a.items()) if same(get(o, "cooperative"), a["cooperative"]) else 0.0
    given = get(o, "outcomes")
    if not isinstance(given, list) or not all(isinstance(p, list) and len(p) == a["n"] and all(num(c) in range(a["top"] + 1) for c in p) for p in given):
        return 0.0
    mine, true = {tuple(int(num(c)) for c in p) for p in given}, {tuple(p) for p in a["outcomes"]}
    return len(mine & true) / len(mine | true) if len(mine) == len(given) else 0.0


def baseline(q, kind, rng):
    a = q["answer"]
    if "outcomes" not in a or kind not in ("do_nothing", "random"):
        return None
    return {"outcomes": [[rng.randint(0, a["top"]) if kind == "random" else 0 for _ in range(a["n"])]]}


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
