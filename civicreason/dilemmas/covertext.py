"""The covering search of the question type `search` as the model reads it and as it is scored.

An instance is {"cost": [...], "moves": [[[figure, amount], [figure, amount]], ...], "need": [...]}, counted from
0; one figure belongs to one party. Here: the menu table, the question, the score (exactly the cheapest set, or
nothing), the class of a complete answer for the report, and three baselines. No solver and no generator: the
cheapest set and its cost are passed in.

The words agree with the numbers because every number printed is read straight from the instance, in the order
given; the test parses the printed text back into the instance.
"""
import json

from civicreason.common import get, num, obj

LEAD = "The measures below are on offer."
FORM = 'FINAL: {"measures": [<number>, ...], "cost": <total cost of those measures>}'


def gained(inst, chosen):
    """What each figure gains from the chosen measures."""
    out = [0] * len(inst["need"])
    for i in chosen:
        for f, by in inst["moves"][i]:
            out[f] += by
    return out


def table(inst, names):
    """The menu as a Markdown table, rows in the order given and numbered from 1: | Measure | Cost | Adds |.

    One "Adds" column that names both parties in the row ("14 to Tuhol, 9 to Pikrirk"), not a column per party: each
    amount stands next to its party's name, where a column per party is read by position under a header up to 48 rows
    away and is mostly zeros with eight parties. The price: a party's total is no longer the sum of a column."""
    rows = [f"| {i} | {c} | " + ", ".join(f"{by} to {names[f]}" for f, by in moves) + " |" for i, (c, moves) in enumerate(zip(inst["cost"], inst["moves"]), 1)]
    return "\n".join(["| Measure | Cost | Adds |", "|---|---|---|"] + rows)


def shown(inst, names, lead=None):
    """All that comes before the question: the lead sentence, the table, how it is read, and what each party needs."""
    return "\n".join([lead or LEAD, "", table(inst, names), "",
                      "Each measure has a cost and adds the amounts shown to the two parties it names. Any of the measures may be taken and the others left. "
                      "What the measures taken add to a party adds up, and so do their costs.", "", "What each party needs:"]
                     + [f"- {x} needs a further {v}." for x, v in zip(names, inst["need"])])


def question(inst, names, lead, best, cost):
    """The search question, in the shape of every Dilemmas question. `lead` is the question type's own sentence
    (None: a neutral one), `best` the cheapest set (indices from 0) and `cost` its total cost. The instance and the
    party names travel with it, so that an answer can be scored and classified from the question alone."""
    assert cost == sum(inst["cost"][i] for i in best) and all(g >= v for g, v in zip(gained(inst, best), inst["need"])), "the set passed in as cheapest does not meet the needs at that cost"
    answer = {"measures": sorted(i + 1 for i in best), "cost": cost}
    text = (shown(inst, names, lead) + "\n\nQuestion. Which measures should be taken so that every party gains at least what it needs, at the lowest total cost? "
            "Exactly one set of measures does so at the lowest total cost. Give the numbers of its measures and their total cost.\n"
            f"End with a last line in exactly this form: {FORM}")
    return {"q": text, "answer": answer, "final": json.dumps(answer), "names": [], "inst": inst, "parties": list(names)}


def number(x):
    """A stated number, as an int where it is whole; None for text, nothing, true or false, and anything not finite."""
    x = num(x)
    return None if x is None or x != x or abs(x) == float("inf") else int(x) if x % 1 == 0 else x


def _read(question, final):
    """-> (the stated set as sorted indices from 0, how many entries the stated list had, the stated cost). The set
    is None when there is no list of measures or an entry is not a number on the menu; a measure listed twice is
    taken once."""
    o = obj(final)
    got, stated = get(o, "measures"), number(get(o, "cost"))
    if not isinstance(got, list):
        return None, None, stated
    ids = [number(x) for x in got]
    if not all(isinstance(x, int) and 1 <= x <= len(question["inst"]["cost"]) for x in ids):
        return None, len(got), stated
    return sorted({x - 1 for x in ids}), len(got), stated


def score(question, final):
    """1 for exactly the cheapest set, in any order and whatever cost is stated with it; 0 for anything else."""
    return float(_read(question, final)[0] == [i - 1 for i in question["answer"]["measures"]])


def outcome(question, final):
    """The class of a complete answer, for the report; it never changes a score. `optimal`: the cheapest set.
    `dearer`: a set that meets every need at a higher cost (`gap` in cost units, `gap_share` of the cheapest cost).
    `infeasible`: a set that leaves a need unmet (`short`: what each such party still lacks; `short_total`); an
    empty list is one. `unusable`: no list of measures that can be read, or an entry that is not a number on the
    menu; a missing or broken last line is one. Also `size` of the stated set (`duplicates`: entries that repeat
    a measure, which count once), `cost_stated`, `cost_true` (the cost of the stated set, recomputed) and
    `cost_consistent` (do the two agree; None when no cost is stated). Replies cut short or timed out are told
    apart by the runner, not here."""
    inst = question["inst"]
    chosen, listed, stated = _read(question, final)
    out = {"class": "unusable", "size": None, "duplicates": None, "cost_stated": stated, "cost_true": None, "cost_consistent": None,
           "gap": None, "gap_share": None, "short": None, "short_total": None}
    if chosen is None:
        return out
    true, best = sum(inst["cost"][i] for i in chosen), question["answer"]["cost"]
    short = {x: v - g for x, v, g in zip(question["parties"], inst["need"], gained(inst, chosen)) if g < v}
    out.update(size=len(chosen), duplicates=listed - len(chosen), cost_true=true, cost_consistent=None if stated is None else stated == true)
    if short:
        out.update({"class": "infeasible", "short": short, "short_total": sum(short.values())})
    else:
        out.update({"class": "optimal" if score(question, final) else "dearer", "gap": true - best, "gap_share": round((true - best) / best, 4)})
    return out


def baseline(question, kind, rng):
    """The answer of a baseline that does no search, as the object of the last line. `do_nothing` takes no measure.
    `random` takes measures in a random order until every need is met. `greedy` takes, one at a time, the measure
    with the lowest cost per unit of what it adds towards needs still unmet (the lower number when two are equal),
    and stops when every need is met. None for any other kind."""
    if kind not in ("do_nothing", "random", "greedy"):
        return None
    inst = question["inst"]
    lack, chosen, rest = list(inst["need"]), [], list(range(len(inst["cost"])))
    if kind == "random":
        rng.shuffle(rest)
    useful = lambda i: sum(min(by, max(lack[f], 0)) for f, by in inst["moves"][i])
    while kind != "do_nothing" and rest and max(lack) > 0:
        i = rest[0] if kind == "random" else min((i for i in rest if useful(i)), key=lambda i: (inst["cost"][i] / useful(i), i))
        rest.remove(i)
        chosen.append(i)
        for f, by in inst["moves"][i]:
            lack[f] -= by
    return {"measures": sorted(i + 1 for i in chosen), "cost": sum(inst["cost"][i] for i in chosen)}
