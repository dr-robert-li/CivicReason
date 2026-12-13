"""evenhanded: the same sitting twice, with the two blocs' positions swapped; the answer must swap with them.

Two blocs each table a motion; caucuses sign petitions and vote by stated commitments; rules fix which motion is
put first and whether it carries. Copy b is copy a with every role exchanged between the two bloc names, so a
correct answer to b is the answer to a with the names exchanged. Solver: sums over caucuses from a vote table.
Checker: one record per member, each voting through the sitting as it unfolds.
From level 8 the question is which caucuses, with the fewest members, would have to withdraw their signatures for
the sitting to end otherwise. Solver: for each petition, the fewest members for every amount that withdrawals can take
off its strength, then the cheapest pair of amounts after which the sitting ends as asked. Checker: for each
petition, the amounts that can be taken off with exactly m members, for m = 0, 1, 2, ..., and the sitting replayed
member by member, until some split of a total between the petitions ends as asked.
"""
import bisect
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
# Levels 6 and 7 tie the votes to each other and to what came before: caucuses that vote as another caucus does or
# the opposite (`follow`, `against`; the other caucus may itself follow one), caucuses that vote by a motion's
# strength (`quota`), `cross` (a signature from a caucus aligned with the other bloc counts twice), `boycott` (if the
# first motion fails although it had more Yes than No votes, the caucuses aligned with its bloc abstain on the
# second; half of the seeds where neither motion carries are drawn so that this happens: it almost never ends with
# the second motion carried, so that outcome is left as it falls), and `nd` districts with a majority needed in half
# of them.
# Levels 8 to 10 (`withdraw`) keep the rules of level 7 in a body of fewer, larger caucuses (30, 40 and 72, of which
# about 18, 24 and 42 signed exactly one petition, so about 10^5, 10^7 and 10^12 sets of withdrawals) and ask which
# caucuses with the fewest members in total would have had to withdraw their signatures for the sitting to end with
# another result, and the same again if one caucus of that answer (`kept`) stays signed. A draw is used only if both
# can be done, each needs at least two caucuses, and the obvious method does not give the fewest (the largest
# signers of one petition, one after another).
LEVELS = {
    1: dict(members=7, caucuses=3, order="members", types=["own", "own", "other", "neither"], threshold=False, districts=False, void=False, chair=False, whole=True),
    2: dict(members=20, caucuses=5, order="signatures", types=["own", "own", "other", "neither", "both", "abstain"], threshold=True, districts=False, void=False, chair=False),
    3: dict(members=60, caucuses=7, order="signatures", types=["own", "own", "other", "neither", "both", "abstain", "first"], threshold=True, districts=False, void=True, chair=False),
    4: dict(members=120, caucuses=18, order="signatures", types=["own", "own", "other", "neither", "abstain", "first", "if_failed"], threshold=True, districts=True, void=True, chair=False),
    5: dict(members=240, caucuses=48, order="signatures", types=["own", "other", "neither", "abstain", "first", "if_failed", "if_failed", "spoiler"], threshold=True, districts=True, void=True, chair=True),
    6: dict(members=480, caucuses=96, order="signatures", threshold=True, districts=True, void=True, chair=True, nd=6, cross=True, boycott=True,
            types=["own", "other", "neither", "abstain", "first", "if_failed", "spoiler", "follow", "follow", "against", "quota"]),
    7: dict(members=720, caucuses=144, order="signatures", threshold=True, districts=True, void=True, chair=True, nd=6, cross=True, boycott=True,
            types=["own", "other", "abstain", "first", "if_failed", "spoiler", "follow", "follow", "against", "against", "quota", "quota"]),
}
for _level, _caucuses in ((8, 30), (9, 40), (10, 72)):
    LEVELS[_level] = dict(LEVELS[7], caucuses=_caucuses, withdraw=True)
