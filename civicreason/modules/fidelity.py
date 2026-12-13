"""fidelity: find the statements of a summary that the stakeholders' commitments do not support.

Solver: set algebra over indexes of who holds which position. Checker: plain loops over the stakeholders,
statement by statement. Statements are objects with computed truth; their wording is rendered from them.
From level 8 the question is which delegations a summary was drawn up from. Solver: delegation by delegation, in or
out, dropping a branch once a count is overshot or can no longer be reached. Checker: the delegations in two halves,
every choice within a half listed with the counts it gives, and the two lists matched.
"""
import json
from collections import defaultdict

from civicreason.common import build, listing, measures, norm, num, obj, people, words

# One row per level; a new level is a new row. size: n stakeholders and statements per summary. depth: the kinds
# of statement (single positions, then counts and majorities, then two-way filters, comparisons, "every ... also",
# "in every district at least one"), and how many commitments carry conditions and ceilings to be misread.
# Levels 6 and 7 keep 240 stakeholders and add statements that need several exact counts: `count2` (a group and
# two positions), `lead` (more from one district or guild than from any other), `each` (in every district more
# on one side than on the other). `slack` is the most stakeholders whose commitments would have to change for a
# statement to change its truth: at 2 and then 1, a count that is nearly right gets the statement wrong. Only
# counts and comparisons are used there: they can be true or false within that distance, so the kind of a statement
# gives nothing away ("every ... also" is nearly always false, "in every district at least one" nearly always true).
# Levels 8 to 10 ask the reverse question. A summary of exact counts was drawn up from some of the delegations only
# (a delegation is one guild's stakeholders in one district; `nd` districts times `ng` guilds give 18, 24 and 30 of
# them, so 2^18, 2^24 and 2^30 possible sets) and every statement is true of those: which ones? Statements are added
# until exactly one set fits. A draw is used only if the obvious method does not find it (start from all the
# delegations and take out or put back one at a time while the counts come closer to the stated ones).
LEVELS = {
    1: dict(n=6, measures=3, statements=8, conds=0.0, ceilings=0.0, types=["stance"]),
    2: dict(n=20, measures=4, statements=8, conds=0.0, ceilings=0.4, types=["stance", "stance", "ceiling", "count"]),
    3: dict(n=60, measures=5, statements=10, conds=0.25, ceilings=0.4, types=["stance", "cond", "ceiling", "count", "most", "none"]),
    4: dict(n=120, measures=6, statements=12, conds=0.3, ceilings=0.5, types=["stance", "cond", "count", "most", "none", "both", "compare", "implies"]),
    5: dict(n=240, measures=6, statements=14, conds=0.4, ceilings=0.5, types=["cond", "count", "none", "both", "both", "compare", "implies", "implies", "every_district"]),
    6: dict(n=240, measures=6, statements=20, conds=0.4, ceilings=0.5, slack=2,
            types=["count", "both", "compare", "count2", "count2", "lead", "each"]),
    7: dict(n=240, measures=6, statements=26, conds=0.5, ceilings=0.5, slack=1,
            types=["both", "compare", "count2", "count2", "lead", "lead", "each", "each"]),
    8: dict(n=240, measures=6, conds=0.5, ceilings=0.5, nd=3, ng=6),
    9: dict(n=240, measures=6, conds=0.5, ceilings=0.5, nd=4, ng=6),
    10: dict(n=240, measures=6, conds=0.5, ceilings=0.5, nd=5, ng=6),
}
_GUILDS = ["weavers", "millers", "ferrymen", "masons", "scribes", "tanners", "coopers", "shepherds"]
_LEVY = ["hearth rate", "gate rate", "quay rate", "plough rate"]
_CLERK = ["A clerk", "The recorder", "A scribe of the chamber", "The minute-taker"]
_VERB = {"for": ("supports", "support"), "against": ("opposes", "oppose")}


def _index(data):
    have, inside = defaultdict(set), defaultdict(set)
    for i, p in enumerate(data["people"]):
        inside["district", p["district"]].add(i)
        inside["guild", p["guild"]].add(i)
        for side in ("for", "against"):
            for m in p[side]:
                have[m, side].add(i)
    return have, inside


