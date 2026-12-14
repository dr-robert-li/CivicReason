"""audit: does anything on the surface of an accepted covering item give away which measures are in the answer?

Three audits over a batch of accepted items, none of which calls a model. An item is
`{"inst": inst, "best": [...], "reference": [...] (optional), "record": {...} (optional)}`; the three keys may
also sit under "record". `battery` compares members of the answer with non-members on each surface feature of a
measure. `reference_share` asks how often the answer is the subset the needs were computed from. `classifier`
trains a small model on the features and reports how often a reader of surface features alone rebuilds the
answer. `report` bundles the three; `python -m civicreason.dilemmas.audit FILE.jsonl` prints them and writes
FILE.audit.json.

The statistic throughout is the area under the ROC curve inside one item: the probability that a random member has
a higher value than a random non-member, ties counting a half, so 0.5 is no signal and below 0.5 means members
have the lower values. It is averaged over items and its interval is a bootstrap over items, so that differences
between items (menu size, price level) cannot produce a signal. It uses order only: a feature and its rank inside
the menu get the same number, as do the two forms of row position, and a signal that is not monotone (members at
both ends of the table, say) is not seen by it.
"""
import json
import math
import random
import sys
from operator import mul
from pathlib import Path
from statistics import NormalDist

# One row per surface feature of a measure. "rivals" counts the other measures on its two figures (one that shares
# both counts twice), "need" adds the needs of its two figures, "top_need" is 1 when it touches a figure with the
# greatest need, and "noise" is what is left of the cost after a straight-line fit on total amount over the menu,
# which a reader can compute.
FEATURES = ["cost", "cost_rank", "amount", "efficiency", "efficiency_rank", "row", "row_norm", "last_digit", "noise",
            "amount_max", "amount_min", "rivals", "need", "top_need"]
# Features that should carry nothing by construction, judged at the tight threshold. The last digit is only that while
# the noise carries nothing: with a fixed charge and a rate that are multiples of 10 it is the noise modulo 10, and
# about a third of any signal in the noise shows in it (noise AUC 0.44 gives last-digit AUC 0.48).
NOTHING = ("row", "row_norm", "last_digit")
NOTE = ("A per-measure AUC well above 0.5 is expected (an answer tends to hold efficient measures) and is not by itself "
        "a failure. The items are sound when the exact-recovery rate of the answers built from surface features stays near zero.")


def _rank(xs):
    """Place of each value among xs, 0 for the smallest; equal values share the mean of their places."""
    order = sorted(range(len(xs)), key=xs.__getitem__)
    out, i = [0.0] * len(xs), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2
        i = j + 1
    return out


def features(inst):
    """The surface features of every measure of an instance: one list of values per name in FEATURES, in that order."""
    cost, moves, need = inst["cost"], inst["moves"], inst["need"]
    n = len(cost)
    amount = [a + b for (_, a), (_, b) in moves]
    eff = [c / t for c, t in zip(cost, amount)]
    touch = [0] * len(need)
    for (f, _), (g, _) in moves:
        touch[f] += 1
        touch[g] += 1
    mc, mt = sum(cost) / n, sum(amount) / n
    spread = sum((t - mt) ** 2 for t in amount)
    slope = sum((t - mt) * (c - mc) for t, c in zip(amount, cost)) / spread if spread else 0.0
    out = {
        "cost": cost, "cost_rank": _rank(cost), "amount": amount, "efficiency": eff, "efficiency_rank": _rank(eff),
        "row": list(range(n)), "row_norm": [i / max(n - 1, 1) for i in range(n)], "last_digit": [c % 10 for c in cost],
        "noise": [c - mc - slope * (t - mt) for t, c in zip(amount, cost)],
        "amount_max": [max(a, b) for (_, a), (_, b) in moves], "amount_min": [min(a, b) for (_, a), (_, b) in moves],
        "rivals": [touch[f] + touch[g] - 2 for (f, _), (g, _) in moves],
        "need": [need[f] + need[g] for (f, _), (g, _) in moves],
        "top_need": [int(max(need) in (need[f], need[g])) for (f, _), (g, _) in moves],
    }
    return [out[name] for name in FEATURES]


