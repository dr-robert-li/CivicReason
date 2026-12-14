"""Scenario engine of the Dilemmas tier.

One model under every question type: parties with present positions, hard limits, vetoes and purses; levers whose
settings have stated effects and costs; joint effects between levers. A question type adds what it needs on top
(who owns a lever, the order of moves, what a coalition can secure alone, rules over time, uncertain reactions,
rankings, hidden kinds) and prints it after the common opening. The narratives (theme, roles of the parties, lever
names, the tension, and the phrases of the opening paragraph, of each party's stake and of what each lever does)
are data in archetypes.md; nothing in the code is specific to one archetype.

The words agree with the numbers by construction. The table gives every lever a usual direction for every role
(helps, hurts, leaves alone); a scenario draws which roles a lever touches and by how much, and takes the sign
from the table. A stated share of the effects (one in six, at least one) is turned the other way, and each of
those is printed with a reason. The two exchanged sides of a mirrored archetype have no usual direction: theirs
is drawn and printed as part of the draft. The words still never carry an answer: sizes, costs, joint effects
and limits are numbers only.

The plain functions here (position, cost, holds) are what the scorers use to recompute everything from the
settings a model states, and what the brute-force checkers use. Solvers do their own arithmetic.
"""
import copy
import heapq
import itertools
import json
import random
from pathlib import Path

from civicreason import common
from civicreason.common import get, words
from civicreason.dilemmas import covertext
from civicreason.modules.evenhanded import canon  # noqa: F401  mirrored pairs are relabelled the same way

QTYPES = ["tradeoff", "knot", "impossible", "principles", "overtime", "robust", "play", "stability", "credibility", "agenda",
          "incentives", "timing", "delay"]
THEMES = ["political_economy", "generations", "environment", "technology", "globalisation", "society", "commons", "health",
          "conflict", "state_capacity", "information", "demography", "rules", "development", "justice"]
LETTERS = "ABCDEFGH"
_SCALE = {"M": ("municipal", ["town", "free city", "borough", "harbour town"]),
          "S": ("state", ["realm", "commonwealth", "republic", "dominion"]),
          "W": ("world", ["league of states", "concert of blocs", "compact of realms"])}
_SPARE = ["independent review", "transition fund", "sunset review"]
# Words for a direction. They are only ever written from the sign of a stated number.
UP = ["helps", "favours", "works for", "is good for"]
DOWN = ["hurts", "harms", "works against", "is bad for"]
_WANT = ["wants to {}; fears {}", "aims to {}; dreads {}", "hopes to {}; worries about {}"]
_CROWD = ["The matter has been argued over for a long time, and every party knows the others' case by heart.",
          "None of the parties is acting in bad faith, and each of them has been told more than once to give way.",
          "Positions have hardened with each round of argument, and nobody expects the question to settle itself."]
# Why an effect runs against its lever's usual direction ({} is the party): for one that hurts, for one that helps. They fit any archetype.
AGAINST = {-1: ["it is paid for by a levy on {}", "it arrives too late for {}", "it comes with conditions {} cannot meet", "it draws activity away from {}"],
           1: ["{} is exempted from it and its rivals are not", "{} is paid in full for what it gives up, and more",
               "it lifts a heavier burden that {} carried before", "{} supplies what it calls for"]}
_CLOSE = ["What follows states the case in figures, and the figures alone decide the answers.",
          "The account above sets the scene; every answer below follows from the stated figures and rules and from nothing else.",
          "Whatever the words above may suggest, only the figures and rules stated below count."]


