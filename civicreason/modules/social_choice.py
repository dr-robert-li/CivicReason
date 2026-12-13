"""social_choice: outcomes of an election under stated rules, from ranked ballots cast in groups.

Solver: works on the grouped profile through first-preference and pairwise tables. Checker: expands the groups
into single ballots and counts each rule ballot by ballot. Ties never need a redraw: the rules state a tie-break.
"""
import json
from collections import Counter
from fractions import Fraction

from civicreason.common import build, fraction, get, listing, obj, plain, same, words

# One row per level; a new level is a new row. size: voters, cast in `blocs` groups of identical ballots (small
# counts, so the work is in the rules, not in tallying). depth: candidates, and which rules are asked: rounds of
# elimination, head-to-head cycles, results imposed on a district, a withdrawal, voters joining. `rounds` is the
# least number of instant-runoff eliminations a draw must need (a race decided at once is not used at that level).
# Units: plurality, runoff, borda, irv, coombs, baldwin, condorcet, approval, imposed, without:<rule>,
# join:<rule> (runoff, irv or coombs; one per question).
# The two hardest levels are long as well as deep: 120 and 240 voters, in more groups of the same small size.
# whole: the item counts only when every asked result is right (level 1, where one result alone is one of a few).
# Levels 6 and 7 add two counts that run in rounds, each round depending on the one before: Coombs (elimination by
# last places) and Borda elimination (the points are counted afresh after each elimination), with more candidates,
# so more head-to-head contests and more rounds, each also asked after a withdrawal.
LEVELS = {
    1: dict(voters=7, blocs=4, candidates=3, rounds=0, q1=["plurality", "borda"], q2=["condorcet", "runoff"], whole=True),
    2: dict(voters=21, blocs=6, candidates=4, rounds=1, q1=["plurality", "runoff", "borda"], q2=["condorcet", "approval"]),
    3: dict(voters=60, blocs=9, candidates=5, rounds=2, q1=["plurality", "runoff", "irv"], q2=["condorcet", "approval", "imposed"]),
    4: dict(voters=120, blocs=24, candidates=6, rounds=3, q1=["irv", "borda", "without:irv"], q2=["condorcet", "imposed", "join:runoff"]),
    5: dict(voters=240, blocs=60, candidates=7, rounds=4, q1=["irv", "without:irv", "join:irv"], q2=["condorcet", "imposed", "without:condorcet", "join:runoff"]),
    6: dict(voters=360, blocs=90, candidates=9, rounds=6, q1=["irv", "without:irv", "join:irv", "coombs", "without:coombs"],
            q2=["condorcet", "imposed", "without:condorcet", "baldwin", "join:runoff"]),
    7: dict(voters=440, blocs=110, candidates=10, rounds=7, q1=["irv", "without:irv", "coombs", "without:coombs", "join:coombs"],
            q2=["condorcet", "imposed", "baldwin", "without:baldwin", "join:irv"]),
}
_OFFICE = ["Warden", "Speaker", "Harbour Reeve", "Archivist", "Tribune", "Steward"]
_RULE = {
    "plurality": "Plurality: the candidate with the most first preferences wins.",
    "runoff": "Runoff: the two candidates with the most first preferences go to a second round, where each voter counts for whichever of the "
              "two they rank higher; the one with more votes wins.",
    "borda": "Borda count: with m candidates in the race, a ballot gives m-1 points to its first choice, m-2 to its second, and so on down "
             "to 0 for its last; the candidate with the most points wins.",
    "irv": "Instant runoff: count every ballot for its highest-ranked candidate still in the race. A candidate with more than half of all "
           "ballots wins. Otherwise the candidate with the fewest ballots is eliminated and the count is repeated.",
    "coombs": "Coombs count: count every ballot for its highest-ranked candidate still in the race. A candidate with more than half of all "
              "ballots wins. Otherwise the candidate whom the most ballots rank last among those still in the race is eliminated and the count is repeated.",
    "baldwin": "Borda elimination: every ballot gives points among the candidates still in the race (with k of them left, k-1 points to the one it "
               "ranks highest of them, down to 0 for the one it ranks lowest). The candidate with the fewest points is eliminated and the points are "
               "counted afresh among the rest, until one candidate is left, who wins.",
    "condorcet": "Head-to-head: X beats Y when strictly more voters rank X above Y than rank Y above X; a level contest is won by neither. "
                 "A Condorcet winner beats every other candidate head-to-head; there may be none.",
    "approval": "Approval: each voter approves the stated number of candidates from the top of their ballot; the candidate with the most "
                "approvals wins. A candidate is endorsed when at least {quota}% of all voters approve them.",
    "imposed": "A head-to-head result \"X beats Y\" is imposed on a district when X beats Y among all voters while every voter of that "
               "district ranks Y above X.",
    "without": "If a candidate withdraws, every ballot keeps its order among the candidates who remain.",
}


