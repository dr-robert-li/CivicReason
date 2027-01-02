# Running the benchmark

Part of the [CivicReason](../README.md) documentation. The full rules are in [SPEC.md](../civicreason/SPEC.md).

Against any server that speaks the OpenAI chat completions API:

```
python -m civicreason.run --url http://127.0.0.1:8080/v1 --model my-model --out results/my-model.jsonl
```

- Chat completion only. The model gets no tools, no code execution and no retrieval. Results obtained with tools
  are not comparable with other results and must be labelled.
- Run each model at its own documented maximum output for the endpoint you use: `--max-tokens N` sets it, above
  or below the default. Without it the runner sends 128,000. The limit covers thinking and answer together. It
  is a safety stop and not a budget: it is stored with every row and shown in the summary, and a reply that
  still runs out is truncated and scores zero.
- The server's context window has to hold that limit and the prompt (prompts stay under 30,000 tokens). With a
  smaller window, give `--max-tokens` what the window leaves. The runner cannot check the window. If a reply
  stops for length before it reaches the limit, the window was too small: the runner warns, and the summary
  counts and flags such replies.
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
- Before the first request every scenario of the run is made, on all cores: about 40 minutes of processor time for the whole
  benchmark, five minutes on twelve cores. A resumed run does it again.
- `--concurrency N` keeps N requests in flight at once (default 1: one request at a time). A local
  server can generate for several requests at close to the cost of one, and a slow model otherwise takes days
  over the benchmark. The server has to serve N requests at the same time, each with the full window of 128,000
  tokens. On llama.cpp's server `-np N` divides the window given with `-c` among the slots, so `-c` must be N
  times 128,000: `-c 512000 -np 4` for `--concurrency 4`. With a smaller `-c`, replies stop for length before
  the cap (the runner warns and the summary flags them, as above). Memory use grows with the number of windows.
  A server that queues requests instead of serving them together makes them wait, and the wait counts toward
  `--timeout`: a request that waits longer than that is a `timeout`, scores zero and is not asked again.
- With `--concurrency` above 1, rows are written in the order the replies finish and not in the order they were sent (the
  scorer reads them by id), every row carries the field `concurrency` with the value N, and a row's `seconds`
  includes any time the request waited at the server. Stopping and starting is as safe as with 1. The three
  failures or time-outs in a row are counted in the order the replies finish; requests already in flight are
  let finish and are recorded, so up to N-1 more rows can follow the stop. Scores are computed the same way. On
  a local server, replies generated together are not guaranteed to be identical, token for token, to the
  replies of a one-at-a-time run with the same seed. `--concurrency` cannot be combined with `--batch`.
- Questions are sent in one shuffled order, which is the same for every model and also with `--batch`. A run that is cut off
  half way is therefore a fair sample of all levels and modules, and two models cut off at the same place have answered the
  same questions. Part of the benchmark keeps the order it has in the whole. The two copies of a paired question
  go one after the other.
- `--stop-early` (off by default) saves the levels a weak model cannot do. The levels are then sent from the lowest
  up, shuffled within each level, and the run ends after two levels running with a mean score under 10 over all
  questions. The rest is written to the file as `not_sent` and counts as 0, and the ranking says at which level the
  run stopped. Run the same command without the option to send the rest. A run that is cut off for another reason
  is not a fair sample, since it holds only the lower levels.
- `--extra '{"top_k": 40}'` adds fields to every request. `--seeds 7,8,9` uses other scenarios.
- `--seeds-file PATH` uses seeds that are not to be published, such as the benchmark's own held-back set; the ones in the config are the public set, which anyone can run and check. The file
  holds whole numbers separated by spaces, commas or lines, and has to lie outside the repository. The result file gets the
  sha256 of the list (`seeds_sha256`), and in place of a seed its number in the list: `robust/p7/1f2e3d4c_3/q0` is the third seed of the list
  whose sha256 starts with `1f2e3d4c`. The endpoint is sent that number too, as the sampling seed. Two
  things to know. The generator is public, so a small seed can be found by making the scenario of every number and
  comparing: draw large ones, for example with `python -c "import secrets; print(secrets.randbits(128))"` (the runner warns
  below 2^64). And the seeds are hidden, not the questions: the traces hold every prompt and the result file every expected
  answer, so keep both files to yourself for as long as the seeds are in use.
