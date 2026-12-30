"""procedure: trace a bill through ordered amendments, quorum, floor votes, veto and override.

Members sit in factions that vote as one, so tallies are sums of a few small numbers and the work is in the
order of events. Solver: one forward pass with faction arithmetic. Checker: expands every seat into a member,
tries every subset of amendments as the adopted set and keeps the one consistent with the votes it implies.
From level 8 the question is in which order the chair should put the amendments for the bill to leave the committee
with a stated text. Solver: from the full agenda down, the number of ways to finish from a given set of amendments
already put and a given text, with faction arithmetic. Checker: from the bill as introduced up, the number of ways to
reach every set and text, member by member.
"""
import itertools
import json
import math
from collections import Counter

from civicreason.common import MISSING, OUTLOOKS, build, fraction, get, listing, obj, plain, same, words

# One row per level; a new level is a new row. size: members, in `factions` voting blocs. depth: amendments in
# order, bill terms they change, a second chamber, a committee stage, absences with quorum, veto and override,
# amendments put only if an earlier one was (not) adopted, factions that abstain, pacts between factions.
# Every level has a committee: with the amendments and the passage decided by the same members, a bill that took
# an amendment could never be defeated. The two hardest levels are long as well as deep: 120 and 240 members, in
# more factions of the same small size.
# The outcome is set by the seed, in rotation through the outcomes the level allows (`outcomes` below), so any run
# of consecutive seeds has them in equal numbers.
# whole: the item counts only when every sub-answer is right (level 1, where one tally alone is one of a few).
# Levels 6 and 7 make every step depend on the whole history: `relative` (share of amendments that raise or lower a
# term by an amount, so the bill is the sum of what was adopted), `both` (share of conditional amendments that
# depend on two earlier ones), `only_if` (share of amendments that are conditional; 0.4 below level 6), `chain` (a
# pact partner's own pact binds too, and so on down the line), `walk` (share of factions that leave the committee
# for good once an amendment they voted No on is adopted, which changes every later tally and can end the quorum),
# `waiver` (share of factions with a second way to a Yes, "failing that, if C", half of them with an exception of
# its own, "unless D").
# `fold`: the override count is part of each chamber's sub-answer, where at lower levels it is a sub-answer of its
# own that is null without a veto, which a blind guess gets right.
# Levels 8 to 10 (`order`) leave the order of the amendments to the committee's chair and ask for an order after
# which the bill reads as stated: 9, 11 and 13 amendments, so 362,880, about 4 * 10^7 and about 6 * 10^9 orders.
# Conditional amendments and walk-outs are left out there, since both would refer to the order asked for. A stated
# text is one of the six that the fewest orders lead to, each at most one order in 200, and a draw is used only if the obvious method does not reach
# it (start from the order listed and swap two amendments for as long as that brings more terms to the stated values).
LEVELS = {
    1: dict(members=7, factions=3, amendments=3, params=1, chambers=1, committee=True, absences=False, veto=False, conditional=False, abstain=False, pact=False, whole=True),
    2: dict(members=20, factions=4, amendments=4, params=2, chambers=1, committee=True, absences=True, veto=False, conditional=False, abstain=False, pact=False),
    3: dict(members=60, factions=6, amendments=5, params=2, chambers=2, committee=True, absences=True, veto=True, conditional=False, abstain=False, pact=False),
    4: dict(members=120, factions=16, amendments=6, params=3, chambers=2, committee=True, absences=True, veto=True, conditional=True, abstain=True, pact=False),
    5: dict(members=240, factions=40, amendments=8, params=3, chambers=2, committee=True, absences=True, veto=True, conditional=True, abstain=True, pact=True),
    6: dict(members=300, factions=50, amendments=16, params=4, chambers=2, committee=True, absences=True, veto=True, conditional=True, abstain=True, pact=True,
            relative=0.5, both=0.5, only_if=0.3, chain=True, walk=0.2, waiver=0.3, fold=True),
    7: dict(members=400, factions=64, amendments=24, params=5, chambers=2, committee=True, absences=True, veto=True, conditional=True, abstain=True, pact=True,
            relative=0.6, both=0.6, only_if=0.3, chain=True, walk=0.3, waiver=0.5, fold=True),
}
for _level, _amendments in ((8, 9), (9, 11), (10, 13)):
    LEVELS[_level] = dict(LEVELS[7], amendments=_amendments, conditional=False, walk=0, order=True)
