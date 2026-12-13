"""agenda: blocs with fixed rankings, where the result depends on the procedure and on who sets it.

First answer: how each option fares in pairwise votes, whether any option beats every other (often none does),
and what a stated agenda of votes adopts; at depth the blocs vote with foresight. Second answer: the winner
under a counting rule, and every bloc that could get something it truly ranks higher by misreporting.
Solver: a table of pairwise margins, the survivor rule for foresight, and a constructive test for misreports.
Checker: ballots counted bloc by bloc, the tree of votes played out, and every possible misreport tried.
"""
import itertools
import json
import sys

from civicreason.common import fraction, get, named, obj, same, same_set
from civicreason.dilemmas import engine

NAME = "agenda"
# One row per level. size: n blocs. depth: m options, whether the blocs vote with foresight, the counting rule
# of the second question, and the share of scenarios in which no option beats every other.
LEVELS = {
    1: dict(n=3, m=3, foresight=False, rule="plurality", cycle=0.3),
    2: dict(n=4, m=3, foresight=False, rule="plurality", cycle=0.3),
    3: dict(n=5, m=4, foresight=False, rule="points", cycle=0.6),
    4: dict(n=8, m=5, foresight=True, rule="points", cycle=0.6),
    5: dict(n=13, m=7, foresight=True, rule="points", cycle=0.7),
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
             turn=engine.reasons(rng, sorted(turn)))
    s = solve(w)
    if (s["top"] is None) != (arch["lot"] < row["cycle"]) or (not s["gainers"] and rng.random() < 0.97) or len(s["gainers"]) == n:
        return None
    if s["top"] is None and row["foresight"] and s["adopted"] == _s_adopted(w, _margins(w), False):
        return None  # where foresight is asked for, it changes what is adopted
    if s["gainers"] == _wordy(ranks)[1] and rng.random() < 0.5:
        return None  # who could gain by misreporting is a matter of the seats: half the draws where the first choices alone give it away are not used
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


def solve(w):
    beats, m = _margins(w), len(w["levers"])
    wins = [sum(v > 0 for v in row) for row in beats]
    winner, pts = _tally(w, w["ranks"])
    return {"wins": wins, "top": wins.index(m - 1) if m - 1 in wins else None, "adopted": _s_adopted(w, beats, w["foresight"]),
            "winner": winner, "count": pts[winner], "gainers": [b for b in range(len(w["actors"])) if _s_gains(w, b, winner)]}


def _c_vote(w, x, y, by=None):
    """Which of x and y has more seats behind it, each bloc backing the one it ranks higher (or, with `by`, the
    one whose consequence by[...] it ranks higher)."""
    by = by or {x: x, y: y}
    if by[x] == by[y]:
        return x
    for_x = sum(s for s, r in zip(w["seats"], w["ranks"]) if r.index(by[x]) < r.index(by[y]))
    return x if for_x > sum(w["seats"]) - for_x else y


def _c_end(w, alive, i):
    """What is finally adopted if `alive` has come through the votes before stage i."""
    if i == len(w["order"]):
        return alive
    x = w["order"][i]
    if not w["foresight"]:
        return _c_end(w, _c_vote(w, alive, x), i + 1)
    ends = {alive: _c_end(w, alive, i + 1), x: _c_end(w, x, i + 1)}
    return ends[_c_vote(w, alive, x, ends)]


def check(w):
    m, n = len(w["levers"]), len(w["actors"])
    wins = [sum(_c_vote(w, x, y) == x for y in range(m) if y != x) for x in range(m)]
    top = [x for x in range(m) if all(_c_vote(w, x, y) == x for y in range(m) if y != x)]
    winner, pts = _tally(w, w["ranks"])
    gainers = []
    for b in range(n):
        _, rest = _tally(w, w["ranks"][:b] + [[]] + w["ranks"][b + 1:])  # the other blocs' count, to which every ranking b could report is added in turn
        ends = set()
        for r in itertools.permutations(range(m)):
            mine = list(rest)
            for i, o in enumerate(r):
                mine[o] += w["seats"][b] * (m - 1 - i if w["rule"] == "points" else i == 0)
            ends.add(mine.index(max(mine)))
        if any(w["ranks"][b].index(o) < w["ranks"][b].index(winner) for o in ends):
            gainers.append(b)
    return {"wins": wins, "top": top[0] if top else None, "adopted": _c_end(w, w["order"][0], 1), "winner": winner, "count": pts[winner], "gainers": gainers}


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
          "(b) Which option beats every other option in such votes, if any? (c) Which option is adopted under the agenda?\n"
          'End with a last line in exactly this form: FINAL: {"wins": {' + ", ".join(f'"{x}": <number>' for x in letters)
          + '}, "beats_all": "<option letter, or none>", "adopted": "<option letter>"}')
    q2 = (f"Question. Set the agenda aside. The assembly decides by this rule instead: {_RULE[w['rule']]}; a tie goes to the option listed first. "
          f"(a) Which option wins if every bloc reports its true ranking, and with how many {'points' if w['rule'] == 'points' else 'seats'}? (b) Which blocs "
          "could, each acting alone while all the others report their true rankings, bring about an option they truly rank higher than that winner by "
          "reporting some other ranking? Give every such bloc; there may be none.\n"
          f'End with a last line in exactly this form: FINAL: {{"winner": ["<option letter>", <its {"points" if w["rule"] == "points" else "seats"}>], "gainers": ["<bloc>", ...]}}')
    a1 = {"wins": dict(zip(letters, ans["wins"])), "beats_all": "none" if ans["top"] is None else L[ans["top"]], "adopted": L[ans["adopted"]]}
    a2 = {"winner": [L[ans["winner"]], ans["count"]], "gainers": [names[b] for b in ans["gainers"]]}
    return [{"q": q1, "answer": a1, "final": json.dumps(a1), "names": letters + ["none"]},
            {"q": q2, "answer": dict(a2, letters=letters, ranks=w["ranks"]), "final": json.dumps(a2), "names": names}]


def score(question, final):
    """First question: fraction of its three parts right (all the pairwise counts make one part; the other two are
    each one of a few letters and count only when the pairwise counts are right). Second: half for the winner with
    its count, half for exactly the right set of blocs."""
    o, a = obj(final), question["answer"]
    if "wins" in a:
        counts = same(get(o, "wins"), a["wins"])
        return fraction([counts] + [counts and same(get(o, k), a[k]) for k in ("beats_all", "adopted")])
    return fraction([named(get(o, "winner"), *a["winner"]), same_set(get(o, "gainers"), a["gainers"])])


def baseline(q, kind, rng):
    a = q["answer"]
    if "wins" in a or kind == "greedy":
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