def _auc(xs, pos, neg):
    """Probability that a value of xs at an index in pos exceeds one at an index in neg, ties counting a half."""
    r = _rank([xs[i] for i in pos] + [xs[i] for i in neg])
    k = len(pos)
    return (sum(r[:k]) - k * (k - 1) / 2) / (k * len(neg))


def _aucs(items, split):
    """Per item, the AUC of every feature between the two groups `split(item)` returns; None where a group is empty."""
    out = []
    for it in items:
        pos, neg = split(it)
        out.append([_auc(col, pos, neg) for col in features(it["inst"])] if pos and neg else None)
    return out


def _members(it):
    inside = set(it["best"])
    return sorted(inside), [i for i in range(len(it["inst"]["cost"])) if i not in inside]


def _interval(vals, seed, boot, level):
    """Mean of vals with a percentile bootstrap interval, resampling whole items."""
    n, rng = len(vals), random.Random(seed)
    means = sorted(sum(rng.choices(vals, k=n)) / n for _ in range(boot))
    tail = (1 - level) / 2
    return sum(vals) / n, means[int(tail * boot)], means[max(math.ceil((1 - tail) * boot) - 1, 0)]


def _wilson(k, n, level=0.95):
    """Wilson interval for k successes in n."""
    if not n:
        return 0.0, 1.0
    z = NormalDist().inv_cdf((1 + level) / 2)
    p, d = k / n, 1 + z * z / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max((p + z * z / (2 * n)) / d - half, 0.0), min((p + z * z / (2 * n)) / d + half, 1.0)


def _rows(per_item, tight, loose, nothing, seed, boot, level):
    """One row per feature: mean AUC over items, its interval, and a verdict against the feature's threshold.

    "signal": the interval excludes 0.5 and the AUC is at least the threshold away from it. "clear": the whole
    interval lies within the threshold of 0.5. "unresolved": neither, which with few items means too few to tell.
    """
    per_item = [a for a in per_item if a is not None]
    rows = []
    for j, name in enumerate(FEATURES):
        limit = tight if name in nothing else loose
        row = {"feature": name, "group": "nothing" if name in nothing else "expected", "items": len(per_item), "threshold": limit}
        if per_item:
            auc, lo, hi = _interval([a[j] for a in per_item], f"{seed}/{name}", boot, level)
            verdict = ("signal" if (lo > 0.5 or hi < 0.5) and abs(auc - 0.5) >= limit
                       else "clear" if 0.5 - limit <= lo and hi <= 0.5 + limit else "unresolved")
            row.update(auc=round(auc, 4), lo=round(lo, 4), hi=round(hi, 4), verdict=verdict)
        rows.append(row)
    return rows


def _flat(items):
    """Items with "inst", "best" and "reference" at the top level, whichever layout they came in."""
    return [_item(it, f"item {i}") for i, it in enumerate(items)]


def _item(obj, where):
    rec = obj.get("record") if isinstance(obj.get("record"), dict) else {}
    out = {}
    for key in ("inst", "best"):
        if obj.get(key) is None and rec.get(key) is None:
            raise ValueError(f"{where}: no \"{key}\" at the top level or under \"record\"")
        out[key] = obj[key] if obj.get(key) is not None else rec[key]
    for key in ("cost", "moves", "need"):
        if key not in out["inst"]:
            raise ValueError(f"{where}: the instance has no \"{key}\"")
    out["reference"] = obj["reference"] if obj.get("reference") is not None else rec.get("reference")
    return out


