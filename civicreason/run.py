"""CivicReason runner: sends generated items to any OpenAI-compatible /v1/chat/completions endpoint.

    python -m civicreason.run --url http://127.0.0.1:8080/v1 --model NAME --out results/NAME.jsonl
    python -m civicreason.run --url https://openrouter.ai/api/v1 --model AUTHOR/NAME --out results/NAME.jsonl \\
        --provider-only SLUG --no-fallbacks --deny-data-collection --reasoning-effort high --max-cost 5
    python -m civicreason.run ... --batch --batch-chunk 20   # asynchronous batch endpoint, see civicreason/batch.py
    python -m civicreason.run ... --tiers dilemmas --levels 4,5 --per-cell 1   # part of the benchmark, same item ids
    python -m civicreason.run ... --points 1,2,3 --modules robust   # points of a dial by name, for calibration
    python -m civicreason.run ... --seeds-file PATH    # unpublished seeds: the result file has their sha256 and never the seeds
    python -m civicreason.run ... --stop-early         # level by level; ends after two levels running with a mean score under 10
    python -m civicreason.run ... --max-tokens 32000   # the model's own documented maximum output, above or below the default
    python -m civicreason.run ... --concurrency 4      # four requests in flight, for a server that serves four at once
    python -m civicreason.run --demo        # self-check against a fake local server
    python -m civicreason.run --sizes       # prompt size estimate per module and level
    python -m civicreason.run --samples DIR # one readable sample per module and level

One request per question. Every request writes one JSON row to the result file and one trace record (prompt, full
reply, reasoning text) to NAME.traces.jsonl.gz beside it, both flushed and fsynced. Resumable: request ids already
in the result file are skipped, except ones that ended in `api_error`, which are tried again. A request the endpoint
accepted and then left unanswered past the timeout is the outcome `timeout`: scored 0 and not tried again. Replies
are read as a stream. The only headers sent are the content type and the key; the key is never printed or stored.
A key found in a .env file is sent to openrouter.ai only; for any other endpoint, set the key in the environment.
Questions go in one shuffled order that is the same for every model, so that a run that is cut off is a fair sample.
Requests go one at a time unless --concurrency says otherwise. Above 1 the endpoint has to serve that many at the
same time, each with the full context window: a request it keeps waiting is waiting against the timeout.
Standard library only.
"""
import argparse
import hashlib
import importlib
import json
import multiprocessing
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from civicreason import __version__, score, trace

CONFIG = score.CONFIG
KEY_HOST = "openrouter.ai"  # the only host a key found in a .env file is sent to
_LOCK = threading.Lock()  # the list of rejected parameters is shared by the requests in flight
SAMPLING = ("temperature", "seed")  # looked up in the endpoint's listing: an endpoint may drop one without an error
OPTIONAL = SAMPLING + ("stream_options",)  # left out, and recorded, when an endpoint rejects them by name
CONFIDENCE = ("Just before that last line, write one line of the form CONFIDENCE: <0-100>, the chance in percent that your "
              "answer is fully correct.")


def _make(job):
    module, seed, point = job
    return importlib.import_module(module).make(seed, point)


def build_items(cfg=CONFIG, seeds=None, workers=1):
    """Every request of the benchmark, generated from the seeds. Scenario text first, question last. Each module is made at the points of its dial
    that are its levels; cfg["levels"] keeps some of the levels, and cfg["only"] (a score.choice) names points instead, whose level is None where they are none.
    An id names the point: robust/p7/101/q0. With cfg["seeds_sha256"] the seeds are unpublished: ids and rows have the first figures of that hash and
    the number of the seed in its list in place of the seed (robust/p7/1f2e3d4c_3/q0), so files made from different lists never share an id.
    A module that defines parts(question, final) gets its sub-scores recorded with every answer.
    workers processes make the scenarios, which takes most of an hour on one for the whole benchmark; the items are the same with any number."""
    cells, missing, sha = [], [], cfg.get("seeds_sha256")
    for tier, name, mod in score.modules(cfg):
        for point in score.points_of(name, cfg.get("only") or cfg["points"]):
            level = score.level_of(name, point, cfg["points"])
            if not cfg.get("levels") or level in cfg["levels"]:
                cells.append((tier, name, mod, level, point))
                if point not in mod.LEVELS:
                    missing.append(f"{name} {point} (it has {min(mod.LEVELS)} to {max(mod.LEVELS)})")
    if missing:
        raise ValueError(f"points that are not on the dial of their module: {', '.join(missing)}. Change \"points\" in config.json, leave the module out with --modules, or name other points with --points")
    jobs = [(mod, seed, point) for tier, _, mod, _, point in cells for seed in seeds or cfg["tiers"][tier]["seeds"]]
    if workers > 1 and len(jobs) >= 60:  # fewer are not worth the processes
        with multiprocessing.Pool(workers) as pool:
            return _items(cells, cfg, seeds, sha, pool.imap(_make, [(mod.__name__, seed, point) for mod, seed, point in jobs]))
    return _items(cells, cfg, seeds, sha, (mod.make(seed, point) for mod, seed, point in jobs))


