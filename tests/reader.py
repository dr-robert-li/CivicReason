"""A second reader of the shared world (draft 0.6). It is given the printed text and nothing else, and shares no code with the engine.

`Reader(text)` reads a scenario of `robust` and complains about anything it does not find. `Reader.common(text)` reads what all scenario types have in common:
figures, deeds, links, record, answers, sets of aims (`minds()`), and, where the type words them as `robust` does, measures, event, laws, who looks ahead and a round (`play`).
"""
import re
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product

FIG = ["public trust", "jobs", "the treasury", "unrest"]
F = "(" + "|".join(FIG) + ")"
AIMS = [a for a in product((-2, -1, 0, 1, 2), repeat=4) if sorted(map(abs, a)) == [0, 0, 1, 2]]


def numbers(s, start=0):
    """'jobs −2, unrest +1' or 'jobs 7, unrest 1' as a list of four."""
    out = [start] * 4
    for f, x in re.findall(F + r" ([+−]?\d+)", s):
        out[FIG.index(f)] = int(x.replace("−", "-"))
    return tuple(out)


def weights(s):
    """'2 × jobs − unrest' as a list of four."""
    out = [0] * 4
    for sign, n, f in re.findall(r"([+−]?) ?(?:(\d+) × )?" + F, s):
        out[FIG.index(f)] = int(n or 1) * (-1 if sign == "−" else 1)
    return tuple(out)


def moved(s, d):
    return tuple(min(10, max(0, a + b)) for a, b in zip(s, d))


def value(aim, s):
    return sum(a * b for a, b in zip(aim, s))


def opposite(a):
    return tuple(-x for x in a)


def find(pattern, text):
    m = re.search(pattern, text, re.M)
    if not m:
        raise ValueError("the text has no " + pattern)
    return m


