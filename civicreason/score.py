"""CivicReason scorer: outcomes, the score tree, clustered bootstrap intervals, paired comparison, ranks.

    python -m civicreason.score results/*.jsonl [--out summary.json] [--tier-weights dilemmas=0.7,foundations=0.3]
    python -m civicreason.score --baselines [N]      what answering without reasoning scores, over N seeds

Reads the per-item files written by civicreason.run. Standard library only; makes no requests of any kind.
Scores are on 0 to 100. Nothing here states a threshold or a verdict.

Every score is a node of one tree: headline -> tier -> module or question type -> level -> scenario -> item ids.
Each node carries its score, its weight in its parent (a node's score is the weighted sum of its children), the
no-answer rate (share of its items without a parseable answer) and the answered-only score (the same roll-up
over the answered items alone). Themes cut across the tree and are reported in a table of their own.
`python -m civicreason.trace` walks the tree down to the stored traces.
"""
import argparse
import importlib
import json
import random
import re
import sys
from pathlib import Path

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
OUTCOMES = ("answered", "no_answer", "truncated", "api_error")
SENSITIVITY = (0.0, 0.3, 0.5, 0.7, 1.0)  # tier weights tried in the sensitivity table
FIELDS = ("tier", "module", "level")  # what splits the tree below the headline, tier and module
_FINAL = re.compile(r"^[\s*`>#]*FINAL:(.*)$", re.M)
_CONFIDENCE = re.compile(r"^[\s*`>#]*CONFIDENCE:[\s*`]*(\d+(?:\.\d+)?)\s*%?[\s*`.]*$", re.M)


def modules(cfg=CONFIG):
    """(tier, name, module) for every module named in the config, tier by tier."""
    for tier, t in cfg["tiers"].items():
        for name in t["modules"]:
            yield tier, name, importlib.import_module(f"{t['package']}.{name}")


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


def classify(content, finish_reason, score_fn, error=None):
    """-> (text of the last FINAL line or None, outcome, score in [0, 1]).

    Mechanical only, no guess at why an answer is missing: `answered` is a FINAL line that parses; without one the
    outcome is `truncated` when the reply was cut for length and `no_answer` otherwise, both scoring 0. `api_error`
    is a failed request: it is tried again on resume and is never scored.
    """
    if error:
        return None, "api_error", 0.0
    answer = final_line(content)
    if answer is None or not parseable(answer):
        return answer, "truncated" if finish_reason == "length" else "no_answer", 0.0
    try:
        s = min(1.0, max(0.0, float(score_fn(answer))))
    except Exception:  # a malformed answer must never stop a run that takes days; it scores 0
        s = 0.0
    return answer, "answered", s


def load(path):
    """Rows by request id; the last row for an id wins (an errored request retried on resume replaces the error)."""
    rows = {}
    for line in Path(path).read_text().splitlines():
        try:
            r = json.loads(line)
            rows[r["id"]] = r
        except (ValueError, KeyError, TypeError):
            pass  # a line torn by a crash
    return rows


def items(rows):
    """Scored items by id. A failed request (`api_error`) is not an item until it has been tried again. A paired item
    (two copies of one scenario) gets the lower of its two copies' scores, so it scores 1 only when both copies are
    fully right, and counts as answered only when both copies are."""
    groups = {}
    for r in rows.values():
        groups.setdefault(r.get("pair") or r["id"], []).append(r)
    out = {}
    for iid, rs in groups.items():
        r = rs[0]
        if any(x["outcome"] == "api_error" for x in rs) or (r.get("pair") and len(rs) < 2):
            continue  # not run yet, or the other copy has not been
        it = {"tier": r.get("tier") or "foundations", "theme": r.get("theme"), "module": r["module"], "level": r["level"], "scenario": r["scenario"],
              "score": min(x["score"] for x in rs), "answered": all(x["outcome"] == "answered" for x in rs)}
        if r.get("pair"):
            it["consistent"] = r.get("canon") is not None and all(x.get("canon") == r.get("canon") for x in rs)
        out[iid] = it
    return out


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
            cs = [cs[pick.randrange(len(cs))] for _ in cs]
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


