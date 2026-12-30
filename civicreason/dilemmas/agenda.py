"""agenda: in which order should the options be put to the vote, when the result depends on the procedure?

The options are put to the vote two at a time in an order set by the chair, the polity; the winner of a vote meets the next option, and the last
winner is adopted and changes the figures. The parties and the polity's delegates have votes, none of them enough alone. A party votes by what an
option does for its aim; some look ahead to where the session ends. Rules may come into force through the votes themselves (more votes for a party, a
walkout, an option amended), and from two sessions on what one session adopts moves the figures, and with them the aims in force, in the next.
Part 1 asks for the agenda of every session with the highest average result over every set of aims that fits what is known. 0 is an agenda drawn by lot
(the average over all agendas) or, where the parties have two aims each and one of these is better, a short way: the options in order of what they bring
the polity, the best last, or the best agenda of somebody who gives each party the one aim that explains most of its record; 1 is the best agenda there is.
Part 2 asks, at stated figures, what a stated agenda adopts, and which option would beat every other in a straight vote, if any does. An answer is worth its
chance; 0 is an even guess among the options (and "none"), 1 the likeliest answer.

Solver: the votes of a session from its end backwards, remembered by what is still to come; all agendas of all sessions valued at once, as one list
for every state. Checker: `society.brute`, and for each agenda the tree of its votes played out by itself, ballot by ballot.
"""
import functools
import json
import sys
from fractions import Fraction
from itertools import permutations, product

from civicreason.dilemmas import engine
from civicreason.dilemmas import society as so

NAME = "agenda"
_SIZE = {1: (3, 0, 0), 2: (4, 0, 0), 3: (4, 0, 0), 4: (5, 0, 0), 5: (4, 1, 2), 6: (4, 1, 2), 7: (4, 1, 3), 8: (4, 2, 3), 9: (4, 2, 3), 10: (4, 2, 3), 11: (4, 3, 4)}  # options, parties that look ahead, rules
LEVELS = {x: dict(z, k=_SIZE[x][0], look=_SIZE[x][1], laws=_SIZE[x][2], own=x > 1, ask=2) for x, z in so.DIAL.items()}


