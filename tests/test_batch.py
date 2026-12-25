"""CivicReason batch path against the local stub endpoint of test_runner. No request leaves this machine."""
import json

import pytest

from civicreason import batch, run, score, trace
from test_runner import KEY, THOUGHT, _dial, _items, _stored, stub  # noqa: F401  (stub is a fixture)


def test_batch_submit_poll_results(stub, tmp_path, capsys):
    out, its = tmp_path / "m.jsonl", _items(["right", "wrong", "silent", "flaky", "moderated"])
    extra = run.options(["stubco"], True, True, "high")
    go = lambda **kw: batch.run_batch(its, stub.url, "author/m", out, extra=extra, api_key=KEY, chunk=2, poll=0, sleep=lambda s: None, **kw)
    assert go() == 5 and len(stub.batches) == 3
    first = json.loads(stub.submitted[0], object_pairs_hook=list)
    assert [k for k, _ in first] == ["endpoint", "model", "completion_window", "provider", "requests"], "the endpoint refuses a body with `requests` not last"
    sub = json.loads(stub.submitted[0])
    assert (sub["endpoint"], sub["model"], sub["completion_window"]) == ("/v1/chat/completions", "author/m", "24h")
    assert sub["provider"] == {"only": ["stubco"], "allow_fallbacks": False} and "data_collection" in capsys.readouterr().err
    assert [r["custom_id"] for r in sub["requests"]] == ["stub-1-0-q0", "stub-1-1-q0"]
    body = sub["requests"][0]["body"]
    assert set(body) == {"model", "messages", "temperature", "seed", "max_tokens", "reasoning"} and body["reasoning"] == {"effort": "high"}
    assert all(set(h) <= {"accept-encoding", "content-type", "content-length", "host", "user-agent", "connection", "authorization"} for h in stub.headers)
    # results come back paginated and out of order; rows and traces are the ones the direct path writes
    rows = score.load(out)
    assert [rows[i["id"]]["outcome"] for i in its] == ["answered", "answered", "no_answer", "api_error", "no_answer"] and stub.pages == 5
    assert rows["stub/1/4/q0"]["cause"] == "moderation" and [rows[i["id"]]["batch"] for i in its] == ["batch-0", "batch-0", "batch-1", "batch-1", "batch-2"]
    direct = tmp_path / "direct.jsonl"
    run.run(its[:1], stub.url, "author/m", direct, extra=extra, timeout=10)
    d, b = score.load(direct)["stub/1/0/q0"], rows["stub/1/0/q0"]
    assert set(b) == set(d) | {"batch"} and b["trace_sha256"] == d["trace_sha256"] and (b["score"], b["served_provider"], b["cost"]) == (1.0, "StubCo", 0.25)
    assert b["params"] == {k: v for k, v in body.items() if k != "messages"}
    assert trace.read(trace.path_for(out))[b["trace_sha256"]]["reasoning"] == THOUGHT and KEY not in _stored(out)
    log = [json.loads(line) for line in out.with_suffix(".batches.jsonl").read_text().splitlines()]
    assert log[0] == {"batch": "batch-0", "items": ["stub/1/0/q0", "stub/1/1/q0"], "params": {k: v for k, v in body.items() if k not in ("messages", "seed")}}
    assert log[1] == {"batch": "batch-0", "status": "completed", "cost": 0.5}
    # the cost of a batch as a whole (3 x 0.5) counts, not the sum of its rows
    assert run.spent(out, {"batch-0": 0.5, "batch-1": 0.5, "batch-2": 0.5}) == 1.5 and run.spent(out) == 0.75
    # the next run sends only the request that failed
    stub.flaky = False
    assert go() == 1 and len(stub.batches) == 4 and json.loads(stub.submitted[-1])["requests"][0]["custom_id"] == "stub-1-3-q0"
    assert score.load(out)["stub/1/3/q0"]["outcome"] == "answered" and go() == 0 and len(stub.batches) == 4


def test_batch_resumes_by_polling_and_respects_the_cap(stub, tmp_path, capsys):
    out, its = tmp_path / "m.jsonl", _items(["right"] * 6)

    def dropped(seconds):
        raise KeyboardInterrupt  # the session drops while the first batch is still running

    with pytest.raises(KeyboardInterrupt):
        batch.run_batch(its, stub.url, "m", out, chunk=2, poll=0, sleep=dropped)
    assert len(stub.batches) == 1 and not out.exists() and "batch-0" in out.with_suffix(".batches.jsonl").read_text()
    go = lambda **kw: batch.run_batch(its, stub.url, "m", out, chunk=2, poll=0, sleep=lambda s: None, **kw)
    # resumed: the saved batch is polled and collected, not submitted again; then the cap (1.0) stops the run after the second batch
    assert go(max_cost=1.0) == 4 and len(stub.batches) == 2 and "cap of 1.0 USD" in capsys.readouterr().err
    assert go(max_cost=1.0) == 0 and len(stub.batches) == 2
    stub.broke = True  # the endpoint refuses a batch it estimates to be over the balance
    assert go() == 0 and len(stub.submitted) == 3 and len(stub.batches) == 2 and "402" in capsys.readouterr().err
    stub.broke, stub.batch_cost, stub.ends = False, None, "expired"
    assert go() == 2 and "ended as expired" in capsys.readouterr().err and len(score.load(out)) == 6  # what an expired batch did finish is kept
    assert run.spent(out, {"batch-0": 0.5, "batch-1": 0.5, "batch-2": None}) == 1.5, "a batch that reports no cost of its own counts by its rows"