_PARAMS = [(["levy rate", "toll rate", "tithe rate"], list(range(3, 16))),
           (["exemption threshold", "relief threshold"], list(range(10, 100, 10))),
           (["term in years", "sunset period in years"], list(range(2, 11))),
           (["number of inspectors", "number of assessors"], list(range(4, 25, 2))),
           (["fine in marks", "penalty in marks"], list(range(50, 550, 50)))]
_LOWER = ["Commons", "Lower Hall", "House of Wards"]
_UPPER = ["Elder Hall", "Upper Bench", "House of Stewards"]
_EXEC = ["Warden", "Protector", "High Steward"]
_KEYS = ["lower", "upper"]


def _split(rng, total, parts):
    cuts = [0] + sorted(rng.sample(range(1, total), parts - 1)) + [total]
    return [b - a for a, b in zip(cuts, cuts[1:])]


def outcomes(level):
    row = LEVELS[level]
    return ["enacted", "defeated"] + ["lapsed"] * row["absences"] + ["vetoed", "enacted over veto"] * row["veto"]


def _draw(rng, level, want):
    row = LEVELS[level]
    nf, two = row["factions"], row["chambers"] == 2
    lower = round(row["members"] * 0.6) if two else row["members"]
    params = [{"name": rng.choice(names), "domain": domain, "value": rng.choice(domain)} for names, domain in _PARAMS[:row["params"]]]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "lower": rng.choice(_LOWER), "upper": rng.choice(_UPPER), "executive": rng.choice(_EXEC),
            "chambers": row["chambers"], "committee": row["committee"], "params": [{"name": p["name"], "value": p["value"]} for p in params],
            "amendments": [], "factions": [], "veto": None}
    if row.get("chain"):
        data["chain"] = True
    in_play = [{p["value"]} for p in params]
    span = [[p["value"], p["value"]] for p in params]  # the lowest and highest value any set of adopted amendments can give a term
    for i in range(row["amendments"]):
        k = rng.choice([k for k, p in enumerate(params) if len(in_play[k]) < len(p["domain"])])
        value = rng.choice([v for v in params[k]["domain"] if v not in in_play[k]])  # no amendment repeats another or restates the bill
        in_play[k].add(value)
        needs = [rng.randrange(i), rng.random() < 0.5] if row["conditional"] and i and rng.random() < row.get("only_if", 0.4) else None
        data["amendments"].append({"param": k, "value": value, "needs": needs})
        if needs and i > 1 and row.get("both") and rng.random() < row["both"]:
            data["amendments"][-1]["needs2"] = [rng.choice([j for j in range(i) if j != needs[0]]), rng.random() < 0.5]
        domain = params[k]["domain"]
        step = domain[1] - domain[0]
        moves = [d for d in (-2 * step, -step, step, 2 * step) if domain[0] <= span[k][0] + min(0, d) and span[k][1] + max(0, d) <= domain[-1]]
        if row.get("relative") and moves and rng.random() < row["relative"]:
            delta = data["amendments"][-1]["delta"] = rng.choice(moves)
            del data["amendments"][-1]["value"]
            span[k] = [span[k][0] + min(0, delta), span[k][1] + max(0, delta)]
        else:
            span[k] = [min(span[k][0], value), max(span[k][1], value)]

    def cond():
        k = rng.randrange(len(params))
        return [k, rng.choice(["max", "min"]), rng.choice(sorted(in_play[k]))]

    seats = list(zip(_split(rng, lower, nf), _split(rng, row["members"] - lower, nf) if two else [0] * nf))
    for name, (lo, up) in zip(words(rng, nf), seats):
        f = {"name": f"the {name} {rng.choice(OUTLOOKS)}", "seats": [lo, up], "committee": rng.randint(0, min(2, lo)) if row["committee"] else 0,
             "conds": [], "else": "abstain" if row["abstain"] and rng.random() < 0.3 else "no", "pact": None, "away": {}}
        for c in [cond() for _ in range(rng.randint(1, min(2, len(params))) if rng.random() < 0.85 else 0)]:
            if c[0] not in [k for k, _, _ in f["conds"]]:
                f["conds"].append(c)
        if row.get("walk") and f["conds"] and f["else"] == "no" and f["committee"] and rng.random() < row["walk"]:
            f["walks"] = True
        if row.get("waiver") and f["conds"] and rng.random() < row["waiver"]:
            f["unless"] = cond()
            if rng.random() < 0.5:
                f["but"] = cond()
        if row["absences"]:
            bodies = {"amend": f["committee"] if row["committee"] else lo, "floor0": lo, "floor1": up, "over0": lo if row["veto"] else 0, "over1": up if row["veto"] else 0}
            for sitting, size in bodies.items():
                if size and rng.random() < 0.3:
                    f["away"][sitting] = size if rng.random() < 0.15 else rng.randint(1, min(2, size))
        data["factions"].append(f)
    if row["committee"] and sum(f["committee"] for f in data["factions"]) < 3:
        return None
    if row["pact"]:
        for i, f in enumerate(data["factions"]):
            if rng.random() < 0.3:
                partners = [j for j in range(i if row.get("chain") else nf) if j != i]  # in a chain of pacts a partner comes earlier in the list
                if partners:
                    f["pact"] = rng.choice(partners)
    if row["veto"]:
        data["veto"] = {"signs_if": cond(), "override": rng.choice([[1, 2], [3, 5], [2, 3]])}
    if want == "lapsed":  # a walk-out: whole factions stay away from one floor sitting until it has no quorum
        sitting = rng.randrange(row["chambers"])
        seats = [f["seats"][sitting] for f in data["factions"]]
        for i in rng.sample(range(nf), nf):
            if 2 * sum(n - f["away"].get(f"floor{sitting}", 0) for n, f in zip(seats, data["factions"])) <= sum(seats):
                break
            data["factions"][i]["away"][f"floor{sitting}"] = seats[i]
    if row.get("order"):
        _, _, present, seats = _s_tally(data, [p["value"] for p in data["params"]], "committee", "amend")
        ends = _c_ends(data) if 2 * present > seats else {}
        rare = sorted(ends, key=lambda text: (ends[text], text))[:6]  # the texts that the fewest orders lead to
        if len(rare) < 6 or 200 * ends[rare[-1]] > math.factorial(row["amendments"]) or any(not domain[0] <= v <= domain[-1] for text in ends for v, (_, domain) in zip(text, _PARAMS)):
            return None
        data["targets"] = [list(text) for text in rng.sample(rare, 2)]
        return None if any(_swapped(data, target) for target in data["targets"]) else data
    (votes, _), (_, _, outcome) = solve(data)
    if not any(v and v[0] > v[1] for v in votes) or not any(v and v[0] <= v[1] for v in votes):
        return None  # an amendment stage where everything carries, or nothing does, is not used
    return data if outcome == want else None


