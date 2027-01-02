"""statute: apply an invented licensing act (definitions, fee clauses, exemptions, surcharges, precedence) to cases.

Solver: reasons over the 192 combinations of defined properties and uses the drafter's hidden ranking of the
fee clauses. Checker: enumerates every concrete holder (each size and each number of years) and uses only the
precedence pairs printed in the act.
From level 8 the question is which holder the act charges most. Solver: fixes one fact of a holder at a time, guided
by the clauses the charge still depends on, and drops a branch once what it can still reach is no more than the
best found. Checker: goes through the outcomes from the highest amount down (the clause that sets the fee, halved or
not, the surcharges added) and asks of each whether any holder at all has it, by set operations on the clauses' tests.
"""
import itertools
import json

from civicreason.common import build, fraction, get, listing, obj, people, plain, same, words

# One row per level; a new level is a new row. size: fee clauses and cases. depth: tests joined in one clause,
# surcharge clauses, halving clauses, an exemption, defined terms built from other terms, a cap on surcharges.
# whole: the item counts only when every sub-answer is right (level 1, where a case's fee is one of six printed amounts).
# Levels 6 and 7 add chains: `nest` (a defined term is built from an earlier defined term), `subject` (share of
# clauses that give way to an earlier clause wherever that one applies, which may itself give way, so a repeal can
# bring other clauses back), `edge` (share of cases set on a threshold of size or of years, or one short of it).
# `top` bounds the fee amounts; more fee clauses need more of them.
# Levels 8 to 10 ask which holder the act charges most. `facts`: further particulars the register records of a
# holder, so there are 12 * 2^15, 12 * 2^22 and 12 * 2^30 different holders; `caps`: the possible caps on surcharges;
# `least`: the fewest tests in a clause. No clause gives way to another there and every pair of fee clauses is in the
# Precedence list. A draw is used only if the highest fee is below the highest fee amount in the act plus the cap,
# and the obvious method ends short of it (for every trade and district, start from the holder of whom nothing
# listed is true and change one fact at a time while the fee rises).
LEVELS = {
    1: dict(fees=5, tests=1, adds=0, halves=0, exempt=False, terms=0, cap=False, cases=4, whole=True),
    2: dict(fees=7, tests=2, adds=1, halves=0, exempt=False, terms=0, cap=False, cases=6),
    3: dict(fees=9, tests=2, adds=2, halves=0, exempt=True, terms=1, cap=False, cases=8),
    4: dict(fees=12, tests=3, adds=3, halves=1, exempt=True, terms=1, cap=True, cases=10),
    5: dict(fees=16, tests=3, adds=4, halves=2, exempt=True, terms=2, cap=True, cases=12),
    6: dict(fees=20, tests=4, adds=5, halves=2, exempt=True, terms=3, cap=True, cases=14, top=640, nest=True, subject=0.35, edge=0.5),
    7: dict(fees=26, tests=4, adds=7, halves=3, exempt=True, terms=4, cap=True, cases=16, top=740, nest=True, subject=0.5, edge=0.7),
    8: dict(fees=26, tests=4, adds=10, halves=4, exempt=True, terms=4, cap=True, top=740, nest=True, facts=11, caps=[120, 150, 180], least=2),
    9: dict(fees=30, tests=5, adds=10, halves=5, exempt=True, terms=4, cap=True, top=820, nest=True, facts=18, caps=[120, 150, 180], least=2),
    10: dict(fees=34, tests=5, adds=10, halves=5, exempt=True, terms=4, cap=True, top=900, nest=True, facts=26, caps=[120, 150, 180], least=3),
}
KINDS, DISTRICTS, SIZES, YEARS = 4, 3, range(1, 11), range(0, 8)
_STATES = list(itertools.product(range(KINDS), range(DISTRICTS), *[(False, True)] * 4))  # kind, district, large, est, seal, night
_ACT = ["Licensing", "Registration", "Mooring", "Stallage", "Carriage"]
_UNIT = ["berths", "looms", "stalls", "carts", "hearths"]
_SEAL = [("holds a guild seal", "holds no guild seal", "holding a guild seal", "holding no guild seal"),
         ("is bonded", "is not bonded", "bonded", "not bonded"),
         ("keeps a public ledger", "keeps no public ledger", "keeping a public ledger", "keeping no public ledger")]
