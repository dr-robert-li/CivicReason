"""statute: apply an invented licensing act (definitions, fee clauses, exemptions, surcharges, precedence) to cases.

Solver: reasons over the 192 combinations of defined properties and uses the drafter's hidden ranking of the
fee clauses. Checker: enumerates every concrete holder (each size and each number of years) and uses only the
precedence pairs printed in the act.
"""
import itertools
import json

from civicreason.common import build, fraction, get, listing, obj, people, plain, same, words

# One row per level; a new level is a new row. size: fee clauses and cases. depth: tests joined in one clause,
# surcharge clauses, halving clauses, an exemption, defined terms built from other terms, a cap on surcharges.
# whole: the item counts only when every sub-answer is right (level 1, where a case's fee is one of six printed amounts).
LEVELS = {
    1: dict(fees=5, tests=1, adds=0, halves=0, exempt=False, terms=0, cap=False, cases=4, whole=True),
    2: dict(fees=7, tests=2, adds=1, halves=0, exempt=False, terms=0, cap=False, cases=6),
    3: dict(fees=9, tests=2, adds=2, halves=0, exempt=True, terms=1, cap=False, cases=8),
    4: dict(fees=12, tests=3, adds=3, halves=1, exempt=True, terms=1, cap=True, cases=10),
    5: dict(fees=16, tests=3, adds=4, halves=2, exempt=True, terms=2, cap=True, cases=12),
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
_TERMS = ["protected", "exposed", "favoured", "marginal"]
_ORDER = ["kind", "district", "large", "est", "seal", "night", "term"]


def _s_holds(tests, state, terms):
    kind, district, *flags = state
    base = dict(zip(("large", "est", "seal", "night"), flags))
    for t in tests:
        if t[0] == "kind":
            ok = kind in t[1]
        elif t[0] == "district":
            ok = district in t[1]
        elif t[0] == "term":
            ok = all(base[a] == v for a, v in terms[t[1]]["atoms"]) == t[2]
        else:
            ok = base[t[0]] == t[1]
        if not ok:
            return False
    return True


def _state(data, e):
    return (e["kind"], e["district"], e["size"] >= data["large"], e["years"] >= data["est"], e["seal"], e["night"])


def _fee_clauses(data):
    return [c for c in data["clauses"] if c["type"] == "fee"]


def _s_open(data):
    """Pairs of fee clauses that can apply together, as [lower number, higher number]."""
    return [[a["n"], b["n"]] for a, b in itertools.combinations(_fee_clauses(data), 2)
            if any(_s_holds(a["tests"], st, data["terms"]) and _s_holds(b["tests"], st, data["terms"]) for st in _STATES)]


def _s_winner(data, conflict, e, dropped=None):
    """The fee clause number that sets the fee (0 for the standard fee), or None when the act does not settle it."""
    st = _state(data, e)
    on = {c["n"] for c in _fee_clauses(data) if c["n"] != dropped and _s_holds(c["tests"], st, data["terms"])}
    top = next((n for n in data["rank"] if n in on), 0)
    return None if top in conflict and set(conflict) <= on else top


def _s_fee(data, conflict, e, dropped=None):
    top = _s_winner(data, conflict, e, dropped)
    if top is None:
        return None
    st, by_n = _state(data, e), {c["n"]: c for c in data["clauses"]}
    fee = by_n[top]["value"] if top else data["standard"]
    if top and fee == 0:
        return 0
    on = [c for c in data["clauses"] if c["type"] != "fee" and _s_holds(c["tests"], st, data["terms"])]
    if any(c["type"] == "halve" for c in on):
        fee //= 2
    extra = sum(c["value"] for c in on if c["type"] == "add")
    return fee + (min(extra, data["cap"]) if data["cap"] else extra)


def _tests(rng, k, n_terms, terms):
    while True:
        tests = []
        for attr in rng.sample(_ORDER[:6] + [("term", i) for i in range(n_terms)], k):
            if attr == "kind":
                tests.append(["kind", sorted(rng.sample(range(KINDS), rng.randint(1, 2)))])
            elif attr == "district":
                tests.append(["district", sorted(rng.sample(range(DISTRICTS), rng.randint(1, 2)))])
            elif isinstance(attr, tuple):
                tests.append(["term", attr[1], rng.random() < 0.6])
            else:
                tests.append([attr, rng.random() < 0.5])
        tests.sort(key=lambda t: _ORDER.index(t[0]))
        if any(_s_holds(tests, st, terms) for st in _STATES):
            return tests


def _draw(rng, level):
    row = LEVELS[level]
    data = {"level": level, "polity": words(rng, 1, 3)[0], "act": f"{words(rng, 1)[0]} {rng.choice(_ACT)} Act", "currency": words(rng, 1)[0].lower() + "s",
            "kinds": [w.lower() for w in words(rng, KINDS)], "unit": rng.choice(_UNIT), "districts": words(rng, DISTRICTS),
            "seal": rng.choice(_SEAL), "night": rng.choice(_NIGHT), "large": rng.randint(4, 8), "est": rng.randint(2, 6), "terms": [],
            "cap": rng.choice([30, 40, 50]) if row["cap"] else None}
    for name in rng.sample(_TERMS, row["terms"]):
        data["terms"].append({"name": name, "atoms": [[a, rng.random() < 0.6] for a in rng.sample(["large", "est", "seal", "night"], 2)]})
    amounts = rng.sample(range(40, 420, 20), row["fees"] + 1)
    data["standard"] = amounts.pop()
    if row["exempt"]:
        amounts[0] = 0
    types = ["fee"] * row["fees"] + ["add"] * row["adds"] + ["halve"] * row["halves"]
    rng.shuffle(types)
    data["clauses"], seen = [], []
    for n, kind in enumerate(types, 2):
        tests = _tests(rng, rng.randint(1, row["tests"]), row["terms"], data["terms"])
        while kind == "fee" and tests in seen:
            tests = _tests(rng, rng.randint(1, row["tests"]), row["terms"], data["terms"])
        seen.append(tests)
        value = amounts.pop() if kind == "fee" else rng.choice([10, 20, 30, 40]) if kind == "add" else None
        data["clauses"].append({"n": n, "type": kind, "tests": tests, "value": value})
    data["rank"] = rng.sample([c["n"] for c in _fee_clauses(data)], row["fees"])  # the drafter's ranking, highest first; not printed
    together = _s_open(data)
    if not together:
        return None
    conflict = rng.choice(together)
    data["prevails"] = sorted(sorted(p, key=data["rank"].index) for p in together if p != conflict)
    data["cases"], winners, tries = [], set(), 0
    names = people(rng, row["cases"])
    while len(data["cases"]) < row["cases"]:
        target = rng.choice(_fee_clauses(data)) if rng.random() < 0.75 else None
        for _ in range(60):
            e = {"kind": rng.randrange(KINDS), "district": rng.randrange(DISTRICTS), "size": rng.choice(SIZES), "years": rng.choice(YEARS),
                 "seal": rng.random() < 0.5, "night": rng.random() < 0.5}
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
    data["repeal"] = rng.choice(sorted(winners - {0}))
    return data


def solve(data):
    stated = {frozenset(p) for p in data["prevails"]}
    unsettled = [p for p in _s_open(data) if frozenset(p) not in stated]
    if len(unsettled) != 1:
        return None
    fees = [_s_fee(data, unsettled[0], e) for e in data["cases"]]
    without = [_s_fee(data, unsettled[0], e, data["repeal"]) for e in data["cases"]]
    return None if None in fees + without else [fees, [unsettled[0], sum(without)]]


def _c_holds(tests, e, data):
    def atom(name):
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


def _c_fee(data, e, dropped=None):
    on = [c for c in data["clauses"] if c["n"] != dropped and _c_holds(c["tests"], e, data)]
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


def check(data):
    fees, together = _fee_clauses(data), set()
    for kind, district, size, years, seal, night in itertools.product(range(KINDS), range(DISTRICTS), SIZES, YEARS, (False, True), (False, True)):
        e = {"kind": kind, "district": district, "size": size, "years": years, "seal": seal, "night": night}
        together.update(itertools.combinations([c["n"] for c in fees if _c_holds(c["tests"], e, data)], 2))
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
            parts.append("operates " + listing([f"a {data['kinds'][k]}" for k in t[1]], "or"))
        elif t[0] == "district":
            parts.append("is registered in " + listing([data["districts"][d] for d in t[1]], "or"))
        elif t[0] == "term":
            parts.append(("is " if t[2] else "is not ") + data["terms"][t[1]]["name"])
        elif t[0] in ("seal", "night"):
            parts.append(data[t[0]][0 if t[1] else 1])
        else:
            parts.append(("is " if t[1] else "is not ") + {"large": "large", "est": "established"}[t[0]])
    return "Where the holder " + listing(parts)


def _adjective(data, name, want):
    return data[name][2 if want else 3] if name in ("seal", "night") else ("" if want else "not ") + {"large": "large", "est": "established"}[name]


def render(data):
    cur = data["currency"]
    defs = [f"A holder is anyone who operates {listing([f'a {k}' for k in data['kinds']], 'or')}.",
            f"\"Large\" means of {data['large']} {data['unit']} or more.", f"\"Established\" means registered for {data['est']} years or more."]
    defs += [f"\"{t['name'].capitalize()}\" means {listing(_adjective(data, a, v) for a, v in t['atoms'])}." for t in data["terms"]]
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
    general = ("General rules. A fee clause is a clause that sets the fee or grants an exemption. Where two or more fee clauses apply to the same holder, "
               "the fee is set by the one that prevails over each of the others under the Precedence list.")
    if any(c["type"] == "halve" for c in data["clauses"]):
        general += " Halving applies to the fee so set (or to the standard fee), once only however many halving clauses apply, and before any surcharge."
    if any(c["type"] == "add" for c in data["clauses"]):
        general += " Every surcharge that applies is added" + (f", but the surcharges on one fee never total more than {data['cap']}." if data["cap"] else ".")
    lines += ["", general, ""]
    by_winner = {}
    for hi, lo in data["prevails"]:
        by_winner.setdefault(hi, []).append(lo)
    lines.append("Precedence. " + " ".join(f"§{hi} prevails over {listing(f'§{lo}' for lo in sorted(los))}." for hi, los in sorted(by_winner.items())))
    lines += ["", "Cases:"]
    for i, e in enumerate(data["cases"], 1):
        lines.append(f"Case {i}. {e['name']} operates a {data['kinds'][e['kind']]} of {e['size']} {data['unit'][:-1] if e['size'] == 1 else data['unit']}, registered in {data['districts'][e['district']]} "
                     f"for {e['years']} year{'' if e['years'] == 1 else 's'}; {data['seal'][0 if e['seal'] else 1]}; {data['night'][0 if e['night'] else 1]}.")
    return "\n".join(lines)


def make(seed, level):
    data, (fees, (conflict, total)), rejected = build("statute", seed, level, _draw, solve, check)
    a1 = {str(i): fee for i, fee in enumerate(fees, 1)}
    q1 = ("Question. What fee does the Act set for each of the listed cases?\n"
          "End with a last line in exactly this form: FINAL: {" + ", ".join(f'"{i}": <fee>' for i in a1) + "}")
    a2 = {"conflict": {"anyorder": conflict}, "total_without": total}
    q2 = ("Question. (a) Exactly one pair of fee clauses can both apply to one and the same holder while the Precedence list does not say which of the two "
          "prevails. Which pair? Consider every possible holder, not only the listed cases. "
          f"(b) Suppose §{data['repeal']} were repealed, together with every mention of it in the Precedence list. What would the fees of the "
          f"{len(fees)} listed cases then add up to?\n"
          'End with a last line in exactly this form: FINAL: {"conflict": [<clause number>, <clause number>], "total_without": <amount>}')
    return {"text": render(data), "rejected": rejected, "data": data,
            "questions": [{"q": q, "answer": a, "whole": LEVELS[level].get("whole", False), "final": json.dumps(plain(a))} for q, a in ((q1, a1), (q2, a2))]}


def score(question, final):
    """Fraction of the cases (or of the two sub-answers) that are exactly right; where the level's row says `whole`, 1 only when all are."""
    o = obj(final)
    units = [same(get(o, key), want) for key, want in question["answer"].items()]
    return float(all(units)) if question["whole"] else fraction(units)