def _apply(text, amendment):
    return [(v + amendment["delta"] if "delta" in amendment else amendment["value"]) if k == amendment["param"] else v for k, v in enumerate(text)]


# ---- solver: forward pass, faction by faction ----

def _s_vote(data, f, text):
    """True for Yes, False for No, None for an abstention."""
    holds = lambda c: text[c[0]] <= c[2] if c[1] == "max" else text[c[0]] >= c[2]
    bound, partner = [f], f["pact"]
    while partner is not None:  # the partner's rule; in a chain of pacts, the partner's partner's too, and so on
        bound.append(data["factions"][partner])
        partner = bound[-1]["pact"] if data.get("chain") else None
    if all(all(map(holds, g["conds"])) or ("unless" in g and holds(g["unless"]) and not ("but" in g and holds(g["but"]))) for g in bound):
        return True
    return False if f["else"] == "no" else None


def _s_tally(data, text, body, sitting, gone=()):
    """body is "committee", 0 or 1; `gone` are the factions that have walked out -> (yes, no, present, seats)."""
    yes = no = present = seats = 0
    for i, f in enumerate(data["factions"]):
        size = f["committee"] if body == "committee" else f["seats"][body]
        here = 0 if i in gone else size - f["away"].get(sitting, 0)
        vote = _s_vote(data, f, text)
        seats, present = seats + size, present + here
        if vote:
            yes += here
        elif vote is False:
            no += here
    return yes, no, present, seats


def _s_end(data, order):
    """The bill after the committee has dealt with the amendments in the given order (no conditions, no walk-outs)."""
    text = [p["value"] for p in data["params"]]
    for i in order:
        yes, no, _, _ = _s_tally(data, _apply(text, data["amendments"][i]), "committee", "amend")
        if yes > no:
            text = _apply(text, data["amendments"][i])
    return text