def _draw(rng, level):
    row = LEVELS[level]
    m, n = row["candidates"], row["voters"]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "office": rng.choice(_OFFICE), "candidates": words(rng, m), "districts": words(rng, 4),
            "ask": [row["q1"], row["q2"]], "quota": rng.choice([40, 50, 60]), "minority": None, "blocs": []}
    cuts = [0] + sorted(rng.sample(range(1, n), row["blocs"] - 1)) + [n]
    base = rng.sample(range(m), m)
    k = min(m, 5)  # camps of like-minded voters; rotations of one order make head-to-head cycles likely
    camps = [base[i:] + base[:i] for i in range(k)] if rng.random() < 0.5 else [rng.sample(range(m), m) for _ in range(k)]
    for lo, hi in zip(cuts, cuts[1:]):
        rank = list(rng.choice(camps))
        for _ in range(rng.randint(0, 2)):
            i = rng.randrange(m - 1)
            rank[i], rank[i + 1] = rank[i + 1], rank[i]
        data["blocs"].append({"district": rng.randrange(1, 4), "count": hi - lo, "rank": rank, "approve": rng.randint(1, max(1, m - 2))})
    if "imposed" in row["q1"] + row["q2"]:
        # district 0 is a minority that unanimously ranks a popular candidate last
        small = sorted(range(len(data["blocs"])), key=lambda i: (data["blocs"][i]["count"], i))[:2]
        if 3 * sum(data["blocs"][i]["count"] for i in small) > n:
            return None
        data["minority"] = 0
        for i in small:
            b = data["blocs"][i]
            b["district"], b["rank"] = 0, [c for c in b["rank"] if c != camps[0][0]] + [camps[0][0]]
    if len(_s_irv(_s_ballots(data, set(), 0), list(range(m)), data)[2]) < row["rounds"]:
        return None
    data["out"] = rng.randrange(m)
    x = rng.randrange(m)
    data["join"] = {"cand": x, "rank": [x] + rng.sample([c for c in range(m) if c != x], m - 1)}
    return data


def _answers(data, ballots, rules):
    """The asked units of both questions, with the rule table and ballot representation of one side."""
    cands = list(range(len(data["candidates"])))
    total = sum(b["count"] for b in data["blocs"])
    out = []
    for units in data["ask"]:
        row = []
        for unit in units:
            kind, _, rule = unit.partition(":")
            if kind == "without":
                row.append(rules[rule](ballots(data, {data["out"]}, 0), [c for c in cands if c != data["out"]], data))
            elif kind == "join":  # total + 1 extra first preferences are always a majority, so the search ends
                row.append(next(k for k in range(total + 2) if rules[rule](ballots(data, set(), k), cands, data)[0] == data["join"]["cand"]))
            else:
                row.append(rules[kind](ballots(data, set(), 0), cands, data))
            if kind == "imposed" and not row[-1]:
                return None
        out.append(row)
    return out


# ---- solver: grouped profile, tables ----

def _s_ballots(data, out, extra):
    prof = Counter()
    for b in data["blocs"]:
        prof[tuple(c for c in b["rank"] if c not in out), b["approve"], b["district"]] += b["count"]
    if extra:
        prof[tuple(data["join"]["rank"]), 1, -1] += extra
    return prof


def _lead(score, cands):
    return min(cands, key=lambda c: (-score[c], c))


def _s_firsts(prof, live):
    f = dict.fromkeys(live, 0)
    for (rank, _, _), n in prof.items():
        f[next(c for c in rank if c in f)] += n
    return f