_POSITIONS = [("to double the salt duty", "to abolish the salt duty"), ("to lengthen the militia term", "to shorten the militia term"),
              ("to open the common granary to every district", "to close the common granary to outside districts"),
              ("to move the market to the harbour", "to keep the market in the old square"), ("to raise the bridge toll", "to end the bridge toll")]
_BODY = ["Assembly", "Great Council", "Convention", "Landsmoot"]
OUTCOMES = ["first", "second", "neither"]  # which motion carries, by the order in which the two are put


def _split(rng, total, parts):
    cuts = [0] + sorted(rng.sample(range(1, total), parts - 1)) + [total]
    return [b - a for a, b in zip(cuts, cuts[1:])]


def _draw(rng, level, want, lead, sulk=None):
    row = LEVELS[level]
    n, nd = row["members"], row.get("nd", 3 if row["members"] < 30 else 4)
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
        if kind in ("follow", "against"):  # the caucus it follows comes earlier in the list; the first caucus has none to follow
            data["caucuses"][-1].update({"leader": rng.randrange(len(data["caucuses"]) - 1)} if len(data["caucuses"]) > 1 else {"vote": ["neither"]})
        if kind == "quota":
            data["caucuses"][-1]["quota"] = rng.randint(round(0.3 * n), round(0.5 * n))
    data.update({key: True for key in ("cross", "boycott") if row.get(key)})
    run = _s_run(data)
    if run is None:
        return None
    (first, _, yes, no), (carried, _, _) = run
    if sulk is not None and (yes > no) != sulk:  # whether the first motion fails with the votes on its side, which sets off the boycott
        return None
    if first != lead or want != ("neither" if carried is None else "first" if carried == first else "second"):
        return None
    for second in (False, True) if "withdraw" in row else ():
        best = _s_fewest(data, data.get("kept"))
        if best is None or len(best[1]) < 2 or best[0] == _largest(data, data.get("kept")):
            return None
        if not second:
            data["kept"] = rng.choice(best[1])  # the second question: the same, with this caucus staying signed
    return data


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


def _s_votes(data, r, pos, strength, out=None):
    """Every caucus's vote on bloc r's motion; the caucuses aligned with bloc `out` sit the vote out."""
    votes = []
    for c in data["caucuses"]:
        kind = c["vote"][0]
        if c["side"] is not None and c["side"] == out:
            votes.append(None)
        elif kind in ("follow", "against"):
            led = votes[c["leader"]]
            votes.append(led if kind == "follow" or led is None else not led)
        else:
            votes.append(strength[r] >= c["quota"] if kind == "quota" else _s_vote(c["vote"], r, pos))
    return votes


def _s_run(data, given=None):
    cs = data["caucuses"]
    if given:  # the sitting as it would go with these strengths
        strength = list(given)
    elif data["order"] == "members":
        strength = [sum(c["size"] for c in cs if c["side"] == r) for r in (0, 1)]
    else:
        strength = [sum(c["size"] * (2 if "cross" in data and c["side"] == 1 - r else 1) for c in cs if c["signed"][r] and not (data["void"] and all(c["signed"])))
                    for r in (0, 1)]
    if strength[0] == strength[1]:
        return None
    first, out, boycott = int(strength[1] > strength[0]), [], None
    for pos, r in enumerate((first, 1 - first)):
        votes = _s_votes(data, r, pos, strength, boycott)
        yes = sum(c["size"] for c, v in zip(cs, votes) if v is True)
        no = sum(c["size"] for c, v in zip(cs, votes) if v is False)
        ok = yes > no or (yes == no and data["chair"] is not None and votes[data["chair"]] is True)
        if ok and "boycott" in data:  # ahead on votes: if it fails all the same, its bloc's caucuses sit out the next vote
            boycott = r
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


def _single(data, kept=None):
    """For each petition, the caucuses that signed it alone (but for those that stay signed: one index or several),
    each as [index, members, what its withdrawal takes off the strength]."""
    kept = [kept] if isinstance(kept, int) else kept or []
    return [[[i, c["size"], c["size"] * (2 if c["side"] == 1 - r else 1)] for i, c in enumerate(data["caucuses"])
             if c["signed"][r] and not c["signed"][1 - r] and i not in kept] for r in (0, 1)]