_NIGHT = [("trades at night", "does not trade at night", "trading at night", "not trading at night"),
          ("employs apprentices", "employs no apprentices", "employing apprentices", "employing no apprentices"),
          ("sells beyond the walls", "does not sell beyond the walls", "selling beyond the walls", "not selling beyond the walls")]
_MORE = [("holds the {} warrant", "does not hold the {} warrant"), ("is entered on the {} roll", "is not entered on the {} roll"),
         ("pays the {} tithe", "does not pay the {} tithe"), ("is bound by the {} covenant", "is not bound by the {} covenant")]
_TERMS = ["protected", "exposed", "favoured", "marginal"]
_ORDER = ["kind", "district", "large", "est", "seal", "night", "term"]


def _s_term(terms, i, base):
    """Is term i met? An atom names a base property or, by its index, an earlier term."""
    return all((base[a] if isinstance(a, str) else _s_term(terms, a, base)) == v for a, v in terms[i]["atoms"])


def _s_holds(tests, state, terms):
    kind, district, *flags = state
    base = dict(zip(("large", "est", "seal", "night"), flags))
    for t in tests:
        if t[0] == "kind":
            ok = kind in t[1]
        elif t[0] == "district":
            ok = district in t[1]
        elif t[0] == "term":
            ok = _s_term(terms, t[1], base) == t[2]
        else:
            ok = base[t[0]] == t[1]
        if not ok:
            return False
    return True


def _state(data, e):
    return (e["kind"], e["district"], e["size"] >= data["large"], e["years"] >= data["est"], e["seal"], e["night"])


def _fee_clauses(data):
    return [c for c in data["clauses"] if c["type"] == "fee"]


def _s_on(data, st, dropped=None, bars=True):
    """Numbers of the clauses that apply in a state: the tests hold and the clause it gives way to, if any, does not apply."""
    by_n, on = {c["n"]: c for c in data["clauses"]}, {}

    def applies(n):
        if n not in on:
            c = by_n[n]
            on[n] = n != dropped and _s_holds(c["tests"], st, data["terms"]) and not (bars and "bar" in c and applies(c["bar"]))
        return on[n]

    return {n for n in by_n if applies(n)}


def _s_open(data, bars=True):
    """Pairs of fee clauses that can apply together, as [lower number, higher number]; with bars=False, the pairs
    that could if no clause gave way to another."""
    ons = [_s_on(data, st, bars=bars) for st in _STATES]
    return [[a["n"], b["n"]] for a, b in itertools.combinations(_fee_clauses(data), 2) if any(a["n"] in on and b["n"] in on for on in ons)]


def _s_winner(data, conflict, e, dropped=None):
    """The fee clause number that sets the fee (0 for the standard fee), or None when the act does not settle it."""
    on = _s_on(data, _state(data, e), dropped)
    top = next((n for n in data["rank"] if n in on), 0)
    return None if top in conflict and set(conflict) <= on else top


def _s_fee(data, conflict, e, dropped=None):
    top = _s_winner(data, conflict, e, dropped)
    if top is None:
        return None
    by_n, applying = {c["n"]: c for c in data["clauses"]}, _s_on(data, _state(data, e), dropped)
    fee = by_n[top]["value"] if top else data["standard"]
    if top and fee == 0:
        return 0
    on = [c for c in data["clauses"] if c["type"] != "fee" and c["n"] in applying]
    if any(c["type"] == "halve" for c in on):
        fee //= 2
    extra = sum(c["value"] for c in on if c["type"] == "add")
    return fee + (min(extra, data["cap"]) if data["cap"] else extra)


