# E27: a smooth climb for the scenario types

| Record | |
|---|---|
| Question | Can the scenario types climb as smoothly as in draft 0.5? |
| Dates | 2026-12-31, open |
| Asked | Claude Haiku 5.5 low, medium and high, Sonnet 5.6 and Opus 5.6 low and high, Fable 5.2 high; Granite 4.1 8B, Gemma 4 26B with and without thinking, Qwen4 35B |
| Rule set | in part before |
| Data | `runs/e27/`, trial code; its rows carry the version 0.6 |
| Outcome | so far yes: every setting whose replies are not cut off climbs without a cliff, and 44 of 45 pairs of settings are told apart; two local settings are still to finish with a larger limit |
| Not shown | single types: one to three scenarios a cell. Step 1 was exploration without a rule |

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

## Step 1, result (2026-12-31)

One scenario for each type and point, seed 9701; mean score. In brackets: replies cut at 128,000 tokens.

| Case | Haiku low | Haiku medium | Haiku high |
|---|---|---|---|
| 1: aims stated | 100 | 100 | 99 |
| 1.5: one party's aim hidden | 92 | 100 | 100 |
| 2: all three hidden | 53 | 75 | 90 (1) |
| 3: all three hidden, truthful answers, an event | 68 | 91 | 84 (2) |
| 4.5: the same over two rounds | 40 | 80 | 88 (1) |
| 5.1: agendas, one party's hidden | 24 | 49 | 33 (7) |
| 5.2: agendas, two parties' hidden | 25 | 30 | 19 (8) |
| 5.3: agendas, all three hidden | 27 | 19 (1) | 24 (4) |
| 5.4: 5.1 with untrue answers | 29 | 19 (2) | 52 (6) |
| 5: today's point 5 | 20 | 21 | 19 (4) |

So the upper cliff is the agenda itself, even if only one party has a hidden one. A second round costs medium and high effort little, and untrue answers add nothing that can be seen at this size.

An agenda hides three things: what it is, which figure brings it in, and at what level. So a further ingredient was tried on the same seed: **it is stated when each agenda is in force** (an addition made after the first ten points had been read).

| Case | Haiku low | Haiku medium | Haiku high |
|---|---|---|---|
| 5.6: agendas, one party's hidden, stated when in force | 30 | 72 | 82 (2) |
| 5.7: agendas, all three hidden, stated when in force | 16 | 42 | 46 (4) |

These two lie between the points on either side of the cliff.

One thing went wrong on the way. The first run of these two points stopped early in all three settings, because the local bridge to Claude took only five waiting connections. The bridge was given a longer queue and the runs were resumed; refused requests are not scored.

## Step 2: the dial that is tried

| Point | What it adds | Level |
|---|---|---|
| 1 | nothing hidden (as before) | 1 |
| 2 | one party's aim is hidden | |
| 3 | all three aims are hidden, an event (as before) | 2 |
| 4 | a second round | |
| 5 | agendas; one party's aims are hidden; stated when agendas are in force | 3 |
| 6 | two parties' aims are hidden | |
| 7 | all three parties' aims are hidden | 4 |
| 8 | linked agendas, untrue answers, a law, not stated when in force (as before) | |
| 9, 10, 11 | as before | 5, -, 6 |

Only levels 3 and 4 change. The scenarios of points 1, 3, 8, 9 and 11 are the same to the letter as before (checked for all 13 types on seed 9731), so earlier replies at levels 1, 2, 5 and 6 still count.

**Asked now:** points 5 and 7, two scenarios for each type (seeds 9711 and 9712), Haiku 5.5 at low, medium and high, Sonnet 5.6 at low and high, Opus 5.6 at low. Read together with the earlier replies at the other four levels (pilot set B, and E25 for Haiku at medium and high). This is a trial round. The rules are judged on it to decide whether to go on, and the evidence is the confirmation on all six levels with new seeds.

## Step 2, result (2026-12-31)

Mean score on the 13 types; in brackets the replies cut. The point with two parties hidden (6 in the table above) was asked as well, on the same seeds; the columns for one and for three parties include seed 9701 of step 1.

| Setting | Agendas, one party hidden | Two hidden | Three hidden |
|---|---|---|---|
| Haiku 5.5, low | 29 | 32 | 24 |
| Haiku 5.5, medium | 67 | 55 | 43 |
| Haiku 5.5, high | 85 (5 of 47) | 65 (8 of 32) | 44 (18 of 48) |
| Sonnet 5.6, low | 100 | not asked | 98 |
| Sonnet 5.6, high | 100 | not asked | 100 |
| Opus 5.6, low | 100 | not asked | 100 |

With two hidden as level 3 and three hidden as level 4, joined with the earlier replies at the other levels:

| Setting | Levels 1 to 6 | Largest fall | Before |
|---|---|---|---|
| Haiku 5.5, low | 96 65 32 24 19 24 | 33 | 31 |
| Haiku 5.5, medium | 95 93 55 43 26 15 | 38 | 68 |
| Haiku 5.5, high | 96 96 65 44 23 13 | 31 | 78 |

