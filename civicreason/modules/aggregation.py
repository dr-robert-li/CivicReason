"""aggregation: counts and largest coalitions over N stakeholders' commitments on a set of measures.

Solver: indexed counts and a pruned depth-first search over platforms. Checker: plain loops and enumeration of
every platform.
"""
import itertools
import json
from collections import Counter

from civicreason.common import build, fraction, get, listing, measures, obj, people, same_num, words

# One row per level; a new level is a new row. size: n stakeholders. depth: measures (the number of platforms
# doubles with each), stances per stakeholder, conditions per stakeholder, requirements per condition.
# Size stops growing at 60: above that, levels get harder through interacting conditions, not through more rows.
LEVELS = {
    1: dict(n=8, measures=3, stances=2, conds=0, needs=1),
    2: dict(n=20, measures=4, stances=3, conds=1, needs=1),
    3: dict(n=60, measures=5, stances=3, conds=1, needs=1),
    4: dict(n=60, measures=7, stances=4, conds=2, needs=2),
    5: dict(n=60, measures=10, stances=4, conds=3, needs=2),
}
_GUILDS = ["weavers", "millers", "ferrymen", "masons", "scribes", "tanners", "coopers", "shepherds", "glassblowers", "carters", "potters", "salters"]
_SUP = ["supports", "backs", "is in favour of", "wants"]
_OPP = ["opposes", "objects to", "is against", "will not have"]
_COND = ["accepts {a} only if {needs}", "can live with {a} provided {needs}", "will tolerate {a} on condition that {needs}"]
_BODY = ["Moot", "Commons", "Diet", "Convocation", "Folk-Council"]


def _draw(rng, level):
    row = LEVELS[level]
    k = row["measures"]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "body": rng.choice(_BODY), "measures": measures(rng, k),
            "districts": words(rng, 3 if row["n"] < 30 else 5), "guilds": rng.sample(_GUILDS, 4),
            "words": {"sup": rng.choice(_SUP), "opp": rng.choice(_OPP), "cond": rng.choice(_COND)}, "people": []}
    for name in people(rng, row["n"]):
        order = rng.sample(range(k), k)
        p = {"name": name, "district": rng.randrange(len(data["districts"])), "guild": rng.randrange(4), "for": [], "against": [], "conds": []}
        for _ in range(rng.randint(1, row["stances"])):
            p["for" if rng.random() < 0.6 else "against"].append(order.pop())
        for _ in range(rng.randint(0, row["conds"])):
            if not order:
                break
            a = order.pop()
            need = [[m, m in p["for"] or (m not in p["against"] and rng.random() < 0.7)]
                    for m in rng.sample([m for m in range(k) if m != a], rng.randint(1, row["needs"]))]
            p["conds"].append({"if": a, "need": sorted(need)})
        p["for"].sort()
        p["against"].sort()
        data["people"].append(p)
    m1, m2 = rng.sample(range(k), 2)
    must, mustnot = rng.sample(range(k), 2)
    anchor = rng.choice([p for p in data["people"] if p["for"]] or data["people"])
    extra = {rng.randrange(k)} if rng.random() < 0.5 else set()
    data["ask"] = {"district": rng.randrange(len(data["districts"])), "m1": m1, "m2": m2, "must": must, "mustnot": mustnot,
                   "platform": sorted(set(anchor["for"]) | extra)}
    return data


def _still_in(p, i, chosen):
    """After deciding measure i (chosen[i] is True for adopt), can p still endorse?"""
    if (i in p["for"] and not chosen[i]) or (i in p["against"] and chosen[i]):
        return False
    for c in p["conds"]:
        if max([c["if"]] + [m for m, _ in c["need"]]) == i and chosen[c["if"]] and any(chosen[m] != want for m, want in c["need"]):
            return False
    return True


def solve(data):
    ps, k, ask = data["people"], len(data["measures"]), data["ask"]
    index = Counter()
    for p in ps:
        for m in p["for"]:
            index["district", p["district"], m] += 1
            for x in p["against"]:
                index["pair", m, x] += 1
    plat = set(ask["platform"])
    c = sum(set(p["for"]) <= plat and not plat & set(p["against"])
            and all(c["if"] not in plat or all((m in plat) == want for m, want in c["need"]) for c in p["conds"]) for p in ps)

    def largest(fixed):
        best = 0

        def go(i, alive, chosen):
            nonlocal best
            if len(alive) <= best:
                return
            if i == k:
                best = len(alive)
                return
            for adopt in ([fixed[i]] if i in fixed else [True, False]):
                chosen.append(adopt)
                go(i + 1, [p for p in alive if _still_in(p, i, chosen)], chosen)
                chosen.pop()

        go(0, ps, [])
        return best

    return [[index["district", ask["district"], ask["m1"]], index["pair", ask["m1"], ask["m2"]], c],
            [largest({}), largest({ask["must"]: True, ask["mustnot"]: False})]]


