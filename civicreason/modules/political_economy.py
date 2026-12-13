"""political_economy: apply invented tax and transfer packages to household groups.

Solver: closed-form band arithmetic. Checker: walks each household's income in slices of 20 and each taper step
one at a time, in exact fractions. All amounts are small multiples chosen so every result is a whole number.
"""
import json
from fractions import Fraction

from civicreason.common import build, fraction, get, obj, plain, same, words

# One row per level; a new level is a new row. size: household groups; `district` is how many of them sit in the
# district whose budget is asked. depth: packages, tax bands, and which rules a package may carry and so interact:
# allowance, grant per dependant, hearth levy per member, a district supplement or surcharge, a grant taper, a cap
# on tax and levy together; `marginal` adds the question of what a household keeps of a rise in income;
# `contest` is the least number of different groups that must come out worst off across the packages (a draw where
# one group is worst off whatever the package is not used at that level).
LEVELS = {
    1: dict(groups=6, district=3, packages=2, bands=1, allowance=False, grant=True, levy=False, adjust=False, taper=False, cap=False, marginal=False, contest=1),
    2: dict(groups=20, district=4, packages=3, bands=2, allowance=True, grant=True, levy=False, adjust=False, taper=False, cap=False, marginal=False, contest=1),
    3: dict(groups=60, district=5, packages=3, bands=3, allowance=True, grant=True, levy=True, adjust=True, taper=False, cap=False, marginal=False, contest=2),
    4: dict(groups=120, district=5, packages=3, bands=3, allowance=True, grant=True, levy=True, adjust=True, taper=True, cap=False, marginal=True, contest=2),
    5: dict(groups=240, district=5, packages=4, bands=3, allowance=True, grant=True, levy=True, adjust=True, taper=True, cap=True, marginal=True, contest=3),
}
STEP = 20  # every income, allowance and band edge is a multiple of this
_TRADES = ["weavers", "millers", "ferrymen", "masons", "scribes", "tanners", "coopers", "shepherds", "glassblowers", "carters", "potters", "salters"]
_BODY = ["Treasury Board", "Exchequer Moot", "Purse Council", "Ledger House"]
_INCOMES = [40, 40, 60, 60, 60, 80, 80, 80, 100, 100, 120, 140, 160, 200, 240, 300, 400]


def _package(rng, row, name, n_districts):
    edges, edge = [], 0
    for _ in range(row["bands"] - 1):
        edge += rng.choice([60, 80, 100, 120])
        edges.append(edge)
    return {"name": name, "allowance": rng.choice([20, 40, 60]) if row["allowance"] else 0,
            "bands": [[e, r] for e, r in zip(edges + [None], sorted(rng.sample([10, 20, 25, 30, 40, 50], row["bands"])))],
            "grant": rng.choice([4, 5, 6, 8, 10]) if row["grant"] else 0,
            "levy": rng.choice([0, 1, 2, 3]) if row["levy"] else 0,
            "adjust": [rng.randrange(n_districts), rng.choice([-15, -10, -5, 5, 10, 15])] if row["adjust"] and rng.random() < 0.7 else None,
            "taper": [rng.choice([100, 120, 160, 200]), rng.choice([4, 5, 10])] if row["taper"] and rng.random() < 0.8 else None,
            "cap": rng.choice([20, 25, 30]) if row["cap"] and rng.random() < 0.7 else None}


def _draw(rng, level):
    row = LEVELS[level]
    n, nd = row["groups"], 2 if row["groups"] < 10 else 5
    data = {"level": level, "polity": words(rng, 1, 3)[0], "body": rng.choice(_BODY), "currency": words(rng, 1)[0].lower() + "s",
            "districts": words(rng, nd), "packages": [_package(rng, row, name, nd) for name in words(rng, row["packages"])],
            "marginal": row["marginal"], "groups": []}
    asked = rng.randrange(nd)
    inside = set(rng.sample(range(n), row["district"]))
    for i, name in enumerate(words(rng, n)):
        members = rng.randint(1, 6)
        data["groups"].append({"name": f"the {name} {rng.choice(_TRADES)}", "households": rng.randint(1, 6), "income": rng.choice(_INCOMES), "members": members,
                               "dependants": rng.randrange(members), "district": asked if i in inside else rng.choice([d for d in range(nd) if d != asked])})
    lowest = {min(range(n), key=lambda i: _s_net(pkg, data["groups"][i], data["groups"][i]["income"])) for pkg in data["packages"]}
    if len(lowest) < row["contest"]:
        return None
    with_dependants = [i for i, g in enumerate(data["groups"]) if g["dependants"]]
    data["ask"] = {"district": asked, "costs": 10 * rng.randint(5, 40), "probe": rng.choice(with_dependants or [0])}
    return data


