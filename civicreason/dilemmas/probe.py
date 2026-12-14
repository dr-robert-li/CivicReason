"""Table-reading probe: can a model look up and add up the menu of a covering search, apart from searching it?

One item shows one menu exactly as a search question shows it (covertext.shown: the same table, party names and
needs) and asks, in one request, for the cost and both effects of five named measures and for the total cost and
the total gained by each party under two listed sets. Seven parts; the score is the share that are right. The
menus follow the cost model of the redesign recipe, but they are not filtered and no cheapest set is known: the
probe needs none.
"""
import json
from collections import Counter

from civicreason.common import get, listing, num, obj, rng_for, same, words
from civicreason.dilemmas import covertext
from civicreason.dilemmas.covertext import gained

NAME = "probe"
# One row per menu size. parties: figures. set: measures in each listed set (the optimum size of that level, lead band).
SHAPES = {24: dict(parties=4, set=10), 36: dict(parties=6, set=14), 48: dict(parties=8, set=18)}
# The recipe's cost model: a measure adds an amount to each of two figures and costs base + rate x both amounts + noise
# (-noise..+noise); the needs are what some `set` of the measures supply, less 0..slack per figure.
COST = dict(amount=(8, 20), base=100, rate=20, noise=10, slack=4)
LOOKUPS, SETS = 5, "AB"
KINDS = ["lookup_wrong_row", "lookup_wrong_party", "lookup_other", "set_wrong_row", "set_wrong_party", "set_arithmetic", "set_other"]


def menu(rng, n, m, size):
    """An instance in the format of the covering search: n measures on m figures, unfiltered."""
    moves = [[[f, rng.randint(*COST["amount"])] for f in rng.sample(range(m), 2)] for _ in range(n)]
    inst = {"cost": [COST["base"] + COST["rate"] * (a + b) + rng.randint(-COST["noise"], COST["noise"]) for (_, a), (_, b) in moves], "moves": moves, "need": [0] * m}
    while min(inst["need"]) < 1:
        inst["need"] = [g - rng.randint(0, COST["slack"]) for g in gained(inst, rng.sample(range(n), size))]
    return inst


def _row(q, i):
    return {"cost": q["inst"]["cost"][i], "adds": {q["parties"][f]: by for f, by in q["inst"]["moves"][i]}}


def _totals(q, chosen):
    return {"cost": sum(q["inst"]["cost"][i] for i in chosen), "gains": dict(zip(q["parties"], gained(q["inst"], chosen)))}


def make(seed, n, size=None):
    """The question of one probe item: a Dilemmas question dict that also carries the menu and what was asked.
    `size` is the number of measures in each listed set (None: the row of SHAPES)."""
    row, rng = SHAPES[n], rng_for(NAME, n, seed)
    size = size or row["set"]
    q = {"parties": words(rng, row["parties"]), "inst": menu(rng, n, row["parties"], size)}
    q.update(names=q["parties"], asked=rng.sample(range(n), LOOKUPS), sets=[sorted(rng.sample(range(n), size)) for _ in SETS])
    q["answer"] = {"measures": {str(i + 1): _row(q, i) for i in q["asked"]}, "sets": {x: _totals(q, s) for x, s in zip(SETS, q["sets"])}}
    form = ('{"measures": {' + ", ".join(f'"{i + 1}": {{"cost": <cost>, "adds": {{"<party>": <amount>, "<party>": <amount>}}}}' for i in q["asked"]) + '}, "sets": {'
            + ", ".join(f'"{x}": {{"cost": <total cost>, "gains": {{' + ", ".join(f'"{p}": <total>' for p in q["parties"]) + "}}" for x in SETS) + "}}")
    q["q"] = (covertext.shown(q["inst"], q["parties"]) + "\n\nQuestion. Nothing is to be chosen here, and the needs play no part: this question only asks you to read the table and add up.\n"
              f"First, for each of measures {listing(str(i + 1) for i in q['asked'])}: give its cost and the amount it adds to each of the two parties it names.\n"
              "Second, for each of the two sets of measures below: give the total cost of its measures and the total that each party gains from them (0 for a party that gains nothing).\n"
              + "".join(f"Set {x}: measures {listing(str(i + 1) for i in s)}.\n" for x, s in zip(SETS, q["sets"]))
              + f"End with a last line in exactly this form: FINAL: {form}")
    q["final"] = json.dumps(q["answer"])
    return q


