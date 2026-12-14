"""incentives: one party pays another for results it can only measure, and the other is of kinds it cannot tell apart.

Each unit of the paid party takes the course that leaves it the most under the scheme on offer, so a scheme that
pays for the measured result can buy courses that look good and do little. First answer: the paying party's net
under each scheme. Second: the best scheme (or none, if all lose), and every scheme that is gamed. In most
scenarios the plain pay-per-measured-point scheme is not the best one. Solver: a pay table per scheme and one
choice per kind. Checker: unit by unit, with the pay rules written out again from their wording.
"""
import json
import sys

from civicreason.common import fraction, get, obj, same, same_set
from civicreason.dilemmas import covertext, engine

NAME = "incentives"
# One row per level. size: kinds of unit. depth: courses open to a unit (the first is always "do nothing") and
# the schemes compared; plain: the share of scenarios in which paying per measured point is the best scheme. With
# `places`, a course has room for a stated number of units and the units choose one after another, kind by kind, so
# that what a unit takes depends on what the units before it took.
LEVELS = {
    1: dict(kinds=2, courses=3, schemes=["rate", "bonus", "cap"], plain=0.3),
    2: dict(kinds=2, courses=4, schemes=["rate", "bonus", "cap"], plain=0.3),
    3: dict(kinds=3, courses=4, schemes=["rate", "bonus", "inspect"], plain=0.3),
    4: dict(kinds=4, courses=6, schemes=["rate", "bonus", "cap", "inspect", "bonus"], plain=0.2),
    5: dict(kinds=6, courses=8, schemes=["rate", "bonus", "cap", "inspect", "bonus", "cap", "inspect"], plain=0.15),
    6: dict(kinds=8, courses=10, schemes=["rate", "bonus", "cap", "inspect", "bonus", "cap", "inspect", "bonus"], plain=0.15, places=True),
    7: dict(kinds=14, courses=16, schemes=["rate", "bonus", "cap", "inspect", "bonus", "cap", "inspect", "bonus"], plain=0.15, places=True),
}
# from level 8 only the second question is asked, and the other question is the search (engine.cover_question)
LEVELS.update({8: dict(LEVELS[5], kinds=4, courses=6, places=True), 9: dict(LEVELS[5], kinds=5, courses=7, places=True), 10: dict(LEVELS[5], kinds=6, courses=8, places=True)})
# who offers the measures of the search question, and why every party must gain
LEAD = ("Whatever scheme is offered, the paying party can also fund the support measures below, which change nothing stated above. Each adds to what "
        "the parties it names come away with, and the arrangement lasts only if every party gains what it has said it needs.")
_COURSES = "PQRSTUVWXYZJKLMN"