def _items(cells, cfg, seeds, sha, made):
    """The requests of build_items; `made` gives the scenarios in the order of the cells and their seeds."""
    out = []
    for tier, name, mod, level, point in cells:
        for n, seed in enumerate(seeds or cfg["tiers"][tier]["seeds"], 1):
            shown = f"{sha[:8]}_{n}" if sha else seed
            try:
                sc = next(made)
            except Exception as e:
                if not sha:
                    raise
                raise RuntimeError(f"{name}, point {point}, seed {shown}: no scenario could be made ({type(e).__name__})") from None  # the message of the module names the seed
            for i, q in enumerate(sc["questions"]):
                base = f"{name}/p{point}/{shown}"
                out.append({
                    "id": f"{base}/q{q.get('pair', i)}{q.get('copy', '')}", "pair": f"{base}/q{q['pair']}" if "pair" in q else None,
                    "tier": tier, "theme": sc.get("theme"), "module": name, "level": level, "point": point, "seed": n if sha else seed, "seeds_sha256": sha, "scenario": base,
                    "prompt": (q.get("text", sc["text"]) + "\n\n" + q["q"]).lstrip("\n") + "\n" + CONFIDENCE,
                    "expected": q["final"], "score": lambda final, mod=mod, q=q: mod.score(q, final),
                    "parts": (lambda final, mod=mod, q=q: mod.parts(q, final)) if hasattr(mod, "parts") else None,
                    "canon": (lambda final, mod=mod, q=q: mod.canon(q, final)) if hasattr(mod, "canon") else None,
                })
    return out


def secret_seeds(path):
    """The seeds in a file (whole numbers, apart by spaces, commas or lines) -> (seeds, sha256 of the list as written with commas). The file has
    to lie outside the repository. A seed that is not very large can be found by making the scenarios of every number and comparing."""
    path = Path(path).resolve()
    if path.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("--seeds-file: the file is inside the repository; keep it outside, where it cannot be published by mistake")
    try:
        seeds = [int(x) for x in path.read_text().replace(",", " ").split()]
    except ValueError:
        raise ValueError("--seeds-file: the file has something in it that is not a whole number") from None
    if not seeds or len(set(seeds)) < len(seeds) or min(seeds) < 0:
        raise ValueError("--seeds-file: the file needs one or more different whole numbers from 0 up")
    if min(seeds) < 2 ** 64:
        print("warning: a seed below 2**64 can be found by trying numbers until the prompts match; draw seeds with python -c 'import secrets; print(secrets.randbits(128))'", file=sys.stderr)
    return seeds, hashlib.sha256(",".join(map(str, seeds)).encode()).hexdigest()


def shuffled(items):
    """The items in the order they are sent: shuffled, with the two copies of a paired item together. The place of an item hangs on its id alone, so
    the order is the same for every model, and a part of the benchmark keeps the order it has in the whole."""
    key = lambda name: hashlib.sha256(f"civicreason/order/{name}".encode()).hexdigest()
    return sorted(items, key=lambda it: (key(it.get("pair") or it["id"]), it["id"]))


def subset(items, tiers=None, modules=None, levels=None, per_cell=None):
    """The items of the named tiers, modules and levels, and of at most `per_cell` scenarios per module and level (or point)
    (the first ones in the order given, which is the order of the seeds in the config). Ids are unchanged, so a
    subset run is part of a full run. Whole scenarios are kept or dropped, so the two copies of a paired item stay
    together. An option left as None keeps everything."""
    kept, cells = [], {}
    for it in items:
        if (tiers and it.get("tier") not in tiers) or (modules and it["module"] not in modules) or (levels and it["level"] not in levels):
            continue
        cell = cells.setdefault((it["module"], it.get("point"), it["level"]), [])
        if it["scenario"] not in cell:
            cell.append(it["scenario"])
        if per_cell is None or cell.index(it["scenario"]) < per_cell:
            kept.append(it)
    return kept


class ApiError(Exception):
    """A failed request: the HTTP status (None when the error arrived inside a 200) and the error body as text."""

    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {body}" if status else body)
        self.status, self.body = status, body