def _tests(rng, k, n_terms, terms, more=()):
    while True:
        tests = []
        for attr in rng.sample(_ORDER[:6] + list(more) + [("term", i) for i in range(n_terms)], k):
            if attr == "kind":
                tests.append(["kind", sorted(rng.sample(range(KINDS), rng.randint(1, 2)))])
            elif attr == "district":
                tests.append(["district", sorted(rng.sample(range(DISTRICTS), rng.randint(1, 2)))])
            elif isinstance(attr, tuple):
                tests.append(["term", attr[1], rng.random() < 0.6])
            else:
                tests.append([attr, rng.random() < 0.5])
        tests.sort(key=lambda t: _ORDER.index(t[0]) if t[0] in _ORDER else 5.5)
        if any(_s_holds([t for t in tests if t[0] not in more], st, terms) for st in _STATES):
            return tests


def _s_known(data, t, h):
    """Does a test hold for a holder of whom only the facts in h are fixed? True, False, or None while that is open."""
    if t[0] == "term":
        parts = [_s_known(data, [a, v] if isinstance(a, str) else ["term", a, v], h) for a, v in data["terms"][t[1]]["atoms"]]
        return None if False not in parts and None in parts else (False not in parts) == t[2]
    if t[0] not in h:
        return None
    return h[t[0]] in t[1] if t[0] in ("kind", "district") else h[t[0]] == t[1]


def _s_fact(data, tests, h):
    """-> [a fact not fixed in h that one of the tests still depends on, its values with what the test asks for first]."""
    for t in tests:
        if t[0] == "term":
            if _s_known(data, t, h) is None:
                return _s_fact(data, [[a, v] if isinstance(a, str) else ["term", a, v] for a, v in data["terms"][t[1]]["atoms"]], h)
        elif t[0] not in h:
            return [t[0], t[1] + [v for v in range(KINDS if t[0] == "kind" else DISTRICTS) if v not in t[1]] if t[0] in ("kind", "district") else [t[1], not t[1]]]


def _s_bound(data, h):
    """-> [the most a holder with the facts in h can be charged, a clause that the charge still depends on and whose
    applying those facts leave open]; the clause is None when there is none, and the first value is then the charge."""
    by_n = {c["n"]: c for c in data["clauses"]}
    state = {n: False not in parts and (None if None in parts else True) for n, c in by_n.items() for parts in [[_s_known(data, t, h) for t in c["tests"]]]}
    could = []  # the fee clauses that can still set the fee, in order of precedence, then the standard fee if none of them is sure to apply
    for n in data["rank"]:
        if state[n] is not False:
            could.append(by_n[n])
        if state[n]:
            break
    else:
        could.append({"n": 1, "value": data["standard"]})
    if len(could) == 1 and could[0]["n"] != 1 and could[0]["value"] == 0:
        return [0, None]
    side = [c for c in data["clauses"] if c["type"] != "fee" and state[c["n"]] is not False]
    fee = max(c["value"] for c in could)
    if any(c["type"] == "halve" and state[c["n"]] for c in side):
        fee //= 2
    extra = sum(c["value"] for c in side if c["type"] == "add")
    still = sorted((c for c in could if state.get(c["n"], True) is None), key=lambda c: -c["value"]) + [c for c in side if state[c["n"]] is None]
    return [fee + min(extra, data["cap"]), still[0] if still else None]


def _s_most(data, fixed):
    """-> [the highest fee of any holder with the fixed facts, one such holder]."""
    best = [-1, None]

    def go(h):
        bound, clause = _s_bound(data, h)
        if bound <= best[0]:
            return
        if clause is None:
            best[:] = [bound, {"kind": 0, "district": 0, **{name: False for name in data["facts"]}, **h}]
            return
        name, values = _s_fact(data, clause["tests"], h)
        for v in values:
            go({**h, name: v})

    go(dict(fixed))
    return best


def _climb(data, fixed):
    """The highest fee the obvious method reaches: for every trade and district, start from the holder of whom nothing
    listed is true and change one fact at a time, each time the change that raises the fee most, until none raises it."""
    best = -1
    for kind, district in itertools.product(range(KINDS), range(DISTRICTS)):
        h = {**{name: False for name in data["facts"]}, "kind": kind, "district": district, **fixed}
        while True:
            steps = [{**h, k: v} for k in h if k not in fixed
                     for v in (range(KINDS) if k == "kind" else range(DISTRICTS) if k == "district" else [not h[k]]) if v != h[k]]
            step = max(steps, key=lambda step: _s_bound(data, step)[0])
            if _s_bound(data, step)[0] <= _s_bound(data, h)[0]:
                break
            h = step
        best = max(best, _s_bound(data, h)[0])
    return best