class Reader:
    def __init__(self, text, whole=True):
        """whole: the decision must be worded as in `robust`; otherwise each of rounds, event, end, result, order, ahead, measures and laws is None where the text has none or words it in another way."""
        self.text, self.whole = text, whole
        self.start = numbers(find(r"told by four figures, each a whole number from 0 to 10: (.*?)\.", text)[1])
        self.parties = re.findall(r"^- (.+?) \(", text.split("The parties (")[1].split("\n\n")[0], re.M)
        self.deeds, self.owner = {}, {}
        for line in text.split("What each party can do.")[1].split("\n\n")[0].split("\n")[1:]:
            name, rest = line[2:].split(": ", 1)
            for code, change in re.findall(r"([A-Z]\d+) [^()]*\(([^)]*)\)", rest):
                self.deeds[code], self.owner[code] = numbers(change), name
        self.two = "Each party has two aims, which may by chance be the same." in text
        if not self.two and "Each party has one aim, and it never changes." not in text:
            raise ValueError("how many aims?")
        self.levels = range(0)
        if self.two:
            lo, hi = map(int, find(r"\(a whole number from (\d+) to (\d+)\)", text).groups())
            self.levels = range(lo, hi + 1)
        self.link = {b: a for b, a in re.findall(r"^.*, and (.+?)'s agenda is about (.+?): it is either exactly", text, re.M)}
        if len(self.link) != text.count(": it is either exactly") or not set(self.link) | set(self.link.values()) <= set(self.parties):
            raise ValueError("whose agenda is about whom?")
        m = re.search(r"At one of the occasions from (\d+) to (\d+) \(each equally likely\) things turned", text)
        self.turns = range(int(m[1]), int(m[2]) + 1) if m else [None]
        if not m and (m := re.search(r"At occasion (\d+) things turned", text)):
            self.turns = [int(m[1])]
        if m and set(re.findall(r"(\S+)'s agenda was drawn anew from all possible aims \(by chance it may have come out the same\)", text)) != set(self.parties) - set(self.link):
            raise ValueError("what became of the agendas?")
        self._told()
        self._record()
        self._said()
        self._decision()

    @classmethod
    def common(cls, text):
        """The part that every scenario type shares, from the text of any of them."""
        return cls(text, whole=False)

    # what is known of the aims
    def _told(self):
        self.told = {p: (weights(a), None, None, None) for p, a in re.findall(r"^- (.+?): its aim is (.*)\.$", self.text, re.M)}
        for p, a, g, f, n in re.findall(r"^- (.+?): its everyday aim is (.*); its agenda is (.*), in force whenever " + F + r" is (\d+) or more\.$", self.text, re.M):
            self.told[p] = weights(a), weights(g), FIG.index(f), int(n)

    def _record(self):
        self.record, now = {p: [] for p in self.parties}, None
        if "The record:" not in self.text:
            return
        for line in self.text.split("The record:")[1].split("\n\n")[0].split("\n")[1:]:
            if line[:-1] in self.record:
                now = line[:-1]
                continue
            m = re.fullmatch(r"- (?:occasion (\d+): )?(.*); open (.*); did (\S+)", line)
            self.record[now].append((int(m[1]) if m[1] else None, numbers(m[2]), m[3].split(", "), m[4]))

    def _said(self):
        self.said = {p: [] for p in self.parties}
        self.lies = "Each has one manner of speaking" in self.text
        part = self.text.split("What the parties said")
        if len(part) == 1:
            return
        if not self.lies and "All of it is true." not in part[1]:
            raise ValueError("true or not?")
        for line in part[1].split("\n\n")[0].split("\n")[1:]:
            m = re.fullmatch(r"- Asked by (.+?)(, in a letter that reached .+?,)? whether (.*), (.+?) said (yes|no)\.", line)
            about, who = m[3], m[4]
            kind = "agenda" if "agenda" in about else "aim"
            f = FIG.index(find(F, about)[1])
            test = "twice" if "counts twice" in about else "plus" if "for (+)" in about else "all" if "counts at all" in about else None
            if test is None or bool(m[2]) != (m[1] in self.parties):
                raise ValueError(line)
            self.said[who].append((bool(m[2]), kind, test, f, m[5] == "yes"))

    def _speaks(self, p, aim, agenda):
        """In how many manners of speaking a party with these aims today would have said what it said."""
        right = []
        for letter, kind, test, f, yes in self.said[p]:
            x = (agenda if kind == "agenda" else aim)[f]
            right.append((letter, {"twice": abs(x) == 2, "plus": x > 0, "all": x != 0}[test] == yes))
        if not self.lies:
            return int(all(r for _, r in right))
        return all(r for _, r in right) + all(r == letter for letter, r in right) + (not any(r for _, r in right))

    def _fit(self, p):
        """For every occasion of the record the aims under which the party would have done what it did."""
        return [(n, s, {a for a in AIMS if self.picks(a, s, open_) == did}) for n, s, open_, did in self.record[p]]

    def picks(self, aim, s, open_):
        return max(open_, key=lambda d: value(aim, moved(s, self.deeds[d])))  # max keeps the first of equals

    def minds(self):
        """{one mind for each party: relative likelihood}; a mind is (everyday aim, agenda today, figure, level), the last three None with one aim."""
        if self.told:
            return {tuple(self.told[p] for p in self.parties): 1}
        fits = {p: self._fit(p) for p in self.parties}
        if not self.two:
            each = [[((a, None, None, None), 1) for a in AIMS if all(a in ok for *_, ok in fits[p]) and self._speaks(p, a, None)] for p in self.parties]
            return {tuple(m for m, _ in c): 1 for c in product(*each)}
        out = Counter()
        for t in self.turns:
            # by party: {(old agenda, agenda today): [(aim, figure, level, manners)]}; without a turn the old agenda is None
            can = {p: self._can(p, fits[p], t) for p in self.parties}
            for c, w in self._chain(can, t):
                out[c] += w
        return dict(out)

    def _can(self, p, fit, t):
        out = defaultdict(list)
        speaks = lru_cache(None)(lambda a, g: self._speaks(p, a, g))
        for f, level in product(range(4), self.levels):
            mine, old, new = set(AIMS), set(AIMS), set(AIMS)
            for n, s, ok in fit:
                if s[f] < level:
                    mine &= ok
                elif t is not None and n < t:
                    old &= ok
                else:
                    new &= ok
            for g1, g2, a in product([None] if t is None else old, new, mine):
                if speaks(a, g2):
                    out[g1, g2].append((a, f, level, speaks(a, g2)))
        return out

    def _chain(self, can, t):
        """All parties together, first those whose agenda is about nobody."""
        order = sorted(self.parties, key=self._depth)

        def go(k, past):  # past: {party: (aim, old agenda, agenda, figure, level)}
            if k == len(order):
                yield tuple((past[p][0], *past[p][2:]) for p in self.parties), 1
                return
            p = order[k]
            if p not in self.link:
                pairs = [(x, 1) for x in can[p]]
            else:
                a, g1, g2 = past[self.link[p]][:3]
                now = (a, g2, opposite(a), opposite(g2))
                before = (None,) if t is None else (a, g1, opposite(a), opposite(g1))
                pairs = Counter(product(before, now)).items()
            for (g1, g2), n in pairs:
                for a, f, level, w in can[p].get((g1, g2), ()):
                    for c, v in go(k + 1, {**past, p: (a, g1, g2, f, level)}):
                        yield c, v * n * w
        return go(0, {})

    def _depth(self, p):
        return 1 + self._depth(self.link[p]) if p in self.link else 0

    # the decision
    def _decision(self):
        text = self.text
        m = re.search(r"There (?:is|are) (\d+) rounds?\.", text)
        self.rounds = m and int(m[1])
        m = re.search(r"It may happen that .*?\. The chance is (\d+) percent times the figure for " + F + r" at that moment\. If it happens: (.*?)\.", text)
        self.event = m and (int(m[1]), FIG.index(m[2]), numbers(m[3]))
        m = re.search(r"If unrest stands at (\d+) at the end of a (?:round|step)\b.* the result is ([−\d]+)", text)
        self.end = m and (int(m[1]), int(m[2].replace("−", "-")))
        m = re.search(r"counted once, (?:after|at) .*?: (.*), in ", text)
        self.result = m and weights(m[1])
        m = re.search(r"(\S+), then (\S+), then (\S+) each do one of the deeds that the measure opens to them(?:, veto or not)?\.(?: (\S+)(?: and (\S+))? (?:has|have) learned to look ahead: a party that)?", text)
        self.order, self.ahead = (list(m.groups()[:3]), [p for p in m.groups()[3:] if p]) if m else (None, None)
        self.measures = self._measures(text.split("\nMeasures:\n")[1].split("\n\n")[0].split("\n")) if "\nMeasures:\n" in text else None
        laws = text.split("Rules that come into force")[1].split("\n\n")[0].split("\n") if "Rules that come into force" in text else []
        self.laws = [self._law(x) for x in laws if x.startswith("- ")]
        if None in self.laws:
            self.laws = None
        if self.whole and (None in (self.rounds, self.result, self.order, self.measures, self.laws) or bool(self.event) != ("It may happen" in text) or bool(self.end) != ("breaks down" in text) or bool(self.ahead) != ("look ahead" in text)):
            raise ValueError("the decision is worded in another way")

    def _measures(self, lines):
        out = {}
        for line in lines:
            m = re.fullmatch(r"- (M\d+) \(.*?\): (.*?)\. Opens to (.*?)\.(?: Veto: .*)?", line)
            if not m:
                return None
            opens = [x.removeprefix("to ").split(" ", 1) for x in m[3].split("; ")]
            out[m[1]] = numbers(m[2]), {p: d.split(", ") for p, d in opens}
        return out

    def _law(self, line):
        m = re.fullmatch(r"- Once (.*?), (.*?)\.(?: It opens the same deeds as before\.)?", line)
        if not m:
            return None
        once, then = m.groups()
        a, b, c = re.fullmatch(F + r" stands at (\d+) or more at the end of a round", once), re.fullmatch(r"(\S+) has done (\S+)", once), re.fullmatch(r"(M\d+) has been taken", once)
        when = ("figure", FIG.index(a[1]), int(a[2])) if a else ("done", b[2]) if b else ("taken", c[1]) if c else None
        a, b, c = re.fullmatch(r"(\S+) is closed to (\S+)", then), re.fullmatch(r"every round begins, before the measure, with this change: (.*)", then), re.fullmatch(r".*, and (M\d+) brings instead: (.*)", then)
        what = ("closed", a[1]) if a else ("begins", numbers(b[1])) if b else ("instead", c[1], numbers(c[2])) if c else None
        return (when, what) if when and what else None

    def _acts(self, k, s, opens, minds):
        """(figures at the end, deeds) when the parties from the k-th on act in turn from s."""
        if k == len(self.order):
            return s, ()
        p = self.order[k]
        a, g, f, level = minds[self.parties.index(p)]
        aim = g if f is not None and s[f] >= level else a
        best = None
        for d in opens[k]:
            after = moved(s, self.deeds[d])
            if p in self.ahead:
                end = self._acts(k + 1, after, opens, minds)
                v = value(aim, end[0])
            else:
                end, v = None, value(aim, after)
            if best is None or v > best[0]:
                best = v, d, after, end
        _, d, after, end = best
        end = end or self._acts(k + 1, after, opens, minds)
        return end[0], (d, *end[1])

    def play(self, s, laws, m, hit, minds):
        """One round: (chance of the event in percent, figures after it, laws in force after it). `laws` is the set of numbers of those in force."""
        change, opens = self.measures[m]
        on = [self.laws[i][1] for i in laws]
        for x in on:
            if x[0] == "begins":
                s = moved(s, x[1])
            if x[0] == "instead" and x[1] == m:
                change = x[2]
        s = moved(s, change)
        chance = 0
        if self.event:
            chance = self.event[0] * s[self.event[1]]
            if hit:
                s = moved(s, self.event[2])
        shut = {x[1] for x in on if x[0] == "closed"}
        s, done = self._acts(0, s, [[d for d in opens[p] if d not in shut] for p in self.order], minds)
        new = {i for i, (c, _) in enumerate(self.laws) if (s[c[1]] >= c[2] if c[0] == "figure" else c[1] in done or c[1] == m)}
        return chance, s, laws | new

    def tables(self, minds):
        """{(measure, happened, measure, happened, ...): result} on average over all minds: weighted by the chance of the event, and with the event as given."""
        average, worst, total = defaultdict(Fraction), defaultdict(Fraction), sum(minds.values())
        hits = (True, False) if self.event else (False,)
        for mind, w in minds.items():
            def go(path, s, laws, p, over):
                if len(path) == 2 * self.rounds:
                    v = self.end[1] if over else value(self.result, s)
                    average[path] += Fraction(w * v * p, total * 100 ** self.rounds)
                    worst[path] += Fraction(w * v, total)
                    return
                for m, hit in product(self.measures, hits):
                    if over:
                        go(path + (m, hit), s, laws, 0 if hit else 100 * p, True)
                    else:
                        c, s2, l2 = self.play(s, laws, m, hit, mind)
                        go(path + (m, hit), s2, l2, p * (c if hit else 100 - c), bool(self.end) and s2[3] >= self.end[0])
            go((), self.start, frozenset(), 1, False)
        return average, worst

    def paths(self, plan):
        """The ways the event can fall out under a plan (a measure, or {"do", "yes", "no"})."""
        hits = (True, False) if self.event else (False,)
        if isinstance(plan, str):
            return [(plan, h) for h in hits]
        return [(plan["do"], h, *rest) for h in hits for rest in self.paths(plan["yes" if h else "no"])]

    def plans(self, n=None):
        n = n or self.rounds
        if n == 1:
            return list(self.measures)
        rest = self.plans(n - 1)
        return [{"do": m, "yes": a, "no": b} for m, a, b in product(self.measures, rest, rest)]

    def worth(self, plan, tables):
        average, worst = tables
        ways = self.paths(plan)
        return sum(average[x] for x in ways), min(worst[x] for x in ways)

    def best(self, tables):
        """(best average, best worst), every plan gone through."""
        every = [self.worth(p, tables) for p in self.plans()]
        return max(a for a, _ in every), max(b for _, b in every)

    def situations(self, question):
        """[{deed: chance}] for each lettered situation of the question."""
        minds, out = self.minds(), []
        for p, now, open_ in re.findall(r"^[a-z]\) (.+?) finds (.*); open (.*)$", question, re.M):
            s, c = numbers(now), Counter()
            for mind, w in minds.items():
                a, g, f, level = mind[self.parties.index(p)]
                c[self.picks(g if f is not None and s[f] >= level else a, s, open_.split(", "))] += w
            out.append({d: Fraction(w, sum(minds.values())) for d, w in c.items()})
        return out