def _s_pairs(prof, cands):
    pair = {a: dict.fromkeys(cands, 0) for a in cands}
    for (rank, _, _), n in prof.items():
        for i, a in enumerate(rank):
            for b in rank[i + 1:]:
                pair[a][b] += n
    return pair


def _s_plurality(prof, cands, data):
    f = _s_firsts(prof, cands)
    w = _lead(f, cands)
    return [w, f[w]]


def _s_runoff(prof, cands, data):
    f = _s_firsts(prof, cands)
    a = _lead(f, cands)
    b = _lead(f, [c for c in cands if c != a])
    pair = _s_pairs(prof, cands)
    w = _lead({a: pair[a][b], b: pair[b][a]}, [a, b])
    return [w, pair[w][a + b - w]]


def _s_borda(prof, cands, data):
    pts = dict.fromkeys(cands, 0)
    for (rank, _, _), n in prof.items():
        for place, c in enumerate(rank):
            pts[c] += n * (len(rank) - 1 - place)
    w = _lead(pts, cands)
    return [w, pts[w]]


def _s_irv(prof, cands, data):
    live, gone, total = list(cands), [], sum(prof.values())
    while True:
        f = _s_firsts(prof, live)
        w = _lead(f, live)
        if 2 * f[w] > total:
            return [w, f[w], gone]
        loser = max(live, key=lambda c: (-f[c], c))
        live.remove(loser)
        gone.append(loser)


def _s_coombs(prof, cands, data):
    live, gone, total = list(cands), [], sum(prof.values())
    while True:
        f = _s_firsts(prof, live)
        w = _lead(f, live)
        if 2 * f[w] > total:
            return [w, f[w], gone]
        last = _s_firsts(Counter({(rank[::-1], k, d): n for (rank, k, d), n in prof.items()}), live)
        loser = max(live, key=lambda c: (last[c], c))
        live.remove(loser)
        gone.append(loser)


def _s_baldwin(prof, cands, data):
    pair, live, gone = _s_pairs(prof, cands), list(cands), []
    while len(live) > 1:  # points among the live candidates are sums of head-to-head counts
        pts = {a: sum(pair[a][b] for b in live if b != a) for a in live}
        loser = max(live, key=lambda c: (-pts[c], c))
        live.remove(loser)
        gone.append(loser)
    return [live[0], pts[live[0]], gone]


def _s_condorcet(prof, cands, data):
    pair = _s_pairs(prof, cands)
    wins = [sum(pair[a][b] > pair[b][a] for b in cands if b != a) for a in cands]
    top = [a for a, w in zip(cands, wins) if w == len(cands) - 1]
    return [top[0] if top else None, wins]


def _s_approval(prof, cands, data):
    ap = dict.fromkeys(cands, 0)
    for (rank, k, _), n in prof.items():
        for c in rank[:k]:
            ap[c] += n
    w = _lead(ap, cands)
    return [w, ap[w], [c for c in cands if 100 * ap[c] >= data["quota"] * sum(prof.values())]]


def _s_imposed(prof, cands, data):
    inner = {key: n for key, n in prof.items() if key[2] == data["minority"]}
    pair, mine, size = _s_pairs(prof, cands), _s_pairs(inner, cands), sum(inner.values())
    return [[a, b] for a in cands for b in cands if a != b and pair[a][b] > pair[b][a] and mine[b][a] == size]


def solve(data):
    return _answers(data, _s_ballots, {"plurality": _s_plurality, "runoff": _s_runoff, "borda": _s_borda, "irv": _s_irv, "coombs": _s_coombs,
                                       "baldwin": _s_baldwin, "condorcet": _s_condorcet, "approval": _s_approval, "imposed": _s_imposed})


# ---- checker: one ballot per voter, counted directly ----

def _c_ballots(data, out, extra):
    votes = []
    for b in data["blocs"]:
        for _ in range(b["count"]):
            votes.append(([c for c in b["rank"] if c not in out], b["approve"], b["district"]))
    return votes + [(list(data["join"]["rank"]), 1, -1)] * extra


def _most(score, cands):
    best = cands[0]
    for c in cands[1:]:
        if score[c] > score[best]:
            best = c
    return best


def _prefer(votes, a, b):
    return sum(r.index(a) < r.index(b) for r, _, _ in votes)


