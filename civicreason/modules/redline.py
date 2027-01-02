"""redline: choose a policy package that breaches the fewest stakeholders' hard limits.

Solver: best-first depth-first search over dimensions, pruned by the breaches already certain. Checker: for
every distinct limit, list every package that crosses it and mark its holders on that package; then count the
marked stakeholders of every package. Any package the checker counts as optimal is a full answer.
From level 8 there are too many packages to list, and the checker is a different exact method (`_window`).
"""
import itertools
import json

from civicreason.common import build, get, num, obj, people, words

# One row per level; a new level is a new row. size: n stakeholders. depth: dimensions and options (the package
# space), limits per stakeholder, options joined in one limit (arity), share of limits with an "unless" exception,
# share of stakeholders who are veto holders (sparing them comes first, which turns the count into a trade-off).
# The two hardest levels are long as well as deep: 120 and 240 stakeholders.
# Levels 6 and 7 keep 240 stakeholders and add depth: more dimensions, `min_arity` (the fewest options one limit
# joins; at 2 no limit can be read off one option alone), `save` (share of exceptions that carry an exception of
# their own, "except with"), and `trap`: a draw is used only if the obvious method ends short of an optimal package
# in both questions (start from the option of each dimension that the fewest limits name, veto holders' limits
# first, then change one dimension at a time while that gives a better package).
# Levels 8 to 10 grow the number of packages past what can be listed (3^12, 3^16, 3^22) and make the limits dense
# enough that every package breaches dozens of stakeholders. `span`: every stakeholder's limits name only
# dimensions within that many neighbouring ones, which is what lets the checker count without listing. Only a
# best package scores there.
LEVELS = {
    1: dict(n=8, dims=4, options=3, limits=2, arity=1, unless=0.0, veto=0.0),
    2: dict(n=20, dims=4, options=3, limits=2, arity=2, unless=0.0, veto=0.0),
    3: dict(n=60, dims=5, options=3, limits=2, arity=2, unless=0.15, veto=0.0),
    4: dict(n=120, dims=6, options=3, limits=3, arity=3, unless=0.3, veto=0.15),
    5: dict(n=240, dims=8, options=3, limits=3, arity=3, unless=0.5, veto=0.25),
    6: dict(n=240, dims=9, options=3, limits=3, arity=3, unless=0.5, veto=0.3, min_arity=1, save=0.3, trap=True),
    7: dict(n=240, dims=10, options=3, limits=3, arity=3, unless=0.6, veto=0.35, min_arity=2, save=0.5, trap=True),
    8: dict(n=240, dims=12, options=3, limits=3, arity=2, unless=0.6, veto=0.35, min_arity=1, save=0.5, trap=True, span=4),
    9: dict(n=240, dims=16, options=3, limits=3, arity=2, unless=0.6, veto=0.35, min_arity=1, save=0.5, trap=True, span=4),
    10: dict(n=240, dims=22, options=3, limits=3, arity=2, unless=0.6, veto=0.35, min_arity=1, save=0.5, trap=True, span=5),
}
MAX_OPTIMAL_SHARE = 0.04  # a draw is not used when more than this share of all packages is optimal (a guess would score)
_DIMS = ["bridge toll", "market hours", "grain reserve", "watch levy", "school tithe", "canal dredging", "militia term", "salt duty",
         "fishing quota", "mill licence"]
_MORE = ["well rights", "ferry charter", "tannery rule", "night watch", "granary tax", "forest dues", "road corvee", "market stalls",
         "guild seats", "harbour fee", "seed loans", "wool staple"]  # only drawn on where ten dimensions are not enough
_OPTS = ["abolished", "kept as it is", "doubled", "halved", "set by each district", "frozen for five years", "phased out over a decade",
         "tied to the harvest", "decided by lot each year"]
_REFUSE = ["will not accept", "rules out", "refuses", "cannot sign"]
_BODY = ["Council", "Synod", "Table", "Commission"]


