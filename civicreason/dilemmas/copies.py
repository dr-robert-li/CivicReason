"""copies: one rule for every copy of a mind that sees the same thing; which rule does best when no copy knows where it is?

A colour of the sky cannot be settled by itself: in some cases a launch under it helps, in others it spoils a count that
was right, so every rule fails the copies of some case. Solver: all rules at once, each case a set of rules held as the
bits of one whole number, the worths added in binary. Checker: the rules in blocks, each block's sums packed in fields of
one whole number.
"""
import sys

from civicreason.dilemmas import table

NAME = "copies"
# size: colours k, cases m, colours in a case see; worth of a case from 6 to 9
LEVELS = {level: dict(k=k, m=m, see=s) for level, (k, m, s) in enumerate(((3, 4, 2), (3, 5, 2), (4, 6, 2), (5, 9, 3), (6, 12, 3), (8, 18, 4), (10, 26, 4), (14, 42, 4), (15, 50, 5), (24, 90, 5)), 1)}


def value(d, launch):
    return sum(v for see, t, v in d["cases"] if sum(i in launch for i in see) == t)


def _columns(k):
    """Column i: a whole number whose bit x says whether rule x launches under colour i."""
    out = []
    for i in range(k):
        z, step = ((1 << (1 << i)) - 1) << (1 << i), 1 << i + 1
        while step < 1 << k:
            z |= z << step
            step *= 2
        out.append(z)
    return out


def _exactly(cols, full, see, t):
    """The rules under which exactly t of the colours launch."""
    count = [full] + [0] * len(see)
    for i in see:
        count = [count[q] & ~cols[i] | (count[q - 1] & cols[i] if q else 0) for q in range(len(count))]
    return count[t]


def solve(d):
    k = d["k"]
    full, cols, plane = (1 << (1 << k)) - 1, _columns(k), [0] * 12
    for see, t, v in d["cases"]:
        on = _exactly(cols, full, see, t)
        for p in range(4):
            if v >> p & 1:
                carry, q = on, p
                while carry:
                    plane[q], carry = plane[q] ^ carry, plane[q] & carry
                    q += 1
    left, best = full, 0
    for p in range(11, -1, -1):
        if left & plane[p]:
            left &= plane[p]
            best |= 1 << p
    rule = (left & -left).bit_length() - 1
    d["pick"] = [i for i in range(k) if rule >> i & 1]
    return best


def check(d):
    k, low = d["k"], min(d["k"], 11)
    size, width = 1 << low, 2
    rows = []
    for see, t, v in d["cases"]:
        inner, outer = [i for i in see if i < low], [i for i in see if i >= low]
        # by the number that launch among the outer colours: the block's rules that then make the case succeed, worth v in their own field
        by = []
        for up in range(len(outer) + 1):
            by.append(int.from_bytes(b"".join((v if sum(x >> i & 1 for i in inner) == t - up else 0).to_bytes(width, "little") for x in range(size)), "little"))
        rows.append((sum(1 << i for i in outer), by))
    best = 0
    for block in range(0, 1 << k, size):
        total = 0
        for outer, by in rows:
            total += by[(block & outer).bit_count()]
        best = max(best, max(memoryview(total.to_bytes(size * width, "little")).cast("H")))
    return best


def draw(rng, row, level):
    k = row["k"]
    d = {"k": k, "cases": [[sorted(rng.sample(range(k), row["see"])), rng.randint(1, row["see"] - 1), rng.randint(6, 9)] for _ in range(row["m"])]}
    d["best"] = solve(d)
    if sum(v for _, _, v in d["cases"]) == d["best"]:
        return None  # no dilemma: one rule serves every case
    if level >= table.FILTER:
        at = [[c for c in d["cases"] if i in c[0]] for i in range(k)]
        hits = 0
        for _ in range(60):
            s = {i for i in range(k) if rng.random() < .5}
            while True:
                gain = lambda i: value({"cases": at[i]}, s ^ {i}) - value({"cases": at[i]}, s)
                g, i = max((gain(i), i) for i in range(k))
                if g <= 0:
                    break
                s ^= {i}
            hits += value(d, s) == d["best"]
        if hits > 2:
            return None
    return d


def text(d):
    k = d["k"]
    return (f"A mind has been copied many times, and its copies wake on worlds that cannot contact one another. A copy sees only the colour of its sky, one of {k}, numbered 1 to {k}. Copies that see the same colour must act the same way, so the founders fix one rule in advance: for each colour, launch or stay. Whatever the rule, it will be wrong for some copies.\n\n"
            "Exactly one of these cases is true, all equally likely, and no copy can tell which. In each case one copy wakes under each of the colours listed, and the case succeeds if exactly the stated number of those copies launch, and fails otherwise.\n"
            + "\n".join(f"- Case {i + 1}: colours {', '.join(str(s + 1) for s in see)}; exactly {t} must launch; worth {v}." for i, (see, t, v) in enumerate(d["cases"]))
            + "\n\nA case that does not succeed is worth 0.\n\nQuestion. Which rule makes the sum of the worths over all the cases as large as possible, and what is that sum? If several rules reach it, give one."
            + table.END + '{"launch": [<colours that launch>], "sum": <integer>}')


def final(d):
    return {"launch": [i + 1 for i in d["pick"]], "sum": d["best"]}


def worth(d, a):
    return value(d, set(table.whole(a["launch"], d["k"]))) == d["best"]


def baseline(q, kind, rng):
    d = q["answer"]
    if kind == "random":
        s = {i for i in range(d["k"]) if rng.random() < .5}
    elif kind == "greedy":  # nobody launches; change one colour at a time while that helps
        s = set()
        while value(d, b := max((s ^ {i} for i in range(d["k"])), key=lambda x: value(d, x))) > value(d, s):
            s = b
    else:
        return None
    return {"launch": [i + 1 for i in sorted(s)], "sum": value(d, s)}


def make(seed, level, archetype=None):
    return table.make(sys.modules[__name__], seed, level)


def score(q, final_):
    return table.score(sys.modules[__name__], q, final_)
