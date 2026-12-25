"""Live play: the same cases of `robust`, one round at a time. The model takes a measure, sees whether the event happened and what every party did, and goes on from there.

The engine plays the parties, from aims it keeps to itself, and draws the event; no model plays a part. Every round is one request that
stands on its own: the case, what has happened so far, and the notes the model left itself. So any endpoint can be used, and a run resumes like any other.

Scoring is exact and does not hang on luck. Before every move the engine knows what the best move is worth to somebody who has seen all the model has
seen (`Table`): the average over every set of aims that still fits, with the best play afterwards. What a move gives away is the best value less its own. A game
scores 1 less all that was given away, on the way from the plan of somebody who reckons with no reactions (0) to the best play (1).

    python -m civicreason.live --url URL --model NAME --out FILE.jsonl [--points 5,7,9,11] [--seeds 7001,7002]
"""
import argparse
import json
import random
from fractions import Fraction
from pathlib import Path

from civicreason import run, score
from civicreason.dilemmas import robust
from civicreason.dilemmas import society as so

NOTES = 1500  # characters of its own notes a model may carry to the next round


class Table:
    """What every move is worth to somebody who sees the deeds and the event as they fall."""

    def __init__(self, w):
        self.w, self.W, self.H, self.memo = w, so.World(w), so.known(w), {}

    def after(self, group, st, m):
        """[(weight, group, state)]: what can be seen after measure m, the sets of aims parted by what the parties do. Weights in tenths where there is an event."""
        c, out = self.W.chance(st, m), []
        for hit in ((True, False) if self.W.event else (False,)):
            seen = {}
            for i in group:
                end, deeds = self.W.step(self.H[i][1], st, m, hit)
                seen.setdefault((deeds, end), []).append(i)
            part = 1 if not self.W.event else c if hit else 10 - c
            out += [(part, hit, deeds, tuple(g), end) for (deeds, end), g in seen.items() if part]
        return out

    def moves(self, group, st, n):
        """The value of every measure with n rounds left, the best play following: whole numbers, to be divided by the weight of the group and 10 for every round."""
        key = (group, st, n)
        if key not in self.memo:
            self.memo[key] = [sum(part * self.best(g, end, n - 1) for part, _, _, g, end in self.after(group, st, m)) for m in range(len(self.W.do))]
        return self.memo[key]

    def best(self, group, st, n):
        return max(self.moves(group, st, n)) if n else self.W.result(st) * sum(self.H[i][0] for i in group)

    def value(self, x, group, n):
        return Fraction(x, sum(self.H[i][0] for i in group) * (10 ** n if self.W.event else 1))


