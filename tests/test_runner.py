"""CivicReason runner, traces and batch path against a local stub endpoint. No request leaves this machine."""
import gzip
import hashlib
import itertools
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import pytest

from civicreason import run, score, trace

KEY = "sk-fake-not-a-key"
REPLIES = {"right": ("Two and two.\nCONFIDENCE: 90\nFINAL: 4", "stop"), "wrong": ("CONFIDENCE: 80\nFINAL: 5", "stop"), "silent": ("It is four.", "stop"),
           "cut": ("Let me count: one, tw", "length"), "filtered": ("", "content_filter"), "summary": ("FINAL: 4", "stop"), "quiet": ("FINAL: 4", "stop"),
           "flaky": ("FINAL: 4", "stop"), "dropped": ("FINAL: 4", "stop"), "slow": ("FINAL: 4", "stop"),
           "correct.": ("CONFIDENCE: 50\nFINAL: 0", "stop")}  # the last word of every generated prompt
THOUGHT = "FINAL: 999 is what I thought first"


def answer(server, body, auth=""):
    """-> (HTTP status, response body) for one chat completion request; the last word of the prompt picks the case."""
    case = body["messages"][-1]["content"].split()[-1]
    for p in server.reject:
        if p in body:
            return 400, {"error": {"message": f"Unsupported parameter: '{p}' is not supported with this model.", "param": p}}
    if case == "moderated":
        return 403, {"error": {"code": 403, "message": "input flagged", "metadata": {"reasons": ["violence"]}}}
    if case == "broke":
        return 402, {"error": {"code": 402, "message": "insufficient credits"}}
    if case == "badreq":
        return 400, {"error": {"message": "this model's maximum context length is 10 tokens"}}
    if case == "flaky" and server.flaky:
        return 500, {"error": {"message": f"server on fire while serving {auth}"}}
    if case == "inband":
        return 200, {"error": {"code": 502, "message": "upstream died"}}
    if case == "slow":
        time.sleep(0.6)  # longer than the timeout of the test that asks for it
    content, finish = REPLIES[case]
    msg = {"role": "assistant", "content": content}
    if case == "summary":
        msg["reasoning_details"] = [{"type": "reasoning.summary", "summary": "Added the numbers."}, {"type": "reasoning.encrypted", "data": "b3BhcXVl"}]
    elif case != "quiet":
        msg["reasoning"] = THOUGHT
    return 200, {"id": f"gen-{len(server.seen)}", "model": "stub-1", "provider": "StubCo", "choices": [{"message": msg, "finish_reason": finish}],
                 "usage": {"prompt_tokens": 9, "completion_tokens": 7, "cost": 0.25}}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, status, obj):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())

    def do_POST(self):
        s = self.server
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        body = json.loads(raw)
        s.headers.append({k.lower(): v for k, v in self.headers.items()})
        if self.path == "/v1/batches":
            s.submitted.append(raw)
            if s.broke:
                return self._send(402, {"error": {"code": 402, "message": "estimated cost is over the balance"}})
            s.batches[f"batch-{len(s.batches)}"] = {"requests": body["requests"], "polls": 0}
            return self._send(202, {"id": f"batch-{len(s.batches) - 1}", "status": "validating"})
        assert self.path == "/v1/chat/completions", self.path
        s.seen.append(body)
        status, obj = answer(s, body, self.headers.get("Authorization", ""))
        if status != 200 or not body.get("stream") or "choices" not in obj:
            return self._send(status, obj)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        msg, case = obj["choices"][0]["message"], body["messages"][-1]["content"].split()[-1]
        head = {k: obj[k] for k in ("id", "model", "provider")}
        deltas = [{"reasoning": msg["reasoning"][i:i + 7]} for i in range(0, len(msg.get("reasoning", "")), 7)]
        deltas += [{"reasoning_details": [d]} for d in msg.get("reasoning_details", [])]
        deltas += [{"content": msg["content"][i:i + 5]} for i in range(0, len(msg["content"]), 5)]
        events = [": keep-alive"] + ["data: " + json.dumps({**head, "choices": [{"delta": d, "finish_reason": None}]}) for d in deltas]
        if case != "dropped":  # a dropped stream ends here, with text and no finish reason
            events += ["data: " + json.dumps({**head, "choices": [{"delta": {}, "finish_reason": obj["choices"][0]["finish_reason"]}]}),
                       "data: " + json.dumps({**head, "choices": [], "usage": obj["usage"]}), "data: [DONE]"]
        for e in events:
            self.wfile.write((e + "\n\n").encode())
            self.wfile.flush()

    def do_GET(self):
        s, url = self.server, urlparse(self.path)
        parts = url.path.split("/")  # /v1/batches/<id>[/results], or /v1/models/<model>/endpoints
        if parts[2] == "models":  # a listing only when a test sets one
            return self._send(*(200, {"data": {"endpoints": s.listing}}) if s.listing else (404, {"error": {"message": "Not Found"}}))
        b = s.batches[parts[3]]
        s.headers.append({k.lower(): v for k, v in self.headers.items()})
        if len(parts) == 4:
            b["polls"] += 1
            status = s.ends if b["polls"] >= 3 else ["validating", "in_progress"][b["polls"] - 1]
            return self._send(200, {"id": parts[3], "status": status, **({"usage": {"cost": s.batch_cost}} if status == s.ends and s.batch_cost is not None else {})})
        rows = []
        for r in reversed(b["requests"]):  # results do not come in the order of the input
            status, obj = answer(s, r["body"])
            rows.append({"custom_id": r["custom_id"], "response": None, "error": {"code": "server_error", "message": "upstream failed"}} if status == 500
                        else {"custom_id": r["custom_id"], "response": {"status_code": status, "body": obj}, "error": None})
        at = int(parse_qs(url.query).get("cursor", ["0"])[0])
        s.pages += 1
        self._send(200, {"data": rows[at:at + 1], "next_cursor": str(at + 1) if at + 1 < len(rows) else None})


@pytest.fixture
def stub():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.seen, server.headers, server.submitted, server.batches, server.reject = [], [], [], {}, []
    server.listing = None
    server.flaky, server.broke, server.batch_cost, server.ends, server.pages = True, False, 0.5, "completed", 0
    server.url = f"http://127.0.0.1:{server.server_address[1]}/v1"
    server.handle_error = lambda *a: None  # a reply written after the client gave up waiting is not news
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def _items(cases, tier=None, module="stub"):
    its = [{"id": f"{module}/1/{n}/q0", "pair": None, "module": module, "level": 1, "seed": n, "scenario": f"{module}/1/{n}", "prompt": f"What is 2 + 2?\n\n{case}",
            "expected": "4", "score": lambda final: float(final == "4"), "canon": None, "parts": lambda final: {"sum": float(final == "4")}}
           for n, case in enumerate(cases)]
    return [{**it, "tier": tier} for it in its] if tier else its


def _stored(out):
    """Everything a run left on disk, as text."""
    return "".join(p.read_text() if p.suffix != ".gz" else gzip.decompress(p.read_bytes()).decode() for p in out.parent.iterdir())