def _marks(data):
    """For every package, the stakeholders it breaches, as a bit mask over their positions in the list."""
    sizes = [range(len(d["options"])) for d in data["dims"]]
    holders = {}
    for i, p in enumerate(data["people"]):
        for limit in p["limits"]:
            key = (tuple(map(tuple, limit["all"])), tuple(limit["unless"] or ()), tuple(limit.get("save") or ()))
            holders[key] = holders.get(key, 0) | 1 << i
    marked = dict.fromkeys(itertools.product(*sizes), 0)
    for (pinned, unless, save), mask in holders.items():
        pinned = dict(pinned)
        axes = [[pinned[d]] if d in pinned else [o for o in r if (d, o) != unless] for d, r in enumerate(sizes)]
        for pkg in itertools.product(*axes):
            marked[pkg] |= mask
        if save:  # the packages the exception would have spared, had they not included the option that cancels it
            pinned.update([unless, save])
            for pkg in itertools.product(*[[pinned[d]] if d in pinned else r for d, r in enumerate(sizes)]):
                marked[pkg] |= mask
    return marked


def _pool(data, marks, skip=None):
    """[veto holders breached, stakeholders breached] for each package, leaving out the stakeholders of district `skip`."""
    keep = sum(1 << i for i, p in enumerate(data["people"]) if p["district"] != skip)
    veto = sum(1 << i for i, p in enumerate(data["people"]) if p["veto"]) & keep
    return [[(mask & veto).bit_count(), (mask & keep).bit_count()] for mask in marks.values()]


def _shortcut(data, skip):
    """Where the obvious method ends, as [veto holders breached, stakeholders breached]: start from the option of each
    dimension that the fewest limits name (veto holders' limits first), then change one dimension at a time for as
    long as that gives a better package."""
    sizes = [range(len(d["options"])) for d in data["dims"]]
    people = [p for p in data["people"] if p["district"] != skip]
    named = [[[0, 0] for _ in r] for r in sizes]
    for p in people:
        for d, o in [code for limit in p["limits"] for code in limit["all"]]:
            named[d][o][0] += p["veto"]
            named[d][o][1] += 1

    def value(pkg):
        hit = [p["veto"] for p in people if any(_crossed(limit, pkg) for limit in p["limits"])]
        return [sum(hit), len(hit)]

    pkg = [min(r, key=lambda o: named[d][o]) for d, r in enumerate(sizes)]
    here = value(pkg)
    while True:
        there, d, o = min((value(pkg[:d] + [o] + pkg[d + 1:]), d, o) for d, r in enumerate(sizes) for o in r)
        if there >= here:
            return here
        pkg[d], here = o, there


def _draw(rng, level):
    row = LEVELS[level]
    nd, no = row["dims"], row["options"]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "body": rng.choice(_BODY), "refuse": rng.choice(_REFUSE), "districts": words(rng, 4),
            "dims": [{"name": n, "options": rng.sample(_OPTS, no)} for n in rng.sample(_DIMS + _MORE if nd > len(_DIMS) else _DIMS, nd)], "people": []}
    dislike = [[rng.choice([1, 2, 4]) for _ in range(no)] for _ in range(nd)]  # some options draw more limits than others
    near = range(nd)
    for name in people(rng, row["n"]):
        limits = []
        if "span" in row:  # this stakeholder's limits name only these neighbouring dimensions
            near = range(rng.randrange(nd - row["span"] + 1), nd)[:row["span"]]
        for _ in range(rng.randint(1, row["limits"])):
            ds = rng.sample(near, rng.randint(row.get("min_arity", 1), row["arity"]))
            limit = {"all": [[d, rng.choices(range(no), dislike[d])[0]] for d in sorted(ds)], "unless": None}
            if rng.random() < row["unless"]:
                d = rng.choice([d for d in near if d not in ds])
                limit["unless"] = [d, rng.randrange(no)]
                if row.get("save") and rng.random() < row["save"]:
                    limit["save"] = [rng.choice([x for x in near if x not in ds + [d]]), rng.randrange(no)]
            if limit not in limits:
                limits.append(limit)
        data["people"].append({"name": name, "district": rng.randrange(4), "veto": rng.random() < row["veto"], "limits": limits})
    data["skip"] = rng.randrange(4)  # the second question drops this district's stakeholders
    if row.get("trap") and any(_shortcut(data, skip) == _search(data, skip)[0] for skip in (None, data["skip"])):
        return None
    if "span" in row:
        data["mean"] = [_window(data, skip)[0][1] + 2 for skip in (None, data["skip"])]  # puts the zero point of the score one breach above the best
        return data
    marks, data["mean"] = _marks(data), []
    for skip in (None, data["skip"]):
        pool = _pool(data, marks, skip)
        best = min(pool)
        if pool.count(best) > MAX_OPTIMAL_SHARE * len(pool):
            return None
        rivals = [total for vetoes, total in pool if vetoes == best[0]]  # packages that spare as many veto holders as the best
        data["mean"].append(sum(rivals) / len(rivals))  # their average breaches set the zero point for partial credit
    return data