def _swapped(data, target):
    """Does the obvious method reach the target? From the order listed, the swap of two amendments that brings most
    terms to their target values, for as long as a swap brings more."""
    order = list(range(len(data["amendments"])))
    hits = lambda o: sum(a == b for a, b in zip(_s_end(data, o), target))
    while hits(order) < len(target):
        swaps = [order[:i] + [order[j]] + order[i + 1:j] + [order[i]] + order[j + 1:] for i, j in itertools.combinations(range(len(order)), 2)]
        best = max(swaps, key=hits)
        if hits(best) <= hits(order):
            return False
        order = best
    return True


def _s_orders(data, target):
    """-> [the number of orders after which the bill reads as the target, one of them]. ways(done, text): the number of
    ways to finish from the amendments already put (a bit each) and the text reached."""
    n, memo, after = len(data["amendments"]), {}, {}

    def step(text, i):
        if (text, i) not in after:
            trial = _apply(text, data["amendments"][i])
            yes, no, _, _ = _s_tally(data, trial, "committee", "amend")
            after[text, i] = tuple(trial) if yes > no else text
        return after[text, i]

    def ways(done, text):
        if done == 2 ** n - 1:
            return int(list(text) == target)
        if (done, text) not in memo:
            memo[done, text] = sum(ways(done | 1 << i, step(text, i)) for i in range(n) if not done >> i & 1)
        return memo[done, text]

    done, text, order = 0, tuple(p["value"] for p in data["params"]), []
    total = ways(done, text)
    while total and len(order) < n:
        i = next(i for i in range(n) if not done >> i & 1 and ways(done | 1 << i, step(text, i)))
        done, text, order = done | 1 << i, step(text, i), order + [i]
    return [total, order]


def solve(data):
    if "targets" in data:
        return [_s_orders(data, target)[0] for target in data["targets"]]
    text, votes, adopted, gone = [p["value"] for p in data["params"]], [], set(), set()
    body = "committee" if data["committee"] else 0
    for i, a in enumerate(data["amendments"]):
        _, _, present, seats = _s_tally(data, text, body, "amend", gone)
        if 2 * present <= seats or any((j in adopted) != want for j, want in filter(None, [a["needs"], a.get("needs2")])):
            votes.append(None)
            continue
        yes, no, _, _ = _s_tally(data, _apply(text, a), body, "amend", gone)
        votes.append([yes, no])
        if yes > no:
            text = _apply(text, a)
            adopted.add(i)
            gone |= {j for j, f in enumerate(data["factions"]) if f.get("walks") and _s_vote(data, f, text) is False}
    floors, outcome, override = [None] * data["chambers"], None, None
    for ch in range(data["chambers"]):
        yes, no, present, seats = _s_tally(data, text, ch, f"floor{ch}")
        if 2 * present <= seats:
            outcome = "lapsed"
            break
        floors[ch] = [yes, no]
        if yes <= no:
            outcome = "defeated"
            break
    if outcome is None:
        outcome = "enacted"
        if data["veto"]:
            k, op, v = data["veto"]["signs_if"]
            if not (text[k] <= v if op == "max" else text[k] >= v):
                num, den = data["veto"]["override"]
                again = [_s_tally(data, text, ch, f"over{ch}") for ch in range(data["chambers"])]
                override = [yes for yes, _, _, _ in again]
                outcome = "enacted over veto" if all(yes * den >= num * seats for yes, _, _, seats in again) else "vetoed"
    return [[votes, text], [floors, override, outcome]]


# ---- checker: one record per seat, every subset of amendments tried as the adopted set ----

def _members(data):
    out = []
    for f in data["factions"]:
        pacts, rules = [f["pact"]], [[f["conds"], f.get("unless"), f.get("but")]]  # the faction's own line, then those it is bound to
        for partner in pacts:
            if partner is not None:
                g = data["factions"][partner]
                rules.append([g["conds"], g.get("unless"), g.get("but")])
                if "chain" in data:
                    pacts.append(g["pact"])
        for ch in range(data["chambers"]):
            for k in range(f["seats"][ch]):
                amends = (k < f["committee"] if data["committee"] else True) and ch == 0
                away = {s for s, key in (("amend", "amend"), ("floor", f"floor{ch}"), ("over", f"over{ch}")) if k < f["away"].get(key, 0)}
                out.append({"chamber": ch, "amends": amends, "else": f["else"], "away": away if amends else away - {"amend"},
                            "walks": "walks" in f, "rules": rules})
    return out


