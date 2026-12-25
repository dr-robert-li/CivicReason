"""CivicReason scorer: outcomes, the score tree, clustered bootstrap intervals, paired comparison, ranks.

    python -m civicreason.score results/*.jsonl [--out summary.json] [--tier-weights dilemmas=0.7,foundations=0.3]
    python -m civicreason.score results/*.jsonl --points 1,3,5,7,9,11      the same files, with these points of the dials as the levels
    python -m civicreason.score --baselines [N]      what answering without reasoning scores, over N seeds

Reads the per-item files written by civicreason.run. Standard library only; makes no requests of any kind.
The headline is the number of levels cleared: the shares right at each level, added up over the levels, so a new level
on top leaves the old ones as they were. A module makes its scenarios at the points of a dial, and its levels are the points
that config.json lists under "points" (or --points): level n is the n-th. Rows at other points are left out. Files written before
version 0.6 have no points and are scored by the ten levels they were run at.
There are two counts, never blended: the Core (every module, up to core.levels in config.json)
is the headline, and the Frontier (the modules listed in config.json, at every level they have) stands beside it. Scores in the tree are on 0 to 100.
Nothing here states a threshold or a verdict.

Every score is a node of one tree: whole file -> tier -> module or question type -> level -> scenario -> item ids.
Each node carries its score, its weight in its parent (a node's score is the weighted sum of its children), the
no-answer rate (share of its items without a parseable answer) and the answered-only score (the same roll-up
over the answered items alone). Themes cut across the tree and are reported in a table of their own.
`python -m civicreason.trace` walks the tree down to the stored traces.

Truncation is decided here from the fields stored with each row (finish reason, completion tokens, the output cap
sent), so a result file is scored by the same rule whenever and under whatever cap it was written. A table by level
shows, beside each score, how many responses were truncated and what the score is within 16,000, 32,000, 64,000
and 128,000 output tokens.
"""
import argparse
import importlib
import json
import math
import random
import re
import sys
from pathlib import Path

from civicreason import __version__

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
OUTCOMES = ("answered", "no_answer", "truncated", "timeout", "api_error")
TRUNCATED_AT = 0.95  # a reply that used this share of its output cap or more is truncated, whatever the endpoint said
CENSORED = 0.10  # a score is marked censored when more than this share of the responses it rests on is truncated
EARLY = 0.10  # --stop-early ends a run after two levels running with a mean score under this
OLD_LEVELS = 10  # the Core's levels in files written before version 0.6, whose rows have no `point`
BUDGETS = (16000, 32000, 64000, 128000)  # output-token budgets the score is also reported within
SENSITIVITY = (0.0, 0.3, 0.5, 0.7, 1.0)  # tier weights tried in the sensitivity table
FIELDS = ("tier", "module", "level")  # what splits the tree below the headline, tier and module
TWO_FROM, TWO_SINCE, TWO_UNTIL = 8, (0, 3), (0, 4)  # under version 0.3 a Dilemmas scenario from this level up asked the type's own question (q0) and the search (q1)
_FINAL = re.compile(r"^[\s*`>#]*FINAL:(.*)$", re.M)
_CONFIDENCE = re.compile(r"^[\s*`>#]*CONFIDENCE:[\s*`]*(\d+(?:\.\d+)?)\s*%?[\s*`.]*$", re.M)


def modules(cfg=CONFIG):
    """(tier, name, module) for every module named in the config, tier by tier."""
    for tier, t in cfg["tiers"].items():
        for name in t["modules"]:
            yield tier, name, importlib.import_module(f"{t['package']}.{name}")


def choice(text=None, cfg=CONFIG):
    """Which points of the modules' dials are the levels: {"default": points, "modules": {name: points}, "core": number of levels of the
    Core}. From the config, or from the text of --points: 1,3,5 for every module, or a JSON object of lists for the modules it names (the
    others keep the config's). The Core then goes up to the longest list of a module that is not on the Frontier list."""
    names, front = [m for t in cfg["tiers"].values() for m in t["modules"]], cfg["frontier"]["modules"]
    if text is None:
        out = {**cfg["points"], "core": cfg["core"]["levels"]}
    else:
        given = json.loads(text if text.lstrip().startswith("{") else f"[{text}]")
        out = {"default": cfg["points"]["default"], "modules": {**cfg["points"]["modules"], **given}} if isinstance(given, dict) else {"default": given, "modules": {}}
    for name, points in [("default", out["default"]), *out["modules"].items()]:
        if name not in ("default", *names):
            raise ValueError(f"points: there is no module {name}")
        if not (isinstance(points, list) and points and all(type(p) is int and p > 0 for p in points) and points == sorted(set(points))):
            raise ValueError(f"points of {name}: {points} is not a rising list of whole numbers from 1 up")
    return out if text is None else {**out, "core": max(len(points_of(m, out)) for m in names if m not in front)}


def points_of(module, points):
    """The points of a module's dial that are its levels, lowest first, under a `choice`."""
    return points["modules"].get(module, points["default"])


def level_of(module, point, points):
    """The level a point is under a `choice`, or None where it is no level."""
    at = points_of(module, points)
    return at.index(point) + 1 if point in at else None


def final_line(content):
    """The answer on the last `FINAL:` line of the visible reply, or None when there is no such line."""
    found = _FINAL.findall(content or "")
    return found[-1].strip("*` \t\r") if found else None


def confidence(content):
    """The number on the last `CONFIDENCE:` line of the visible reply (0 to 100), or None. It never changes a score."""
    found = [float(x) for x in _CONFIDENCE.findall(content or "")]
    return found[-1] if found and 0 <= found[-1] <= 100 else None


