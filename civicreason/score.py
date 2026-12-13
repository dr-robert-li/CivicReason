"""CivicReason scorer: outcomes, module and headline scores, clustered bootstrap intervals, paired comparison, ranks.

    python -m civicreason.score results/*.jsonl [--out summary.json]
    python -m civicreason.score --baselines [N]      what answering without reasoning scores, over N seeds

Reads the per-item files written by civicreason.run. Standard library only; makes no requests of any kind.
Scores are on 0 to 100. Nothing here states a threshold or a verdict.
"""
import argparse
import importlib
import json
import random
import re
import sys
from pathlib import Path

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
OUTCOMES = ("correct", "partial", "wrong", "no_answer", "truncated", "error")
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
    rs = [r for r in rows if r.get("outcome") != "error"]
    known = [(r["confidence"], r["score"] >= 1) for r in rs if r.get("confidence") is not None]
    bins = {}
    for c, ok in known:
        bins.setdefault(min(int(c // 10), 9), []).append((c, ok))
    ece = sum(abs(sum(c for c, _ in b) / len(b) - 100 * sum(ok for _, ok in b) / len(b)) * len(b) for b in bins.values()) / len(known) if known else None
    return {"expected_calibration_error": round(ece, 2) if known else None, "with_confidence": len(known), "without_confidence": len(rs) - len(known),
            "mean_confidence": round(sum(c for c, _ in known) / len(known), 2) if known else None,
            "share_correct": round(100 * sum(ok for _, ok in known) / len(known), 2) if known else None}


def classify(content, finish_reason, score_fn, error=None):
    """-> (final answer or None, outcome, score in [0, 1])."""
    if error:
        return None, "error", 0.0
    answer = final_line(content)
    if answer is None:
        return None, "truncated" if finish_reason == "length" else "no_answer", 0.0
    try:
        s = min(1.0, max(0.0, float(score_fn(answer))))
    except Exception:  # a malformed answer must never stop a run that takes days; it scores 0
        s = 0.0
    return answer, "correct" if s >= 1 else "partial" if s > 0 else "wrong", s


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
    """Scored items by id. A paired item (two copies of one scenario) gets the lower of its two copies' scores,
    so it scores 1 only when both copies are fully right."""
    groups = {}
    for r in rows.values():
        groups.setdefault(r.get("pair") or r["id"], []).append(r)
    out = {}
    for iid, rs in groups.items():
        r = rs[0]
        it = {"module": r["module"], "level": r["level"], "scenario": r["scenario"], "tier": r.get("tier") or "foundations", "theme": r.get("theme")}
        if r.get("pair"):
            if len(rs) < 2:
                continue  # the other copy has not been run yet
            it["score"] = min(x["score"] for x in rs)
            it["consistent"] = rs[0].get("canon") is not None and all(x.get("canon") == rs[0].get("canon") for x in rs)
        else:
            it["score"] = r["score"]
        out[iid] = it
    return out


def _clusters(series):
    """series: list of item dicts sharing ids -> {(module, level): [(n, sum_0, sum_1, ...) per scenario]}."""
    acc = {}
    for iid in sorted(set.intersection(*(set(s) for s in series))):
        it = series[0][iid]
        c = acc.setdefault((it["module"], it["level"]), {}).setdefault(it["scenario"], [0] + [0.0] * len(series))
        c[0] += 1
        for k, s in enumerate(series):
            c[k + 1] += s[iid]["score"]
    return {key: [tuple(c) for _, c in sorted(sc.items())] for key, sc in acc.items()}


def _means(clusters, pick=None):
    """{(module, level): [mean per series]} for the scenarios as given, or for one bootstrap resample of them."""
    out = {}
    for key in sorted(clusters):
        cs = clusters[key]
        if pick:
            cs = [cs[pick.randrange(len(cs))] for _ in cs]
        n = sum(c[0] for c in cs)
        out[key] = [sum(c[k] for c in cs) / n for k in range(1, len(cs[0]))]
    return out


def _roll(means, k=0, tier_of=None):
    """-> (headline, {module: score}, {(module, level): score}, {tier: score}), all 0 to 100. Module = mean over
    its levels; tier = mean over its modules; headline = mean of the tiers present, by the weights in the config."""
    levels = {key: 100 * v[k] for key, v in means.items()}
    mods, tiers = {}, {}
    for (m, _), v in levels.items():
        mods.setdefault(m, []).append(v)
    mods = {m: sum(v) / len(v) for m, v in mods.items()}
    for m, v in mods.items():
        tiers.setdefault((tier_of or {}).get(m, "foundations"), []).append(v)
    tiers = {t: sum(v) / len(v) for t, v in tiers.items()}
    weight = {t: CONFIG["tiers"].get(t, {}).get("weight", 1) for t in tiers}
    return (sum(weight[t] * v for t, v in tiers.items()) / sum(weight.values()) if tiers else 0.0), mods, levels, tiers


def _tier_of(its):
    return {i["module"]: i["tier"] for i in its.values()}


def _ci(values):
    v = sorted(values)
    return [round(v[int(0.025 * (len(v) - 1))], 2), round(v[int(round(0.975 * (len(v) - 1)))], 2)]


def _boot(clusters, resamples, seed):
    rng = random.Random(seed)
    return [_means(clusters, rng) for _ in range(resamples)]


def summarize(rows, resamples=None, seed=None):
    """Summary for one result file: headline, modules, levels, intervals, outcomes, tokens, time."""
    resamples = resamples or CONFIG["bootstrap"]["resamples"]
    seed = CONFIG["bootstrap"]["seed"] if seed is None else seed
    its = items(rows)
    cl = _clusters([its]) if its else {}
    tier_of = _tier_of(its)
    head, mods, levels, tiers = _roll(_means(cl), 0, tier_of)
    reps = [_roll(m, 0, tier_of) for m in _boot(cl, resamples, seed)] if cl else []
    themes = {}
    for i in its.values():
        if i["theme"]:
            themes.setdefault(i["theme"], []).append(i["score"])
    modules = {}
    for m in sorted(mods):
        modules[m] = {"tier": tier_of[m], "score": round(mods[m], 2), "ci": _ci([r[1][m] for r in reps]), "levels": {}}
        for (mm, lv) in sorted(levels):
            if mm == m:
                modules[m]["levels"][str(lv)] = {
                    "score": round(levels[(mm, lv)], 2), "ci": _ci([r[2][(mm, lv)] for r in reps]),
                    "items": sum(c[0] for c in cl[(mm, lv)]), "scenarios": len(cl[(mm, lv)])}
    rs = list(rows.values())
    usage = [r.get("usage") or {} for r in rs]

    def mean(key):
        v = [u[key] for u in usage if isinstance(u.get(key), (int, float))]
        return round(sum(v) / len(v), 1) if v else None

    paired = [i for i in its.values() if "consistent" in i]
    first = rs[0] if rs else {}
    return {
        "model": first.get("model"), "served_model": first.get("served_model"), "spec_version": first.get("spec_version"),
        "headline": round(head, 2), "headline_ci": _ci([r[0] for r in reps]) if reps else None,
        "tiers": {t: {"score": round(v, 2), "ci": _ci([r[3][t] for r in reps]), "weight": CONFIG["tiers"].get(t, {}).get("weight", 1)} for t, v in sorted(tiers.items())},
        "modules": modules, "items": len(its), "requests": len(rs),
        # ponytail: themes get a plain mean over their items and no interval; add one when a theme is compared across models
        "themes": {t: {"score": round(100 * sum(v) / len(v), 2), "items": len(v)} for t, v in sorted(themes.items())},
        "outcomes": {o: sum(r["outcome"] == o for r in rs) for o in OUTCOMES},
        "truncation_rate": round(sum(r["outcome"] == "truncated" for r in rs) / len(rs), 4) if rs else None,
        "tokens_per_request": {"prompt": mean("prompt_tokens"), "completion": mean("completion_tokens")},
        "seconds_total": round(sum(r.get("seconds") or 0 for r in rs), 1),
        "calibration": calibration(rs),
        "paired_items_consistent": round(sum(i["consistent"] for i in paired) / len(paired), 4) if paired else None,
        "bootstrap": {"resamples": resamples, "seed": seed, "unit": "scenario within module and level", "interval": "95% percentile"},
    }


def compare(rows_a, rows_b, resamples=None, seed=None):
    """Paired difference in headline (a minus b) on the items both files have, with the same scenarios resampled for both."""
    resamples = resamples or CONFIG["bootstrap"]["resamples"]
    seed = CONFIG["bootstrap"]["seed"] if seed is None else seed
    a, b = items(rows_a), items(rows_b)
    if not set(a) & set(b):
        return {"diff": None, "ci": None, "items": 0, "separable": False}
    cl = _clusters([a, b])
    tier_of = _tier_of(a)
    diff = lambda m: _roll(m, 0, tier_of)[0] - _roll(m, 1, tier_of)[0]
    ci = _ci([diff(m) for m in _boot(cl, resamples, seed)])
    return {"diff": round(diff(_means(cl)), 2), "ci": ci, "items": sum(c[0] for cs in cl.values() for c in cs),
            "separable": not ci[0] <= 0 <= ci[1]}


def rank(models, resamples=None, seed=None):
    """models: {name: rows}. Sorted by headline; each row carries the paired comparison with the model ranked next."""
    sums = {name: summarize(rows, resamples, seed) for name, rows in models.items()}
    order = sorted(models, key=lambda n: (-sums[n]["headline"], n))
    table = []
    for i, name in enumerate(order):
        nxt = order[i + 1] if i + 1 < len(order) else None
        table.append({"rank": i + 1, "model": name, "headline": sums[name]["headline"], "ci": sums[name]["headline_ci"],
                      "next": nxt, "vs_next": compare(models[name], models[nxt], resamples, seed) if nxt else None})
    return table, sums


def render(table, sums):
    out = ["rank  headline  95% interval      model  (paired difference from the model ranked next)"]
    for row in table:
        v = row["vs_next"]
        note = "" if not v else (f"  +{v['diff']} {v['ci']} over {row['next']}" + ("" if v["separable"] else "  NOT SEPARABLE from next"))
        out.append(f"{row['rank']:>4}  {row['headline']:>8.2f}  {str(row['ci']):<16}  {row['model']}{note}")
    for name, s in sums.items():
        out.append(f"\n{name}: headline {s['headline']} {s['headline_ci']}; items {s['items']}; outcomes {s['outcomes']}; "
                   f"completion tokens per request {s['tokens_per_request']['completion']}; seconds {s['seconds_total']}; "
                   f"calibration error {s['calibration']['expected_calibration_error']} (not part of the headline)")
        for t, d in s["tiers"].items():
            out.append(f"  tier {t:<13} {d['score']:>6.2f} {str(d['ci']):<16} | weight {d['weight']}")
        for m, d in s["modules"].items():
            lv = "  ".join(f"{k}: {x['score']} {x['ci']}" for k, x in d["levels"].items())
            out.append(f"  {m:<18} {d['score']:>6.2f} {str(d['ci']):<16} | {lv}")
        if s["themes"]:
            out.append("  by theme: " + "  ".join(f"{t} {d['score']}" for t, d in s["themes"].items()))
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
    ap.add_argument("--out", help="write the summary JSON here")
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
    models = {Path(f).stem: load(f) for f in args.files}
    table, sums = rank(models)
    print(render(table, sums))
    if args.out:
        Path(args.out).write_text(json.dumps({"spec_version": CONFIG["spec_version"], "rank": table, "models": sums}, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