def _c_yes(m, text):
    """Do the member's own faction's line, and the line of every faction it is bound to by pacts, say Yes to this text?"""
    def breaks(c):
        return text[c[0]] > c[2] if c[1] == "max" else text[c[0]] < c[2]

    for conds, unless, but in m["rules"]:
        if [c for c in conds if breaks(c)]:  # the first way to a Yes fails; is there a second, and is it open?
            if unless is None or breaks(unless) or (but is not None and not breaks(but)):
                return False
    return True


def _c_count(members, text, sitting, chamber=None):
    yes = no = present = seats = 0
    for m in members:
        if m["amends"] if sitting == "amend" else m["chamber"] == chamber:
            seats += 1
            if sitting in m["away"]:
                continue
            present += 1
            if _c_yes(m, text):
                yes += 1
            elif m["else"] == "no":
                no += 1
    return yes, no, present, seats


def _c_tree(data, members, start):
    """Every subset of amendments as the adopted set, tried as a tree: amendment by amendment, adopted or not, and a
    branch is dropped as soon as the votes it implies contradict it, which drops every subset that begins the same
    way. Members who walk out are followed one by one. -> every consistent [votes, text]."""
    found, amenders = [], [j for j, m in enumerate(members) if m["amends"]]

    def grow(i, text, adopted, votes, left):
        if i == len(data["amendments"]):
            found.append([votes, text])
            return
        a = data["amendments"][i]
        here = [j for j in amenders if "amend" not in members[j]["away"] and j not in left]
        put = len(here) * 2 > len(amenders)
        for j, want in ([a["needs"]] if a["needs"] else []) + ([a["needs2"]] if "needs2" in a else []):
            if (j in adopted) != want:
                put = False
        if not put:
            return grow(i + 1, text, adopted, votes + [None], left)
        trial, yes, no = _apply(text, a), [], []
        for j in here:
            if _c_yes(members[j], trial):
                yes.append(j)
            elif members[j]["else"] == "no":
                no.append(j)
        if len(yes) > len(no):  # the branch "not adopted" contradicts this vote
            grow(i + 1, trial, adopted + [i], votes + [[len(yes), len(no)]], left + [j for j in no if members[j]["walks"]])
        else:  # the branch "adopted" contradicts it
            grow(i + 1, text, adopted, votes + [[len(yes), len(no)]], left)

    grow(0, start, [], [], [])
    return found


def _c_ends(data):
    """-> {text of the bill after the committee stage: number of orders of the amendments that lead to it}. Layer by
    layer: after k amendments, the number of orders that reach each pair of (amendments put, text)."""
    amenders, carried = [m for m in _members(data) if m["amends"] and "amend" not in m["away"]], {}
    layer = {(frozenset(), tuple(p["value"] for p in data["params"])): 1}
    for _ in data["amendments"]:
        new = Counter()
        for (put, text), ways in layer.items():
            for i, a in enumerate(data["amendments"]):
                if i not in put:
                    trial = tuple(_apply(text, a))
                    if trial not in carried:
                        yes = sum(_c_yes(m, trial) for m in amenders)
                        carried[trial] = yes > sum(m["else"] == "no" and not _c_yes(m, trial) for m in amenders)
                    new[put | {i}, trial if carried[trial] else text] += ways
        layer = new
    ends = Counter()
    for (_, text), ways in layer.items():
        ends[text] += ways
    return dict(ends)