def _c_plurality(votes, cands, data):
    f = {c: sum(r[0] == c for r, _, _ in votes) for c in cands}
    w = _most(f, cands)
    return [w, f[w]]


def _c_runoff(votes, cands, data):
    f = {c: sum(r[0] == c for r, _, _ in votes) for c in cands}
    a = _most(f, cands)
    b = _most(f, [c for c in cands if c != a])
    va, vb = _prefer(votes, a, b), _prefer(votes, b, a)
    return [b, vb] if vb > va or (vb == va and b < a) else [a, va]


def _c_borda(votes, cands, data):
    pts = dict.fromkeys(cands, 0)
    for r, _, _ in votes:
        for i in range(len(r)):
            pts[r[i]] += len(r[i + 1:])  # one point for every candidate ranked below
    w = _most(pts, cands)
    return [w, pts[w]]


def _c_irv(votes, cands, data):
    gone = []
    while True:
        live = [c for c in cands if c not in gone]
        f = dict.fromkeys(live, 0)
        for r, _, _ in votes:
            for c in r:
                if c not in gone:
                    f[c] += 1
                    break
        w = _most(f, live)
        if f[w] * 2 > len(votes):
            return [w, f[w], gone]
        low = live[0]
        for c in live[1:]:
            if f[c] <= f[low]:
                low = c
        gone.append(low)


def _c_coombs(votes, cands, data):
    gone = []
    while True:
        live = [c for c in cands if c not in gone]
        top, bottom = dict.fromkeys(live, 0), dict.fromkeys(live, 0)
        for r, _, _ in votes:
            left = [c for c in r if c not in gone]
            top[left[0]] += 1
            bottom[left[-1]] += 1
        w = _most(top, live)
        if top[w] * 2 > len(votes):
            return [w, top[w], gone]
        worst = live[0]
        for c in live[1:]:
            if bottom[c] >= bottom[worst]:
                worst = c
        gone.append(worst)


def _c_baldwin(votes, cands, data):
    gone = []
    while True:
        live = [c for c in cands if c not in gone]
        pts = dict.fromkeys(live, 0)
        for r, _, _ in votes:
            left = [c for c in r if c not in gone]
            for place, c in enumerate(left):
                pts[c] += len(left) - 1 - place
        low = live[0]
        for c in live[1:]:
            if pts[c] <= pts[low]:
                low = c
        gone.append(low)
        if len(live) == 2:
            w = live[0] if low == live[1] else live[1]
            return [w, pts[w], gone]


def _c_condorcet(votes, cands, data):
    wins = [sum(_prefer(votes, a, b) > _prefer(votes, b, a) for b in cands if b != a) for a in cands]
    top = [a for a, w in zip(cands, wins) if w == len(cands) - 1]
    return [top[0] if top else None, wins]


def _c_approval(votes, cands, data):
    ap = {c: sum(c in r[:k] for r, k, _ in votes) for c in cands}
    w = _most(ap, cands)
    return [w, ap[w], [c for c in cands if Fraction(ap[c], len(votes)) >= Fraction(data["quota"], 100)]]


def _c_imposed(votes, cands, data):
    inner = [v for v in votes if v[2] == data["minority"]]
    return [[a, b] for a in cands for b in cands if a != b and _prefer(votes, a, b) > _prefer(votes, b, a)
            and all(r.index(b) < r.index(a) for r, _, _ in inner)]


def check(data):
    return _answers(data, _c_ballots, {"plurality": _c_plurality, "runoff": _c_runoff, "borda": _c_borda, "irv": _c_irv, "coombs": _c_coombs,
                                       "baldwin": _c_baldwin, "condorcet": _c_condorcet, "approval": _c_approval, "imposed": _c_imposed})


# ---- text ----