def _fits(got, key):
    """Is a stated measure or set total the keyed one: the cost, and every party's amount (a party stated with 0 is a party left out)."""
    inner = "adds" if "adds" in key else "gains"
    drop0 = lambda d: {k: v for k, v in d.items() if num(v) != 0} if isinstance(d, dict) else d
    return same(get(got, "cost"), key["cost"]) and same(drop0(get(got, inner)), drop0(key[inner]))


def _moved(got, key):
    """The right cost and the right amounts, under the wrong names."""
    inner = "adds" if "adds" in key else "gains"
    said = get(got, inner)
    amounts = [covertext.number(v) for v in said.values()] if isinstance(said, dict) else [None]
    return same(get(got, "cost"), key["cost"]) and None not in amounts and sorted(v for v in amounts if v) == sorted(v for v in key[inner].values() if v)


def _kinds(q, final):
    """One word per part, the five lookups and then the two sets: `right`, or what kind of error it is.

    wrong_row: the answer is exactly that of another measure; for a set, exactly the totals of the set with one
    measure dropped, added or exchanged. wrong_party: the right cost and amounts, under the wrong names.
    arithmetic (sets only): a full set of totals that fits neither, so adding up or more than one row misread.
    other: the rest, a part left out or not in the form asked for included."""
    o, n, out = obj(final), len(q["inst"]["cost"]), []
    for i in q["asked"]:
        got = get(get(o, "measures"), str(i + 1))
        out.append("right" if _fits(got, _row(q, i)) else "lookup_wrong_row" if any(_fits(got, _row(q, j)) for j in range(n))
                   else "lookup_wrong_party" if _moved(got, _row(q, i)) else "lookup_other")
    for x, s in zip(SETS, q["sets"]):
        got, key = get(get(o, "sets"), x), _totals(q, s)
        near = [[j for j in s if j != a] + [b] * (b is not None) for a in s + [None] for b in [None] + [j for j in range(n) if j not in s]]
        full = None not in [covertext.number(get(got, "cost"))] + [covertext.number(get(get(got, "gains"), p)) for p in q["parties"]]
        out.append("right" if _fits(got, key) else "set_wrong_row" if any(_fits(got, _totals(q, t)) for t in near)
                   else "set_wrong_party" if _moved(got, key) else "set_arithmetic" if full else "set_other")
    return out


def score(question, final):
    """Share of the seven parts right: five measures (cost and both amounts, each to the right party) and two sets
    (total cost and every party's total)."""
    kinds = _kinds(question, final)
    return kinds.count("right") / len(kinds)


def parts(question, final):
    """Sub-scores: measures right out of five, sets right out of two, and the number of wrong parts of each kind."""
    kinds = _kinds(question, final)
    count = Counter(kinds)
    return {"lookups": kinds[:LOOKUPS].count("right"), "sets": kinds[LOOKUPS:].count("right"), **{k: count[k] for k in KINDS}}


def items(seed_list, sizes=(24, 36, 48), set_size=None):
    """The probe's requests in the shape of run.build_items: one per menu, `level` being the menu size.
    set_size: {menu size: measures per listed set}, for sizes that are not to take the row of SHAPES."""
    out = []
    for n in sizes:
        for seed in seed_list:
            q, base = make(seed, n, (set_size or {}).get(n)), f"{NAME}/{n}/{seed}"
            out.append({"id": f"{base}/q0", "pair": None, "tier": NAME, "theme": None, "module": NAME, "level": n, "seed": seed, "scenario": base,
                        "prompt": q["q"], "expected": q["final"], "score": lambda final, q=q: score(q, final),
                        "parts": lambda final, q=q: parts(q, final), "canon": None})
    return out