def check(data):
    if "targets" in data:
        ends = _c_ends(data)
        return [ends.get(tuple(target), 0) for target in data["targets"]]
    members, start, n = _members(data), [p["value"] for p in data["params"]], len(data["amendments"])
    _, _, present, seats = _c_count(members, start, "amend")
    quorate, found = present * 2 > seats, []
    if n > 8 or any(m["walks"] for m in members) or any("needs2" in a for a in data["amendments"]):
        found, n = _c_tree(data, members, start), -1  # too many subsets to replay each from its start, or steps the plain replay below does not know
    for size in range(n + 1):
        for adopted in itertools.combinations(range(n), size):
            text, votes = start, []
            for i, a in enumerate(data["amendments"]):
                put = quorate and (a["needs"] is None or (a["needs"][0] in adopted) == a["needs"][1])
                tally = _c_count(members, _apply(text, a), "amend")[:2] if put else None
                if (tally is not None and tally[0] > tally[1]) != (i in adopted):
                    break
                votes.append(list(tally) if put else None)
                if i in adopted:
                    text = _apply(text, a)
            else:
                found.append([votes, text])
    if len(found) != 1:
        return None
    text = found[0][1]
    floors, outcome, override, dead = [], None, None, False
    for ch in range(data["chambers"]):
        yes, no, present, seats = _c_count(members, text, "floor", ch)
        if dead:
            floors.append(None)
        elif present <= seats / 2:
            floors.append(None)
            outcome, dead = "lapsed", True
        else:
            floors.append([yes, no])
            if not yes > no:
                outcome, dead = "defeated", True
    if not dead:
        outcome = "enacted"
        if data["veto"]:
            k, op, v = data["veto"]["signs_if"]
            if (op == "max" and text[k] > v) or (op == "min" and text[k] < v):
                num, den = data["veto"]["override"]
                override, outcome = [], "enacted over veto"
                for ch in range(data["chambers"]):
                    yes, _, _, seats = _c_count(members, text, "over", ch)
                    override.append(yes)
                    if yes / seats < num / den:
                        outcome = "vetoed"
    return [found[0], [floors, override, outcome]]


# ---- text ----

def _cond_text(data, cond):
    k, op, v = cond
    return f"the {data['params'][k]['name']} is at {'most' if op == 'max' else 'least'} {v}"


