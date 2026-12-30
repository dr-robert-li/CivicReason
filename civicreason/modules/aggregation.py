"""aggregation: who holds which position, and the largest coalition, over N stakeholders' commitments on a set of measures.

Every answer is a list of stakeholder numbers, so a count cannot be guessed. Solver: an index of positions and a
pruned depth-first search over platforms. Checker: plain loops and enumeration of every platform.
From level 8 there are too many platforms to enumerate: the solver searches with bit masks and a bound
(`_s_largest`), the checker makes one pass over the measures (`_c_largest`).
"""
import itertools
import json
from collections import defaultdict

from civicreason.common import build, fraction, get, listing, measures, obj, people, same, words

# One row per level; a new level is a new row. size: n stakeholders. depth: measures (the number of platforms
# doubles with each), stances per stakeholder, conditions per stakeholder, requirements per condition.
# The two hardest levels are long as well as deep: 120 and 240 stakeholders.
# whole: the item counts only when every sub-answer is right (level 1, where one sub-answer alone is often an
# empty list and so open to a guess).
# Levels 6 and 7 add depth and no length: `standing` positions per guild, which a member holds on every measure their
# own record does not cover; a share of them `binding`, which replace the own record; `mandates` per district,
# which come last. Every answer is then about the positions a stakeholder holds, not only the ones on their own line.
# Levels 8 to 10 ask only for the largest coalition, over 2^17, 2^24 and 2^30 platforms. `span`: everything a
# stakeholder's line names lies within that many neighbouring measures of the list, which is what lets the checker
# count without enumerating. `trap`: a draw is used only if the obvious method ends short of the largest group
# (adopt what more stakeholders favour than oppose, then change one measure at a time while the group grows).
LEVELS = {
    1: dict(n=8, measures=3, stances=2, conds=0, needs=1, whole=True),
    2: dict(n=20, measures=4, stances=3, conds=1, needs=1),
    3: dict(n=60, measures=5, stances=3, conds=1, needs=1),
    4: dict(n=120, measures=7, stances=4, conds=2, needs=2),
    5: dict(n=240, measures=10, stances=4, conds=3, needs=2),
    6: dict(n=240, measures=10, stances=4, conds=3, needs=2, standing=2, binding=0.0, mandates=0),
    7: dict(n=240, measures=10, stances=4, conds=3, needs=2, standing=3, binding=0.34, mandates=2),
    8: dict(n=240, measures=17, stances=4, conds=3, needs=2, span=6, trap=True),
    9: dict(n=240, measures=24, stances=4, conds=3, needs=2, span=6, trap=True),
    10: dict(n=240, measures=30, stances=4, conds=3, needs=2, span=5, trap=True),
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
    near = range(k)
    for name in people(rng, row["n"]):
        if "span" in row:  # this stakeholder's line names only these neighbouring measures
            near = range(rng.randrange(k - row["span"] + 1), k)[:row["span"]]
        order = rng.sample(near, len(near))
        p = {"name": name, "district": rng.randrange(len(data["districts"])), "guild": rng.randrange(4), "for": [], "against": [], "conds": []}
        for _ in range(rng.randint(1, row["stances"])):
            p["for" if rng.random() < 0.6 else "against"].append(order.pop())
        for _ in range(rng.randint(0, row["conds"])):
            if not order:
                break
            a = order.pop()
            need = [[m, m in p["for"] or (m not in p["against"] and rng.random() < 0.7)]
                    for m in rng.sample([m for m in near if m != a], rng.randint(1, row["needs"]))]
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
    if "standing" in row:
        data["standing"] = [[[m, rng.random() < 0.5, rng.random() < row["binding"]] for m in sorted(rng.sample(range(k), row["standing"]))] for _ in data["guilds"]]
        data["mandates"] = [[[m, rng.random() < 0.5] for m in sorted(rng.sample(range(k), row["mandates"]))] for _ in data["districts"]]
        data["ask"]["platform"] = sorted(set(_held(data)[data["people"].index(anchor)]["for"]) | extra)
    if row.get("trap"):
        for fixed in ({}, {must: True, mustnot: False}):
            top = _c_largest(data["people"], k, fixed, row["span"])
            if top is None or len(top) == _climb(data["people"], k, fixed):
                return None
    return data


def _climb(ps, k, fixed):
    """Size of the group where the obvious method ends: adopt each measure that more stakeholders favour than oppose,
    then change one measure at a time for as long as the group that endorses the platform grows."""
    plat = [fixed.get(m, sum(m in p["for"] for p in ps) > sum(m in p["against"] for p in ps)) for m in range(k)]
    size = lambda pl: sum(_endorses(p, pl) for p in ps)
    here = size(plat)
    while True:
        there, m = max((size(plat[:m] + [not plat[m]] + plat[m + 1:]), m) for m in range(k) if m not in fixed)
        if there <= here:
            return here
        plat[m], here = not plat[m], there


def _held(data):
    """Solver's view of the stakeholders: what each one holds once standing positions and mandates are laid under
    (binding ones over) the own record. Without standing positions it is the record itself."""
    if "standing" not in data:
        return data["people"]
    out = []
    for p in data["people"]:
        guild = data["standing"][p["guild"]]
        side = dict([[m, want] for m, want in data["mandates"][p["district"]]] + [[m, want] for m, want, binding in guild if not binding]
                    + [[m, True] for m in p["for"]] + [[m, False] for m in p["against"]] + [[c["if"], None] for c in p["conds"]]
                    + [[m, want] for m, want, binding in guild if binding])  # later entries replace earlier ones
        out.append({"district": p["district"], "for": [m for m in sorted(side) if side[m] is True], "against": [m for m in sorted(side) if side[m] is False],
                    "conds": [c for c in p["conds"] if side[c["if"]] is None]})
    return out


def _still_in(p, i, chosen):
    """After deciding measure i (chosen[i] is True for adopt), can p still endorse?"""
    if (i in p["for"] and not chosen[i]) or (i in p["against"] and chosen[i]):
        return False
    for c in p["conds"]:
        if max([c["if"]] + [m for m, _ in c["need"]]) == i and chosen[c["if"]] and any(chosen[m] != want for m, want in c["need"]):
            return False
    return True


def _s_largest(ps, k, fixed):
    """The largest group that endorses one platform, or None when it is not the only one of its size. Depth-first over
    the measures, the stakeholders still in kept as a bit mask. A branch is dropped when those whose whole line is
    decided, plus the most that each later measure could still bring in, fall short of the best group found."""
    ends, out, conds = [0] * k, [[0, 0] for _ in range(k)], [[] for _ in range(k)]
    for n, p in enumerate(ps):
        ends[max(p["for"] + p["against"] + [m for c in p["conds"] for m in [c["if"]] + [x for x, _ in c["need"]]])] |= 1 << n
        for m in p["for"]:
            out[m][False] |= 1 << n
        for m in p["against"]:
            out[m][True] |= 1 << n
        for c in p["conds"]:
            conds[max([c["if"]] + [x for x, _ in c["need"]])].append((1 << n, c))

    def decide(i, alive, chosen):  # who is still in once measure i is decided
        alive &= ~out[i][chosen[i]]
        for bit, c in conds[i]:
            if alive & bit and chosen[c["if"]] and any(chosen[m] != want for m, want in c["need"]):
                alive &= ~bit
        return alive

    more = []  # more[i]: the most stakeholders whose line ends at measure i that any setting of the measures they name keeps in
    for i in range(k):
        lo = min([m for n, p in enumerate(ps) if ends[i] >> n & 1 for m in p["for"] + p["against"] + [c["if"] for c in p["conds"]] + [x for c in p["conds"] for x, _ in c["need"]]], default=i)
        best = 0
        for setting in itertools.product(*[[fixed[m]] if m in fixed else [True, False] for m in range(lo, i + 1)]):
            chosen, alive = dict(zip(range(lo, i + 1), setting)), ends[i]
            for m in range(lo, i + 1):
                alive = decide(m, alive, chosen)
            best = max(best, alive.bit_count())
        more.append(best)
    later = [sum(more[i + 1:]) for i in range(k)]
    done = [sum(ends[:i + 1]) for i in range(k)]
    best, groups = [1], set()

    def go(i, alive, chosen):
        if i == k:
            if alive.bit_count() > best[0]:
                best[0] = alive.bit_count()
                groups.clear()
            groups.add(alive)
            return
        kids = []
        for adopt in ([fixed[i]] if i in fixed else [True, False]):
            left = decide(i, alive, chosen + [adopt])
            kids.append(((left & done[i]).bit_count() + later[i], adopt, left))
        for bound, adopt, left in sorted(kids, reverse=True):
            if bound >= best[0]:
                go(i + 1, left, chosen + [adopt])

    go(0, (1 << len(ps)) - 1, [])
    return [n + 1 for n in range(len(ps)) if min(groups) >> n & 1] if len(groups) == 1 else None


def solve(data):
    """Stakeholders by their numbers in the list. None when a largest group is empty or not the only one of its size."""
    ps, k, ask = _held(data), len(data["measures"]), data["ask"]
    if "span" in LEVELS[data["level"]]:
        free, bound = _s_largest(ps, k, {}), _s_largest(ps, k, {ask["must"]: True, ask["mustnot"]: False})
        return None if free is None or bound is None else [[free], [bound]]
    index = defaultdict(list)
    for n, p in enumerate(ps, 1):
        for m in p["for"]:
            index["district", p["district"], m].append(n)
            for x in p["against"]:
                index["pair", m, x].append(n)
    plat = set(ask["platform"])
    c = [n for n, p in enumerate(ps, 1) if set(p["for"]) <= plat and not plat & set(p["against"])
         and all(c["if"] not in plat or all((m in plat) == want for m, want in c["need"]) for c in p["conds"])]

    def largest(fixed):
        best, groups = 1, set()

        def go(i, alive, chosen):
            nonlocal best
            if len(alive) < best:
                return
            if i == k:
                if len(alive) > best:
                    best = len(alive)
                    groups.clear()
                groups.add(tuple(alive))
                return
            for adopt in ([fixed[i]] if i in fixed else [True, False]):
                chosen.append(adopt)
                go(i + 1, [n for n in alive if _still_in(ps[n - 1], i, chosen)], chosen)
                chosen.pop()

        go(0, list(range(1, len(ps) + 1)), [])
        return list(groups.pop()) if len(groups) == 1 else None

    free, bound = largest({}), largest({ask["must"]: True, ask["mustnot"]: False})
    if free is None or bound is None:
        return None
    return [[index["district", ask["district"], ask["m1"]], index["pair", ask["m1"], ask["m2"]], c], [free, bound]]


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


def _c_record(data, p):
    """Checker's view of one stakeholder under standing positions and mandates: measure by measure, the first rule that speaks."""
    held = {"district": p["district"], "for": [], "against": [], "conds": []}
    for m in range(len(data["measures"])):
        guild = [[want, binding] for x, want, binding in data["standing"][p["guild"]] if x == m]
        mine = [c for c in p["conds"] if c["if"] == m]
        if guild and guild[0][1]:
            held["for" if guild[0][0] else "against"].append(m)
        elif m in p["for"] or m in p["against"]:
            held["for" if m in p["for"] else "against"].append(m)
        elif mine:
            held["conds"] += mine
        elif guild:
            held["for" if guild[0][0] else "against"].append(m)
        else:
            for x, want in data["mandates"][p["district"]]:
                if x == m:
                    held["for" if want else "against"].append(m)
    return held


def _c_largest(ps, k, fixed, span):
    """Checker where there are too many platforms to enumerate and every line names only measures within `span`
    neighbouring ones: one pass over the measures, keeping for every setting of the last span-1 of them the most
    endorsers among the stakeholders whose lines end there or earlier, and (as bit masks) up to two groups of that size,
    which is enough to tell whether the largest group is the only one. A stakeholder is counted at the last measure named."""
    ends = [[] for _ in range(k)]
    for n, p in enumerate(ps):
        ends[max(p["for"] + p["against"] + [c["if"] for c in p["conds"]] + [m for c in p["conds"] for m, _ in c["need"]])].append(n)
    states = {(): (0, {0})}
    for i in range(k):
        new = {}
        for tail, (size, groups) in states.items():
            for adopt in ([fixed[i]] if i in fixed else [True, False]):
                recent = tail + (adopt,)
                platform = dict(zip(range(i + 1 - len(recent), i + 1), recent))
                mask = sum(1 << n for n in ends[i] if _endorses(ps[n], platform))
                key, total = recent[1 - span:], size + len([n for n in ends[i] if mask >> n & 1])
                if key not in new or total > new[key][0]:
                    new[key] = (total, set())
                if total == new[key][0]:
                    new[key][1].update(sorted(g | mask for g in groups)[:2])
        states = new
    best = max(size for size, _ in states.values())
    groups = set().union(*[groups for size, groups in states.values() if size == best])
    return [n + 1 for n in range(len(ps)) if min(groups) >> n & 1] if best and len(groups) == 1 else None


def check(data):
    ps, k, ask = data["people"], len(data["measures"]), data["ask"]
    if "span" in LEVELS[data["level"]]:
        both = [_c_largest(ps, k, fixed, LEVELS[data["level"]]["span"]) for fixed in ({}, {ask["must"]: True, ask["mustnot"]: False})]
        return None if None in both else [[both[0]], [both[1]]]
    if "standing" in data:
        ps = [_c_record(data, p) for p in ps]
    a, b = [], []
    for n, p in enumerate(ps, 1):
        if ask["m1"] in p["for"]:
            if p["district"] == ask["district"]:
                a.append(n)
            if ask["m2"] in p["against"]:
                b.append(n)
    group = {pl: [n for n, p in enumerate(ps, 1) if _endorses(p, pl)] for pl in itertools.product([True, False], repeat=k)}
    both = []
    for groups in (list(group.values()), [g for pl, g in group.items() if pl[ask["must"]] and not pl[ask["mustnot"]]]):
        top = max(groups, key=len)
        if not top or any(len(g) == len(top) and g != top for g in groups):
            return None
        both.append(top)
    return [[a, b, group[tuple(m in ask["platform"] for m in range(k))]], both]


def render(data):
    w, ms = data["words"], data["measures"]
    has_conds = any(p["conds"] for p in data["people"])
    rules = ("A platform adopts any of the measures, possibly all or none, and rejects all the others. A stakeholder endorses a platform when it adopts "
             f"every measure the stakeholder {w['sup']} and rejects every measure the stakeholder {w['opp']}")
    if has_conds:
        rules += (", and breaks none of the stakeholder's conditions. A condition on a measure X is broken only by a platform that adopts X "
                  "while something the condition requires does not hold; a condition is not support for X")
    rules += ". Measures a stakeholder does not mention do not affect that stakeholder."
    lines = [f"The {data['body']} of {data['polity']} is weighing {len(ms)} measures: {listing(ms)}.", "", rules, ""]
    if "standing" in data:
        stand = lambda rows: "; ".join(f"{w['sup'] if r[1] else w['opp']} {ms[r[0]]}" + (" (binding)" if r[2:] == [True] else "") for r in rows)
        binding, mandates = any(b for rows in data["standing"] for _, _, b in rows), any(data["mandates"])
        lines += ["Standing positions. A stakeholder's own line covers a measure when it states a position on that measure or a condition on accepting it "
                  "(the measure accepted, not the measures the condition requires). On a measure the own line does not cover, the stakeholder takes the "
                  "standing position of their guild, if the guild has one on that measure" + ("; failing that, the mandate of their district, if it has one" if mandates else "")
                  + ". On a measure the own line covers, only the own line counts"
                  + (", except that a standing position marked binding replaces everything the member's own line says about that measure, a condition on accepting it included" if binding else "")
                  + f". Throughout, what a stakeholder {w['sup']} and {w['opp']} is what the stakeholder holds under these rules, so a measure the own line does not mention still affects a stakeholder who takes a position on it.", "",
                  "Standing positions of the guilds:"] + [f"- {g}: {stand(rows)}." for g, rows in zip(data["guilds"], data["standing"])]
        if mandates:
            lines += ["Mandates of the districts:"] + [f"- {d}: {stand(rows)}." for d, rows in zip(data["districts"], data["mandates"])]
        lines.append("")
    lines.append(f"Commitments of the {len(data['people'])} stakeholders (name, district, guild):")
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
    numbers = "Give each answer as a list of stakeholder numbers (the numbers that start the lines above)"
    says, count = "does the record say", "count only positions stated outright"
    if "standing" in data:
        says, count = "is it the case under the rules", "count the positions stakeholders hold under the rules, whether from their own line or not; a condition is not a position"
    q1 = (f"Question. (a) For which stakeholders from the {data['districts'][ask['district']]} district {says} that the stakeholder {w['sup']} {ms[ask['m1']]}? "
          f"(b) For which stakeholders, from any district, {says} that the stakeholder {w['sup']} {ms[ask['m1']]} and {w['opp']} {ms[ask['m2']]}? "
          f"(c) Which stakeholders endorse the platform that {platform}?\n"
          f"For (a) and (b) {count}. " + numbers + ", or an empty list if there is nobody.\n"
          'End with a last line in exactly this form: FINAL: {"a": [<stakeholder number>, ...], "b": [...], "c": [...]}')
    q2 = ("Question. (a) Over all possible platforms, which stakeholders make up the largest group that endorses one and the same platform? "
          f"(b) Which stakeholders make up the largest group that endorses one and the same platform, if that platform must adopt {ms[ask['must']]} and must reject {ms[ask['mustnot']]}?\n"
          "In each case exactly one group is the largest. " + numbers + ".\n"
          'End with a last line in exactly this form: FINAL: {"a": [<stakeholder number>, ...], "b": [...]}')
    whole = LEVELS[data["level"]].get("whole", False)
    if "span" in LEVELS[data["level"]]:  # the largest coalition, asked twice
        ask1, ask2 = q2.split("\n")[0][len("Question. (a) "):].split(" (b) ")
        tail = f"Exactly one group is the largest. Give it as a list of stakeholder numbers (the numbers that start the lines above).\nEnd with a last line in exactly this form: FINAL: {{\"a\": [<stakeholder number>, ...]}}"
        q1, q2 = f"Question. {ask1}\n{tail}", f"Question. {ask2}\n{tail}"
    return [{"q": q, "answer": a, "whole": whole, "final": json.dumps(dict(zip("abc", a)))} for q, a in ((q1, answer[0]), (q2, answer[1]))]


def make(seed, level):
    data, answer, rejected = build("aggregation", seed, level, _draw, solve, check)
    return {"text": render(data), "questions": _questions(data, answer), "rejected": rejected, "data": data}


def score(question, final):
    """Fraction of the sub-answers (lists of stakeholder numbers, in any order) that are exactly right; where the
    level's row says `whole`, 1 only when all of them are."""
    o = obj(final)
    units = [same(get(o, k), {"anyorder": v}) for k, v in zip("abc", question["answer"])]
    return float(all(units)) if question["whole"] else fraction(units)