def render(data):
    names, kinds = data["candidates"], {u.split(":")[-1] for q in data["ask"] for u in q} | {u.split(":")[0] for q in data["ask"] for u in q}
    if "imposed" in kinds:
        kinds.add("condorcet")
    lines = [f"{data['polity']} is electing its {data['office']}. {sum(b['count'] for b in data['blocs'])} voters rank all {len(names)} candidates, "
             f"who are listed here in ballot-paper order: {listing(names)}.", "", "Rules."]
    lines += ["- " + _RULE[k].format(quota=data["quota"]) for k in _RULE if k in kinds]
    lines += ["- Ties: whenever candidates are level on votes or points, the one earlier in ballot-paper order is treated as ahead of the other "
              "(so of two candidates level for elimination, the later one is eliminated).", "",
              "Ballots. Each line is a group of voters from one district who cast identical ballots, best first:"]
    for i, b in enumerate(data["blocs"], 1):
        approve = f"; each approves their top {b['approve']}" if "approval" in kinds else ""
        lines.append(f"{i}. {b['count']} voter{'s' if b['count'] > 1 else ''} from {data['districts'][b['district']]}: " + " > ".join(names[c] for c in b["rank"]) + approve + ".")
    return "\n".join(lines)


def _unit(data, unit, value):
    """-> (answer key, what is asked, format shown to the model, expected structure) for one unit."""
    names, (kind, _, rule) = data["candidates"], unit.partition(":")
    base = rule or kind
    live = [c for c in range(len(names)) if not (kind == "without" and c == data["out"])]
    if kind == "join":
        j = data["join"]
        ask = (f"the smallest number of extra voters, all casting the ballot {' > '.join(names[c] for c in j['rank'])}, that makes {names[j['cand']]} "
               f"the {dict(irv='instant-runoff', coombs='Coombs').get(rule, rule)} winner (0 if {names[j['cand']]} wins already)")
        return "join", ask, "<integer>", value
    if base == "imposed":
        ask, form = f"every head-to-head result imposed on the {data['districts'][data['minority']]} district", '[["<winner>", "<loser>"], ...]'
        want = {"anyorder": [[names[a], names[b]] for a, b in value]}
    elif base == "condorcet":
        ask = "the Condorcet winner (or \"none\") and the number of head-to-head contests each candidate wins"
        form = '["<name or none>", {"<candidate>": <contests won>, ...}]'
        want = ["none" if value[0] is None else names[value[0]], {names[c]: w for c, w in zip(live, value[1])}]
    elif base == "approval":
        ask, form = "the approval winner, their approvals, and every endorsed candidate", '["<name>", <approvals>, ["<endorsed>", ...]]'
        want = [names[value[0]], value[1], {"anyorder": [names[c] for c in value[2]]}]
    elif base in ("irv", "coombs", "baldwin"):
        ask = f"the {'instant-runoff' if base == 'irv' else 'Coombs'} winner, their ballots in the deciding count, and the candidates eliminated before it, in order"
        form = '["<name>", <ballots>, ["<first eliminated>", ...]]'
        if base == "baldwin":
            ask, form = "the Borda-elimination winner, their points in the last count, and the candidates eliminated, in order", form.replace("ballots", "points")
        want = [names[value[0]], value[1], [names[c] for c in value[2]]]
    else:
        what = {"plurality": "first preferences", "runoff": "second-round votes", "borda": "points"}[base]
        ask, form = f"the {'Borda' if base == 'borda' else base} winner and their {what}", f'["<name>", <{what}>]'
        want = [names[value[0]], value[1]]
    if kind == "without":
        return f"{base}_without", f"if {names[data['out']]} withdraws: {ask}", form, want
    return base, ask, form, want


def make(seed, level):
    data, answer, rejected = build("social_choice", seed, level, _draw, solve, check)
    questions = []
    for units, values in zip(data["ask"], answer):
        parts = [_unit(data, u, v) for u, v in zip(units, values)]
        text = "Question. Give: " + "; ".join(f"({chr(97 + i)}) {ask}" for i, (_, ask, _, _) in enumerate(parts)) + "."
        form = "{" + ", ".join(f'"{key}": {form}' for key, _, form, _ in parts) + "}"
        want = {key: w for key, _, _, w in parts}
        questions.append({"q": f"{text}\nEnd with a last line in exactly this form: FINAL: {form}", "answer": want,
                          "whole": LEVELS[level].get("whole", False), "final": json.dumps(plain(want))})
    return {"text": render(data), "questions": questions, "rejected": rejected, "data": data}


def score(question, final):
    """Fraction of the asked results that are exactly right; where the level's row says `whole`, 1 only when all are."""
    o = obj(final)
    units = [same(get(o, key), want) for key, want in question["answer"].items()]
    return float(all(units)) if question["whole"] else fraction(units)