CASES = ["right", "wrong", "silent", "cut", "filtered", "moderated", "summary", "quiet", "flaky", "inband", "dropped"]
OUTCOMES = ["answered", "answered", "no_answer", "truncated", "no_answer", "no_answer", "answered", "answered", "api_error", "api_error", "api_error"]


def test_direct_path_streams_and_writes_rows_and_traces(stub, tmp_path):
    out, its = tmp_path / "m.jsonl", _items(CASES)
    extra = run.options(["stubco"], True, True, "high", {"top_k": 40})
    assert run.run(its, stub.url, "author/m", out, extra=extra, api_key=KEY, timeout=10) == len(its)
    rows = score.load(out)
    by = lambda field: [rows[i["id"]][field] for i in its]
    # outcomes are mechanical; what the endpoint signalled is a label beside them and nothing more
    assert by("outcome") == OUTCOMES and by("score") == [1.0, 0, 0, 0, 0, 0, 1.0, 1.0, 0, 0, 0]
    assert by("cause") == [None, None, None, "length", "content_filter", "moderation", None, None, None, None, None]
    assert by("reasoning_available")[:8] == ["full", "full", "full", "full", "full", "none", "summary", "none"]
    assert by("finish_reason")[:5] == ["stop", "stop", "stop", "length", "content_filter"] and by("confidence")[:3] == [90.0, 80.0, None]
    r = rows["stub/1/0/q0"]
    assert set(r) == {"id", "tier", "theme", "module", "level", "point", "seed", "scenario", "model", "spec_version", "served_model", "served_provider", "response_id", "params", "rejected", "unsupported",
                      "prompt_sha256", "trace_sha256", "finish_reason", "cause", "outcome", "score", "sub_scores", "final", "expected", "confidence",
                      "reasoning_available", "reasoning_chars", "usage", "cost", "seconds"}
    assert (r["served_provider"], r["served_model"], r["response_id"], r["model"]) == ("StubCo", "stub-1", "gen-1", "author/m")
    assert (r["final"], r["expected"], r["sub_scores"], r["cost"], r["usage"]["completion_tokens"], r["rejected"]) == ("4", "4", {"sum": 1.0}, 0.25, 7, [])
    assert r["params"] == {"model": "author/m", "temperature": run.CONFIG["temperature"], "seed": 0, "max_tokens": run.CONFIG["max_tokens"], "stream": True,
                           "stream_options": {"include_usage": True}, "provider": {"only": ["stubco"], "allow_fallbacks": False, "data_collection": "deny"},
                           "reasoning": {"effort": "high"}, "top_k": 40}
    assert rows["stub/1/1/q0"]["sub_scores"] == {"sum": 0.0} and rows["stub/1/2/q0"]["sub_scores"] is None
    assert "HTTP 403" in rows["stub/1/5/q0"]["error"] and "upstream died" in rows["stub/1/9/q0"]["error"] and "finish reason" in rows["stub/1/10/q0"]["error"]
    # the request as sent: a stream, no tools, and no header or field that names the user or the project
    sent = stub.seen[0]
    assert set(sent) == set(r["params"]) | {"messages"} and sent["messages"][0] == {"role": "system", "content": run.CONFIG["system"]}
    for h in stub.headers:
        assert set(h) <= {"accept-encoding", "content-type", "content-length", "host", "user-agent", "connection", "authorization"}, h
        assert h["authorization"] == f"Bearer {KEY}" and h["user-agent"].startswith("Python-urllib")
    # traces: one record per request with the whole reply as streamed and the reasoning; the row carries its hash
    traces = trace.read(trace.path_for(out))
    assert trace.path_for(out).name == "m.traces.jsonl.gz" and len(traces) == len(its)
    for it in its:
        t = traces[rows[it["id"]]["trace_sha256"]]
        assert t["id"] == it["id"] and t["prompt"] == it["prompt"] and t["system"] == run.CONFIG["system"] and trace.digest(t) == t["sha256"]
    t = traces[r["trace_sha256"]]
    assert (t["content"], t["reasoning"]) == (REPLIES["right"][0], THOUGHT) and r["reasoning_chars"] == len(THOUGHT)
    assert traces[rows["stub/1/6/q0"]["trace_sha256"]]["reasoning"] == "Added the numbers." and traces[rows["stub/1/10/q0"]["trace_sha256"]]["content"] == ""
    # the key is in neither file, even when the endpoint echoes it in an error
    assert "[key]" in rows["stub/1/8/q0"]["error"] and KEY not in _stored(out)
    # resume: only the failed requests go out again; a moderated or unanswered item is never asked twice
    stub.flaky, before = False, len(stub.seen)
    assert run.run(its, stub.url, "author/m", out, extra=extra, api_key=KEY, timeout=10) == 3 and len(stub.seen) == before + 3
    rows = score.load(out)
    assert by("outcome")[8:] == ["answered", "api_error", "api_error"] and len(trace.read(trace.path_for(out))) == len(its) + 1  # two failed again, with the same empty record
    s = score.summarize(rows)
    assert s["outcomes"] == {"answered": 5, "no_answer": 3, "truncated": 1, "timeout": 0, "api_error": 2} and s["items"] == 9 and s["score"] == round(400 / 9, 2)
    assert s["causes"] == {"content_filter": 1, "length": 1, "moderation": 1} and s["cost_usd"] == 2.0 and s["served_provider"] == "StubCo"
    # an endpoint that does not stream gives the same reply
    assert run.run(_items(["right"]), stub.url, "author/m", tmp_path / "whole.jsonl", extra={"stream": False}, timeout=10) == 1
    whole = score.load(tmp_path / "whole.jsonl")["stub/1/0/q0"]
    assert whole["trace_sha256"] == r["trace_sha256"] and whole["outcome"] == "answered" and whole["cost"] == 0.25 and "authorization" not in stub.headers[-1]


def test_rejected_parameter_is_dropped_once_and_recorded(stub, tmp_path):
    stub.reject = ["temperature", "seed"]
    out, its = tmp_path / "m.jsonl", _items(["right", "wrong", "badreq"])
    assert run.run(its, stub.url, "m", out, timeout=10) == 3
    assert [sorted(set(b) & {"temperature", "seed"}) for b in stub.seen] == [["seed", "temperature"], ["seed"], [], [], []], "one more request per rejected parameter, then none"
    rows = score.load(out)
    assert all(r["rejected"] == ["temperature", "seed"] and not {"temperature", "seed"} & set(r["params"]) and "max_tokens" in r["params"] for r in rows.values())
    assert [rows[i["id"]]["outcome"] for i in its] == ["answered", "answered", "api_error"], "a 400 that names no optional parameter is not sent again"


