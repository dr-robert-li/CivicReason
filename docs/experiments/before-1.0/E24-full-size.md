# E24: a rehearsal of the benchmark at its full size

| Record | |
|---|---|
| Question | Does the benchmark run at its full size, and are six scenarios a cell enough? |
| Dates | 2026-12-30 to 2026-12-31 |
| Asked | Claude Opus 5.6 low, Granite 4.1 8B |
| Rule set | before any result |
| Data | `runs/e24/` |
| Outcome | Yes, both: 1,526 requests a setting without an error, all six rules met. Opus at low effort 5.74 (pilot 5.73), Granite 1.10 (1.14), ranges of 0.04 and 0.08 to either side. But the 13 scenario types hardly show the levels: Opus is near the top at every one, Granite near the floor |
| Not shown | settings in the middle, settings that are often cut, and hosted providers |

Written on 2026-12-30 before any model was asked.

## Why

No model has run on the whole of draft 0.6. The pilots had one scenario for each type and level; the benchmark has six. This run is to show that the ordinary command gets through at that size, what it takes, and
whether six scenarios give a headline as precise as the pilot suggests. It is a rehearsal and not a result: the seeds are the placeholders of `config.json` and the specification is not frozen.

## What is run

- All 30 types, six levels, the six seeds of `config.json` (101 to 106). No question of draft 0.5 or 0.6 has been asked with these seeds, and nothing was tuned on them.
- Two settings, one near the top of the pilot table and one at its foot, both hardly ever cut in it: Claude Opus 5.6 at low effort (local bridge, limit 128,000 tokens, 16 requests at once) and
  Granite 4.1 8B (vLLM on our machine, limit 32,000, 40 at once; the pilot had 12).
- The code of commit `89d45b9`, copied to `runs/e24/code`, with the ordinary command. The scenarios are made once beforehand, several at a time, and read from disk (`runs/e24/fill.py`, `go.py`), so that the GPU does not wait for them.
- Granite runs in three turns (two scenarios a cell, then four, then six), each under the lock shared with another project. The last turn is the full command, which also asks again whatever is missing.
- A run that stops, for example at a usage limit, is carried on with the same command. Every stop is written down here.

## Rules

1. **It gets through.** Every request is on record in both files, none ends as an error, both models were given the same prompts, and every reply scored again from its stored text gives the stored score.
2. **Six are enough.** The 95% range of each headline is at most 0.10 levels to either side. If it is wider for either setting, the number of scenarios is decided again before the freeze.
3. **The pilot was right.** Each headline differs from that of the pilot (Opus low 5.73, Granite 1.14) by no more than chance allows: 1.96 times the standard error of the difference, with the pilot's own ranges. The wording of 35 places and the size of `play` have changed since most of the pilot's answers were made, so a miss can have that reason too.
4. **Levels get harder.** For neither setting is a level's score above that of the level below it by more than chance (95% range of the difference, scenarios drawn again).
5. **It fits.** At most 5% of the replies of either setting are cut off.
6. **Every type tells them apart.** In each of the 30 types Opus clears more levels than Granite, with a 95% range of the difference above 0. A type that fails is looked at before the freeze; none is dropped for it, since all 30 stay.

Reported without a rule: time, tokens and what the run would cost at list price; the spread of the headline with one to five scenarios; how well stated confidence matches.
How high either model scores is not a criterion.

## Progress, 2026-12-30, 20:35 (interim; Granite is still running)

- **Before the start.** The full benchmark is 1,080 scenarios and 1,526 requests. Making the scenarios took 42 minutes of processor time, which the ordinary command spent on one core before its first request. On twelve cores it is five minutes, and the
  runner now uses all cores (commit `67ca0ee`). This run reads scenarios made that way from the frozen code; every correct answer scores in full.
- **Opus is complete:** 1,526 of 1,526 on record in 2 hours 49 minutes, without a stop or an error, one reply cut. Headline 5.74 (5.70 to 5.78); the pilot had 5.73. The rules are applied when both settings are complete.
- **Change to the run: Granite at 28 requests at once from its second turn, not 40.** In the first turn the server's memory for running replies (276,000 tokens) was full after about 40 minutes. The server then sets
  requests aside and works out their text again, and its speed fell from about 150 tokens a second to between 25 and 120. Answers are not touched by this, only time. The turn is not stopped, since a stop would drop the longest replies and give them a second try.
  The change was made after 398 of Granite's outcomes had been counted (390 answered, 8 without an answer); its scores had not been looked at.