def _crossed(limit, pkg):
    spared = limit["unless"] and pkg[limit["unless"][0]] == limit["unless"][1]
    if spared and limit.get("save"):  # an exception with an exception of its own
        spared = pkg[limit["save"][0]] != limit["save"][1]
    return all(pkg[d] == o for d, o in limit["all"]) and not spared


def _search(data, skip=None):
    """-> [[fewest veto holders breached, fewest stakeholders breached given that], one package reaching it]."""
    nd = len(data["dims"])
    no = len(data["dims"][0]["options"])
    due = [[[] for _ in range(no)] for _ in range(nd)]  # due[d][o]: limits decided at dimension d that option o does not rule out
    for i, p in enumerate(data["people"]):
        if p["district"] != skip:
            for limit in p["limits"]:
                last = dict(limit["all"] + ([limit["unless"]] if limit["unless"] else []))
                d, save = max(last), limit.get("save")
                if save:  # decided once its last dimension is; which options leave it open is left to _crossed
                    d = max(d, save[0])
                for o in range(no):
                    if save or (o == last[d]) != (limit["unless"] is not None and limit["unless"][0] == d):
                        due[d][o].append((1 << i, limit))
    veto = sum(1 << i for i, p in enumerate(data["people"]) if p["veto"])
    cost = lambda dead: [(dead & veto).bit_count(), dead.bit_count()]  # can only grow as more dimensions are chosen
    best = [[len(data["people"]) + 1, 0], None]

    def go(d, pkg, dead):
        if cost(dead) >= best[0]:
            return
        if d == nd:
            best[:] = [cost(dead), list(pkg)]
            return
        kids = []
        for o in range(no):
            after, trial = dead, pkg + [o]
            for bit, limit in due[d][o]:
                if not after & bit and _crossed(limit, trial):
                    after |= bit
            kids.append((cost(after), o, after))
        for _, o, after in sorted(kids):
            go(d + 1, pkg + [o], after)

    go(0, [], 0)
    return best


def solve(data):
    return [_search(data)[0], _search(data, data["skip"])[0]]


def _window(data, skip=None):
    """Checker where there are too many packages to list and every stakeholder's limits lie within `span` neighbouring
    dimensions: one pass over the dimensions, keeping for every setting of the last span-1 of them the fewest breaches
    among the stakeholders whose limits end there or earlier, and how many packages reach it.
    -> [[veto holders breached, stakeholders breached], number of best packages]."""
    span, nd = LEVELS[data["level"]]["span"], len(data["dims"])
    ends = [[] for _ in range(nd)]
    for p in data["people"]:
        if p["district"] != skip:
            ends[max(code[0] for limit in p["limits"] for code in limit["all"] + [limit["unless"], limit.get("save")] if code)].append(p)

    def breached(p, pkg):  # written apart from _crossed
        for limit in p["limits"]:
            if all(pkg[d] == o for d, o in limit["all"]):
                if limit["unless"] is None or pkg[limit["unless"][0]] != limit["unless"][1]:
                    return True
                if limit.get("save") is not None and pkg[limit["save"][0]] == limit["save"][1]:
                    return True
        return False

    states = {(): (0, 0, 1)}
    for d in range(nd):
        new = {}
        for tail, (vetoes, total, ways) in states.items():
            for o in range(len(data["dims"][d]["options"])):
                recent = tail + (o,)
                pkg = dict(zip(range(d + 1 - len(recent), d + 1), recent))
                hit = [p["veto"] for p in ends[d] if breached(p, pkg)]
                key, cost = recent[1 - span:], (vetoes + sum(hit), total + len(hit))
                if key not in new or cost < new[key][:2]:
                    new[key] = cost + (ways,)
                elif cost == new[key][:2]:
                    new[key] = cost + (new[key][2] + ways,)
        states = new
    best = min(v[:2] for v in states.values())
    return [list(best), sum(v[2] for v in states.values() if v[:2] == best)]


def check(data):
    if "span" in LEVELS[data["level"]]:
        return [_window(data)[0], _window(data, data["skip"])[0]]
    marks = _marks(data)
    return [min(_pool(data, marks)), min(_pool(data, marks, data["skip"]))]  # lists compare veto holders first


def _code(d, o):
    return f"{chr(65 + d)}{o + 1}"


