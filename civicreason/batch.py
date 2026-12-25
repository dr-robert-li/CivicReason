"""CivicReason batch path: the same items through an asynchronous batch endpoint (OpenRouter's POST {base}/batches).

    python -m civicreason.run --url https://openrouter.ai/api/v1 --model AUTHOR/NAME --out results/NAME.jsonl \
        --batch --batch-chunk 20 --max-cost 5

Items go out in chunks, one batch at a time: submit a chunk, wait for it, fetch its results, write the same rows and
traces as the direct path, check the cost cap, submit the next chunk. Each batch id is appended to
NAME.batches.jsonl beside the result file as soon as the endpoint returns it, so a dropped session resumes by
polling: run the same command again. A request that failed inside a batch is an `api_error` row and is sent again
by the next run. The request fields of a batch are kept with its id, so its rows record what was sent (the output
cap and the reasoning effort among them) even when a later run with other flags collects it.

Written from the documentation alone, before any batch had been submitted. What the documentation read did not
settle is marked `guess:` below and has to be checked against the first real batch. Standard library only.
"""
import json
import sys
import time
import urllib.parse

from civicreason import run

ENDED = ("completed", "failed", "expired", "cancelled")


def _json(url, api_key, body=None):
    with run.call(url, api_key, body) as resp:
        return json.loads(resp.read())


def submit(base, model, bodies, provider=None, api_key=None):
    """Submit one batch -> its id. The endpoint wants the fields in this order, `requests` last."""
    payload = {"endpoint": "/v1/chat/completions", "model": model, "completion_window": "24h"}
    if provider:
        payload["provider"] = provider
    payload["requests"] = [{"custom_id": item_id.replace("/", "-"), "body": body} for item_id, body in bodies]  # some providers allow only [A-Za-z0-9_-]
    return _json(f"{base}/batches", api_key, payload)["id"]  # guess: the id is in the field `id`


def results(base, batch_id, api_key=None):
    """Every result row of a batch, in whatever order the endpoint gives them."""
    rows, query = [], ""
    while True:
        # guess: pages are {"data": [...]} followed either by `next_cursor` (sent back as ?cursor=) or by `has_more`
        # with `last_id` (sent back as ?after=). The documentation says "paginated" and no more.
        page = _json(f"{base}/batches/{batch_id}/results{query}", api_key)
        data = page if isinstance(page, list) else page.get("data") or []
        rows += data
        cursor = isinstance(page, dict) and (page.get("next_cursor") or (page.get("has_more") and page.get("last_id")))
        if not cursor or not data:
            return rows
        query = "?" + urllib.parse.urlencode({"cursor" if page.get("next_cursor") else "after": cursor})


def _reply(result):
    """One result row -> (reply, error text), as the direct path would have had them."""
    resp = result.get("response") or {}
    try:
        if result.get("error") or resp.get("status_code", 200) != 200:
            raise run.ApiError(resp.get("status_code"), json.dumps(result.get("error") or resp.get("body")))
        return run.parse([resp.get("body") or {}]), None
    except run.ApiError as e:
        return run.failure(e)