class Stop(Exception):
    """The run has to end here, cleanly; the same command resumes it."""


def api_key(name="OPENROUTER_API_KEY", env_file=".env", url=""):
    """The key to send to `url`: the environment variable `name`, else CIVICREASON_API_KEY, else the same names in a
    .env file in the current directory (lines of NAME=value). None when there is none.

    A key from the environment was put there for this run and is sent wherever the run points. A key found in the
    file was loaded without being asked for, so it is sent only to https://openrouter.ai and its subdomains: for any
    other URL it is not used, and a note on stderr says how to pass a key on purpose.
    The key is never printed, logged or stored."""
    names = (name, "CIVICREASON_API_KEY")
    key = next((os.environ[n] for n in names if os.environ.get(n)), None)
    if key:
        return key
    try:
        lines = Path(env_file).read_text().splitlines()
    except OSError:
        return None
    found = {}
    for line in lines:
        k, eq, v = line.strip().removeprefix("export ").partition("=")
        if eq and not k.startswith("#"):
            found[k.strip()] = v.strip().strip("'\"")
    key = next((found[n] for n in names if found.get(n)), None)
    to = urllib.parse.urlsplit(url)
    host = to.hostname or ""
    if key and not (to.scheme == "https" and (host == KEY_HOST or host.endswith("." + KEY_HOST))):
        print(f"note: the key found in {env_file} is only ever sent to https://{KEY_HOST}, and this run goes to {to.scheme}://{host}, so no key is sent. "
              f"To send one there, set the environment variable {name} for this run.", file=sys.stderr)
        return None
    return key


def call(url, api_key=None, body=None, timeout=300):
    """Open one request (a POST when there is a body) -> the response, for a `with`. Sends the content type and the key
    and nothing that names the user or the project. HTTP 402 raises Stop; any other HTTP error raises ApiError."""
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, None if body is None else json.dumps(body).encode(), headers)
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        text = e.read()[:2000].decode(errors="replace").replace(api_key or "\0", "[key]")
        if e.code == 402:
            raise Stop(f"the endpoint answered HTTP 402, payment required ({text[:200]})") from None
        raise ApiError(e.code, text) from None


def options(provider_only=None, no_fallbacks=False, deny_data_collection=False, reasoning_effort=None, extra=None, max_tokens=None):
    """Request fields for the OpenRouter-style flags and for an output limit other than the config's default; `extra` is merged
    last and wins."""
    provider = {}
    if provider_only:
        provider["only"] = list(provider_only)
    if no_fallbacks:
        provider["allow_fallbacks"] = False
    if deny_data_collection:
        provider["data_collection"] = "deny"
    out = {"provider": provider} if provider else {}
    if reasoning_effort:
        out["reasoning"] = {"effort": reasoning_effort}
    if max_tokens:
        out["max_tokens"] = max_tokens
    return {**out, **(extra or {})}


def request_body(it, model, cfg=CONFIG, extra=None, skip=()):
    """The chat completion body for one item, without the parameters named in `skip`. No tools are ever offered."""
    body = {"model": model, "messages": [{"role": "system", "content": cfg["system"]}, {"role": "user", "content": it["prompt"]}],
            "temperature": cfg["temperature"], "seed": it["seed"], "max_tokens": cfg["max_tokens"], **(extra or {})}
    return {k: v for k, v in body.items() if k not in skip}


def parse(bodies):
    """Fold response bodies (one whole completion, or the chunks of a stream) into one reply: content, reasoning,
    reasoning_available (none, summary or full), finish_reason, usage, and the id, model and provider as reported."""
    out = {"finish_reason": None, "usage": {}, "id": None, "model": None, "provider": None}
    content, reasoning, detail, kinds, choices = [], [], [], set(), 0
    for body in bodies:
        if body.get("error"):
            raise ApiError(None, json.dumps(body["error"]))
        out.update({k: body[k] for k in ("id", "model", "provider", "usage") if body.get(k)})
        for choice in body.get("choices") or []:
            if choice.get("error"):
                raise ApiError(None, json.dumps(choice["error"]))
            msg, choices = choice.get("delta") or choice.get("message") or {}, choices + 1
            content.append(msg.get("content") or "")
            reasoning.append(msg.get("reasoning_content") or msg.get("reasoning") or "")
            for part in msg.get("reasoning_details") or []:
                kinds.add(str(part.get("type")))
                detail.append(part.get("text") or part.get("summary") or "")
            out["finish_reason"] = choice.get("finish_reason") or out["finish_reason"]
    if not choices or out["finish_reason"] == "error":
        raise ApiError(None, "the reply has no choices" if not choices else "the reply ended with finish_reason error")
    text = "".join(reasoning) or "".join(detail)
    return {**out, "content": "".join(content), "reasoning": text,
            "reasoning_available": "summary" if any("summary" in k for k in kinds) else "full" if text else "none"}


