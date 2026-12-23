# Protocol, pilot leaderboard and anchors (14 to 20 December 2026)

Part of the [history](README.md). [R] marks a figure recomputed from stored rows, [S] a figure as reported in the source named.

## H10. The output cap: 32,000 to 64,000, and what counts as cut (2026-12-14)

- Problem: under a cap of 32,000 one reasoning model had a 90th-percentile reply of 16,000 to 30,000 tokens at levels 5 to 10, and several others
  lost 5 percent or more of their replies at some levels [S: CHANGELOG 0.3].
- Decided: one cap of 64,000 for every model (`7721d9c`, `be5f60c`). A reply is truncated if the endpoint says so or if it used
  95 percent of its limit, and then scores 0 whatever it holds. The scorer applies the rule itself, so old files are scored alike. A
  time-out became an outcome of its own. Results at 32,000 were kept and labelled.
- Went wrong: a local server was started with a window of 65,536 tokens, which left less room than the cap on twelve prompts, and nothing
  showed it. The runner now reports replies cut below the cap, and asks for a window of 128,000 (`c735d80`).
- What the 95 percent rule costs: in the stored rows two replies of Claude Opus 5.6 ended by themselves at 122,108 and 122,919 of 128,000
  tokens with a best answer and score 0 (`slots/8/503`, `search/10/503`) [R]. The rule was left.

## H11. Requests at once on a local server (2026-12-16)

- Question: how much faster is a local model when several requests are generated together?
- Run: Muse-Glimmer-30B as a 4-bit file (Q4_K_M) under llama.cpp on one machine with 128 GB of shared memory (NVIDIA GB10), with six minutes at
  each setting (`24a5166`, `b1a20e6`).
- Found: 11.2, 42.8, 68.0 and 88.4 tokens a second in total at 1, 4, 8 and 16 requests [S: [running.md](../../running.md)].
- Not shown: whether replies generated together score the same as replies generated one at a time. The specification says they may differ.

## H12. The pilot leaderboard (2026-12-18)

- Question: where do levels 1 to 5 stop separating models?
- Run: 17 models, one scenario a cell. Every model has level 5 (26 Dilemmas and 16 Foundations items); eight have all five
  levels in both tiers. Commits `152bfc9`, `f9cdf86`, `1145ae3`. The table is [leaderboard.md](../../leaderboard.md).
- Found at level 5, both tiers together [S: leaderboard]: the first seven models lie between 77.5 and 96.9, the eighth at 74.0,
  the ninth (gpt-oss-20b) at 15.1 and the rest under 10. The intervals of neighbours among the first seven overlap.
- What makes the rows unequal:
  - Seven models were run under draft 0.2 with a cap of 32,000. Of the 48 requests of level 5, 30 are the same in both drafts.
  - Local models ran as 4-bit files. Inkling-2-Mini was served in 4-bit floating point. Ripple's provider does not state a precision.
  - Gemini 4 Neon ran on 16 of the 26 Dilemmas items. Olmo-3.1-32B had a window of 65,536 tokens.
- Two models were run under both drafts at levels 1 to 5, which shows how much one scenario a cell moves [S: `runs/freeze/power.txt`]:

  | Model, Dilemmas | Draft | 1 | 2 | 3 | 4 | 5 |
  |---|---|---:|---:|---:|---:|---:|
  | gpt-oss-20b | 0.2 | 86 | 76 | 52 | 50 | 27 |
  | gpt-oss-20b | 0.3 | 73 | 79 | 71 | 45 | 15 |
  | Trinity-Mini | 0.2 | 17 | 21 | 12 | 3 | 1 |
  | Trinity-Mini | 0.3 | 27 | 17 | 7 | 10 | 1 |

- Not on the board: two models with incomplete files, Seed-OSS-36B-Instruct (1 row) and Xing4.0-29B-A4B (12 rows).
  Why they were stopped is not recorded.
- Decided: publish it as an illustrative pilot, not carried into 1.0.

## H13. Choosing anchors, and two settings that were not what they seemed (2026-12-19)

- Question: which models should tie the lowest and highest levels to something known?
- Done: a literature and price review without model runs (`reports/Calibration pass model choice.md`). It recommended Llama 3.3 70B,
  pinned to a full-precision (fp16) endpoint, for levels 1 to 3, and Claude Fable 5.2 beside Astra for levels 8 to 10.
- Found, temperature: the hosted router drops a temperature that a model does not take and answers normally. Astra and Fable never ran at 0.7,
  although their rows said so. Rows now carry `unsupported` (`d77bae5`).
- Found, effort: every pilot of the three frontier models had asked for medium effort, and the specification did not say so (`c9219e8`).
- Decided: Llama 3.3 70B was kept as an anchor. The pin was not: hosted runs from 20 December on used whichever provider the router
  chose. In the twelve-scenario run (H19) six providers served one model [R]: Parasail 340, DeepInfra 297, Groq 211,
  Amazon Bedrock 103, Cloudflare 94 and CoreWeave 73 answers. Precision is not recorded in the rows. The same holds for the runs of H23, H24 and H27.
- Fable 5.2 was dropped as an anchor after H22, because it runs into its own output limit.

## H14. Each model at its own output limit; effort as a label (2026-12-20)

- Problem: 64,000 still bound one model and not another. Fable 5.2 passed it on 4 of 8 questions (H20), and Astra never came near.
- Done: a review of published limits and of the practice of other benchmarks (`reports/Output token cap for reasoning models.md`). It
  recommended a common ceiling of 128,000.
- Decided by the maintainer: each model runs at its own documented maximum output, with 128,000 sent where none is given. Effort is
  a label on an entry, not a fixed value. Tokens are reported beside scores (`d77bae5`). A reply that hits the model's own limit counts as not answered.
- Not carried through: every calibration run of the low anchors sent 8,000 tokens, and Astra was sent 64,000 until 22 December [R]. Few
  replies were cut: of Llama's 524 slice answers 12, of its 382 in H27 12, of Gemma's none [R].