def _draw(rng, level):
    row = LEVELS[level]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "act": f"{words(rng, 1)[0]} {rng.choice(_ACT)} Act", "currency": words(rng, 1)[0].lower() + "s",
            "kinds": [w.lower() for w in words(rng, KINDS)], "unit": rng.choice(_UNIT), "districts": words(rng, DISTRICTS),
            "seal": rng.choice(_SEAL), "night": rng.choice(_NIGHT), "large": rng.randint(4, 8), "est": rng.randint(2, 6), "terms": [],
            "cap": rng.choice(row.get("caps", [30, 40, 50])) if row["cap"] else None}
    more = [f"x{i}" for i in range(row.get("facts", 0))]
    for i, (name, word) in enumerate(zip(more, words(rng, len(more)) if more else [])):
        data[name] = [form.format(word) for form in _MORE[i % len(_MORE)]]
    for name in rng.sample(_TERMS, row["terms"]):
        data["terms"].append({"name": name, "atoms": [[a, rng.random() < 0.6] for a in rng.sample(["large", "est", "seal", "night"], 2)]})
        i, bases = len(data["terms"]) - 1, [dict(zip(("large", "est", "seal", "night"), flags)) for flags in itertools.product((False, True), repeat=4)]
        while row.get("nest") and i:  # one atom is an earlier term; drawn again until the term is met by some holders, not by all, and is no copy of an earlier term
            data["terms"][i]["atoms"] = [[rng.randrange(i), rng.random() < 0.6], [rng.choice(["large", "est", "seal", "night"]), rng.random() < 0.6]]
            met = [[_s_term(data["terms"], j, base) for base in bases] for j in range(i + 1)]
            if len(set(met[i])) == 2 and met[i] not in met[:i]:
                break
    amounts = rng.sample(range(40, row.get("top", 420), 20), row["fees"] + 1)
    data["standard"] = amounts.pop()
    if row["exempt"]:
        amounts[0] = 0
    types = ["fee"] * row["fees"] + ["add"] * row["adds"] + ["halve"] * row["halves"]
    rng.shuffle(types)
    data["clauses"], seen = [], []
    for n, kind in enumerate(types, 2):
        tests = _tests(rng, rng.randint(row.get("least", 1), row["tests"]), row["terms"], data["terms"], more)
        while kind == "fee" and tests in seen:
            tests = _tests(rng, rng.randint(row.get("least", 1), row["tests"]), row["terms"], data["terms"], more)
        seen.append(tests)
        value = amounts.pop() if kind == "fee" else rng.choice([10, 20, 30, 40]) if kind == "add" else None
        data["clauses"].append({"n": n, "type": kind, "tests": tests, "value": value})
        if row.get("subject") and rng.random() < row["subject"]:  # gives way to an earlier clause that some holder meets together with it
            meet = [c["n"] for c in data["clauses"][:-1] if any(_s_holds(tests + c["tests"], st, data["terms"]) for st in _STATES)]
            if meet:
                data["clauses"][-1]["bar"] = rng.choice(meet)
    data["rank"] = rng.sample([c["n"] for c in _fee_clauses(data)], row["fees"])  # the drafter's ranking, highest first; not printed
    if more:
        data["prevails"] = sorted(list(p) for p in itertools.combinations(data["rank"], 2))
        data["facts"] = ["large", "est", "seal", "night"] + more
        most, holder = _s_most(data, {})
        true = [name for name in data["facts"] if holder[name]]
        if not true or most == max([data["standard"]] + [c["value"] for c in _fee_clauses(data)]) + data["cap"]:
            return None
        data["without"] = rng.choice(true)  # the second question leaves out the holders of whom this is true
        if any(_climb(data, fixed) == _s_most(data, fixed)[0] for fixed in ({}, {data["without"]: False})):
            return None
        return data
    together = _s_open(data)
    if not together:
        return None
    conflict = rng.choice(together)
    # printed for every pair that could apply together if no clause gave way, so a repeal leaves no new pair unsettled
    data["prevails"] = sorted(sorted(p, key=data["rank"].index) for p in (_s_open(data, bars=False) if row.get("subject") else together) if p != conflict)
    data["cases"], winners, tries = [], set(), 0
    names = people(rng, row["cases"])
    while len(data["cases"]) < row["cases"]:
        target = rng.choice(_fee_clauses(data)) if rng.random() < 0.75 else None
        for _ in range(60):
            e = {"kind": rng.randrange(KINDS), "district": rng.randrange(DISTRICTS), "size": rng.choice(SIZES), "years": rng.choice(YEARS),
                 "seal": rng.random() < 0.5, "night": rng.random() < 0.5}
            for key, line in (("size", "large"), ("years", "est")) if row.get("edge") else ():
                if rng.random() < row["edge"]:
                    e[key] = data[line] - rng.randrange(2)
            if not target or _s_holds(target["tests"], _state(data, e), data["terms"]):
                break
        top = _s_winner(data, conflict, e)
        tries += 1
        if top is None:
            if tries > 200:
                return None
            continue
        winners.add(top)
        data["cases"].append({"name": names[len(data["cases"])], **e})
    if not winners - {0}:
        return None
    barring = {c.get("bar") for c in data["clauses"]}  # where clauses give way, the repeal is of one that others give way to, if any sets a fee here
    data["repeal"] = rng.choice(sorted(winners & barring or winners - {0}))
    return data


