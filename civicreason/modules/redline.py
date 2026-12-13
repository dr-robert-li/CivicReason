"""redline: choose a policy package that breaches the fewest stakeholders' hard limits.

Solver: best-first depth-first search over dimensions, pruned by the breaches already certain. Checker: for
every distinct limit, list every package that crosses it and mark its holders on that package; then count the
marked stakeholders of every package. Any package the checker counts as optimal is a full answer.
"""
import itertools
import json

from civicreason.common import build, get, num, obj, people, words

# One row per level; a new level is a new row. size: n stakeholders. depth: dimensions and options (the package
# space), limits per stakeholder, options joined in one limit (arity), share of limits with an "unless" exception,
# share of stakeholders who are veto holders (sparing them comes first, which turns the count into a trade-off).
# Size stops growing at 60: above that, levels get harder through interacting limits, not through more rows.
LEVELS = {
    1: dict(n=8, dims=4, options=3, limits=2, arity=1, unless=0.0, veto=0.0),
    2: dict(n=20, dims=4, options=3, limits=2, arity=2, unless=0.0, veto=0.0),
    3: dict(n=60, dims=5, options=3, limits=2, arity=2, unless=0.15, veto=0.0),
    4: dict(n=60, dims=6, options=3, limits=3, arity=3, unless=0.3, veto=0.15),
    5: dict(n=60, dims=8, options=3, limits=3, arity=3, unless=0.5, veto=0.25),
}
MAX_OPTIMAL_SHARE = 0.04  # a draw is not used when more than this share of all packages is optimal (a guess would score)
_DIMS = ["bridge toll", "market hours", "grain reserve", "watch levy", "school tithe", "canal dredging", "militia term", "salt duty",
         "fishing quota", "mill licence"]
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
            key = (tuple(map(tuple, limit["all"])), tuple(limit["unless"] or ()))
            holders[key] = holders.get(key, 0) | 1 << i
    marked = dict.fromkeys(itertools.product(*sizes), 0)
    for (pinned, unless), mask in holders.items():
        pinned = dict(pinned)
        axes = [[pinned[d]] if d in pinned else [o for o in r if (d, o) != unless] for d, r in enumerate(sizes)]
        for pkg in itertools.product(*axes):
            marked[pkg] |= mask
    return marked


def _pool(data, marks, skip=None):
    """[veto holders breached, stakeholders breached] for each package, leaving out the stakeholders of district `skip`."""
    keep = sum(1 << i for i, p in enumerate(data["people"]) if p["district"] != skip)
    veto = sum(1 << i for i, p in enumerate(data["people"]) if p["veto"]) & keep
    return [[(mask & veto).bit_count(), (mask & keep).bit_count()] for mask in marks.values()]


def _draw(rng, level):
    row = LEVELS[level]
    nd, no = row["dims"], row["options"]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "body": rng.choice(_BODY), "refuse": rng.choice(_REFUSE), "districts": words(rng, 4),
            "dims": [{"name": n, "options": rng.sample(_OPTS, no)} for n in rng.sample(_DIMS, nd)], "people": []}
    dislike = [[rng.choice([1, 2, 4]) for _ in range(no)] for _ in range(nd)]  # some options draw more limits than others
    for name in people(rng, row["n"]):
        limits = []
        for _ in range(rng.randint(1, row["limits"])):
            ds = rng.sample(range(nd), rng.randint(1, row["arity"]))
            limit = {"all": [[d, rng.choices(range(no), dislike[d])[0]] for d in sorted(ds)], "unless": None}
            if rng.random() < row["unless"]:
                d = rng.choice([d for d in range(nd) if d not in ds])
                limit["unless"] = [d, rng.randrange(no)]
            if limit not in limits:
                limits.append(limit)
        data["people"].append({"name": name, "district": rng.randrange(4), "veto": rng.random() < row["veto"], "limits": limits})
    data["skip"] = rng.randrange(4)  # the second question drops this district's stakeholders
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
    return all(pkg[d] == o for d, o in limit["all"]) and not (limit["unless"] and pkg[limit["unless"][0]] == limit["unless"][1])


def _search(data, skip=None):
    """-> [[fewest veto holders breached, fewest stakeholders breached given that], one package reaching it]."""
    nd = len(data["dims"])
    no = len(data["dims"][0]["options"])
    due = [[[] for _ in range(no)] for _ in range(nd)]  # due[d][o]: limits decided at dimension d that option o does not rule out
    for i, p in enumerate(data["people"]):
        if p["district"] != skip:
            for limit in p["limits"]:
                last = dict(limit["all"] + ([limit["unless"]] if limit["unless"] else []))
                d = max(last)
                for o in range(no):
                    if (o == last[d]) != (limit["unless"] is not None and limit["unless"][0] == d):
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


def check(data):
    marks = _marks(data)
    return [min(_pool(data, marks)), min(_pool(data, marks, data["skip"]))]  # lists compare veto holders first


def _code(d, o):
    return f"{chr(65 + d)}{o + 1}"


def _limit_text(limit):
    return "+".join(_code(d, o) for d, o in limit["all"]) + (f" unless {_code(*limit['unless'])}" if limit["unless"] else "")


def render(data):
    lines = [f"The {data['body']} of {data['polity']} must settle one package: exactly one option on each of the {len(data['dims'])} dimensions below.", ""]
    for d, dim in enumerate(data["dims"]):
        lines.append(f"{chr(65 + d)}. {dim['name']}: " + "; ".join(f"{_code(d, o)} = {name}" for o, name in enumerate(dim["options"])))
    rules = "Each stakeholder has hard limits. A limit written as one code (such as B3) is breached by any package that includes that option."
    if any(len(l["all"]) > 1 for p in data["people"] for l in p["limits"]):
        rules += " A limit written as codes joined by + (such as A1+D2) is breached only by a package that includes all of those options."
    if any(l["unless"] for p in data["people"] for l in p["limits"]):
        rules += " A limit followed by \"unless\" and a code (such as B3 unless C1) is not breached by a package that includes the option after \"unless\"."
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
    to 0.5, falling to 0 at halfway between the optimal and the average number of breaches."""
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