def battery(items, tight=0.02, loose=0.15, nothing=NOTHING, seed=0, boot=1000, level=0.95):
    """The signature battery: for each surface feature, members of the answer against non-members.

    Every feature is reported. Those named in `nothing` should carry no information by construction and are judged
    at `tight`; the rest carry some legitimately and are judged at `loose`. Both thresholds are distances of the AUC
    from 0.5 and their starting values are judgement, not taken from any source: 0.02 is about the half-width of the
    interval at 200 to 300 items (a "clear" at it needs about 2,000), and 0.15 is wide enough that on honest answers of unfiltered random instances of 12 to 16
    measures only the need of a measure's figures crosses it (see `baseline` in tests/test_audit.py).
    """
    rows = _rows(_aucs(_flat(items), _members), tight, loose, nothing, seed, boot, level)
    return {"tight": tight, "loose": loose, "level": level, "rows": rows,
            "flagged_nothing": [r["feature"] for r in rows if r["group"] == "nothing" and r.get("verdict") == "signal"],
            "flagged_expected": [r["feature"] for r in rows if r["group"] == "expected" and r.get("verdict") == "signal"]}


def reference_share(items, cap=0.2, tight=0.02, loose=0.15, nothing=NOTHING, seed=0, boot=1000, level=0.95):
    """How often the answer is the reference subset, and whether the rest of that subset still shows.

    Reports the share of items whose answer equals the reference subset against `cap` (one item in five, a
    judgement), the mean share of the answer's measures that are in the reference subset beside the share expected
    of a random subset of that size, and the battery's statistic between the reference members left out of the
    answer and the other non-members.
    """
    have = [it for it in _flat(items) if it["reference"] is not None]
    if not have:
        return {"items": 0}
    same = sum(sorted(it["best"]) == sorted(it["reference"]) for it in have)
    lo, hi = _wilson(same, len(have), level)

    def leftover(it):
        ref, inside = set(it["reference"]), set(it["best"])
        return sorted(ref - inside), [i for i in range(len(it["inst"]["cost"])) if i not in ref and i not in inside]

    return {"items": len(have), "same": same, "share": round(same / len(have), 4), "share_lo": round(lo, 4), "share_hi": round(hi, 4),
            "cap": cap, "verdict": "over" if lo > cap else "under" if hi <= cap else "unresolved",
            "overlap": round(sum(len(set(it["best"]) & set(it["reference"])) / len(it["best"]) for it in have) / len(have), 4),
            "overlap_by_chance": round(sum(len(it["reference"]) / len(it["inst"]["cost"]) for it in have) / len(have), 4),
            "leftover": _rows(_aucs(have, leftover), tight, loose, nothing, seed, boot, level)}


def build(inst, score):
    """The set a reader builds from a ranking of the measures.

    Measures are taken from the highest score down (the earlier row first when scores are equal), passing over one
    that adds nothing to a figure still short, until every need is met; then any measure the later ones made
    unnecessary is dropped, the lowest score first.
    """
    moves, short, chosen = inst["moves"], list(inst["need"]), []
    for i in sorted(range(len(moves)), key=lambda i: (-score[i], i)):
        if max(short) <= 0:
            break
        if any(short[f] > 0 for f, _ in moves[i]):
            chosen.append(i)
            for f, a in moves[i]:
                short[f] -= a
    for i in chosen[::-1]:
        if all(short[f] + a <= 0 for f, a in moves[i]):
            chosen.remove(i)
            for f, a in moves[i]:
                short[f] += a
    return sorted(chosen)


def _recovery(items, scores, level):
    """How the sets built from `scores` compare with the answers: exact share, measures different, cost gap."""
    hits = different = gap = pct = 0
    for it, s in zip(items, scores):
        got, best, cost = build(it["inst"], s), sorted(it["best"]), it["inst"]["cost"]
        hits += got == best
        different += len(set(got) ^ set(best))
        over = sum(cost[i] for i in got) - sum(cost[i] for i in best)
        gap, pct = gap + over, pct + 100 * over / sum(cost[i] for i in best)
    n = len(items)
    lo, hi = _wilson(hits, n, level)
    return {"exact": round(hits / n, 4), "exact_lo": round(lo, 4), "exact_hi": round(hi, 4), "hits": hits, "items": n,
            "measures_different": round(different / n, 3), "cost_gap": round(gap / n, 2), "cost_gap_pct": round(pct / n, 3)}


def _standard(cols):
    """Each feature of one item with mean 0 and spread 1 inside the item; a feature with no spread becomes 0."""
    out = []
    for col in cols:
        mean = sum(col) / len(col)
        sd = math.sqrt(sum((x - mean) ** 2 for x in col) / len(col))
        out.append([(x - mean) / sd if sd > 1e-12 else 0.0 for x in col])
    return out