With one hidden as level 3 the largest fall at high effort is 41, so two hidden is taken. The dial that goes to the confirmation:

| Point | What it adds | Level |
|---|---|---|
| 1 | nothing hidden | 1 |
| 2 | one party's aim is hidden | |
| 3 | all three aims are hidden, an event | 2 |
| 4 | agendas; it is stated when they are in force; one party's aims are hidden; two rounds | |
| 5 | two parties' aims are hidden | 3 |
| 6 | three parties', with more answers from each | |
| 7 | three parties' | 4 |
| 8 | linked agendas, untrue answers, a law, not stated when in force | |
| 9, 10, 11 | as before | 5, -, 6 |

### The lower cliff

Qwen4 answered 42 of the easier questions of step 1. At point 1 it finished all 9, with a median of 11,000 tokens. Of the 33 at points 1.5 to 4.5 it finished one; the other 32 were cut at 32,000 tokens, the limit we set for models on our own machine. Its fall from level 1 to level 2 therefore shows our limit and says nothing about whether it could have answered. The run was stopped there, and the same questions at points 2 and 3 are asked again with 100,000 tokens. That is a check on the cause, not part of the confirmation.

## Step 3: the confirmation, rules as set before the questions were drawn

All six levels, seeds 9801 to 9803, never used before. Haiku 5.5 at low, medium and high answers three scenarios for each type and level; Sonnet 5.6 low and high, Opus 5.6 low and high, Fable 5.2 high, Granite, and Gemma without and with thinking answer the first two; Qwen4 the first one, at 32,000 tokens.

The five rules above hold, with two additions made now, after step 2 and before the confirmation:

- Rule 1 and rule 2 are read for the twelve settings one by one. A setting that has more than half of its replies cut at the level it falls to is reported but not counted, because that fall shows the output limit. This was added because of Qwen4, and the results are given with and without it.
- Rule 3 is read over the ten settings of the pilot, whose replies on the other 17 types are taken from there.

If a rule is missed by a setting that counts, it is a miss, however small.

## Step 3, first part (2026-12-31)

234 scenarios, 278 requests, frozen before anything was asked (`step3.pkl`, SHA-256 begins with `ed01a192b58dcbf6`). Complete so far:

| Setting | Levels 1 to 6 | Largest fall | Levels at 20 to 80 | Replies cut |
|---|---|---|---|---|
| Haiku 5.5, low | 95 63 29 22 22 17 | 34 | 4 | 0 of 278 |
| Haiku 5.5, medium | 95 90 56 45 24 19 | 35 | 3 | 1 of 278 |
| Haiku 5.5, high | 95 91 55 53 21 20 | 36 | 3 | 39 of 278 |
| Opus 5.6, low | 100 100 100 100 100 98 | not in the middle | | 0 of 187 |

The three settings of Haiku meet rules 1 and 2 on questions never used before. At high effort 17 replies were cut at level 3 and 15 at level 4.

**Not complete:** Sonnet 5.6 low and high, Opus 5.6 high and Fable 5.2 high stopped part of the way when the weekly limit of the Claude subscription was reached; it resets on 2 January 2027. Nothing is concluded from these four yet. One is open on the rules: Sonnet at high effort stands at 100 100 100 100 83 42 with 75 of 187 replies in, a fall of 42 to the last level. The last level is the same as in draft 0.6. The runs are resumed with the same questions, and the four local settings are asked meanwhile.

### The lower cliff, checked

Qwen4 on the questions of step 1 at points 2 and 3, with 100,000 tokens in place of 32,000 (31 requests, 5 of them cut): 59 and 71. With 32,000 tokens all 20 replies it gave at these points were cut. So its cliff after level 1 comes mostly from our output limit and not from the questions.

## Step 3, second part (2027-01-01)

The four local settings and both settings of Sonnet are complete, on the same frozen questions.

| Setting | Levels 1 to 6 | Largest fall | Levels at 20 to 80 | Replies cut, by level |
|---|---|---|---|---|
| Sonnet 5.6, low | 100 98 100 100 97 84 | not in the middle | | 0 0 0 0 0 1 |
| Sonnet 5.6, high | 100 100 100 100 68 38 | 32 | 2 | 0 0 0 0 11 21 (of 32) |
| Granite 4.1 8B | 36 24 17 18 23 14 | 12 | 3 | none |
| Gemma 4, no thinking | 40 23 26 13 22 18 | 17 | 4 | 5 5 3 7 3 1 |
| Gemma 4, thinking | 57 6 1 0 2 0 | 50 | 1 | 5 24 24 28 28 29 |
| Qwen4 35B A3B | 80 0 0 0 0 0 | 80 | 1 | 2 16 15 16 15 15 (one scenario a cell) |