def _chunks(resp):
    for raw in resp:  # the timeout is per read, so a long reply that keeps arriving does not time out
        line = raw.decode("utf-8", "replace").strip()
        if line.startswith("data:") and line[5:].strip() != "[DONE]":
            yield json.loads(line[5:])


def ask(url, payload, timeout, api_key=None):
    """One chat completion -> reply (see parse). Read as a stream when the endpoint streams. Raises on any failure;
    a stream that breaks off before its finish reason is a failure and its partial text is never scored."""
    if not url.rstrip("/").endswith("/chat/completions"):
        url = url.rstrip("/") + "/chat/completions"
    with call(url, api_key, payload, timeout) as resp:
        if "event-stream" not in (resp.headers.get("Content-Type") or ""):
            return parse([json.loads(resp.read())])
        reply = parse(_chunks(resp))
    if not reply["finish_reason"]:
        raise ApiError(None, "the stream ended before a finish reason")
    return reply


def failure(e):
    """A failed request -> (reply, error text). A moderation error is the endpoint's answer to the item: an empty reply
    with the cause label `moderation`, never asked again. Any other failure is an api_error (reply None)."""
    try:
        err = json.loads(e.body)
        err = err.get("error", err)
        blocked = bool((err.get("metadata") or {}).get("reasons")) or err.get("code") == "content_filter"
    except (ValueError, AttributeError):
        blocked = False
    return ({"cause": "moderation"} if blocked else None), str(e)[:300]


def attempt(url, it, model, cfg, extra, rejected, timeout, api_key=None):
    """Send one item. When the endpoint rejects an OPTIONAL parameter by name (HTTP 400 or 422), the name is added to
    `rejected` and the request is sent once more without it; later items leave it out from the start. A request that
    was accepted and then got no reply, or no next piece of one, within `timeout` is an empty reply with the cause
    label `timeout`; failing to connect in that time is a failed request like any other.
    -> (body sent, reply or None, error text or None)."""
    while True:
        payload = request_body(it, model, cfg, extra, rejected)
        try:
            return payload, ask(url, payload, timeout, api_key), None
        except Stop:
            raise
        except ApiError as e:
            named = [p for p in OPTIONAL if p in payload and e.status in (400, 422) and re.search(rf"\b{p}\b", e.body)]
            if not named:
                return (payload, *failure(e))
            with _LOCK:
                rejected.extend(p for p in named if p not in rejected)
        except TimeoutError as e:  # urllib wraps a failure to connect in URLError, so this is a wait for the reply itself
            return payload, {"cause": "timeout"}, f"TimeoutError: {e}"[:300]
        except Exception as e:  # connection refused, malformed body
            return payload, None, f"{type(e).__name__}: {e}"[:300]


def unsupported(url, model, api_key=None, timeout=5):
    """The SAMPLING parameters that the endpoint's own listing for `model` does not give as supported: an endpoint may
    drop such a parameter without an error, so the run was made without it though every request carried it. The
    listing is {base}/models/{model}/endpoints, as OpenRouter publishes it. None when there is no such listing (a
    local server): unknown. One short attempt; it never fails a run."""
    try:
        with call(f"{url.rstrip('/').removesuffix('/chat/completions')}/models/{model}/endpoints", api_key, timeout=timeout) as resp:
            listed = [e["supported_parameters"] for e in json.loads(resp.read())["data"]["endpoints"]]
    except Exception:  # no listing, no entry for the model, another shape, or too slow
        return None
    # ponytail: a parameter counts as supported when any provider of the model lists it; compare with the provider
    # that served each request (`served_provider`) if models turn up whose providers differ on temperature
    return [p for p in SAMPLING if not any(p in ps for ps in listed)] if listed else None


def done_ids(out):
    """Request ids in the output file that have an outcome on record (anything but `api_error`, or `not_sent` after an early stop)."""
    return {i for i, r in score.load(out).items() if r.get("outcome") not in ("api_error", "not_sent")} if Path(out).exists() else set()


def spent(out, batches=None):
    """USD reported so far, over every line of the result file (a failed attempt may have been billed too). A batch in
    `batches` ({batch id: cost}) counts at the cost reported for the batch as a whole, when there is one."""
    whole = {b: c for b, c in (batches or {}).items() if c is not None}
    total = sum(whole.values())
    for line in Path(out).read_text().splitlines() if Path(out).exists() else []:
        try:
            r = json.loads(line)
            total += 0 if r.get("batch") in whole else r.get("cost") or 0
        except (ValueError, AttributeError):
            pass  # a line torn by a crash
    return total