def render(data):
    fs, two, com = data["factions"], data["chambers"] == 2, data["committee"]
    seats = [sum(f["seats"][ch] for f in fs) for ch in range(2)]
    body = f"the committee of the {data['lower']}" if com else f"the {data['lower']}"
    lines = [f"{data['polity']} has " + (f"two chambers: the {data['lower']} ({seats[0]} seats) and the {data['upper']} ({seats[1]} seats)." if two
                                         else f"one chamber, the {data['lower']} ({seats[0]} seats).")
             + (f" The {data['lower']} has a committee of {sum(f['committee'] for f in fs)} seats." if com else ""),
             "A bill is introduced with these terms: " + "; ".join(f"{p['name']} {p['value']}" for p in data["params"]) + ".", "", "Procedure."]
    how = "in an order that the chair of the committee decides, each of them once" if "targets" in data else "in the order listed"
    steps = [f"The amendments are put to {body}, one at a time, {how}. An amendment is adopted when it gets more Yes than No votes; "
             "an adopted amendment changes the bill for everything that comes after."
             + (" An amendment marked \"only if\" is put only when its condition holds; otherwise it is not put and is not adopted." if any(a["needs"] for a in data["amendments"]) else "")
             + (" An amendment that raises or lowers a term changes the term as the bill then stands." if any("delta" in a for a in data["amendments"]) else ""),
             f"The bill as it then stands is put to the floor of the {data['lower']}" + (f" and, if it passes there, to the floor of the {data['upper']}" if two else "")
             + ". It passes a chamber when it gets more Yes than No votes there; if it does not, it is defeated."]
    if any(f["away"] for f in fs):
        steps.append("Quorum: a sitting can decide only when more than half of that body's seats are present. "
                     + ("Without a quorum at the committee sitting no amendment is put. " if com else "Without a quorum at the amendment sitting no amendment is put. ")
                     + "Without a quorum at a floor sitting the bill lapses.")
    if any("walks" in f for f in fs):
        steps.append("Walk-outs: a faction marked as walking out leaves the committee sitting for good as soon as an amendment that its members there voted No "
                     "on is adopted. From the next amendment on its committee members are absent: they cast no vote and do not count as present, and "
                     "while the committee is left without a quorum no amendment is put.")
    if data["veto"]:
        num, den = data["veto"]["override"]
        share = {(1, 2): "one half", (3, 5): "three-fifths", (2, 3): "two-thirds"}[(num, den)]
        steps.append(f"A bill that has passed goes to the {data['executive']}, who signs it only if {_cond_text(data, data['veto']['signs_if'])} and otherwise vetoes it. "
                     f"After a veto each chamber votes once more, at its override sitting. The veto is overridden only if, in every chamber, the Yes votes are at "
                     f"least {share} of all the seats of that chamber (present or not).")
    how = ("How members vote: every member present votes on every question put to their body. A member looks at the bill as it would stand if the question "
           "carried (for an amendment, the bill with that amendment made; for passage or override, the bill as it stands) and votes Yes if all of their "
           "faction's conditions hold for it. Otherwise they vote No")
    how += ", unless their faction is marked as abstaining, in which case they do not vote (they still count as present)." if any(f["else"] == "abstain" for f in fs) else "."
    if any("unless" in f for f in fs):
        how += (" Where a faction's line gives a second way to a Yes (\"failing that\"), a text that opens either way meets that faction's conditions, "
                "for the faction itself and for a faction bound to it by a pact.")
    if any(f["pact"] is not None for f in fs):
        how += (" A faction in a pact votes Yes only if the stated conditions of its pact partner hold as well as its own (the partner's own pacts do not carry over)."
                if "chain" not in data else
                " A faction in a pact votes Yes only if the stated conditions of its pact partner hold as well as its own; pacts carry on down the line, so "
                "where the partner is itself in a pact, the conditions of that pact's partner must hold too, and so on.")
        how += " A pact binds only the faction whose line names it, not the partner."
    steps.append(how)
    lines += [f"{i}. {s}" for i, s in enumerate(steps, 1)]
    lines += ["", "Amendments:"]
    for i, a in enumerate(data["amendments"], 1):
        only = f"(only if amendment {a['needs'][0] + 1} was {'adopted' if a['needs'][1] else 'not adopted'}) " if a["needs"] else ""
        if "needs2" in a:
            only = only[:-2] + f" and amendment {a['needs2'][0] + 1} was {'adopted' if a['needs2'][1] else 'not adopted'}) "
        if "delta" in a:
            lines.append(f"{i}. {only}{'Raise' if a['delta'] > 0 else 'Lower'} the {data['params'][a['param']]['name']} by {abs(a['delta'])}.")
            continue
        lines.append(f"{i}. {only}Set the {data['params'][a['param']]['name']} to {a['value']}.")
    lines += ["", "Factions (all members of a faction vote alike):"]
    for f in fs:
        where = f"{f['seats'][0]} seat{'s' if f['seats'][0] > 1 else ''} in the {data['lower']}" if two else f"{f['seats'][0]} seat{'s' if f['seats'][0] > 1 else ''}"
        if com:
            where += f" ({f['committee']} on the committee)"
        if two:
            where += f", {f['seats'][1]} in the {data['upper']}"
        if "unless" in f:
            vote = (f"Votes Yes if {listing(_cond_text(data, c) for c in f['conds'])}; failing that, votes Yes if {_cond_text(data, f['unless'])}"
                    + (f", unless {_cond_text(data, f['but'])}" if "but" in f else "") + ("; otherwise abstains." if f["else"] == "abstain" else "; otherwise votes No."))
        elif f["conds"]:
            vote = "Votes Yes only if " + listing(_cond_text(data, c) for c in f["conds"]) + ("; otherwise abstains." if f["else"] == "abstain" else ".")
        else:
            vote = "Sets no conditions of its own."
        if f["pact"] is not None:
            vote += f" In a pact with {fs[f['pact']]['name']}."
        if "walks" in f:
            vote += " Walks out."
        names = {"amend": "the committee sitting" if com else "the amendment sitting", "floor0": f"the {data['lower']} floor sitting" if two else "the floor sitting",
                 "floor1": f"the {data['upper']} floor sitting", "over0": f"the {data['lower']} override sitting", "over1": f"the {data['upper']} override sitting"}
        away = [f"{k} at {names[s]}" for s, k in f["away"].items()]
        lines.append(f"- {f['name'][0].upper() + f['name'][1:]}: {where}. {vote}" + (f" Away: {listing(away)}." if away else ""))
    return "\n".join(lines)