- **Rules 1 and 2.** Of the eight settings in the middle six meet both: the three of Haiku, Sonnet at high effort, Granite, and Gemma without thinking. Gemma with thinking and Qwen4 miss both. More than half of their replies at level 2 were cut at 32,000 tokens, so by the addition made before the questions were drawn they are reported and not counted. Without that addition both rules would be missed.
- The fall of 42 that stood for Sonnet at high effort in the first part came from 75 replies. With all 187 it is 32. Its fall at the top is for a good part the output limit as well: 21 of its 32 replies at level 6 were cut at 128,000 tokens. At low effort Sonnet has 84 there, with one reply cut.
- **Rule 5** is met: the last level is that of draft 0.6.
- **Rule 3** cannot be read yet. Of the ten settings eight are complete, and all 28 pairs among them are told apart. The measure uses the six levels only and gives 43 of 45 for draft 0.6, where the one of E17 gives 44. Opus 5.6 and Fable 5.2 at high effort are missing.
- **Rule 4** is read when those two are complete.

### The limit for local models goes up to 128,000 (2027-01-01, decided by the maintainer)

128,000 output tokens is the default of the benchmark where a model states no limit of its own. Only the scripts for our own machine had set 32,000. From now on local models get 128,000 as well, and Granite 120,000, because its window of 131,072 tokens has to hold the question too.

So the settings that were cut at 32,000 are asked again with the new limit: Gemma with thinking, Qwen4, and Gemma without thinking, one scenario for each type and level (seed 9801, 91 requests each), all from the start, also where the earlier reply had finished. Granite had no reply cut, its longest had 9,731 tokens, and is not asked again.

Written before these replies exist: rules 1 and 2 are read on them for the three settings, in place of the replies at 32,000. The addition about cut replies stays as it is. The earlier replies stay on file and in the tables above.

## Step 3, third part (2027-01-02)

Opus 5.6 at high effort is complete: 100 at all six levels, 187 replies, none cut.

- **Rule 3, so far.** Nine of the ten settings are complete and all 36 pairs among them are told apart. The rule asks for 43 of 45, so at most two of the nine pairs with Fable may fall short.
- **Rule 4, so far.** Of the replies of the seven Claude settings that are complete 73 of 1,582 were cut (4.6%; 10% are allowed).
- Fable 5.2 at high effort has 43 of 187 replies and is on hold, by decision of the maintainer. Both rules are read for good when it is complete.

### With 128,000 tokens: levels 1 and 2, and one setting dropped (2027-01-02)

Seed 9801, 30 requests a setting for these two levels.

| Setting | Level 1 | Level 2 | Replies cut |
|---|---|---|---|
| Qwen4 35B A3B | 91 | 89 | 0 of 30 |
| Gemma 4, thinking | 56 | 9 | 14 of 30 (3 and 11) |

- **Qwen4** had 80 and 0 with 32,000 tokens. Its cliff was our limit.
- **Gemma with thinking** does not run out of room, it goes round in circles. The text of all 14 cut replies was compressed in four equal parts: in the last quarter it shrinks to less than 1% of its length, against 20% or more in nearly all replies that finished. More tokens do not help there.
- So for this setting the reason given for the addition to rules 1 and 2, that such a fall shows our output limit, does not hold. By the letter of the rule it is still not counted. In substance it is a fall of 47 points that the setting brings about itself, and it is reported as such.
- **Levels 3 to 6 are not asked of Gemma with thinking at the new limit**, by decision of the maintainer after these replies had been read: they would take about 12 hours of computing, mostly for loops. At 32,000 tokens it had 1, 0, 2 and 0 there.

## Step 3, fourth part (2027-01-02, evening)

Fable 5.2 at high effort is complete: 100, 100, 100, 99, 85 and 60 at levels 1 to 6. Of its 187 replies 18 were cut at 128,000 tokens, 4 at level 5 and 14 at level 6. Its mean is 91, so it is not one of the settings in the middle.

- **Rule 3 is met.** All ten settings are complete and 44 of 45 pairs are told apart; 43 were asked for, and draft 0.6 has 43 by the same measure. The pair that is not told apart is Sonnet at low effort and Fable at high effort (5.43 and 5.42 levels cleared). For Gemma and Qwen4 this reading uses the replies at 32,000 tokens, because those at 128,000 are not complete. It is repeated with the new ones when they are, and both results are given.
- **Rule 4 is met.** Of the 1,769 replies of the eight Claude settings 91 were cut (5.1%; 10% are allowed).

### With 128,000 tokens: levels 3 and 4

| Setting | Levels 1 to 4 | Largest fall so far | Replies cut, by level |
|---|---|---|---|
| Qwen4 35B A3B | 91 89 49 66 | 39.5 | 0 0 3 1 (of 14 to 16) |
| Gemma 4, no thinking (one request of level 3 still out) | 53 22 24 18 | 31 | 1 2 0 0 |

**Qwen4 is close to the line.** Its fall from level 2 to level 3 is 39.5 points and 40 are allowed. With one scenario for each type the scores of the 13 types spread by about 40 points at level 3, so the mean there is uncertain by about 11 points, and the next level is higher again. The rule is met as it was written, but these replies alone do not show that the fall is really below 40. Levels 5 and 6 are still to come for both settings.