def solve(data):
    if "facts" in data:
        return [_s_most(data, fixed)[0] for fixed in ({}, {data["without"]: False})]
    stated = {frozenset(p) for p in data["prevails"]}
    unsettled = [p for p in _s_open(data) if frozenset(p) not in stated]
    if len(unsettled) != 1:
        return None
    fees = [_s_fee(data, unsettled[0], e) for e in data["cases"]]
    without = [_s_fee(data, unsettled[0], e, data["repeal"]) for e in data["cases"]]
    return None if None in fees + without else [fees, [unsettled[0], sum(without)]]


def _c_holds(tests, e, data):
    def atom(name):
        if isinstance(name, int):  # an earlier defined term
            for part, want in data["terms"][name]["atoms"]:
                if atom(part) != want:
                    return False
            return True
        return e["size"] >= data["large"] if name == "large" else e["years"] >= data["est"] if name == "est" else e[name]

    for t in tests:
        if t[0] in ("kind", "district"):
            if e[t[0]] not in t[1]:
                return False
        elif t[0] == "term":
            meets = True
            for name, want in data["terms"][t[1]]["atoms"]:
                if atom(name) != want:
                    meets = False
            if meets != t[2]:
                return False
        elif atom(t[0]) != t[1]:
            return False
    return True


def _c_on(data, e, dropped=None):
    """The clauses that apply to a holder, in the order of the act: a clause can only give way to an earlier one."""
    on = []
    for c in data["clauses"]:
        if c["n"] != dropped and _c_holds(c["tests"], e, data) and c.get("bar") not in [o["n"] for o in on]:
            on.append(c)
    return on


def _c_fee(data, e, dropped=None):
    on = _c_on(data, e, dropped)
    setting = [c for c in on if c["type"] == "fee"]
    fee = data["standard"]
    if setting:
        prevailing = [c for c in setting if all([c["n"], o["n"]] in data["prevails"] for o in setting if o is not c)]
        if len(prevailing) != 1:
            return None
        fee = prevailing[0]["value"]
        if fee == 0:
            return 0
    for c in on:
        if c["type"] == "halve":
            fee = fee / 2
            break
    extra = 0
    for c in on:
        if c["type"] == "add":
            extra += c["value"]
    if data["cap"] and extra > data["cap"]:
        extra = data["cap"]
    total = fee + extra
    return int(total) if total == int(total) else total


def _c_meet(a, b):
    """What two sets of holders share. A set is given as the values it allows for some facts; None if they share nothing."""
    out = dict(a)
    for k, allowed in b.items():
        out[k] = out.get(k, allowed) & allowed
        if not out[k]:
            return None
    return out


