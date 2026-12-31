# E27: a smooth climb for the scenario types

Written on 2026-12-31 before any model was asked.

## Why

[E25](E25-levels-in-the-middle.md) found a cliff in the 13 scenario types. The maintainer asks for the calibration to go on until the fall is smooth, as it was in draft 0.5. The same 13 types there, levels 1 to 10, one scenario a cell ([E9](../calibration/E9-full-baseline.md)):

| Setting | Draft 0.5, levels 1 to 10 | Draft 0.6, points 1 to 11 (pilot, set B) |
|---|---|---|
| Haiku 5.5, low effort | 99 100 100 97 86 88 65 64 64 75 | 96 65 65 43 35 19 16 30 19 21 24 |
| Qwen4 35B A3B | 97 86 89 87 57 27 27 13 16 15 | 82 0 0 0 0 0 0 0 0 0 0 |
| Gemma 4, thinking | 86 85 60 43 16 8 3 0 3 7 | 40 11 14 12 2 5 9 6 1 2 1 |
| Gemma 4, no thinking | 81 74 51 41 15 7 4 7 2 12 | 31 22 28 17 18 16 10 14 24 28 14 |

There are two cliffs: at point 2, where the aims of all three parties are hidden at once, and at point 5, where agendas, untrue answers, a second round and a longer record come in at once. Draft 0.5 had no hidden aims, and strong settings were at 93 to 100 at all its levels.

## What is changed

- All 13 types get the same change, in the shared world. Nothing is changed for one type or for one model.
- One new ingredient: **how many parties hide their aims**. Until now all three or none. The aims of the others are stated, and there is no record of them. So the work of inference can grow by one party at a time, below agendas and with them.
- Trial code in `runs/e27/code`. The benchmark itself stays as it is until the rules below are met.

## Step 1: which ingredient does it? (exploration, no rule)

Ten points, the old 1, 2, 3 and 5 and six new ones. 13 types, one scenario each (seed 9701), Haiku 5.5 at low, medium and high effort.

| Point | Aims hidden | Agendas | Answers | Rounds |
|---|---|---|---|---|
| 1.5 | of one party | no | none | 1 |
| 4.5 | of three | no | true | 2 |
| 5.1, 5.2, 5.3 | of one, two, three | yes | true | 2 |
| 5.4 | of one | yes | may be untrue | 2 |

## Step 2: a new dial, and rules for it

From step 1 a dial is laid out in which every point adds one thing, and six of its points become the levels. It is asked on new seeds, by the ten settings of the pilot. A setting is *in the middle* if its mean over the six levels on the scenario types lies between 10 and 90.

1. **No cliff.** For every setting in the middle, no level is more than 40 points below the one before it. (Draft 0.5, at the six points the other types use, had falls of up to 44 for these settings; draft 0.6 has 82.)
2. **Levels that say something.** Every setting in the middle has at least two levels with a mean between 20 and 80.
3. **The order of settings holds.** Over all 30 types at least 43 of the 45 pairs of settings are told apart, by the method of E17 (45 and 44 now).
4. **It fits.** Over the Claude settings at most 10% of the replies on the scenario types are cut.
5. **The top is not made easier.** The last level keeps the ingredients of point 11.

If a rule is missed, the dial is changed and asked again on new seeds; every round is written down here with what it showed. A dial that meets the rules is then confirmed once more on seeds never used before, and only that confirmation counts as evidence.
What is judged is the fall over all settings in the middle, never the score of one model.