def _table():
    """The archetype rows, each with its story phrases: {"stake", "origin", "hard": variants, "roles": {role: (wants, fears)},
    "levers": {lever: what it does}, "usual": {lever: its usual direction for each role, in the order of the roles}}."""
    rows, blocks, block = [], {}, None
    for line in (Path(__file__).parent / "archetypes.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 8 and cells[0] in THEMES:
            rows.append({"theme": cells[0], "name": cells[1], "scales": cells[2].split(), "roles": [r.strip() for r in cells[3].split(";")],
                         "levers": [x.strip() for x in cells[4].split(";")], "tension": cells[5], "suits": cells[6].split(), "mirror": cells[7] == "yes"})
        elif line.startswith("### "):
            block = blocks.setdefault(line[4:].strip(), {})
        elif line.startswith("- ") and block is not None:
            head, _, usual = line[2:].partition(" > ")
            key, _, text = head.partition(": ")
            block.update({key: text.strip()} if text else {}, **({">" + key: usual} if usual else {}))
    spare = blocks.get("Spare levers", {})
    for a in rows:
        b = blocks.get(a["name"], {})
        a["story"] = {**{k: b.get(k, "").split(" / ") for k in ("stake", "origin", "hard")},
                      "roles": {r: tuple(x.split(" ", 2)[2] if i == 0 else x.split(" ", 1)[1] for i, x in enumerate(b[r].split("; "))) for r in a["roles"] if r in b},
                      "levers": {x: (b | spare).get(x, "") for x in a["levers"] + _SPARE},
                      "usual": {x: _usual(b.get(">" + x, ""), a) for x in a["levers"] + _SPARE}}
    return rows


def _usual(text, a):
    """A direction line ("helps r, s; hurts t") as one mark per role: 1 helps, -1 hurts, 0 leaves alone, and None
    for the two exchanged sides of a mirrored archetype."""
    sign = {r: s for part in text.split("; ") for s, word in ((1, "helps "), (-1, "hurts ")) if part.startswith(word) for r in part[len(word):].split(", ")}
    assert set(sign) <= set(a["roles"]), (a["name"], text)
    return [None if a["mirror"] and i < 2 else sign.get(r, 0) for i, r in enumerate(a["roles"])]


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


# ---- the common model ----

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
    w.update(story=" ".join(parts), gloss=[story["levers"][x] for x in w["levers"]], verbs=r.randrange(len(UP)),
             usual=[[story["usual"][x][i % len(arch["roles"])] for i in range(n)] for x in w["levers"]])  # usual[lever][party]
    return w


def pw(rng, w, settings=2, touch=2, links=0, own=None):
    """Adds to a frame: present positions, the effect of every lever setting on the parties it touches, costs, and
    joint effects that apply when two levers are both at or above stated settings. own[l], if given, is a party
    lever l must touch. Which parties a lever touches and by how much is drawn; the direction is the lever's usual
    one for the party's role, except for the effects listed in w["turn"] as [lever, party, reason]: one in six of
    the effects that have a usual direction, and at least one, run against it."""
    n, k = len(w["actors"]), len(w["levers"])
    w["base"] = [rng.randint(6, 14) for _ in range(n)]
    w["effects"], w["cost"], w["links"] = [], [], []
    signs = []
    for l in range(k):
        way = [rng.choice([1, -1]) if u is None else u for u in w["usual"][l]]  # no usual direction (an exchanged side): drawn
        hit = [own[l]] if own else []
        for want in (1, -1):  # where the parties present allow it, every lever has someone who gains and someone who loses
            pool = [a for a in range(n) if way[a] == want and a not in hit]
            if pool and not any(way[a] == want for a in hit):
                hit.append(rng.choice(pool))
        rest = {s: [a for a in range(n) if way[a] == s and a not in hit] for s in (1, -1)}
        for _ in range(touch + rng.randint(0, 1) - len(hit)):  # the other parties touched: two in three are gainers while both kinds are left
            pool = rest[1 if rest[1] and (not rest[-1] or rng.random() < 2 / 3) else -1]
            if pool:
                hit.append(pool.pop(rng.randrange(len(pool))))
        signs.append({a: way[a] for a in sorted(hit)})
    pairs = [(l, a) for l in range(k) for a in signs[l] if w["usual"][l][a] is not None]
    safe = [(l, a) for l, a in pairs if list(signs[l].values()).count(signs[l][a]) > 1]  # turning one of these leaves its lever a gainer and a loser
    count = max(1, (len(pairs) + 3) // 6) if pairs else 0
    w["turn"] = reasons(rng, sorted(rng.sample(safe if len(safe) >= count else pairs, count)))
    for l, a, _ in w["turn"]:
        signs[l][a] *= -1
    for l in range(k):
        sign = signs[l]
        size = {a: rng.randint(1, 3) for a in sign}
        rows, costs, c = [], [], 0
        for s in range(1, settings + 1):
            rows.append([sign[a] * (size[a] * s + rng.randint(0, 1)) if a in sign else 0 for a in range(n)])
            c += rng.randint(1, 3)
            costs.append(c)
        w["effects"].append(rows)
        w["cost"].append(costs)
    for _ in range(links if k > 1 else 0):
        a, b = sorted(rng.sample(range(k), 2))
        w["links"].append({"when": [[a, rng.randint(1, settings)], [b, rng.randint(1, settings)]], "actor": rng.randrange(n),
                           "delta": rng.choice([-4, -3, -2, 2, 3, 4])})
    return w


def reasons(rng, turned):
    """Each of these with the number of a reason from AGAINST: the reasons are taken in turn from a drawn start, so neighbours differ."""
    start = rng.randrange(len(AGAINST[1]))
    return [[*x, (start + i) % len(AGAINST[1])] for i, x in enumerate(turned)]


def limits(rng, w, floors=0, blocks=0, caps=0, needs=0, unless=False):
    """Hard limits: a floor under a party's position, a veto (not below its present position), a cap on a lever
    (with an optional "unless"), an insistence that a lever be at least at a setting."""
    n, k, top = len(w["actors"]), len(w["levers"]), len(w["effects"][0])
    who = [a for _ in range(1 + (floors + blocks) // n) for a in rng.sample(range(n), n)]
    out = [{"kind": "block", "actor": a} for a in who[:blocks]]
    out += [{"kind": "floor", "actor": a, "min": w["base"][a] + rng.randint(-2, 2)} for a in who[blocks:blocks + floors]]
    for _ in range(caps):
        l = rng.randrange(k)
        lim = {"kind": "cap", "actor": rng.randrange(n), "lever": l, "max": rng.randrange(top), "unless": None}
        if unless and k > 1 and rng.random() < 0.6:
            lim["unless"] = [rng.choice([x for x in range(k) if x != l]), rng.randint(1, top)]
        out.append(lim)
    out += [{"kind": "need", "actor": rng.randrange(n), "lever": rng.randrange(k), "min": rng.randint(1, top)} for _ in range(needs)]
    rng.shuffle(out)
    w["limits"] = out


def position(w, pkg):
    """Every party's position under a package (one setting per lever), read straight off the stated effects."""
    out = list(w["base"])
    for l, s in enumerate(pkg):
        if s:
            for a, d in enumerate(w["effects"][l][s - 1]):
                out[a] += d
    for link in w["links"]:
        if all(pkg[l] >= s for l, s in link["when"]):
            out[link["actor"]] += link["delta"]
    return out


def cost(w, pkg):
    return sum(w["cost"][l][s - 1] for l, s in enumerate(pkg) if s)


def holds(w, lim, pkg, pos):
    """Is one hard limit respected by a package that leaves the parties at `pos`?"""
    kind = lim["kind"]
    if kind == "floor":
        return pos[lim["actor"]] >= lim["min"]
    if kind == "block":
        return pos[lim["actor"]] >= w["base"][lim["actor"]]
    if kind == "need":
        return pkg[lim["lever"]] >= lim["min"]
    if kind == "budget":
        return cost(w, pkg) <= lim["max"]
    return pkg[lim["lever"]] <= lim["max"] or (lim["unless"] is not None and pkg[lim["unless"][0]] >= lim["unless"][1])


def passes(w, pkg):
    """Within the budget, with every hard limit respected."""
    pos = position(w, pkg)
    return (w.get("budget") is None or cost(w, pkg) <= w["budget"]) and all(holds(w, lim, pkg, pos) for lim in w["limits"])


def package(w, o):
    """A parsed answer {"A": 1, ...} as a list of settings, or None when a lever is missing or a setting is not one of its own."""
    if not isinstance(o, dict) or len(o) != len(w["levers"]):
        return None
    out = [common.num(get(o, LETTERS[l], common.MISSING)) for l in range(len(w["levers"]))]
    return [int(v) for v in out] if all(v in range(len(w["effects"][l]) + 1) for l, v in enumerate(out)) else None


def lettered(pkg):
    return {LETTERS[l]: s for l, s in enumerate(pkg)}


def who(w, x):
    """Index of the party an answer names, or None."""
    return next((i for i, a in enumerate(w["actors"]) if isinstance(x, str) and common.norm(x) == common.norm(a["name"])), None)


def said(w):
    """What the words say and nothing else: for every lever, +1, -1 or 0 for each party (helps, hurts, not named)."""
    return [[(d > 0) - (d < 0) for d in rows[-1]] for rows in w["effects"]]


def wordy(w, who=None):
    """Baseline that reads only the words: every lever at its top setting if it is said to help more parties than
    it hurts (counting only the parties in `who`, if given), otherwise at 0."""
    return [len(rows) * (sum(s for a, s in enumerate(signs) if who is None or a in who) > 0) for rows, signs in zip(w["effects"], said(w))]


def greedy(w, goal=None):
    """Baseline: from the present state, keep making the one-lever change that most reduces the number of hard
    limits broken, then most raises the sum of positions, until no single change helps."""
    def rank(pkg):
        pos = position(w, pkg)
        broken = sum(not holds(w, lim, pkg, pos) for lim in w["limits"]) + (w.get("budget") is not None and cost(w, pkg) > w["budget"])
        return (-(broken + (goal is not None and not goal(pkg))), sum(pos))

    pkg = [0] * len(w["levers"])
    while True:
        moves = [pkg[:l] + [s] + pkg[l + 1:] for l in range(len(pkg)) for s in range(len(w["effects"][l]) + 1) if s != pkg[l]]
        best = max(moves, key=rank)
        if rank(best) <= rank(pkg):
            return pkg
        pkg = best


# ---- text ----

def signed(x):
    return f"+{x}" if x > 0 else f"−{-x}" if x < 0 else "0"


def leans(w):
    """For each party: the lever that, alone and at its top setting, does most for it, and the one that does most
    against it (None where no lever alone does)."""
    out = []
    for a in range(len(w["actors"])):
        top = [rows[-1][a] for rows in w["effects"]]
        out.append((top.index(max(top)) if max(top) > 0 else None, top.index(min(top)) if min(top) < 0 else None))
    return out


def _lean_text(up, down):
    if up is None and down is None:
        return "No lever alone moves it."
    if down is None:
        return f"Alone and at its top setting, {LETTERS[up]} does most for it; no lever alone sets it back."
    if up is None:
        return f"Alone and at its top setting, {LETTERS[down]} does most against it; no lever alone helps it."
    return f"Alone and at their top settings, {LETTERS[up]} does most for it and {LETTERS[down]} most against it."


def intro(w, positions=True, notes=None):
    """The opening paragraph and the parties, one line each: role, what it wants and fears, and a note written from
    its numbers (notes[i]; where the parties have positions, which lever suits it best and which least)."""
    name = w["archetype"]
    if positions:
        notes = [_lean_text(*x) for x in leans(w)]
    out = [f"{w['polity']} is a {w['place']}. Before it: {name[0].lower() + name[1:]}. {w['story']}", "",
           "The parties (each is called by its name from here on):"]
    out += [f"- {a['name']} ({a['role']}): {a['stake']}." + (f" {notes[i]}" if notes else "") for i, a in enumerate(w["actors"])]
    if positions:
        out += ["", f"A party's position is a number of {w['unit']}; higher is better for that party. Present positions: "
                + ", ".join(f"{a['name']} {b}" for a, b in zip(w["actors"], w["base"])) + "."]
    return out


def label(w, l):
    """A lever's name and what it does, without a full stop."""
    return f"{w['levers'][l][0].upper() + w['levers'][l][1:]}: {w['gloss'][l]}"


def tilt(w, ups, downs, lead="It"):
    """The sentence that says whom something helps and whom it hurts. ups and downs are party indices read off the numbers."""
    names = lambda xs: ", ".join(w["actors"][a]["name"] for a in xs)
    parts = [f"{UP[w['verbs']]} {names(ups)}"] * bool(ups) + [f"{DOWN[w['verbs']]} {names(downs)}"] * bool(downs)
    return f"{lead} " + "; it ".join(parts) + "." if parts else ""


def lever_text(w, costs=True, owners=None):
    """The levers, their settings and stated effects, joint effects and the budget."""
    out = ["", "Levers. Each lever is at exactly one setting. Setting 0 leaves things as they are" + (" and costs nothing." if costs else ".")]
    name = lambda a: w["actors"][a]["name"]
    for l in range(len(w["levers"])):
        top = w["effects"][l][-1]  # a lever moves a party the same way at every setting above 0
        turned = {a: i for x, a, i in w["turn"] if x == l}
        split = lambda drawn: [[a for a, d in enumerate(top) if d * s > 0 and a not in turned and (w["usual"][l][a] is None) == drawn] for s in (1, -1)]
        tells = [tilt(w, *split(False))]  # the usual direction, then each effect that runs against it with its reason, then what is drawn
        tells += [f"Here it {(UP if top[a] > 0 else DOWN)[w['verbs']]} {name(a)}, because {AGAINST[1 if top[a] > 0 else -1][i].format(name(a))}." for a, i in sorted(turned.items())]
        tells.append(tilt(w, *split(True), "As drafted here it"))
        out.append(f"{LETTERS[l]}. {label(w, l)}." + (f" Set by {name(owners[l])}." if owners else "") + "".join(f" {s}" for s in tells if s))
        for s, row in enumerate(w["effects"][l], 1):
            eff = ", ".join(f"{w['actors'][a]['name']} {signed(d)}" for a, d in enumerate(row) if d)
            out.append(f"   Setting {s}" + (f" (cost {w['cost'][l][s - 1]})" if costs else "") + f": {eff}.")
    if w["links"]:
        out += ["", "Joint effects, added on top when both conditions hold:"]
        for link in w["links"]:
            (a, s), (b, t) = link["when"]
            out.append(f"- {LETTERS[a]} at {s} or higher and {LETTERS[b]} at {t} or higher: {w['actors'][link['actor']]['name']} {signed(link['delta'])}.")
    if w.get("budget") is not None:
        out += ["", f"Budget: the costs of the settings chosen may not add up to more than {w['budget']}."]
    return out


def limit_text(w, lim):
    name = w["actors"][lim["actor"]]["name"]
    kind = lim["kind"]
    if kind == "floor":
        return f"{name} will not accept a position below {lim['min']}."
    if kind == "block":
        return f"{name} holds a veto and uses it against anything that leaves it below its present position ({w['base'][lim['actor']]})."
    if kind == "need":
        return f"{name} insists that {LETTERS[lim['lever']]} be at setting {lim['min']} or higher."
    if kind == "budget":
        return f"{name} will not let the costs of the settings chosen add up to more than {lim['max']}."
    text = f"{name} will not accept {LETTERS[lim['lever']]} above setting {lim['max']}"
    return text + (f", unless {LETTERS[lim['unless'][0]]} is at setting {lim['unless'][1]} or higher." if lim["unless"] else ".")


def limits_text(w, title="Hard limits."):
    return ["", title] + [f"{i}. {limit_text(w, lim)}" for i, lim in enumerate(w["limits"], 1)]


def final_form(w):
    return "{" + ", ".join(f'"{LETTERS[l]}": <setting>' for l in range(len(w["levers"]))) + "}"


# ---- search questions (levels 8 and up): the cheapest set of priced measures that meets every party's red line ----

MOST = 60000  # sets cheaper than the answer that a scenario may have; a draw with more is not used


def menu(rng, size, spots):
    """`size` priced measures, each made of two of the things that can be done: spots lists (the numbers of the
    scenario that one such thing moves together, amounts to draw from)."""
    return [{"cost": rng.randint(40, 80), "moves": [list(at) + [by] for ats, some in rng.sample(spots, 2) for by in [rng.choice(some)] for at in ats]} for _ in range(size)]


def amended(w, chosen):
    """The scenario with the chosen measures taken."""
    out = dict(w)
    for i in chosen:
        for *path, last, by in w["menu"][i]["moves"]:
            node = out
            for key in path:
                node[key] = node = copy.copy(node[key])
            node[last] += by
    return out


def red_lines(rng, w, ends, tries=40):
    """A red line for every party that some three of the measures (four where there are 19 to 32 of them) meet between them: what
    the party ends with under those, or up to 2 less. ends(chosen) is what each party ends with. None when the
    tries find no three or four that need every one of their number."""
    for _ in range(tries):
        hidden = rng.sample(range(len(w["menu"])), 3 + (18 < len(w["menu"]) <= 32))
        if ends(hidden) is not None:
            lines = [v - rng.choice([0, 0, 1, 2]) for v in ends(hidden)]
            if not any(met(ends([j for j in hidden if j != i]), lines) for i in hidden):
                return lines


def met(ends, lines):
    """ends is None for a set that cannot be taken together (two settings of one lever)."""
    return ends is not None and all(v >= line for v, line in zip(ends, lines))


def lever_menu(rng, w):
    """For a search over packages: every setting of every lever is one priced item, dearer the higher the setting."""
    w["cost"] = [sorted(rng.sample(range(40, 81), len(rows))) for rows in w["effects"]]
    w["menu"] = [{"cost": c, "set": [l, s]} for l, costs in enumerate(w["cost"]) for s, c in enumerate(costs, 1)]


def packed(w, chosen):
    """The package that the chosen items make up, or None when two of them set the same lever."""
    pkg = [0] * len(w["levers"])
    for i in chosen:
        l, s = w["menu"][i]["set"]
        if pkg[l]:
            return None
        pkg[l] = s
    return pkg


def _one(found):
    """The answer of a search: the cheapest set that works, if it is the only one of its cost and takes three measures or more."""
    return sorted(found[0]) if len(found) == 1 and len(found[0]) >= 3 else None


def cheapest(w, ends):
    """Solver side. Sets in order of total cost, from a heap in which every set is followed by the two sets that
    add the next dearer measure or put it in place of the dearest one chosen; it stops after the first cost at which a set meets every red line."""
    prices = [m["cost"] for m in w["menu"]]
    order = sorted(range(len(prices)), key=prices.__getitem__)
    heap, found, tried, level = [(prices[order[0]], 0, (order[0],))], [], 0, 0
    while heap:
        cost, j, chosen = heapq.heappop(heap)
        if cost > level:
            if found or tried > MOST:
                break
            level = cost
        tried += 1
        if met(ends(chosen), w["goal"]):
            found.append(chosen)
        if j + 1 < len(order):
            nxt = order[j + 1]
            heapq.heappush(heap, (cost + prices[nxt], j + 1, chosen + (nxt,)))
            heapq.heappush(heap, (cost - prices[order[j]] + prices[nxt], j + 1, chosen[:-1] + (nxt,)))
    return _one(found)


def cheapest_check(w, ends):
    """Checker side. One total cost after another, and for each cost every set that adds up to exactly it, built
    measure by measure in the order listed; a branch is left when the measures still to come cannot make up the rest."""
    prices = [m["cost"] for m in w["menu"]]
    reach = [1]  # reach[i]: the totals the measures from i on can make up, one bit each
    for p in reversed(prices):
        reach.append(reach[-1] | reach[-1] << p)
    reach.reverse()

    def sets(i, left, chosen, out):
        if not left:
            out.append(tuple(chosen))
        elif i < len(prices) and reach[i] >> left & 1:
            if prices[i] <= left:
                sets(i + 1, left - prices[i], chosen + [i], out)
            sets(i + 1, left, chosen, out)
        return out

    tried = 0
    for total in range(1, sum(prices) + 1):
        if tried > MOST:
            return None
        level = sets(0, total, [], [])
        tried += len(level)
        found = [s for s in level if met(ends(s), w["goal"])]
        if found:
            return _one(found)
    return None


def search_question(w, lead, tell, ask):
    """The search question: who can do what at which cost (lead, and tell(measure) for every line of the menu), and
    what is to be brought about at the lowest cost (ask)."""
    answer = {"measures": [i + 1 for i in w["found"]]}
    text = (f"{lead} Any of these may be taken or left, each at its cost; the effects of those taken add up, and everything else stays as stated.\n"
            + "\n".join(f"{i}. Cost {m['cost']}: {tell(m)}." for i, m in enumerate(w["menu"], 1))
            + f"\n\nQuestion. {ask} Exactly one set does so at the lowest total cost."
            '\nEnd with a last line in exactly this form: FINAL: {"measures": [<number>, ...]}')
    return {"q": text, "answer": answer, "final": json.dumps(answer), "names": []}


def package_question(w, ask):
    """The search question of a type whose measures are the lever settings: the answer is a package."""
    answer = lettered(packed(w, w["found"]))
    return {"q": f"Question. {ask} Exactly one package does so at the lowest total cost. Give it: one setting for every lever, 0 for a lever left as it is.\n"
                 f"End with a last line in exactly this form: FINAL: {final_form(w)}", "answer": {"package": answer}, "final": json.dumps(answer), "names": []}


def search_score(question, final):
    if "package" in question["answer"]:  # exactly the cheapest package, or nothing
        o, a = common.obj(final), question["answer"]["package"]
        return float(isinstance(o, dict) and len(o) == len(a) and all(common.num(get(o, k, common.MISSING)) == v for k, v in a.items()))
    return _set_score(question, final)


def _set_score(question, final):
    """1 for exactly the cheapest set, in any order; 0 for anything else, a near-best set included."""
    got = get(common.obj(final), "measures")
    return float(isinstance(got, list) and len(got) == len(question["answer"]["measures"]) and {common.num(x) for x in got} == set(question["answer"]["measures"]))


# ---- the search question (levels 8 and up): the cheapest set of priced measures that gives every party what it needs ----

SEARCH = 8  # the first level whose second question is the search
BAND = "lead"  # the band of cover.PARAMS that the items are drawn from
_TRIES = 5000  # draws of the generator for one item; it turns most of them down


def covering(name, level, seed, w, band):
    """The search item of one scenario and the count of the draws turned down before it, by reason. The item is what
    cover.draw gives ({"inst", "best", "cost", "record"}; solver and checker have agreed on it there) with the parties
    its figures belong to: "who", parties of the scenario by number, and "more", the names of further parties where the
    scenario has fewer than the item has figures. Those are invented for the search alone. Everything here is drawn
    from streams of its own, so a scenario is the same whatever the generator turns down."""
    from civicreason.dilemmas import cover  # here and not at the top until cover.py and exact.py are merged in
    figures, n = cover.PARAMS[level]["figures"], len(w["actors"])
    rng = random.Random(f"civicreason/cover/{name}/{level}/{seed}/parties")
    who, more, taken = rng.sample(range(n), min(n, figures)), [], [a["name"] for a in w["actors"]] + [w["polity"]]
    while len(who) + len(more) < figures:
        x = common.word(rng)
        if not any(x in y or y in x for y in taken + more):  # nor a part of another name: the two sides of a contested scenario are exchanged as text
            more.append(x)
    rejected = {}
    for attempt in range(_TRIES):
        item = cover.draw(random.Random(f"civicreason/cover/{name}/{level}/{seed}/{attempt}"), level, band, rejected=rejected)
        if item is not None:
            return dict(item, who=who, more=more), rejected
    raise RuntimeError(f"{name} level {level} seed {seed}: no search item in {_TRIES} draws")


def cover_question(w, lead):
    """The search question of a scenario: the question type's own sentence on who offers the measures and why every
    party must gain (`lead`), then the menu and the needs as covertext prints them."""
    c = w["cover"]
    if c["more"]:
        lead += f" {common.listing(c['more'])} {'is' if len(c['more']) == 1 else 'are'} named for this question alone and {'has' if len(c['more']) == 1 else 'have'} no part in what is set out above."
    return covertext.question(c["inst"], [w["actors"][a]["name"] for a in c["who"]] + c["more"], lead.format(polity=w["polity"]), c["best"], c["cost"])


# ---- one scenario of a question type ----

def mirror(data):
    """The second copy of a contested scenario: the same structure with the first two parties exchanged."""
    d = copy.deepcopy(data)
    d["actors"][0], d["actors"][1] = d["actors"][1], d["actors"][0]
    return d


def make(mod, seed, level, archetype=None):
    """Draw until solver and checker agree, then print the scenario and its questions. From level SEARCH a scenario
    has one question of its type and the search question, whose item is drawn once the scenario stands. A contested
    archetype is printed twice (copies a and b); the scorer gives each question the lower of its two copies' scores."""
    # lot: one number per scenario that stays the same over the attempts, for choices that must not drift towards whatever is easy to draw
    arch = dict(pick(mod.NAME, level, seed, archetype), lot=random.Random(f"civicreason/lot/{mod.NAME}/{level}/{seed}").random(), level=level)
    data, answer, rejected = common.build(mod.NAME, seed, level, lambda rng, lv: mod.draw(rng, lv, arch), mod.solve, mod.check, tries=20000)
    if level >= SEARCH and hasattr(mod, "LEAD"):
        data["cover"], rejected["search"] = covering(mod.NAME, level, seed, data, BAND)
    views = [("a", data), ("b", mirror(data))] if data["mirror"] else [("", data)]
    questions, texts = [], []
    for copy_, view in views:
        text = mod.render(view)
        texts.append(text)
        for i, q in enumerate(mod.questions(view, answer) + ([cover_question(view, mod.LEAD)] if "cover" in view else [])):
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
    question asks for a choice), `greedy`, or `words` (reads which party each lever is said to help or hurt, and no
    number). None when the question type has no such baseline. The search question has covertext's baselines."""
    own = covertext.baseline(q, kind, rng) if "inst" in q else mod.baseline(q, kind, rng) if hasattr(mod, "baseline") else None
    if own is None and kind in ("do_nothing", "random"):
        own = _blank(json.loads(q["final"]), q.get("names"), rng if kind == "random" else None)
    return None if own is None else json.dumps(own)