def prepare(out):
    """Make a result file and its traces safe to append to after a crash -> the path."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    for path in (out, out.with_suffix(".batches.jsonl")):
        if path.exists() and path.read_bytes()[-1:] not in (b"", b"\n"):
            with path.open("a") as f:  # a line torn by a crash: start the next row on its own line
                f.write("\n")
    trace.mend(trace.path_for(out))
    return out


def append(path, row):
    with Path(path).open("a") as f:
        f.write(json.dumps(row) + "\n")
        f.flush()
        os.fsync(f.fileno())


def identity(it, model, cfg):
    """The fields that say which question a row is about."""
    row = {"id": it["id"], "tier": it.get("tier"), "theme": it.get("theme"), "module": it["module"], "level": it["level"], "point": it.get("point"), "seed": it["seed"],
           "scenario": it["scenario"], "model": model, "spec_version": cfg["spec_version"]}
    return {**row, **({"seeds_sha256": it["seeds_sha256"]} if it.get("seeds_sha256") else {}), **({"pair": it["pair"]} if it.get("pair") else {})}


def record(out, it, model, cfg, params, rejected=(), reply=None, error=None, seconds=None, batch=None, concurrency=1, missing=None):
    """Write one request's trace record, then its result row -> the row. `reply` None is a failed request (api_error).
    `missing` is what `unsupported` gave for the run; the row keeps the ones this request carried.
    The cause label says what the endpoint signalled (length, content_filter, moderation) or that the request timed
    out; `length` is a truncated reply."""
    r = reply or {}
    content, reasoning, finish, usage = r.get("content") or "", r.get("reasoning") or "", r.get("finish_reason"), r.get("usage") or {}
    final, outcome, s = score.classify(content, finish, it["score"], None if reply is not None else error or "no reply")
    if r.get("cause") == "timeout":
        outcome = "timeout"
    if score.cut_short({"finish_reason": finish, "usage": usage, "params": params}):
        print(f"warning: {it['id']} stopped for length at {usage.get('completion_tokens')} tokens, before the output cap of {params.get('max_tokens')}: "
              f"the served context window (or the model's own output limit) is smaller than the cap plus the prompt", file=sys.stderr)
    sub = None
    if outcome == "answered" and it.get("parts"):
        try:
            sub = it["parts"](final)
        except Exception:  # as with the score: a malformed answer never stops a run
            pass
    row = {**identity(it, model, cfg),
           "served_model": r.get("model"), "served_provider": r.get("provider"), "response_id": r.get("id"),
           "params": {k: v for k, v in params.items() if k != "messages"}, "rejected": list(rejected),
           "unsupported": None if missing is None else [p for p in missing if p in params],
           "prompt_sha256": hashlib.sha256(it["prompt"].encode()).hexdigest(),
           "trace_sha256": trace.append(trace.path_for(out), {"id": it["id"], "tier": it.get("tier"), "theme": it.get("theme"),
                                                               "system": cfg["system"], "prompt": it["prompt"],
                                                               "content": content, "reasoning": reasoning}),
           "finish_reason": finish, "cause": r.get("cause") or (finish if finish in ("length", "content_filter") else None),
           "outcome": outcome, "score": s, "sub_scores": sub, "final": final, "expected": it.get("expected"),
           "confidence": score.confidence(content), "reasoning_available": r.get("reasoning_available", "none"),
           "reasoning_chars": len(reasoning), "usage": usage, "cost": usage.get("cost"), "seconds": seconds}
    if it.get("pair"):
        row["canon"] = it["canon"](final) if it.get("canon") and outcome == "answered" else None
    if error:
        row["error"] = error
    if batch:
        row["batch"] = batch
    if concurrency > 1:  # `seconds` then includes any wait at the endpoint
        row["concurrency"] = concurrency
    append(out, row)
    return row


def run(items, url, model, out, cfg=CONFIG, before=None, extra=None, api_key=None, timeout=None, max_cost=None, concurrency=1):
    """Run every item not yet in `out`. Returns the number of requests sent.

    before(item_id) is called before each request (a launcher can pace or check its server there).
    extra is merged into the request body; no tools are ever offered. timeout is the longest wait for the next piece
    of a reply. max_cost (USD) ends the run once the cost the endpoint has reported for this file reaches it.
    concurrency is the number of requests in flight at once. At 1 they go one at a time, in the order of `items`.
    Above 1 the rows are written as the replies finish, each row says so, a stop lets the requests in flight finish
    (so the cost can pass max_cost by what they cost) and whatever `before` raises is raised here once they have.
    """
    timeout = timeout or cfg["timeout_seconds"]
    out = prepare(out)
    skip = done_ids(out)
    extra = {"stream": True, "stream_options": {"include_usage": True}, **(extra or {})}
    todo, rejected, lock = iter([it for it in items if it["id"] not in skip]), [], threading.Lock()
    st = {"sent": 0, "errors": 0, "total": spent(out), "stop": False, "raised": None}
    missing = unsupported(url, model, api_key)

    def stop(why=None):  # under the lock; the first reason is the one printed
        if why and not st["stop"]:
            print(f"stopping: {why}", file=sys.stderr)
        st["stop"] = True

    def work():
        while True:
            with lock:
                it = None if st["stop"] else next(todo, None)
                if it is None:
                    return
                if max_cost is not None and st["total"] >= max_cost:
                    return stop(f"reported cost {st['total']:.4f} USD has reached the cap of {max_cost} USD; run again with a higher --max-cost to resume")
            if before:
                before(it["id"])
            t0 = time.time()
            try:
                params, reply, error = attempt(url, it, model, cfg, extra, rejected, timeout, api_key)
            except Stop as e:
                with lock:
                    return stop(f"{e}; run again to resume")
            with lock:
                row = record(out, it, model, cfg, params, rejected, reply, error, round(time.time() - t0, 2), concurrency=concurrency, missing=missing)
                st["total"] += row["cost"] or 0
                st["sent"] += 1
                st["errors"] = st["errors"] + 1 if row["outcome"] in ("api_error", "timeout") else 0
                if st["errors"] >= cfg["max_consecutive_errors"]:
                    return stop(f"{st['errors']} requests in a row failed ({error}); run again to resume")

    def guarded():
        try:
            work()
        except BaseException as e:  # kept for the caller: a launcher's `before` says this way that its server is gone
            with lock:
                st["raised"] = st["raised"] or e
                stop()

    if concurrency <= 1:
        work()  # in this thread, so an exception or an interrupt reaches the caller as it always did
        return st["sent"]
    threads = [threading.Thread(target=guarded, daemon=True) for _ in range(concurrency)]
    for th in threads:
        th.start()
    try:
        for th in threads:
            th.join()
    except BaseException:  # an interrupt: nothing more is sent; the requests in flight end with the process
        with lock:
            stop()
        raise
    if st["raised"]:
        raise st["raised"]
    return st["sent"]


def run_early(items, send, out, model, cfg=CONFIG):
    """--stop-early: the levels from the lowest up, `send` being the run of one level's items (it returns the number of rows written). After two levels
    running with a mean score under 10 (score.stop_level) the run ends, and every question above is written down as `not_sent`, which scores 0
    and is sent by a later run without --stop-early. A level that was cut off (cost cap, dead server) ends the run without a verdict."""
    n = 0
    for level in sorted({it["level"] for it in items}):
        n += send([it for it in items if it["level"] == level])
        rows, so_far = score.load(out) if Path(out).exists() else {}, [it["id"] for it in items if it["level"] <= level]
        if any(i not in rows for i in so_far):
            return n
        if score.stop_level({i: rows[i] for i in so_far}) is not None:
            left = [it for it in items if it["level"] > level and rows.get(it["id"], {}).get("outcome", "api_error") == "api_error"]
            print(f"stopping early at level {level}: two levels running have a mean score under {100 * score.EARLY:.0f}; {len(left)} questions above are not sent and count as 0", file=sys.stderr)
            for it in left:
                append(out, {**identity(it, model, cfg), "outcome": "not_sent", "score": 0.0})
            return n
    return n


def sizes(cfg=CONFIG):
    """Largest prompt per module and level, in estimated tokens (characters / 3.5)."""
    table = {}
    for it in build_items(cfg, workers=os.cpu_count() or 1):
        key = (it["module"], it["level"])
        table[key] = max(table.get(key, 0), round(len(cfg["system"] + it["prompt"]) / 3.5))
    return table


def write_samples(directory, seed=9000, cfg=CONFIG):
    """One scenario per module and level with its questions and computed answers, for a person to read."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    for tier, name, mod in score.modules(cfg):
        for level, point in enumerate(score.points_of(name, cfg["points"]), 1):
            sc = mod.make(seed, point)
            about = f" Theme: {sc['theme']}. Archetype: {sc['archetype']}." if "theme" in sc else ""
            parts = [f"# {name}, level {level} (point {point} of its dial), seed {seed}\n\nTier: {tier}.{about} Generated by `{mod.__name__}.make({seed}, {point})`. "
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
    """Self-check against a fake local server: right, wrong, no FINAL line, truncated, HTTP error, resume."""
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
            assert [rows[i["id"]]["outcome"] for i in its] == ["answered", "answered", "no_answer", "truncated", "api_error"], rows
            assert "HTTP 500" in rows["stub/1/4/q0"]["error"] and rows["stub/1/0/q0"]["reasoning_available"] == "full"
            kept = trace.read(trace.path_for(out))[rows["stub/1/0/q0"]["trace_sha256"]]
            assert kept["reasoning"].startswith("FINAL: 999") and kept["content"].endswith("FINAL: 4") and kept["prompt"] == its[0]["prompt"]
            assert rows["stub/1/3/q0"]["cause"] == "length" and rows["stub/1/0/q0"]["served_model"] == "fake-1"
            first = seen[0]
            assert (first["temperature"], first["seed"], first["max_tokens"], first["top_k"]) == (CONFIG["temperature"], 0, CONFIG["max_tokens"], 40)
            assert "tools" not in first and [rows[i["id"]]["confidence"] for i in its[:3]] == [90.0, 80.0, None]
            assert first["messages"][0] == {"role": "system", "content": CONFIG["system"]} and hooked == ["stub/1/0/q0", "stub/1/1/q0"]
            fail["on"] = False
            assert run(its, url, "fake", out, timeout=10) == 1 and len(seen) == 6, "resume must retry only the errored request"
            rows = score.load(out)
            assert rows["stub/1/4/q0"]["outcome"] == "answered" and rows["stub/1/4/q0"]["final"] == "4"
            s = score.summarize(rows)
            assert s["score"] == 40.0 and s["outcomes"]["truncated"] == 1 and s["tokens_per_request"]["completion"] == 7
            assert s["calibration"]["expected_calibration_error"] == 45.0 and s["calibration"]["without_confidence"] == 3
        finally:
            server.shutdown()
            server.server_close()
        assert run(its, url, "fake", Path(tmp) / "dead.jsonl", timeout=5) == CONFIG["max_consecutive_errors"], "a dead server must stop the run"
    print("demo ok: answered, no_answer, truncated, api_error, traces, torn-line resume, error retry, dead-server stop, confidence, no tools")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m civicreason.run", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-v", "--version", action="version", version=f"civicreason {__version__} (specification draft {CONFIG['spec_version']})")
    ap.add_argument("--url", help="base URL ending in /v1 (or the full /chat/completions URL)")
    ap.add_argument("--model", help="model name to send")
    ap.add_argument("--out", help="per-request JSONL; appended to, so the same command resumes. Traces go beside it")
    ap.add_argument("--seeds", help="comma-separated scenario seeds instead of the ones in config.json")
    ap.add_argument("--tiers", help="comma-separated tiers to run instead of all of them")
    ap.add_argument("--modules", help="comma-separated modules or question types to run instead of all of them")
    ap.add_argument("--levels", help="comma-separated levels to run instead of all of them")
    ap.add_argument("--points", help="points of the dials to run in place of the levels in config.json: 1,3,5 for every module that runs, or JSON for the modules it names, as {\"robust\": [1, 2, 3]}")
    ap.add_argument("--seeds-file", metavar="PATH", help="read unpublished seeds from this file, outside the repository; the result file gets the sha256 of the list and never a seed")
    ap.add_argument("--stop-early", action="store_true", help="send the levels from the lowest up and end after two running with a mean score under 10; the levels above count as 0 (off by default)")
    ap.add_argument("--per-cell", type=int, metavar="N", help="at most N scenarios per module and level, taking the seeds in the order given; the config has six, and fewer cost less and give coarser scores (docs/running.md)")
    ap.add_argument("--timeout", type=float, help=f"longest wait in seconds for the next piece of a reply (default {CONFIG['timeout_seconds']})")
    ap.add_argument("--extra", help="JSON object merged into every request body")
    ap.add_argument("--key-env", default="OPENROUTER_API_KEY", help="environment variable holding the API key, if any (then CIVICREASON_API_KEY, then a .env file here, whose key is sent to openrouter.ai only)")
    ap.add_argument("--provider-only", help="comma-separated provider slugs the request may be served by (provider.only)")
    ap.add_argument("--no-fallbacks", action="store_true", help="never route to another provider (provider.allow_fallbacks false)")
    ap.add_argument("--deny-data-collection", action="store_true", help="only providers that do not keep or train on prompts (provider.data_collection deny)")
    ap.add_argument("--reasoning-effort", help="reasoning effort to request, for example low, medium or high (reasoning.effort)")
    ap.add_argument("--max-tokens", type=int, metavar="N", help=f"output limit to send: the model's own documented maximum output for this endpoint, above or below the default of {CONFIG['max_tokens']}; recorded with every row and shown in the summary")
    ap.add_argument("--max-cost", type=float, metavar="USD", help="stop, resumably, once the cost the endpoint reports for this file reaches this")
    ap.add_argument("--concurrency", type=int, default=1, metavar="N", help="requests in flight at once (default 1). Above 1 only for an endpoint that serves that many at the same time, each with the full context window: a request kept waiting in a queue is waiting against --timeout")
    ap.add_argument("--batch", action="store_true", help="use the asynchronous batch endpoint ({base}/batches) instead of one request at a time")
    ap.add_argument("--batch-chunk", type=int, default=20, metavar="N", help="items per batch; the cost cap is checked between batches (default 20)")
    ap.add_argument("--batch-parallel", type=int, default=1, metavar="N", help="batches in flight at once; with --max-cost the first goes alone, then as many as the measured cost allows (default 1)")
    ap.add_argument("--batch-poll", type=float, default=60, metavar="SECONDS", help="seconds between checks of a batch (default 60)")
    ap.add_argument("--demo", action="store_true", help="self-check against a fake local server; nothing leaves this machine")
    ap.add_argument("--sizes", action="store_true", help="print the estimated prompt size of the largest item per module and level")
    ap.add_argument("--samples", metavar="DIR", help="write one readable sample per module and level into DIR")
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
    if args.concurrency < 1 or (args.batch and args.concurrency > 1):
        ap.error("--concurrency is 1 or more, and is for the direct path: with --batch use --batch-parallel")
    if args.points and (args.levels or args.stop_early):
        ap.error("--points names points of the dials; --levels and --stop-early go by levels")
    if args.seeds and args.seeds_file:
        ap.error("give --seeds or --seeds-file")
    names = lambda text: text.split(",") if text else None
    # only what the run asks for is generated: a scenario of the top levels takes seconds to draw
    try:
        seeds, sha = secret_seeds(args.seeds_file) if args.seeds_file else ([int(s) for s in args.seeds.split(",")] if args.seeds else None, None)
        only = score.choice(args.points) if args.points else None
    except (ValueError, OSError) as e:
        ap.error(str(e))
    wanted = {**CONFIG, "seeds_sha256": sha, "only": only, "levels": [int(lv) for lv in names(args.levels) or []],
              "tiers": {t: {**v, "modules": [m for m in v["modules"] if not names(args.modules) or m in names(args.modules)]}
                        for t, v in CONFIG["tiers"].items() if not names(args.tiers) or t in names(args.tiers)}}
    try:
        its = shuffled(subset(build_items(wanted, seeds, os.cpu_count() or 1), names(args.tiers), names(args.modules), wanted["levels"], args.per_cell))
    except ValueError as e:
        ap.error(str(e))
    if not its:
        ap.error("--tiers, --modules, --levels and --per-cell leave no items to run")
    extra = options(args.provider_only.split(",") if args.provider_only else None, args.no_fallbacks, args.deny_data_collection,
                    args.reasoning_effort, json.loads(args.extra) if args.extra else None, args.max_tokens)
    if Path(args.out).exists() and any("point" not in r for r in score.load(args.out).values()):
        ap.error(f"{args.out} was written before version 0.6, whose levels and ids are others: use a new file")
    key = api_key(args.key_env, url=args.url)
    if args.batch:
        from civicreason import batch
        send = lambda part: batch.run_batch(part, args.url, args.model, args.out, extra=extra, api_key=key, chunk=args.batch_chunk,
                            max_cost=args.max_cost, poll=args.batch_poll, parallel=args.batch_parallel, known=its)
    else:
        send = lambda part: run(part, args.url, args.model, args.out, extra=extra, api_key=key, timeout=args.timeout, max_cost=args.max_cost, concurrency=args.concurrency)
    n = run_early(its, send, args.out, args.model) if args.stop_early else send(its)
    rows = score.load(args.out) if Path(args.out).exists() else {}
    print(f"{n} rows written in this run; {sum(r['outcome'] != 'not_sent' for r in rows.values())} of {len(its)} requests on record in {args.out}")
    if rows:
        print(score.render(*score.rank({Path(args.out).stem: rows})))


if __name__ == "__main__":
    main(sys.argv[1:])
