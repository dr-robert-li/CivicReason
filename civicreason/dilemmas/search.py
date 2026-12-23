"""search: the cheapest set of priced measures that gives every party what it needs, at ten levels.

One question a scenario and nothing else: a menu of priced measures, each adding stated amounts to two parties, and
what each party needs. Exactly one set of measures meets every need at the lowest total cost. The menu grows from 4
measures for 2 parties to 72 for 12 (cover.PARAMS). The item is drawn and gated in cover.py, solved and checked by two
exact methods in exact.py, and printed and scored in covertext.py; the levels are the rows of cover.PARAMS.
"""
import random

from civicreason import common
from civicreason.dilemmas import cover, covertext, engine, exact

NAME = "search"
LEVELS = cover.PARAMS


def make(seed, level, archetype=None):
    item, rejected = engine._drawn(NAME, level, seed, engine.BAND[level])
    names = common.words(random.Random(f"civicreason/search/{level}/{seed}/parties"), len(item["inst"]["need"]))
    return {"text": "", "questions": [covertext.question(item["inst"], names, None, item["best"], item["cost"])], "rejected": {"disagree": 0, **rejected},
            "data": {"cover": item}, "theme": None, "archetype": None}


def solve(data, method=exact.solve):
    found = method(data["cover"]["inst"])
    return [found["best"], found["cost"], found["ties"]]


def check(data):
    return solve(data, exact.check)


score = covertext.score
baseline = covertext.baseline
