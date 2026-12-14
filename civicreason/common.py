"""Shared by the CivicReason modules: seeded invented names, the generate-solve-check loop, answer parsing."""
import json
import random

_ONSET = "b d f g h k l m n p r s t v z br dr gr kr pr st tr sk th".split()
_VOWEL = "a e i o u y ae ei ou".split()
_CODA = ["", "", "l", "m", "n", "r", "s", "k", "th", "nd", "rk", "sk", "x"]
_MEASURE = ["Levy", "Charter", "Bond", "Tithe", "Ordinance", "Compact", "Tariff", "Accord", "Reserve", "Franchise"]
OUTLOOKS = ["League", "Union", "Circle", "Front", "Concord", "Assembly", "Lodge", "Pact"]
# Real names the syllable pools could spell. A draw that lands on one is drawn again, so no invented name is a real one.
BANNED = frozenset("""peru mali togo niger benin sudan nepal gabon panama somali kosovo sahara gaza kabul lima riga roma doha suva
    nevada putin biden modi lenin stalin nato hamas hutu tamil taliban soros maduro mugabe peron fidel lula zuma bose boko
    medina salem peking seoul tunis yemen laos hanoi tokyo""".split())


def rng_for(module, level, seed, attempt=0):
    """All randomness of one scenario. A string seed is hashed by the library (SHA-512), not by hash()."""
    return random.Random(f"civicreason/{module}/{level}/{seed}/{attempt}")


def word(rng, syllables=2):
    while True:
        w = "".join(rng.choice(_ONSET) + rng.choice(_VOWEL) + (rng.choice(_CODA) if i == syllables - 1 else "") for i in range(syllables))
        if w not in BANNED:
            return w.capitalize()


def words(rng, n, syllables=2):
    """n distinct invented words."""
    out, seen = [], set()
    while len(out) < n:
        w = word(rng, syllables)
        if w not in seen:
            seen.add(w)
            out.append(w)
    return out


def people(rng, n):
    """n distinct invented two-part names."""
    family = words(rng, n, 3)
    return [f"{word(rng)} {f}" for f in family]


def measures(rng, n):
    return [f"the {w} {rng.choice(_MEASURE)}" for w in words(rng, n)]


def listing(parts, joiner="and"):
    parts = list(parts)
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + f" {joiner} " + parts[-1]


def build(module, seed, level, draw, solve, check, tries=500):
    """Draw until the solver and the independent checker give the same answer -> (data, answer, rejected counts).

    draw(rng, level) returns the scenario data, or None for a draw it will not use (too easy for the level's own
    rule, or open to a guess). solve and check return the answer, or None when an answer that must be unique is
    not. Those draws are counted as `unusable`. `disagree` counts draws where the two computed different
    answers; it is expected to stay 0 and the tests assert that it does.
    """
    rejected = {"unusable": 0, "disagree": 0}
    for attempt in range(tries):
        data = draw(rng_for(module, level, seed, attempt), level)
        a = b = None
        if data is not None:
            a, b = solve(data), check(data)
            if a is not None and a == b:
                return data, a, rejected
        rejected["unusable" if a is None and b is None else "disagree"] += 1
    e = RuntimeError(f"{module} level {level} seed {seed}: no usable scenario in {tries} draws")
    e.rejected = rejected  # for a caller that goes on to draw something else
    raise e


def obj(text):
    """A FINAL answer parsed as JSON, or None."""
    try:
        return json.loads(text.strip().strip("`"))
    except (ValueError, AttributeError):
        return None


def norm(x):
    return " ".join(str(x).lower().split())


MISSING = object()  # matches nothing, so an answer that leaves a key out is not read as null


def get(d, key, default=None):
    """Value under `key` in a parsed answer, ignoring case and spacing of keys."""
    if not isinstance(d, dict):
        return default
    return {norm(k): v for k, v in d.items()}.get(norm(key), default)


def num(x):
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, (int, float)):
        return x
    try:
        return float(str(x).replace(",", "").strip())
    except ValueError:
        return None


def same_num(x, key, tol=0):
    n = num(x)
    return n is not None and abs(n - key) <= tol


def same_name(x, key):
    return isinstance(x, str) and norm(x) == norm(key)


def same_set(x, key):
    """x is a list with exactly the members of key (strings or numbers), in any order."""
    return isinstance(x, list) and len(x) == len(key) and sorted(norm(i) for i in x) == sorted(norm(i) for i in key)


def named(x, name, value, tol=0):
    """x is [name, number]."""
    return isinstance(x, list) and len(x) == 2 and same_name(x[0], name) and same_num(x[1], value, tol)


def fraction(units):
    units = list(units)
    return sum(bool(u) for u in units) / len(units)


def same(x, key, tol=0):
    """Does a parsed answer match the expected structure? Strings match as names, numbers within tol, lists in
    order, dicts by key; {"anyorder": [...]} matches a list with the same members in any order."""
    if isinstance(key, dict) and "anyorder" in key:
        members = key["anyorder"]
        return isinstance(x, list) and len(x) == len(members) and all(any(same(i, m, tol) for i in x) for m in members)
    if isinstance(key, dict):
        return isinstance(x, dict) and len(x) == len(key) and all(same(get(x, k), v, tol) for k, v in key.items())
    if isinstance(key, list):
        return isinstance(x, list) and len(x) == len(key) and all(same(i, k, tol) for i, k in zip(x, key))
    if key is None:
        return x is None
    return same_name(x, key) if isinstance(key, str) else same_num(x, key, tol)


def plain(key):
    """An expected structure as the JSON a fully correct answer would give."""
    if isinstance(key, dict):
        return plain(key["anyorder"]) if "anyorder" in key else {k: plain(v) for k, v in key.items()}
    return [plain(v) for v in key] if isinstance(key, list) else key