def _roll(means, k=0, weights=None):
    """-> scores on 0 to 100 by node: (tier, module, level), (tier, module), (tier,) and () for the headline.
    A module is the mean of its levels, a tier the mean of its modules, the headline the weighted mean of the tiers."""
    out = {key: 100 * v[k] for key, v in means.items()}
    for depth in (2, 1):
        up = {}
        for key, v in list(out.items()):
            if len(key) == depth + 1:
                up.setdefault(key[:depth], []).append(v)
        out.update({key: sum(v) / len(v) for key, v in up.items()})
    w = tier_weights(out, weights)
    out[()] = sum(w[t] * out[(t,)] for t in w)
    return out


def _ci(values):
    v = sorted(values)
    return [round(v[int(0.025 * (len(v) - 1))], 2), round(v[int(round(0.975 * (len(v) - 1)))], 2)]


def _boot(clusters, resamples, seed):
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
            short = name.removeprefix("/".join(str(k) for k in key[1:]) + "/")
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


def summarize(rows, resamples=None, seed=None, weights=None):
    """Summary for one result file: headline, score tree, intervals, outcomes, tokens, cost, time."""
    resamples = resamples or CONFIG["bootstrap"]["resamples"]
    seed = CONFIG["bootstrap"]["seed"] if seed is None else seed
    its = items(rows)
    cl = _clusters([its]) if its else {}
    point = _roll(_means(cl), 0, weights)
    answered = {i: it for i, it in its.items() if it["answered"]}
    only = _roll(_means(_clusters([answered])), 0, weights) if answered else {}
    reps = [_roll(m, 0, weights) for m in _boot(cl, resamples, seed)] if cl else []
    tree = _tree(its, point, only, reps, weights) if its else None
    rs = list(rows.values())
    usage = [r.get("usage") or {} for r in rs]

    def mean(key):
        v = [u[key] for u in usage if isinstance(u.get(key), (int, float))]
        return round(sum(v) / len(v), 1) if v else None

    def count(key):
        return {str(v): sum(r.get(key) == v for r in rs) for v in sorted({r.get(key) for r in rs if r.get(key)})}

    paired = [i for i in its.values() if "consistent" in i]
    first = rs[0] if rs else {}
    return {
        "model": first.get("model"), "served_model": first.get("served_model"), "served_provider": first.get("served_provider"),
        "spec_version": first.get("spec_version"),
        "headline": round(point[()], 2), "headline_ci": _ci([r[()] for r in reps]) if reps else None,
        "no_answer_rate": tree and tree["no_answer_rate"], "answered_only": tree and tree["answered_only"],
        "tier_weights": {t: round(v, 4) for t, v in tier_weights(point, weights).items()}, "sensitivity": _sensitivity(point, reps),
        "tree": tree, "themes": _themes(its, resamples, seed), "items": len(its), "requests": len(rs),
        "outcomes": {o: sum(r["outcome"] == o for r in rs) for o in OUTCOMES}, "causes": count("cause"),
        "reasoning_available": count("reasoning_available"),
        "truncation_rate": round(sum(r["outcome"] == "truncated" for r in rs) / len(rs), 4) if rs else None,
        "tokens_per_request": {"prompt": mean("prompt_tokens"), "completion": mean("completion_tokens")},
        "cost_usd": round(sum(r.get("cost") or 0 for r in rs), 6),
        "seconds_total": round(sum(r.get("seconds") or 0 for r in rs), 1),
        "calibration": calibration(rs),
        "paired_items_consistent": round(sum(i["consistent"] for i in paired) / len(paired), 4) if paired else None,
        "bootstrap": {"resamples": resamples, "seed": seed, "unit": "scenario within tier, module and level", "interval": "95% percentile"},
    }


def compare(rows_a, rows_b, resamples=None, seed=None, weights=None):
    """Paired difference in headline (a minus b) on the items both files have, with the same scenarios resampled for both."""
    resamples = resamples or CONFIG["bootstrap"]["resamples"]
    seed = CONFIG["bootstrap"]["seed"] if seed is None else seed
    a, b = items(rows_a), items(rows_b)
    if not set(a) & set(b):
        return {"diff": None, "ci": None, "items": 0, "separable": False}
    cl = _clusters([a, b])
    diff = lambda m: _roll(m, 0, weights)[()] - _roll(m, 1, weights)[()]
    ci = _ci([diff(m) for m in _boot(cl, resamples, seed)])
    return {"diff": round(diff(_means(cl)), 2), "ci": ci, "items": sum(c[0] for cs in cl.values() for c in cs),
            "separable": not ci[0] <= 0 <= ci[1]}