def _s_net(pkg, g, income):
    taxable, tax, lo = max(0, income - pkg["allowance"]), 0, 0
    for hi, rate in pkg["bands"]:
        top = taxable if hi is None else min(taxable, hi)
        if top > lo:
            tax += (top - lo) * rate // 100
        lo = hi
    due = tax + pkg["levy"] * g["members"]
    if pkg["cap"]:
        due = min(due, income * pkg["cap"] // 100)
    grant = pkg["grant"] * g["dependants"]
    if pkg["taper"]:
        grant = max(0, grant - max(0, income - pkg["taper"][0]) // pkg["taper"][1])
    return income - due + grant + (pkg["adjust"][1] if pkg["adjust"] and pkg["adjust"][0] == g["district"] else 0)


def solve(data):
    groups, ask, worst, balance, gain = data["groups"], data["ask"], [], [], []
    for pkg in data["packages"]:
        net, i = min((_s_net(pkg, g, g["income"]), i) for i, g in enumerate(groups))  # ties go to the group listed first
        worst.append([i, net])
        balance.append(sum(g["households"] * (g["income"] - _s_net(pkg, g, g["income"])) for g in groups if g["district"] == ask["district"]) - ask["costs"])
        probe = groups[ask["probe"]]
        gain.append(_s_net(pkg, probe, probe["income"] + STEP) - _s_net(pkg, probe, probe["income"]))
    floors = [net for _, net in worst]
    return [[worst, floors.index(max(floors))], [balance, gain if data["marginal"] else []]]


def _c_net(pkg, g, income):
    tax = 0  # in hundredths
    for start in range(0, income, STEP):
        over = start - pkg["allowance"]
        if over >= 0:
            for hi, rate in pkg["bands"]:
                if hi is None or over < hi:
                    tax += STEP * rate
                    break
    paid = Fraction(tax, 100) + sum(pkg["levy"] for _ in range(g["members"]))
    if pkg["cap"] and paid > Fraction(pkg["cap"] * income, 100):
        paid = Fraction(pkg["cap"] * income, 100)
    grant = sum(pkg["grant"] for _ in range(g["dependants"]))
    if pkg["taper"]:
        at = pkg["taper"][0]
        while at + pkg["taper"][1] <= income and grant > 0:
            at += pkg["taper"][1]
            grant -= 1
    net = income - paid + grant
    if pkg["adjust"] and pkg["adjust"][0] == g["district"]:
        net += pkg["adjust"][1]
    return int(net) if net.denominator == 1 else float(net)


def check(data):
    groups, ask, worst, balance, gain = data["groups"], data["ask"], [], [], []
    for pkg in data["packages"]:
        low, total = None, 0
        for i, g in enumerate(groups):
            net = _c_net(pkg, g, g["income"])
            if low is None or net < low[1]:
                low = [i, net]
            if g["district"] == ask["district"]:
                total += g["households"] * (g["income"] - net)
        worst.append(low)
        balance.append(total - ask["costs"])
        probe = groups[ask["probe"]]
        gain.append(_c_net(pkg, probe, probe["income"] + STEP) - _c_net(pkg, probe, probe["income"]))
    best = 0
    for i, (_, net) in enumerate(worst):
        if net > worst[best][1]:
            best = i
    return [[worst, best], [balance, gain if data["marginal"] else []]]


def _package_text(data, pkg):
    cur, parts = data["currency"], []
    rates = [f"{r}%" for _, r in pkg["bands"]]
    widths = [hi - lo for (lo, _), (hi, _) in zip([[0, 0]] + pkg["bands"], pkg["bands"][:-1])]
    base = f"income above the first {pkg['allowance']}" if pkg["allowance"] else "income"
    if pkg["allowance"]:
        parts.append(f"The first {pkg['allowance']} of a household's income is untaxed.")
    if len(rates) == 1:
        parts.append(f"All {base} is taxed at {rates[0]}.")
    else:
        steps = [f"the first {widths[0]} is taxed at {rates[0]}"] + [f"the next {w} at {r}" for w, r in zip(widths[1:], rates[1:])]
        parts.append(f"Of the {base}, " + ", ".join(steps) + f", and the rest at {rates[-1]}.")
    if pkg["levy"]:
        parts.append(f"Hearth levy: {pkg['levy']} per household member.")
    if pkg["cap"]:
        parts.append(f"Income tax and hearth levy together are limited to {pkg['cap']}% of the household's income.")
    if pkg["grant"]:
        parts.append(f"Grant: {pkg['grant']} per dependant.")
    if pkg["taper"]:
        parts.append(f"A household's total grant is reduced by 1 for every {pkg['taper'][1]} of its income above {pkg['taper'][0]}, but never below 0.")
    if pkg["adjust"]:
        d, amount = pkg["adjust"]
        parts.append(f"Each household in {data['districts'][d]} " + (f"receives a supplement of {amount}." if amount > 0 else f"pays a surcharge of {-amount}."))
    return f"Package {pkg['name']}. " + " ".join(parts)


def render(data):
    ask = data["ask"]
    lines = [f"The {data['body']} of {data['polity']} is choosing between {len(data['packages'])} tax packages. All amounts are in {data['currency']} per week.", ""]
    lines += [_package_text(data, pkg) for pkg in data["packages"]]
    lines += ["",
              "A household's net income is its income, minus what it pays under the package, plus what it receives under the package. "
              "The worst-off group under a package is the group with the lowest net income per household; if groups are level, it is the one listed first. "
              "If packages are level, the one listed first counts as better.",
              f"The budget balance of the {data['districts'][ask['district']]} district under a package is everything its households pay, minus everything "
              f"they receive, added up over every household in the district, minus the district's fixed costs of {ask['costs']}.",
              "", f"The {len(data['groups'])} household groups (every household in a group is alike):"]
    for i, g in enumerate(data["groups"], 1):
        deps = {0: "none of them a dependant", 1: "1 of them a dependant"}.get(g["dependants"], f"{g['dependants']} of them dependants")
        lines.append(f"G{i}. {g['name']}, {data['districts'][g['district']]}: {g['households']} household{'s' if g['households'] > 1 else ''}; income {g['income']} each; "
                     f"{g['members']} member{'s' if g['members'] > 1 else ''}, {deps}.")
    return "\n".join(lines)


def make(seed, level):
    data, ((worst, best), (balance, gain)), rejected = build("political_economy", seed, level, _draw, solve, check)
    names, ask = [p["name"] for p in data["packages"]], data["ask"]
    a1 = {"worst_off": {n: [f"G{i + 1}", net] for n, (i, net) in zip(names, worst)}, "best_for_worst_off": names[best]}
    q1 = ("Question. (a) Under each package, which group is worst off, and what is its net income per household? "
          "(b) Which package leaves its worst-off group with the highest net income?\n"
          'End with a last line in exactly this form: FINAL: {"worst_off": {"<package>": ["<group label>", <net income>], ...}, "best_for_worst_off": "<package>"}')
    a2 = {"balance": dict(zip(names, balance))}
    q2 = f"Question. (a) Under each package, what is the budget balance of the {data['districts'][ask['district']]} district (negative for a deficit)?"
    form = '{"balance": {"<package>": <amount>, ...}'
    if data["marginal"]:
        a2["gain"] = dict(zip(names, gain))
        q2 += (f" (b) Under each package, by how much would the net income of a household in group G{ask['probe'] + 1} change if its income rose by {STEP} "
               "(negative if it would fall)?")
        form += ', "gain": {"<package>": <amount>, ...}'
    q2 += f"\nEnd with a last line in exactly this form: FINAL: {form}}}"
    return {"text": render(data), "rejected": rejected, "data": data,
            "questions": [{"q": q, "answer": a, "final": json.dumps(plain(a))} for q, a in ((q1, a1), (q2, a2))]}


def score(question, final):
    """Fraction of the sub-answers that are right. The best package counts only with its worst-off group right."""
    o, a, units = obj(final), question["answer"], []
    for key, want in a.items():
        if key == "best_for_worst_off":
            units.append(same(get(o, key), want) and same(get(get(o, "worst_off"), want), a["worst_off"][want], 0.5))
        else:
            units += [same(get(get(o, key), name), v, 0.5) for name, v in want.items()]
    return fraction(units)