def _c_term(data, i, want):
    """The holders that meet term i (or, with want False, that do not), as a list of sets of holders."""
    def atom(a, v):
        return _c_term(data, a, v) if isinstance(a, int) else [{a: {v}}]

    if not want:
        return [alt for a, v in data["terms"][i]["atoms"] for alt in atom(a, not v)]
    alts = [{}]
    for a, v in data["terms"][i]["atoms"]:
        alts = [m for x in alts for y in atom(a, v) for m in [_c_meet(x, y)] if m is not None]
    return alts


def _c_room(inside, barred, values):
    """Is there a holder in the set `inside` that is in none of the barred sets? Such a holder must differ from the
    first barred set that `inside` touches in at least one fact."""
    for b in barred:
        if _c_meet(inside, b) is not None:
            return any(_c_room({**inside, k: inside.get(k, values[k]) - allowed}, barred, values)
                       for k, allowed in b.items() if inside.get(k, values[k]) - allowed)
    return True


def _c_most(data, fixed):
    """The highest fee of any holder with the fixed facts: the outcomes from the highest amount down, until one that some holder has."""
    values = {"kind": set(range(KINDS)), "district": set(range(DISTRICTS)), **{name: {False, True} for name in data["facts"]}}
    sets = {}
    for c in data["clauses"]:  # the holders a clause applies to
        sets[c["n"]] = [{}]
        for t in c["tests"]:
            alts = _c_term(data, t[1], t[2]) if t[0] == "term" else [{t[0]: set(t[1]) if t[0] in ("kind", "district") else {t[1]}}]
            sets[c["n"]] = [m for x in sets[c["n"]] for y in alts for m in [_c_meet(x, y)] if m is not None]
    fees, adds, halves = [[c for c in data["clauses"] if c["type"] == kind] for kind in ("fee", "add", "halve")]
    outcomes = []
    for setting in fees + [None]:
        if setting and setting["value"] == 0:
            continue
        above = [c for c in fees if setting is None or [c["n"], setting["n"]] in data["prevails"]]
        for halving in [None] + halves:
            fee = setting["value"] if setting else data["standard"]
            for k in range(len(adds) + 1):
                for added in itertools.combinations(adds, k):
                    amount = (fee / 2 if halving else fee) + min(sum(c["value"] for c in added), data["cap"])
                    outcomes.append([amount, len(outcomes), [c for c in (setting, halving) if c] + list(added), above + ([] if halving else halves)])
    for amount, _, on, off in sorted(outcomes, key=lambda o: (-o[0], o[1])):
        inside = [{k: {v} for k, v in fixed.items()}]
        for c in on:
            inside = [m for x in inside for y in sets[c["n"]] for m in [_c_meet(x, y)] if m is not None]
        barred = [b for c in off for b in sets[c["n"]]]
        if any(_c_room(x, barred, values) for x in inside):
            return int(amount) if amount == int(amount) else amount
    return 0


def check(data):
    if "facts" in data:
        return [_c_most(data, fixed) for fixed in ({}, {data["without"]: False})]
    fees, together = _fee_clauses(data), set()
    for kind, district, size, years, seal, night in itertools.product(range(KINDS), range(DISTRICTS), SIZES, YEARS, (False, True), (False, True)):
        e = {"kind": kind, "district": district, "size": size, "years": years, "seal": seal, "night": night}
        together.update(itertools.combinations([c["n"] for c in _c_on(data, e) if c in fees], 2))
    unsettled = [list(p) for p in sorted(together) if list(p) not in data["prevails"] and list(p)[::-1] not in data["prevails"]]
    if len(unsettled) != 1:
        return None
    now = [_c_fee(data, e) for e in data["cases"]]
    without = [_c_fee(data, e, data["repeal"]) for e in data["cases"]]
    return None if None in now + without else [now, [unsettled[0], sum(without)]]


