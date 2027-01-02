# E9: All 30 modules at all ten levels

| Record | |
|---|---|
| Question | how do models do on the whole benchmark? |
| Dates | 2026-12-24 to 2026-12-26 |
| Asked | Claude Opus 5.6 and Sonnet 5.6 at high and low effort, Fable 5.2 high, Haiku 5.5 low; Granite 4.1 8B, Gemma 4 26B with and without thinking, Qwen4 35B |
| Rule set | before any result |
| Data | `runs/base/` |
| Outcome | complete: ten configurations from 1.05 to 9.69 levels, 42 of 45 pairs told apart; chart by level |
| Not shown | anything on a single cell: one scenario each |

- Question: how do models of different strength do on the whole benchmark, on one set of items? No model has run on all of it since draft 0.3.
- Run: one scenario a cell, seed 541, not used before; 574 requests a model; items as in v0.5.0. Claude models through the local bridge: Haiku 5.5 low,
  Sonnet 5.6 low and high, Opus 5.6 low and high, Fable 5.2 high. Then local models, named here before they are started. Files `runs/base/`.
- Local models, named before any of them was started and before any answer of this run was read: granite-4.1-8b; Gemma 4 26B A4B (NVFP4) with thinking off and
  again with it on; Qwen4 35B A3B (Q4_K_M, its server's default). The output limit is 32,000 for the two that do not think at length, granite and Gemma with
  thinking off, so that a reply that repeats itself for ever ends; it is 128,000 for the others. A model that turns out too slow for this machine is
  stopped and named here.
- It is a pilot. One scenario a cell says nothing about a single cell, and by the specification the interval of a headline from it is too
  narrow to be read.

## Rules, written before any answer was in

1. The three checks on levels cleared are in [E6](../top-levels/E6-levels-cleared.md).
2. Level 8 (seen in [E2](E2-fall-at-level-7.md)). Over the eight stated dilemmas, take the configurations at 40 or more at level 7. If more than half of them are under
   15 at level 8, a smaller row for level 8 is tried on new seeds. Otherwise the rows are left.
3. Duplicates. A Core module is a candidate for removal only if leaving it out turns no pair of models that are separable, and another module of its tier orders the
   models the same way (rank correlation of 0.9 or more on levels cleared). Being answered every time by strong models is not a reason. A candidate is
   checked again on six scenarios a cell before anything is removed.
4. Foundations at levels 6 to 10 has almost no answers so far. A module on which every configuration has 90 or more at levels 6 to 10 is listed as saturated for these models, and nothing
   is removed for it.

## Progress, 2026-12-24 (interim; no rule has been applied yet)

- Complete, 584 requests each: Haiku 5.5 low, Sonnet 5.6 low and high, Opus 5.6 low and high. (The number of requests was given as 574 above; it is 584.)
- Fable 5.2 high stopped at 191 usable answers, nearly all in the Foundations: the subscription's limit for Fable was reached. It resets on 26 December. The four refused requests are recorded as errors and are asked again on a resume. Its partial score is not to be read.
- granite-4.1-8b is running, at about 59 tokens a second over 12 replies at once. The other local models wait for it.
- Fault found in the scorer: with one scenario a cell the interval had no width (Opus high "9.69 [9.69, 9.69]"), and every pair with different scores was called
  separable. The scorer now gives no interval for such a file.
- Method added AFTER the five files had been scored, since check 3 of E6 needs to know which pairs are separable and no method for one scenario a cell had been named:
  levels 1-2, 3-4, 5-6, 7-8 and 9-10 of a module are taken as two draws of one cell (collapsed strata), and the variance of their sum is estimated by the
  square of their difference. Levels differ in difficulty, so the ranges are too wide on average, not too narrow. `runs/tools/pilot.py`.

| Setting | Core, levels cleared | Range | Frontier candidates | Range |
|---|---:|---|---:|---|
| Opus 5.6 high | 9.69 | 9.51 to 9.86 | 8.88 | 8.23 to 9.52 |
| Opus 5.6 low | 9.31 | 9.12 to 9.51 | 7.88 | 7.23 to 8.52 |
| Sonnet 5.6 high | 9.31 | 9.13 to 9.49 | 7.62 | 6.98 to 8.27 |
| Sonnet 5.6 low | 8.86 | 8.66 to 9.05 | 6.75 | 6.15 to 7.35 |
| Haiku 5.5 low | 7.29 | 7.05 to 7.53 | 5.75 | 5.26 to 6.24 |

All pairs are separable by this method on both counts, except Opus low and Sonnet high.

## Progress, 2026-12-24, second entry (interim; no rule has been applied yet)

- Fable 5.2 high is complete after its limit was lifted: 393 more requests, 584 in all, no errors left. Core 9.26 (9.09 to 9.43), Frontier candidates 7.75 (7.15 to 8.35).
  It is not separable from Opus low or Sonnet high on either count.
- Fable's score is held down by the output limit. Of its 18 replies cut at 128,000 tokens, 16 are at levels 8 to 10 of the eight stated dilemmas and `search`. In those 27 cells it was
  right on 7, wrong on 4 and cut on 16; Opus high was right on 18, wrong on 7 and cut on 2. What Fable would have answered is not known. This bears on the third test for the Frontier (replies fit
  the output limit), which will be read for each candidate.
- granite-4.1-8b is complete: Core 1.05 (0.83 to 1.26), Frontier candidates 1.25 (0.76 to 1.74).
- Gemma with thinking off was running at 157 tokens a second over 12 replies. A one-minute trial gave 337 at 32 and 464 at 48, so the queue was restarted with 40 at once (32 with
  thinking on). The 51 finished answers were kept. The 12 unfinished ones were dropped unread and are asked again; long replies are over-represented among them.
  The number at once is recorded in each row.

## Change to the run, 2026-12-25, made after answers had been read

- Gemma with thinking off is complete: Core 2.81 (2.50 to 3.11), Frontier candidates 3.12 (2.39 to 3.86). 97 of 584 replies were cut at 32,000 tokens.
- With thinking on and a limit of 128,000, Gemma had 41 answers after eight hours. 12 of them ran to the limit, 11 on `aggregation`, and each of the 12 was repeating itself when it was cut. Of the 41,
  19.5 were right at 128,000 and at 64,000, and 18.3 at 32,000.
- The output limit is now 32,000 for Gemma with thinking and for Qwen4, not 128,000 as named at the start. The user decided this after seeing those counts. Reasons: the time it would take, and one limit for
  all local models. For a comparison with the Claude settings, use their levels cleared within 32,000 tokens.
- 80 answers were in when the run was stopped. They are kept, and a reply over 95% of 32,000 tokens counts as cut off (44 of 80; right 30.5 before, 29.3 after), so that no question that ran too long gets a second
  try. `runs/tools/recap.py`; the rows as they were are in `gemma-4-26b-a4b-thinking-128k.jsonl`.
- The 32 replies in progress were dropped unread and are asked again. Some had probably passed 32,000 tokens already, so Gemma with thinking gets a second try on those, which favours it slightly.
- Qwen4 is served with 20 slots of 60,000 tokens, not 8 of 150,000.
- Checked at 350 of 584 answers (2026-12-25, 20:36): the limit of 32,000 holds Gemma with thinking down more than the first 41 answers suggested. Of the 270 replies asked at that limit 155 were cut, and only about 41
  of those were repeating themselves (the end of the reply compresses better than that of any finished one); the rest were still reasoning. On the same 350 requests it
  is right on 120.2 and with thinking off on 111.5; at levels 8 to 10, 88 of 97 replies were cut. Its score is to be read as levels cleared within 32,000 tokens, not as what it can do without a limit. The run goes on unchanged.

## Result, 2026-12-26: all ten configurations complete

584 answers each, no error left. `runs/tools/baseline.py` applies the rules; its output is `runs/base/result.txt`. Draft 0.6 has other scenario types and other levels, so these figures are the record of v0.5 and cannot be compared with later ones.

![Share right by level](E9-by-level.svg)

| Setting | Core, levels cleared (95% range) | Within 32,000 tokens | Frontier candidates of 0.5 | Replies cut |
|---|---|---:|---|---:|
| Opus 5.6 high | 9.69 (9.51 to 9.86) | 9.04 | 8.88 (8.23 to 9.52) | 0.3% |
| Opus 5.6 low | 9.31 (9.12 to 9.51) | 9.25 | 7.88 (7.23 to 8.52) | 0.0% |
| Sonnet 5.6 high | 9.31 (9.13 to 9.49) | 8.46 | 7.62 (6.98 to 8.27) | 0.7% |
| Fable 5.2 high | 9.26 (9.09 to 9.43) | 8.13 | 7.75 (7.15 to 8.35) | 3.1% |
| Sonnet 5.6 low | 8.86 (8.66 to 9.05) | 8.68 | 6.75 (6.15 to 7.35) | 0.0% |
| Haiku 5.5 low | 7.29 (7.05 to 7.53) | 5.99 | 5.75 (5.26 to 6.24) | 2.9% |
| Qwen4 35B A3B, limit 32,000 | 4.59 (4.32 to 4.87) | 4.59 | 4.50 (3.81 to 5.19) | 46.9% |
| Gemma 4 26B A4B, thinking, limit 32,000 | 3.18 (2.91 to 3.45) | 3.18 | 3.62 (2.98 to 4.27) | 55.1% |
| Gemma 4 26B A4B, no thinking, limit 32,000 | 2.81 (2.50 to 3.11) | 2.81 | 3.12 (2.39 to 3.86) | 16.6% |
| Granite 4.1 8B, limit 32,000 | 1.05 (0.83 to 1.26) | 1.05 | 1.25 (0.76 to 1.74) | 1.9% |

- 42 of 45 pairs are told apart on the Core. Opus low, Sonnet high and Fable high are not told apart from one another. On the Frontier count neither are Qwen4 and Gemma with thinking, nor the two Gemma settings.
- To set Claude beside the local models use the column for 32,000 tokens. Scores of Qwen4 and of Gemma with thinking are lower bounds: about half of their replies were cut. "Within 32,000" does not say how a model would do if it were told to be brief.
- Within 32,000 tokens low effort counts more than high effort for both Opus and Sonnet (by 0.2 levels; no range was worked out for this).

**The rules:**

| Rule | Outcome |
|---|---|
| E6, 1. Order of levels | Met by all 30 types |
| E6, 2. Adding levels | Met. Four configurations are under 10 at level 8; levels 9 and 10 raise them by 0.00 to 0.12, the limit is 0.2 |
| E6, 3. Order of models | Met. None of the 42 pairs turns at tier weights of 0.3, 0.5 or 0.7, or with any one type left out |
| E9, 2. Level 8 of the stated dilemmas | The rows are left. Five configurations are at 40 or more at level 7, one of them (Sonnet low) is under 15 at level 8 |
| E9, 3. Duplicates | **The rule does not discriminate.** By it all 30 modules are candidates. Ten configurations from an 8B model to Opus 5.6 are so far apart that nearly every module puts them in the same order, and no single module of 30 can turn a pair. Nothing is removed on this ground; a test for duplicates needs models close to one another |
| E9, 4. Saturated Foundations | None: the local models are far below 90 on all eight. For the five strongest settings all but `aggregation` are at 90 or more at levels 6 to 10 |
