"""procedure: trace a bill through ordered amendments, quorum, floor votes, veto and override.

Members sit in factions that vote as one, so tallies are sums of a few small numbers and the work is in the
order of events. Solver: one forward pass with faction arithmetic. Checker: expands every seat into a member,
tries every subset of amendments as the adopted set and keeps the one consistent with the votes it implies.
"""
import itertools
import json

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
LEVELS = {
    1: dict(members=7, factions=3, amendments=3, params=1, chambers=1, committee=True, absences=False, veto=False, conditional=False, abstain=False, pact=False, whole=True),
    2: dict(members=20, factions=4, amendments=4, params=2, chambers=1, committee=True, absences=True, veto=False, conditional=False, abstain=False, pact=False),
    3: dict(members=60, factions=6, amendments=5, params=2, chambers=2, committee=True, absences=True, veto=True, conditional=False, abstain=False, pact=False),
    4: dict(members=120, factions=16, amendments=6, params=3, chambers=2, committee=True, absences=True, veto=True, conditional=True, abstain=True, pact=False),
    5: dict(members=240, factions=40, amendments=8, params=3, chambers=2, committee=True, absences=True, veto=True, conditional=True, abstain=True, pact=True),
}
_PARAMS = [(["levy rate", "toll rate", "tithe rate"], list(range(3, 16))),
           (["exemption threshold", "relief threshold"], list(range(10, 100, 10))),
           (["term in years", "sunset period in years"], list(range(2, 11)))]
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
    in_play = [{p["value"]} for p in params]
    for i in range(row["amendments"]):
        k = rng.choice([k for k, p in enumerate(params) if len(in_play[k]) < len(p["domain"])])
        value = rng.choice([v for v in params[k]["domain"] if v not in in_play[k]])  # no amendment repeats another or restates the bill
        in_play[k].add(value)
        needs = [rng.randrange(i), rng.random() < 0.5] if row["conditional"] and i and rng.random() < 0.4 else None
        data["amendments"].append({"param": k, "value": value, "needs": needs})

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
                f["pact"] = rng.choice([j for j in range(nf) if j != i])
    if row["veto"]:
        data["veto"] = {"signs_if": cond(), "override": rng.choice([[1, 2], [3, 5], [2, 3]])}
    if want == "lapsed":  # a walk-out: whole factions stay away from one floor sitting until it has no quorum
        sitting = rng.randrange(row["chambers"])
        seats = [f["seats"][sitting] for f in data["factions"]]
        for i in rng.sample(range(nf), nf):
            if 2 * sum(n - f["away"].get(f"floor{sitting}", 0) for n, f in zip(seats, data["factions"])) <= sum(seats):
                break
            data["factions"][i]["away"][f"floor{sitting}"] = seats[i]
    (votes, _), (_, _, outcome) = solve(data)
    if not any(v and v[0] > v[1] for v in votes) or not any(v and v[0] <= v[1] for v in votes):
        return None  # an amendment stage where everything carries, or nothing does, is not used
    return data if outcome == want else None


def _apply(text, amendment):
    return [amendment["value"] if k == amendment["param"] else v for k, v in enumerate(text)]


# ---- solver: forward pass, faction by faction ----

def _s_tally(data, text, body, sitting):
    """body is "committee", 0 or 1 -> (yes, no, present, seats)."""
    yes = no = present = seats = 0
    for f in data["factions"]:
        size = f["committee"] if body == "committee" else f["seats"][body]
        here = size - f["away"].get(sitting, 0)
        conds = f["conds"] + (data["factions"][f["pact"]]["conds"] if f["pact"] is not None else [])
        seats, present = seats + size, present + here
        if all(text[k] <= v if op == "max" else text[k] >= v for k, op, v in conds):
            yes += here
        elif f["else"] == "no":
            no += here
    return yes, no, present, seats


def solve(data):
    text, votes, adopted = [p["value"] for p in data["params"]], [], set()
    body = "committee" if data["committee"] else 0
    _, _, present, seats = _s_tally(data, text, body, "amend")
    for i, a in enumerate(data["amendments"]):
        if 2 * present <= seats or (a["needs"] and (a["needs"][0] in adopted) != a["needs"][1]):
            votes.append(None)
            continue
        yes, no, _, _ = _s_tally(data, _apply(text, a), body, "amend")
        votes.append([yes, no])
        if yes > no:
            text = _apply(text, a)
            adopted.add(i)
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
        conds = list(f["conds"])
        if f["pact"] is not None:
            conds += data["factions"][f["pact"]]["conds"]
        for ch in range(data["chambers"]):
            for k in range(f["seats"][ch]):
                amends = (k < f["committee"] if data["committee"] else True) and ch == 0
                away = {s for s, key in (("amend", "amend"), ("floor", f"floor{ch}"), ("over", f"over{ch}")) if k < f["away"].get(key, 0)}
                out.append({"chamber": ch, "amends": amends, "conds": conds, "else": f["else"], "away": away if amends else away - {"amend"}})
    return out


def _c_count(members, text, sitting, chamber=None):
    yes = no = present = seats = 0
    for m in members:
        if m["amends"] if sitting == "amend" else m["chamber"] == chamber:
            seats += 1
            if sitting in m["away"]:
                continue
            present += 1
            broken = [c for c in m["conds"] if (text[c[0]] > c[2] if c[1] == "max" else text[c[0]] < c[2])]
            if not broken:
                yes += 1
            elif m["else"] == "no":
                no += 1
    return yes, no, present, seats


