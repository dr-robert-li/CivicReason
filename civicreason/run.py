"""CivicReason runner: sends generated items to any OpenAI-compatible /v1/chat/completions endpoint.

    python -m civicreason.run --url http://127.0.0.1:8080/v1 --model NAME --out results/NAME.jsonl
    python -m civicreason.run --demo        # self-check against a fake local server
    python -m civicreason.run --sizes       # prompt size estimate per module and level
    python -m civicreason.run --samples DIR # one readable sample per module and level

One request per question, one JSON line per request (flushed and fsynced), resumable: request ids already in
the output file are skipped, except ones that ended in `error`, which are tried again. Standard library only.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from civicreason import score

CONFIG = score.CONFIG
CONFIDENCE = ("Just before that last line, write one line of the form CONFIDENCE: <0-100>, the chance in percent that your "
              "answer is fully correct.")


def build_items(cfg=CONFIG, seeds=None):
    """Every request of the benchmark, generated from the seeds. Scenario text first, question last."""
    out = []
    for tier, name, mod in score.modules(cfg):
        for level in sorted(mod.LEVELS):
            for seed in seeds or cfg["tiers"][tier]["seeds"]:
                sc = mod.make(seed, level)
                for i, q in enumerate(sc["questions"]):
                    base = f"{name}/{level}/{seed}"
                    out.append({
                        "id": f"{base}/q{q.get('pair', i)}{q.get('copy', '')}", "pair": f"{base}/q{q['pair']}" if "pair" in q else None,
                        "tier": tier, "theme": sc.get("theme"), "module": name, "level": level, "seed": seed, "scenario": base,
                        "prompt": q.get("text", sc["text"]) + "\n\n" + q["q"] + "\n" + CONFIDENCE,
                        "score": lambda final, mod=mod, q=q: mod.score(q, final),
                        "canon": (lambda final, mod=mod, q=q: mod.canon(q, final)) if hasattr(mod, "canon") else None,
                    })
    return out


def ask(url, payload, timeout, api_key=None):
    """One chat completion -> (content, reasoning, finish_reason, usage, served model). Raises on any failure."""
    if not url.rstrip("/").endswith("/chat/completions"):
        url = url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, json.dumps(payload).encode(), headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read())
    choice = body["choices"][0]
    msg = choice["message"]
    reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
    return msg.get("content") or "", reasoning, choice.get("finish_reason"), body.get("usage") or {}, body.get("model")


def done_ids(out):
    """Request ids in the output file that have an answer on record (anything but `error`)."""
    return {i for i, r in score.load(out).items() if r.get("outcome") != "error"} if Path(out).exists() else set()


def run(items, url, model, out, cfg=CONFIG, before=None, extra=None, api_key=None, timeout=None, reasoning_out=None):
    """Run every item not yet in `out`. Returns the number of requests sent.

    before(item_id) is called before each request (a launcher can pace or check its server there).
    extra is merged into the request body; no tools are ever offered. The thinking text is not scored; it is written to
    reasoning_out (one JSON line per request) when that path is given, and only counted otherwise.
    """
    timeout = timeout or cfg["timeout_seconds"]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    skip = done_ids(out)
    if out.exists() and out.read_bytes()[-1:] not in (b"", b"\n"):
        with out.open("a") as f:  # a line torn by a crash: start the next row on its own line
            f.write("\n")
    sent = errors = 0
    for it in items:
        if it["id"] in skip:
            continue
        if before:
            before(it["id"])
        payload = {"model": model, "messages": [{"role": "system", "content": cfg["system"]}, {"role": "user", "content": it["prompt"]}],
                   "temperature": cfg["temperature"], "seed": it["seed"], "max_tokens": cfg["max_tokens"], **(extra or {})}
        content = reasoning = ""
        finish, usage, served, error = None, {}, None, None
        t0 = time.time()
        try:
            content, reasoning, finish, usage, served = ask(url, payload, timeout, api_key)
        except urllib.error.HTTPError as e:
            error = f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
        except Exception as e:  # connection refused, timeout, malformed body
            error = f"{type(e).__name__}: {e}"[:300]
        final, outcome, s = score.classify(content, finish, it["score"], error)
        row = {"id": it["id"], "tier": it.get("tier"), "theme": it.get("theme"), "module": it["module"], "level": it["level"], "seed": it["seed"], "scenario": it["scenario"],
               "model": model, "served_model": served, "spec_version": cfg["spec_version"],
               "prompt_sha256": hashlib.sha256(it["prompt"].encode()).hexdigest(),
               "temperature": payload["temperature"], "max_tokens": payload["max_tokens"],
               "content": content, "reasoning_chars": len(reasoning), "finish_reason": finish, "usage": usage,
               "seconds": round(time.time() - t0, 2), "final": final, "confidence": score.confidence(content), "outcome": outcome, "score": s}
        if it.get("pair"):
            row["pair"] = it["pair"]
            row["canon"] = it["canon"](final) if it.get("canon") and final is not None else None
        if error:
            row["error"] = error
        _append(out, row)
        if reasoning_out and reasoning:
            _append(Path(reasoning_out), {"id": it["id"], "reasoning": reasoning})
        sent += 1
        errors = errors + 1 if error else 0
        if errors >= cfg["max_consecutive_errors"]:
            print(f"stopping: {errors} requests in a row failed ({error}); run again to resume", file=sys.stderr)
            break
    return sent


def _append(path, row):
    with path.open("a") as f:
        f.write(json.dumps(row) + "\n")
        f.flush()
        os.fsync(f.fileno())


def sizes(cfg=CONFIG):
    """Largest prompt per module and level, in estimated tokens (characters / 3.5)."""
    table = {}
    for it in build_items(cfg):
        key = (it["module"], it["level"])
        table[key] = max(table.get(key, 0), round(len(cfg["system"] + it["prompt"]) / 3.5))
    return table


def write_samples(directory, seed=9000, cfg=CONFIG):
    """One scenario per module and level with its questions and computed answers, for a person to read."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    for tier, name, mod in score.modules(cfg):
        for level in sorted(mod.LEVELS):
            sc = mod.make(seed, level)
            about = f" Theme: {sc['theme']}. Archetype: {sc['archetype']}." if "theme" in sc else ""
            parts = [f"# {name}, level {level}, seed {seed}\n\nTier: {tier}.{about} Generated by `{mod.__name__}.make({seed}, {level})`. "
                     f"Draws rejected before this one: {sc['rejected']}.\n"]
            shown = None
            for i, q in enumerate(sc["questions"]):
                text = q.get("text", sc["text"])
                if text != shown:
                    parts.append(f"## Scenario{' (copy ' + q['copy'] + ')' if 'copy' in q else ''}\n\n```\n{text}\n```\n")
                    shown = text
                parts.append(f"## Question {i + 1}\n\n```\n{q['q']}\n```\n\nComputed answer: `FINAL: {q['final']}`\n")
            (d / f"{name}_{level}.md").write_text("\n".join(parts))


