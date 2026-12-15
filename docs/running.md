# Running the benchmark

Part of the [CivicReason](../README.md) documentation. The full rules are in [SPEC.md](../civicreason/SPEC.md).

Against any server that speaks the OpenAI chat completions API:

```
python -m civicreason.run --url http://127.0.0.1:8080/v1 --model my-model --out results/my-model.jsonl
```

- Chat completion only. The model gets no tools, no code execution and no retrieval. Results obtained with tools
  are not comparable with other results and must be labelled.
- The server's context window should be at least 128,000 tokens: the reply (thinking and answer together) may
  use up to 64,000, the same for every model and every level. If a model cannot give that much, run it at its
  own maximum with `--max-tokens N`; the summary then says it was run below the benchmark cap. The runner cannot
  check the window. If a reply stops for length before it reaches the cap, the window was too small: the runner
  warns, and the summary counts and flags such replies.
- If the endpoint needs a key, put it in the environment variable `OPENROUTER_API_KEY` or `CIVICREASON_API_KEY`
  (or name another with `--key-env`). A key in the environment is sent to the `--url` you give and nowhere else.
- For OpenRouter you can keep the key in a `.env` file in the directory you run from instead (see
  `.env.example`). A key found there is sent only to `https://openrouter.ai` or a subdomain of it. For any other
  `--url` the runner does not use it, sends no key and says so; to send a key to that endpoint, set it in the
  environment for the run.
- The key is never printed or written to any file. No header names you or your project.
- Stopping and starting is safe: run the same command again and it carries on where it stopped. Requests that
  failed (server down, broken connection) are tried again; answered ones are not. After three failures or
  time-outs in a row the run stops, so a dead server does not fill the file with errors.
- Slow models can take over an hour per question. Replies are read as a stream, so `--timeout` (default six
  hours) is the longest wait for the next piece of a reply, not for the whole reply. A request the server took
  and then left unanswered for that long is a `timeout`: it scores zero and is not asked again.
- `--extra '{"top_k": 40}'` adds fields to every request. `--seeds 7,8,9` uses other scenarios.
- To run part of the benchmark (a pilot, or a reference model on a budget): `--tiers dilemmas`, `--modules
  knot,tradeoff`, `--levels 4,5` and `--per-cell 1` (at most that many scenarios per module and level, taking the
  seeds in order) each narrow the run, and they combine. Item ids are the same as in a full run and a scenario is
  kept or left out whole, so a partial result is scored as it is and compared with a full one on the items they
  share. A headline from part of the benchmark is not comparable with a full headline.
- If the endpoint refuses `temperature` or `seed`, the request is sent once more without it and every row says so.
- Every request is kept in full. Beside `results/my-model.jsonl` (one row per request) the runner writes
  `results/my-model.traces.jsonl.gz` with the prompt, the whole reply and the model's reasoning text when the
  endpoint returns it. The reasoning is never scored.

## Hosted models (OpenRouter and the like)

```
python -m civicreason.run --url https://openrouter.ai/api/v1 --model author/name --out results/name.jsonl \
    --provider-only provider-slug --no-fallbacks --deny-data-collection --reasoning-effort high --max-cost 5
```

- `--provider-only a,b` and `--no-fallbacks` pin who serves the model; the provider and model that actually
  served each request are recorded. `--deny-data-collection` keeps to providers that do not keep or train on
  prompts. `--reasoning-effort` asks for a reasoning effort; it is stored with every row and printed in the
  summary, because a score belongs to the effort it was obtained at.
- `--max-cost 5` stops the run once the cost the endpoint has reported for this result file reaches 5 USD. Run the
  same command with a higher cap to carry on. An out-of-credit reply (HTTP 402) stops the run the same way.
- `--batch` uses the provider's asynchronous batch endpoint, usually at a lower price: items go out in chunks of
  `--batch-chunk` (default 20), one batch at a time unless `--batch-parallel N` allows more, and the runner
  waits for them (`--batch-poll` seconds between checks). Batch ids are saved in `results/name.batches.jsonl`;
  if the session drops, the same command picks the batches up again. Under a cost cap the first batch goes alone
  and each further one is submitted only while the cost so far and an estimate for what is in flight stay within
  the cap; what is in flight can still pass it, so keep chunks small. A batch cannot carry the data-collection
  setting: set the data policy on your account. The batch path follows the provider's documentation; the points
  the documentation leaves open are marked `guess:` in `civicreason/batch.py`.

## Check your setup

Without any model:

```
python -m civicreason.run --demo      # runner and scorer against a fake local server
python -m civicreason.run --sizes     # how long the prompts are
python -m civicreason.run --samples civicreason/samples   # write readable samples
```
