"""agenda: blocs with fixed rankings, where the result depends on the procedure and on who sets it.

First answer: how each option fares in pairwise votes, whether any option beats every other (often none does),
and what a stated agenda of votes adopts; at depth the blocs vote with foresight. Second answer: the winner
under a counting rule, and every bloc that could get something it truly ranks higher by misreporting.
Solver: a table of pairwise margins, the survivor rule for foresight, and a constructive test for misreports.
Checker: ballots counted bloc by bloc, the tree of votes played out, and every possible misreport tried.
Past level 5 the first question also asks which options the chair could get adopted by reordering the agenda
(the last `free` places of it). Solver: the survivor rule run back from the end of every such order at once,
orders that have left the same survivors taken together. Checker: the tree of votes played out for each order.
With eight options a bloc has 40,320 rankings to report, too many to count out for every bloc, so there the
checker builds each ranking place by place from the top and gives a start up once no ending of it can win.
"""
import functools
import itertools
import json
import sys

from civicreason.common import fraction, get, named, obj, same, same_set
from civicreason.dilemmas import engine

NAME = "agenda"
# One row per level. size: n blocs. depth: m options, whether the blocs vote with foresight, the counting rule
# of the second question, the share of scenarios in which no option beats every other, and `free`: how many
# places at the end of the agenda the chair may reorder (asked about where it is set).
LEVELS = {
    1: dict(n=3, m=3, foresight=False, rule="plurality", cycle=0.3),
    2: dict(n=4, m=3, foresight=False, rule="plurality", cycle=0.3),
    3: dict(n=5, m=4, foresight=False, rule="points", cycle=0.6),
    4: dict(n=8, m=5, foresight=True, rule="points", cycle=0.6),
    5: dict(n=13, m=7, foresight=True, rule="points", cycle=0.7),
    6: dict(n=19, m=8, foresight=True, rule="points", cycle=0.8, free=4),
    7: dict(n=25, m=8, foresight=True, rule="points", cycle=0.8, free=8),
    # from level 8 the second question is a search: the cheapest set of priced deals with blocs over single contests that
    # gets one option the seats its sponsors need in its contest with every other option
    8: dict(n=13, m=7, foresight=True, rule="points", cycle=0.7, menu=18),
    9: dict(n=17, m=8, foresight=True, rule="points", cycle=0.8, menu=24),
    10: dict(n=25, m=8, foresight=True, rule="points", cycle=0.8, menu=32),
}
_RULE = {"plurality": "each bloc reports a ranking, and its seats go to the option at the top of it; the option with the most seats wins",
         "points": "each bloc reports a ranking, and gives each option its seats times the number of options placed below that option in the "
                   "reported ranking; the option with the most points wins"}