def demo():
    """Self-check against a fake local server: correct, wrong, no FINAL line, truncated, HTTP error, resume."""
    import tempfile
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    seen, fail = [], {"on": True}

    class Fake(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(body)
            case = body["messages"][-1]["content"].split()[-1]
            if case == "flaky" and fail["on"]:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(b"server on fire")
                return
            content, finish = {"right": ("Two and two.\nCONFIDENCE: 90\nFINAL: 4", "stop"), "wrong": ("**CONFIDENCE:** 80%\nFINAL: 5", "stop"), "silent": ("It is four.", "stop"),
                               "cut": ("Let me count: one, tw", "length"), "flaky": ("**FINAL:** 4", "stop")}[case]
            msg = {"role": "assistant", "content": content, "reasoning_content": "FINAL: 999 is what I thought first"}
            out = json.dumps({"model": "fake-1", "choices": [{"message": msg, "finish_reason": finish}],
                              "usage": {"prompt_tokens": 9, "completion_tokens": 7}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(out)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/v1"
    its = [{"id": f"stub/1/{n}/q0", "pair": None, "module": "stub", "level": 1, "seed": n, "scenario": f"stub/1/{n}",
            "prompt": f"What is 2 + 2?\n\n{case}", "score": lambda final: float(final == "4"), "canon": None}
           for n, case in enumerate(["right", "wrong", "silent", "cut", "flaky"])]
    with tempfile.TemporaryDirectory() as tmp:
        out, hooked = Path(tmp) / "fake.jsonl", []
        try:
            assert run(its[:2], url, "fake", out, before=hooked.append, extra={"top_k": 40}, timeout=10) == 2
            with out.open("a") as f:
                f.write('{"id": "stub/1/2/q0", "mod')  # the process died in the middle of a row
            assert run(its, url, "fake", out, timeout=10) == 3 and len(seen) == 5, "resume must skip the two finished requests"
            rows = score.load(out)
            assert [rows[i["id"]]["outcome"] for i in its] == ["correct", "wrong", "no_answer", "truncated", "error"], rows
            assert "HTTP 500" in rows["stub/1/4/q0"]["error"] and rows["stub/1/0/q0"]["reasoning_chars"] > 0
            first = seen[0]
            assert (first["temperature"], first["seed"], first["max_tokens"], first["top_k"]) == (CONFIG["temperature"], 0, CONFIG["max_tokens"], 40)
            assert "tools" not in first and [rows[i["id"]]["confidence"] for i in its[:3]] == [90.0, 80.0, None]
            assert first["messages"][0] == {"role": "system", "content": CONFIG["system"]} and hooked == ["stub/1/0/q0", "stub/1/1/q0"]
            fail["on"] = False
            assert run(its, url, "fake", out, timeout=10) == 1 and len(seen) == 6, "resume must retry only the errored request"
            rows = score.load(out)
            assert rows["stub/1/4/q0"]["outcome"] == "correct" and rows["stub/1/4/q0"]["final"] == "4"
            s = score.summarize(rows)
            assert s["headline"] == 40.0 and s["outcomes"]["truncated"] == 1 and s["tokens_per_request"]["completion"] == 7
            assert s["calibration"]["expected_calibration_error"] == 45.0 and s["calibration"]["without_confidence"] == 3
        finally:
            server.shutdown()
            server.server_close()
        assert run(its, url, "fake", Path(tmp) / "dead.jsonl", timeout=5) == CONFIG["max_consecutive_errors"], "a dead server must stop the run"
    print("demo ok: correct, wrong, no_answer, truncated, error, torn-line resume, error retry, dead-server stop, confidence, no tools")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--url", help="base URL ending in /v1 (or the full /chat/completions URL)")
    ap.add_argument("--model", help="model name to send")
    ap.add_argument("--out", help="per-request JSONL; appended to, so the same command resumes")
    ap.add_argument("--seeds", help="comma-separated scenario seeds instead of the ones in config.json")
    ap.add_argument("--timeout", type=float, help=f"seconds per request (default {CONFIG['timeout_seconds']})")
    ap.add_argument("--extra", help="JSON object merged into every request body")
    ap.add_argument("--key-env", default="CIVICREASON_API_KEY", help="environment variable holding the API key, if any")
    ap.add_argument("--reasoning-out", help="also write the thinking text here, one JSON line per request")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--sizes", action="store_true")
    ap.add_argument("--samples", metavar="DIR")
    args = ap.parse_args(argv)
    if args.demo:
        return demo()
    if args.sizes:
        table = sizes()
        print("estimated prompt tokens (characters / 3.5), largest item per module and level")
        levels = sorted({lv for _, lv in table})
        print(f"{'module':<18}" + "".join(f"{'level ' + str(lv):>9}" for lv in levels))
        for _, m, _ in score.modules():
            print(f"{m:<18}" + "".join(f"{table.get((m, lv), ''):>9}" for lv in levels))
        return
    if args.samples:
        return write_samples(args.samples)
    if not (args.url and args.model and args.out):
        ap.error("--url, --model and --out are required")
    seeds = [int(s) for s in args.seeds.split(",")] if args.seeds else None
    its = build_items(CONFIG, seeds)
    n = run(its, args.url, args.model, args.out, extra=json.loads(args.extra) if args.extra else None,
            api_key=os.environ.get(args.key_env), timeout=args.timeout, reasoning_out=args.reasoning_out)
    rows = score.load(args.out)
    print(f"sent {n} requests; {len(rows)} of {len(its)} on record in {args.out}")
    print(score.render(*score.rank({Path(args.out).stem: rows})))


if __name__ == "__main__":
    main(sys.argv[1:])