## Result, 2026-12-31: all six rules are met

`runs/e24/read.py` applies the rules; it was written on 2026-12-30 while the first replies came in and before any score was looked at. 1,526 requests a setting, no stop and no error in either run.

| | Opus 5.6, low effort | Granite 4.1 8B |
|---|---:|---:|
| Levels cleared, of 6 (95% range) | 5.74 (5.70 to 5.78) | 1.10 (1.02 to 1.18) |
| The same in the pilot, one scenario a cell | 5.73 (5.59 to 5.87) | 1.14 (0.97 to 1.31) |
| Foundations, Dilemmas | 5.95, 5.66 | 0.73, 1.24 |
| Share right at levels 1 to 6 | 100, 100, 99, 99, 98, 77 | 39, 31, 18, 9, 8, 6 |
| Replies cut, replies without an answer | 1, 0 | 16, 35 |
| Tokens in, out (million) | 8.1, 17.8 | 5.2, 4.4 |
| Time | 2 h 49 min, 16 at once | about 14 h on the GPU in three turns, 40 and then 28 at once |
| At list price | 419 USD | our own machine |

1. **It gets through: met.** All 1,526 requests are on record in both files, no prompt differs from the frozen one, and all 3,052 replies scored again from their stored text give the stored score.
2. **Six are enough: met.** The ranges reach 0.04 levels to either side for Opus and 0.08 for Granite; 0.10 was allowed. Six scenarios a cell stay.
3. **The pilot was right: met.** Differences of +0.01 (0.15 allowed) and -0.04 (0.19 allowed).
4. **Levels get harder: met.** No level scores above the one below it, for either setting.
5. **It fits: met.** 0.1% and 1.0% of the replies are cut.
6. **Every type tells them apart: met** in all 30. The nearest is `copies`, 4.83 against 2.50 (range of the difference 1.6 to 3.2).

Confidence: Opus states 93 on average and is fully right on 95% of its replies. Granite states 95 and is fully right on 9%.

## Looked at after the results were seen

Where the fall by level comes from (`runs/e24/groups.py`), share right at levels 1 to 6:

| | Opus 5.6, low effort | Granite 4.1 8B |
|---|---|---|
| 13 scenario types | 100, 100, 99, 99, 99, 98 | 25, 23, 17, 15, 16, 15 |
| 9 other Dilemmas | 100, 100, 100, 100, 96, 28 | 61, 50, 26, 6, 0, 0 |
| 8 Foundations | 100, 100, 100, 96, 100, 99 | 37, 21, 9, 3, 2, 0 |

- Nearly all that Opus loses it loses at level 6 of `search` and the eight stated dilemmas. The scenario types and the Foundations have no room above it, as the specification says under "Known limits".
- On the scenario types Granite stands near a floor of about 15, made of parts of answers that a guess also earns, and falls by only 8.5 points from levels 1 and 2 to levels 5 and 6 (4.7 to 12.3). On `delay`, `principles`, `stability`, `credibility` and `tradeoff` it does not fall at all, or by a point.
- So rule 4 is met by the average, and for these two settings the 17 other types carry it. 
- The pilot (set B, one scenario a cell) says the same of most other settings. On the scenario types Opus at both efforts and Sonnet at low effort have 96 or more at every level; Haiku falls in steps, 96, 65, 35, 16, 19, 24; Sonnet and Fable at high effort fall
  to 46 and 62, mostly because replies are cut; Qwen4 has 82 at level 1 and 0 above it; Gemma and Granite have 40 or less from the start. So these 13 types separate strong from weak clearly, and the levels within them say little about most settings of the pilot.

## What this does not show

- Nothing about settings in the middle of the table, where levels of the scenario types matter most, nor about settings that are cut often (Sonnet 5.6 and Fable 5.2 at high effort).
- Neither the command with unpublished seeds nor a hosted provider was rehearsed.
- The seeds are placeholders. These figures are not results of the benchmark.