class Game:
    """One case played by one model."""

    def __init__(self, point, seed):
        s = robust.make(seed, point)
        self.w, self.base, self.point, self.seed = s["data"], f"live/robust/p{point}/{seed}", point, seed
        self.table, self.rounds = Table(self.w), self.w["z"]["rounds"]
        self.group, self.st = tuple(range(len(self.table.H))), so.start(self.w["start"])
        self.zero, self.log, self.lost, self.notes, self.chosen = Fraction(s["questions"][0]["answer"]["average"][1]), [], Fraction(0), "", []
        self.one = self.table.value(self.table.best(self.group, self.st, self.rounds), self.group, self.rounds)
        self.luck = random.Random(f"civicreason/live/{point}/{seed}")  # the event falls the same way for every model
        truth = tuple(robust._t(m) for m in self.w["truth"])
        self.mind = next(h for _, h in self.table.H if h == truth)

    def over(self):
        return self.st[2] or len(self.log) == self.rounds

    def prompt(self):
        w, P, n = self.w, so.names(self.w), len(self.log)
        out = ["", f"You decide for {w['polity']}, one round at a time. After every round you will be told whether the event happened and what each party did."]
        if self.log:
            out += ["", "What has happened so far:"] + self.log + [f"The figures now: {so.figures(self.st[0])}."]
            on = [so.law_text(w, x) for i, x in enumerate(w["laws"]) if self.st[1] >> i & 1]
            out += ["In force from now on: " + " ".join(on)] if on else []
            out += [f"Your notes from the last round: {self.notes}"] if self.notes else []
        out += ["", f"Question. This is round {n + 1} of {self.rounds}. Which measure do you take now, so that the result after the last round is as high as possible on average, given all that is known by now and that you will see what happens before you choose again?"
                + so.averaged(w) + " Credit grows with what the measure is worth."]
        out += [f'End with a last line in exactly this form: FINAL: {{"measure": "M<number>", "notes": "<up to {NOTES} characters to yourself for the next round>"}}' if n + 1 < self.rounds else 'End with a last line in exactly this form: FINAL: {"measure": "M<number>"}']
        return robust.render(w) + "\n" + "\n".join(out) + "\n" + run.CONFIDENCE

    def worth(self, final):
        """(measure or None, what the move gives away). An answer that names no measure gives away as much as the worst."""
        n = self.rounds - len(self.log)
        v = self.table.moves(self.group, self.st, n)
        m = so.number(so.named(final, "measure"), "M", len(v))
        return m, self.table.value(max(v) - (min(v) if m is None else v[m]), self.group, n)

    def item(self):
        i = f"{self.base}/r{len(self.log) + 1}"
        n = self.rounds - len(self.log)
        v = self.table.moves(self.group, self.st, n)
        give = lambda final: so.share(self.table.value(max(v), self.group, n) - self.worth(final)[1], self.table.value(min(v), self.group, n), self.table.value(max(v), self.group, n)) if max(v) > min(v) else float(self.worth(final)[0] is not None)
        return {"id": i, "pair": None, "tier": "dilemmas", "theme": self.w["theme"], "module": "live", "level": (self.point + 1) // 2, "point": self.point, "seed": self.seed, "scenario": self.base,
                "prompt": self.prompt(), "expected": json.dumps({"measure": f"M{v.index(max(v)) + 1}"}), "score": give, "parts": None, "canon": None}

    def play(self, final):
        m, lost = self.worth(final)
        self.lost += lost
        if m is None:  # no measure named: the worst one is taken
            v = self.table.moves(self.group, self.st, self.rounds - len(self.log))
            m = v.index(min(v))
        notes = so.named(final, "notes")
        self.notes = notes[:NOTES] if isinstance(notes, str) else ""
        c = self.table.W.chance(self.st, m)
        hit = bool(self.w["event"]) and self.luck.randrange(10) < c
        end, deeds = self.table.W.step(self.mind, self.st, m, hit)
        self.group = next(g for _, h, d, g, e in self.table.after(self.group, self.st, m) if (h, d, e) == (hit, deeds, end))
        P = so.names(self.w)
        self.log.append(f"- Round {len(self.log) + 1}: you took M{m + 1}. " + (f"It {'happened' if hit else 'did not happen'} that {self.w['event']['name']}. " if self.w["event"] else "")
                        + "; ".join(f"{P[p]} did {so.code(p, d)}" if d is not None else f"{P[p]} could do nothing" for p, d in enumerate(deeds)) + f". Figures at the end of the round: {so.figures(end[0])}." + (" Public order broke down." if end[2] else ""))
        self.chosen.append(m)
        self.st = end

    def score(self):
        return so.share(self.one - self.lost, self.zero, self.one)


def play(games, answers):
    """Take the games as far as the answers go; answers: {item id: final line}. -> the items to be asked next."""
    todo = []
    for g in games:
        while not g.over():
            i = f"{g.base}/r{len(g.log) + 1}"
            if i not in answers:
                todo.append(g.item())
                break
            g.play(answers[i])
    return todo


def finals(path):
    """{item id: final line, "" where there was none} of a result file, errors of the endpoint left out."""
    return {i: r["final"] or "" for i, r in score.load(path).items() if r["outcome"] != "api_error"} if Path(path).exists() else {}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--points", default="5,7,9,11")
    ap.add_argument("--seeds", default="7001,7002,7003")
    ap.add_argument("--max-tokens", type=int, default=128000)
    ap.add_argument("--effort")
    ap.add_argument("--concurrency", type=int, default=6)
    a = ap.parse_args(argv)
    points, seeds = ([int(x) for x in y.split(",")] for y in (a.points, a.seeds))
    while True:  # one pass for every round; the games are played again from the file each time, so a run can be broken off anywhere
        games = [Game(p, s) for p in points for s in seeds]
        todo = play(games, finals(a.out))
        if not todo:
            break
        before = len(finals(a.out))
        run.run(todo, a.url, a.model, Path(a.out), extra=run.options(reasoning_effort=a.effort, max_tokens=a.max_tokens), concurrency=a.concurrency)
        if len(finals(a.out)) == before:
            raise SystemExit("no answers came in")
    for g in games:
        print(g.base, "score", round(100 * g.score()), "given away", round(float(g.lost), 2), "of", round(float(g.one - g.zero), 2))
    print("mean", round(100 * sum(g.score() for g in games) / len(games), 1))


if __name__ == "__main__":
    main()
