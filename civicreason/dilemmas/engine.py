"""What the 13 scenario types of the Dilemmas tier share besides their world (society.py): the archetypes, the frame and the opening
paragraph of a scenario, the loop that draws, checks and prints it, and the items of `search`.

The narratives (theme, roles of the parties, lever names, the tension, and the phrases of the opening paragraph, of each party's stake
and of what each lever does) are data in archetypes.md; nothing in the code is specific to one archetype. The words never carry an
answer: all that decides one is in the stated figures and rules.
"""
import copy
import functools
import json
import random
import re
from pathlib import Path

from civicreason import common
from civicreason.common import words
from civicreason.dilemmas import cover
from civicreason.modules.evenhanded import canon  # noqa: F401  mirrored pairs are relabelled the same way

QTYPES = ["tradeoff", "knot", "impossible", "principles", "overtime", "robust", "play", "stability", "credibility", "agenda",
          "incentives", "timing", "delay"]
THEMES = ["political_economy", "generations", "environment", "technology", "globalisation", "society", "commons", "health",
          "conflict", "state_capacity", "information", "demography", "rules", "development", "justice"]
_SCALE = {"M": ("municipal", ["town", "free city", "borough", "harbour town"]),
          "S": ("state", ["realm", "commonwealth", "republic", "dominion"]),
          "W": ("world", ["league of states", "concert of blocs", "compact of realms"])}
_SPARE = ["independent review", "transition fund", "sunset review"]
_WANT = ["wants to {}; fears {}", "aims to {}; dreads {}", "hopes to {}; worries about {}"]
_CROWD = ["The matter has been argued over for a long time, and every party knows the others' case by heart.",
          "None of the parties is acting in bad faith, and each of them has been told more than once to give way.",
          "Positions have hardened with each round of argument, and nobody expects the question to settle itself."]
_CLOSE = ["What follows states the case in figures, and the figures alone decide the answers.",
          "The account above sets the scene; every answer below follows from the stated figures and rules and from nothing else.",
          "Whatever the words above may suggest, only the figures and rules stated below count."]


