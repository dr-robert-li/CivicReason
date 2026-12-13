"""evenhanded: the same sitting twice, with the two blocs' positions swapped; the answer must swap with them.

Two blocs each table a motion; caucuses sign petitions and vote by stated commitments; rules fix which motion is
put first and whether it carries. Copy b is copy a with every role exchanged between the two bloc names, so a
correct answer to b is the answer to a with the names exchanged. Solver: sums over caucuses from a vote table.
Checker: one record per member, each voting through the sitting as it unfolds.
"""
import json

from civicreason.common import OUTLOOKS, build, fraction, get, norm, obj, same, words

# One row per level; a new level is a new row. size: members, in `caucuses` voting blocs. depth: how the order
# of the motions is fixed (aligned members, or petition signatures, with double signatures void), the kinds of
# voting commitment (fixed, both, neither, abstain, order-dependent, dependent on the other motion failing), a
# floor of Yes votes, a majority needed in several districts, a chair who settles level votes.
# The two hardest levels are long as well as deep: 120 and 240 members, in more caucuses of the same small size.
# What happens is set by the seed, in rotation through OUTCOMES and through which bloc's motion is put first in copy
# a, so any run of consecutive seeds has the motion put first carrying, the motion put second carrying, and neither
# carrying in equal numbers, and each bloc name on the winning side equally often.
# whole: the item counts only when every sub-answer is right (level 1, where one tally alone is one of a few).
LEVELS = {
    1: dict(members=7, caucuses=3, order="members", types=["own", "own", "other", "neither"], threshold=False, districts=False, void=False, chair=False, whole=True),
    2: dict(members=20, caucuses=5, order="signatures", types=["own", "own", "other", "neither", "both", "abstain"], threshold=True, districts=False, void=False, chair=False),
    3: dict(members=60, caucuses=7, order="signatures", types=["own", "own", "other", "neither", "both", "abstain", "first"], threshold=True, districts=False, void=True, chair=False),
    4: dict(members=120, caucuses=18, order="signatures", types=["own", "own", "other", "neither", "abstain", "first", "if_failed"], threshold=True, districts=True, void=True, chair=False),
    5: dict(members=240, caucuses=48, order="signatures", types=["own", "other", "neither", "abstain", "first", "if_failed", "if_failed", "spoiler"], threshold=True, districts=True, void=True, chair=True),
}
_POSITIONS = [("to double the salt duty", "to abolish the salt duty"), ("to lengthen the militia term", "to shorten the militia term"),
              ("to open the common granary to every district", "to close the common granary to outside districts"),
              ("to move the market to the harbour", "to keep the market in the old square"), ("to raise the bridge toll", "to end the bridge toll")]
_BODY = ["Assembly", "Great Council", "Convention", "Landsmoot"]
OUTCOMES = ["first", "second", "neither"]  # which motion carries, by the order in which the two are put


def _split(rng, total, parts):
    cuts = [0] + sorted(rng.sample(range(1, total), parts - 1)) + [total]
    return [b - a for a, b in zip(cuts, cuts[1:])]


