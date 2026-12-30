"""political_economy: apply invented tax and transfer packages to household groups.

Solver: closed-form band arithmetic. Checker: walks each household's income in slices of 20 and each taper step
one at a time, in exact fractions. All amounts are small multiples chosen so every result is a whole number.
From level 8 the question is which package to place each district under. Solver: the districts in two halves, every
assignment of a half listed and the two lists matched. Checker: one pass over the districts, keeping the fewest
households in need for every total balance reached so far.
"""
import bisect
import json
from fractions import Fraction

from civicreason.common import build, fraction, get, listing, obj, plain, same, words

# One row per level; a new level is a new row. size: household groups; `district` is how many of them sit in the
# district whose budget is asked. depth: packages, tax bands, and which rules a package may carry and so interact:
# allowance, grant per dependant, hearth levy per member, a district supplement or surcharge, a grant taper, a cap
# on tax and levy together; `marginal` adds the question of what a household keeps of a rise in income;
# `contest` is the least number of different groups that must come out worst off across the packages (a draw where
# one group is worst off whatever the package is not used at that level).
# Levels 6 and 7 keep 240 groups and add rules that act on the other rules: `fade` (the untaxed amount shrinks as
# income rises), `relief` (no hearth levy for households with enough dependants, unless their income is too high),
# `means` (the district supplement or surcharge depends on income), `credit` (a flat amount for households up to an
# income line, set at one of the two lowest incomes of the pool). `incomes` is a narrower pool; with the credit it makes the worst-off group a contest between
# kinds of household that the rules decide, where at level 5 it is a household of the lowest income; `rise` are the rises in income asked about, in units
# of STEP, wide enough to cross the edges of bands, tapers and reliefs; the district is larger, and there are more
# packages and bands.
# Levels 8 to 10 keep the rules of level 7 and ask which package each of `districts` districts should be placed
# under (5^8, 6^10 and 6^14 assignments): as few households as possible below a line of net income, with the
# balance of all districts together at or above a floor that the choice with the fewest in need does not reach. A
# draw is used only if the obvious method ends short of the best assignment (start from the package with the
# fewest in need in every district, then make the switches that buy balance at the fewest households each).
LEVELS = {
    1: dict(groups=6, district=3, packages=2, bands=1, allowance=False, grant=True, levy=False, adjust=False, taper=False, cap=False, marginal=False, contest=1),
    2: dict(groups=20, district=4, packages=3, bands=2, allowance=True, grant=True, levy=False, adjust=False, taper=False, cap=False, marginal=False, contest=1),
    3: dict(groups=60, district=5, packages=3, bands=3, allowance=True, grant=True, levy=True, adjust=True, taper=False, cap=False, marginal=False, contest=2),
    4: dict(groups=120, district=5, packages=3, bands=3, allowance=True, grant=True, levy=True, adjust=True, taper=True, cap=False, marginal=True, contest=2),
    5: dict(groups=240, district=5, packages=4, bands=3, allowance=True, grant=True, levy=True, adjust=True, taper=True, cap=True, marginal=True, contest=3),
    6: dict(groups=240, district=20, packages=5, bands=3, allowance=True, grant=True, levy=True, adjust=True, taper=True, cap=True, marginal=True, contest=3,
            fade=True, relief=True, means=True, credit=True, incomes=[100, 120, 120, 140, 140, 160, 180, 200], rise=[2, 3, 4]),
    7: dict(groups=240, district=40, packages=6, bands=4, allowance=True, grant=True, levy=True, adjust=True, taper=True, cap=True, marginal=True, contest=4,
            fade=True, relief=True, means=True, credit=True, incomes=[120, 120, 140, 140, 160, 160, 180], rise=[3, 4, 5]),
}
for _level, _districts, _packages in ((8, 8, 5), (9, 10, 6), (10, 14, 6)):
    LEVELS[_level] = dict(LEVELS[7], districts=_districts, packages=_packages)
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
            "cap": rng.choice([20, 25, 30]) if row["cap"] and rng.random() < 0.7 else None,
            "fade": [rng.choice([80, 100, 120, 140]), rng.choice([20, 40])] if row.get("fade") and rng.random() < 0.7 else None,
            "relief": [rng.choice([2, 3]), rng.choice([100, 140, 180])] if row.get("relief") and rng.random() < 0.7 else None,
            "means": rng.choice([120, 140, 160]) if row.get("means") and rng.random() < 0.7 else None,
            "credit": [rng.choice(sorted(set(row["incomes"]))[:2]), rng.choice([15, 20, 25, 30])] if row.get("credit") and rng.random() < 0.7 else None}