def test_parameter_the_listing_does_not_support_is_sent_and_recorded(stub, tmp_path):
    """An endpoint may drop a parameter without an error. The listing says which; the request is unchanged."""
    out, its = tmp_path / "m.jsonl", _items(["right", "wrong"])
    assert run.run(its, stub.url, "author/m", out, timeout=10) == 2
    assert all(r["unsupported"] is None for r in score.load(out).values()), "no listing: unknown"
    assert "not supported" not in score.render(*score.rank({"m": score.load(out)}, resamples=10))
    stub.listing = [{"supported_parameters": ["max_tokens", "seed"]}, {"supported_parameters": ["max_tokens"]}]
    out = tmp_path / "listed.jsonl"
    assert run.run(its, stub.url, "author/m", out, timeout=10) == 2 and stub.seen[-1]["temperature"] == run.CONFIG["temperature"]
    rows = score.load(out)
    assert all(r["unsupported"] == ["temperature"] and r["rejected"] == [] and r["params"]["temperature"] == run.CONFIG["temperature"] for r in rows.values())
    assert score.summarize(rows, resamples=10)["unsupported"] == {'["temperature"]': 2}
    assert "; temperature sent but not supported by the endpoint for this model (not applied)" in score.render(*score.rank({"m": rows}, resamples=10))


def test_timeout_is_its_own_outcome(stub, tmp_path):
    """A request the endpoint accepted and did not answer in time is `timeout`: scored 0, kept in the denominator and
    not sent again, unlike a failed request. Time-outs in a row stop the run as failures do."""
    out, its = tmp_path / "m.jsonl", _items(["right", "slow", "right"])
    assert run.run(its, stub.url, "m", out, timeout=0.2) == 3
    rows = score.load(out)
    assert [rows[i["id"]]["outcome"] for i in its] == ["answered", "timeout", "answered"]
    r = rows["stub/1/1/q0"]
    assert (r["cause"], r["score"], r["final"], r["finish_reason"]) == ("timeout", 0.0, None, None) and "TimeoutError" in r["error"]
    assert run.run(its, stub.url, "m", out, timeout=0.2) == 0 and len(stub.seen) == 3, "a time-out is not asked again"
    s = score.summarize(rows, resamples=10)
    assert s["outcomes"] == {"answered": 2, "no_answer": 0, "truncated": 0, "timeout": 1, "api_error": 0}
    assert s["items"] == 3 and s["score"] == round(200 / 3, 2) and s["causes"] == {"timeout": 1} and s["levels"][0]["timeout_rate"] == round(1 / 3, 4)
    assert s["levels"][0]["truncation_rate"] == 0 and s["levels"][0]["completed_only"] == 100.0
    assert run.run(_items(["slow"] * 5), stub.url, "m", tmp_path / "hung.jsonl", timeout=0.2) == run.CONFIG["max_consecutive_errors"]