- To run part of the benchmark (a pilot, or a reference model on a budget): `--tiers dilemmas`, `--modules
  knot,tradeoff`, `--levels 4,5` and `--per-cell 1` (at most that many scenarios per module and level, taking the
  seeds in the order of the list) each narrow the run, and they combine. Item ids are the same as in a full run and a scenario is
  kept or left out whole, so a partial result is scored as it is and compared with a full one on the items they
  share. Only the tiers, modules and levels named are generated, so a narrow run starts quickly. A headline from part of the benchmark is not comparable with a full headline.
- Scenarios per module and level. The config lists six seeds, so a full run has six scenarios in every module
  and level. `--per-cell N` runs the first N of them, and `--seeds` names other seeds or more of them. The cost
  of a run is in proportion to the number. Fewer scenarios give coarser and more volatile scores: a level's
  score moves more from one draw of scenarios to the next, and a real difference between two levels or two
  models can fail to show. The figures below come from one 2024-era reference model on Dilemmas levels 1 to 3
  with twelve scenarios per question type and level (a calibration run under draft 0.3, with the questions and levels of
  that time, 1,120 requests), where
  the tier score fell by about 9 points from each level to the next (95% intervals -14.9 to -3.2 and -13.8 to
  -3.7). Scenarios were drawn again from the twelve, 4,000 times at each size; the columns are for the step from
  level 1 to level 2.

  | Scenarios per module and level | Spread of the step (standard deviation, points) | The 9-point fall shows as under 5 points | It shows as flat or as a rise |
  |---:|---:|---:|---:|
  | 2 | 6.6 | 27% of draws | 8% |
  | 3 | 5.0 | 21% | 4% |
  | 4 | 4.2 | 17% | 1% |
  | 6 | 3.0 | 9% | under 0.1% |
  | 8 | 2.1 | 2% | under 0.1% |

  Drawing from only twelve scenarios understates the spread a little at the larger sizes. These are figures for
  a whole tier at one level; a single module or question type at one level rests on a few items at any of these
  sizes and is not to be read alone. A run with fewer than six scenarios is a sample of the benchmark, and its
  summary is to be reported with the number used.
- The temperature is 0.7 wherever the endpoint takes one. If the endpoint refuses `temperature` or `seed`, the
  request is sent once more without it and every row says so.
  A hosted router may drop one of them without refusing it: where the endpoint lists the parameters it supports
  for the model, every row names the ones sent and not supported (`unsupported`), and the summary says they were not applied.
- Every request is kept in full. Beside `results/my-model.jsonl` (one row per request) the runner writes
  `results/my-model.traces.jsonl.gz` with the prompt, the whole reply and the model's reasoning text when the
  endpoint returns it. The reasoning is never scored.