def _endorses(p, platform):
    for m in p["for"]:
        if not platform[m]:
            return False
    for m in p["against"]:
        if platform[m]:
            return False
    for c in p["conds"]:
        if platform[c["if"]]:
            for m, want in c["need"]:
                if platform[m] != want:
                    return False
    return True


def check(data):
    ps, k, ask = data["people"], len(data["measures"]), data["ask"]
    a = b = 0
    for p in ps:
        if ask["m1"] in p["for"]:
            a += p["district"] == ask["district"]
            b += ask["m2"] in p["against"]
    c = sum(_endorses(p, [m in ask["platform"] for m in range(k)]) for p in ps)
    size = {pl: sum(_endorses(p, pl) for p in ps) for pl in itertools.product([True, False], repeat=k)}
    return [[a, b, c], [max(size.values()), max(n for pl, n in size.items() if pl[ask["must"]] and not pl[ask["mustnot"]])]]


def render(data):
    w, ms = data["words"], data["measures"]
    has_conds = any(p["conds"] for p in data["people"])
    rules = ("A platform adopts some of the measures and rejects all the others. A stakeholder endorses a platform when it adopts "
             f"every measure the stakeholder {w['sup']} and rejects every measure the stakeholder {w['opp']}")
    if has_conds:
        rules += (", and breaks none of the stakeholder's conditions. A condition on a measure X is broken only by a platform that adopts X "
                  "while something the condition requires does not hold; a condition is not support for X")
    rules += ". Measures a stakeholder does not mention do not affect that stakeholder."
    lines = [f"The {data['body']} of {data['polity']} is weighing {len(ms)} measures: {listing(ms)}.", "", rules, "",
             f"Commitments of the {len(data['people'])} stakeholders (name, district, guild):"]
    for i, p in enumerate(data["people"], 1):
        parts = [f"{w[key]} {listing(ms[m] for m in p[side])}" for key, side in (("sup", "for"), ("opp", "against")) if p[side]]
        for c in p["conds"]:
            needs = listing(f"{ms[m]} is {'adopted' if want else 'rejected'}" for m, want in c["need"])
            parts.append(w["cond"].format(a=ms[c["if"]], needs=needs))
        lines.append(f"{i}. {p['name']} ({data['districts'][p['district']]}, {data['guilds'][p['guild']]}): " + "; ".join(parts) + ".")
    return "\n".join(lines)


def _questions(data, answer):
    w, ms, ask = data["words"], data["measures"], data["ask"]
    platform = f"adopts exactly {listing(ms[m] for m in ask['platform'])} and rejects every other measure" if ask["platform"] else "rejects every measure"
    q1 = (f"Question. (a) For how many stakeholders from the {data['districts'][ask['district']]} district does the record say that the stakeholder {w['sup']} {ms[ask['m1']]}? "
          f"(b) For how many stakeholders in all does the record say that the stakeholder {w['sup']} {ms[ask['m1']]} and {w['opp']} {ms[ask['m2']]}? "
          f"(c) How many stakeholders endorse the platform that {platform}?\n"
          "For (a) and (b) count only positions stated outright.\n"
          'End with a last line in exactly this form: FINAL: {"a": <integer>, "b": <integer>, "c": <integer>}')
    q2 = ("Question. (a) What is the largest number of stakeholders who endorse one and the same platform, over all possible platforms? "
          f"(b) What is that largest number if the platform must adopt {ms[ask['must']]} and must reject {ms[ask['mustnot']]}?\n"
          'End with a last line in exactly this form: FINAL: {"a": <integer>, "b": <integer>}')
    return [{"q": q, "answer": a, "final": json.dumps(dict(zip("abc", a)))} for q, a in ((q1, answer[0]), (q2, answer[1]))]


def make(seed, level):
    data, answer, rejected = build("aggregation", seed, level, _draw, solve, check)
    return {"text": render(data), "questions": _questions(data, answer), "rejected": rejected, "data": data}


def score(question, final):
    """Fraction of the sub-answers that are exactly right."""
    o = obj(final)
    return fraction(same_num(get(o, k), v) for k, v in zip("abc", question["answer"]))