def _score(cols, w, b):
    z = [b] * len(cols[0])
    for wj, col in zip(w, cols):
        z = [v + wj * x for v, x in zip(z, col)]
    return z


def _fit(xs, ys, epochs, rate):
    """Logistic regression by gradient descent: (weights, intercept).

    One step per item in the order given, `epochs` passes, the step shrinking as rate / (1 + pass).
    """
    w, b = [0.0] * len(xs[0]), 0.0
    for e in range(epochs):
        for cols, y in zip(xs, ys):
            g = [1 / (1 + math.exp(-max(min(v, 30.0), -30.0))) - t for v, t in zip(_score(cols, w, b), y)]
            step = rate / (1 + e) / len(y)
            b -= step * sum(g)
            w = [wj - step * sum(map(mul, g, col)) for wj, col in zip(w, cols)]
    return w, b


def _folds(n, folds, seed):
    """The items 0..n-1 dealt into `folds` test groups after a seeded shuffle; every item is in exactly one."""
    order = list(range(n))
    random.Random(seed).shuffle(order)
    return [sorted(order[k::folds]) for k in range(folds)]


def classifier(items, folds=5, seed=0, epochs=30, rate=0.1, ceiling=0.05, boot=1000, level=0.95):
    """What a reader of surface features alone recovers, by cross-validation over items.

    A logistic regression on the battery's features, standardised inside each item, predicts membership in the
    answer; an item is never split between training and test. Reported: the AUC of its held-out scores, and the
    result of building an answer from them with `build`, beside the same construction from the single feature that
    separates best on the training items and from a random ranking. The statement and the verdict take the better
    of the classifier and the single feature (a model fitted to membership measure by measure is not always the
    better ranking to build from) and compare its exact-recovery rate with `ceiling` (0.05, a judgement).
    """
    items = _flat(items)
    n = len(items)
    if n < 2:
        raise ValueError("the classifier needs at least two items")
    folds = min(folds, n)
    xs = [_standard(features(it["inst"])) for it in items]
    ys = [[float(i in inside) for i in range(len(it["inst"]["cost"]))] for it in items for inside in [set(it["best"])]]
    per_item = _aucs(items, _members)
    scores, single, fold_of, picked, weights = [None] * n, [None] * n, [None] * n, [], [0.0] * len(FEATURES)
    for k, test in enumerate(_folds(n, folds, seed)):
        held = set(test)
        train = [i for i in range(n) if i not in held]
        w, b = _fit([xs[i] for i in train], [ys[i] for i in train], epochs, rate)
        weights = [a + wj / folds for a, wj in zip(weights, w)]
        seen = [per_item[i] for i in train if per_item[i] is not None]
        lean = [sum(a[j] for a in seen) / len(seen) - 0.5 if seen else 0.0 for j in range(len(FEATURES))]
        j = max(range(len(FEATURES)), key=lambda j: (abs(lean[j]), -j))
        picked.append(FEATURES[j])
        for i in test:
            fold_of[i], scores[i] = k, _score(xs[i], w, b)
            single[i] = [x if lean[j] >= 0 else -x for x in xs[i][j]]
    rng = random.Random(f"{seed}/random")
    shuffled = [[rng.random() for _ in y] for y in ys]
    held_out = [_auc(s, *_members(it)) for it, s, a in zip(items, scores, per_item) if a is not None]
    auc, lo, hi = _interval(held_out, f"{seed}/classifier", boot, level) if held_out else (None, None, None)
    rules = {"classifier": _recovery(items, scores, level), "best_feature": dict(_recovery(items, single, level), picked=picked),
             "random": _recovery(items, shuffled, level)}
    reader = max(("classifier", "best_feature"), key=lambda name: rules[name]["exact"])
    got = rules[reader]
    return {"items": n, "folds": folds, "seed": seed, "fold": fold_of, "features": FEATURES, "weights": [round(x, 4) for x in weights],
            "auc": None if auc is None else {"auc": round(auc, 4), "lo": round(lo, 4), "hi": round(hi, 4), "items": len(held_out)},
            "rules": rules, "reader": reader, "ceiling": ceiling,
            "verdict": "sound" if got["exact_hi"] <= ceiling else "recoverable" if got["exact_lo"] > ceiling else "unresolved",
            "statement": f"A reader of surface features alone recovers the answer in {100 * got['exact']:.1f}% of items "
                         f"({got['hits']} of {n}; {100 * got['exact_lo']:.1f}-{100 * got['exact_hi']:.1f}%), "
                         f"building it from {'the classifier' if reader == 'classifier' else 'one feature'}.",
            "note": NOTE}