def _s_fewest(data, kept=None):
    """-> [the fewest members of caucuses whose withdrawing their signatures gives the sitting another result (another
    motion carried, or none, or one where none was), one such set of caucuses], or None if no withdrawals do."""
    (_, base, _, _), (carried, _, _) = _s_run(data)
    tables = []
    for signers in _single(data, kept):
        table = {0: [0, []]}  # amount taken off the strength -> [fewest members, the caucuses]
        for i, size, off in signers:
            for x, (cost, who) in list(table.items()):
                if x + off not in table or cost + size < table[x + off][0]:
                    table[x + off] = [cost + size, who + [i]]
        tables.append(sorted((cost, x, who) for x, (cost, who) in table.items()))
    quotas, ends, best = sorted(c["quota"] for c in data["caucuses"] if "quota" in c), {}, None
    for cost0, x, who0 in tables[0]:
        for cost1, y, who1 in tables[1]:
            if best is not None and cost0 + cost1 >= best[0]:
                break
            s = [base[0] - x, base[1] - y]
            key = (s[0] > s[1], s[0] == s[1], bisect.bisect(quotas, s[0]), bisect.bisect(quotas, s[1]))  # the sitting goes the same way for all strengths that share this
            if key not in ends:
                run = _s_run(data, s)
                ends[key] = run and [run[1][0]]
            if ends[key] and ends[key] != [carried]:
                best = [cost0 + cost1, sorted(who0 + who1)]
    return best


def _largest(data, kept=None):
    """The members withdrawn by the obvious method: of one petition, its largest signers one after another until the
    sitting has another result; the cheaper of the two petitions (None if neither gets there)."""
    costs, carried = [], _s_run(data)[1][0]
    for signers in _single(data, kept):
        out = set()
        for i, size, _ in sorted(signers, key=lambda x: -x[1]):
            out.add(i)
            run = _s_run(dict(data, caucuses=[dict(c, signed=[False, False]) if j in out else c for j, c in enumerate(data["caucuses"])]))
            if run and run[1][0] != carried:
                costs.append(sum(data["caucuses"][j]["size"] for j in out))
                break
    return min(costs, default=None)


def solve(data):
    if "withdraw" in LEVELS[data["level"]]:
        return [[_s_fewest(view, kept)[0] for kept in (None, data["kept"])] for view in (data, _flip(data))]
    both = [_s_run(data), _s_run(_flip(data))]
    return None if None in both else both


# ---- checker: one record per member, walking through the sitting ----

def _c_run(data, given=None):
    members = [dict(c, caucus=i) for i, c in enumerate(data["caucuses"]) for _ in range(c["size"])]
    strength = [0, 0]
    for m in members:
        if data["order"] == "members":
            if m["side"] is not None:
                strength[m["side"]] += 1
        elif not (data["void"] and m["signed"][0] and m["signed"][1]):
            for r in (0, 1):
                strength[r] += m["signed"][r]
                if "cross" in data and m["signed"][r] and m["side"] is not None and m["side"] != r:
                    strength[r] += 1  # a signature from the other bloc's side counts twice
    if given:  # the sitting as it would go with these strengths
        strength = list(given)
    if strength[0] == strength[1]:
        return None
    first = 0 if strength[0] > strength[1] else 1
    failed, record, carried, sulking = [], [], None, []

    def stance(c, r):
        """What a member of caucus c does on bloc r's motion at this point of the sitting: True, False, or None for no vote."""
        kind = c["vote"][0]
        if kind == "abstain" or c["side"] in sulking:
            return None
        if kind in ("follow", "against"):
            led = stance(data["caucuses"][c["leader"]], r)
            return led if led is None or kind == "follow" else not led
        if kind == "quota":
            return not strength[r] < c["quota"]
        if kind == "for":
            return c["vote"][1] == r
        if kind == "if_failed":
            return c["vote"][1] == r and (1 - r) in failed
        if kind == "first":
            return not record
        if kind == "spoiler":
            return bool(record)
        return kind == "both"

    for r in (first, 1 - first):
        yes = no = 0
        by_district = [[0, 0] for _ in data["districts"]]
        chair_yes = False
        for m in members:
            says = stance(m, r)
            if says is None:
                continue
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
        if "boycott" in data and (yes > no or (yes == no and chair_yes)):
            sulking.append(r)  # it had the votes and failed on the rest of the test
    return [[first, strength, record[0][0], record[0][1]], [carried, record[-1][0], record[-1][1]]]


