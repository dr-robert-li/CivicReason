"""credibility: an agreed package that nothing binds the parties to, and what would make it stick.

Each lever is set by one party, the levers are set in a stated order, and each party sets its lever for its own
final position, knowing those after it will do the same. The first answer is the package that results. The second
is a mapping from each offered device (a bond, handing a lever to an independent body, a change in the order) to
the package that results with that device alone in force; some devices deliver the agreed package and some do
not, and in some scenarios the agreement needs no device at all. Solver: recursion down the order of moves with
running positions. Checker: the table of every package through the engine's plain functions, folded from the
last mover back to the first.
"""
import itertools
import json
import sys

from civicreason.common import fraction, get, obj, same
from civicreason.dilemmas import engine

NAME = "credibility"
# One row per level. size: n parties. depth: k levers set in turn, each with `settings` settings above 0, joint
# effects, and the number of devices to work through.
LEVELS = {
    1: dict(n=2, k=2, settings=2, links=0, devices=2),
    2: dict(n=3, k=2, settings=2, links=0, devices=2),
    3: dict(n=4, k=3, settings=2, links=1, devices=3),
    4: dict(n=6, k=4, settings=2, links=3, devices=4),
    5: dict(n=8, k=5, settings=2, links=5, devices=5),
}


def draw(rng, level, arch):
    row = LEVELS[level]
    n, k = row["n"], row["k"]
    w = engine.frame(rng, arch, n, k)
    w["own"] = rng.sample(range(n), min(n, k)) + [rng.randrange(n) for _ in range(k - n)]
    engine.pw(rng, w, row["settings"], 2 + (n > 3), row["links"], own=w["own"])
    for l, a in enumerate(w["own"]):  # mostly, moving a lever costs the party that sets it and helps someone else
        b = next(b for b in range(n) if w["effects"][l][0][b] < 0)
        if w["effects"][l][0][a] > 0 and rng.random() < 0.6:
            for r in w["effects"][l]:
                r[a], r[b] = r[b], r[a]
    w["deal"] = [0] * k
    free, at = _s_play(w, None)
    movers = sorted(set(w["own"]))
    easy = arch["lot"] < 0.12  # the agreement that needs no device: what the parties would do anyway
    if easy:
        if not any(free):
            return None
        w["deal"] = free
    else:
        packages = [list(p) for p in itertools.product(range(row["settings"] + 1), repeat=k)]
        better = [p for p in packages if all(x > y for a, (x, y) in enumerate(zip(engine.position(w, p), at)) if a in movers)]
        if not better or (not any(free) and rng.random() < 0.98):
            return None  # "nobody moves a lever" may be what results, but hardly ever: it is what answering with nothing says
        w["deal"] = rng.choice(better)
    offers = [{"kind": "bond", "actors": [a], "size": rng.randint(1, 6)} for a in movers] + [{"kind": "bond", "actors": movers, "size": rng.randint(1, 6)}]
    offers += [{"kind": "delegate", "lever": l} for l in range(k)]
    offers += [{"kind": "move", "lever": l, "to": to} for l in range(k) for to in ("first", "last") if l != (0 if to == "first" else k - 1)]
    rng.shuffle(offers)
    keeps = [d for d in offers if _s_play(w, d)[0] == w["deal"]]
    breaks = [d for d in offers if d not in keeps]
    if not keeps or not (breaks or easy):
        return None  # some device must deliver the agreed package and, where one is needed, some must not
    first = keeps[:1] + breaks[:1]
    w["devices"] = rng.sample((first + [d for d in offers if d not in first])[:row["devices"]], row["devices"])
    return w


def _setup(w, dev):
    """(order of moves, the lever held at its agreed setting or None, the parties under bond, the size of the bond)."""
    order, kind = list(range(len(w["levers"]))), dev["kind"] if dev else None
    if kind == "move":
        order.remove(dev["lever"])
        order.insert(0 if dev["to"] == "first" else len(order), dev["lever"])
    return order, dev["lever"] if kind == "delegate" else None, dev["actors"] if kind == "bond" else [], dev["size"] if kind == "bond" else 0


