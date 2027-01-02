# E13: Can the engine score decisions made with missing facts?

| Record | |
|---|---|
| Question | can the engine score decisions made with missing facts? |
| Dates | 2026-12-25 to 2026-12-26 |
| Asked | Claude Opus 5.6 at high and low effort, Haiku 5.5 low |
| Rule set | before any result |
| Data | `runs/unsure/`, trial code |
| Outcome | the scoring works and tells Haiku from Opus; no room above Opus (100) |
| Not shown | whether depth adds anything beyond the amount of work; the cases were small enough to finish |

- Question: real civic decisions have missing facts, values in conflict and unsure outcomes. Can the present question types carry these, scored by the engine alone, with room above strong models? The maintainer's conditions: no
  further track, no grading by people or by another model.
- Why `timing` first: it already is about acting now or waiting for news, and it is saturated. In the baseline all six Claude settings have 100 on it at every level from 6 to 10.

## Design

- As now: a story from the archetype table, two parties, measures of which exactly one is settled on.
- New: the yields depend on conditions nobody knows (3, 5 and 7 at levels 6, 8 and 10). A background (2, 3, 3) that cannot be observed makes them hang together, so a report on one says something about the others. No chance is stated:
  only that each was drawn evenly from 0 to 100 percent, and how often the condition held in 3 to 18 earlier cases. Up to 1, 2 and 3 reports out of 3, 5 and 8 can be bought one after another; each is wrong at times, with only its past record given.
- First question: a whole plan (which report, what then on yes and on no, down to the measure) under each of two values: the sum of the two parties' yields, and the yield of whoever gets less.
- Second question, the reasons: three chances after stated reports, and the one condition most worth knowing.
- Score of a plan: its average result over every way things could be, worked out in full and not by drawing lots. 0 is a rule of thumb (take every condition as it mostly was, settle at once), 1 the engine's best plan, in proportion between. A
  chance scores by its squared distance from the right one, measured against what was likely before the reports. Free text is not scored.
- Cases are kept only if finding out matters (settling at once has at most 0.6 of the way, one report at most 0.9 from level 8), one condition is clearly most worth knowing, and from level 8 looking one step ahead misses the best plan under at least one value.
- Prototype only, outside the package: `runs/unsure/`. Levels 6, 8 and 10, seeds 801 to 806, 18 scenarios, 36 questions a model.

## The engine alone, checked before any model was asked

- A second scorer written from the wording, in whole fractions and with the background kept, agrees on the best value, on 40 random plans a case, on the chances and on the condition most worth knowing, in all 18 cases.
- Lived through 40,000 times each (chances drawn from what the records leave open, then the case, the reports and the plan), 72 averages differ from the computed ones by chance only (standard scores: mean 0.12, spread 0.83, largest 2.2).
- Ways of planning, mean score of the plans:

| | Level 6 | Level 8 | Level 10 |
|---|---:|---:|---:|
| Random plan | 0.04 | 0.01 | 0.01 |
| Rule of thumb | 0 | 0 | 0 |
| Settle at once, as well as can be | 0.10 | 0.13 | 0.24 |
| Best with one report | 1.00 | 0.77 | 0.80 |
| One step ahead at a time | 1.00 | 0.94 | 0.94 |
| Best | 1 | 1 | 1 |

- The order of these stays the same if the unknown chances are taken to lie nearer the ends or nearer the middle, or the records are taken at face value.
- Room to grow: with 10 conditions, 12 reports and 3 bought the exact plan takes under 2 seconds. But in 8 of 12 larger cases drawn without filters the rule of thumb was already best: more unknowns can also make finding out worthless.

## Rule, written before any answer was in

Models: Opus 5.6 high, Opus 5.6 low, Haiku 5.5 low; limit 128,000; one mixed order; 108 requests. A scenario's score is the mean of its two questions. The approach holds up for this type if all of these are met:

1. Room: Opus high has at most 90 on levels 8 and 10 together (100 on `timing` today).
2. It tells models apart: Opus high is at least 15 points above Haiku over all 18 scenarios, and the 90% range of the difference (scenarios drawn again within levels) is above 0. Today the difference is 0.
3. It is not a lottery: Opus high has at least 50 at level 6.
4. The mean of the three settings is lower at level 10 than at level 6.
5. Under 10% of replies are cut off in each setting.
6. Settings that rule 2's method tells apart keep their order under each of the three other assumptions above.

If 1 fails, missing facts do not give room by themselves. If 2 or 3 fails, uncertainty flattens the differences. If only 5 fails, the cases are too long and not wrong in kind. Six scenarios a level: figures for single levels and for single parts are for
orientation. Whether the difficulty is depth or only more to work out is not tested here.

## Result (2026-12-26)

108 of 108 answered or cut, no errors. Cases, code and analysis unchanged from before the run (checked by hash); every answer scored a second time got the same score.

| | All | Level 6 | Level 8 | Level 10 | Plans at 6 / 8 / 10 | Reasons at 6 / 8 / 10 | Cut % | Best plan found % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Opus high | 99.9 | 100.0 | 100.0 | 99.8 | 100 / 100 / 99.6 | 100 / 100 / 100 | 0 | 97 |
| Opus low | 100.0 | 100.0 | 100.0 | 100.0 | 100 / 100 / 100 | 100 / 100 / 100 | 0 | 100 |
| Haiku low | 84.8 | 99.9 | 77.7 | 76.8 | 100 / 59 / 54 | 100 / 97 / 100 | 2.8 | 44 |

| Rule | Met? |
|---|---|
| 1. Room: Opus high at most 90 on levels 8 and 10 | **no**, 99.9 |
| 2. Opus high at least 15 above Haiku, range above 0 | yes, barely: 15.1 (10.0 to 20.3) |
| 3. Opus high at least 50 at level 6 | yes, 100 |
| 4. Lower at level 10 than at level 6 | yes, 92.2 against 100, all of it Haiku |
| 5. Under 10% cut | yes |
| 6. Order kept under the other assumptions | yes; Opus 96 to 99, Haiku 78 to 83 |

- By the rule, missing facts do not give room by themselves. The way of scoring holds: it repeats, it agrees with a second scorer, and it tells Haiku from Opus where the old `timing` gave both 100.
- Checked because it surprised: could the Claude models have run code or read the answers? No. The shim starts each request with all tools off, in safe mode, with no saved session, and refuses a reply of more than one turn.
- Looked at afterwards: Opus found the best plan by working through every combination (median 28 to 36 thousand tokens for the plans at level 10). The chance questions are too easy for all three. The cases gave a full account of how
  the unknowns came about, and once that is given, uncertainty is arithmetic. The cases were also small enough to finish.
- Taken with [E11](E11-does-depth-count.md) and [E12](E12-worst-case.md): what strong models have failed on so far is cases with more to work through than they do in a reply. Whether depth adds anything beyond the amount of work has to be tested with
  the amount of work held equal.
