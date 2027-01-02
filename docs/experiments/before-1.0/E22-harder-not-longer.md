# E22: harder, not longer, at the top of the scenario types

| Record | |
|---|---|
| Question | Can the top of the scenario types be made harder without being longer? |
| Dates | 2026-12-30 |
| Asked | Claude Opus 5.6 and Sonnet 5.6 at high and low effort, Fable 5.2 high, Haiku 5.5 low |
| Rule set | before any result |
| Data | `runs/e22/`, trial code; its rows carry the version 0.6 |
| Outcome | Harder, yes: Opus averages 67 on what it finishes. But Sonnet and Fable at high effort are cut on 25 of 32, so it does not go in |
| Not shown | whether the form works for all 13 types; no size between five and eight measures was tried |

Written on 2026-12-30 before the cases of the trial were made or any model was asked.

## Why

[E19](E19-play-again.md) showed that five strong Claude settings earn 99.5 on the scenario questions they finish at points 9 to 11, over all 13 types. The maintainer chose a trial of questions that are harder and not longer over leaving it and saying so.
[E11](../top-levels/E11-does-depth-count.md) to [E15](../top-levels/E15-hidden-aims.md) tried five ways to make a case deeper and Opus stayed at 94 or more in each, so this must be something else, and the bar is that it was not found before.

## What was looked at first, without any model

What does a planner earn who does not go through everything? 0 is the type's own short way, 1 the best answer.

| Idea | Planner | Earns | Taken? |
|---|---|---:|---|
| Shorter records, so that thousands of sets of aims stay open (`robust`, point 11) | best plan for 5 sets of aims drawn by their chance | 0.85 to 0.94 | no: a good guess is nearly as good as the whole average, as E15 supposed |
| A larger menu (`tradeoff`, 12 measures, about 400 packages) | adds one measure at a time | 0.78 | no: step by step comes close |
| Every measure is used once and the order is asked (`knot`, 8 measures, 40,320 orders) | step by step; with 20 orders kept in hand | 0.23; 0.35 | **yes** |

Scripts `runs/e22/open.py`, `room.py`, `order.py`; 24 to 60 cases a cell. Today `knot` asks for at most 4 of 5 steps, 205 orders, and `robust` for one of 27 plans: few enough to go through. That is the difference to `slots` and `launch`, where Opus finishes and is wrong.

## What is run

Two types in the new form, `knot` (parties can veto a step) and `robust` (no event, no vetoes, a programme of measures), at the ingredients of point 11: linked hidden agendas that turned once, dishonest answers, three rules that come into force, two parties that look ahead, breakdown. One question: the order. The second part of
each type is left out, which makes room for three more measures. 8 seeds (7701 to 7708), each type, three arms:

| Arm | Measures | Aims |
|---|---:|---|
| `small` | 5 (120 orders) | hidden |
| `hid` | 8 (40,320 orders) | hidden |
| `told` | the case of `hid` | told, record left out |

- Score: the value of the order, averaged over every set of aims that fits; 0 is the better of two short ways (reckoning with no reactions; step by step with them), 1 the best order.
- Kept (`hid` and `told`): the way from 0 to 1 is at least 4 points; 20 orders kept in hand earn at most 0.7; the best of three searches that swap two measures until nothing helps, at most 0.8; reading the parties by one aim, at most 0.8 (`hid`). `small`: the last of these and the way alone. At most 40 sets of aims left.
- Solver: all orders, equal worlds taken together. Checker: from `society.brute` and `society.again`, every order lived through, with a vote of its own.
- First Opus 5.6 at high and low effort (96 replies). Only if rules 1 to 3 are met Sonnet 5.6 high and low, Fable 5.2 high and Haiku 5.5 low. 128,000 output tokens.

## Rules

1. **Wrong and not cut.** On `hid` the finished replies of the two Opus settings average at most 80, and at most 3 of 32 are cut.
2. **The choice does it.** `hid` is at least 15 below `small`.
3. **Not longer.** No text longer than the longest question of its type at point 11 today, and Opus's median output on `hid` at most 1.5 times its median on that type at points 9 to 11 today (`knot` 43,000 at high and 35,000 at low effort, `robust` 70,000 and 54,000), as the mean of the four ratios.
4. **Fits all.** Under 10% of the replies of all six settings on `hid` cut. Today 9 of 11 replies on `robust` at those points are cut for Sonnet and for Fable at high effort, so this is the rule most likely to fail.
5. **Order kept.** Haiku at least 15 below the mean of the Opus settings on `hid`.

