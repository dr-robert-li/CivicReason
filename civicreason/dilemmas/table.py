"""What the question types without a drawn scenario share: `search` is one, and these eight are the others (border, rescue,
claims, slots, launch, colonies, copies, worlds). Each states a dilemma in a few sentences, prints every figure and asks for
the best choice. A module gives LEVELS, draw(rng, row, level), solve(data), check(data), text(data), final(data),
worth(data, answer) and baseline(question, kind, rng); this file draws until solver and checker agree and turns the answer into a score.

What makes the upper levels hard is how a case is drawn, not its size alone: the figures are close to one another, every
choice bears on most of the others, and a draw is used only if the obvious methods (a rule of
thumb, and improving a random answer step by step) end short of the best.
"""
import json
import random

from civicreason.common import obj

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef"
FILTER = 7  # the first level at which a draw must defeat the shortcuts; below it a case may be small enough to be tried out
_TRIES = 20000


def make(mod, seed, level):
    rejected = {"disagree": 0, "unused": 0}
    for attempt in range(_TRIES):
        data = mod.draw(random.Random(f"civicreason/{mod.NAME}/{level}/{seed}/{attempt}"), mod.LEVELS[level], level)
        if data is None:
            rejected["unused"] += 1
            continue
        if mod.solve(data) != mod.check(data):
            rejected["disagree"] += 1
            continue
        q = {"q": mod.text(data), "answer": data, "final": json.dumps(mod.final(data)), "open": True}
        if _given_away(mod, q, level):
            rejected["unused"] += 1
            continue
        return {"text": "", "questions": [q], "rejected": rejected, "data": data, "theme": None, "archetype": None}
    raise RuntimeError(f"{mod.NAME} level {level} seed {seed}: no case in {_TRIES} draws")


def _given_away(mod, q, level):
    """Whether an answer without reasoning is too often right: a random admissible one more than 12 times in 20, or, from FILTER up, the rule of thumb."""
    hit = lambda kind, k: (a := mod.baseline(q, kind, random.Random(k))) is not None and score(mod, q, json.dumps(a))
    return sum(hit("random", k) for k in range(20)) > 12 or level >= FILTER and bool(hit("greedy", 0))


def score(mod, q, final):
    """1 for a choice that reaches the best value, whichever it is; 0 for any other. The value stated with the choice is not scored,
    except where the choice alone could be guessed (`claims`)."""
    try:
        return float(bool(mod.worth(q["answer"], obj(final))))
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OverflowError):
        return 0.0


def whole(xs, n, base=1):
    """The entries as distinct positions 0 to n - 1, from whole numbers that start at `base`; anything else raises."""
    out = [x - base for x in xs if isinstance(x, int) and not isinstance(x, bool)]
    if len(out) != len(xs) or len(set(out)) != len(out) or not all(0 <= x < n for x in out):
        raise ValueError("not positions")
    return out


def letters(xs, n):
    return whole([LETTERS.index(x) for x in xs], n, 0)


def grid(names, M):
    n = len(names)
    return "| | " + " | ".join(names) + " |\n|" + "---|" * (n + 1) + "\n" + "\n".join(f"| {names[i]} | " + " | ".join("-" if i == j else str(M[i][j]) for j in range(n)) + " |" for i in range(n))


def pairs(rng, n, lo, hi):
    M = [[0] * n for _ in range(n)]
    for a in range(n):
        for b in range(a):
            M[a][b] = M[b][a] = rng.randint(lo, hi)
    return M


def moved(o):
    """Every order that differs from `o` by moving one entry."""
    for i in range(len(o)):
        q = o[:i] + o[i + 1:]
        for j in range(len(o)):
            if j != i:
                yield q[:j] + [o[i]] + q[j:]


def climb(start, steps, cost):
    """Improve an answer by the best single step until none helps; the cost reached (lower is better)."""
    c = cost(start)
    while True:
        best = min(((cost(x), k, x) for k, x in enumerate(steps(start))), default=(c,))
        if best[0] >= c:
            return c
        c, start = best[0], best[2]


END = "\nEnd with a last line in exactly this form: FINAL: "