class House:
    """The assembly of w. look: how many parties look ahead, if not as many as there are; laws=False: as somebody sees it who overlooks the rules."""

    def __init__(self, w, look=None, laws=True):
        self.w, self.look, self.laws = w, w["look"] if look is None else look, w["laws"] if laws else []
        self.do, self.votes = [tuple(q["do"]) for q in w["measures"]], tuple(w["votes"])
        self.m = len(self.do)
        self.orders = [o for o in permutations(range(self.m)) if o[0] < o[1]]  # the first two may change places
        self.event = w["event"] and tuple(w["event"]["do"])
        self._memo = {}

    def brings(self, o, on):
        for i, law in enumerate(self.laws):
            if on >> i & 1 and law["then"][0] == "amend" and law["then"][1] == o:
                return tuple(law["then"][2])
        return self.do[o]

    def weight(self, on):
        v = list(self.votes)
        for i, law in enumerate(self.laws):
            if on >> i & 1 and law["then"][0] == "votes":
                v[law["then"][1]] += law["then"][2]
        for i, law in enumerate(self.laws):
            if on >> i & 1 and law["then"][0] == "leave":
                v[law["then"][1]] = 0
        return v

    def sitting(self, aims, s, on):
        """{agenda: (option adopted, rules in force)} for a session that finds the figures s."""
        key = (aims, s, on)
        if key in self._memo:
            return self._memo[key]
        worth, weight, after, seen = {}, {}, {}, {}
        for x in range(1 << len(self.laws)):
            if x & on == on:
                ends = [so.move(s, self.brings(o, x)) for o in range(self.m)]
                worth[x], weight[x] = [[so.dot(a, e) for e in ends] for a in aims], self.weight(x)
                after[x] = {(kind, o): sum(1 << i for i, law in enumerate(self.laws) if law["when"] == [kind, o]) | x for kind in ("won", "lost") for o in range(self.m)}
        rank = self.w["list"]

        def go(stands, rest, x):
            if not rest:
                return stands, x
            k = (stands, rest, x)
            if k in seen:
                return seen[k]
            a, b = sorted((stands, rest[0]))  # the lower number wins every tie
            ends = [go(o, rest[1:], after[x]["won", o] | after[x]["lost", other]) for o, other in ((a, b), (b, a))]
            balance = 0
            for p, n in enumerate(weight[x]):
                if p == 3:
                    first = rank.index(a) < rank.index(b)
                elif p < self.look:
                    first = worth[ends[0][1]][p][ends[0][0]] >= worth[ends[1][1]][p][ends[1][0]]
                else:
                    first = worth[x][p][a] >= worth[x][p][b]
                balance += n if first else -n
            seen[k] = ends[balance < 0]
            return seen[k]

        out = self._memo[key] = {o: go(o[0], o[1:], on) for o in self.orders}
        return out

    def ends(self, h, s, on, n):
        """What every row of agendas for n sessions (in the order of product(orders)) brings from here on, times 10 for each session."""
        memo = {}

        def go(s, on, n):
            if not n:
                return [so.dot(self.w["weights"], s)]
            if (s, on, n) in memo:
                return memo[s, on, n]
            c, ways, out, pairs = s[self.w["event"]["on"]] if self.event else 0, [], [], {}
            for hit, k in ((True, c), (False, 10 - c)):
                if k:
                    now = so.move(s, self.event) if hit else s
                    ways.append((k, now, self.sitting(tuple([so.in_force(x, now) for x in h]), now, on)))
            for o in self.orders:
                got = tuple([w[o] for _, _, w in ways])
                if got not in pairs:
                    rows = []
                    for (k, now, _), (x, on2) in zip(ways, got):
                        end = so.move(now, self.brings(x, on2))
                        rows.append([k * v for v in (go(end, on2, n - 1) if not (self.w["tip"] and end[3] >= 10) else [-20 * 10 ** (n - 1)] * len(self.orders) ** (n - 1))])
                    pairs[got] = rows[0] if len(rows) == 1 else [a + b for a, b in zip(*rows)]
                out += pairs[got]
            memo[s, on, n] = out
            return out

        return go(s, on, n)

    def table(self, H, n):
        """The worth of every row of agendas, as whole numbers, and what to divide them by."""
        rows = [[k * v for v in self.ends(h, tuple(self.w["start"]), 0, n)] for k, h in H]
        return list(map(sum, zip(*rows))), sum(k for k, _ in H) * 10 ** n

    def place(self, plan):
        """Where a row of agendas stands in the table."""
        at = 0
        for o in plan:
            at = at * len(self.orders) + self.orders.index(tuple(sorted(o[:2])) + tuple(o[2:]))
        return at

    def plan(self, at, n):
        return [list(self.orders[at // len(self.orders) ** i % len(self.orders)]) for i in reversed(range(n))]

    def best(self, H, n):
        t, _ = self.table(H, n)
        return self.plan(t.index(max(t)), n)

    def step_by_step(self, H, n):
        """The agendas of a chair that looks at one session at a time."""
        at, k = 0, len(self.orders)
        for i in range(1, n + 1):
            t = self.table(H, i)[0][at * k:at * k + k]
            at = at * k + t.index(max(t))
        return self.plan(at, n)

    def adopts(self, h, s, order):
        return self.sitting(tuple(so.in_force(x, s) for x in h), s, 0)[tuple(sorted(order[:2])) + tuple(order[2:])][0]

    def champion(self, h, s):
        """The option that beats every other when any two are put to one vote by themselves, or None."""
        v = [[so.dot(so.in_force(x, s), so.move(s, d)) for d in self.do] for x in h] + [[-self.w["list"].index(o) for o in range(self.m)]]
        beats = lambda a, b: (sum(n if v[p][a] > v[p][b] or (v[p][a] == v[p][b] and a < b) else -n for p, n in enumerate(self.votes)), b) > (0, a)
        return next((a for a in range(self.m) if all(beats(a, b) for b in range(self.m) if b != a)), None)


def draw(rng, level, arch):
    z = LEVELS[level]
    w = so.people(rng, arch, level)
    H = so.known(w)
    if H is None:
        return None
    w["weights"] = [1, 1, 1, -1] if rng.random() < 0.5 else [2, 1, 1, -1]
    w["look"] = z["look"]
    short = so.readers(w)
    for _ in range(40):
        w.update(so.moves(rng, w, k=z["k"], laws=0), start=[rng.randint(3, 7) for _ in so.I])
        w["votes"] = [rng.randint(2, 9) for _ in range(3)] + [rng.randint(1, 5)] * z["own"]
        w["list"] = rng.sample(range(z["k"]), z["k"])
        if sum(w["votes"]) % 2 == 0 or 2 * max(w["votes"]) > sum(w["votes"]):
            continue
        w["laws"] = _laws(rng, w, z["laws"])
        if _fine(w, H, short):
            w["next"] = _situations(rng, w, H)
            if w["next"]:
                return w
    return None


def _laws(rng, w, n):
    out, m, kinds = [], len(w["measures"]), rng.sample(["votes", "amend", "leave"], 3)
    free = rng.sample(range(m), m)  # no option is amended twice
    for i in range(n):
        kind, b = kinds[i % 3], free[i]
        a = rng.choice([o for o in range(m) if o != b])
        then = {"votes": ["votes", rng.randrange(3), rng.choice([2, 4])], "amend": ["amend", b, [rng.randint(-3, 3) for _ in so.I]], "leave": ["leave", rng.randrange(3)]}[kind]
        out.append({"when": [rng.choice(["won", "lost"]), a], "then": then})
    return out


def _fine(w, H, short):
    """Whether the order matters and short ways fail: those that make zero, the parties for what they seem and say, nobody looking ahead, the rules overlooked, and one session
    at a time. Tried first on the likeliest sets of aims, which settles most cases at a fraction of the work."""
    n, m = w["z"]["rounds"], len(w["measures"])
    likely, least, house = sorted(H, key=lambda y: -y[0]), 3 if short else 2, House(w)
    rising = sorted(range(m), key=lambda o: so.dot(w["weights"], so.move(w["start"], w["measures"][o]["do"])))
    for size, slack in ((3, 0.3), (25, 0.15), (len(H), 0)):
        if slack and size * 1.5 > len(H):
            continue
        G = likely[:size]
        t, mass = house.table(G, n)
        worth = lambda plan: Fraction(t[house.place(plan)], mass)
        one, zero, zeros = Fraction(max(t), mass), Fraction(sum(t), mass * len(t)), []
        for plan in (lambda: [rising] * n, lambda: house.best(short["single"], n)) if short else ():
            if one - zero < least - 5 * slack:
                return False
            zeros.append(plan())
            zero = max(zero, worth(zeros[-1]))
        if one - zero < least - 5 * slack:
            return False
        if short:
            tries = [lambda: house.best(short["trusting"], n), lambda: House(w, look=0).best(G, n)] + [lambda: House(w, laws=False).best(G, n)] * bool(w["laws"])
            if any(so.share(worth(p()), zero, one) > 0.6 + slack for p in tries) or (n > 1 and so.share(worth(house.step_by_step(G, n)), zero, one) > 0.8 + slack):
                return False
    w["best"] = [house.plan(t.index(max(t)), n), *zeros]
    return True


def _odds(house, H, q):
    s = tuple(q["s"])
    return so.odds(H, (lambda h: house.adopts(h, s, q["order"])) if q["order"] else lambda h: house.champion(h, s))


def _likeliest(c):
    """The likeliest answer; among equals the lowest, "none" last."""
    return min((k for k in c if c[k] == max(c.values())), key=lambda k: (k is None, k))


def _even(w, q):
    return Fraction(1, len(w["measures"]) + (not q["order"]))


def _situations(rng, w, H):
    """Agendas and figures that what is known goes some way to settle, and that short ways get wrong: first what an agenda adopts, then which option beats every other."""
    house, m, short, out = House(w), len(w["measures"]), list(so.readers(w).values()), []
    plain = House(w, look=0, laws=False)
    for kind in ("adopts", "champion"):
        got, tops = [], []
        for _ in range(150):
            q = {"s": [rng.randint(1, 9) for _ in so.I], "order": rng.sample(range(m), m) if kind == "adopts" else None}
            c = _odds(house, H, q)
            top, even = _likeliest(c), _even(w, q)
            told = top is None or (q["order"] and top == q["order"][-1])  # "none", and the option put up last, must not be the usual answer
            if c[top] < even + Fraction(1, 4) or (told and rng.random() < 0.6) or top in tops:
                continue
            wrong = [so.share(c.get(_likeliest(_odds(house, r, q)), 0), even, c[top]) <= 0.5 for r in short]
            if kind == "adopts" and w["look"]:  # taking every vote as if it were the last, by the rules as they stand at the start
                wrong.append(_likeliest(_odds(plain, H, q)) != top)
            if wrong and sum(wrong) < len(wrong) - len(got):
                continue
            got.append(q)
            tops.append(top)
            if len(got) == LEVELS[w["x"]]["ask"]:
                break
        else:
            return None
        out += got
    return out


def solve(w):
    H, house, n = so.known(w), House(w), w["z"]["rounds"]
    t, mass = house.table(H, n)
    odds = [_odds(house, H, q) for q in w["next"]]
    zero = max([Fraction(sum(t), mass * len(t))] + [Fraction(t[house.place(p)], mass) for p in w["best"][1:]])
    return {"plan": [str(Fraction(max(t), mass)), str(zero)], "next": [[_say(_likeliest(c)), str(max(c.values()))] for c in odds]}


def _say(o):
    return "none" if o is None else f"O{o + 1}"


# ---- the checker ----

def _session(w, aims, s, laws, order):
    """One session from the wording, vote by vote -> (option adopted, rules in force, figures left)."""
    now = lambda o, laws: next((w["laws"][i]["then"][2] for i in laws if w["laws"][i]["then"][:2] == ["amend", o]), w["measures"][o]["do"])
    left = lambda o, laws: [min(10, max(0, x + y)) for x, y in zip(s, now(o, laws))]
    likes = lambda p, o, laws: sum(a * x for a, x in zip(aims[p], left(o, laws)))

    def vote(stands, rest, laws):
        if not rest:
            return stands, laws
        x, then = rest[0], {}
        for win, lose in ((stands, x), (x, stands)):
            more = {i for i, law in enumerate(w["laws"]) if law["when"] in (["won", win], ["lost", lose])}
            then[win] = vote(win, rest[1:], laws | more)
        count = {stands: 0, x: 0}
        for p in range(len(w["votes"])):
            n = w["votes"][p] + sum(w["laws"][i]["then"][2] for i in laws if w["laws"][i]["then"][:2] == ["votes", p])
            if any(w["laws"][i]["then"] == ["leave", p] for i in laws):
                n = 0
            if p == 3:
                pick = next(o for o in w["list"] if o in count)
            else:
                mark = {o: likes(p, *then[o]) if p < w["look"] else likes(p, o, laws) for o in count}
                pick = min(o for o in count if mark[o] == max(mark.values()))
            count[pick] += n
        return then[min(o for o in count if count[o] == max(count.values()))]

    o, laws = vote(order[0], order[1:], laws)
    return o, laws, tuple(left(o, laws))


def check(w):
    H, m, n = so.brute(w), range(len(w["measures"])), w["z"]["rounds"]
    mass = sum(x for x, _ in H)
    orders = [o for o in permutations(m) if o[0] < o[1]]
    same = lambda o: tuple(sorted(o[:2])) + tuple(o[2:])
    session = functools.lru_cache(maxsize=None)(lambda aims, s, laws, order: _session(w, aims, s, laws, order))
    force = lambda h, s: tuple(tuple(g if s[f] >= t else a) for a, g, (f, t) in h)

    def lives(h, rounds):
        """{(agenda, agenda ...): average result} for one set of aims, every history of events by itself."""
        @functools.lru_cache(maxsize=None)
        def after(s, laws, left):
            if w["tip"] and s[3] == 10 and left < rounds:
                return {p: -20 for p in product(orders, repeat=left)}
            if not left:
                return {(): sum(a * b for a, b in zip(w["weights"], s))}
            out = {}
            chance = Fraction(s[w["event"]["on"]], 10) if w["event"] else 0
            for c, found in ((chance, w["event"] and tuple(min(10, max(0, x + y)) for x, y in zip(s, w["event"]["do"]))), (1 - chance, s)):
                if c:
                    for o in orders:
                        _, on, end = session(force(h, found), found, laws, o)
                        for p, v in after(end, on, left - 1).items():
                            out[(o,) + p] = out.get((o,) + p, 0) + c * v
            return out
        return after(tuple(w["start"]), frozenset(), rounds)

    total = {}
    for x, h in H:
        for p, v in lives(h, n).items():
            total[p] = total.get(p, 0) + x * v
    one = max(total.values())
    if total[tuple(map(same, w["best"][0]))] != one:
        return None
    zero = max([Fraction(sum(total.values())) / len(total)] + [total[tuple(map(same, p))] for p in w["best"][1:]])
    out = {"plan": [str(Fraction(one) / mass), str(Fraction(zero) / mass)], "next": []}
    for q in w["next"]:
        c, s = {}, tuple(q["s"])
        for x, h in H:
            if q["order"]:
                o = session(force(h, s), s, frozenset(), tuple(q["order"]))[0]
            else:  # a session of two options is one straight vote
                free = dict(w, laws=[], look=0)
                o = next((a for a in m if all(_session(free, force(h, s), s, frozenset(), (a, b))[0] == a for b in m if b != a)), 99)
            c[o] = c.get(o, 0) + x
        o = min(c, key=lambda o: (-c[o], o))
        out["next"].append([_say(None if o == 99 else o), str(Fraction(c[o], mass))])
    return out


# ---- the words ----

def _law(w, law):
    P, (kind, o), (what, *arg) = so.names(w), law["when"], law["then"]
    return f"Once O{o + 1} has {kind} a vote, " + {"votes": lambda: f"{P[arg[0]]} has {arg[1]} votes more", "leave": lambda: f"{P[arg[0]]} walks out for good and its votes no longer count", "amend": lambda: f"O{arg[0] + 1} is amended and brings instead: {so.change(arg[1])}"}[what]() + "."


def render(w):
    P, n, m, look = so.names(w), w["z"]["rounds"], len(w["measures"]), w["look"]
    who = " and ".join([", ".join(P[:look - 1]), P[look - 1]] if look > 1 else P[:look])
    out = so.tell(w, w["start"]) + ["", f"The decision. {'An assembly meets for one session' if n == 1 else f'An assembly meets for {n} sessions, one after the other'}, and {w['polity']} has the chair. "
        + ("The session" if n == 1 else "Each session") + " goes as follows, every step starting from the figures the step before has left."]
    steps = [f"It may happen that {w['event']['name']}. The chance is 10 percent times the figure for {so.FIGURES[w['event']['on']]} at that moment. If it happens: {so.change(w['event']['do'])}."] if w["event"] else []
    steps += ["The options below are put to the vote two at a time, in the order of the agenda that the chair has set for the session: the first is put against the second, the winner against the third, and so on. An agenda names every option once.",
              "The winner of the last vote is adopted, and its change is put on the figures. " + ("" if n == 1 else "All options are on the table again in the next session; one that has been adopted can be adopted again.")]
    out += [f"{i + 1}. {x.strip()}" for i, x in enumerate(steps)]
    out += ["If unrest stands at 10 at the end of a session, public order breaks down: nothing more is done, and the result is −20 whatever the other figures are."] * w["tip"]
    out += ["", "The parties do none of their deeds here, they only vote. Votes: " + ", ".join(f"{P[p]} {w['votes'][p]}" for p in range(3)) + (f", and the delegates of {w['polity']} {w['votes'][3]}" if len(w["votes"]) > 3 else "")
            + ". Each casts all its votes for one of the two options. The option with more votes wins; with equally many, the one with the lower number.",
            "- A party judges an option by the value its aim would have if the option were adopted, that is, if the option's change were put on the figures as they stand when the votes of the session begin"
            + ("" if w["z"]["hide"] < 2 else ". The same figures settle which of its two aims is in force, for the whole session") + "." + ("" if look == 3 else f" {'It' if look == 0 else 'A party that does not look ahead'} votes for the one of the two options that it judges higher; of two equals, for the one with the lower number.")]
    if look:
        out.append(f"- {who} look{'s' if look == 1 else ''} ahead. {'It knows' if look == 1 else 'They know'} what the others want, how everyone votes, and the rest of the agenda. In every vote {'it' if look == 1 else 'each of them'} works out which option the session adopts in the end if the one option wins this vote, and which if the other wins, "
                   "and votes for the option whose victory leads to the end that it judges higher; if both ends are worth the same to it, for the one of the two options now being voted on that has the lower number. Nobody looks beyond the session." + (" The other parties do not look ahead." if look < 2 else " The other party does not look ahead." if look == 2 else ""))
    if len(w["votes"]) > 3:
        out.append(f"- The delegates of {w['polity']} do not look ahead. They vote for the one of the two options that comes first in this list: {', '.join(_say(o) for o in w['list'])}.")
    if w["laws"]:
        out += ["", "Rules that come into force through the votes. Each is out of force at the start. It comes into force as soon as the vote that fulfils its condition is over, and so counts for the votes after that one and for what the adopted option brings, " + ("" if n == 1 else "and it stays in force in all later sessions. ")
                + "Whoever judges an option without looking ahead takes it as it stands at that moment; whoever looks ahead reckons with the rules that will have come into force by the end of the session."] + [f"- {_law(w, x)}" for x in w["laws"]]
    return "\n".join(out + ["", "Options:"] + [f"- O{o + 1} ({w['names'][o]}): {so.change(q['do'])}." for o, q in enumerate(w["measures"])]
                     + ["", f"The result is counted once, after the last session: {so.total(w['weights'])}, in {w['unit']}."])


def questions(w, ans):
    n, m = w["z"]["rounds"], len(w["measures"])
    q = ["Question. (1) " + ("Which agenda" if n == 1 else f"{w['polity']} settles the agendas of all {n} sessions beforehand and does not change them afterwards. Which row of agendas, one for each session,") + " has the highest " + ("average result, the event being as likely as stated?" if w["event"] else "result?") + so.averaged(w)
         + " Credit grows with what the choice brings, so a good one that is not the best earns part.",
         "(2) Take each of these cases by itself. The figures are those that stand when the votes begin, " + ("no event follows, " if w["event"] else "") + ("and no rule is in force when the votes begin." if w["laws"] else "and everyone votes as described above.") + (" Give the likeliest answer to each." if w["z"]["hide"] else "")]
    straight = "suppose any two options could be put to a single vote by themselves" + (". No rule is in force, none comes into force, and nothing follows, so each party looks only at what the option itself brings" if w["laws"] else ", with nothing to follow") + ". Which option would win against every other one (\"none\" if there is no such option)?"
    for i, x in enumerate(w["next"]):
        q.append(f"{'abcdefgh'[i]}) {so.figures(x['s'])}: " + (f"which option does one session adopt with the agenda {', '.join(_say(o) for o in x['order'])}?" if x["order"] else straight))
    form = "[" + ", ".join(['"O<number>"'] * m) + "]"
    q.append('The two parts count the same. End with a last line in exactly this form: FINAL: {"plan": [' + ", ".join([form] * n) + '], "next": [' + ", ".join(f'"<{"abcdefgh"[i]}>"' for i in range(len(w["next"]))) + "]}, with every option named once in " + ("the agenda" if n == 1 else "each agenda, the first session first") + '; each answer in "next" is "O<number>" or "none".')
    final = {"plan": [[_say(o) for o in a] for a in w["best"][0]], "next": [a for a, _ in ans["next"]]}
    return [{"q": "\n".join(q), "answer": ans, "final": json.dumps(final), "w": w}]


def parts(question, final):
    """{part: 0 to 1}."""
    w = question["w"]
    H, house, m, n, out = so.known(w), House(w), len(w["measures"]), w["z"]["rounds"], {"plan": 0.0, "next": 0.0}
    said = so.named(final, "plan")
    if isinstance(said, list) and len(said) == 1 == n or isinstance(said, list) and len(said) == n:
        plan = [[so.number(o, "O", m) for o in a] if isinstance(a, list) else [] for a in said]
        if all(None not in a and sorted(a) == list(range(m)) for a in plan):
            t, mass = house.table(H, n)
            one, zero = map(Fraction, question["answer"]["plan"])
            out["plan"] = so.share(Fraction(t[house.place(plan)], mass), zero, one)
    said = so.named(final, "next")
    if isinstance(said, list) and len(said) == len(w["next"]):
        for q, x in zip(w["next"], said):
            o = None if isinstance(x, str) and x.strip().lower() == "none" else so.number(x, "O", m)
            if o is not None or (isinstance(x, str) and x.strip().lower() == "none"):
                c = _odds(house, H, q)
                out["next"] += so.share(c.get(o, Fraction(0)), _even(w, q), max(c.values())) / len(said)
    return out


def score(question, final):
    """Half for the agendas, half for the cases."""
    r = sum(parts(question, final).values()) / 2
    return 1.0 if r > 1 - 1e-9 else r


def baseline(q, kind, rng):
    w = q["w"]
    m, n = len(w["measures"]), w["z"]["rounds"]
    if kind == "do_nothing":
        return {"plan": [[_say(o) for o in range(m)]] * n, "next": ["O1" if x["order"] else "none" for x in w["next"]]}
    if kind == "random":
        return {"plan": [[_say(o) for o in rng.sample(range(m), m)] for _ in range(n)], "next": [_say(rng.choice(list(range(m)) + [None] * (not x["order"]))) for x in w["next"]]}
    if kind == "greedy" and w["z"]["hide"] > 1:  # takes every party for what it mostly seems to want, and reckons with that
        r, house = so.readers(w)["single"], House(w)
        return {"plan": [[_say(o) for o in a] for a in house.best(r, n)], "next": [_say(_likeliest(_odds(house, r, x))) for x in w["next"]]}
    return None


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