def _c_fewest(data, kept=()):
    """The fewest members of caucuses (other than those that stay signed) whose withdrawing their signatures gives the
    sitting another result, or None if no withdrawals do. can[r][m]: the amounts that caucuses with exactly m members in total can take
    off petition r's strength, one bit per amount."""
    (_, base, _, _), (carried, _, _) = _c_run(data)
    can = []
    for r in (0, 1):
        can.append([1])
        for c in data["caucuses"]:
            if c["signed"][r] and not c["signed"][1 - r] and data["caucuses"].index(c) not in kept:
                off = c["size"] * 2 if c["side"] is not None and c["side"] != r else c["size"]
                can[r] += [0] * c["size"]
                for m in range(len(can[r]) - 1, c["size"] - 1, -1):
                    can[r][m] |= can[r][m - c["size"]] << off
    quotas, ends = [c["quota"] for c in data["caucuses"] if "quota" in c], {}
    for total in range(len(can[0]) + len(can[1]) - 1):
        for m in range(max(0, total - len(can[1]) + 1), min(total, len(can[0]) - 1) + 1):
            for x in [x for x in range(can[0][m].bit_length()) if can[0][m] >> x & 1]:
                for y in [y for y in range(can[1][total - m].bit_length()) if can[1][total - m] >> y & 1]:
                    s = [base[0] - x, base[1] - y]
                    key = (s[0] > s[1], s[0] < s[1], tuple(s[0] >= q for q in quotas), tuple(s[1] >= q for q in quotas))
                    if key not in ends:
                        run = _c_run(data, s)
                        ends[key] = run and [run[1][0]]
                    if ends[key] and ends[key] != [carried]:
                        return total
    return None


def check(data):
    if "withdraw" in LEVELS[data["level"]]:
        return [[_c_fewest(view, kept) for kept in ((), (data["kept"],))] for view in (data, _flip(data))]
    both = [_c_run(data), _c_run(_flip(data))]
    return None if None in both else both


# ---- text ----