def _draw(rng, level):
    row = LEVELS[level]
    n, nd = row["groups"], row.get("districts", 2 if row["groups"] < 10 else 5)
    data = {"level": level, "polity": words(rng, 1, 3)[0], "body": rng.choice(_BODY), "currency": words(rng, 1)[0].lower() + "s",
            "districts": words(rng, nd), "packages": [_package(rng, row, name, nd) for name in words(rng, row["packages"])],
            "marginal": row["marginal"], "groups": []}
    if "districts" in row:
        for name in words(rng, n):
            members = rng.randint(1, 6)
            data["groups"].append({"name": f"the {name} {rng.choice(_TRADES)}", "households": rng.randint(1, 6), "income": rng.choice(row["incomes"]), "members": members,
                                   "dependants": rng.randrange(members), "district": rng.randrange(nd)})
        nets = sorted(_s_net(pkg, g, g["income"]) for pkg in data["packages"] for g in data["groups"])
        data["ask"] = {"line": 5 * (nets[len(nets) // 3] // 5 + 1)}  # about a third of the households are in need under a package taken at random
        need, bal = _s_tables(data)
        easy = sum(max(zip(need[d], bal[d]), key=lambda nb: (-nb[0], nb[1]))[1] for d in range(nd))  # balance with the fewest in need everywhere
        most = sum(map(max, bal))
        data["ask"]["floors"] = [10 * int((easy + share * (most - easy)) // 10) for share in (rng.uniform(0.3, 0.45), rng.uniform(0.5, 0.65))]
        if easy >= data["ask"]["floors"][0] or any(_obvious(need, bal, floor) == _c_assign(data, floor)[0] for floor in data["ask"]["floors"]):
            return None
        return data
    asked = rng.randrange(nd)
    inside = set(rng.sample(range(n), row["district"]))
    for i, name in enumerate(words(rng, n)):
        members = rng.randint(1, 6)
        data["groups"].append({"name": f"the {name} {rng.choice(_TRADES)}", "households": rng.randint(1, 6), "income": rng.choice(row.get("incomes", _INCOMES)), "members": members,
                               "dependants": rng.randrange(members), "district": asked if i in inside else rng.choice([d for d in range(nd) if d != asked])})
    lowest = {min(range(n), key=lambda i: _s_net(pkg, data["groups"][i], data["groups"][i]["income"])) for pkg in data["packages"]}
    if len(lowest) < row["contest"]:
        return None
    with_dependants = [i for i, g in enumerate(data["groups"]) if g["dependants"]]
    data["ask"] = {"district": asked, "costs": 10 * rng.randint(5, 40), "probe": rng.choice(with_dependants or [0])}
    if "rise" in row:
        data["ask"]["rise"] = STEP * rng.choice(row["rise"])
    return data


def _s_net(pkg, g, income):
    allowance = pkg["allowance"]
    if pkg.get("fade"):
        allowance = max(0, allowance - 20 * (max(0, income - pkg["fade"][0]) // pkg["fade"][1]))
    taxable, tax, lo = max(0, income - allowance), 0, 0
    for hi, rate in pkg["bands"]:
        top = taxable if hi is None else min(taxable, hi)
        if top > lo:
            tax += (top - lo) * rate // 100
        lo = hi
    due = tax + pkg["levy"] * g["members"]
    if pkg.get("relief") and g["dependants"] >= pkg["relief"][0] and income <= pkg["relief"][1]:
        due = tax
    if pkg["cap"]:
        due = min(due, income * pkg["cap"] // 100)
    grant = pkg["grant"] * g["dependants"]
    if pkg["taper"]:
        grant = max(0, grant - max(0, income - pkg["taper"][0]) // pkg["taper"][1])
    adjust = pkg["adjust"][1] if pkg["adjust"] and pkg["adjust"][0] == g["district"] else 0
    if adjust and pkg.get("means") and (income > pkg["means"] if adjust > 0 else income < pkg["means"]):
        adjust = 0
    if pkg.get("credit") and income <= pkg["credit"][0]:
        grant += pkg["credit"][1]
    return income - due + grant + adjust


def _s_tables(data):
    """need[d][j]: households of district d with a net income below the line under package j; bal[d][j]: what the
    district's households pay less what they receive under it."""
    need, bal = [[[0] * len(data["packages"]) for _ in data["districts"]] for _ in range(2)]
    for g in data["groups"]:
        for j, pkg in enumerate(data["packages"]):
            net = _s_net(pkg, g, g["income"])
            need[g["district"]][j] += g["households"] * (net < data["ask"]["line"])
            bal[g["district"]][j] += g["households"] * (g["income"] - net)
    return need, bal


def _obvious(need, bal, floor):
    """Where the obvious method ends, as [households in need, balance]: the package with the fewest in need in every
    district, then, while the balance is short of the floor, the one switch that adds the fewest households in need for
    each unit of balance it brings (None when no switch brings any)."""
    pick = [min(range(len(row)), key=lambda j: (row[j], -bal[d][j])) for d, row in enumerate(need)]
    total = lambda table: sum(table[d][j] for d, j in enumerate(pick))
    while total(bal) < floor:
        moves = [((need[d][j] - need[d][pick[d]]) / (bal[d][j] - bal[d][pick[d]]), d, j) for d in range(len(need)) for j in range(len(need[d]))
                 if bal[d][j] > bal[d][pick[d]]]
        if not moves:
            return None
        _, d, j = min(moves)
        pick[d] = j
    return [total(need), total(bal)]


def _s_assign(data, floors):
    """-> for each floor, [[fewest households in need, highest balance given that], one assignment of packages to districts
    reaching it]. The districts are split into two halves and every assignment of each half is listed. Of a half's
    assignments only those are kept that no other beats on both counts; each one kept of the first half is then paired
    with the one of the second half that brings the balance to the floor with the fewest in need."""
    need, bal = _s_tables(data)
    fronts = []
    for ds in (range(len(need) // 2), range(len(need) // 2, len(need))):
        combos, top = [(0, 0, ())], {}
        for d in ds:
            combos = [(n + need[d][j], b + bal[d][j], picks + (j,)) for n, b, picks in combos for j in range(len(need[d]))]
        for n, b, picks in combos:  # the highest balance for every number in need
            if n not in top or b > top[n][0]:
                top[n] = (b, picks)
        front = []  # by rising number in need, kept only where the balance rises too
        for n in sorted(top):
            if not front or top[n][0] > front[-1][1]:
                front.append((n,) + top[n])
        fronts.append(front)
    out = []
    for floor in floors:
        best = None
        for n1, b1, picks1 in fronts[0]:
            i = bisect.bisect_left(fronts[1], floor - b1, key=lambda entry: entry[1])
            if i < len(fronts[1]):
                n2, b2, picks2 = fronts[1][i]
                best = min(best or [[n1 + n2 + 1]], [[n1 + n2, -b1 - b2], list(picks1 + picks2)])
        out.append([[best[0][0], -best[0][1]], best[1]])
    return out


def _c_assign(data, floor):
    """-> [[fewest households in need, highest balance given that], number of assignments reaching it]. One pass over
    the districts: for every total balance that some assignment of the districts so far gives, the fewest households in
    need among those assignments and how many of them there are."""
    reach = {0: [0, 1]}
    for d in range(len(data["districts"])):
        new = {}
        for pkg in data["packages"]:
            need = paid = 0
            for g in data["groups"]:
                if g["district"] == d:
                    net = _c_net(pkg, g, g["income"])
                    paid += g["households"] * (g["income"] - net)
                    if net < data["ask"]["line"]:
                        need += g["households"]
            for b, (n, ways) in reach.items():
                old = new.setdefault(b + paid, [n + need, 0])
                if n + need < old[0]:
                    old[:] = [n + need, 0]
                if n + need == old[0]:
                    old[1] += ways
        reach = new
    n, b = min((n, -b) for b, (n, _) in reach.items() if b >= floor)
    return [[n, -b], reach[-b][1]]


def solve(data):
    if "floors" in data["ask"]:
        return [best for best, _ in _s_assign(data, data["ask"]["floors"])]
    groups, ask, worst, balance, gain = data["groups"], data["ask"], [], [], []
    for pkg in data["packages"]:
        net, i = min((_s_net(pkg, g, g["income"]), i) for i, g in enumerate(groups))  # ties go to the group listed first
        worst.append([i, net])
        balance.append(sum(g["households"] * (g["income"] - _s_net(pkg, g, g["income"])) for g in groups if g["district"] == ask["district"]) - ask["costs"])
        probe = groups[ask["probe"]]
        gain.append(_s_net(pkg, probe, probe["income"] + ask.get("rise", STEP)) - _s_net(pkg, probe, probe["income"]))
    floors = [net for _, net in worst]
    return [[worst, floors.index(max(floors))], [balance, gain if data["marginal"] else []]]


def _c_net(pkg, g, income):
    tax, untaxed = 0, pkg["allowance"]  # tax in hundredths
    if pkg.get("fade"):
        at, width = pkg["fade"]
        while at + width <= income and untaxed > 0:
            at += width
            untaxed -= 20
    for start in range(0, income, STEP):
        over = start - untaxed
        if over >= 0:
            for hi, rate in pkg["bands"]:
                if hi is None or over < hi:
                    tax += STEP * rate
                    break
    paid = Fraction(tax, 100)
    if not pkg.get("relief") or g["dependants"] < pkg["relief"][0] or income > pkg["relief"][1]:
        paid += sum(pkg["levy"] for _ in range(g["members"]))
    if pkg["cap"] and paid > Fraction(pkg["cap"] * income, 100):
        paid = Fraction(pkg["cap"] * income, 100)
    grant = sum(pkg["grant"] for _ in range(g["dependants"]))
    if pkg["taper"]:
        at = pkg["taper"][0]
        while at + pkg["taper"][1] <= income and grant > 0:
            at += pkg["taper"][1]
            grant -= 1
    net = income - paid + grant
    if pkg.get("credit") and not income > pkg["credit"][0]:
        net += pkg["credit"][1]
    if pkg["adjust"] and pkg["adjust"][0] == g["district"]:
        amount, line = pkg["adjust"][1], pkg.get("means")
        if line is None or (amount > 0 and income <= line) or (amount < 0 and income >= line):
            net += amount
    return int(net) if net.denominator == 1 else float(net)


def check(data):
    if "floors" in data["ask"]:
        return [_c_assign(data, floor)[0] for floor in data["ask"]["floors"]]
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
        gain.append(_c_net(pkg, probe, probe["income"] + (ask["rise"] if "rise" in ask else STEP)) - _c_net(pkg, probe, probe["income"]))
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
        if pkg.get("fade"):
            parts.append(f"This untaxed amount shrinks by 20 for every full {pkg['fade'][1]} of the household's income above {pkg['fade'][0]}, but never below 0.")
            base = "income above the untaxed amount that is left"
    if len(rates) == 1:
        parts.append(f"All {base} is taxed at {rates[0]}.")
    else:
        steps = [f"the first {widths[0]} is taxed at {rates[0]}"] + [f"the next {w} at {r}" for w, r in zip(widths[1:], rates[1:])]
        parts.append(f"Of the {base}, " + ", ".join(steps) + f", and the rest at {rates[-1]}.")
    if pkg["levy"]:
        parts.append(f"Hearth levy: {pkg['levy']} per household member.")
        if pkg.get("relief"):
            parts.append(f"A household with {pkg['relief'][0]} or more dependants pays no hearth levy, unless its income is above {pkg['relief'][1]}.")
    if pkg["cap"]:
        parts.append(f"Income tax and hearth levy together are limited to {pkg['cap']}% of the household's income.")
    if pkg["grant"]:
        parts.append(f"Grant: {pkg['grant']} per dependant.")
    if pkg["taper"]:
        parts.append(f"A household's total grant is reduced by 1 for every {pkg['taper'][1]} of its income above {pkg['taper'][0]}, but never below 0.")
    if pkg.get("credit"):
        parts.append(f"A household with an income of at most {pkg['credit'][0]} is paid {pkg['credit'][1]} on top, whatever tax it owes.")
    if pkg["adjust"]:
        d, amount = pkg["adjust"]
        who = f" with an income of at {'most' if amount > 0 else 'least'} {pkg['means']}" if pkg.get("means") else ""
        parts.append(f"Each household in {data['districts'][d]}{who} " + (f"receives a supplement of {amount}." if amount > 0 else f"pays a surcharge of {-amount}."))
    return f"Package {pkg['name']}. " + " ".join(parts)


def render(data):
    ask = data["ask"]
    lines = [f"The {data['body']} of {data['polity']} is choosing between {len(data['packages'])} tax packages. All amounts are in {data['currency']} per week.", ""]
    if "floors" in ask:
        lines[0] = (f"The {data['body']} of {data['polity']} has drawn up {len(data['packages'])} tax packages and will place each of its {len(data['districts'])} districts "
                    f"({listing(data['districts'])}) under one of them. All amounts are in {data['currency']} per week.")
    lines += [_package_text(data, pkg) for pkg in data["packages"]]
    if "floors" in ask:
        lines += ["",
                  "A household's net income is its income, minus what it pays under the package of its district, plus what it receives under that package. "
                  f"A household is in need when its net income is below {ask['line']}.",
                  "The balance of a district is everything its households pay, minus everything they receive, added up over every household in the district. "
                  "The balance of the realm is the sum of the balances of its districts."]
    else:
        lines += ["",
              "A household's net income is its income, minus what it pays under the package, plus what it receives under the package. "
              "The worst-off group under a package is the group with the lowest net income per household; if groups are level, it is the one listed first. "
              "If packages are level, the one listed first counts as better.",
              f"The budget balance of the {data['districts'][ask['district']]} district under a package is everything its households pay, minus everything "
              f"they receive, added up over every household in the district, minus the district's fixed costs of {ask['costs']}."]
    lines += ["", f"The {len(data['groups'])} household groups (every household in a group is alike):"]
    for i, g in enumerate(data["groups"], 1):
        deps = {0: "none of them a dependant", 1: "1 of them a dependant"}.get(g["dependants"], f"{g['dependants']} of them dependants")
        lines.append(f"G{i}. {g['name']}, {data['districts'][g['district']]}: {g['households']} household{'s' if g['households'] > 1 else ''}; income {g['income']} each; "
                     f"{g['members']} member{'s' if g['members'] > 1 else ''}, {deps}.")
    return "\n".join(lines)


def make(seed, level):
    data, answer, rejected = build("political_economy", seed, level, _draw, solve, check)
    names, ask = [p["name"] for p in data["packages"]], data["ask"]
    if "floors" in ask:
        need, bal = _s_tables(data)
        questions = []
        for floor, (best, pick) in zip(ask["floors"], _s_assign(data, ask["floors"])):
            q = ("Question. Which package should each district be placed under so that as few households as possible are in need, "
                 f"if the balance of the realm must be at least {floor}? Of two assignments with equally few households in need, the one with the higher balance "
                  "of the realm is better; if several are level on both counts, any one of them is a full answer.\n"
                  'End with a last line in exactly this form: FINAL: {"<district>": "<package>", ...}')
            questions.append({"q": q, "answer": {"best": best, "floor": floor, "need": need, "bal": bal, "districts": data["districts"], "packages": names},
                              "final": json.dumps({d: names[j] for d, j in zip(data["districts"], pick)})})
        return {"text": render(data), "rejected": rejected, "data": data, "questions": questions}
    (worst, best), (balance, gain) = answer
    a1 = {"worst_off": {n: [f"G{i + 1}", net] for n, (i, net) in zip(names, worst)}, "best_for_worst_off": names[best]}
    q1 = ("Question. (a) Under each package, which group is worst off, and what is its net income per household? "
          "(b) Which package leaves its worst-off group with the highest net income?\n"
          'End with a last line in exactly this form: FINAL: {"worst_off": {"<package>": ["<group label>", <net income>], ...}, "best_for_worst_off": "<package>"}')
    a2 = {"balance": dict(zip(names, balance))}
    q2 = f"Question. (a) Under each package, what is the budget balance of the {data['districts'][ask['district']]} district (negative for a deficit)?"
    form = '{"balance": {"<package>": <amount>, ...}'
    if data["marginal"]:
        a2["gain"] = dict(zip(names, gain))
        q2 += (f" (b) Under each package, by how much would the net income of a household in group G{ask['probe'] + 1} change if its income rose by {ask.get('rise', STEP)} "
               "(negative if it would fall)?")
        form += ', "gain": {"<package>": <amount>, ...}'
    q2 += f"\nEnd with a last line in exactly this form: FINAL: {form}}}"
    return {"text": render(data), "rejected": rejected, "data": data,
            "questions": [{"q": q, "answer": a, "final": json.dumps(plain(a))} for q, a in ((q1, a1), (q2, a2))]}


def score(question, final):
    """Fraction of the sub-answers that are right. The best package counts only with its worst-off group right.
    From level 8: 1 for any assignment that is as good as the best one, 0 for any other."""
    o, a, units = obj(final), question["answer"], []
    if "floor" in a:
        pick = [[j for j, name in enumerate(a["packages"]) if same(get(o, d), name)] for d in a["districts"]]
        if not all(pick) or not isinstance(o, dict) or len(o) != len(pick):
            return 0.0
        return float([sum(table[d][js[0]] for d, js in enumerate(pick)) for table in (a["need"], a["bal"])] == a["best"])
    for key, want in a.items():
        if key == "best_for_worst_off":
            units.append(same(get(o, key), want) and same(get(get(o, "worst_off"), want), a["worst_off"][want], 0.5))
        else:
            units += [same(get(get(o, key), name), v, 0.5) for name, v in want.items()]
    return fraction(units)