def report(items, folds=5, seed=0):
    """The three audits of a batch of accepted items in one JSON-able dict."""
    items = _flat(items)
    return {"items": len(items), "battery": battery(items, seed=seed), "reference": reference_share(items, seed=seed),
            "classifier": classifier(items, folds=folds, seed=seed)}


def load(path):
    """Accepted items from a file with one JSON object per line."""
    lines = [(i, line) for i, line in enumerate(Path(path).read_text().splitlines(), 1) if line.strip()]
    return [_item(json.loads(line), f"{path} line {i}") for i, line in lines]


def table(rep):
    """A report as a short plain table."""
    def lines(rows):
        yield f"  {'feature':<16}{'judged as':<10}{'AUC':>7}{'interval':>16}{'limit':>7}  verdict"
        for r in rows:
            if "auc" in r:
                yield f"  {r['feature']:<16}{r['group']:<10}{r['auc']:>7.3f}{r['lo']:>9.3f}-{r['hi']:.3f}{r['threshold']:>7.2f}  {r['verdict']}"

    bat, ref, cls = rep["battery"], rep["reference"], rep["classifier"]
    out = [f"{rep['items']} accepted items", "",
           "Signature battery. AUC: chance that a member of the answer has the higher value than a non-member (0.5 = no signal).",
           *lines(bat["rows"]),
           f"  should carry nothing, and do: {', '.join(bat['flagged_nothing']) or 'none'}", ""]
    if ref["items"]:
        out += [f"Reference subset: it is the answer in {100 * ref['share']:.1f}% of {ref['items']} items "
                f"({100 * ref['share_lo']:.1f}-{100 * ref['share_hi']:.1f}%; cap {100 * ref['cap']:.0f}%: {ref['verdict']}). "
                f"Share of the answer inside it: {ref['overlap']:.2f} ({ref['overlap_by_chance']:.2f} for a random subset).",
                "  Its members left out of the answer against the other non-members:", *lines(ref["leftover"]), ""]
    else:
        out += ["Reference subset: not recorded in these items.", ""]
    auc = cls["auc"]
    out += [f"Classifier, {cls['folds']} folds over items" + (f": held-out AUC {auc['auc']:.3f} ({auc['lo']:.3f}-{auc['hi']:.3f})." if auc else "."),
            f"  {'answer built from':<28}{'exact':>7}{'interval':>14}{'measures different':>20}{'cost gap':>10}{'%':>7}"]
    for name, r in cls["rules"].items():
        label = name.replace("_", " ") + (f" ({', '.join(sorted(set(r['picked'])))})" if "picked" in r else "")
        out.append(f"  {label:<28}{100 * r['exact']:>6.1f}%{100 * r['exact_lo']:>8.1f}-{100 * r['exact_hi']:.1f}%"
                   f"{r['measures_different']:>20.2f}{r['cost_gap']:>10.1f}{r['cost_gap_pct']:>7.2f}")
    return "\n".join(out + [cls["statement"] + f" Verdict against a ceiling of {100 * cls['ceiling']:.0f}%: {cls['verdict']}.", cls["note"]])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        sys.exit("usage: python -m civicreason.dilemmas.audit FILE.jsonl")
    try:
        rep = report(load(argv[0]))
    except ValueError as e:
        sys.exit(f"audit: {e}")
    out = Path(argv[0]).with_suffix(".audit.json")
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(table(rep))
    print(f"\nwritten: {out}")


if __name__ == "__main__":
    main()
