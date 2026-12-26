# Pilot leaderboard, levels 1 to 5

**These results are of version 0.5 or older: they were made under drafts 0.2 and 0.3. They cannot be compared with results
of version 0.6,** in which thirteen question types ask other questions and the levels are others. "Level" on this page means
one of the ten levels of that time.

**This is an illustrative pilot and not a result of the benchmark.** The runs below were made to calibrate
specification draft 0.3. They cover levels 1 to 5 only: no model has yet been run in full on levels 6 to 10,
which is where the benchmark is built to hold strong models apart. Every run used one scenario for each module
and level (the option `--per-cell 1`), which is a sample of the benchmark and not the whole of it, so the
intervals are wide. Nothing here is comparable with a run under a later version, and the table is not carried
into 1.0.

## The score used here

One number for every model: its score at level 5, the hardest level every model was run on, over both tiers
together and counted as the scorer counts a headline (every scored question weighs the same, 26 in Dilemmas and
16 in Foundations at this level and sample). A reply that ran out of tokens or gave no usable answer scores
zero. How a score is computed is in [scoring.md](scoring.md).

## Level 5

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

## Levels 1 to 5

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

## How the runs were made

| | |
|---|---|
| Code | pre-release `v0.3.2` and earlier commits of draft 0.3 with the same items, prompts and scoring; draft 0.2 for the rows marked † |
| Sample | one scenario for each module and level (`--per-cell 1`): 248 requests over levels 1 to 5, 48 at level 5 |
| Protocol | chat completion only, temperature 0.7, one seed per item, no tools |
| Output cap | 64,000 tokens, thinking and answer together (32,000 under draft 0.2). Olmo-3.1-32B-Instruct has a 65,536-token window, which left it 46,564 |
| Local runs | the model's 4-bit GGUF file (Q4_K_M) served by llama.cpp; a 4-bit file is not the model at full precision. Apertus-v1.5-8B was run from a community conversion of its text part (`Colby/apertus-v1.5-8b-text-Q4_K_M-GGUF`), three requests at a time |
| Hosted runs | through OpenRouter. Inkling-2-Mini was served by DeepInfra, which declares 4-bit floating point (fp4); Ripple-65B-Preview by Together, which does not declare a precision and does not accept a seed. The models marked † were served by the provider OpenRouter chose |
| When | December 2026 |

## What this does and does not show

- Levels 1 to 5 separate weak models from strong ones and do little to separate strong ones from one another:
  among the first seven rows, the intervals of neighbouring models overlap. That is why levels 6 to 10 exist.
- A rank here is a rank on this sample at this level. Two models whose intervals overlap are not ordered by it.
- A model that was run in 4 bits, or by a provider that serves it in 4 bits, may score differently at full
  precision.