def rank(models, resamples=None, seed=None, weights=None):
    """models: {name: rows}. Sorted by headline; each row carries the paired comparison with the model ranked next."""
    sums = {name: summarize(rows, resamples, seed, weights) for name, rows in models.items()}
    order = sorted(models, key=lambda n: (-sums[n]["headline"], n))
    table = []
    for i, name in enumerate(order):
        nxt = order[i + 1] if i + 1 < len(order) else None
        table.append({"rank": i + 1, "model": name, "headline": sums[name]["headline"], "ci": sums[name]["headline_ci"],
                      "next": nxt, "vs_next": compare(models[name], models[nxt], resamples, seed, weights) if nxt else None})
    return table, sums


def render(table, sums):
    out = ["rank  headline  95% interval      model  (paired difference from the model ranked next)"]
    for row in table:
        v = row["vs_next"]
        note = "" if not v else (f"  +{v['diff']} {v['ci']} over {row['next']}" + ("" if v["separable"] else "  NOT SEPARABLE from next"))
        out.append(f"{row['rank']:>4}  {row['headline']:>8.2f}  {str(row['ci']):<16}  {row['model']}{note}")
    for name, s in sums.items():
        out.append(f"\n{name}: headline {s['headline']} {s['headline_ci']}; no-answer rate {s['no_answer_rate']}; answered-only score {s['answered_only']}; "
                   f"items {s['items']}; outcomes {s['outcomes']}; completion tokens per request {s['tokens_per_request']['completion']}; "
                   f"cost {s['cost_usd']} USD; seconds {s['seconds_total']}; calibration error {s['calibration']['expected_calibration_error']} (not part of the headline)")
        out.append(f"  {'score':>25} {'95% interval':<16} {'no answer':>9} {'answered only':>13} | by level")
        for t, tier in (s["tree"] or {"children": {}})["children"].items():
            out.append(f"  {t:<18} {tier['score']:>6.2f} {str(tier['ci']):<16} {tier['no_answer_rate']:>9} {str(tier['answered_only']):>13} | weight {s['tier_weights'][t]}")
            for m, d in tier["children"].items():
                lv = "  ".join(f"{k}: {x['score']} {x['ci']}" for k, x in d["children"].items())
                out.append(f"    {m:<16} {d['score']:>6.2f} {str(d['ci']):<16} {d['no_answer_rate']:>9} {str(d['answered_only']):>13} | {lv}")
        for t, d in s["themes"].items():
            out.append(f"  theme {t:<18} {d['score']:>6.2f} {str(d['ci']):<16} {d['no_answer_rate']:>9} {str(d['answered_only']):>13} | items {d['items']}")
        for row in s["sensitivity"]:
            out.append(f"  with tier weights {row['weights']}: headline {row['headline']} {row['ci']}")
    return "\n".join(out)


def baselines(seeds=20):
    """{question type: {level: {baseline: mean score 0-100}}} for the Dilemmas tier, over fresh seeds. do_nothing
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
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*", help="result files written by civicreason.run")
    ap.add_argument("--out", help="write the summary JSON (with the score tree) here")
    ap.add_argument("--tier-weights", help="weight of each tier in the headline, as tier=weight,tier=weight (default: every module or question type counts the same)")
    ap.add_argument("--baselines", nargs="?", type=int, const=20, metavar="SEEDS", help="print what the no-reasoning baselines score on the Dilemmas tier")
    args = ap.parse_args(argv)
    if args.baselines:
        table = baselines(args.baselines)
        kinds = ("do_nothing", "random", "greedy")
        print(f"baseline scores, 0 to 100, mean over {args.baselines} seeds; - where a question type has no such baseline")
        print(f"{'question type':<14}{'level':>6}" + "".join(f"{k:>12}" for k in kinds))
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
    models = {Path(f).stem: load(f) for f in args.files}
    table, sums = rank(models, weights=weights)
    print(render(table, sums))
    if args.out:
        Path(args.out).write_text(json.dumps({"spec_version": CONFIG["spec_version"], "rank": table, "models": sums}, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