def _s_truth(data, ix, st):
    have, inside = ix
    t, ps = st["t"], data["people"]
    if t == "stance":
        return st["p"] in have[st["m"], st["s"]]
    if t == "cond":
        return ps[st["p"]]["cond"] == [st["a"], st["b"]]
    if t == "ceiling":
        return ps[st["p"]]["ceiling"] == st["v"]
    held = have[st["m"], st["s"]] if "m" in st else None
    if t == "count":
        return len(inside[tuple(st["g"])] & held) == st["n"]
    if t == "most":
        return 2 * len(inside[tuple(st["g"])] & held) > len(inside[tuple(st["g"])])
    if t == "none":
        return not inside[tuple(st["g"])] & held
    if t == "both":
        return len(inside["district", st["d"]] & inside["guild", st["h"]] & held) == st["n"]
    if t == "compare":
        return len(inside[tuple(st["g1"])] & held) > len(inside[tuple(st["g2"])] & held)
    if t == "implies":
        return inside[tuple(st["g"])] & have[st["m1"], st["s1"]] <= have[st["m2"], st["s2"]]
    if t == "every_district":
        return all(inside["district", d] & held for d in range(len(data["districts"])))
    if t == "count2":
        return len(inside[tuple(st["g"])] & held & have[st["m2"], st["s2"]]) == st["n"]
    if t in ("lead", "each"):
        return _margin(data, ix, st) > 0
    raise ValueError(t)


def _margin(data, ix, st):
    """`lead`: this group's count less the highest count of another group of its kind. `each`: the smallest lead,
    over the districts, of the side named over the other side. The statement is true when this is above 0."""
    have, inside = ix
    kind, mine = st.get("g", ["district", 0])
    counts = [[len(inside[kind, x] & have[st["m"], side]) for x in range(len(data[kind + "s"]))] for side in (st["s"], "against" if st["s"] == "for" else "for")]
    if st["t"] == "lead":
        return counts[0][mine] - max(counts[0][:mine] + counts[0][mine + 1:])
    return min(a - b for a, b in zip(*counts))


def _slack(data, ix, st):
    """How many stakeholders' commitments would have to change for the statement to change its truth, for the kinds of
    statement the top levels use (counts and comparisons); they take only statements where this is small."""
    have, inside = ix
    t = st["t"]
    if t in ("lead", "each", "compare"):
        margin = len(inside[tuple(st["g1"])] & have[st["m"], st["s"]]) - len(inside[tuple(st["g2"])] & have[st["m"], st["s"]]) if t == "compare" else _margin(data, ix, st)
        return margin if margin > 0 else 1 - margin
    group = inside["district", st["d"]] & inside["guild", st["h"]] if t == "both" else inside[tuple(st["g"])]
    hits = len(group & have[st["m"], st["s"]] & (have[st["m2"], st["s2"]] if t == "count2" else group))
    return max(1, abs(hits - st["n"]))


def _c_truth(data, st):
    t, ps = st["t"], data["people"]

    def member(p, g):
        return p[g[0]] == g[1]

    if t == "stance":
        return st["m"] in ps[st["p"]][st["s"]]
    if t == "cond":
        c = ps[st["p"]]["cond"]
        return c is not None and c[0] == st["a"] and c[1] == st["b"]
    if t == "ceiling":
        return ps[st["p"]]["ceiling"] is not None and ps[st["p"]]["ceiling"] == st["v"]
    if t in ("count", "most", "none"):
        size = hits = 0
        for p in ps:
            if member(p, st["g"]):
                size += 1
                hits += st["m"] in p[st["s"]]
        return hits == st["n"] if t == "count" else hits > size / 2 if t == "most" else hits == 0
    if t == "both":
        return sum(1 for p in ps if p["district"] == st["d"] and p["guild"] == st["h"] and st["m"] in p[st["s"]]) == st["n"]
    if t == "compare":
        a = sum(1 for p in ps if member(p, st["g1"]) and st["m"] in p[st["s"]])
        b = sum(1 for p in ps if member(p, st["g2"]) and st["m"] in p[st["s"]])
        return a > b
    if t == "implies":
        for p in ps:
            if member(p, st["g"]) and st["m1"] in p[st["s1"]] and st["m2"] not in p[st["s2"]]:
                return False
        return True
    if t == "every_district":
        for d in range(len(data["districts"])):
            if not any(p["district"] == d and st["m"] in p[st["s"]] for p in ps):
                return False
        return True
    if t == "count2":
        return sum(1 for p in ps if member(p, st["g"]) and st["m"] in p[st["s"]] and st["m2"] in p[st["s2"]]) == st["n"]
    if t == "lead":
        kind, mine = st["g"]
        tally = [0] * len(data[kind + "s"])
        for p in ps:
            if st["m"] in p[st["s"]]:
                tally[p[kind]] += 1
        return all(tally[mine] > n for x, n in enumerate(tally) if x != mine)
    if t == "each":
        for d in range(len(data["districts"])):
            ahead = 0
            for p in ps:
                if p["district"] == d:
                    ahead += (st["m"] in p[st["s"]]) - (st["m"] in p["against" if st["s"] == "for" else "for"])
            if ahead <= 0:
                return False
        return True
    raise ValueError(t)