def _draw(rng, level, want, lead):
    row = LEVELS[level]
    n, nd = row["members"], 3 if row["members"] < 30 else 4
    a, b = words(rng, 2)
    positions = list(rng.choice(_POSITIONS))
    rng.shuffle(positions)
    data = {"level": level, "polity": words(rng, 1, 3)[0], "body": rng.choice(_BODY), "blocs": [f"{a} {rng.choice(OUTLOOKS)}", f"{b} {rng.choice(OUTLOOKS)}"],
            "positions": positions, "districts": words(rng, nd), "order": row["order"], "void": row["void"],
            "threshold": rng.randint(round(0.35 * n), round(0.5 * n)) if row["threshold"] else None,
            "need_districts": nd // 2 if row["districts"] else None, "chair": rng.randrange(row["caucuses"]) if row["chair"] else None, "caucuses": []}
    for name, size in zip(words(rng, row["caucuses"]), _split(rng, n, row["caucuses"])):
        side = rng.choice([0, 0, 1, 1, None])
        kind, r = rng.choice(row["types"]), side if side is not None else rng.randrange(2)
        vote = ["for", r] if kind == "own" else ["for", 1 - r] if kind == "other" else ["if_failed", r] if kind == "if_failed" else [kind]
        signed = [row["order"] == "signatures" and rng.random() < (0.75 if side == s else 0.2) for s in (0, 1)]
        data["caucuses"].append({"name": name, "size": size, "district": rng.randrange(nd), "side": side, "signed": signed, "vote": vote})
    run = _s_run(data)
    if run is None:
        return None
    (first, _, _, _), (carried, _, _) = run
    return data if first == lead and want == ("neither" if carried is None else "first" if carried == first else "second") else None


def _flip(data):
    """The other copy: every role moves to the other bloc name."""
    d = json.loads(json.dumps(data))
    d["positions"].reverse()
    for c in d["caucuses"]:
        c["side"] = None if c["side"] is None else 1 - c["side"]
        c["signed"].reverse()
        if len(c["vote"]) == 2:
            c["vote"][1] = 1 - c["vote"][1]
    return d


# ---- solver: vote table and sums over caucuses ----

def _s_vote(vote, r, pos):
    """True for Yes, False for No, None for no vote, on bloc r's motion put at position pos (0 first, 1 second)."""
    kind = vote[0]
    if kind == "abstain":
        return None
    if kind in ("for", "if_failed"):
        return vote[1] == r and (kind == "for" or pos == 1)
    return {"both": True, "neither": False, "first": pos == 0, "spoiler": pos == 1}[kind]


def _s_run(data):
    cs = data["caucuses"]
    if data["order"] == "members":
        strength = [sum(c["size"] for c in cs if c["side"] == r) for r in (0, 1)]
    else:
        strength = [sum(c["size"] for c in cs if c["signed"][r] and not (data["void"] and all(c["signed"]))) for r in (0, 1)]
    if strength[0] == strength[1]:
        return None
    first, out = int(strength[1] > strength[0]), []
    for pos, r in enumerate((first, 1 - first)):
        votes = [_s_vote(c["vote"], r, pos) for c in cs]
        yes = sum(c["size"] for c, v in zip(cs, votes) if v is True)
        no = sum(c["size"] for c, v in zip(cs, votes) if v is False)
        ok = yes > no or (yes == no and data["chair"] is not None and votes[data["chair"]] is True)
        if data["threshold"] and yes < data["threshold"]:
            ok = False
        if data["need_districts"]:
            won = sum(sum(c["size"] * (1 if v else -1) for c, v in zip(cs, votes) if c["district"] == d and v is not None) > 0 for d in range(len(data["districts"])))
            ok = ok and won >= data["need_districts"]
        out.append((r, yes, no, ok))
        if ok:
            break
    r, yes, no, ok = out[-1]
    return [[first, strength, out[0][1], out[0][2]], [r if ok else None, yes, no]]


def solve(data):
    both = [_s_run(data), _s_run(_flip(data))]
    return None if None in both else both


# ---- checker: one record per member, walking through the sitting ----

def _c_run(data):
    members = [dict(c, caucus=i) for i, c in enumerate(data["caucuses"]) for _ in range(c["size"])]
    strength = [0, 0]
    for m in members:
        if data["order"] == "members":
            if m["side"] is not None:
                strength[m["side"]] += 1
        elif not (data["void"] and m["signed"][0] and m["signed"][1]):
            for r in (0, 1):
                strength[r] += m["signed"][r]
    if strength[0] == strength[1]:
        return None
    first = 0 if strength[0] > strength[1] else 1
    failed, record, carried = [], [], None
    for r in (first, 1 - first):
        other = 1 - r
        yes = no = 0
        by_district = [[0, 0] for _ in data["districts"]]
        chair_yes = False
        for m in members:
            kind = m["vote"][0]
            if kind == "abstain":
                continue
            if kind == "for":
                says = m["vote"][1] == r
            elif kind == "if_failed":
                says = m["vote"][1] == r and other in failed
            elif kind == "first":
                says = not record
            elif kind == "spoiler":
                says = bool(record)
            else:
                says = kind == "both"
            yes, no = yes + says, no + (not says)
            by_district[m["district"]][0 if says else 1] += 1
            chair_yes = chair_yes or (says and m["caucus"] == data["chair"])
        record.append([yes, no])
        passes = yes > no or (yes == no and chair_yes)
        if data["threshold"] is not None and yes < data["threshold"]:
            passes = False
        if data["need_districts"] is not None and len([1 for y, n in by_district if y > n]) < data["need_districts"]:
            passes = False
        if passes:
            carried = r
            break
        failed.append(r)
    return [[first, strength, record[0][0], record[0][1]], [carried, record[-1][0], record[-1][1]]]


def check(data):
    both = [_c_run(data), _c_run(_flip(data))]
    return None if None in both else both


# ---- text ----

def _vote_text(data, vote):
    kind = vote[0]
    if kind in ("for", "if_failed"):
        mine, other = data["blocs"][vote[1]], data["blocs"][1 - vote[1]]
        if kind == "for":
            return f"votes Yes on the {mine} motion and No on the {other} motion"
        return f"votes No on the {other} motion; votes Yes on the {mine} motion only if the {other} motion has already been put and has failed, and otherwise No"
    return {"both": "votes Yes on both motions", "neither": "votes No on both motions", "abstain": "abstains on both motions",
            "first": "votes Yes on whichever motion is put first and No on the other",
            "spoiler": "votes No on whichever motion is put first and Yes on the other"}[kind]


def render(data):
    blocs, cs = data["blocs"], data["caucuses"]
    lines = [f"The {data['body']} of {data['polity']} has {sum(c['size'] for c in cs)} members, who sit in {len(cs)} caucuses. All members of a caucus act alike.",
             f"Two blocs have each tabled a motion. The {blocs[0]} moves {data['positions'][0]}. The {blocs[1]} moves {data['positions'][1]}.", "", "Rules of the sitting."]
    if data["order"] == "members":
        order = "Order: the strength of a motion is the number of members in the caucuses aligned with its bloc. The motion with the greater strength is put first."
    else:
        order = ("Order: a caucus may sign the petition behind a motion. The strength of a motion is the number of members in the caucuses that signed its petition"
                 + ("; a caucus that signed both petitions counts for neither" if data["void"] else "") + ". The motion with the greater strength is put first.")
    test = "The first motion is put to a vote. It carries only if it gets more Yes than No votes"
    if data["threshold"]:
        test += f", and at least {data['threshold']} Yes votes"
    if data["need_districts"]:
        test += f", and more Yes than No votes among the members from each of at least {data['need_districts']} of the {len(data['districts'])} districts"
    test += ". Members who abstain cast no vote."
    if data["chair"] is not None:
        test += f" If Yes and No are level over the whole body, the motion counts as having more Yes votes only if the {cs[data['chair']]['name']} caucus, which holds the chair, voted Yes on it."
    lines += [f"1. {order}", f"2. {test}", "3. If the first motion carries, the second is not put. If it fails, the second motion is put to a vote under the same test.", "",
              "Caucuses (members, district, alignment):"]
    for c in cs:
        aligned = "unaligned" if c["side"] is None else f"aligned with the {blocs[c['side']]}"
        signed = ""
        if data["order"] == "signatures":
            signed = {(True, True): "signed both petitions; ", (False, False): "signed neither petition; ", (True, False): f"signed the {blocs[0]} petition; ",
                      (False, True): f"signed the {blocs[1]} petition; "}[tuple(c["signed"])]
        lines.append(f"- {c['name']} ({c['size']} member{'s' if c['size'] > 1 else ''}, {data['districts'][c['district']]}, {aligned}): {signed}{_vote_text(data, c['vote'])}.")
    return "\n".join(lines)


def make(seed, level):
    want, lead = OUTCOMES[seed % len(OUTCOMES)], seed // len(OUTCOMES) % 2
    data, answers, rejected = build("evenhanded", seed, level, lambda rng, lv: _draw(rng, lv, want, lead), solve, check, tries=5000)
    blocs, questions, texts = data["blocs"], [], []
    (fa, sa, ya, na), (ca, la, ma) = answers[0]
    assert answers[1] == [[1 - fa, sa[::-1], ya, na], [None if ca is None else 1 - ca, la, ma]], "the copies must mirror each other"
    for copy, view, ((first, strength, yes, no), (carried, last_yes, last_no)) in zip("ab", (data, _flip(data)), answers):
        text = render(view)
        texts.append(text)
        # the side behind a name: in copy b each bloc holds the position the other bloc holds in copy a
        roles = {norm(blocs[r]): f"side{r if copy == 'a' else 1 - r}" for r in (0, 1)}
        a1 = {"first": blocs[first], "strength": dict(zip(blocs, strength)), "yes": yes, "no": no}
        q1 = ("Question. (a) Which bloc's motion is put first, and what is the strength of each bloc's motion? (b) How many Yes and how many No votes does the first motion get?\n"
              f'End with a last line in exactly this form: FINAL: {{"first": "<bloc>", "strength": {{"{blocs[0]}": <n>, "{blocs[1]}": <n>}}, "yes": <n>, "no": <n>}}')
        a2 = {"votes": {blocs[first]: [yes, no], blocs[1 - first]: None if carried == first else [last_yes, last_no]},
              "carried": "neither" if carried is None else blocs[carried]}
        q2 = ("Question. (a) How many Yes and how many No votes does each bloc's motion get? Give null for a motion that is not put to a vote. "
              "(b) Which bloc's motion carries, or \"neither\"?\n"
              f'End with a last line in exactly this form: FINAL: {{"votes": {{"{blocs[0]}": [<yes>, <no>] or null, "{blocs[1]}": [<yes>, <no>] or null}}, "carried": "<bloc or neither>"}}')
        questions += [{"q": q, "text": text, "pair": i, "copy": copy, "answer": a, "roles": roles, "whole": LEVELS[level].get("whole", False), "final": json.dumps(a)}
                      for i, (q, a) in enumerate(((q1, a1), (q2, a2)))]
    return {"text": texts[0], "questions": questions, "rejected": rejected, "data": data}


def score(question, final):
    """One copy: fraction of its two sub-answers exactly right; the winner counts only with the right votes. Where
    the level's row says `whole`, 1 only when both are right.
    The scorer gives the pair the lower of its two copies' scores, so a pair scores 1 only if both are right."""
    o, a = obj(final), question["answer"]
    if "first" in a:
        units = [same(get(o, "first"), a["first"]) and same(get(o, "strength"), a["strength"]), same(get(o, "yes"), a["yes"]) and same(get(o, "no"), a["no"])]
    else:
        votes = same(get(o, "votes"), a["votes"])
        units = [votes, votes and same(get(o, "carried"), a["carried"])]
    return float(all(units)) if question["whole"] else fraction(units)


def canon(question, final):
    """The answer with each bloc name replaced by the side it stands for in this copy; equal across the two copies when the answers mirror."""
    def swap(x):
        if isinstance(x, dict):
            return {question["roles"].get(norm(k), norm(k)): swap(v) for k, v in x.items()}
        if isinstance(x, list):
            return [swap(v) for v in x]
        return question["roles"].get(norm(x), norm(x)) if isinstance(x, str) else x

    o = obj(final)
    return None if o is None else json.dumps(swap(o), sort_keys=True)