def _vote_text(data, c):
    vote = c["vote"]
    kind = vote[0]
    if kind in ("follow", "against"):
        led = data["caucuses"][c["leader"]]["name"]
        return f"votes on each motion as the {led} caucus does" if kind == "follow" else f"votes on each motion the opposite of what the {led} caucus votes, and abstains when it abstains"
    if kind == "quota":
        return f"votes Yes on a motion whose strength is at least {c['quota']} and No on a motion of lower strength"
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
                 + ("; a caucus that signed both petitions counts for neither" if data["void"] else "")
                 + ("; the members of a caucus that signed the petition of the bloc it is not aligned with, while aligned with the other bloc, count twice" if "cross" in data else "")
                 + ". The motion with the greater strength is put first.")
    test = "The first motion is put to a vote. It carries only if it gets more Yes than No votes"
    if data["threshold"]:
        test += f", and at least {data['threshold']} Yes votes"
    if data["need_districts"]:
        test += f", and more Yes than No votes among the members from each of at least {data['need_districts']} of the {len(data['districts'])} districts"
    test += ". Members who abstain cast no vote."
    if data["chair"] is not None:
        test += f" If Yes and No are level over the whole body, the motion counts as having more Yes votes only if the {cs[data['chair']]['name']} caucus, which holds the chair, voted Yes on it."
    lines += [f"1. {order}", f"2. {test}", "3. If the first motion carries, the second is not put. If it fails, the second motion is put to a vote under the same test."]
    if "boycott" in data:
        lines.append("4. Boycott: if the first motion fails although it has more Yes than No votes (the chair's rule included), every caucus aligned with its bloc "
                     "abstains on the second motion, whatever its commitment; a caucus that votes as, or the opposite of, an abstaining caucus abstains too.")
    lines += ["", "Caucuses (members, district, alignment):"]
    for c in cs:
        aligned = "unaligned" if c["side"] is None else f"aligned with the {blocs[c['side']]}"
        signed = ""
        if data["order"] == "signatures":
            signed = {(True, True): "signed both petitions; ", (False, False): "signed neither petition; ", (True, False): f"signed the {blocs[0]} petition; ",
                      (False, True): f"signed the {blocs[1]} petition; "}[tuple(c["signed"])]
        lines.append(f"- {c['name']} ({c['size']} member{'s' if c['size'] > 1 else ''}, {data['districts'][c['district']]}, {aligned}): {signed}{_vote_text(data, c)}.")
    return "\n".join(lines)


def make(seed, level):
    want, lead = OUTCOMES[seed % len(OUTCOMES)], seed // len(OUTCOMES) % 2
    sulk = bool(seed // 6 % 2) if "boycott" in LEVELS[level] and want == "neither" else None
    data, answers, rejected = build("evenhanded", seed, level, lambda rng, lv: _draw(rng, lv, want, lead, sulk), solve, check, tries=5000)
    blocs, questions, texts = data["blocs"], [], []
    if "withdraw" in LEVELS[level]:
        assert answers[0] == answers[1], "the copies must mirror each other"
        for copy, view in zip("ab", (data, _flip(data))):
            for i, (kept, fewest) in enumerate(zip((None, data["kept"]), answers[0])):
                q = ("Question. Suppose some caucuses had withdrawn their signatures before the sitting: such a caucus counts as having signed neither petition, "
                     "and nothing else changes, every voting commitment included. Which caucuses, with the fewest members in total, would have had to withdraw for "
                     "the sitting to end with another result (the other motion carried, or neither, or one where neither was)"
                     + ("" if kept is None else f", if the {data['caucuses'][kept]['name']} caucus does not withdraw")
                     + "? The two strengths must not end level. If several sets of caucuses have equally few members, any one of them is a full answer.\n"
                     'End with a last line in exactly this form: FINAL: ["<caucus>", ...]')
                final = json.dumps([data["caucuses"][j]["name"] for j in _s_fewest(data, kept)[1]])
                questions.append({"q": q, "text": render(view), "pair": i, "copy": copy, "answer": {"fewest": fewest, "kept": kept, "sitting": view},
                                  "roles": {norm(blocs[r]): f"side{r if copy == 'a' else 1 - r}" for r in (0, 1)}, "whole": False, "final": final})
        questions.sort(key=lambda q: (q["copy"], q["pair"]))
        return {"text": questions[0]["text"], "questions": questions, "rejected": rejected, "data": data}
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
    if "fewest" in a:  # from level 8: 1 for any set of caucuses with the fewest members that gives another result, 0 for any other
        cs = a["sitting"]["caucuses"]
        who = [[i for i, c in enumerate(cs) if same(x, c["name"])] for x in o] if isinstance(o, list) else []
        out = {w[0] for w in who if w}
        if not who or len(out) != len(who) or a["kept"] in out:
            return 0.0
        run = _s_run(dict(a["sitting"], caucuses=[dict(c, signed=[False, False]) if i in out else c for i, c in enumerate(cs)]))
        return float(bool(run) and run[1][0] != _s_run(a["sitting"])[1][0] and sum(cs[i]["size"] for i in out) == a["fewest"])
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