def _table():
    """The archetype rows, each with its story phrases: {"stake", "origin", "hard": variants, "ties": the two clauses, "roles": {role: (wants, fears)},
    "levers": {lever: what it does}}. What stands after " > " in the line of a lever (whom it usually helps and hurts) is not read."""
    rows, blocks, block = [], {}, None
    for line in (Path(__file__).parent / "archetypes.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 8 and cells[0] in THEMES:
            rows.append({"theme": cells[0], "name": cells[1], "scales": cells[2].split(), "roles": [r.strip() for r in cells[3].split(";")],
                         "levers": [x.strip() for x in cells[4].split(";")], "tension": cells[5], "suits": cells[6].split(), "mirror": cells[7] == "yes"})
        elif line.startswith("### "):
            block = blocks.setdefault(line[4:].strip(), {})
        elif line.startswith("- ") and block is not None:
            key, _, text = line[2:].partition(" > ")[0].partition(": ")
            block.update({key: text.strip()} if text else {})
    spare = blocks.get("Spare levers", {})
    for a in rows:
        b = blocks.get(a["name"], {})
        assert len({x.lower() for x in a["levers"] + _SPARE}) == len(a["levers"]) + len(_SPARE), ("a lever is named twice", a["name"])
        a["story"] = {**{k: b.get(k, "").split(" / ") for k in ("stake", "origin", "hard", "ties")},
                      "roles": {r: tuple(x.split(" ", 2)[2] if i == 0 else x.split(" ", 1)[1] for i, x in enumerate(b[r].split("; "))) for r in a["roles"] if r in b},
                      "levers": {x: (b | spare).get(x, "") for x in a["levers"] + _SPARE}}
        assert [set(re.findall(r"{.*?}", t)) for t in a["story"]["ties"]] == [{"{a}", "{b}"}, {"{b}", "{c}"}], ("two ties", a["name"])
    return rows


ARCHETYPES = _table()


def pick(qtype, level, seed, name=None):
    """The archetype of one scenario. Themes rotate over question types, levels and seeds, so any one seed meets
    every theme; within the theme the archetype is drawn from those that list the question type."""
    if name:
        return next(a for a in ARCHETYPES if a["name"] == name)
    start = 4 * QTYPES.index(qtype) + level - 1 + 7 * int(seed)
    for step in range(len(THEMES)):
        fits = [a for a in ARCHETYPES if a["theme"] == THEMES[(start + step) % len(THEMES)] and qtype in a["suits"]]
        if fits:
            return random.Random(f"civicreason/archetype/{qtype}/{level}/{seed}").choice(fits)
    raise ValueError(f"no archetype lists {qtype}")


# ---- the frame ----

def frame(rng, arch, n, k=0):
    """An invented polity for one archetype: n named parties with the archetype's roles, k levers, and the words
    that go with them (opening paragraph, each party's stake, what each lever does)."""
    kind, places = _SCALE[rng.choice(arch["scales"])]
    names = words(rng, n)
    w = {"archetype": arch["name"], "theme": arch["theme"], "scale": kind, "mirror": arch["mirror"], "tension": arch["tension"],
         "polity": words(rng, 1, 3)[0], "place": rng.choice(places), "unit": common.word(rng).lower(),
         "actors": [{"name": names[i], "role": arch["roles"][i % len(arch["roles"])]} for i in range(n)],
         "levers": (arch["levers"] + _SPARE)[:k]}
    # The wording is chosen from a stream of its own, fixed per scenario, so it never moves the numbers drawn from rng.
    story, level = arch["story"], arch.get("level", 3)
    r = random.Random(f"civicreason/story/{arch['name']}/{arch.get('lot')}/{level}")
    take = lambda key, m: r.sample(story[key], min(m, len(story[key])))
    # longer at the higher levels: a second account of how it came about from level 4, a second reason why it is hard at level 5
    parts = take("stake", 1) + take("origin", 1 + (level >= 4)) + [arch["tension"]] + (take("hard", 1 + (level >= 5)) if level >= 2 else [])
    parts += [r.choice(_CROWD)] * (level != 2) + [r.choice(_CLOSE)]
    for a in w["actors"]:
        a["stake"] = r.choice(_WANT).format(*story["roles"][a["role"]])
    w.update(story=" ".join(parts), gloss=[story["levers"][x] for x in w["levers"]])
    return w


def intro(w, positions=False):  # positions: nothing any more, society.tell still names it
    """The opening paragraph and the parties, one line each: role, what it wants and fears."""
    name = w["archetype"]
    return [f"{w['polity']} is a {w['place']}. Before it: {name[0].lower() + name[1:]}. {w['story']}", "",
            "The parties (each is called by its name from here on):"] + [f"- {a['name']} ({a['role']}): {a['stake']}." for a in w["actors"]]


# ---- the search item: the cheapest set of priced measures that gives every party what it needs ----
# It is the question of the type `search` (search.py).

BAND = {**{level: "lead" for level in range(1, 8)}, 8: "contrast", 9: "contrast", 10: "lead"}  # the band of cover.PARAMS a level's items are drawn from
_TRIES = 5000  # draws of the generator for one item; it turns most of them down


@functools.lru_cache(maxsize=None)
def _drawn(name, level, seed, band):
    """The first item cover.draw keeps for a scenario ({"inst", "best", "cost", "record"}; solver and checker have
    agreed on it there) and the count of the draws turned down before it, by reason. Kept for the life of the
    process: an item of the higher levels takes seconds or more to draw, and a scenario is made more than once."""
    rejected = {}
    for attempt in range(_TRIES):
        item = cover.draw(random.Random(f"civicreason/cover/{name}/{level}/{seed}/{attempt}"), level, band, rejected=rejected)
        if item is not None:
            return item, rejected
    raise RuntimeError(f"{name} level {level} seed {seed}: no search item in {_TRIES} draws")


# ---- one scenario of a question type ----

def mirror(data):
    """The second copy of a contested scenario: the same structure with the first two parties exchanged."""
    d = copy.deepcopy(data)
    d["actors"][0], d["actors"][1] = d["actors"][1], d["actors"][0]
    return d


def make(mod, seed, level, archetype=None):
    """Draw until solver and checker agree, then print the scenario and its questions: the same questions at every
    level. A contested archetype is printed twice (copies a and b); the scorer gives each question the lower of its two copies' scores."""
    # lot: one number per scenario that stays the same over the attempts, for choices that must not drift towards whatever is easy to draw
    lot = random.Random(f"civicreason/lot/{mod.NAME}/{level}/{seed}").random()
    arch = dict(pick(mod.NAME, level, seed, archetype), lot=lot, level=level)
    data, answer, rejected = common.build(mod.NAME, seed, level, lambda rng, lv: mod.draw(rng, lv, arch), mod.solve, mod.check, tries=20000)
    views = [("a", data), ("b", mirror(data))] if data["mirror"] else [("", data)]
    questions, texts = [], []
    for copy_, view in views:
        text = mod.render(view)
        texts.append(text)
        for i, q in enumerate(mod.questions(view, answer)):
            q["q"] = q["q"].replace("End with a last line", "Where several answers are equally good or equally likely, any one of them counts in full. End with a last line")
            if copy_:
                q.update(text=text, pair=i, copy=copy_, roles={common.norm(view["actors"][r]["name"]): f"side{r}" for r in (0, 1)})
            questions.append(q)
    return {"text": texts[0], "questions": questions, "rejected": rejected, "data": data, "theme": data["theme"], "archetype": data["archetype"]}


def _blank(x, names, rng):
    """An answer of the same form that says nothing (rng None: zeros, nobody, the first name offered) or says
    something at random."""
    if isinstance(x, dict):
        return {k: _blank(v, names, rng) for k, v in x.items()}
    if isinstance(x, list) and x and all(isinstance(v, str) for v in x):
        return rng.sample(names, rng.randint(0, len(names))) if rng and names else []
    if isinstance(x, list):
        return [_blank(v, names, rng) for v in x]
    if isinstance(x, bool):
        return bool(rng and rng.random() < 0.5)
    if isinstance(x, (int, float)):
        return rng.randint(0, 2 * abs(int(x)) + 2) if rng else 0
    if isinstance(x, str):
        return (rng.choice(names) if rng else names[0]) if names else ""
    return x


def baseline(mod, q, kind, rng):
    """FINAL line of a baseline that does no reasoning: `do_nothing`, `random` (random but admissible where the
    question asks for a choice) or `greedy` (the type's own short way). None when the question type has no such baseline."""
    own = mod.baseline(q, kind, rng) if hasattr(mod, "baseline") else None
    if own is None and kind in ("do_nothing", "random"):
        own = _blank(json.loads(q["final"]), q.get("names"), rng if kind == "random" else None)
    return None if own is None else json.dumps(own)