All met: the form is worked out for the other types that have an order in them, and tested on new seeds before anything enters the benchmark. 1 or 2 not met: the idea has failed, there is no second try, and the limit is stated in the specification. 1 and 2 met, and 3 or 4 not: `told` is read by the same rules;
if it meets them, the choice is hard and what does not fit is reading hidden aims and searching together, and the maintainer decides what to give up. Nothing goes into the benchmark from this trial itself.

What it cannot show: whether it works for all 13 types. Those that ask for a package have no room this way (table above). And cases are chosen so that the short ways fail, as for the stated types; that makes hard cases, not typical ones.

## The cases (2026-12-30, before any model was asked)

48 cases, `runs/e22/cases.pkl` (`make.py`), sha256 `e64c9dad194b7cf9e31878add323103a29a9ed3c68bd9a9e37ad613f3169873d`. Solver and checker agree on all 48. The longest text of `hid` has 14,883 characters on `knot` (15,673 today at point 11) and 13,749 on `robust` (14,420), so the first part of
rule 3 is met. What short ways earn on average, `hid`: 20 orders kept in hand 0.01 (`knot`) and 0.28 (`robust`), the best of three swap searches 0.54 and 0.60; on `small` 0.75 and 0.80, 1.0 and 0.70.

## Opus 5.6 at high and low effort (96 replies, 2026-12-30, written before the other settings were asked)

Mean score of the finished replies, with the median output in thousands of tokens (`runs/e22/result.py`):

| Setting | Type | `small` | `hid` | `told` |
|---|---|---:|---:|---:|
| high | `knot` | 99 (50k) | 90 (71k) | 99 (42k) |
| high | `robust` | 100 (61k) | 72 (117k), 3 of 8 cut | 87 (83k) |
| low | `knot` | 100 (39k) | 71 (42k) | 87 (26k) |
| low | `robust` | 97 (42k) | 35 (57k) | 79 (34k) |

| Rule | `hid` | |
|---|---|---|
| 1. at most 80, at most 3 of 32 cut | 66.4; 3 of 32 | met, the cuts just |
| 2. at least 15 below `small` | 32.6 | met |
| 3. output at most 1.5 times today's | 1.39 (`knot` 1.64 and 1.19, `robust` 1.67 and 1.06) | met |

This is the first of six ideas under which finished replies of Opus are wrong this often. Two things speak against joy: at high effort Opus still earns 90 on `knot`, with full marks on 6 of 8; and on `robust` it needs 117k of the 128k tokens, so there it is close to a question of length after all.

`told` misses rule 1 (88.1) and rule 2 (10.8 below `small`). It can therefore no longer stand in for `hid`, whatever the other settings do, and they are asked `hid` alone: 16 cases each. Rules 4 and 5 look at nothing else.

## All six settings on `hid` (64 more replies, 2026-12-30)

| Setting | `knot`: finished, cut | `robust`: finished, cut | All 16, a cut reply as 0 | Cut |
|---|---|---|---:|---:|
| Opus 5.6 high | 90, 0 of 8 | 72, 3 of 8 | 67 | 3 |
| Opus 5.6 low | 71, 0 | 35, 0 | 53 | 0 |
| Sonnet 5.6 low | 44, 0 | 6, 0 | 25 | 0 |
| Sonnet 5.6 high | 88 (two replies), 6 of 8 | none finished, 8 of 8 | 11 | 14 |
| Fable 5.2 high | 74 (two replies), 6 of 8 | none finished, 8 of 8 | 9 | 14 |
| Haiku 5.5 low | 0, 0 | 0, 0 | 0 | 0 |

- **Rule 4 is not met:** 31 of 96 replies cut, 32%, where under 10% was asked. Rule 5 is met: Haiku is 66 below Opus.
- `told` cannot take its place, as said above. So the form **does not go into the benchmark**.
- What was learned: a choice among 40,320 orders does make strong settings err, which no earlier idea did. Opus and Sonnet at low effort, which are not cut at all, are wrong often and are told far apart (53 and 25). But the settings that think longest run out before they have an answer, and Sonnet at high effort would stand below Sonnet at low effort.
  Within 128,000 tokens this form is harder and longer.
- A size between 5 and 8 measures was not tried. The rules allow no second try where the idea fails; here it worked and did not fit, which they leave to the maintainer.

**Note of 2026-12-30:** replies that had finished with 95% or more of the limit used counted as cut when this was written. They have since been scored ([E23](E23-finished-is-finished.md)). On `hid` 27 of 96 replies were really cut, 28%, and rule 4 is still not met. All 16 cases: Opus at high effort 74 (was 67), Fable 26 (was 9), the others as above. The verdict stays.

**Decision of 2026-12-30:** the maintainer ends the search for harder top levels before 1.0. No size between five and eight measures is tried. The limit is stated in the specification under "Known limits".