def draw(rng, level, arch):
    row = LEVELS[level]
    w = engine.frame(rng, arch, 2, len(row["schemes"]))
    kinds, n = row["kinds"], row["courses"] - 1
    looks = [i < max(1, n // 2) for i in range(n)]  # courses that look good and do little; the rest do about what they show
    rng.shuffle(looks)
    courses = [{"measured": 0, "benefit": 0, "cost": [0] * kinds}]
    for hollow in looks:
        m = rng.randint(4, 10) if hollow else rng.randint(2, 8)
        b = rng.randint(0, 3) if hollow else 2 * m + rng.randint(0, 4)  # a sound course is worth about twice what it shows
        courses.append({"measured": m, "benefit": b, "cost": [rng.randint(1, 4 if hollow else 2 * m + 1) for _ in range(kinds)]})
    schemes = []
    for kind in row["schemes"][:1] + rng.sample(row["schemes"][1:], len(row["schemes"]) - 1):  # scheme 1 is always the plain rate
        s = {"kind": kind, "rate": rng.randint(1, 2), "at": rng.randint(3, 8), "sum": rng.randint(4, 14), "fee": rng.randint(1, 2) if kind == "inspect" else 0}
        schemes.append(s)
    w.update(counts=[rng.randint(2, 6) for _ in range(kinds)], courses=courses, schemes=schemes)
    if row.get("places"):
        for c in courses[1:]:
            c["places"] = rng.randint(2, sum(w["counts"]) // 4)
    s = solve(w)
    if s is None or (s["best"] == 1) != (arch["lot"] < row["plain"]) or (s["best"] == 0 and rng.random() < 0.8) or len(s["gamed"]) == len(schemes):
        return None
    if (not s["gamed"] or 0 in s["net"]) and rng.random() < 0.9:
        return None  # "no scheme is gamed" and a scheme that nets exactly nothing may occur, but rarely: they are what answering with nothing says
    if len(s["gamed"]) == len(schemes) - 1 and s["best"] not in s["gamed"] and rng.random() < 0.8:
        return None  # "every scheme but the best is gamed" is not to be the usual answer
    return w


def _pay(s, course):
    m, kind = course["measured"], s["kind"]
    if kind == "bonus":
        return s["sum"] if m >= s["at"] else 0
    if kind == "inspect" and course["benefit"] < m:
        return 0
    return s["rate"] * (min(m, s["at"]) if kind == "cap" else m)


def solve(w):
    nets, gamed = [], []
    for i, s in enumerate(w["schemes"], 1):
        pays = [_pay(s, c) for c in w["courses"]]
        net = -s["fee"] * sum(w["counts"])
        room = [c.get("places", sum(w["counts"])) for c in w["courses"]]
        for k, count in enumerate(w["counts"]):
            for pick in sorted(range(len(pays)), key=lambda c: (w["courses"][c]["cost"][k] - pays[c], c)):  # the courses as this kind ranks them
                take = min(count, room[pick])
                room[pick], count = room[pick] - take, count - take
                net += take * (w["courses"][pick]["benefit"] - pays[pick])
                if take and pays[pick] > w["courses"][pick]["benefit"] and i not in gamed:
                    gamed.append(i)
        nets.append(net)
    top = max(nets)
    if nets.count(top) > 1 or top == 0:
        return None
    return {"net": nets, "best": nets.index(top) + 1 if top > 0 else 0, "gamed": gamed}


def _c_pay(s, course):
    """The pay rules as worded, one measured point at a time."""
    points = range(1, course["measured"] + 1)
    if s["kind"] == "rate":
        return sum(s["rate"] for _ in points)
    if s["kind"] == "bonus":
        return [0, s["sum"]][any(p == s["at"] for p in points)]
    if s["kind"] == "cap":
        return sum(s["rate"] for p in points if p <= s["at"])
    return sum(s["rate"] for _ in points) if course["benefit"] >= course["measured"] else 0


def check(w):
    nets, gamed = [], set()
    for i, s in enumerate(w["schemes"], 1):
        net, taken = 0, [0] * len(w["courses"])
        for k, count in enumerate(w["counts"]):
            for _ in range(count):  # one unit at a time
                best, left = None, None
                for j, c in enumerate(w["courses"]):
                    if taken[j] == c.get("places"):
                        continue  # no room left
                    if left is None or _c_pay(s, c) - c["cost"][k] > left:
                        best, left = c, _c_pay(s, c) - c["cost"][k]
                taken[w["courses"].index(best)] += 1
                net += best["benefit"] - _c_pay(s, best) - s["fee"]
                if _c_pay(s, best) > best["benefit"]:
                    gamed.add(i)
        nets.append(net)
    winners = [i for i, x in enumerate(nets, 1) if x == max(nets)]
    if len(winners) > 1 or max(nets) == 0:
        return None
    return {"net": nets, "best": winners[0] if max(nets) > 0 else 0, "gamed": sorted(gamed)}


def _scheme(w, s, payer):
    r, at = s["rate"], s["at"]
    if s["kind"] == "rate":
        return f"pays each unit {r} for every point of its measured result."
    if s["kind"] == "bonus":
        return f"pays each unit {s['sum']} if its measured result is {at} or more, and nothing otherwise."
    if s["kind"] == "cap":
        return f"pays each unit {r} for every point of its measured result, counting no more than {at} points."
    return (f"pays each unit {r} for every point of its measured result, but nothing for a course whose real benefit is below its measured result; "
            f"the inspections this takes cost {payer} {s['fee']} for every unit, whatever course it takes.")


def render(w):
    payer, paid = (a["name"] for a in w["actors"])
    kinds = [f"K{k + 1}" for k in range(len(w["counts"]))]
    lines = engine.intro(w, positions=False)
    lines += ["", f"{payer} wants results from {paid} and offers to pay for them. {paid} is made up of {sum(w['counts'])} units of {len(kinds)} kinds: "
              + ", ".join(f"{c} of kind {k}" for k, c in zip(kinds, w["counts"])) + f". {payer} cannot tell the kinds apart, so the same scheme applies to every unit.",
              "", f"Each unit takes exactly one course. {payer} sees only a course's measured result; what {payer} gains from it is its real benefit. A course "
              "costs a unit an amount that depends on the unit's kind."]
    for letter, c in zip(_COURSES, w["courses"]):
        costs = ", ".join(f"{k} {x}" for k, x in zip(kinds, c["cost"]))
        room = f"; room for {c['places']} units" if "places" in c else ""
        lines.append(f"{letter}. Measured result {c['measured']}, real benefit {c['benefit']}; cost to a unit: {costs}{room}." if c["measured"] else
                     f"{letter}. Do nothing: measured result 0, real benefit 0, no cost" + (", room for every unit." if "places" in w["courses"][1] else "."))
    lines += ["", "Schemes. Exactly one is offered."]
    lines += [f"{i}. {name[0].upper() + name[1:]} ({w['gloss'][i - 1]}). As drafted here, {payer} {_scheme(w, s, payer)}" for i, (name, s) in enumerate(zip(w["levers"], w["schemes"]), 1)]
    how = ("The units choose one after another: every unit of kind K1 first, then every unit of K2, and so on. Each unit takes, among the courses that still "
           "have room, the one" if "places" in w["courses"][1] else "Each unit takes the course")
    lines += ["", f"{how} that leaves it the most: its pay minus its cost. If courses tie for a unit, it takes the one listed first.",
              f"{payer}'s net under a scheme is the real benefit of every unit's course, added up, minus everything {payer} pays out under the scheme."]
    return "\n".join(lines)


def questions(w, ans):
    payer = w["actors"][0]["name"]
    ids = [str(i) for i in range(1, len(w["schemes"]) + 1)]
    q1 = (f"Question. For each scheme, what is {payer}'s net?\n"
          "End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{i}": <integer>' for i in ids) + "}")
    q2 = (f"Question. (a) Which scheme gives {payer} the highest net, and what is that net? Answer [0, 0] if no scheme gives a net above 0, which is "
          "what offering nothing gives. (b) A scheme is gamed if under it at least one unit is paid more than the real benefit of the course it takes. "
          "Which schemes are gamed? Give every one; there may be none.\n"
          'End with a last line in exactly this form: FINAL: {"best": [<scheme number>, <its net>], "gamed": [<scheme number>, ...]}')
    a1 = dict(zip(ids, ans["net"]))
    a2 = {"best": [ans["best"], ans["net"][ans["best"] - 1] if ans["best"] else 0], "gamed": ans["gamed"]}
    return [{"q": q1, "answer": a1, "final": json.dumps(a1)}, {"q": q2, "answer": dict(a2, schemes=len(ids)), "final": json.dumps(a2)}]["cover" in w:]


def score(question, final):
    """Nets: fraction of schemes exactly right. Second question: half for the best scheme with its net, half for exactly the right set of gamed schemes."""
    if "inst" in question:
        return covertext.score(question, final)
    o, a = obj(final), question["answer"]
    if "best" not in a:
        return fraction(same(get(o, k), v) for k, v in a.items())
    return fraction([same(get(o, "best"), a["best"]), same_set(get(o, "gamed"), a["gamed"])])


def baseline(q, kind, rng):
    a = q["answer"]
    if "best" not in a or kind != "random":
        return None
    ids = list(range(1, a["schemes"] + 1))
    return {"best": [rng.choice(ids), rng.randint(0, 2 * a["best"][1] + 2)], "gamed": rng.sample(ids, rng.randint(0, len(ids)))}


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