def test_batch_rows_record_the_cap_and_effort_sent(stub, tmp_path):
    """A batch submitted under one output cap and collected by a later run with other flags records what was sent."""
    out, its = tmp_path / "m.jsonl", _items(["right", "wrong"])

    def dropped(seconds):
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        batch.run_batch(its, stub.url, "m", out, extra=run.options(reasoning_effort="high", max_tokens=32000), chunk=2, poll=0, sleep=dropped)
    sent = json.loads(stub.submitted[0])["requests"]
    assert [r["body"]["max_tokens"] for r in sent] == [32000, 32000]
    assert batch.run_batch(its, stub.url, "m", out, chunk=2, poll=0, sleep=lambda s: None) == 2  # no flags this time
    rows = score.load(out)
    assert [rows[i["id"]]["params"] for i in its] == [{k: v for k, v in r["body"].items() if k != "messages"} for r in sent]
    s = score.summarize(rows, resamples=10)
    assert s["max_tokens"] == {"32000": 2} and s["reasoning"] == {'{"effort": "high"}': 2}
    # a batch file written before the fields were kept still collects, with the fields rebuilt from the flags
    old = tmp_path / "old.jsonl"
    with pytest.raises(KeyboardInterrupt):
        batch.run_batch(its, stub.url, "m", old, chunk=2, poll=0, sleep=dropped)
    state = old.with_suffix(".batches.jsonl")
    state.write_text(json.dumps({k: v for k, v in json.loads(state.read_text()).items() if k != "params"}) + "\n")
    assert batch.run_batch(its, stub.url, "m", old, chunk=2, poll=0, sleep=lambda s: None) == 2
    assert all(r["params"]["max_tokens"] == run.CONFIG["max_tokens"] for r in score.load(old).values())


def test_batches_in_parallel(stub, tmp_path):
    its = _items(["right"] * 8)
    order = []
    real = batch.submit
    go = lambda out, **kw: batch.run_batch(its, stub.url, "author/m", out, api_key=KEY, chunk=2, poll=0, sleep=lambda s: order.append("wait"), **kw)
    batch.submit = lambda *a, **k: (order.append("submit"), real(*a, **k))[1]
    try:
        assert go(tmp_path / "a.jsonl", parallel=3) == 8 and order[:4] == ["submit", "submit", "submit", "wait"]  # no cap: three fly at once
        del order[:]
        stub.batch_cost = 0.5  # 0.25 per item: after the probe, 0.5 + 2 * 0.25 * (items in flight + 2) must stay under the cap
        assert go(tmp_path / "b.jsonl", parallel=3, max_cost=2.6) == 8
        first_wait = order.index("wait")
        assert order[:first_wait] == ["submit"], "the first batch goes alone"
        assert order.count("submit") == 4 and "".join(o[0] for o in order).split("w")[-1].count("s") <= 2
    finally:
        batch.submit = real


def test_batch_of_a_later_level_is_collected_when_a_level_by_level_run_resumes(stub, tmp_path):
    """--stop-early gives the batch path one level at a time. A batch of level 2 that was in flight when the session dropped is collected in the pass over level 1."""
    out, its = tmp_path / "m.jsonl", _dial({1: ["right"] * 2, 2: ["wrong"] * 2, 3: ["wrong"] * 2, 4: ["right"] * 2})

    def dropped(seconds):
        raise KeyboardInterrupt

    send = lambda sleep: lambda part: batch.run_batch(part, stub.url, "m", out, chunk=2, poll=0, sleep=sleep, known=its)
    send(lambda s: None)(its[:2])
    with pytest.raises(KeyboardInterrupt):
        run.run_early(its, send(dropped), out, "m")
    assert len(stub.batches) == 2 and len(score.load(out)) == 2
    assert run.run_early(its, send(lambda s: None), out, "m") == 4 and len(stub.batches) == 3, "level 2 is not sent again; after level 3 the run ends"
    assert [r["outcome"] for r in score.load(out).values()] == ["answered"] * 6 + ["not_sent"] * 2