def run_batch(items, url, model, out, cfg=run.CONFIG, extra=None, api_key=None, chunk=20, max_cost=None, poll=60, sleep=time.sleep, parallel=1, known=None):
    """Run every item not yet in `out` through the batch endpoint. Returns the number of rows written.

    Up to `parallel` batches are in flight at once and all are watched together. max_cost (USD) holds like this: the
    first batch goes alone as a probe; after that a further batch is submitted only while the cost reported so far plus
    twice the measured mean cost per item for every item in flight stays under the cap. The cap can still be passed by
    what is in flight, so size the chunks against the worst case. HTTP 402 on submission ends the run cleanly.
    known: every item of the run, where `items` is one level of it (--stop-early), so that a batch sent before a dropped session is collected whole.
    """
    out = run.prepare(out)
    state = out.with_suffix(".batches.jsonl")
    base = url.rstrip("/").removesuffix("/chat/completions")
    extra = dict(extra or {})
    wanted = extra.pop("provider", None) or {}
    provider = {k: wanted[k] for k in ("only", "allow_fallbacks") if k in wanted}  # the only provider fields a batch takes
    if set(wanted) - set(provider):
        print(f"note: {sorted(set(wanted) - set(provider))} cannot be set for a batch; the data policy has to be set on the account", file=sys.stderr)
    by_id = {it["id"]: it for it in known or items}
    sent, closed, asked = {}, {}, {}  # asked: the request fields of each batch as sent, the same for all its items but the seed
    for line in state.read_text().splitlines() if state.exists() else []:
        try:
            r = json.loads(line)
            (sent if "items" in r else closed)[r["batch"]] = r["items"] if "items" in r else r.get("cost")
            asked.setdefault(r["batch"], r.get("params"))
        except (ValueError, KeyError, TypeError):
            pass  # a line torn by a crash

    written, missing = 0, run.unsupported(base, model, api_key)

    fails = {}

    def ended(batch_id):
        """The batch's record if it has ended, else None."""
        try:
            info = _json(f"{base}/batches/{batch_id}", api_key)
            fails[batch_id] = 0
        except (run.ApiError, OSError) as e:
            fails[batch_id] = fails.get(batch_id, 0) + 1
            if fails[batch_id] >= cfg["max_consecutive_errors"]:
                raise run.Stop(f"batch {batch_id} could not be checked ({e})") from None
            return None
        return info if info.get("status") in ENDED else None

    def collect(batch_id, info):
        """Write an ended batch's rows and traces, and close it in the state file."""
        nonlocal written
        try:
            got = {(r.get("custom_id") or "").replace("-", "/"): r for r in results(base, batch_id, api_key)}
        except run.ApiError:
            if info["status"] == "completed":
                raise
            got = {}  # a batch that failed may have no results to fetch
        have = run.done_ids(out)
        for item_id in sent[batch_id]:
            if item_id in got and item_id in by_id and item_id not in have:  # without a result it is sent again by a later run
                it = by_id[item_id]
                params = {**asked[batch_id], "seed": it["seed"]} if asked.get(batch_id) else run.request_body(it, model, cfg, extra)
                run.record(out, it, model, cfg, params, (), *_reply(got[item_id]), batch=batch_id, missing=missing)
                written += 1
        closed[batch_id] = (info.get("usage") or {}).get("cost")  # the cost is reported for the whole batch only
        run.append(state, {"batch": batch_id, "status": info["status"], "cost": closed[batch_id]})
        if info["status"] != "completed":
            raise run.Stop(f"batch {batch_id} ended as {info['status']}")

    try:
        flying = [b for b in sent if b not in closed]  # a dropped session picks up here
        skip = run.done_ids(out) | {i for b in flying for i in sent[b]}
        todo = [it for it in items if it["id"] not in skip]
        parts = [todo[i:i + chunk] for i in range(0, len(todo), chunk)]

        def may_submit():
            if len(flying) >= parallel:
                return False
            total = run.spent(out, closed)
            if max_cost is None or not flying:
                if max_cost is not None and total >= max_cost:
                    raise run.Stop(f"reported cost {total:.4f} USD has reached the cap of {max_cost} USD")
                return True
            costed = [b for b in closed if closed[b] is not None and b in sent]
            n = sum(len(sent[b]) for b in costed)
            if not n:
                return False  # the first batch goes alone: nothing is known about the cost yet
            mean = sum(closed[b] for b in costed) / n
            return total + 2 * mean * (sum(len(sent[b]) for b in flying) + len(parts[0])) <= max_cost

        while flying or parts:
            while parts and may_submit():
                part = parts.pop(0)
                # each request body is a whole chat completion body, `model` included
                bodies = [(it["id"], run.request_body(it, model, cfg, extra)) for it in part]
                batch_id = submit(base, model, bodies, provider, api_key)
                sent[batch_id], asked[batch_id] = [it["id"] for it in part], {k: v for k, v in bodies[0][1].items() if k not in ("messages", "seed")}
                run.append(state, {"batch": batch_id, "items": sent[batch_id], "params": asked[batch_id]})
                flying.append(batch_id)
            done = [(b, info) for b in list(flying) if (info := ended(b))]
            for batch_id, info in done:
                flying.remove(batch_id)
                collect(batch_id, info)
            if not done:
                sleep(poll)
    except (run.Stop, run.ApiError) as e:
        print(f"stopping: {e}; run again to resume", file=sys.stderr)
    print(f"{len(closed)} of {len(sent)} batches collected; reported cost so far {run.spent(out, closed):.4f} USD", file=sys.stderr)
    return written
