# Pilot leaderboard

**This is an illustrative pilot and not a result of the benchmark.** The specification is not frozen. The first part is a run of all 30 modules at the six
levels of draft 0.6. Below it are a run at the [ten levels of draft 0.5](#all-ten-levels-draft-05) and an [older pilot](#older-pilot-levels-1-to-5-draft-03) of 17
models up to level 5 under draft 0.3. None of the three can be compared with another.

## Six levels, draft 0.6

![Share right by level for ten configurations](experiments/before-1.0/E23-by-level.svg)

| Rank | Model | Setting | Levels cleared, of 6 (95% range) | Foundations | Dilemmas | Within 32,000 tokens | Replies cut |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | `anthropic/claude-opus-5.6` | high | 5.83 (5.71 to 5.95) | 6.00 | 5.77 | 4.18 | 0.0% |
| 1 | `anthropic/claude-opus-5.6` | low | 5.73 (5.59 to 5.87) | 5.93 | 5.66 | 4.75 | 0.0% |
| 3 | `anthropic/claude-sonnet-5.6` | low | 5.50 (5.35 to 5.66) | 5.93 | 5.35 | 3.71 | 0.0% |
| 3 | `anthropic/claude-fable-5.2` | high | 5.30 (5.12 to 5.49) | 5.87 | 5.10 | 3.61 | 7.8% |
| 3 | `anthropic/claude-sonnet-5.6` | high | 5.22 (5.00 to 5.43) | 5.93 | 4.95 | 3.73 | 8.2% |
| 6 | `anthropic/claude-haiku-5.5` | low | 3.53 (3.30 to 3.77) | 4.60 | 3.14 | 3.23 | 0.8% |
| 7 | `Qwen/Qwen4-35B-A3B` ‡ | server default | 2.26 (2.07 to 2.45) | 3.27 | 1.90 | 2.26 | 56.2% |
| 8 | `google/gemma-4-26B-A4B-it` ‡ | no thinking | 1.85 (1.64 to 2.07) | 2.30 | 1.69 | 1.85 | 16.0% |
| 8 | `google/gemma-4-26B-A4B-it` ‡ | thinking | 1.82 (1.60 to 2.03) | 2.47 | 1.58 | 1.82 | 55.1% |
| 10 | `ibm-granite/granite-4.1-8b` ‡ | none | 1.14 (0.97 to 1.31) | 0.60 | 1.34 | 1.14 | 0.4% |

- Levels cleared is the headline: the shares right at each level, added up over the levels ([scoring.md](scoring.md)). The columns for the tiers are in the same unit.
- Models that cannot be told apart from one with a better rank share its rank. Four pairs of the 45 are not told apart: Opus high and low, Sonnet low and Fable, Fable and
  Sonnet high, the two Gemma settings. Sonnet at low effort is told apart from Sonnet at high effort although both share rank 3 with Fable.
- One scenario for each module and level was run, so single cells are not precise. The ranges take neighbouring points of the dial as two draws of one cell, which is too
  wide rather than too narrow. On another set of cases nine of the ten headlines differed by less than 2 points of 100, Fable's by 4.7,
  both sets with `play` at its old size and under the old rule for replies near the limit
  ([log](experiments/draft-0.6/E17-calibration.md)).
- Sonnet and Fable lose most of their points at high effort to replies that were cut at 128,000 tokens: 70 and 84% of what they lose. Opus at both efforts and Sonnet at
  low effort lose 93 to 98% of theirs in finished replies outside the thirteen scenario types, mostly in `search` and the eight short dilemmas.
- ‡ Run on our own machine with a limit of 32,000 output tokens. More than half of the replies of Qwen4 and of Gemma with thinking were cut, so their scores are lower
  bounds. To set them beside the Claude models use the column for 32,000.

Share right by level, all 30 modules:

| Model | Setting | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---:|---:|---:|---:|---:|---:|
| `anthropic/claude-opus-5.6` | high | 100 | 100 | 100 | 100 | 97 | 87 |
| `anthropic/claude-opus-5.6` | low | 100 | 100 | 100 | 97 | 100 | 77 |
| `anthropic/claude-sonnet-5.6` | low | 100 | 100 | 97 | 98 | 86 | 70 |
| `anthropic/claude-fable-5.2` | high | 100 | 100 | 95 | 98 | 84 | 53 |
| `anthropic/claude-sonnet-5.6` | high | 100 | 100 | 90 | 92 | 83 | 57 |
| `anthropic/claude-haiku-5.5` | low | 95 | 81 | 68 | 54 | 31 | 24 |
| `Qwen/Qwen4-35B-A3B` | server default | 89 | 57 | 51 | 28 | 0 | 2 |
| `google/gemma-4-26B-A4B-it` | no thinking | 67 | 58 | 37 | 6 | 11 | 6 |
| `google/gemma-4-26B-A4B-it` | thinking | 71 | 52 | 46 | 12 | 1 | 1 |
| `ibm-granite/granite-4.1-8b` | none | 43 | 25 | 16 | 8 | 11 | 11 |

| | |
|---|---|
| Sample | set B of the calibration: one scenario for each module and level, seed 7201. No request errors were left. The points that are no level were run too and are not counted here |
| Models | run as in the pilot of draft 0.5, see [there](#how-the-runs-were-made) |
| Code | the questions and the scorer of `v0.6.0`, except `play` at levels 3 to 6: its cases were made smaller after that release and asked again, and the new answers took the place of the old ones as laid down before they were read ([log](experiments/before-1.0/E19-play-again.md)). Replies that had finished with 95% or more of the output limit used are scored since 30 December and no longer count as cut; the largest move is that of Sonnet at high effort, from 5.08 to 5.22, and no rank changed ([log](experiments/before-1.0/E23-finished-is-finished.md)) |
| When | 26 to 30 December 2026 |

## All ten levels, draft 0.5

![Share right by level for ten configurations](experiments/calibration/E9-by-level.svg)

| Rank | Model | Setting | Levels cleared, of 10 (95% range) | Foundations | Dilemmas | Frontier candidates (95% range) | Replies cut |
|---:|---|---|---|---:|---:|---|---:|
| 1 | `anthropic/claude-opus-5.6` | high | 9.69 (9.51 to 9.86) | 9.97 | 9.58 | 8.88 (8.23 to 9.52) | 0.3% |
| 2 | `anthropic/claude-opus-5.6` | low | 9.31 (9.12 to 9.51) | 9.82 | 9.13 | 7.88 (7.23 to 8.52) | 0.0% |
| 2 | `anthropic/claude-sonnet-5.6` | high | 9.31 (9.13 to 9.49) | 9.81 | 9.13 | 7.62 (6.98 to 8.27) | 0.7% |
| 2 | `anthropic/claude-fable-5.2` | high | 9.26 (9.09 to 9.43) | 9.84 | 9.05 | 7.75 (7.15 to 8.35) | 3.1% |
| 5 | `anthropic/claude-sonnet-5.6` | low | 8.86 (8.66 to 9.05) | 9.59 | 8.59 | 6.75 (6.15 to 7.35) | 0.0% |
| 6 | `anthropic/claude-haiku-5.5` | low | 7.29 (7.05 to 7.53) | 7.33 | 7.28 | 5.75 (5.26 to 6.24) | 2.9% |
| 7 | `Qwen/Qwen4-35B-A3B` ‡ | server default | 4.59 (4.32 to 4.87) | 4.16 | 4.75 | 4.50 (3.81 to 5.19) | 46.9% |
| 8 | `google/gemma-4-26B-A4B-it` ‡ | thinking | 3.18 (2.91 to 3.45) | 3.06 | 3.23 | 3.62 (2.98 to 4.27) | 55.1% |
| 9 | `google/gemma-4-26B-A4B-it` ‡ | no thinking | 2.81 (2.50 to 3.11) | 2.55 | 2.90 | 3.12 (2.39 to 3.86) | 16.6% |
| 10 | `ibm-granite/granite-4.1-8b` ‡ | none | 1.05 (0.83 to 1.26) | 0.74 | 1.16 | 1.25 (0.76 to 1.74) | 1.9% |

- Levels cleared is the headline: the shares right at each level, added up over the levels ([scoring.md](scoring.md)). The columns for the two tiers and the Frontier candidates are in the same unit.
- Models that cannot be told apart share a rank: Claude Opus 5.6 at low effort, Sonnet 5.6 at high effort and Fable 5.2. The other 42 of the 45 pairs are told apart.
- One scenario for each module and level was run. Single cells are not precise, and the scorer itself prints no interval for such a file. The ranges here take
  neighbouring levels as two draws of one cell. That is too wide rather than too narrow; the method is in the [log of this run](experiments/calibration/E9-full-baseline.md).
- A model with an effort or a thinking setting is an entry of its own: there is no official effort.
- ‡ Run on our own machine with a limit of 32,000 output tokens, not 128,000. About half of the replies of Qwen4 and of Gemma with thinking were cut, so their
  scores are lower bounds. To set them beside the Claude models use the column for 32,000 in the next table.

### Within a number of output tokens

What each entry clears if only replies finished within so many tokens count. `n/a`: replies were cut at a lower limit, so it is not known. It does not say how a model
would do if it were told to be brief.

| Model | Setting | 16,000 | 32,000 | 64,000 | 128,000 |
|---|---|---:|---:|---:|---:|
| `anthropic/claude-opus-5.6` | high | 8.42 | 9.04 | 9.65 | 9.69 |
| `anthropic/claude-opus-5.6` | low | 8.66 | 9.25 | 9.31 | 9.31 |
| `anthropic/claude-sonnet-5.6` | high | 7.55 | 8.46 | 9.09 | 9.31 |
| `anthropic/claude-fable-5.2` | high | 7.22 | 8.13 | 8.64 | 9.26 |
| `anthropic/claude-sonnet-5.6` | low | 8.09 | 8.68 | 8.86 | 8.86 |
| `anthropic/claude-haiku-5.5` | low | 5.08 | 5.99 | 6.99 | 7.29 |
| `Qwen/Qwen4-35B-A3B` | server default | 3.56 | 4.59 | n/a | n/a |
| `google/gemma-4-26B-A4B-it` | thinking | 1.65 | 3.18 | n/a | n/a |
| `google/gemma-4-26B-A4B-it` | no thinking | 2.75 | 2.81 | n/a | n/a |
| `ibm-granite/granite-4.1-8b` | none | 1.05 | 1.05 | n/a | n/a |

### By tier and level

Percent right, one scenario per module and level.

| Model | Setting | Tier | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `anthropic/claude-opus-5.6` | high | Foundations | 100 | 100 | 100 | 100 | 100 | 97 | 100 | 100 | 100 | 100 |
|  |  | Dilemmas | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 91 | 91 | 77 |
| `anthropic/claude-opus-5.6` | low | Foundations | 100 | 100 | 98 | 100 | 100 | 97 | 100 | 100 | 94 | 94 |
|  |  | Dilemmas | 100 | 100 | 100 | 98 | 100 | 98 | 91 | 82 | 73 | 72 |
| `anthropic/claude-sonnet-5.6` | high | Foundations | 100 | 100 | 100 | 100 | 94 | 97 | 97 | 100 | 94 | 100 |
|  |  | Dilemmas | 100 | 100 | 99 | 100 | 100 | 100 | 100 | 77 | 68 | 68 |
| `anthropic/claude-fable-5.2` | high | Foundations | 100 | 100 | 100 | 100 | 94 | 97 | 100 | 100 | 94 | 100 |
|  |  | Dilemmas | 98 | 100 | 100 | 99 | 100 | 100 | 100 | 77 | 62 | 68 |
| `anthropic/claude-sonnet-5.6` | low | Foundations | 100 | 100 | 100 | 100 | 94 | 91 | 94 | 100 | 94 | 88 |
|  |  | Dilemmas | 100 | 100 | 100 | 100 | 100 | 98 | 82 | 58 | 63 | 58 |
| `anthropic/claude-haiku-5.5` | low | Foundations | 100 | 100 | 100 | 88 | 91 | 70 | 53 | 38 | 50 | 44 |
|  |  | Dilemmas | 99 | 95 | 100 | 97 | 81 | 84 | 47 | 41 | 40 | 43 |
| `Qwen/Qwen4-35B-A3B` | server default | Foundations | 100 | 82 | 75 | 88 | 47 | 12 | 6 | 0 | 6 | 0 |
|  |  | Dilemmas | 97 | 86 | 88 | 82 | 60 | 23 | 16 | 9 | 9 | 5 |
| `google/gemma-4-26B-A4B-it` | thinking | Foundations | 100 | 99 | 60 | 28 | 11 | 6 | 2 | 0 | 0 | 0 |
|  |  | Dilemmas | 86 | 84 | 68 | 44 | 23 | 10 | 2 | 0 | 2 | 2 |
| `google/gemma-4-26B-A4B-it` | no thinking | Foundations | 94 | 62 | 63 | 22 | 6 | 4 | 3 | 0 | 0 | 0 |
|  |  | Dilemmas | 83 | 72 | 63 | 37 | 19 | 5 | 2 | 1 | 1 | 6 |
| `ibm-granite/granite-4.1-8b` | none | Foundations | 39 | 11 | 11 | 7 | 4 | 1 | 2 | 0 | 0 | 0 |
|  |  | Dilemmas | 49 | 31 | 14 | 8 | 6 | 0 | 6 | 2 | 0 | 0 |

### How the runs were made

| | |
|---|---|
| Code | the questions of `v0.5.0`, which are those of `v0.5.1`; scored with `v0.5.1`, so a reply that used 95% or more of the output limit counts as cut even if it had finished |
| Sample | one scenario for each module and level, seed 541: 584 requests and 507 scored items for each entry. No errors were left |
| Claude models | through a bridge to the Claude Code command line, without tools. It puts a short preamble of its own before the system prompt and takes neither temperature nor seed, so a run through the API may differ. Output limit 128,000 tokens |
| Local models | output limit 32,000 tokens, temperature 0.7. Granite 4.1 8B and Gemma 4 26B A4B (NVFP4, 4 bits) on vLLM; Qwen4 35B A3B from a 4-bit file (Q4_K_M) on llama.cpp. A 4-bit file is not the model at full precision |
| Changed on the way | the limit for Gemma with thinking and for Qwen4 was lowered from 128,000 to 32,000 after answers had been read. What was done with the 80 answers already in is in the [log](experiments/calibration/E9-full-baseline.md) |
| When | 24 to 26 December 2026 |

## Older pilot: levels 1 to 5, draft 0.3

**These results are of version 0.5 or older: they were made under drafts 0.2 and 0.3. They cannot be compared with results
of version 0.6,** in which thirteen question types ask other questions and the levels are others. "Level" on this page means
one of the ten levels of that time.

**This is an illustrative pilot and not a result of the benchmark.** The runs below were made to calibrate
specification draft 0.3. They cover levels 1 to 5 only, on a score from 0 to 100. Every run used one scenario for each module
and level (the option `--per-cell 1`), which is a sample of the benchmark and not the whole of it, so the
intervals are wide. Nothing in this part is comparable with the table above or with a later version, and
it is not carried into 1.0.

### The score used here

One number for every model: its score at level 5, the hardest level every model was run on, over both tiers
together and counted as the scorer counts a headline (every scored question weighs the same, 26 in Dilemmas and
16 in Foundations at this level and sample). A reply that ran out of tokens or gave no usable answer scores
zero. How a score is computed is in [scoring.md](scoring.md).

### Level 5

| Rank | Model | Level 5 score | Dilemmas (95% interval) | Foundations (95% interval) | Out of tokens (D / F) | No answer (D / F) | Items (D + F) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `google/gemini-4-neon` †‡ | 96.9 | 100.0 (81 to 100) | 93.8 (72 to 99) | 0% / 6% | 0% / 0% | 16 + 16 |
| 2 | `anthropic/claude-fable-5.2` † | 96.8 | 100.0 (87 to 100) | 91.7 (79 to 100) | 0% / 6% | 0% / 0% | 26 + 16 |
| 3 | `openai/gpt-6.3-astra` † | 93.1 | 96.5 (92 to 100) | 87.5 (71 to 100) | 0% / 0% | 0% / 0% | 26 + 16 |
| 4 | `thinkingmachines/Inkling-2-Mini` | 81.6 | 88.5 (71 to 96) | 70.4 (52 to 89) | 10% / 22% | 0% / 0% | 26 + 16 |
| 5 | `Qwen/Qwen4-35B-A3B` | 78.8 | 78.8 (67 to 90) | 78.8 (62 to 94) | 7% / 11% | 0% / 0% | 26 + 16 |
| 6 | `meta-models/Muse-Glimmer-30B` | 78.1 | 87.7 (76 to 97) | 62.5 (39 to 82) | 3% / 28% | 0% / 0% | 26 + 16 |
| 7 | `ricursiveai/Ripple-65B-Preview` | 77.5 | 85.5 (73 to 96) | 64.6 (44 to 83) | 7% / 28% | 0% / 0% | 26 + 16 |
| 8 | `google/gemini-3-flash-preview` † | 74.0 | 81.9 (69 to 94) | 61.1 (42 to 80) | 0% / 0% | 0% / 0% | 26 + 16 |
| 9 | `openai/gpt-oss-20b` | 15.1 | 15.1 (4 to 29) | 15.0 (4 to 26) | 0% / 6% | 3% / 0% | 26 + 16 |
| 10 | `allenai/Olmo-3.1-32B-Instruct` | 9.9 | 11.6 (3 to 22) | 7.0 (2 to 15) | 0% / 6% | 0% / 11% | 26 + 16 |
| 11 | `tiiuae/Falcon-H1-34B-Instruct` | 4.9 | 4.2 (1 to 9) | 6.0 (1 to 14) | 0% / 0% | 3% / 0% | 26 + 16 |
| 12 | `meta-llama/llama-3.1-8b-instruct` † | 2.7 | 1.1 (0 to 3) | 5.2 (0 to 10) | 10% / 11% | 3% / 0% | 26 + 16 |
| 13 | `swiss-ai/Apertus-v1.5-8B` | 2.1 | 1.9 (0 to 5) | 2.4 (0 to 6) | 27% / 39% | 0% / 6% | 26 + 16 |
| 14 | `meta-llama/llama-3.3-70b-instruct` † | 2.1 | 1.7 (0 to 4) | 2.6 (0 to 6) | 0% / 0% | 0% / 0% | 26 + 16 |
| 15 | `ai21labs/AI21-Jamba2-Mini` | 1.5 | 2.5 (0 to 6) | 0.0 (0 to 19) | 0% / 11% | 10% / 22% | 26 + 16 |
| 16 | `arcee-ai/Trinity-Mini` | 0.7 | 0.6 (0 to 2) | 1.0 (0 to 3) | 17% / 33% | 13% / 11% | 26 + 16 |
| 17 | `mistralai/mistral-nemo` † | 0.5 | 0.0 (0 to 13) | 1.4 (0 to 4) | 0% / 0% | 10% / 11% | 26 + 16 |

- "Out of tokens" is the share of replies that reached the output cap before answering; "No answer" is the share
  that finished without a usable answer. Both count as zero.
- † Run under draft 0.2 with an output cap of 32,000 tokens, not 64,000. Draft 0.3 changed part of the items of
  levels 1 to 5: of the 48 requests of level 5, 30 are the same in both drafts. These rows are reference points
  and are less comparable with the others than the others are with one another.
- ‡ Run on 16 of the 26 Dilemmas questions of level 5.

### Levels 1 to 5

The first column is the headline over levels 1 to 5 for the models that were run on all five. A dash is a level,
or a headline, that was not run. Olmo-3.1-32B-Instruct was run on part of Foundations at levels 1 to 4 (21
requests) and in full at level 5.

| Model | Levels 1 to 5 | Tier | 1 | 2 | 3 | 4 | 5 |
|---|---:|---|---:|---:|---:|---:|---:|
| `thinkingmachines/Inkling-2-Mini` | 92.51 | Dilemmas | 92.3 | 92.3 | 100.0 | 100.0 | 88.5 |
|  |  | Foundations | 100.0 | 100.0 | 93.8 | 81.2 | 70.4 |
| `ricursiveai/Ripple-65B-Preview` | 89.45 | Dilemmas | 92.3 | 96.2 | 100.0 | 91.5 | 85.5 |
|  |  | Foundations | 93.8 | 90.6 | 87.5 | 81.2 | 64.6 |
| `meta-models/Muse-Glimmer-30B` | 87.76 | Dilemmas | 91.0 | 94.9 | 96.2 | 94.2 | 87.7 |
|  |  | Foundations | 100.0 | 93.8 | 62.5 | 79.2 | 62.5 |
| `openai/gpt-oss-20b` | 56.03 | Dilemmas | 73.1 | 78.8 | 70.5 | 44.8 | 15.1 |
|  |  | Foundations | 100.0 | 73.6 | 60.4 | 27.4 | 15.0 |
| `meta-llama/llama-3.3-70b-instruct` † | 34.86 | Dilemmas | 51.3 | 54.4 | 41.7 | 17.4 | 1.7 |
|  |  | Foundations | 81.2 | 65.8 | 25.7 | 11.6 | 2.6 |
| `arcee-ai/Trinity-Mini` | 11.56 | Dilemmas | 26.9 | 16.7 | 7.0 | 10.2 | 0.6 |
|  |  | Foundations | 32.2 | 8.9 | 6.0 | 3.8 | 1.0 |
| `meta-llama/llama-3.1-8b-instruct` † | 5.57 | Dilemmas | 10.3 | 8.2 | 3.0 | 3.0 | 1.1 |
|  |  | Foundations | 14.9 | 3.7 | 5.3 | 2.4 | 5.2 |
| `mistralai/mistral-nemo` † | 4.96 | Dilemmas | 4.0 | 3.2 | 1.0 | 2.0 | 0.0 |
|  |  | Foundations | 25.0 | 18.9 | 0.9 | 2.2 | 1.4 |
| `google/gemini-4-neon` † | – | Dilemmas | – | – | – | 100.0 | 100.0 |
|  |  | Foundations | – | – | – | 93.8 | 93.8 |
| `anthropic/claude-fable-5.2` † | – | Dilemmas | – | – | – | – | 100.0 |
|  |  | Foundations | – | – | – | – | 91.7 |
| `openai/gpt-6.3-astra` † | – | Dilemmas | – | – | – | – | 96.5 |
|  |  | Foundations | – | – | – | – | 87.5 |
| `google/gemini-3-flash-preview` † | – | Dilemmas | 100.0 | – | 92.3 | – | 81.9 |
|  |  | Foundations | 100.0 | – | 96.9 | – | 61.1 |
| `Qwen/Qwen4-35B-A3B` | – | Dilemmas | – | – | – | – | 78.8 |
|  |  | Foundations | – | – | – | – | 78.8 |
| `allenai/Olmo-3.1-32B-Instruct` | – | Dilemmas | – | – | – | – | 11.6 |
|  |  | Foundations | 78.6 | 58.3 | 26.7 | 0.0 | 7.0 |
| `tiiuae/Falcon-H1-34B-Instruct` | – | Dilemmas | – | – | – | – | 4.2 |
|  |  | Foundations | – | – | – | – | 6.0 |
| `swiss-ai/Apertus-v1.5-8B` | – | Dilemmas | – | – | – | – | 1.9 |
|  |  | Foundations | – | – | – | – | 2.4 |
| `ai21labs/AI21-Jamba2-Mini` | – | Dilemmas | – | – | – | – | 2.5 |
|  |  | Foundations | – | – | – | – | 0.0 |

### How the runs were made

| | |
|---|---|
| Code | pre-release `v0.3.2` and earlier commits of draft 0.3 with the same items, prompts and scoring; draft 0.2 for the rows marked † |
| Sample | one scenario for each module and level (`--per-cell 1`): 248 requests over levels 1 to 5, 48 at level 5 |
| Protocol | chat completion only, temperature 0.7, one seed per item, no tools |
| Output cap | 64,000 tokens, thinking and answer together (32,000 under draft 0.2). Olmo-3.1-32B-Instruct has a 65,536-token window, which left it 46,564 |
| Local runs | the model's 4-bit GGUF file (Q4_K_M) served by llama.cpp; a 4-bit file is not the model at full precision. Apertus-v1.5-8B was run from a community conversion of its text part (`Colby/apertus-v1.5-8b-text-Q4_K_M-GGUF`), three requests at a time |
| Hosted runs | through OpenRouter. Inkling-2-Mini was served by DeepInfra, which declares 4-bit floating point (fp4); Ripple-65B-Preview by Together, which does not declare a precision and does not accept a seed. The models marked † were served by the provider OpenRouter chose |
| When | December 2026 |

### What this does and does not show

- Levels 1 to 5 separate weak models from strong ones and do little to separate strong ones from one another:
  among the first seven rows, the intervals of neighbouring models overlap. That is why levels 6 to 10 exist.
- A rank here is a rank on this sample at this level. Two models whose intervals overlap are not ordered by it.
- A model that was run in 4 bits, or by a provider that serves it in 4 bits, may score differently at full
  precision.