def _where(data, tests):
    parts = []
    for t in tests:
        if t[0] == "kind":
            parts.append("operates " + "either " * (len(t[1]) > 1) + listing([f"a {data['kinds'][k]}" for k in t[1]], "or"))
        elif t[0] == "district":
            parts.append("is registered in " + "either " * (len(t[1]) > 1) + listing([data["districts"][d] for d in t[1]], "or"))
        elif t[0] == "term":
            parts.append(("is " if t[2] else "is not ") + data["terms"][t[1]]["name"])
        elif t[0] not in ("large", "est"):
            parts.append(data[t[0]][0 if t[1] else 1])
        else:
            parts.append(("is " if t[1] else "is not ") + {"large": "large", "est": "established"}[t[0]])
    return "Where the holder " + (", and also ".join(parts) if any(" either " in x for x in parts) else listing(parts))


def _adjective(data, name, want):
    if isinstance(name, int):
        return ("" if want else "not ") + data["terms"][name]["name"]
    return data[name][2 if want else 3] if name in ("seal", "night") else ("" if want else "not ") + {"large": "large", "est": "established"}[name]


def render(data):
    cur = data["currency"]
    defs = [f"A holder is anyone who operates {listing([f'a {k}' for k in data['kinds']], 'or')}.",
            f"\"Large\" means of {data['large']} {data['unit']} or more.", f"\"Established\" means registered for {data['est']} years or more."]
    defs += [f"\"{t['name'].capitalize()}\" means {listing(_adjective(data, a, v) for a, v in sorted(t['atoms'], key=lambda x: not x[1]))}." for t in data["terms"]]
    lines = [f"The {data['act']} of {data['polity']}. All fees are yearly, in {cur}.", "", "Definitions. " + " ".join(defs), "",
             f"§1. The standard fee is {data['standard']}. It applies only where no other fee clause applies."]
    for c in data["clauses"]:
        where = _where(data, c["tests"])
        if c["type"] == "add":
            lines.append(f"§{c['n']}. {where}, a surcharge of {c['value']} is added.")
        elif c["type"] == "halve":
            lines.append(f"§{c['n']}. {where}, the fee is halved.")
        elif c["value"] == 0:
            lines.append(f"§{c['n']}. {where}, the holder is exempt: the fee is 0 and nothing is added to it.")
        else:
            lines.append(f"§{c['n']}. {where}, the fee is {c['value']}.")
        if "bar" in c:
            lines[-1] += f" This section does not apply to a holder to whom §{c['bar']} applies."
    general = ("General rules. A fee clause is a clause that sets the fee or grants an exemption. Where two or more fee clauses apply to the same holder, "
               "the fee is set by the one that prevails over each of the others under the Precedence list.")
    if any(c["type"] == "halve" for c in data["clauses"]):
        general += " Halving applies to the fee so set (or to the standard fee), once only however many halving clauses apply, and before any surcharge."
    if any(c["type"] == "add" for c in data["clauses"]):
        general += " Every surcharge that applies is added" + (f", but the surcharges on one fee never total more than {data['cap']}." if data["cap"] else ".")
    if any("bar" in c for c in data["clauses"]):
        general += (" A section that does not apply to holders to whom another section applies gives way only where that other section does apply, "
                    "which it does not where it gives way itself. A section that loses under the Precedence list still applies for this purpose.")
    if any(c["type"] == "add" for c in data["clauses"]) and any(c["type"] not in ("add", "halve") and c["value"] == 0 for c in data["clauses"]):
        general += " An exemption that does not prevail has no effect, and surcharges are then added as usual."
    lines += ["", general, ""]
    by_winner = {}
    for hi, lo in data["prevails"]:
        by_winner.setdefault(hi, []).append(lo)
    lines.append("Precedence. " + " ".join(f"§{hi} prevails over {listing(f'§{lo}' for lo in sorted(los))}." for hi, los in sorted(by_winner.items())))
    if "facts" in data:
        lines += ["", "Particulars. The register records of every holder what it operates, the district it is registered in, and which of these are true of it:"]
        lines += [f"{i}. The holder {'is large' if name == 'large' else 'is established' if name == 'est' else data[name][0]}." for i, name in enumerate(data["facts"], 1)]
        return "\n".join(lines)
    lines += ["", "Cases:"]
    for i, e in enumerate(data["cases"], 1):
        lines.append(f"Case {i}. {e['name']} operates a {data['kinds'][e['kind']]} of {e['size']} {data['unit'][:-1] if e['size'] == 1 else data['unit']} and has been registered in {data['districts'][e['district']]} "
                     f"for {e['years']} year{'' if e['years'] == 1 else 's'}; {data['seal'][0 if e['seal'] else 1]}; {data['night'][0 if e['night'] else 1]}.")
    return "\n".join(lines)


