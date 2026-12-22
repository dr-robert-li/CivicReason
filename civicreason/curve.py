"""Calibration check: does a question type's score by level follow the target curve of each anchor model?

    python -m civicreason.curve low=llama.jsonl low=gemma.jsonl mid=oss.jsonl high=astra.jsonl [--question 1] [--strict]

An anchor is a tier of model (low, mid, high); its target is one band of scores per level (config.json, "calibration").
Several files under one anchor are pooled. For every question type and level in the files the table has the score
(mean over scenarios of the mean of the scenario's questions, as in the score tree), its 95% interval (Wilson where
every scenario is right or wrong, otherwise a bootstrap over scenarios), the band, and a verdict: `in` when the score
is in the band, `near` when only the interval reaches it, `off` when not even the interval does. --question keeps one
question of each scenario (0 or 1). The exit code is 1 if any cell is off, or with --strict if any is not `in`.
"""
import argparse
import random
import re
import sys

from civicreason import score

TARGETS = score.CONFIG["calibration"]


def cells(rows, question=None):
    """{(module, level): [score of each scenario, 0 to 1]} from result rows by id."""
    if question is not None:
        rows = {i: r for i, r in rows.items() if re.match(rf"q{question}", i.rsplit("/", 1)[-1])}
    by = {}
    for it in score.items(rows).values():
        by.setdefault((it["module"], it["level"]), {}).setdefault(it["scenario"], []).append(it["score"])
    return {key: [sum(v) / len(v) for v in sc.values()] for key, sc in by.items()}


def interval(marks, seed=0):
    if all(m in (0, 1) for m in marks):
        return score.wilson(sum(marks), len(marks))
    rng = random.Random(seed)
    return score._ci([100 * sum(rng.choices(marks, k=len(marks))) / len(marks) for _ in range(2000)])


def verdict(marks, band):
    mean, (lo, hi) = 100 * sum(marks) / len(marks), interval(marks)
    return "in" if band[0] <= mean <= band[1] else "near" if lo <= band[1] and hi >= band[0] else "off"


def table(files, question=None):
    """One row per anchor, question type and level: {"anchor", "module", "level", "n", "score", "ci", "band", "verdict"}."""
    out = []
    for anchor in TARGETS:
        rows = {}
        for path in files.get(anchor, []):
            rows.update({f"{path}:{i}": dict(r, id=f"{path}:{i}", scenario=f"{path}:{r['scenario']}", pair=r.get("pair") and f"{path}:{r['pair']}") for i, r in score.load(path).items()})
        for (module, level), marks in sorted(cells(rows, question).items()):
            band = TARGETS[anchor][level - 1]
            out.append({"anchor": anchor, "module": module, "level": level, "n": len(marks), "score": round(100 * sum(marks) / len(marks), 1),
                        "ci": [round(x, 1) for x in interval(marks)], "band": band, "verdict": verdict(marks, band)})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+", help="anchor=results.jsonl, anchor one of " + ", ".join(TARGETS))
    ap.add_argument("--question", type=int, choices=(0, 1))
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    files = {}
    for f in args.files:
        anchor, _, path = f.partition("=")
        if anchor not in TARGETS or not path:
            ap.error(f"{f}: write it as anchor=file, anchor one of {', '.join(TARGETS)}")
        files.setdefault(anchor, []).append(path)
    rows = table(files, args.question)
    for module in sorted({r["module"] for r in rows}):
        print(f"\n{module}" + ("" if args.question is None else f", question {args.question} alone"))
        for anchor in TARGETS:
            mine = {r["level"]: r for r in rows if r["module"] == module and r["anchor"] == anchor}
            if mine:
                print(f"  {anchor:5}" + "".join(f" {mine[lv]['score']:5.0f} {mine[lv]['verdict']:4}" if lv in mine else "     -     " for lv in range(1, 11)))
                print("  band " + "".join(f" {TARGETS[anchor][lv - 1][0]:3d}-{TARGETS[anchor][lv - 1][1]:<3d}   " for lv in range(1, 11)))
                print("  n    " + "".join(f" {mine[lv]['n']:5d}     " if lv in mine else "     -     " for lv in range(1, 11)))
    bad = [r for r in rows if r["verdict"] == "off" or (args.strict and r["verdict"] != "in")]
    print(f"\n{len(rows)} cells: {sum(r['verdict'] == 'in' for r in rows)} in, {sum(r['verdict'] == 'near' for r in rows)} near, {sum(r['verdict'] == 'off' for r in rows)} off")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