def test_output_limit_is_sent_stored_and_shown(stub, tmp_path, monkeypatch, capsys):
    """The limit is the default unless --max-tokens gives the model's own, above or below it; what was sent is on every row
    and the summary names it. A reply that finished is scored even at the limit."""
    for name in ("OPENROUTER_API_KEY", "CIVICREASON_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)  # no .env here
    assert run.CONFIG["max_tokens"] == 128000 and run.options(max_tokens=32000, reasoning_effort="low") == {"reasoning": {"effort": "low"}, "max_tokens": 32000}
    monkeypatch.setattr(run, "build_items", lambda *a: _items(["right", "wrong"]))
    run.main(["--url", stub.url, "--model", "m", "--out", "full.jsonl", "--timeout", "10", "--reasoning-effort", "low"])
    text = capsys.readouterr().out
    assert stub.seen[-1]["max_tokens"] == 128000 and 'settings: output limit sent 128000; reasoning {"effort": "low"}' in text and "BELOW" not in text
    run.main(["--url", stub.url, "--model", "m", "--out", "low.jsonl", "--timeout", "10", "--max-tokens", "32000"])
    rows = score.load("low.jsonl")
    assert stub.seen[-1]["max_tokens"] == 32000 and all(r["params"]["max_tokens"] == 32000 and r["outcome"] == "answered" for r in rows.values())
    assert "settings: output limit sent 32000; reasoning not set (the endpoint applied its own default effort)" in capsys.readouterr().out
    assert score.summarize(rows, resamples=10)["max_tokens"] == {"32000": 2}
    run.main(["--url", stub.url, "--model", "m", "--out", "high.jsonl", "--timeout", "10", "--max-tokens", "300000"])  # a model's own maximum above the default
    assert stub.seen[-1]["max_tokens"] == 300000 and "settings: output limit sent 300000;" in capsys.readouterr().out
    # the stub reports 7 completion tokens for every reply and an ordinary stop: a reply that finished is scored even at a cap of 7
    run.main(["--url", stub.url, "--model", "m", "--out", "tiny.jsonl", "--timeout", "10", "--max-tokens", "7"])
    r = score.load("tiny.jsonl")["stub/1/0/q0"]
    assert (r["outcome"], r["score"], r["final"], r["finish_reason"], r["cause"]) == ("answered", 1.0, "4", "stop", None)


def _stored_row(level, n, mark, used, cap=32000, finish="stop", outcome="answered"):
    """One result row as a run leaves it, cut down to what the scorer reads; half of its tokens were reasoning."""
    return {"id": f"stub/{level}/{n}/q0", "tier": "foundations", "module": "stub", "level": level, "seed": n, "scenario": f"stub/{level}/{n}",
            "outcome": outcome, "score": mark, "finish_reason": finish, "params": {"max_tokens": cap, "reasoning": {"effort": "medium"}},
            "usage": {"completion_tokens": used, "completion_tokens_details": {"reasoning_tokens": used // 2}}}


def test_truncation_rule_and_budgets_from_stored_fields(tmp_path):
    """A hand-built result file, scored without any request: a reply is cut when it stopped for length and not when it came close to the cap, truncated rows at 0
    in the denominator, the three budget columns with the not-available case, the censored mark, mixed settings."""
    old = [_stored_row(1, n, 1.0, 1000) for n in range(6)] + [  # level 1: ten rows written under the 32,000 cap, all recorded as right or complete
        _stored_row(1, 6, 1.0, 20000), _stored_row(1, 7, 1.0, 31999),
        _stored_row(1, 8, 1.0, 32000, finish="length"),  # stopped by the cap: truncated
        _stored_row(1, 9, 0.0, 500, outcome="no_answer")]
    old += [_stored_row(2, n, 1.0, 1000) for n in range(4)] + [_stored_row(2, 4, 1.0, 5000, finish="length")]  # level 2: cut for length after a right answer
    new = [_stored_row(3, 0, 1.0, 40000, cap=64000), _stored_row(3, 1, 1.0, 64000, cap=64000, finish="length"), _stored_row(3, 2, 1.0, 10000, cap=64000),  # level 3: under the 64,000 cap
           {**_stored_row(3, 3, 0.0, 0, cap=64000, finish=None, outcome="timeout"), "usage": {}}]
    bare = {"id": "stub/4/0/q0", "module": "stub", "level": 4, "seed": 0, "scenario": "stub/4/0", "outcome": "answered", "score": 1.0}  # a row with no cap and no usage
    new[0]["params"]["reasoning"] = {"effort": "high"}
    path = tmp_path / "old.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in old + new + [bare]))
    assert all(r["outcome"] in ("answered", "no_answer", "timeout") for r in old + new), "nothing in the file says truncated"
    rows = score.load(path)
    cut = [i for i, r in rows.items() if r["outcome"] == "truncated"]
    assert cut == ["stub/1/8/q0", "stub/2/4/q0", "stub/3/1/q0"] and all(rows[i]["score"] == 0 for i in cut) and rows["stub/1/7/q0"]["score"] == 1.0
    s = score.summarize(rows, resamples=50)
    assert s["items"] == 20 and s["outcomes"] == {"answered": 15, "no_answer": 1, "truncated": 3, "timeout": 1, "api_error": 0}
    assert s["score"] == round((80 + 80 + 50 + 100) / 4, 2), "a truncated reply scores 0 and stays in the denominator"
    assert s["cut_below_cap"] == 1 and score.cut_short(rows["stub/2/4/q0"]) and not score.cut_short(rows["stub/1/8/q0"]), "stopped for length at 5,000 of 32,000: not by the cap"
    assert s["max_tokens"] == {"32000": 15, "64000": 4, "not set": 1} and s["reasoning"] == {"not set": 1, '{"effort": "high"}': 1, '{"effort": "medium"}': 18}
    table = {r["row"]: r for r in s["levels"]}
    assert list(table) == ["all", "foundations", "foundations/1", "foundations/2", "foundations/3", "foundations/4"]
    one, two, three, four = (table[f"foundations/{lv}"] for lv in (1, 2, 3, 4))
    # level 1: 8 of 10 right; one over 16,000 and one at 31,999 fall out of the 16,000 budget; 64,000 cannot be known for the truncated row
    assert (one["responses"], one["score"], one["ci"], one["interval"]) == (10, 80.0, score.wilson(8, 10), "wilson") and one["ci"][0] < 80 < one["ci"][1]
    assert (one["truncation_rate"], one["censored"], one["complete_no_answer_rate"], one["completed_only"]) == (0.1, False, 0.1, round(800 / 9, 2))
    assert one["within"] == {"16000": 60.0, "32000": 80.0, "64000": None, "128000": None}
    assert one["tokens"] == {"median": 1000, "p90": 31999, "max": 32000, "reasoning_share": 0.5, "reasoning_median": 500, "answer_median": 500, "reasoning_reported": 10}
    # level 2: one of five truncated is over the 10% line
    assert (two["score"], two["truncation_rate"], two["censored"], two["within"]) == (80.0, 0.2, True, {"16000": 80.0, "32000": 80.0, "64000": None, "128000": None})
    # level 3, run at 64,000: every budget up to its own limit is known, 128,000 is not, and the time-out is neither truncated nor complete
    assert (three["score"], three["truncation_rate"], three["timeout_rate"], three["completed_only"]) == (50.0, 0.25, 0.25, 100.0)
    assert three["within"] == {"16000": 25.0, "32000": 25.0, "64000": 50.0, "128000": None} and three["censored"]
    assert four["within"] == {"16000": None, "32000": None, "64000": None, "128000": None} and four["tokens"] == {"median": None, "p90": None, "max": None, "reasoning_share": None, "reasoning_median": None, "answer_median": None, "reasoning_reported": 0}
    assert table["all"]["within"]["64000"] is None and table["all"]["score"] == s["score"] and table["all"]["ci"] == s["score_ci"] and table["all"]["interval"] == "bootstrap"
    assert score.wilson(0, 18) == [0.0, 17.59] and score.wilson(18, 18) == [82.41, 100.0], "an interval with width where the bootstrap of a cell of all zeros has none"
    text = score.render(*score.rank({"old": rows}, resamples=50))
    assert "output limit sent MIXED" in text and "BELOW" not in text and "reasoning MIXED" in text
    assert "WARNING: 1 replies stopped for length BEFORE the output cap" in text
    line = {ln.split()[0]: ln for ln in text.splitlines() if ln.startswith("  foundations/")}
    assert line["foundations/1"].split()[-4:] == ["60.0", "80.0", "n/a", "n/a"] and "CENSORED" not in line["foundations/1"] and " w " in line["foundations/1"]
    assert line["foundations/2"].endswith("CENSORED") and line["foundations/3"].split()[-5:] == ["25.0", "25.0", "50.0", "n/a", "CENSORED"]


def test_tokens_by_level_split_into_reasoning_and_answer():
    """Output tokens per response by level, with the reasoning count read where the endpoint puts it (under
    `completion_tokens_details` or at the top level of `usage`) and never made up where it gives none."""
    rows = [{**_stored_row(1, n, 1.0, used, cap=64000), "usage": {"completion_tokens": used, "completion_tokens_details": {"reasoning_tokens": think}}}
            for n, (used, think) in enumerate([(1000, 900), (2000, 1500), (4000, 3900)])]
    rows += [{**_stored_row(2, n, 1.0, used, cap=64000), "usage": {"completion_tokens": used, "reasoning_tokens": think}} for n, (used, think) in enumerate([(1000, 0), (3000, 2400)])]
    rows += [{**_stored_row(2, 2, 1.0, 9000, cap=64000), "usage": {"completion_tokens": 9000}}]  # one reply of level 2 without a reasoning count
    rows += [{**_stored_row(3, n, 1.0, used, cap=64000), "usage": {"completion_tokens": used, "completion_tokens_details": {}}} for n, used in enumerate([700, 800])]
    rows = {r["id"]: r for r in rows}
    assert [score.thought(r) for r in rows.values()] == [900, 1500, 3900, 0, 2400, None, None, None]
    s = score.summarize(rows, resamples=10)
    table = {r["row"]: r["tokens"] for r in s["levels"]}
    assert table["foundations/1"] == {"median": 2000, "p90": 4000, "max": 4000, "reasoning_share": 0.9, "reasoning_median": 1500, "answer_median": 100, "reasoning_reported": 3}
    # level 2: the split is over the two replies that carry a count; the third counts in the output tokens alone
    assert table["foundations/2"] == {"median": 3000, "p90": 9000, "max": 9000, "reasoning_share": 0.6, "reasoning_median": 0, "answer_median": 600, "reasoning_reported": 2}
    assert table["foundations/3"] == {"median": 700, "p90": 800, "max": 800, "reasoning_share": None, "reasoning_median": None, "answer_median": None, "reasoning_reported": 0}
    assert table["foundations"] == table["all"] and table["all"]["reasoning_reported"] == 5 and table["all"]["reasoning_share"] == round(8700 / 11000, 4)
    text = score.render(*score.rank({"m": rows}, resamples=10))
    head = next(ln for ln in text.splitlines() if ln.startswith("  by level")).split()
    cells = {ln.split()[0]: ln.split() for ln in text.splitlines() if ln.startswith("  foundations/")}
    at = head.index("p50") - 1  # "by level" and "95% interval" are two words each in the heading, and so is an interval with its comma in a row
    assert head[at:at + 9] == ["tok", "p50", "p90", "max", "reas", "p50", "ans", "p50", "reas"]
    assert cells["foundations/1"][-10:-4] == ["2000", "4000", "4000", "1500", "100", "90.0"] and cells["foundations/2"][-7:-4] == ["0", "600", "60.0"]
    assert cells["foundations/3"][-10:-4] == ["700", "800", "800", "n/r", "n/r", "n/r"] and "n/r: not reported, the endpoint gave no reasoning count" in text


def test_top_dilemmas_levels_show_their_two_questions_apart():
    """From level 8 a Dilemmas scenario asks its own question (q0) and the search (q1): the table by level has a row
    for each beside the level's row, which stays their mean. Files written before version 0.3 are not split."""
    def row(level, seed, q, s, version="0.3"):
        return {"id": f"knot/{level}/{seed}/q{q}", "tier": "dilemmas", "module": "knot", "level": level, "seed": seed, "scenario": f"knot/{level}/{seed}",
                "outcome": "answered", "score": s, "spec_version": version}
    made = [row(7, n, q, 1.0) for n in range(4) for q in (0, 1)] + [row(8, n, 0, 1.0) for n in range(4)] + [row(8, n, 1, float(n == 0)) for n in range(4)]
    table = {r["row"]: r for r in score.summarize({r["id"]: r for r in made}, resamples=20)["levels"]}
    assert list(table) == ["all", "dilemmas", "dilemmas/7", "dilemmas/8", "dilemmas/8/own", "dilemmas/8/search"]
    assert [table[k]["score"] for k in ("dilemmas/8", "dilemmas/8/own", "dilemmas/8/search")] == [62.5, 100.0, 25.0]
    assert table["dilemmas/8/search"]["responses"] == 4 and table["dilemmas/8/search"]["ci"] == score.wilson(1, 4)
    old = {r["id"]: {**r, "spec_version": "0.2"} for r in made}
    assert [r["row"] for r in score.summarize(old, resamples=20)["levels"]] == ["all", "dilemmas", "dilemmas/7", "dilemmas/8"]
    assert "dilemmas/8/search" in score.render(*score.rank({"m": {r["id"]: r for r in made}}, resamples=20))


def test_cost_cap_stops_and_resumes(stub, tmp_path, capsys):
    out, its = tmp_path / "m.jsonl", _items(["right"] * 5 + ["broke", "right"])
    assert run.run(its, stub.url, "m", out, timeout=10, max_cost=0.6) == 3 and run.spent(out) == 0.75
    assert "cap of 0.6 USD" in capsys.readouterr().err
    assert run.run(its, stub.url, "m", out, timeout=10, max_cost=0.6) == 0 and len(stub.seen) == 3, "at the cap nothing more is sent"
    assert run.run(its, stub.url, "m", out, timeout=10, max_cost=5) == 2 and run.spent(out) == 1.25  # then HTTP 402: a clean stop, no row
    assert "402" in capsys.readouterr().err and len(score.load(out)) == 5 and len(stub.seen) == 6


def test_concurrency_sends_several_at_once_and_writes_the_same_rows(stub, tmp_path):
    """--concurrency N keeps N requests in flight. The rows are those of a one-at-a-time run, written as the replies
    finish, and each says how many were in flight; at 1 nothing about a row changes."""
    out, its = tmp_path / "m.jsonl", _items(["slow"] * 4 + ["right", "wrong"])
    t0 = time.time()
    assert run.run(its, stub.url, "m", out, timeout=10, concurrency=4) == 6
    assert time.time() - t0 < 1.8, "four replies that take 0.6 s each were waited for together"
    rows = score.load(out)
    assert [rows[i["id"]]["score"] for i in its] == [1.0] * 5 + [0] and all(r["concurrency"] == 4 for r in rows.values())
    assert len(out.read_text().splitlines()) == 6 and {r["trace_sha256"] for r in rows.values()} == set(trace.read(trace.path_for(out)))
    assert run.run(its, stub.url, "m", out, timeout=10, concurrency=4) == 0 and len(stub.seen) == 6, "resumable as before"
    one = tmp_path / "one.jsonl"
    assert run.run(its[4:], stub.url, "m", one, timeout=10) == 2 and all("concurrency" not in r for r in score.load(one).values())
    stub.reject = ["temperature", "seed"]
    assert run.run(_items(["right"] * 4, module="picky"), stub.url, "m", out, timeout=10, concurrency=4) == 4
    assert all(r["rejected"] == ["temperature", "seed"] for i, r in score.load(out).items() if i.startswith("picky")), "named once, however many requests met the refusal"


def test_concurrency_stops_as_one_at_a_time_does_and_lets_requests_in_flight_finish(stub, tmp_path, capsys, monkeypatch):
    out, its = tmp_path / "m.jsonl", _items(["right"] * 8)
    n = run.run(its, stub.url, "m", out, timeout=10, max_cost=0.6, concurrency=2)
    assert 3 <= n <= 4 and run.spent(out) == 0.25 * n, "the cap is checked before each request, so one request in flight can pass it"
    assert capsys.readouterr().err.count("cap of 0.6 USD") == 1 and run.run(its, stub.url, "m", out, timeout=10, max_cost=0.6, concurrency=2) == 0
    capsys.readouterr()  # the second run said once more that the cap is reached
    n = run.run(_items(["slow"] * 9), stub.url, "m", tmp_path / "hung.jsonl", timeout=0.2, concurrency=2)
    assert run.CONFIG["max_consecutive_errors"] <= n <= run.CONFIG["max_consecutive_errors"] + 1 and capsys.readouterr().err.count("stopping:") == 1
    assert run.run(_items(["right", "broke", "right", "right"]), stub.url, "m", tmp_path / "broke.jsonl", timeout=10, concurrency=2) <= 3
    assert "402" in capsys.readouterr().err and "stub/1/1/q0" not in score.load(tmp_path / "broke.jsonl"), "HTTP 402 stops the run and leaves no row"
    calls = itertools.count()

    def before(item_id):  # a launcher whose server is gone says so by raising here
        if next(calls) == 2:
            raise RuntimeError("server gone")

    with pytest.raises(RuntimeError, match="server gone"):
        run.run(_items(["right"] * 6), stub.url, "m", tmp_path / "gone.jsonl", timeout=10, before=before, concurrency=2)
    assert 2 <= len(score.load(tmp_path / "gone.jsonl")) <= 3, "what was in flight is on record; nothing more was sent"
    for name in ("OPENROUTER_API_KEY", "CIVICREASON_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)  # no .env here
    got, flags = {}, ["--url", stub.url, "--model", "m", "--out", "x.jsonl"]
    monkeypatch.setattr(run, "build_items", lambda *a: _items(["right"]))
    monkeypatch.setattr(run, "run", lambda *a, **k: got.update(k) or 0)
    run.main(flags + ["--concurrency", "3"])
    assert got["concurrency"] == 3
    for bad in (["--concurrency", "0"], ["--concurrency", "2", "--batch"]):
        with pytest.raises(SystemExit):
            run.main(flags + bad)


def test_key_from_environment_or_file(stub, tmp_path, monkeypatch, capsys):
    for name in ("FAKE_KEY", "OPENROUTER_API_KEY", "CIVICREASON_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)  # no .env here
    keyfile = tmp_path / "keyfile"
    keyfile.write_text(f"# a comment\nexport OTHER = 1\nCIVICREASON_API_KEY='sk-second'\nFAKE_KEY=\"{KEY}\"\n")
    home = "https://openrouter.ai/api/v1"
    assert run.api_key("FAKE_KEY", url=home) is None and run.api_key("FAKE_KEY", tmp_path / "missing", home) is None
    assert run.api_key("FAKE_KEY", keyfile, home) == KEY and run.api_key("ABSENT", keyfile, home) == "sk-second"
    monkeypatch.setenv("CIVICREASON_API_KEY", "sk-env-second")
    assert run.api_key("FAKE_KEY", keyfile, home) == "sk-env-second", "the environment comes before the file"
    monkeypatch.setenv("FAKE_KEY", KEY)
    assert run.api_key("FAKE_KEY", keyfile, home) == KEY
    monkeypatch.setattr(run, "build_items", lambda *a: _items(["right", "flaky"]))
    run.main(["--url", stub.url, "--model", "m", "--out", "runs/m.jsonl", "--key-env", "FAKE_KEY", "--provider-only", "a,b", "--no-fallbacks",
              "--reasoning-effort", "low", "--max-cost", "9", "--timeout", "10"])
    io = capsys.readouterr()
    assert stub.headers[0]["authorization"] == f"Bearer {KEY}" and KEY not in io.out + io.err + _stored(tmp_path / "runs" / "m.jsonl")
    assert stub.seen[0]["provider"] == {"only": ["a", "b"], "allow_fallbacks": False} and stub.seen[0]["reasoning"] == {"effort": "low"}


def test_key_from_a_file_goes_to_openrouter_only(stub, tmp_path, monkeypatch, capsys):
    """A key the runner found by itself in a .env file is sent to https://openrouter.ai and its subdomains and nowhere
    else. A key in the environment was put there for the run and is sent wherever the run points."""
    for name in ("OPENROUTER_API_KEY", "CIVICREASON_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(f"OPENROUTER_API_KEY={KEY}\n")  # a made-up key in a made-up file
    for url in ("https://openrouter.ai/api/v1", "https://OpenRouter.ai/api/v1/chat/completions", "https://eu.openrouter.ai/api/v1", "https://openrouter.ai:443/api/v1"):
        assert run.api_key(url=url) == KEY and capsys.readouterr().err == ""
    for url in (stub.url, "http://openrouter.ai/api/v1", "https://openrouter.ai.example.com/v1", "https://notopenrouter.ai/v1", "https://example.com/openrouter.ai",
                "https://openrouter.ai@example.com/v1", "https://example.com/v1?host=openrouter.ai", "https://openrouter.ai.:443/v1", "openrouter.ai/api/v1", ""):
        assert run.api_key(url=url) is None, url
        err = capsys.readouterr().err
        assert "OPENROUTER_API_KEY" in err and "environment variable" in err and KEY not in err
    monkeypatch.setattr(run, "build_items", lambda *a: _items(["right"]))
    args = ["--url", stub.url, "--model", "m", "--timeout", "10", "--out"]
    run.main(args + ["runs/file.jsonl"])
    io = capsys.readouterr()
    assert "authorization" not in stub.headers[-1] and "no key is sent" in io.err and KEY not in io.out + io.err + _stored(tmp_path / "runs" / "file.jsonl")
    run.main(args + ["runs/batch.jsonl", "--batch", "--batch-poll", "0"])  # the batch path takes its key the same way
    assert not any("authorization" in h for h in stub.headers) and len(stub.batches) == 1 and "no key is sent" in capsys.readouterr().err
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-from-the-environment")
    run.main(args + ["runs/env.jsonl"])
    io = capsys.readouterr()
    assert stub.headers[-1]["authorization"] == "Bearer sk-from-the-environment" and "no key is sent" not in io.err and "sk-from" not in io.out + io.err


FIRST = run.CONFIG["tiers"]["dilemmas"]["seeds"][0]


def test_the_public_seeds_can_be_worked_out_by_anyone():
    seeds = [int(hashlib.sha256(f"CivicReason 1.0 public seed {n}".encode()).hexdigest()[:7], 16) for n in range(1, 7)]
    assert all(t["seeds"] == seeds for t in run.CONFIG["tiers"].values())


def _only(*modules, **more):
    """The config with these modules alone, at levels 1 to 5: a scenario of the last level can take a minute to draw."""
    return {**run.CONFIG, "levels": [1, 2, 3, 4, 5], "tiers": {t: {**v, "modules": [m for m in v["modules"] if m in modules]} for t, v in run.CONFIG["tiers"].items()}, **more}


def test_subset_run_is_part_of_the_full_run_and_scores(stub, tmp_path, monkeypatch):
    for name in ("OPENROUTER_API_KEY", "CIVICREASON_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)  # no .env here
    full = run.build_items(_only("evenhanded", "claims"))
    ids = lambda its: [i["id"] for i in its]
    assert run.subset(full) == full and ids(run.subset(full, per_cell=1)) == [i["id"] for i in full if i["seed"] == FIRST], "seeds are taken in config order"
    part = run.subset(full, ["foundations", "dilemmas"], ["evenhanded", "claims"], [4, 5], 1)  # evenhanded asks every scenario twice
    assert {(i["tier"], i["module"], i["level"], i["seed"]) for i in part} == {(t, m, lv, FIRST) for t, m in (("foundations", "evenhanded"), ("dilemmas", "claims")) for lv in (4, 5)}
    assert not run.subset(full, ["dilemmas"], ["evenhanded"]) and {i["level"] for i in run.subset(full, levels=[2])} == {2}
    copies = lambda its: sorted(i["pair"] for i in its if i["pair"])
    assert copies(part) and all(copies(part).count(p) == copies(full).count(p) for p in copies(part)), "both copies of a paired item are kept"
    flags = ["--tiers", "foundations,dilemmas", "--modules", "evenhanded,claims", "--levels", "4,5", "--per-cell", "1", "--timeout", "10", "--url", stub.url, "--model", "m", "--out"]
    run.main(flags + ["runs/direct.jsonl"])
    run.main(flags + ["runs/batch.jsonl", "--batch", "--batch-poll", "0"])  # the batch path gets the same items
    rows = score.load("runs/direct.jsonl")
    assert sorted(rows) == sorted(ids(part)) == sorted(score.load("runs/batch.jsonl")) and set(rows) < set(ids(full))
    s = score.summarize(rows, resamples=50)
    assert s["items"] == len(score.items(rows)) > 0 and s["outcomes"]["answered"] == len(rows) and s["headline_ci"] is None, "one scenario a cell gives no interval"
    assert {t: list(d["children"]) for t, d in s["tree"]["children"].items()} == {"dilemmas": ["claims"], "foundations": ["evenhanded"]}
    assert all(list(m["children"]) == ["4", "5"] for d in s["tree"]["children"].values() for m in d["children"].values())
    assert set(score.items(rows)) == {i["pair"] or i["id"] for i in part} < {i["pair"] or i["id"] for i in full}, "scored items too, a pair counting once"
    with pytest.raises(SystemExit):
        run.main(flags + ["runs/none.jsonl", "--modules", "nowhere"])


def test_trace_command(stub, tmp_path, capsys):
    out, summary = tmp_path / "m.jsonl", tmp_path / "summary.json"
    its = _items(["right", "silent", "summary"]) + _items(["wrong", "cut"], tier="dilemmas", module="knot")
    assert run.run(its, stub.url, "m", out, timeout=10) == 5
    score.main([str(out), "--out", str(summary)])
    tree = json.loads(summary.read_text())["models"]["m"]["tree"]
    assert list(tree["children"]) == ["dilemmas", "foundations"] and tree["children"]["dilemmas"]["children"]["knot"]["no_answer_rate"] == 0.5
    capsys.readouterr()
    show = lambda *args: (trace.main([str(summary), str(out), *args]), capsys.readouterr().out)[1]
    text = show("--node", "foundations/stub/1")
    assert text.splitlines()[0].startswith(f"whole file: score {tree['score']}") and "    foundations/stub/1: score 66.67" in text
    assert "child 0: score 100.0" in text and "stub/1/0/q0  answered  1.0" in text and "stub/1/1/q0  no_answer  0.0" in text and "knot/" not in text.split("requests under")[1]
    assert "knot/1/1/q0  truncated  0.0  length" in show("--node", "/") and "knot/1/1/q0  truncated" in show("--node", "dilemmas")
    text = show("--item", "stub/1/0/q0")
    assert "foundations/stub/1/0: score 100.0" in text and "outcome answered; score 1.0; sub-scores {'sum': 1.0}" in text and "served by StubCo as stub-1" in text
    assert "expected answer: 4" in text and "final answer: 4" in text and "matches the row" in text
    assert its[0]["prompt"] in text and REPLIES["right"][0] in text and f"--- reasoning (full) ---\n{THOUGHT}" in text
    assert "--- reasoning (summary) ---\nAdded the numbers." in show("--item", "stub/1/2/q0")
    for bad in (["--node", "foundations/nowhere"], ["--item", "stub/9/9/q9"]):
        with pytest.raises(SystemExit):
            trace.main([str(summary), str(out), *bad])
    # a trace file torn by a crash is mended before the next run appends to it, and a row whose trace is gone says so
    path = trace.path_for(out)
    path.write_bytes(path.read_bytes()[:-len(trace._pack(list(trace.read(path).values())[-1])) // 2])
    assert len(trace.read(path)) == 4 and run.run(its + _items(["right"], module="late"), stub.url, "m", out, timeout=10) == 1
    assert len(trace.read(path)) == 5 and score.load(out)["late/1/0/q0"]["trace_sha256"] in trace.read(path)
    assert "MISSING OR DOES NOT MATCH" in show("--item", "knot/1/1/q0") and "matches the row" in show("--item", "knot/1/0/q0")


def test_ids_name_the_point_and_a_run_can_name_points(stub, tmp_path, monkeypatch, capsys):
    """Level n is the n-th point that the config lists for the module; the id has the point. --points names points of the dial: those between two levels have no level."""
    monkeypatch.chdir(tmp_path)
    its = run.build_items(_only("robust", levels=[1, 4]), seeds=[7]) + run.build_items(_only("claims"), seeds=[7])
    at = {(i["module"], i["level"]): i["point"] for i in its}
    assert at == {("robust", 1): 1, ("robust", 4): 7, ("claims", 1): 1, ("claims", 2): 2, ("claims", 3): 3, ("claims", 4): 5, ("claims", 5): 7}
    assert {i["id"] for i in its if i["module"] == "robust" and i["level"] == 4} == {"robust/p7/7/q0"} and all(i["id"].startswith(i["scenario"] + "/q") for i in its)
    with pytest.raises(ValueError, match=r"claims 11 \(it has 1 to 10\)"):
        run.build_items(_only("claims", points={"default": [1, 11], "modules": {}}))
    flags = ["--url", stub.url, "--model", "m", "--timeout", "10", "--modules", "claims", "--per-cell", "1", "--out", "c.jsonl"]
    for bad in (["--points", "10,11"], ["--points", "3,2"], ["--points", '{"nowhere": [1]}'], ["--points", "1", "--levels", "1"], ["--points", "1", "--stop-early"]):
        with pytest.raises(SystemExit):
            run.main(flags + bad)
    assert "claims 11 (it has 1 to 10)" in capsys.readouterr().err and not stub.seen
    run.main(flags + ["--points", "4"])
    assert "1 rows at points of a dial that are no level here" in capsys.readouterr().out
    run.main(flags + ["--points", '{"claims": [2, 4]}'])
    rows = [json.loads(line) for line in (tmp_path / "c.jsonl").read_text().splitlines()]
    assert {(r["id"].split("/q")[0], r["level"], r["point"]) for r in rows} == {(f"claims/p2/{FIRST}", 2, 2), (f"claims/p4/{FIRST}", None, 4)} and len(rows) == len(stub.seen), "the point of the first run is not asked again"
    run.main(flags + ["--levels", "2"])
    assert len(stub.seen) == len(rows), "level 2 is point 2, which is on record"
    (tmp_path / "old.jsonl").write_text(json.dumps({"id": "claims/1/101/q0", "module": "claims", "level": 1, "outcome": "answered", "score": 1.0}) + "\n")
    with pytest.raises(SystemExit):
        run.main(flags[:-1] + ["old.jsonl", "--levels", "2"])
    assert "before version 0.6" in capsys.readouterr().err


def test_the_order_is_shuffled_and_the_same_for_any_part(stub, tmp_path, monkeypatch):
    its = run.build_items(_only("evenhanded", "claims"))
    ids = lambda part: [i["id"] for i in run.shuffled(part)]
    whole = ids(its)
    assert whole != [i["id"] for i in its] and sorted(whole) == sorted(i["id"] for i in its) and ids(its[::-1]) == whole
    for part in (run.subset(its, levels=[2, 5]), run.subset(its, modules=["evenhanded"]), run.subset(its, per_cell=2)):
        assert ids(part) == [i for i in whole if i in set(ids(part))]
    assert all((b == a[:-1] + "b") for a, b in zip(whole, whole[1:]) if a.endswith("a")), "the two copies of a paired item go together"
    cells = [{"id": f"{m}/p{p}/{seed}/q0", "level": lv} for t, m, _ in score.modules() for lv, p in enumerate(score.points_of(m, run.CONFIG["points"]), 1) for seed in run.CONFIG["tiers"][t]["seeds"]]
    levels = [i["level"] for i in run.shuffled(cells)]  # every scenario of the benchmark by its id, none of them made
    assert len(levels) == 1080 and all(abs(levels[:540].count(n) / 180 - .5) < .15 for n in range(1, 7)), "half a run has about half of every level"
    monkeypatch.chdir(tmp_path)
    part = ids(run.subset(its, modules=["claims"], levels=[1, 2], per_cell=2))
    flags = ["--url", stub.url, "--model", "m", "--timeout", "10", "--modules", "claims", "--levels", "1,2", "--per-cell", "2", "--out"]
    run.main(flags + ["a.jsonl"])
    assert [json.loads(line)["id"] for line in (tmp_path / "a.jsonl").read_text().splitlines()] == part
    run.main(flags + ["b.jsonl", "--batch", "--batch-poll", "0"])
    assert [r["custom_id"].replace("-", "/") for r in json.loads(stub.submitted[0])["requests"]] == part


def test_several_processes_make_the_same_items(monkeypatch):
    cfg = _only("redline", "procedure")  # 60 scenarios, the least that is shared out
    one, many = run.build_items(cfg), run.build_items(cfg, workers=2)
    plain = lambda its: [{k: v for k, v in it.items() if not callable(v)} for it in its]
    assert plain(one) == plain(many) and all(it["score"](it["expected"]) == 1 for it in many)
    from civicreason.modules import procedure
    def broken(seed, point):
        raise ValueError(f"seed {seed}")
    monkeypatch.setattr(procedure, "make", broken)
    with pytest.raises(RuntimeError) as e:
        run.build_items({**cfg, "seeds_sha256": "ab" * 32}, [2 ** 70 + n for n in range(6)], workers=2)
    assert str(2 ** 70)[:12] not in str(e.value) and e.value.__suppress_context__, "an error in another process does not show an unpublished seed either"


def _dial(cases):
    """Stub items by level, {level: cases}, at the points the config's default list gives the levels."""
    out = []
    for level, words in cases.items():
        point = run.CONFIG["points"]["default"][level - 1]
        out += [{**it, "id": f"stub/p{point}/{it['seed']}/q0", "scenario": f"stub/p{point}/{it['seed']}", "level": level, "point": point} for it in _items(words)]
    return out


def test_stop_early(stub, tmp_path, monkeypatch, capsys):
    """Two levels running under 10: the rest is written down as not sent, counts as 0 and is marked; a later run without the option sends it."""
    its = _dial({1: ["right"] * 2, 2: ["wrong"] * 2, 3: ["right", "wrong"], 4: ["wrong"] * 2, 5: ["wrong"] * 2, 6: ["right"] * 2})
    full, out = tmp_path / "full.jsonl", tmp_path / "early.jsonl"
    run.run(its, stub.url, "m", full, timeout=10)
    early = lambda **kw: run.run_early(its[::-1], lambda part: run.run(part, stub.url, "m", out, timeout=10, **kw), out, "m")
    assert early(max_cost=0.6) == 3 and all(r["outcome"] == "answered" for r in score.load(out).values()), "a run cut off by the cost cap is not stopped early"
    assert "stopping early" not in capsys.readouterr().err
    assert early() == 7 and "stopping early at level 5" in capsys.readouterr().err
    rows, whole = score.load(out), score.load(full)
    assert {r["level"] for r in rows.values() if r["outcome"] == "not_sent"} == {6} and len(rows) == 12 and len(out.read_text().splitlines()) == 12
    assert early() == 0 and len(out.read_text().splitlines()) == 12
    assert score.stop_level(whole) == 5 and score.stopped(whole).keys() == rows.keys(), "the rule applied to a finished file gives the same"
    a, b, c = (score.summarize(r, resamples=50) for r in (rows, whole, score.stopped(whole)))
    assert a["headline"] == c["headline"] == 1.5 and b["headline"] == 2.5 and a["score"] == c["score"] == 25.0 and (a["stopped_early"], b["stopped_early"]) == (5, None)
    assert a["outcomes"]["not_sent"] == 2 and a["requests"] == 10 and a["tokens_per_request"] == b["tokens_per_request"] and a["levels"][-1]["responses"] == 0 and a["reach"]["from_level_1"]
    assert score.compare(whole, rows, resamples=50)["diff"] == 1.0, "a level that was not sent counts as 0 against a model that was asked"
    text = score.render(*score.rank({"early": rows, "full": whole}, resamples=50))
    assert "early  stopped early at level 5" in text and "NOT SENT" in text and "full  stopped" not in text and "PARTIAL" not in text
    assert run.run(its, stub.url, "m", out, timeout=10) == 2 and score.summarize(score.load(out), resamples=50)["headline"] == 2.5 and score.summarize(score.load(out), resamples=50)["stopped_early"] is None
    good = _dial({1: ["right"], 2: ["wrong"], 3: ["right"], 4: ["wrong"]})
    assert run.run_early(good, lambda part: run.run(part, stub.url, "m", tmp_path / "g.jsonl", timeout=10), tmp_path / "g.jsonl", "m") == 4 and score.stop_level(score.load(tmp_path / "g.jsonl")) is None
    monkeypatch.chdir(tmp_path)  # from the command line, on real questions, which the stub answers wrong
    run.main(["--url", stub.url, "--model", "m", "--timeout", "10", "--modules", "colonies", "--levels", "1,2,3", "--per-cell", "2", "--stop-early", "--out", "cli.jsonl"])
    io = capsys.readouterr()
    assert "4 rows written in this run; 4 of 6 requests on record" in io.out and "cli  stopped early at level 2" in io.out and "2 questions above are not sent" in io.err


def test_unpublished_seeds_stay_out_of_the_files(stub, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    seeds = [2 ** 127 + 12345678901234567, 2 ** 126 + 98765432109876543]
    (tmp_path / "secret").write_text("\n".join(map(str, seeds)))
    flags = ["--url", stub.url, "--model", "m", "--timeout", "10", "--modules", "claims,evenhanded,robust", "--levels", "1", "--out"]
    run.main(flags + ["runs/m.jsonl", "--seeds-file", "secret"])
    run.main(flags + ["runs/b.jsonl", "--seeds-file", "secret", "--batch", "--batch-poll", "0"])
    io = capsys.readouterr()
    rows, sha = score.load("runs/m.jsonl"), hashlib.sha256(",".join(map(str, seeds)).encode()).hexdigest()
    assert {r["seeds_sha256"] for r in rows.values()} == {sha} and {r["seed"] for r in rows.values()} == {1, 2} == {r["params"]["seed"] for r in rows.values()}
    assert f"claims/p1/{sha[:8]}_2/q0" in rows and set(rows) == set(score.load("runs/b.jsonl")) and "warning: a seed" not in io.err
    everything = io.out + io.err + _stored(tmp_path / "runs" / "m.jsonl") + json.dumps(stub.seen) + b"".join(stub.submitted).decode()
    assert not any(str(s) in everything for s in seeds) and "secret" not in everything
    (tmp_path / "other").write_text("5, 6")
    assert run.secret_seeds(tmp_path / "other") == ([5, 6], hashlib.sha256(b"5,6").hexdigest()) and "found by trying" in capsys.readouterr().err
    (tmp_path / "bad").write_text("5, 5")
    for bad in (["--seeds-file", "bad"], ["--seeds-file", "nowhere"], ["--seeds-file", run.__file__], ["--seeds-file", "secret", "--seeds", "1"]):
        with pytest.raises(SystemExit):
            run.main(flags + ["x.jsonl", *bad])
    from civicreason.dilemmas import claims
    monkeypatch.setattr(claims, "make", lambda seed, level: 1 / 0 if level else None)
    with pytest.raises(RuntimeError) as e:
        run.build_items(_only("claims", seeds_sha256=sha), seeds)
    assert not any(str(s) in str(e.value) for s in seeds) and "no scenario could be made" in str(e.value)
