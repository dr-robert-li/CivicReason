"""CivicReason traces: what each model was sent and what it replied, and the way from any score down to them.

    python -m civicreason.trace SUMMARY RUN_FILE --node foundations/aggregation/3   # the items under a score node
    python -m civicreason.trace SUMMARY RUN_FILE --node dilemmas/knot               # a question type of the Dilemmas tier
    python -m civicreason.trace SUMMARY RUN_FILE --node /                           # the whole file
    python -m civicreason.trace SUMMARY RUN_FILE --item aggregation/3/101/q0        # one item: prompt, reply, reasoning, key, score

SUMMARY is the JSON written by `civicreason.score --out`; RUN_FILE is one result file written by `civicreason.run`.
The traces of NAME.jsonl are beside it in NAME.traces.jsonl.gz: gzip JSONL, one record per request with the item id,
its tier and theme, the system message and prompt as sent, the full visible reply, the reasoning text the endpoint returned, and a
sha256 of the record. The result row carries the same sha256, so a row and its trace cannot drift apart.
Standard library only; makes no requests of any kind.
"""
import argparse
import gzip
import hashlib
import json
import os
import sys
import zlib
from pathlib import Path

from civicreason import __version__, score


def path_for(run_file):
    return Path(run_file).with_suffix(".traces.jsonl.gz")


def digest(record):
    return hashlib.sha256(json.dumps({k: v for k, v in record.items() if k != "sha256"}, sort_keys=True).encode()).hexdigest()


def _pack(record):
    return gzip.compress((json.dumps(record) + "\n").encode())


def append(path, record):
    """Add one record as a gzip member of its own (flushed and fsynced) -> its sha256."""
    record = {**record, "sha256": digest(record)}
    with open(path, "ab") as f:
        f.write(_pack(record))
        f.flush()
        os.fsync(f.fileno())
    return record["sha256"]


def read(path):
    """Records by sha256. Reading ends quietly at a member torn by a crash."""
    out = {}
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    out[r["sha256"]] = r
                except (ValueError, KeyError, TypeError):
                    pass
    except (OSError, EOFError, zlib.error):
        pass
    return out


def mend(path):
    """Before appending after a crash: drop a torn tail, or nothing written after it could be read back."""
    try:
        with gzip.open(path, "rb") as f:
            while f.read(1 << 20):
                pass
    except FileNotFoundError:
        pass
    except (OSError, EOFError, zlib.error):
        tmp = Path(f"{path}.tmp")
        tmp.write_bytes(b"".join(_pack(r) for r in read(path).values()))
        os.replace(tmp, path)


def _find(node, want, above=()):
    """The nodes from the whole file down to the first node that `want` accepts, or None."""
    above = above + (node,)
    if want(node):
        return above
    for child in node.get("children", {}).values():
        found = _find(child, want, above)
        if found:
            return found


def _line(n):
    return (f"{n['path'] or 'whole file'}: score {n['score']}{' ' + str(n['ci']) if n['ci'] else ''}; no-answer rate {n['no_answer_rate']}; "
            f"answered-only score {n['answered_only']}; items {n['items']}; weight in parent {n['weight']}")


def _leaves(node):
    if "item_ids" in node:
        yield from node["item_ids"]
    for child in node.get("children", {}).values():
        yield from _leaves(child)


def _requests(rows, item_id):
    return [r for r in rows.values() if item_id in (r["id"], r.get("pair"))]


def node_text(tree, rows, path):
    """A score node: the way up to the whole file, its children, and every request under it."""
    found = _find(tree, lambda n: n["path"] == path.strip("/"))
    if not found:
        return None
    out = [("  " * i) + _line(n) for i, n in enumerate(found)]
    node = found[-1]
    out += [f"child {name}: score {c['score']}; no-answer rate {c['no_answer_rate']}; items {c['items']}" for name, c in node.get("children", {}).items()]
    out.append("\nrequests under this node (id, outcome, score, cause):")
    for item_id in _leaves(node):
        out += [f"  {r['id']}  {r['outcome']}  {r['score']}  {r.get('cause') or ''}".rstrip() for r in _requests(rows, item_id)]
    return "\n".join(out)


def item_text(tree, rows, traces, item_id):
    """One item (a request id, or a pair id for both copies): where it sits in the tree, then everything on record."""
    rs = _requests(rows, item_id)
    if not rs:
        return None
    scored = rs[0].get("pair") or rs[0]["id"]
    out = [("  " * i) + _line(n) for i, n in enumerate(_find(tree, lambda n: scored in n.get("item_ids", ())) or ())]
    if not out:
        out = [f"{scored} is not in the score tree of this summary (not scored yet, or the summary is older than the run file)"]
    for r in rs:
        t = traces.get(r.get("trace_sha256")) or {}
        ok = "matches the row" if t and digest(t) == t["sha256"] == r["trace_sha256"] else "MISSING OR DOES NOT MATCH THE ROW"
        out += [f"\n=== {r['id']} ===",
                f"outcome {r['outcome']}; score {r['score']}; sub-scores {r.get('sub_scores')}; finish reason {r.get('finish_reason')}; cause {r.get('cause')}",
                f"served by {r.get('served_provider')} as {r.get('served_model')}; parameters sent {json.dumps(r.get('params'))}; rejected {r.get('rejected')}",
                f"usage {json.dumps(r.get('usage'))}; cost {r.get('cost')}; trace {r.get('trace_sha256')} {ok}",
                f"expected answer: {r.get('expected')}", f"final answer: {r.get('final')}", f"confidence: {r.get('confidence')}",
                "\n--- prompt ---", t.get("prompt", ""), "\n--- reply ---", t.get("content", ""),
                f"\n--- reasoning ({r.get('reasoning_available')}) ---", t.get("reasoning", "")]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m civicreason.trace", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-v", "--version", action="version", version=f"civicreason {__version__} (specification draft {score.CONFIG['spec_version']})")
    ap.add_argument("summary", help="summary JSON written by civicreason.score --out")
    ap.add_argument("run_file", help="one result file written by civicreason.run; its traces are read from beside it")
    what = ap.add_mutually_exclusive_group(required=True)
    what.add_argument("--node", help="path of a score node, for example foundations/aggregation/3, or / for the whole file")
    what.add_argument("--item", help="an item id")
    args = ap.parse_args(argv)
    name = Path(args.run_file).stem
    tree = (json.loads(Path(args.summary).read_text())["models"].get(name) or {}).get("tree")
    if not tree:
        ap.error(f"{args.summary} has no scored model named {name}")
    rows = score.load(args.run_file)
    text = node_text(tree, rows, args.node) if args.node is not None else item_text(tree, rows, read(path_for(args.run_file)), args.item)
    if text is None:
        ap.error(f"nothing found for {args.node if args.node is not None else args.item}")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
