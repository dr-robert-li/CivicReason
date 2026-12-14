"""Stage 0 of the Dilemmas search item: what the generator makes, measured without any model call.

    python -m civicreason.dilemmas.stage0 --level 8 --band lead --accepted 200 --out FILE.jsonl [--workers 4]

Attempts are numbered 0, 1, 2, ... and attempt k of a (level, band, seed) is always the same draw, whatever the
number of workers. Three files: FILE.jsonl has one line per kept item (seed, attempt, instance, key, record,
times); FILE.draws.jsonl has one short line per attempt, kept or not; FILE.summary.json is computed from those two.
Running again with the same FILE continues after the last attempt on disk. Times are wall-clock and are the only
part that differs between two runs.
"""
import argparse
import json
import math
import multiprocessing
import time
from collections import Counter
from pathlib import Path

from civicreason.common import rng_for
from civicreason.dilemmas import cover


def attempt(job):
    """One numbered draw -> (its short line, the item or None)."""
    level, band, seed, k, params = job
    trace, t = {}, time.perf_counter()
    item = cover.draw(rng_for(f"dilemmas/cover/{band}", level, seed, k), level, band, params, trace=trace)
    line = {"attempt": k, "reasons": trace["reasons"], "seconds": {"draw": time.perf_counter() - t, **trace["seconds"]}}
    if "cost" in trace:  # the draw reached the exact search
        line.update({k: trace[k] for k in ("cost", "ties", "gap", "near", "forced", "excluded", "lead")}, size=len(trace["best"]),
                    nodes=sum(trace["nodes"].values()), is_ref=trace["best"] in trace["refs"], fractional=trace["lp"]["fractional"],
                    inside=max(len(set(trace["best"]) & set(r)) for r in trace["refs"]) / len(trace["best"]),
                    hits=[h["name"] for h in trace["heuristics"] if h["distance"] == 0])
    if item:
        item = {"seed": seed, "attempt": k, "reference": trace["refs"][0], **item, "seconds": line["seconds"]}
    return line, item


def _lines(path):
    """The complete lines of a JSON-lines file; a last line cut off by a dropped session is left out."""
    out = []
    for text in path.read_text().splitlines() if path.exists() else []:
        try:
            out.append(json.loads(text))
        except ValueError:
            break
    return out


def _spread(values):
    """Count, least, median, 90th percentile and greatest of a list of numbers."""
    v = sorted(x for x in values if x is not None)
    at = lambda q: v[max(0, math.ceil(q * len(v)) - 1)]
    return {"n": len(v), "min": v[0], "median": at(0.5), "p90": at(0.9), "max": v[-1]} if v else {"n": 0}