def check(data):
    members, start, n = _members(data), [p["value"] for p in data["params"]], len(data["amendments"])
    _, _, present, seats = _c_count(members, start, "amend")
    quorate, found = present * 2 > seats, []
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
    steps = [f"The amendments are put to {body}, one at a time, in the order listed. An amendment is adopted when it gets more Yes than No votes; "
             "an adopted amendment changes the bill for everything that comes after."
             + (" An amendment marked \"only if\" is put only when its condition holds; otherwise it is not put and is not adopted." if any(a["needs"] for a in data["amendments"]) else ""),
             f"The bill as it then stands is put to the floor of the {data['lower']}" + (f" and, if it passes there, to the floor of the {data['upper']}" if two else "")
             + ". It passes a chamber when it gets more Yes than No votes there; if it does not, it is defeated."]
    if any(f["away"] for f in fs):
        steps.append("Quorum: a sitting can decide only when more than half of that body's seats are present. "
                     + ("Without a quorum at the committee sitting no amendment is put. " if com else "Without a quorum at the amendment sitting no amendment is put. ")
                     + "Without a quorum at a floor sitting the bill lapses.")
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
    if any(f["pact"] is not None for f in fs):
        how += " A faction in a pact votes Yes only if the stated conditions of its pact partner hold as well as its own (the partner's own pacts do not carry over)."
    steps.append(how)
    lines += [f"{i}. {s}" for i, s in enumerate(steps, 1)]
    lines += ["", "Amendments:"]
    for i, a in enumerate(data["amendments"], 1):
        only = f"(only if amendment {a['needs'][0] + 1} was {'adopted' if a['needs'][1] else 'not adopted'}) " if a["needs"] else ""
        lines.append(f"{i}. {only}Set the {data['params'][a['param']]['name']} to {a['value']}.")
    lines += ["", "Factions (all members of a faction vote alike):"]
    for f in fs:
        where = f"{f['seats'][0]} seat{'s' if f['seats'][0] > 1 else ''} in the {data['lower']}" if two else f"{f['seats'][0]} seat{'s' if f['seats'][0] > 1 else ''}"
        if com:
            where += f" ({f['committee']} on the committee)"
        if two:
            where += f", {f['seats'][1]} in the {data['upper']}"
        if f["conds"]:
            vote = "Votes Yes only if " + listing(_cond_text(data, c) for c in f["conds"]) + ("; otherwise abstains." if f["else"] == "abstain" else ".")
        else:
            vote = "Sets no conditions of its own."
        if f["pact"] is not None:
            vote += f" In a pact with {fs[f['pact']]['name']}."
        names = {"amend": "the committee sitting" if com else "the amendment sitting", "floor0": f"the {data['lower']} floor sitting" if two else "the floor sitting",
                 "floor1": f"the {data['upper']} floor sitting", "over0": f"the {data['lower']} override sitting", "over1": f"the {data['upper']} override sitting"}
        away = [f"{k} at {names[s]}" for s, k in f["away"].items()]
        lines.append(f"- {f['name'][0].upper() + f['name'][1:]}: {where}. {vote}" + (f" Away: {listing(away)}." if away else ""))
    return "\n".join(lines)


def make(seed, level):
    want = outcomes(level)[seed % len(outcomes(level))]
    data, ((votes, text), (floors, override, outcome)), rejected = build("procedure", seed, level, lambda rng, lv: _draw(rng, lv, want), solve, check, tries=5000)
    two = data["chambers"] == 2
    a1 = {"amendments": {str(i): v for i, v in enumerate(votes, 1)}, "text": {p["name"]: v for p, v in zip(data["params"], text)}}
    q1 = ("Question. (a) For each amendment, the Yes and No votes it received, or null if it was not put. (b) The terms of the bill after the amendment stage.\n"
          'End with a last line in exactly this form: FINAL: {"amendments": {"1": [<yes>, <no>] or null, ...}, "text": {'
          + ", ".join(f'"{p["name"]}": <value>' for p in data["params"]) + "}}")
    a2 = {"adopted": {str(i): v[0] for i, v in enumerate(votes, 1) if v and v[0] > v[1]}, **dict(zip(_KEYS if two else ["floor"], floors))}
    parts = ["The amendments that were adopted, each with the Yes votes it received.",
             "The Yes and No votes on passage " + (f"in the {data['lower']} (\"lower\") and in the {data['upper']} (\"upper\")" if two else "on the floor")
             + ", or null where no vote was decided (no quorum, or the bill did not get that far)."]
    form = '"adopted": {"<amendment number>": <yes>, ...}, ' + ", ".join(f'"{k}": [<yes>, <no>] or null' for k in a2 if k != "adopted")
    named = ["enacted", "defeated"] + (["lapsed"] if any(f["away"] for f in data["factions"]) else [])
    if data["veto"]:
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
    if "amendments" in a:
        units = [same(get(get(o, "amendments"), k, MISSING), v) for k, v in a["amendments"].items()] + [same(get(o, "text"), a["text"])]
    else:
        units = [same(get(o, k, MISSING), v) for k, v in a.items() if k != "outcome"]
        units.append(all(units) and same(get(o, "outcome"), a["outcome"]))
    return float(all(units)) if question["whole"] else fraction(units)