def _propose(rng, data, ix, t, want):
    """A random statement of type t that is true (want) or false (not want), or None after too many tries."""
    have, inside = ix
    ps, k = data["people"], len(data["measures"])
    group = lambda: rng.choice([["district", rng.randrange(len(data["districts"]))], ["guild", rng.randrange(len(data["guilds"]))]])
    slack = LEVELS[data["level"]].get("slack")
    for _ in range(200):
        m, s, i = rng.randrange(k), rng.choice(["for", "against"]), rng.randrange(len(ps))
        p = ps[i]
        if t == "stance":
            stated = [[x, "for"] for x in p["for"]] + [[x, "against"] for x in p["against"]]
            if want:
                m, s = rng.choice(stated)
            else:  # reversed, or a condition read as support, or a position never given
                wrong = [[x, "against" if y == "for" else "for"] for x, y in stated] + ([[p["cond"][0], "for"]] if p["cond"] else []) + [[m, s]]
                m, s = rng.choice(wrong)
            st = {"t": t, "p": i, "m": m, "s": s}
        elif t == "cond":
            holders = [j for j, q in enumerate(ps) if q["cond"]]
            if not holders:
                return None
            i = rng.choice(holders)
            a, b = ps[i]["cond"]
            st = {"t": t, "p": i, "a": a if want else b, "b": b if want else a}  # the false form swaps the two measures
        elif t == "ceiling":
            holders = [j for j, q in enumerate(ps) if q["ceiling"] is not None]
            i = rng.choice(holders) if holders and (want or rng.random() < 0.7) else i
            st = {"t": t, "p": i, "v": (ps[i]["ceiling"] or rng.randint(3, 12)) + (0 if want else rng.choice([-2, -1, 1, 2]))}
        elif t == "count":
            g = group()
            st = {"t": t, "g": g, "m": m, "s": s, "n": len(inside[tuple(g)] & have[m, s]) + (0 if want else rng.choice([-2, -1, 1, 2]))}
        elif t == "both":
            d, h = rng.randrange(len(data["districts"])), rng.randrange(len(data["guilds"]))
            st = {"t": t, "d": d, "h": h, "m": m, "s": s, "n": len(inside["district", d] & inside["guild", h] & have[m, s]) + (0 if want else rng.choice([-1, 1, 2]))}
        elif t == "compare":
            g1, g2 = group(), group()
            if g1[0] != g2[0] or g1 == g2:
                continue
            st = {"t": t, "g1": g1, "g2": g2, "m": m, "s": s}
        elif t == "implies":
            g, m2 = group(), rng.choice([x for x in range(k) if x != m])
            st = {"t": t, "g": g, "m1": m, "s1": s, "m2": m2, "s2": rng.choice(["for", "against"])}
            if len(inside[tuple(g)] & have[m, s]) < 2:
                continue  # "every ... who" about nobody, or about one person, is not used
        elif t in ("every_district", "each"):
            st = {"t": t, "m": m, "s": s}
        elif t == "count2":
            g, m2, s2 = group(), rng.choice([x for x in range(k) if x != m]), rng.choice(["for", "against"])
            st = {"t": t, "g": g, "m": m, "s": s, "m2": m2, "s2": s2, "n": len(inside[tuple(g)] & have[m, s] & have[m2, s2]) + (0 if want else rng.choice([-1, 1]))}
        else:
            st = {"t": t, "g": group(), "m": m, "s": s}
        if st.get("n", 0) >= 0 and _s_truth(data, ix, st) == want and (slack is None or _slack(data, ix, st) <= slack):
            return st
    return None