def make(seed, level):
    data, answer, rejected = build("statute", seed, level, _draw, solve, check)
    if "facts" in data:
        questions = []
        for most, fixed in zip(answer, ({}, {data["without"]: False})):
            q = ("Question. Which holder does the Act charge the highest yearly fee? " if not fixed else
                 f"Question. Which holder does the Act charge the highest yearly fee among the holders of whom particular {data['facts'].index(data['without']) + 1} is not true? ")
            q += ("If several holders are charged equally much, any one of them is a full answer. Say what the holder operates, where it is registered, and "
                  "which of the numbered particulars are true of it; every particular you do not list counts as not true.\n"
                  'End with a last line in exactly this form: FINAL: {"operates": "<kind>", "district": "<district>", "true": [<number of a particular>, ...]}')
            h = _s_most(data, fixed)[1]
            final = {"operates": data["kinds"][h["kind"]], "district": data["districts"][h["district"]], "true": [i for i, name in enumerate(data["facts"], 1) if h[name]]}
            questions.append({"q": q, "answer": {"most": most, "act": data, "fixed": fixed}, "open": True, "whole": False, "final": json.dumps(final)})
        return {"text": render(data), "rejected": rejected, "data": data, "questions": questions}
    fees, (conflict, total) = answer
    a1 = {str(i): fee for i, fee in enumerate(fees, 1)}
    q1 = ("Question. What fee does the Act set for each of the listed cases?\n"
          "End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{i}": <fee>' for i in a1) + "}")
    a2 = {"conflict": {"anyorder": conflict}, "total_without": total}
    q2 = ("Question. (a) Exactly one pair of fee clauses can both apply to one and the same holder while the Precedence list does not say which of the two "
          "prevails. Which pair? Consider every possible holder, not only the listed cases. "
          f"(b) Suppose §{data['repeal']} were repealed, together with every mention of it in the "
          + ("Act (in the Precedence list, and in any section that gives way to it)" if any("bar" in c for c in data["clauses"]) else "Precedence list")
          + ". What would the fees of the "
          f"{len(fees)} listed cases then add up to?\n"
          'End with a last line in exactly this form: FINAL: {"conflict": [<clause number>, <clause number>], "total_without": <amount>}')
    return {"text": render(data), "rejected": rejected, "data": data,
            "questions": [{"q": q, "answer": a, "whole": LEVELS[level].get("whole", False), "final": json.dumps(plain(a))} for q, a in ((q1, a1), (q2, a2))]}


def score(question, final):
    """Fraction of the cases (or of the two sub-answers) that are exactly right; where the level's row says `whole`, 1 only when all are."""
    o = obj(final)
    if "act" in question["answer"]:  # from level 8: 1 for any holder that is charged the highest fee, 0 for any other
        data, true = question["answer"]["act"], get(o, "true")
        e = {key: [i for i, name in enumerate(data[key + "s"]) if same(get(o, word), name)] for key, word in (("kind", "operates"), ("district", "district"))}
        if not e["kind"] or not e["district"] or not isinstance(true, list) or not all(type(n) is int and 0 < n <= len(data["facts"]) for n in true):
            return 0.0
        e = {"kind": e["kind"][0], "district": e["district"][0], **{name: i in true for i, name in enumerate(data["facts"], 1)}}
        e.update(size=data["large"] - 1 + e["large"], years=data["est"] - 1 + e["est"])
        return float(all(e[k] == v for k, v in question["answer"]["fixed"].items()) and _c_fee(data, e) == question["answer"]["most"])
    units = [same(get(o, key), want) for key, want in question["answer"].items()]
    return float(all(units)) if question["whole"] else fraction(units)