def make(seed, level):
    want = outcomes(level)[seed % len(outcomes(level))]
    data, answer, rejected = build("procedure", seed, level, lambda rng, lv: _draw(rng, lv, want), solve, check, tries=5000)
    if "targets" in data:
        questions = []
        for target in data["targets"]:
            q = ("Question. The chair wants the bill to leave the committee with these terms: " + "; ".join(f"{p['name']} {v}" for p, v in zip(data["params"], target))
                 + ". In which order should the chair put the amendments? If several orders lead to that text, any one of them is a full answer.\n"
                 "End with a last line in exactly this form: FINAL: [<amendment number>, <amendment number>, ...]")
            questions.append({"q": q, "answer": {"target": target, "bill": data}, "whole": False, "final": json.dumps([i + 1 for i in _s_orders(data, target)[1]])})
        return {"text": render(data), "rejected": rejected, "data": data, "questions": questions}
    (votes, text), (floors, override, outcome) = answer
    two = data["chambers"] == 2
    a1 = {"amendments": {str(i): v for i, v in enumerate(votes, 1)}, "text": {p["name"]: v for p, v in zip(data["params"], text)}}
    q1 = ("Question. (a) For each amendment, the Yes and No votes it received, or null if it was not put. (b) The terms of the bill after the amendment stage.\n"
          'End with a last line in exactly this form: FINAL: {"amendments": {"1": [<yes>, <no>] or null, ...}, "text": {'
          + ", ".join(f'"{p["name"]}": <value>' for p in data["params"]) + "}}")
    fold = LEVELS[level].get("fold") and data["veto"]
    if fold:  # each chamber's sub-answer: Yes and No on passage, then the Yes votes at its override sitting
        floors = [v and v + [override[ch] if override else None] for ch, v in enumerate(floors)]
    a2 = {"adopted": {str(i): v[0] for i, v in enumerate(votes, 1) if v and v[0] > v[1]}, **dict(zip(_KEYS if two else ["floor"], floors))}
    parts = ["The amendments that were adopted, each with the Yes votes it received.",
             "The Yes and No votes on passage " + (f"in the {data['lower']} (\"lower\") and in the {data['upper']} (\"upper\")" if two else "on the floor")
             + ", or null where no vote was decided (no quorum, or the bill did not get that far)."]
    form = '"adopted": {"<amendment number>": <yes>, ...}, ' + ", ".join(f'"{k}": [<yes>, <no>] or null' for k in a2 if k != "adopted")
    named = ["enacted", "defeated"] + (["lapsed"] if any(f["away"] for f in data["factions"]) else [])
    if fold:
        named += ["vetoed", "enacted over veto"]
        parts[1] = (f"For the {data['lower']} (\"lower\") and for the {data['upper']} (\"upper\"): the Yes and No votes on passage, followed by the Yes votes at that "
                    "chamber's override sitting (null if there was no veto); or null in place of all three where no vote on passage was decided (no quorum, or "
                    "the bill did not get that far).")
        form = form.replace("[<yes>, <no>]", "[<yes>, <no>, <override yes> or null]")
    elif data["veto"]:
        a2["override"] = override
        named += ["vetoed", "enacted over veto"]
        parts.append("The Yes votes at the override in each chamber, or null if there was no veto.")
        form += ', "override": [<lower yes>, <upper yes>] or null'
    a2["outcome"] = outcome
    parts.append("The outcome: one of " + ", ".join(f'"{o}"' for o in named) + ".")
    q2 = "Question. " + " ".join(f"({chr(97 + i)}) {p}" for i, p in enumerate(parts)) + f'\nEnd with a last line in exactly this form: FINAL: {{{form}, "outcome": "<outcome>"}}'
    return {"text": render(data), "rejected": rejected, "data": data,
            "questions": [{"q": q, "answer": a, "whole": LEVELS[level].get("whole", False), "final": json.dumps(plain(a))} for q, a in ((q1, a1), (q2, a2))]}


def score(question, final):
    """Fraction of the sub-answers that are exactly right. The outcome counts only when every tally is right.
    Where the level's row says `whole`, 1 only when all of them are."""
    o, a = obj(final), question["answer"]
    if "target" in a:  # from level 8: 1 for any order of all the amendments that leads to the stated text, 0 for any other
        n = len(a["bill"]["amendments"])
        return float(isinstance(o, list) and all(type(i) is int for i in o) and sorted(o) == list(range(1, n + 1)) and _s_end(a["bill"], [i - 1 for i in o]) == a["target"])
    if "amendments" in a:
        units = [same(get(get(o, "amendments"), k, MISSING), v) for k, v in a["amendments"].items()] + [same(get(o, "text"), a["text"])]
    else:
        units = [same(get(o, k, MISSING), v) for k, v in a.items() if k != "outcome"]
        units.append(all(units) and same(get(o, "outcome"), a["outcome"]))
    return float(all(units)) if question["whole"] else fraction(units)