def calibration(rows):
    """Expected calibration error over 10 equal-width confidence bins, in points (0 to 100). Correct means score 1."""
    rs = [r for r in rows if r.get("outcome") != "api_error"]
    known = [(r["confidence"], r["score"] >= 1) for r in rs if r.get("confidence") is not None]
    bins = {}
    for c, ok in known:
        bins.setdefault(min(int(c // 10), 9), []).append((c, ok))
    ece = sum(abs(sum(c for c, _ in b) / len(b) - 100 * sum(ok for _, ok in b) / len(b)) * len(b) for b in bins.values()) / len(known) if known else None
    return {"expected_calibration_error": round(ece, 2) if known else None, "with_confidence": len(known), "without_confidence": len(rs) - len(known),
            "mean_confidence": round(sum(c for c, _ in known) / len(known), 2) if known else None,
            "share_correct": round(100 * sum(ok for _, ok in known) / len(known), 2) if known else None}


def parseable(answer):
    """Is the text of a FINAL line an answer? Every answer format is JSON, so: does it parse as JSON."""
    try:
        json.loads(answer.strip().strip("`"))
        return True
    except ValueError:
        return False


def cut(finish_reason, used=None, cap=None):
    """The truncation rule, applied here and not left to the endpoint's flag: the reply stopped for length, or it used
    at least TRUNCATED_AT of the output cap it was run at (`used` completion tokens of `cap`)."""
    return finish_reason == "length" or bool(used and cap and used >= TRUNCATED_AT * cap)


def cut_short(r):
    """A stored row whose reply stopped for length before the truncation line of the cap it was sent: the cap did not
    stop it, so the served context window or the model's own output limit did."""
    used, c = tokens(r), cap(r)
    return r.get("finish_reason") == "length" and bool(used and c and used < TRUNCATED_AT * c)


def classify(content, finish_reason, score_fn, error=None, used=None, cap=None):
    """-> (text of the last FINAL line or None, outcome, score in [0, 1]).

    Mechanical only, no guess at why an answer is missing: a reply that was cut (see `cut`) is `truncated` whatever
    it holds; otherwise `answered` is a FINAL line that parses and `no_answer` is a reply without one. Only
    `answered` can score above 0. `api_error` is a failed request: it is tried again on resume and is never scored.
    """
    if error:
        return None, "api_error", 0.0
    answer = final_line(content)
    if cut(finish_reason, used, cap):
        return answer, "truncated", 0.0
    if answer is None or not parseable(answer):
        return answer, "no_answer", 0.0
    try:
        s = min(1.0, max(0.0, float(score_fn(answer))))
    except Exception:  # a malformed answer must never stop a run that takes days; it scores 0
        s = 0.0
    return answer, "answered", s


def cap(r):
    """The output limit a row was run at (`max_tokens` as sent, the model's own maximum or the default), or None."""
    return (r.get("params") or {}).get("max_tokens")


def tokens(r):
    """Completion tokens the endpoint reported for a row (reasoning included), or None."""
    return (r.get("usage") or {}).get("completion_tokens")


def thought(r):
    """Reasoning tokens the endpoint reported for a row, or None when it reported none: under
    `completion_tokens_details`, or at the top level of `usage`. Never worked out from anything else."""
    u = r.get("usage") or {}
    a = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
    return u.get("reasoning_tokens") if a is None else a


def judged(r):
    """A stored row under the truncation rule: a reply recorded as complete that the rule finds cut is `truncated`
    and scores 0. This is how a file written before the rule is scored by it without being run again."""
    if r.get("outcome") in ("answered", "no_answer") and cut(r.get("finish_reason"), tokens(r), cap(r)):
        return {**r, "outcome": "truncated", "score": 0.0}
    return r


def placed(r, points=None):
    """A stored row with the level its point has under a `choice` (default: the config's), so that a file is read the same way whatever levels it was
    run for; `core` is how many levels the Core has there. A row without a point, from before version 0.6, is left as it is unless points
    are given: its level was the point of the old dial."""
    if points is None and r.get("point") is None:
        return r
    points = points or choice()
    return {**r, "level": level_of(r["module"], r.get("point") or r["level"], points), "core": points["core"]}


def load(path, points=None):
    """Rows by request id, each under the truncation rule (see `judged`) and at its level (see `placed`; None for a point that is no level); the
    last row for an id wins (an errored request retried on resume replaces the error)."""
    rows = {}
    for line in Path(path).read_text().splitlines():
        try:
            r = json.loads(line)
            rows[r["id"]] = placed(judged(r), points)
        except (ValueError, KeyError, TypeError):
            pass  # a line torn by a crash
    return rows


def part(r):
    """Which of the two questions of a top-level Dilemmas scenario a result row is: "own", "search", or None elsewhere
    (a file written before version 0.3 asked other questions there, in another order)."""
    version = tuple(int(x) for x in re.findall(r"\d+", r.get("spec_version") or "0"))
    if (r.get("tier") or "foundations") != "dilemmas" or r["level"] < TWO_FROM or not TWO_SINCE <= version < TWO_UNTIL:
        return None
    return "search" if r["id"].rsplit("/", 1)[-1].startswith("q1") else "own"


def items(rows):
    """Scored items by id. A failed request (`api_error`) is not an item until it has been tried again. A paired item
    (two copies of one scenario) gets the lower of its two copies' scores, so it scores 1 only when both copies are
    fully right, and counts as answered, or as complete (neither truncated nor timed out), only when both copies are.
    A row at a point that is no level is no item. A question that an early stop left out (`not_sent`) is one, with score 0."""
    groups = {}
    for r in rows.values():
        if r["level"] is None:
            continue
        groups.setdefault(r.get("pair") or r["id"], []).append(r)
    out = {}
    for iid, rs in groups.items():
        r = rs[0]
        if any(x["outcome"] == "api_error" for x in rs) or (r.get("pair") and len(rs) < 2):
            continue  # not run yet, or the other copy has not been
        it = {"tier": r.get("tier") or "foundations", "theme": r.get("theme"), "module": r["module"], "level": r["level"], "scenario": r["scenario"], "part": part(r),
              "score": min(x["score"] for x in rs), "answered": all(x["outcome"] == "answered" for x in rs),
              "complete": all(x["outcome"] in ("answered", "no_answer") for x in rs)}
        if r.get("pair"):
            it["consistent"] = r.get("canon") is not None and all(x.get("canon") == r.get("canon") for x in rs)
        out[iid] = it
    return out


def stop_level(rows):
    """The rule of --stop-early: the level a run ends after, the second of two running whose mean score over all items is under EARLY, or None."""
    marks = {}
    for it in items(rows).values():
        marks.setdefault(it["level"], []).append(it["score"])
    low = [(level, sum(v) / len(v) < EARLY) for level, v in sorted(marks.items())]
    return next((b for (_, under), (b, again) in zip(low, low[1:]) if under and again), None)


def stopped(rows):
    """A finished file as --stop-early would have left it: what lies above `stop_level` was not sent and scores 0."""
    end = stop_level(rows)
    return {i: r if end is None or (r["level"] or 0) <= end else {**r, "outcome": "not_sent", "score": 0.0, "usage": {}, "cost": None, "seconds": None}
            for i, r in rows.items()}


def _early(rows):
    """The level after which a run was stopped early, or None: the last level with a request, where the file has questions that were not sent."""
    sent = [r["level"] for r in rows.values() if r["outcome"] != "not_sent"]
    return max(sent, default=0) if len(sent) < len(rows) else None


def censored(rows):
    """The levels at which more than CENSORED of a tier's responses were cut at the output limit."""
    cuts = {}
    for r in rows.values():
        if r["outcome"] not in ("api_error", "not_sent"):
            cuts.setdefault((r.get("tier") or "foundations", r["level"]), []).append(r["outcome"] == "truncated")
    return sorted({level for (_, level), v in cuts.items() if sum(v) / len(v) > CENSORED})


def _reach(point):
    """What the count of levels cleared rests on. `levels`: lowest and highest level in the file. `from_level_1`: every module was run at
    each level from 1 up to its highest, without which the count leaves out levels nobody asked. `at_top`: the modules scoring 50 or more at
    their highest level, so that how far the model gets there is not known and the count is a lower bound."""
    levels = {}
    for tier, module, level in (k for k in point if len(k) == 3):
        levels.setdefault((tier, module), []).append(level)
    return {"levels": [min(map(min, levels.values())), max(map(max, levels.values()))] if levels else None,
            "from_level_1": all(sorted(v) == list(range(1, len(v) + 1)) for v in levels.values()),
            "modules": len(levels), "at_top": sorted(m for (t, m), v in levels.items() if point[t, m, max(v)] >= 50)}


def beyond(r):
    """Whether a row lies above the Core: a level past the Core's last one, of a module on the Frontier list. Only the Frontier count has it."""
    return r["module"] in CONFIG["frontier"]["modules"] and r["level"] > r.get("core", OLD_LEVELS)


def _track(rows, frontier=False):
    """The rows a count is made from: the Core's (everything not `beyond`), or those of the Frontier's modules at every level. Points that are no level are in neither."""
    return {i: r for i, r in rows.items() if r["level"] is not None and (r["module"] in CONFIG["frontier"]["modules"] if frontier else not beyond(r))}


def _cleared_within(rows, weights=None):
    """Levels cleared had the output limit been each of BUDGETS: a reply that used more counts as wrong. None where a reply was cut at a lower
    limit, so that what it would have done is not known."""
    out = {}
    for b in BUDGETS:
        got = {i: _within(r, b) for i, r in rows.items()}
        its = {} if None in got.values() else items({i: {**r, "score": got[i]} for i, r in rows.items()})
        out[str(b)] = round(_roll(_means(_clusters([its])), 0, weights, cleared=True)[()], 2) if its else None
    return out


def _frontier(rows, resamples, seed):
    """The Frontier count: levels cleared over the Frontier's modules alone, each counting the same, with no last level. None without such rows."""
    rows = _track(rows, frontier=True)
    its = items(rows)
    if not its:
        return None
    cl = _clusters([its])
    point, reps = _roll(_means(cl), cleared=True), [_roll(m, cleared=True) for m in _boot(cl, resamples, seed)]
    return {"levels": round(point[()], 2), "ci": _ci([r[()] for r in reps]), "status": CONFIG["frontier"]["status"], "within": _cleared_within(rows), "censored": censored(rows), "stopped_early": _early(rows),
            "modules": {k[1]: {"levels": round(v, 2), "ci": _ci([r[k] for r in reps])} for k, v in sorted(point.items()) if len(k) == 2},
            "missing": sorted(set(CONFIG["frontier"]["modules"]) - {k[1] for k in cl}), "reach": _reach(_roll(_means(cl)))}


def _clusters(series, fields=FIELDS):
    """series: list of item dicts sharing ids -> {(tier, module, level): [(n, sum_0, sum_1, ...) per scenario]}."""
    acc = {}
    for iid in sorted(set.intersection(*(set(s) for s in series))):
        it = series[0][iid]
        c = acc.setdefault(tuple(it[f] for f in fields), {}).setdefault(it["scenario"], [0] + [0.0] * len(series))
        c[0] += 1
        for k, s in enumerate(series):
            c[k + 1] += s[iid]["score"]
    return {key: [tuple(c) for _, c in sorted(sc.items())] for key, sc in acc.items()}


def _means(clusters, pick=None):
    """{(tier, module, level): [mean per series]} for the scenarios as given, or for one bootstrap resample of them."""
    out = {}
    for key in sorted(clusters):
        cs = clusters[key]
        if pick:
            cs = [cs[pick.randrange(len(cs))] for _ in cs[1:] or cs]  # one fewer than there are: as many would make the spread too small by (n - 1) / n
        n = sum(c[0] for c in cs)
        out[key] = [sum(c[k] for c in cs) / n for k in range(1, len(cs[0]))]
    return out


def tier_weights(keys, weights=None):
    """Weight of each tier in the headline, summing to 1. Default: every module or question type counts the same, so
    a tier weighs as much as it has of them. Given weights apply to the tiers present and are rescaled."""
    units = {}
    for key in keys:
        if len(key) == 2:
            units[key[0]] = units.get(key[0], 0) + 1
    raw = {t: float(weights.get(t, 0)) for t in units} if weights else units
    if not sum(raw.values()):
        raw = units
    return {t: v / sum(raw.values()) for t, v in raw.items()}


def _roll(means, k=0, weights=None, cleared=False):
    """-> scores on 0 to 100 by node: (tier, module, level), (tier, module), (tier,) and () for the whole file.
    A module is the mean of its levels, a tier the mean of its modules, the whole the weighted mean of the tiers.
    With `cleared`, levels cleared: the same, but a level counts 0 to 1 and a module is the sum of its levels."""
    out = {key: (1 if cleared else 100) * v[k] for key, v in means.items()}
    for depth in (2, 1):
        up = {}
        for key, v in list(out.items()):
            if len(key) == depth + 1:
                up.setdefault(key[:depth], []).append(v)
        out.update({key: sum(v) / (1 if cleared and depth == 2 else len(v)) for key, v in up.items()})
    w = tier_weights(out, weights)
    out[()] = sum(w[t] * out[(t,)] for t in w)
    return out


def _ci(values):
    """The 95% percentile interval, or None without resamples (see `_boot`)."""
    v = sorted(values)
    if not v:
        return None
    return [round(v[int(0.025 * (len(v) - 1))], 2), round(v[int(round(0.975 * (len(v) - 1)))], 2)]


def _boot(clusters, resamples, seed):
    """The resamples; none when a cell has one scenario. It would be drawn every time, and the interval would have no width, as if the score were exact."""
    if any(len(cs) < 2 for cs in clusters.values()):
        return []
    rng = random.Random(seed)
    return [_means(clusters, rng) for _ in range(resamples)]


def _tree(its, point, only, reps, weights):
    """The score tree. Scenarios are the resampling unit, so intervals stop at the level."""
    w = tier_weights(point, weights)

    def node(key, members, weight, score=None):
        answered = [i for i in members.values() if i["answered"]]
        return {"path": "/".join(str(k) for k in key), "score": round(point[key] if score is None else score, 2),
                "ci": _ci([r[key] for r in reps]) if reps and score is None else None, "weight": round(weight, 6), "items": len(members),
                "no_answer_rate": round(1 - len(answered) / len(members), 4),
                "answered_only": round(only[key], 2) if key in only else None}

    def grow(key, members, weight):
        n, groups = node(key, members, weight), {}
        if len(key) < len(FIELDS):
            for iid, it in members.items():
                groups.setdefault(it[FIELDS[len(key)]], {})[iid] = it
            n["children"] = {str(g): grow(key + (g,), m, w[g] if not key else 1 / len(groups)) for g, m in sorted(groups.items())}
            return n
        for iid, it in members.items():
            groups.setdefault(it["scenario"], {})[iid] = it
        n["children"] = {}
        for name, m in sorted(groups.items()):
            short = re.sub(rf"^{re.escape(str(key[1]))}/p?\d+/", "", name)
            answered = [i["score"] for i in m.values() if i["answered"]]
            leaf = node(key + (short,), m, len(m) / len(members), 100 * sum(i["score"] for i in m.values()) / len(m))
            leaf["answered_only"] = round(100 * sum(answered) / len(answered), 2) if answered else None
            n["children"][short] = {**leaf, "item_ids": sorted(m)}
        return n

    return grow((), its, 1.0)


def _sensitivity(point, reps):
    """The headline when one tier is given each weight in SENSITIVITY and the other tiers share the rest in proportion to
    their number of modules. One tier: nothing to vary. Two tiers: one tier's weight fixes the other's."""
    units = tier_weights(point)
    tiers, rows = sorted(units), []
    for t in tiers if len(tiers) > 2 else tiers[:-1]:
        for x in SENSITIVITY:
            ws = {o: x if o == t else (1 - x) * units[o] / (1 - units[t]) for o in tiers}
            head = lambda r: sum(ws[o] * r[(o,)] for o in tiers)
            rows.append({"weights": {o: round(v, 4) for o, v in ws.items()}, "headline": round(head(point), 2), "ci": _ci([head(r) for r in reps])})
    return rows


def _themes(its, resamples, seed):
    """Scores by theme, a cut across the tree: {theme: score, interval, items, no-answer rate, answered-only score}.
    A theme's score is the plain mean over its items; the interval resamples its scenarios, as everywhere else."""
    themed = {i: it for i, it in its.items() if it["theme"]}
    cl = _clusters([themed], ("theme",)) if themed else {}
    reps, out = _boot(cl, resamples, seed), {}
    for key, (mean,) in _means(cl).items():
        mine = [it for it in themed.values() if it["theme"] == key[0]]
        answered = [it["score"] for it in mine if it["answered"]]
        out[key[0]] = {"score": round(100 * mean, 2), "ci": _ci([100 * r[key][0] for r in reps]), "items": len(mine),
                       "no_answer_rate": round(1 - len(answered) / len(mine), 4),
                       "answered_only": round(100 * sum(answered) / len(answered), 2) if answered else None}
    return out


def wilson(k, n, z=1.96):
    """95% Wilson interval for k right out of n, on 0 to 100."""
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * max(0.0, mid - half), 2), round(100 * min(1.0, mid + half), 2)]


def _within(r, budget):
    """The score of a stored row had the output cap been `budget` tokens: 0 when the reply used more than that. None
    when the row cannot say: it was truncated at a lower cap, or it has no token count and ran under a higher cap."""
    c, t = cap(r), tokens(r)
    if r["outcome"] == "truncated":
        return 0.0 if c and c >= budget else None
    if t is None and r["outcome"] in ("answered", "no_answer"):
        return r["score"] if c and c <= budget else None
    return r["score"] if not t or t <= budget else 0.0


def _keys(r):
    """The rows of the table by level that a result row or an item counts in: all, its tier, its tier and level, and
    for a top-level Dilemmas scenario also its question (own or search)."""
    tier, p = r.get("tier") or "foundations", r["part"] if "part" in r else part(r)
    return ((), (tier,), (tier, r["level"])) + (((tier, r["level"], p),) if p else ())


def _parts(its):
    return {i: it for i, it in its.items() if it["part"]}


def _scores(its, weights=None):
    """Scores on 0 to 100 by row of the table by level: () and (tier,) rolled up as in the tree, (tier, level) the
    mean item score over that tier's items at that level, (tier, level, part) the same over one of its two questions."""
    if not its:
        return {}
    roll = _roll(_means(_clusters([its])), 0, weights)
    flat = {**_means(_clusters([its], ("tier", "level"))), **_means(_clusters([_parts(its)], ("tier", "level", "part")))}
    return {**{k: v for k, v in roll.items() if len(k) < 2}, **{k: 100 * v[0] for k, v in flat.items()}}


def _levels(rows, tree, resamples, seed, weights=None):
    """The table by level: one row for the file, one per tier, one per tier and level, and under a Dilemmas level
    that asks two questions one row for each of them (own, search), whose mean is the level's score. Each has the score as in the
    headline and its interval (Wilson where every item is right or wrong, otherwise the scenario bootstrap; file and
    tier rows keep the tree's), the score over completed responses alone, the shares of responses truncated, complete
    without a usable answer and timed out, output tokens per response (median, 90th percentile, maximum; and, over
    the responses whose reasoning count the endpoint reported, the reasoning share and the median reasoning and
    answer tokens, None when it reported none), and the score within each of BUDGETS. A level that was not sent has no responses and scores 0."""
    rs, its = [r for r in rows.values() if r["outcome"] != "api_error"], items(rows)
    full, done = _scores(its, weights), _scores({i: it for i, it in its.items() if it["complete"]}, weights)
    reps = _boot(_clusters([its], ("tier", "level")), resamples, seed) if its else []
    part_reps = _boot(_clusters([_parts(its)], ("tier", "level", "part")), resamples, seed) if _parts(its) else []
    within, unknown = {}, {}
    for b in BUDGETS:
        got = {i: _within(r, b) for i, r in rows.items()}
        within[b] = _scores(items({i: {**r, "score": got[i] or 0.0} for i, r in rows.items()}), weights)
        unknown[b] = {k for i, r in rows.items() if got[i] is None for k in _keys(r)}
    out = []
    for key in sorted(full):
        mine = [r for r in rs if r["outcome"] != "not_sent" and key in _keys(r)]
        marks = [it["score"] for it in its.values() if key in _keys(it)]
        used = sorted(t for t in map(tokens, mine) if t is not None)
        # ponytail: answer tokens are completion minus reasoning, the OpenAI convention (completion includes reasoning); an endpoint that counts them apart needs its own rule
        think = [(a, tokens(r)) for r in mine if tokens(r) and (a := thought(r)) is not None]
        share = lambda outcome: round(sum(r["outcome"] == outcome for r in mine) / len(mine), 4) if mine else 0.0
        rank = lambda q, v=used: v[math.ceil(q * len(v)) - 1] if v else None
        if len(key) < 2:
            ci, kind = (tree if not key else tree["children"][key[0]])["ci"], "bootstrap"
        elif all(m in (0, 1) for m in marks):
            ci, kind = wilson(sum(marks), len(marks)), "wilson"
        else:
            ci, kind = _ci([100 * r[key][0] for r in (reps if len(key) == 2 else part_reps)]), "bootstrap"
        out.append({"row": "/".join(str(k) for k in key) or "all", "responses": len(mine), "items": len(marks),
                    "score": round(full[key], 2), "ci": ci, "interval": kind, "completed_only": round(done[key], 2) if key in done else None,
                    "truncation_rate": share("truncated"), "censored": share("truncated") > CENSORED,
                    "complete_no_answer_rate": share("no_answer"), "timeout_rate": share("timeout"),
                    "tokens": {"median": rank(0.5), "p90": rank(0.9), "max": rank(1),
                               "reasoning_share": round(sum(a for a, _ in think) / sum(b for _, b in think), 4) if think else None,
                               "reasoning_median": rank(0.5, sorted(a for a, _ in think)), "answer_median": rank(0.5, sorted(b - a for a, b in think)),
                               "reasoning_reported": len(think)},
                    "within": {str(b): None if key in unknown[b] else round(within[b][key], 2) for b in BUDGETS}})
    return out


def summarize(rows, resamples=None, seed=None, weights=None):
    """Summary for one result file: headline (Core), Frontier count, score tree, intervals, outcomes, tokens, cost, time. The tree and the tables
    are the Core's; outcomes, tokens and cost are of every request in the file that is at a level. Rows at other points are left out and counted (`other_points`)."""
    resamples = resamples or CONFIG["bootstrap"]["resamples"]
    seed = CONFIG["bootstrap"]["seed"] if seed is None else seed
    every = {i: r for i, r in rows.items() if r["level"] is not None}
    other, rows = len(rows) - len(every), _track(rows)
    its = items(rows)
    cl = _clusters([its]) if its else {}
    point = _roll(_means(cl), 0, weights)
    answered = {i: it for i, it in its.items() if it["answered"]}
    only = _roll(_means(_clusters([answered])), 0, weights) if answered else {}
    boot = _boot(cl, resamples, seed) if cl else []
    reps, creps = [_roll(m, 0, weights) for m in boot], [_roll(m, 0, weights, cleared=True) for m in boot]
    cleared = _roll(_means(cl), 0, weights, cleared=True)
    tree = _tree(its, point, only, reps, weights) if its else None
    rs = [r for r in every.values() if r["outcome"] != "not_sent"]
    unsent = len(every) - len(rs)
    usage = [r.get("usage") or {} for r in rs]

    def mean(key):
        v = [u[key] for u in usage if isinstance(u.get(key), (int, float))]
        return round(sum(v) / len(v), 1) if v else None

    def count(key):
        return {str(v): sum(r.get(key) == v for r in rs) for v in sorted({r.get(key) for r in rs if r.get(key)})}

    def sent(field, where=lambda r: r.get("params") or {}, none="not set"):
        """{value as sent: number of requests} for one request field."""
        vals = [json.dumps(where(r).get(field), sort_keys=True) for r in rs]
        return {(none if v == "null" else v): vals.count(v) for v in sorted(set(vals))}

    paired = [i for i in its.values() if "consistent" in i]
    first = rs[0] if rs else {}
    return {
        "model": first.get("model"), "served_model": first.get("served_model"), "served_provider": first.get("served_provider"),
        "spec_version": first.get("spec_version"), "max_tokens": sent("max_tokens"), "reasoning": sent("reasoning"),
        "unsupported": sent("unsupported", lambda r: r, "unknown"),  # parameters sent that the endpoint's listing does not support for the model
        "headline": round(cleared[()], 2), "headline_ci": _ci([r[()] for r in creps]) if creps else None, "reach": _reach(point),
        "core_levels": next((r["core"] for r in every.values() if "core" in r), OLD_LEVELS), "censored": censored(rows), "stopped_early": _early(rows), "other_points": other,
        "cleared": {"/".join(k): {"levels": round(v, 2), "ci": _ci([r[k] for r in creps])} for k, v in sorted(cleared.items()) if len(k) in (1, 2)},
        "cleared_within": _cleared_within(rows, weights), "frontier": _frontier(every, resamples, seed),
        "score": round(point[()], 2), "score_ci": tree and tree["ci"],
        "no_answer_rate": tree and tree["no_answer_rate"], "answered_only": tree and tree["answered_only"],
        "tier_weights": {t: round(v, 4) for t, v in tier_weights(point, weights).items()}, "sensitivity": _sensitivity(cleared, creps),
        "tree": tree, "levels": _levels(rows, tree, resamples, seed, weights), "themes": _themes(its, resamples, seed), "items": len(its), "requests": len(rs),
        "outcomes": {o: sum(r["outcome"] == o for r in rs) for o in OUTCOMES} | ({"not_sent": unsent} if unsent else {}), "causes": count("cause"),
        "reasoning_available": count("reasoning_available"),
        "truncation_rate": round(sum(r["outcome"] == "truncated" for r in rs) / len(rs), 4) if rs else None,
        "cut_below_cap": sum(cut_short(r) for r in rs),
        "tokens_per_request": {"prompt": mean("prompt_tokens"), "completion": mean("completion_tokens")},
        "cost_usd": round(sum(r.get("cost") or 0 for r in rs), 6),
        "seconds_total": round(sum(r.get("seconds") or 0 for r in rs), 1),
        "calibration": calibration(rs),
        "paired_items_consistent": round(sum(i["consistent"] for i in paired) / len(paired), 4) if paired else None,
        "bootstrap": {"resamples": resamples, "seed": seed, "unit": "scenario within tier, module and level", "interval": "95% percentile"},
    }


def compare(rows_a, rows_b, resamples=None, seed=None, weights=None, frontier=False):
    """Paired difference in levels cleared (a minus b), in the Core or on the Frontier, on the items both files have, with the same scenarios
    resampled for both."""
    resamples = resamples or CONFIG["bootstrap"]["resamples"]
    seed = CONFIG["bootstrap"]["seed"] if seed is None else seed
    a, b = (items(_track(rows, frontier)) for rows in (rows_a, rows_b))
    if not set(a) & set(b):
        return {"diff": None, "ci": None, "items": 0, "separable": False}
    cl = _clusters([a, b])
    diff = lambda m: _roll(m, 0, weights, cleared=True)[()] - _roll(m, 1, weights, cleared=True)[()]
    ci = _ci([diff(m) for m in _boot(cl, resamples, seed)])
    return {"diff": round(diff(_means(cl)), 2), "ci": ci, "items": sum(c[0] for cs in cl.values() for c in cs),
            "separable": bool(ci) and not ci[0] <= 0 <= ci[1]}


def rank(models, resamples=None, seed=None, weights=None):
    """models: {name: rows}. Sorted by headline (Core); each row carries the paired comparison with the model ranked next, and under `frontier`
    the same for the Frontier count, which has an order of its own (None for a file without Frontier modules)."""
    sums = {name: summarize(rows, resamples, seed, weights) for name, rows in models.items()}
    order = sorted(models, key=lambda n: (-sums[n]["headline"], n))
    table = []
    for i, name in enumerate(order):
        nxt = order[i + 1] if i + 1 < len(order) else None
        table.append({"rank": i + 1, "model": name, "headline": sums[name]["headline"], "ci": sums[name]["headline_ci"],
                      "censored": sums[name]["censored"], "stopped_early": sums[name]["stopped_early"],
                      "next": nxt, "vs_next": compare(models[name], models[nxt], resamples, seed, weights) if nxt else None, "frontier": None})
    front = sorted((r for r in table if sums[r["model"]]["frontier"]), key=lambda r: (-sums[r["model"]]["frontier"]["levels"], r["model"]))
    for i, row in enumerate(front):
        f, nxt = sums[row["model"]]["frontier"], front[i + 1]["model"] if i + 1 < len(front) else None
        row["frontier"] = {"rank": i + 1, "levels": f["levels"], "ci": f["ci"], "censored": f["censored"], "stopped_early": f["stopped_early"], "next": nxt,
                           "vs_next": compare(models[row["model"]], models[nxt], resamples, seed, frontier=True) if nxt else None}
    return table, sums


def render(table, sums):
    def ranking(rows):
        for row in rows:
            v = row["vs_next"]
            note = "" if not v else (f"  +{v['diff']} {v['ci'] or 'n/a'} over {row['next']}" + ("" if v["separable"] else "  NOT SEPARABLE from next" if v["ci"] else "  SEPARABLE OR NOT: UNKNOWN"))
            mark = (f"  CENSORED at level {', '.join(map(str, row['censored']))}" if row["censored"] else "") + ("" if row["stopped_early"] is None else f"  stopped early at level {row['stopped_early']}")
            out.append(f"{row['rank']:>4}  {row['levels']:>8.2f}  {str(row['ci'] or 'n/a'):<16}  {row['model']}{mark}{note}")

    out = ["CORE\nrank    levels  95% interval      model  (levels cleared; paired difference from the model ranked next)"]
    ranking({**r, "levels": r["headline"]} for r in table)
    front = sorted(({**r["frontier"], "model": r["model"]} for r in table if r["frontier"]), key=lambda r: r["rank"])
    if front:
        out.append(f"\nFRONTIER, a separate count over {len(CONFIG['frontier']['modules'])} modules that are to go on past the Core's last level ({CONFIG['frontier']['status']})")
        ranking(front)
    if any(t["censored"] for r in table for t in (r, r["frontier"] or r)):
        out.append(f"\nCENSORED at a level: more than {CENSORED:.0%} of a tier's replies there were cut at the output limit and count as wrong, so the score is a lower bound.")
    if any(r["stopped_early"] is not None for r in table):
        out.append(f"\nstopped early: two levels running had a mean score under {100 * EARLY:.0f}, so the levels above were not sent; they count as 0.")
    if len({s["core_levels"] for s in sums.values()}) > 1:
        out.append("\nWARNING: these files do not have the same levels (ten before version 0.6), so their counts cannot be compared.")
    if any(r["ci"] is None for r in table):
        out.append("\nn/a: no interval, because some module and level has one scenario, which says nothing about the spread. Run two or more a cell (--per-cell) to compare models.")
    for name, s in sums.items():
        reach = s["reach"]
        out.append(f"\n{name}: levels cleared {s['headline']} {s['headline_ci']}{'' if not reach['at_top'] else ' OR MORE'}; score 0 to 100 {s['score']} {s['score_ci']}; no-answer rate {s['no_answer_rate']}; answered-only score {s['answered_only']}; "
                   f"items {s['items']}; outcomes {s['outcomes']}; completion tokens per request {s['tokens_per_request']['completion']}; "
                   f"cost {s['cost_usd']} USD; seconds {s['seconds_total']}; calibration error {s['calibration']['expected_calibration_error']} (not part of the headline)")
        if reach["at_top"]:
            out.append(f"  at the top: {len(reach['at_top'])} of {reach['modules']} modules score 50 or more at the highest level run, so the count is a lower bound: {', '.join(reach['at_top'])}")
        if s["other_points"]:
            out.append(f"  {s['other_points']} rows at points of a dial that are no level here are left out (--points scores a file by other points)")
        if not reach["from_level_1"]:
            out.append(f"  PARTIAL: not every level from 1 up was run (levels {reach['levels'][0]} to {reach['levels'][1]}); levels cleared counts only those run and is not comparable with a full count")
        budget = lambda d: ", ".join(f"{int(b):,}: {'n/a' if v is None else v}" for b, v in d.items())
        out.append(f"  levels cleared within output tokens: {budget(s['cleared_within'])}")
        if s["frontier"]:
            f = s["frontier"]
            out.append(f"  frontier: levels cleared {f['levels']} {f['ci']}{' OR MORE' if f['reach']['at_top'] else ''} (levels {f['reach']['levels'][0]} to {f['reach']['levels'][1]}"
                       + ("" if f["reach"]["from_level_1"] and not f["missing"] else "; PARTIAL" + (f", without {', '.join(f['missing'])}" if f["missing"] else ""))
                       + f"); within output tokens: {budget(f['within'])}; " + "; ".join(f"{m} {v['levels']} {v['ci']}" for m, v in f["modules"].items()))
        caps, one = s["max_tokens"], lambda d: ", ".join(d) if len(d) < 2 else f"MIXED {d}"
        dropped = sorted({p for v in s["unsupported"] if v != "unknown" for p in json.loads(v)})
        out.append(f"  settings: output limit sent {one(caps)}; reasoning {one(s['reasoning']).replace('not set', 'not set (the endpoint applied its own default effort)')}"
                   + (f"; {', '.join(dropped)} sent but not supported by the endpoint for this model (not applied)" if dropped else ""))
        if s["cut_below_cap"]:
            out.append(f"  WARNING: {s['cut_below_cap']} replies stopped for length BEFORE the output cap: the served context window, or the model's own "
                       f"output limit, is smaller than the cap plus the prompt. They are scored as truncated; serve a larger window or run with --max-tokens.")
        out.append(f"  {'score':>25} {'95% interval':<16} {'no answer':>9} {'answered only':>13} | by level")
        for t, tier in (s["tree"] or {"children": {}})["children"].items():
            out.append(f"  {t:<18} {tier['score']:>6.2f} {str(tier['ci']):<16} {tier['no_answer_rate']:>9} {str(tier['answered_only']):>13} | weight {s['tier_weights'][t]}")
            for m, d in tier["children"].items():
                lv = "  ".join(f"{k}: {x['score']} {x['ci']}" for k, x in d["children"].items())
                out.append(f"    {m:<16} {d['score']:>6.2f} {str(d['ci']):<16} {d['no_answer_rate']:>9} {str(d['answered_only']):>13} | {lv}")
        out.append("  levels cleared: " + "; ".join(f"{k} {v['levels']} {v['ci']}" for k, v in s["cleared"].items()))
        pct, na, nr = lambda x: f"{100 * x:.1f}", lambda x: "n/a" if x is None else x, lambda x: "n/r" if x is None else x
        out.append(f"  {'by level':<18} {'n':>4} {'score':>6} {'95% interval':<18} {'completed':>9} {'trunc %':>7} {'no ans %':>8} {'t/o %':>5} "
                   f"{'tok p50':>7} {'p90':>6} {'max':>6} {'reas p50':>8} {'ans p50':>7} {'reas %':>6} " + " ".join(f"{'<=' + str(b):>8}" for b in BUDGETS))
        for r in s["levels"]:
            k = r["tokens"]
            out.append(f"  {r['row']:<18} {r['responses']:>4} {r['score']:>6.2f} {str(r['ci']) + (' w' if r['interval'] == 'wilson' else ''):<18} {na(r['completed_only']):>9} "
                       f"{pct(r['truncation_rate']):>7} {pct(r['complete_no_answer_rate']):>8} {pct(r['timeout_rate']):>5} {na(k['median']):>7} {na(k['p90']):>6} {na(k['max']):>6} "
                       f"{nr(k['reasoning_median']):>8} {nr(k['answer_median']):>7} {nr(k['reasoning_share'] and pct(k['reasoning_share'])):>6} " + " ".join(f"{na(r['within'][str(b)]):>8}" for b in BUDGETS)
                       + ("  CENSORED" if r["censored"] else "" if r["responses"] else "  NOT SENT"))
        if s["levels"]:
            out.append(f"  (n responses; own, search: the two questions of a Dilemmas scenario at that level, each alone, the level's score being their mean; w: Wilson interval, every item right or wrong; completed: score over responses neither truncated nor timed out; trunc: stopped for length or used "
                       f"{TRUNCATED_AT:.0%} of the cap; no ans: complete without a usable answer; tok p50, p90, max: output tokens per response, reasoning included; "
                       f"reas p50, ans p50, reas %: median reasoning tokens, median answer tokens and the reasoning share of the output tokens, over the responses with a reasoning count; "
                       f"n/r: not reported, the endpoint gave no reasoning count; <=N: score had the cap been N tokens, n/a when a response was truncated at a lower cap; "
                       f"CENSORED: over {CENSORED:.0%} truncated)")
        for t, d in s["themes"].items():
            out.append(f"  theme {t:<18} {d['score']:>6.2f} {str(d['ci']):<16} {d['no_answer_rate']:>9} {str(d['answered_only']):>13} | items {d['items']}")
        for row in s["sensitivity"]:
            out.append(f"  with tier weights {row['weights']}: levels cleared {row['headline']} {row['ci']}")
    return "\n".join(out)


def baselines(seeds=20):
    """{question type: {point of its dial: {baseline: mean score 0-100}}} for the Dilemmas tier, over fresh seeds. do_nothing
    answers in the right form with zeros, nobody and nothing; random answers in the right form at random (a random
    admissible choice where a choice is asked for); greedy takes the best-looking single step until none helps, and
    exists only where a choice is asked for. A paired item counts the lower of its two copies, as in the headline."""
    from civicreason.dilemmas import engine
    out = {}
    for tier, name, mod in modules():
        for level in sorted(mod.LEVELS) if tier == "dilemmas" else ():
            marks = {}
            for seed in range(seeds):
                rng = random.Random(f"civicreason/baseline/{name}/{level}/{seed}")
                pairs = {}  # (question, baseline) -> scores of its one or two copies
                for i, q in enumerate(mod.make(seed, level)["questions"]):
                    for kind in ("do_nothing", "random", "greedy"):
                        final = engine.baseline(mod, q, kind, rng)
                        if final is not None:
                            pairs.setdefault((q.get("pair", i), kind), []).append(mod.score(q, final))
                for (_, kind), scores in pairs.items():
                    marks.setdefault(kind, []).append(min(scores))
            out.setdefault(name, {})[level] = {kind: round(100 * sum(v) / len(v), 1) for kind, v in marks.items()}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m civicreason.score", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-v", "--version", action="version", version=f"civicreason {__version__} (specification draft {CONFIG['spec_version']})")
    ap.add_argument("files", nargs="*", help="result files written by civicreason.run")
    ap.add_argument("--out", help="write the summary JSON (with the score tree) here")
    ap.add_argument("--tier-weights", help="weight of each tier in the headline, as tier=weight,tier=weight (default: every module or question type counts the same)")
    ap.add_argument("--points", help="score by these points of the dials as levels 1, 2, ... in place of the ones in config.json: 1,3,5 for every module, or JSON for the modules it names, as {\"robust\": [1, 3, 5]}")
    ap.add_argument("--baselines", nargs="?", type=int, const=20, metavar="SEEDS", help="print what the no-reasoning baselines score on the Dilemmas tier")
    args = ap.parse_args(argv)
    if args.baselines:
        table = baselines(args.baselines)
        kinds = ("do_nothing", "random", "greedy")
        print(f"baseline scores, 0 to 100, mean over {args.baselines} seeds; - where a question type has no such baseline")
        print(f"{'question type':<14}{'point':>6}" + "".join(f"{k:>12}" for k in kinds))
        for name, levels in table.items():
            for level, row in levels.items():
                print(f"{name:<14}{level:>6}" + "".join(f"{row.get(k, '-'):>12}" for k in kinds))
        for k in kinds:
            cells = [row[k] for levels in table.values() for row in levels.values() if k in row]
            print(f"{'all, ' + k:<32}{sum(cells) / len(cells):>6.1f}  over {len(cells)} cells")
        if args.out:
            Path(args.out).write_text(json.dumps({"spec_version": CONFIG["spec_version"], "seeds": args.baselines, "baselines": table}, indent=1) + "\n")
        return
    if not args.files:
        ap.error("give result files, or --baselines")
    weights = {k: float(v) for k, v in (kv.split("=") for kv in args.tier_weights.split(","))} if args.tier_weights else None
    try:
        points = choice(args.points) if args.points else None
    except ValueError as e:
        ap.error(str(e))
    models = {Path(f).stem: load(f, points) for f in args.files}
    table, sums = rank(models, weights=weights)
    print(render(table, sums))
    if args.out:
        Path(args.out).write_text(json.dumps({"spec_version": CONFIG["spec_version"], "points": points or choice(), "rank": table, "models": sums}, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