def _limit_text(limit):
    return ("+".join(_code(d, o) for d, o in limit["all"]) + (f" unless {_code(*limit['unless'])}" if limit["unless"] else "")
            + (f" except with {_code(*limit['save'])}" if limit.get("save") else ""))


def render(data):
    lines = [f"The {data['body']} of {data['polity']} must settle one package: exactly one option on each of the {len(data['dims'])} dimensions below.", ""]
    for d, dim in enumerate(data["dims"]):
        lines.append(f"{chr(65 + d)}. {dim['name']}: " + "; ".join(f"{_code(d, o)} = {name}" for o, name in enumerate(dim["options"])))
    rules = "Each stakeholder has hard limits. A limit written as one code (such as B3) is breached by any package that includes that option."
    if any(len(l["all"]) > 1 for p in data["people"] for l in p["limits"]):
        rules += " A limit written as codes joined by + (such as A1+D2) is breached only by a package that includes all of those options."
    if any(l["unless"] for p in data["people"] for l in p["limits"]):
        rules += " A limit followed by \"unless\" and a code (such as B3 unless C1) is not breached by a package that includes the option after \"unless\"."
    if any(l.get("save") for p in data["people"] for l in p["limits"]):
        rules += (" Where \"except with\" and a further code follow (such as B3 unless C1 except with D2), the option after \"except with\" cancels the "
                  "exception: a package that includes both it and what the limit forbids breaches the limit, whether or not it includes the option after \"unless\".")
    rules += " A stakeholder is breached when at least one of their limits is breached."
    better = "A package is better than another when it breaches fewer stakeholders."
    if any(p["veto"] for p in data["people"]):
        better = ("Some stakeholders are veto holders. A package that breaches fewer veto holders is always better, however many other "
                  "stakeholders it breaches; between packages that breach equally many veto holders, the one that breaches fewer stakeholders in all is better.")
    lines += ["", rules, "", better, "", f"Hard limits of the {len(data['people'])} stakeholders (name, district):"]
    for i, p in enumerate(data["people"], 1):
        who = data["districts"][p["district"]] + (", veto holder" if p["veto"] else "")
        lines.append(f"{i}. {p['name']} ({who}) {data['refuse']}: " + "; ".join(map(_limit_text, p["limits"])) + ".")
    return "\n".join(lines)


def make(seed, level):
    data, answer, rejected = build("redline", seed, level, _draw, solve, check)
    form = "{" + ", ".join(f'"{chr(65 + d)}": <option number>' for d in range(len(data["dims"]))) + "}"
    tail = f" If several packages are equally good, any one of them is a full answer.\nEnd with a last line in exactly this form: FINAL: {form}"
    texts = ["Question. Choose the best package.",
             f"Question. Suppose every stakeholder from the {data['districts'][data['skip']]} district leaves the talks, so their limits no longer count. "
             "Choose the best package for the stakeholders who remain."]
    questions = []
    for text, opt, mean, skip in zip(texts, answer, data["mean"], (None, data["skip"])):
        example = _search(data, skip)[1]
        questions.append({
            "q": text + tail,
            "answer": {"opt": opt, "zero": opt[1] + (mean - opt[1]) / 2, "sizes": [len(d["options"]) for d in data["dims"]],
                       "people": [[p["veto"], p["limits"]] for p in data["people"] if p["district"] != skip]},
            "final": json.dumps({chr(65 + d): o + 1 for d, o in enumerate(example)})})
    return {"text": render(data), "questions": questions, "rejected": rejected, "data": data}


def score(question, final):
    """1 for any optimal package. A package that breaches more veto holders than necessary scores 0. Otherwise up
    to 0.5, falling to 0 at halfway between the optimal and the average number of breaches (from level 8: at one
    breach more than the optimal, so only an optimal package scores)."""
    a, o, pkg = question["answer"], obj(final), []
    for d, size in enumerate(a["sizes"]):
        v = num(get(o, chr(65 + d)))
        if v not in range(1, size + 1):
            return 0.0
        pkg.append(int(v) - 1)
    hit = [veto for veto, limits in a["people"] if any(_crossed(limit, pkg) for limit in limits)]
    vetoes, total = sum(hit), len(hit)
    if [vetoes, total] == a["opt"]:
        return 1.0
    return 0.0 if vetoes > a["opt"][0] else 0.5 * max(0.0, 1 - (total - a["opt"][1]) / (a["zero"] - a["opt"][1]))