def _s_play(w, dev):
    order, held, bonded, size = _setup(w, dev)
    deal, own, top = w["deal"], w["own"], len(w["effects"][0])

    def leaf(pkg, pos):
        pos = list(pos)
        for link in w["links"]:
            (a, s), (b, t) = link["when"]
            if pkg[a] >= s and pkg[b] >= t:
                pos[link["actor"]] += link["delta"]
        for a in bonded:
            if any(pkg[l] != deal[l] for l in order if own[l] == a):
                pos[a] -= size
        return pos

    def go(i, pkg, pos):
        if i == len(order):
            return pkg, leaf(pkg, pos)
        l, best = order[i], None
        for s in ([deal[l]] if l == held else range(top + 1)):
            end = go(i + 1, pkg[:l] + [s] + pkg[l + 1:], [p + d for p, d in zip(pos, w["effects"][l][s - 1])] if s else pos)
            if best is None or end[1][own[l]] > best[1][own[l]]:  # strictly better only: a tie leaves the lower setting
                best = end
        return best

    return go(0, [0] * len(order), w["base"])


def solve(w):
    return {"free": _s_play(w, None)[0], "devices": [_s_play(w, d)[0] for d in w["devices"]]}


def _c_play(w, dev):
    order, held, bonded, size = _setup(w, dev)
    table = {}  # settings in the order of moves -> (package, final positions)
    for pkg in itertools.product(range(len(w["effects"][0]) + 1), repeat=len(order)):
        pos = engine.position(w, pkg)
        for a in bonded:
            if [pkg[l] for l in order if w["own"][l] == a] != [w["deal"][l] for l in order if w["own"][l] == a]:
                pos[a] -= size
        table[tuple(pkg[l] for l in order)] = (list(pkg), pos)
    for l in reversed(order):  # fold the last remaining mover's choice into what the earlier movers face
        folded = {}
        for key in sorted(table):
            if l == held and key[-1] != w["deal"][l]:
                continue
            if key[:-1] not in folded or table[key][1][w["own"][l]] > folded[key[:-1]][1][w["own"][l]]:
                folded[key[:-1]] = table[key]
        table = folded
    return table[()][0]


def check(w):
    return {"free": _c_play(w, None), "devices": [_c_play(w, d) for d in w["devices"]]}


def _device(w, d):
    name = lambda a: w["actors"][a]["name"]
    if d["kind"] == "bond":
        who = name(d["actors"][0]) + " posts" if len(d["actors"]) == 1 else "every party that sets a lever posts"
        return f"Bond: {who} a bond of {d['size']}, taken off its final position if any lever it sets ends at a setting other than the agreed one."
    if d["kind"] == "delegate":
        return (f"Delegation: {engine.LETTERS[d['lever']]} is taken from {name(w['own'][d['lever']])} and held at its agreed setting by an independent body; "
                "everyone knows this from the start.")
    return f"Order: {engine.LETTERS[d['lever']]} is set {d['to']}; the other levers keep their order."


def render(w):
    lines = engine.intro(w) + engine.lever_text(w, costs=False, owners=w["own"])
    lines += ["", "How the levers are set. They are set one at a time, in the order " + ", ".join(engine.LETTERS[:len(w["levers"])]) + ". Each party sees the "
              "settings already chosen and picks the setting that leaves it with the highest final position, knowing that everyone who moves after it will "
              "do the same. If several settings leave it equally well off, it takes the lowest of them.",
              "", "The agreed package: " + ", ".join(f"{engine.LETTERS[l]} at setting {s}" for l, s in enumerate(w["deal"])) + ".",
              "", "Devices. Each is considered on its own, with everything else as stated above."]
    return "\n".join(lines + [f"{i}. {_device(w, d)}" for i, d in enumerate(w["devices"], 1)])


def questions(w, ans):
    form = engine.final_form(w)
    q1 = ("Question. No device is in force and nothing binds the parties to the agreed package. What package results?\n"
          f"End with a last line in exactly this form: FINAL: {form}")
    q2 = ("Question. For each device, what package results when that device alone is in force?\n"
          "End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{i}": {form}' for i in range(1, len(w["devices"]) + 1)) + "}")
    a1 = engine.lettered(ans["free"])
    a2 = {str(i): engine.lettered(p) for i, p in enumerate(ans["devices"], 1)}
    return [{"q": q1, "answer": {"free": a1}, "final": json.dumps(a1)}, {"q": q2, "answer": a2, "final": json.dumps(a2)}]


def score(question, final):
    """The package without a device: right or wrong. Devices: fraction whose whole package is right."""
    o, a = obj(final), question["answer"]
    return float(same(o, a["free"])) if "free" in a else fraction(same(get(o, k), v) for k, v in a.items())


def make(seed, level, archetype=None):
    return engine.make(sys.modules[__name__], seed, level, archetype)


canon = engine.canon