- For calibration, `--points 1,2,3` runs these points of the dials in place of the levels, or `--points '{"robust": [2, 4]}'` for the
  modules it names (the others then run at their levels; add `--modules robust` to leave them out). Every row has its `point`; its `level` is empty where the point is not a level. Points and levels can share
  one result file: a point that is on record is not asked again. See [Levels and points](scoring.md#levels-and-points) for scoring such a file. A point that a module does
  not have ends the command with a message before anything is sent.
- A result file from before version 0.6 cannot be carried on: its levels and ids are different. Start a new one.

## Choosing a concurrency level

What `--concurrency` gains depends on the model, the server and the machine, so measure it on yours. One
measurement, as a guide to what to expect:

- Setup: llama.cpp's server (build b13186, CUDA) on one machine with 128 GB of memory shared by the CPU and the
  GPU (NVIDIA GB10). The model is Muse-Glimmer-30B (`meta-models/Muse-Glimmer-30B`), 30 billion parameters, as
  the `Q4_K_M` file of `bartowski/Muse-Glimmer-30B-GGUF`, 17 GB, with all layers on the GPU and 128,000 tokens
  of window for every slot. The requests are the benchmark's own, from levels 1 to 5 of a version before 0.6, at the
  benchmark's temperature.
- Method: the server was started with `-np N -c N x 128000` and every slot was kept busy for six minutes. The
  tokens are the server's own count of what it generated. The figure for one slot comes from 28 minutes of an
  ordinary run on the same server.

| `-np` and `--concurrency` | Tokens a second, all requests | Against one | Tokens a second, each request | Memory, model and windows |
|---:|---:|---:|---:|---:|
| 1 | 11.2 | 1.0 | 11.2 | 20 GB |
| 4 | 42.8 | 3.8 | 11.4 | 25 GB |
| 8 | 68.0 | 6.1 | 9.2 | 33 GB |
| 16 | 88.4 | 7.9 | 6.3 | 47 GB |

- Up to four, the requests cost one another nothing. This model spends its time reading its weights from memory
  once for every token, and requests generated together share that reading. Beyond four each added slot gains
  less: from eight to sixteen the total rose by 30%.
- Each request slows as slots are added (6.3 tokens a second at sixteen against 11.2 alone), so a single long
  reply takes longer although the run as a whole is quicker.
- Heat rose with the slots. This machine's thermal guard held the server paused for 0.5% of the time at four,
  2.6% at eight and 9.2% at sixteen; the totals above include those pauses.
- Every further window took about 1.8 GB of memory here. All the windows have to fit beside the model.
- What this does not show: each setting ran for six minutes, so no reply was longer than about 4,000 tokens, and
  generation slows as a reply grows at any setting. It is one model on one machine.

To measure your own, run the same part of the benchmark at two settings into two result files, for example
`--levels 1,2 --per-cell 1`, and compare the completion tokens in the rows (`usage`) with the time each run
took. When llama.cpp's server loads a model it logs `n_slots` and `n_ctx_slot`: check there that every slot has
the full window before trusting a run.

## Hosted models (OpenRouter and the like)

```
python -m civicreason.run --url https://openrouter.ai/api/v1 --model author/name --out results/name.jsonl \
    --provider-only provider-slug --no-fallbacks --deny-data-collection --reasoning-effort high --max-cost 5
```

- `--provider-only a,b` and `--no-fallbacks` pin who serves the model; the provider and model that actually
  served each request are recorded. `--deny-data-collection` keeps to providers that do not keep or train on
  prompts. `--reasoning-effort` asks for a reasoning effort; it is stored with every row and printed in the
  summary. The benchmark has no official effort: a score belongs to the effort it was obtained at, so an entry
  in a table is the model with its effort, and the same model run at two efforts (two result files) is two
  entries. Without it the endpoint applies its own default, which differs between models, and the summary says
  that none was set.
- `--max-cost 5` stops the run once the cost the endpoint has reported for this result file reaches 5 USD. Run the
  same command with a higher cap to carry on. An out-of-credit reply (HTTP 402) stops the run the same way.
- `--concurrency N` (see above) sends N requests at once to a hosted endpoint too. The cap of `--max-cost` is
  checked before each request is sent, so the total can pass it by the cost of the requests in flight. Keep N
  within the provider's rate limit: a refused request is a failed request, and a burst of them counts toward the
  three in a row that stop the run. They are tried again when the same command is run again.
- `--batch` uses the provider's asynchronous batch endpoint, usually at a lower price: items go out in chunks of
  `--batch-chunk` (default 20), one batch at a time unless `--batch-parallel N` allows more, and the runner
  waits for them (`--batch-poll` seconds between checks). Batch ids are saved in `results/name.batches.jsonl`;
  if the session drops, the same command picks the batches up again. Under a cost cap the first batch goes alone
  and each further one is submitted only while the cost so far and an estimate for what is in flight stay within
  the cap; what is in flight can still pass it, so keep chunks small. A batch cannot carry the data-collection
  setting: set the data policy on your account. The batch path follows the provider's documentation; the points
  the documentation leaves open are marked `guess:` in `civicreason/batch.py`.

## Live play

```
python -m civicreason.live --url http://127.0.0.1:8080/v1 --model my-model --out results/my-model.live.jsonl
```

This plays cases of `robust` round by round. The model names a measure, sees whether the event happened and what each party
did, and goes on from there. The engine plays the parties; no model plays a part or grades. Every round is one request
that stands on its own, with the case, what has happened so far and up to 1,500 characters of notes the model left
itself, so any endpoint will do and a run can be resumed.

- `--points 5,7,9,11` and `--seeds 7001,7002` choose the cases. `--effort`, `--max-tokens` and `--concurrency` are as you
  would expect.
- A game scores 1 less what its moves gave away, on the way from the plan of somebody who reckons with no reactions (0) to
  the best play (1). A lucky event earns nothing.
- The command prints the scores itself. The result is not part of the headline, and the file is not one for `civicreason.score`.

## Check your setup

Without any model:

```
python -m civicreason.run --demo      # runner and scorer against a fake local server
python -m civicreason.run --sizes     # how long the prompts are (makes every scenario first, see above)
python -m civicreason.run --samples civicreason/samples   # write readable samples
```

`-h` on `civicreason.run`, `civicreason.score` or `civicreason.trace` lists every option of the command, with
usage examples, and so does `-h` on `civicreason.live`. `-v` (or `--version`) on the first three prints the version of the
package and the specification draft it runs.