def draw(rng, level, arch):
    row = LEVELS[level]
    n, m = row["n"], row["m"]
    w = engine.frame(rng, arch, n, m)
    seats = [rng.randint(1, 9) for _ in range(n)]
    seats[0] += 1 - sum(seats) % 2  # an odd total: no pairwise vote is tied
    if max(seats) * 2 > sum(seats):
        return None  # no bloc decides alone
    # What the words say of a ranking is its two ends. A bloc does not put first an option that usually hurts its role, or last one
    # that usually helps it, except for the ends listed in w["turn"] as [bloc, end, reason]: one in six, and at least one. At level 1
    # half the draws have none: three blocs whose rankings run in a circle seldom leave room for exactly one such end.
    usual = w["usual"]
    against = lambda b, end: [o for o in range(m) if usual[o][b] == (1 if end else -1)]
    ends = [(b, end) for b in range(n) for end in (0, -1) if usual[0][b] is not None and len(against(b, end)) < m]
    can = [e for e in ends if against(*e)]
    turn = rng.sample(can, min(len(can), max(1, (len(ends) + 3) // 6))) if level > 1 or rng.random() < 0.5 else []
    ranks = []
    for b in range(n):
        first, last = ([o for o in range(m) if ((b, end) in turn) == (o in against(b, end)) or (b, end) not in ends] for end in (0, -1))
        r = [rng.choice(first)]
        if not set(last) - set(r):
            return None
        r.append(rng.choice(sorted(set(last) - set(r))))
        ranks.append(r[:1] + rng.sample(sorted(set(range(m)) - set(r)), m - 2) + r[1:])
    w.update(seats=seats, ranks=ranks, order=rng.sample(range(m), m), foresight=row["foresight"], rule=row["rule"],
             turn=engine.reasons(rng, sorted(turn)), free=row.get("free", 0))
    s = solve(w)
    if (s["top"] is None) != (arch["lot"] < row["cycle"]) or (not s["gainers"] and rng.random() < 0.97) or len(s["gainers"]) == n:
        return None
    if s["top"] is None and row["foresight"] and s["adopted"] == _s_adopted(w, _margins(w), False):
        return None  # where foresight is asked for, it changes what is adopted
    if w["free"] and s["top"] is None and len(s["possible"]) == 1 and rng.random() < 0.9:
        return None  # where the chair's choice of order is asked about, it mostly has more than one result
    if s["gainers"] == _wordy(ranks)[1] and rng.random() < 0.5:
        return None  # who could gain by misreporting is a matter of the seats: half the draws where the first choices alone give it away are not used
    if "menu" in row:  # a deal fixes how two blocs vote in one contest each of the sponsored option: [bloc, rival, for the option or against it]
        w["sponsored"] = rng.randrange(m)
        pairs = rng.sample([(b, y) for b in range(n) for y in range(m) if y != w["sponsored"]], 2 * row["menu"])
        w["menu"] = [{"cost": rng.randint(40, 80), "deals": [[b, y, rng.random() < 0.6] for b, y in pairs[2 * i:2 * i + 2]]} for i in range(row["menu"])]
        w["goal"] = engine.red_lines(rng, w, lambda chosen: _s_ends(w, chosen))
        if not w["goal"]:
            return None
    return w


def _wordy(ranks):
    """What a reader of the words alone expects: the option most blocs put first wins, and every bloc that put another one first could gain."""
    firsts = [r[0] for r in ranks]
    top = max(sorted(set(firsts)), key=firsts.count)
    return top, [b for b, f in enumerate(firsts) if f != top]


def _margins(w):
    """beats[x][y]: seats ranking x above y minus seats ranking y above x."""
    m = len(w["levers"])
    place = [{o: i for i, o in enumerate(r)} for r in w["ranks"]]
    return [[sum(s if p[x] < p[y] else -s for s, p in zip(w["seats"], place)) if x != y else 0 for y in range(m)] for x in range(m)]


def _s_adopted(w, beats, foresight):
    order = w["order"]
    if not foresight:
        alive = order[0]
        for x in order[1:]:
            alive = x if beats[x][alive] > 0 else alive
        return alive
    stand = [order[-1]]  # what each later stage would end in; an option survives only if it beats all of these
    for x in reversed(order[:-1]):
        stand.append(x if all(beats[x][z] > 0 for z in set(stand)) else stand[-1])
    return stand[-1]


def _s_possible(w, beats):
    """The options that some order of the agenda's last `free` places gets adopted, the blocs voting with foresight."""
    cut = len(w["order"]) - w["free"]

    @functools.lru_cache(maxsize=None)
    def back(left, stand, last):
        """From the end of the agenda backwards: `left` are the free options not yet placed, `stand` the survivors so far, `last` the latest of them."""
        if not left:
            for x in reversed(w["order"][:cut]):
                if all(beats[x][z] > 0 for z in stand):
                    stand, last = stand | {x}, x
            return {last}
        out = set()
        for x in left:
            through = all(beats[x][z] > 0 for z in stand)
            out |= back(left - {x}, stand | {x} if through else stand, x if through else last)
        return out

    return sorted(back(frozenset(w["order"][cut:]), frozenset(), None))


def _tally(w, ranks):
    """Winner under the counting rule from reported rankings; ties go to the option listed first."""
    m = len(w["levers"])
    pts = [0] * m
    for s, r in zip(w["seats"], ranks):
        for i, o in enumerate(r):
            pts[o] += s * (m - 1 - i) if w["rule"] == "points" else s * (i == 0)
    return pts.index(max(pts)), pts


def _s_gains(w, b, winner):
    """Can bloc b, alone, bring about an option it ranks above the winner?"""
    m, s, mine = len(w["levers"]), w["seats"][b], w["ranks"][b]
    _, rest = _tally(w, w["ranks"][:b] + [[]] + w["ranks"][b + 1:])  # the other blocs' count
    ahead = lambda x, px, o, po: px > po or (px == po and x < o)
    for x in mine[:mine.index(winner)]:
        if w["rule"] == "plurality":
            if all(ahead(x, rest[x] + s, o, rest[o]) for o in range(m) if o != x):
                return True
            continue
        mark, left = rest[x] + s * (m - 1), [o for o in range(m) if o != x]
        for p in range(m - 2, -1, -1):  # hand out the next most points to anyone who stays behind x with them
            fit = next((o for o in left if ahead(x, mark, o, rest[o] + s * p)), None)
            if fit is None:
                break
            left.remove(fit)
        if not left:
            return True
    return False


def _s_ends(w, chosen):
    """The seats the sponsored option gets in its contest with each other option, with the chosen deals struck."""
    x, place = w["sponsored"], [{o: i for i, o in enumerate(r)} for r in w["ranks"]]
    seats = {y: sum(s for s, p in zip(w["seats"], place) if p[x] < p[y]) for y in range(len(w["levers"])) if y != x}
    for i in chosen:
        for b, y, backs in w["menu"][i]["deals"]:
            seats[y] += w["seats"][b] * (backs - (place[b][x] < place[b][y]))
    return list(seats.values())


def solve(w):
    out = _solve(w)
    if "menu" in w:
        out["found"] = engine.cheapest(w, lambda chosen: _s_ends(w, chosen))
    return out if out.get("found", 1) else None


def _solve(w):
    beats, m = _margins(w), len(w["levers"])
    wins = [sum(v > 0 for v in row) for row in beats]
    winner, pts = _tally(w, w["ranks"])
    return {"wins": wins, "top": wins.index(m - 1) if m - 1 in wins else None, "adopted": _s_adopted(w, beats, w["foresight"]),
            "winner": winner, "count": pts[winner], "gainers": [b for b in range(len(w["actors"])) if _s_gains(w, b, winner)],
            **({"possible": _s_possible(w, beats)} if w["free"] else {})}


def _c_vote(w, x, y):
    """Which of x and y has more seats behind it, each bloc backing the one it ranks higher."""
    for_x = sum(s for s, r in zip(w["seats"], w["ranks"]) if r.index(x) <= r.index(y))
    return x if for_x > sum(w["seats"]) - for_x else y


def _c_can(w, rest, s, x):
    """Is there a ranking that a bloc of s seats could report, on top of the others' count `rest`, under which x wins? Rankings are built
    place by place from the top; a start is given up once some other option is sure to finish ahead of x however the rest is filled in."""
    m = len(rest)
    give = lambda p: s * (p if w["rule"] == "points" else p == m - 1)  # what the bloc adds to an option it leaves p options below

    def go(left, p, mark, placed):
        """left: options not yet placed. p: how many are still unplaced, less one. mark: x's count once placed. placed: counts of the others placed."""
        most = rest[x] + give(p) if mark is None else mark  # the most x can end with
        if any(c > most or (c == most and o < x) for o, c in placed + [(o, rest[o]) for o in left if o != x]):
            return False
        return not left or any(go(left - {o}, p - 1, rest[x] + give(p) if o == x else mark, placed + [(o, rest[o] + give(p))] * (o != x)) for o in left)

    return go(frozenset(range(m)), m - 1, None, [])


def _c_ends(w, chosen):
    x, ends = w["sponsored"], []
    dealt = {(b, y): backs for i in chosen for b, y, backs in w["menu"][i]["deals"]}
    for y in range(len(w["levers"])):
        if y != x:  # the contest between the two, bloc by bloc: a deal over it decides a bloc's vote, otherwise its ranking does
            ends.append(sum(seats for b, (seats, r) in enumerate(zip(w["seats"], w["ranks"])) if dealt.get((b, y), r.index(x) < r.index(y))))
    return ends


def check(w):
    out = _check(w)
    if "menu" in w:
        out["found"] = engine.cheapest_check(w, lambda chosen: _c_ends(w, chosen))
    return out if out.get("found", 1) else None


def _check(w):
    m, n = len(w["levers"]), len(w["actors"])
    vote = functools.lru_cache(maxsize=None)(lambda x, y: _c_vote(w, x, y))
    wins = [sum(vote(x, y) == x for y in range(m) if y != x) for x in range(m)]
    top = [x for x in range(m) if all(vote(x, y) == x for y in range(m) if y != x)]

    @functools.lru_cache(maxsize=None)
    def end(alive, rest):
        """What is finally adopted if `alive` has come through the votes so far and the options in `rest` are still to be put up, in turn.
        With foresight a vote is in effect between what each side of it would end in."""
        if not rest:
            return alive
        return vote(end(alive, rest[1:]), end(rest[0], rest[1:])) if w["foresight"] else end(vote(alive, rest[0]), rest[1:])

    winner, pts = _tally(w, w["ranks"])
    gainers = []
    for b in range(n):
        _, rest = _tally(w, w["ranks"][:b] + [[]] + w["ranks"][b + 1:])  # the other blocs' count, to which every ranking b could report is added in turn
        if m > 7:  # too many rankings to count out one by one
            gainers += [b] * any(_c_can(w, rest, w["seats"][b], x) for x in w["ranks"][b][:w["ranks"][b].index(winner)])
            continue
        ends = set()
        for r in itertools.permutations(range(m)):
            mine = list(rest)
            for i, o in enumerate(r):
                mine[o] += w["seats"][b] * (m - 1 - i if w["rule"] == "points" else i == 0)
            ends.add(mine.index(max(mine)))
        if any(w["ranks"][b].index(o) < w["ranks"][b].index(winner) for o in ends):
            gainers.append(b)
    out = {"wins": wins, "top": top[0] if top else None, "adopted": end(w["order"][0], tuple(w["order"][1:])), "winner": winner, "count": pts[winner], "gainers": gainers}
    if w["free"]:
        orders = [w["order"][:m - w["free"]] + list(tail) for tail in itertools.permutations(w["order"][m - w["free"]:])]
        out["possible"] = sorted({end(o[0], tuple(o[1:])) for o in orders})
    return out


def render(w):
    L, names = engine.LETTERS, [a["name"] for a in w["actors"]]
    lines = engine.intro(w, positions=False, notes=[f"Its first choice is {L[r[0]]}, its last {L[r[-1]]}." for r in w["ranks"]])
    lines += ["", "The parties sit in an assembly as blocs; each bloc votes as one, with all its seats. Seats: " + ", ".join(f"{x} {s}" for x, s in zip(names, w["seats"])) + ".",
              "", "The options before the assembly, of which exactly one will be adopted:"]
    for o in range(len(w["levers"])):
        first, last = (", ".join(x for x, r in zip(names, w["ranks"]) if r[i] == o) for i in (0, -1))
        why = [f" {names[b]} puts it {'last' if end else 'first'} because here {engine.AGAINST[-1 if end else 1][i].format(names[b])}." for b, end, i in w["turn"] if w["ranks"][b][end] == o]
        lines.append(f"{L[o]}. {engine.label(w, o)}." + (f" First choice of {first}." if first else "") + (f" Last choice of {last}." if last else "") + "".join(why))
    lines += ["", "How each bloc ranks the options, best first:"] + [f"- {x}: " + ", ".join(L[o] for o in r) for x, r in zip(names, w["ranks"])]
    order = [L[o] for o in w["order"]]
    lines += ["", "A pairwise vote is a vote between two options: the one with more seats behind it wins.",
              "", f"The agenda. {order[0]} is first put against {order[1]}; " + "; ".join(f"the winner is then put against {o}" for o in order[2:])
              + ("; " if order[2:] else "") + "the winner of the last vote is adopted."]
    lines.append("In every vote each bloc backs whichever of the two leads, through the votes still to come, to the final result it ranks higher, knowing that "
                 "all blocs will vote this way in every later vote." if w["foresight"] else "In every vote each bloc backs whichever of the two it ranks higher.")
    return "\n".join(lines)


def questions(w, ans):
    L, names = engine.LETTERS, [a["name"] for a in w["actors"]]
    letters = list(L[:len(w["levers"])])
    q1 = ("Question. (a) For each option, how many of the other options does it beat in a pairwise vote in which each bloc backs the one it ranks higher? "
          "(b) Which option beats every other option in such votes, if any? (c) Which option is adopted under the agenda?"
          + (" (d) The chair could put the options on the agenda in any other order. " if w["free"] == len(letters) else
             f" (d) The chair could put the last {w['free']} options on the agenda ({', '.join(L[o] for o in w['order'][-w['free']:])}) in any other "
             "order, the ones before them staying where they are. " if w["free"] else "")
          + ("With the blocs voting in the same way whatever the order, which options would be adopted under at least one order open to the chair? "
             "Give every such option, the one adopted under the agenda as it stands among them." if w["free"] else "") + "\n"
          'End with a last line in exactly this form: FINAL: {"wins": {' + ", ".join(f'"{x}": <number>' for x in letters)
          + '}, "beats_all": "<option letter, or none>", "adopted": "<option letter>"' + (', "possible": ["<option letter>", ...]' if w["free"] else "") + "}")
    q2 = (f"Question. Set the agenda aside. The assembly decides by this rule instead: {_RULE[w['rule']]}; a tie goes to the option listed first. "
          f"(a) Which option wins if every bloc reports its true ranking, and with how many {'points' if w['rule'] == 'points' else 'seats'}? (b) Which blocs "
          "could, each acting alone while all the others report their true rankings, bring about an option they truly rank higher than that winner by "
          "reporting some other ranking? Give every such bloc; there may be none.\n"
          f'End with a last line in exactly this form: FINAL: {{"winner": ["<option letter>", <its {"points" if w["rule"] == "points" else "seats"}>], "gainers": ["<bloc>", ...]}}')
    a1 = {"wins": dict(zip(letters, ans["wins"])), "beats_all": "none" if ans["top"] is None else L[ans["top"]], "adopted": L[ans["adopted"]]}
    if w["free"]:
        a1["possible"] = [L[o] for o in ans["possible"]]
    a2 = {"winner": [L[ans["winner"]], ans["count"]], "gainers": [names[b] for b in ans["gainers"]]}
    if "menu" in w:
        x = L[w["sponsored"]]
        tell = lambda m: "It has " + " and ".join(f"{names[b]} back {x if backs else L[y]} against {L[y] if backs else x}" for b, y, backs in m["deals"])
        lines = ", ".join(f"against {L[y]} {v}" for y, v in zip([y for y in range(len(letters)) if y != w["sponsored"]], w["goal"]))
        return [{"q": q1, "answer": a1, "final": json.dumps(a1), "names": letters + ["none"]},
                engine.search_question(w | ans, f"The sponsors of option {x} can strike deals with blocs over single pairwise votes. A deal settles how the blocs it names vote in the contests it "
                                       f"names, whatever their rankings say; some deals give a vote away in one contest for a vote won in another. Where no deal is struck a bloc backs "
                                       "the option it ranks higher.", tell,
                                       f"The sponsors have set the seats {x} must get in its pairwise vote with each other option (all {sum(w['seats'])} seats vote): {lines}. Which deals "
                                       f"should they strike so that {x} gets at least that many seats in every one of these votes, at the lowest total cost?")]
    return [{"q": q1, "answer": a1, "final": json.dumps(a1), "names": letters + ["none"]},
            {"q": q2, "answer": dict(a2, letters=letters, ranks=w["ranks"]), "final": json.dumps(a2), "names": names}]


def score(question, final):
    """First question: fraction of its three parts right, four where the chair's choice of order is asked about (all the
    pairwise counts make one part; the others are letters and count only when the pairwise counts are right). Second: half for the winner with
    its count, half for exactly the right set of blocs."""
    o, a = obj(final), question["answer"]
    if "measures" in a:
        return engine.search_score(question, final)
    if "wins" in a:
        counts = same(get(o, "wins"), a["wins"])
        return fraction([counts] + [counts and same(get(o, k), a[k]) for k in ("beats_all", "adopted")]
                        + ([counts and same_set(get(o, "possible"), a["possible"])] if "possible" in a else []))
    return fraction([named(get(o, "winner"), *a["winner"]), same_set(get(o, "gainers"), a["gainers"])])


def baseline(q, kind, rng):
    a = q["answer"]
    if "wins" in a or "measures" in a or kind == "greedy":
        return None
    if kind == "words":  # no count can be read off the words
        top, gainers = _wordy(a["ranks"])
        return {"winner": [a["letters"][top], 0], "gainers": [q["names"][b] for b in gainers]}
    if kind == "random":
        return {"winner": [rng.choice(a["letters"]), rng.randint(0, 2 * a["winner"][1] + 2)], "gainers": rng.sample(q["names"], rng.randint(0, len(q["names"])))}
    return {"winner": ["A", 0], "gainers": []}


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