def summary(items, draws, level, band, params=cover.PARAMS):
    """The stage 0 report of one (level, band), from the kept items and the short lines of every attempt."""
    p = params[level]
    first = Counter(d["reasons"][0] for d in draws if d["reasons"])
    solved = [d for d in draws if "cost" in d]
    kept = [d for d in draws if not d["reasons"]]
    share = lambda count, of: round(count / len(of), 4) if of else None
    # Poisson picture of the report: N minimal sets spread evenly over the whole costs within near_pct of the cheapest
    poisson = [1 - math.exp(-(d["near"] - 1) / (p["near_pct"] * d["cost"] / 100 + 1)) for d in solved]
    about = lambda rows: {k: _spread(d[k] for d in rows) for k in ("near", "gap", "size", "forced", "excluded", "lead", "nodes", "fractional")} | {
        "menu": _spread(p["measures"] - d["forced"] - d["excluded"] for d in rows),
        "menus": {str(k): count for k, count in sorted(Counter(p["measures"] - d["forced"] - d["excluded"] for d in rows).items())},
        "is_ref": share(sum(d["is_ref"] for d in rows), rows),  # the optimum is a reference subset
        "inside_ref": round(sum(d["inside"] for d in rows) / len(rows), 4) if rows else None,  # mean share of the optimum inside one
        "hit_any": share(sum(bool(d["hits"]) for d in rows), rows),
        "hit": {name: share(count, rows) for name, count in sorted(Counter(h for d in rows for h in d["hits"]).items())},
        "size_in_band": share(sum(p["size"][band][0] <= d["size"] <= p["size"][band][1] for d in rows), rows),
        "sizes": {str(k): count for k, count in sorted(Counter(d["size"] for d in rows).items())}}
    clock = lambda rows, key: _spread(d["seconds"].get(key) for d in rows)
    ref = share(sum(d["is_ref"] for d in kept), kept)
    return {"level": level, "band": band, "params": p, "attempts": len(draws), "accepted": len(items),
            "acceptance": share(len(items), draws),
            "rejected_first": {r: [first[r], share(first[r], draws)] for r in cover.REASONS if first[r]},
            # every failed gate of the stage that rejected, so a gate behind another one is still counted
            "failed_any": {r: sum(r in d["reasons"] for d in draws) for r in cover.REASONS if any(r in d["reasons"] for d in draws)},
            "reached_search": len(solved),
            "tie_rate": share(sum(d["ties"] != 1 for d in solved), solved),
            "tie_rate_poisson": round(sum(poisson) / len(poisson), 4) if poisson else None,
            "before_gates": about(solved), "kept": about(kept),
            "ref_share": ref, "ref_share_cap": p["ref_share"], "ref_share_over_cap": ref is not None and ref > p["ref_share"],
            "seconds": {"per_draw": clock(draws, "draw"), "per_kept": clock(kept, "draw"), "solve": clock(solved, "solve"),
                        "check": clock(kept, "check"), "lp": clock(draws, "lp"), "portfolio": clock(draws, "portfolio")}}


def run(level, band, accepted, out, workers=4, seed=0, limit=100000, params=cover.PARAMS):
    """Draw until `accepted` items are kept or `limit` attempts are made, continuing from what is on disk -> summary."""
    out = Path(out)
    side = out.with_suffix(".draws.jsonl")
    draws = _lines(side)
    done = draws[-1]["attempt"] + 1 if draws else 0
    items = [i for i in _lines(out) if i["attempt"] < done]  # an item is written before its short line
    for path, rows in ((out, items), (side, draws)):  # leave no half-written line behind
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    pool = multiprocessing.get_context("fork").Pool(workers) if workers > 1 else None
    with open(out, "a") as kept, open(side, "a") as short:
        while len(items) < accepted and done < limit:
            jobs = [(level, band, seed, k, params) for k in range(done, min(limit, done + 4 * workers))]
            for line, item in pool.map(attempt, jobs, 1) if pool else map(attempt, jobs):
                if item:
                    items.append(item)
                    kept.write(json.dumps(item) + "\n")
                    kept.flush()
                    print(f"level {level} {band}: {len(items)} kept in {line['attempt'] + 1} attempts", flush=True)
                draws.append(line)
                short.write(json.dumps(line) + "\n")
                short.flush()
                done = line["attempt"] + 1
                if len(items) >= accepted:
                    break
    if pool:
        pool.terminate()
    report = summary(items, draws, level, band, params)
    out.with_suffix(".summary.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--level", type=int, required=True, choices=sorted(cover.PARAMS))
    ap.add_argument("--band", default="lead", choices=["lead", "contrast"])
    ap.add_argument("--accepted", type=int, default=200)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--limit", type=int, default=100000, help="most attempts to make")
    ap.add_argument("--option", choices=sorted(cover.OPTIONS), help="a named change to the recipe")
    a = ap.parse_args(argv)
    report = run(a.level, a.band, a.accepted, a.out, a.workers, a.seed, a.limit, cover.option(a.option) if a.option else cover.PARAMS)
    print(json.dumps({k: v for k, v in report.items() if k != "params"}, indent=1))


if __name__ == "__main__":
    main()