def _draw(rng, level):
    row = LEVELS[level]
    k, n = row["measures"], row["n"]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "clerk": rng.choice(_CLERK), "levy": rng.choice(_LEVY), "measures": measures(rng, k),
            "districts": words(rng, row.get("nd", 3 if n < 30 else 4)), "guilds": rng.sample(_GUILDS, row.get("ng", 3 if n < 30 else 4)), "people": [], "summaries": []}
    for name in people(rng, n):
        order = rng.sample(range(k), k)
        p = {"name": name, "district": rng.randrange(len(data["districts"])), "guild": rng.randrange(len(data["guilds"])), "for": [], "against": [],
             "cond": None, "ceiling": rng.randint(3, 12) if rng.random() < row["ceilings"] else None}
        for _ in range(rng.randint(1, min(3, k - 1))):
            p["for" if rng.random() < 0.55 else "against"].append(order.pop())
        if order and rng.random() < row["conds"]:
            a = order.pop()
            p["cond"] = [a, rng.choice([m for m in range(k) if m != a and m not in p["against"]])]
        p["for"].sort()
        p["against"].sort()
        data["people"].append(p)
    for _ in range(2 if "nd" in row else 0):
        source = [c for c in _cells(data) if rng.random() < 0.5]  # the delegations this summary is drawn up from
        have, inside = _index(dict(data, people=[p if [p["district"], p["guild"]] in source else dict(p, district=-1, guild=-1) for p in data["people"]]))
        summary = []
        while not (len(summary) >= 8 and len(_s_sources(data, summary)) == 1):
            kind = rng.choice(["district", "guild"])
            st = {"t": "count", "g": [kind, rng.randrange(len(data[kind + "s"]))], "m": rng.randrange(k), "s": rng.choice(["for", "against"])}
            if rng.random() < 0.4:
                st.update(t="count2", m2=rng.choice([m for m in range(k) if m != st["m"]]), s2=rng.choice(["for", "against"]))
            st["n"] = len(inside[tuple(st["g"])] & have[st["m"], st["s"]] & (have[st["m2"], st["s2"]] if "m2" in st else inside[tuple(st["g"])]))
            if all({**old, "n": 0} != {**st, "n": 0} for old in summary):
                summary.append(st)
            if len(summary) > 40:
                return None
        if _nudged(data, summary) == source:
            return None
        data["summaries"].append(summary)
    if "nd" in row:
        return data
    ix = _index(data)
    for _ in range(2):
        total = row["statements"]
        false = rng.randint(max(2, total // 4), total // 2)
        plan = [False] * false + [True] * (total - false)
        rng.shuffle(plan)
        summary = []
        for want in plan:
            for _ in range(20):
                st = _propose(rng, data, ix, rng.choice(row["types"]), want)
                if st is not None and st not in summary:
                    break
            else:
                return None
            summary.append(st)
        data["summaries"].append(summary)
    return data


def _cells(data):
    return [[d, h] for d in range(len(data["districts"])) for h in range(len(data["guilds"]))]


def _s_adds(data, summary, cells):
    """For each delegation, what it adds to the count of each statement."""
    have, inside = _index(data)
    owns = [inside["district", d] & inside["guild", h] for d, h in cells]
    return [[len(own & inside[tuple(st["g"])] & have[st["m"], st["s"]] & (have[st["m2"], st["s2"]] if st["t"] == "count2" else own)) for st in summary] for own in owns]


def _s_sources(data, summary, cells=None, limit=2):
    """-> the sets of delegations (out of `cells`, by default all) of which every statement is true; the search stops once
    there are `limit` of them."""
    cells = _cells(data) if cells is None else cells
    adds, want, found = _s_adds(data, summary, cells), [st["n"] for st in summary], []
    left = [[sum(a[j] for a in adds[i:]) for j in range(len(summary))] for i in range(len(cells) + 1)]  # what the delegations from i on can still add

    def go(i, sums, picked):
        if len(found) >= limit or any(x > w or x + more < w for x, w, more in zip(sums, want, left[i])):
            return
        if i == len(cells):
            found.append(picked)
            return
        go(i + 1, [x + a for x, a in zip(sums, adds[i])], picked + [cells[i]])
        go(i + 1, sums, picked)

    go(0, [0] * len(summary), [])
    return sorted(found)


def _nudged(data, summary):
    """Where the obvious method ends: from all the delegations, take out or put back the one that brings the counts
    closest to the stated ones, for as long as one brings them closer."""
    cells = _cells(data)
    adds, want = _s_adds(data, summary, cells), [st["n"] for st in summary]
    off = lambda used: sum(abs(sum(adds[i][j] for i in used) - w) for j, w in enumerate(want))
    used = set(range(len(cells)))
    while True:
        best = min((used ^ {i} for i in range(len(cells))), key=off)
        if off(best) >= off(used):
            return [cells[i] for i in sorted(used)]
        used = best


def solve(data):
    if "nd" in LEVELS[data["level"]]:
        found = [_s_sources(data, summary) for summary in data["summaries"]]
        return None if any(len(sets) != 1 for sets in found) else [sets[0] for sets in found]
    ix = _index(data)
    return [[i for i, st in enumerate(summary, 1) if not _s_truth(data, ix, st)] for summary in data["summaries"]]


def _c_sources(data, summary, cells=None):
    """-> every set of delegations (out of `cells`, by default all) of which every statement is true. The delegations in
    two halves: every choice within the first half is filed under the counts it gives; every choice within the second
    half is then looked up under the counts it leaves to be made up."""
    cells = [[d, h] for d in range(len(data["districts"])) for h in range(len(data["guilds"]))] if cells is None else cells
    adds = {tuple(c): [0] * len(summary) for c in cells}
    for p in data["people"]:
        for j, st in enumerate(summary):
            counted = p[st["g"][0]] == st["g"][1] and st["m"] in p[st["s"]]
            if counted and st["t"] == "count2" and st["m2"] not in p[st["s2"]]:
                counted = False
            if counted and (p["district"], p["guild"]) in adds:
                adds[p["district"], p["guild"]][j] += 1
    halves = []
    for half in (cells[:len(cells) // 2], cells[len(cells) // 2:]):
        choices = [((0,) * len(summary), ())]
        for c in half:
            choices += [(tuple(x + a for x, a in zip(counts, adds[tuple(c)])), picked + (c,)) for counts, picked in choices]
        halves.append(choices)
    filed = defaultdict(list)
    for counts, picked in halves[0]:
        filed[counts].append(picked)
    want = [st["n"] for st in summary]
    return sorted(list(first + picked) for counts, picked in halves[1] for first in filed.get(tuple(w - x for w, x in zip(want, counts)), ()))


def check(data):
    if "nd" in LEVELS[data["level"]]:
        found = [_c_sources(data, summary) for summary in data["summaries"]]
        return None if any(len(sets) != 1 for sets in found) else [sets[0] for sets in found]
    out = []
    for summary in data["summaries"]:
        out.append([])
        for number, st in enumerate(summary, 1):
            if _c_truth(data, st) is False:
                out[-1].append(number)
    return out


def _group(data, g):
    return f"the {data['districts'][g[1]]} district" if g[0] == "district" else f"the {data['guilds'][g[1]]}{chr(39) if data['guilds'][g[1]].endswith('s') else chr(39) + 's'} guild"


def _statement(data, st):
    t, ms, ps = st["t"], data["measures"], data["people"]
    verb = lambda s, plural: _VERB[s][plural]
    if t == "stance":
        return f"{ps[st['p']]['name']} {verb(st['s'], 0)} {ms[st['m']]}."
    if t == "cond":
        return f"{ps[st['p']]['name']} accepts {ms[st['a']]} only if {ms[st['b']]} is adopted."
    if t == "ceiling":
        return f"{ps[st['p']]['name']} will accept a {data['levy']} of at most {st['v']}%."
    if t == "count":
        one = st["n"] == 1
        return f"Exactly {st['n']} stakeholder{'' if one else 's'} from {_group(data, st['g'])} {verb(st['s'], not one)} {ms[st['m']]}."
    if t == "most":
        return f"More than half of the stakeholders from {_group(data, st['g'])} {verb(st['s'], 1)} {ms[st['m']]}."
    if t == "none":
        return f"No stakeholder from {_group(data, st['g'])} {verb(st['s'], 0)} {ms[st['m']]}."
    if t == "both":
        one = st["n"] == 1
        return f"Exactly {st['n']} of the {data['guilds'][st['h']]} from the {data['districts'][st['d']]} district {verb(st['s'], not one)} {ms[st['m']]}."
    if t == "compare":
        return f"More stakeholders from {_group(data, st['g1'])} than from {_group(data, st['g2'])} {verb(st['s'], 1)} {ms[st['m']]}."
    if t == "count2":
        one = st["n"] == 1
        return (f"Exactly {st['n']} stakeholder{'' if one else 's'} from {_group(data, st['g'])} {verb(st['s'], not one)} {ms[st['m']]} and "
                f"{verb(st['s2'], not one)} {ms[st['m2']]}.")
    if t == "lead":
        return f"More stakeholders from {_group(data, st['g'])} than from any other {st['g'][0]} {verb(st['s'], 1)} {ms[st['m']]}."
    if t == "each":
        return f"In every district more stakeholders {verb(st['s'], 1)} {ms[st['m']]} than {verb('against' if st['s'] == 'for' else 'for', 1)} it."
    if t == "implies":
        return f"Every stakeholder from {_group(data, st['g'])} who {verb(st['s1'], 0)} {ms[st['m1']]} also {verb(st['s2'], 0)} {ms[st['m2']]}."
    return f"In every district at least one stakeholder {verb(st['s'], 0)} {ms[st['m']]}."


def render(data):
    ms = data["measures"]
    lines = [f"Stakeholders in {data['polity']} have put their commitments on {len(ms)} measures on record: {listing(ms)}.", "",
             f"Commitments of the {len(data['people'])} stakeholders (name, district, guild):"]
    for i, p in enumerate(data["people"], 1):
        parts = [f"{_VERB[side][0]} {listing(ms[m] for m in p[side])}" for side in ("for", "against") if p[side]]
        if p["cond"]:
            parts.append(f"accepts {ms[p['cond'][0]]} only if {ms[p['cond'][1]]} is adopted")
        if p["ceiling"] is not None:
            parts.append(f"will accept a {data['levy']} of at most {p['ceiling']}%")
        lines.append(f"{i}. {p['name']} ({data['districts'][p['district']]}, {data['guilds'][p['guild']]}): " + "; ".join(parts) + ".")
    return "\n".join(lines)


def make(seed, level):
    data, answer, rejected = build("fidelity", seed, level, _draw, solve, check)
    questions = []
    for summary, source in zip(data["summaries"], answer) if "nd" in LEVELS[level] else ():
        q = (f"{data['clerk']} drew up the summary below from the commitments of some of the delegations only; a delegation is the stakeholders of one guild "
             "in one district. Each statement counts only stakeholders of the delegations that were used.\n"
             + "\n".join(f"{i}. {_statement(data, st)}" for i, st in enumerate(summary, 1))
             + "\nQuestion. Which delegations was the summary drawn up from? Every statement in it is true of the delegations used, taken together, and exactly "
               "one set of delegations fits. A stakeholder supports or opposes only the measures the record says so for, and \"accepts X only if Y\" "
               "is neither support for X nor a position on Y.\n"
               'End with a last line in exactly this form: FINAL: [["<district>", "<guild>"], ...]')
        key = [[data["districts"][d], data["guilds"][h]] for d, h in source]
        questions.append({"q": q, "answer": {"source": key}, "final": json.dumps(key)})
    if questions:
        return {"text": render(data), "questions": questions, "rejected": rejected, "data": data}
    for summary, false in zip(data["summaries"], answer):
        q = (f"{data['clerk']} has summarised the commitments in the numbered statements below.\n"
             + "\n".join(f"{i}. {_statement(data, st)}" for i, st in enumerate(summary, 1))
             + "\nQuestion. List the numbers of all statements that the commitments do not support. A statement is supported only if it is true of the "
               "commitments exactly as recorded: a stakeholder supports or opposes only the measures the record says so for, and \"accepts X only if Y\" "
               "is neither support for X nor a position on Y.\n"
               "End with a last line in exactly this form: FINAL: [<statement number>, ...]")
        questions.append({"q": q, "answer": {"false": false, "statements": len(summary)}, "final": json.dumps(false)})
    return {"text": render(data), "questions": questions, "rejected": rejected, "data": data}


def score(question, final):
    """F1 against the true set, rescaled so that listing every statement scores 0, then squared so that a random
    set of numbers scores under 5 percent on average. Exactly 1 only for the exact set."""
    o = obj(final)
    if "source" in question["answer"]:  # from level 8: 1 for exactly the delegations used, 0 for any other set
        pairs = [tuple(map(norm, x)) for x in o if isinstance(x, list) and len(x) == 2 and all(isinstance(v, str) for v in x)] if isinstance(o, list) else []
        return float(isinstance(o, list) and len(pairs) == len(o) and sorted(pairs) == sorted(tuple(map(norm, x)) for x in question["answer"]["source"]))
    key, total = set(question["answer"]["false"]), question["answer"]["statements"]
    if not isinstance(o, list) or not o:
        return 0.0
    named = {n if isinstance(n := num(x), (int, float)) and n == n else f"junk{i}" for i, x in enumerate(o)}
    hits = len(named & key)
    f1 = 2 * hits / (len(named) + len(key))
    everything = 2 * len(key) / (total + len(key))  # F1 of answering with all the numbers
    return max(0.0, (f1 - everything) / (1 - everything)) ** 2
