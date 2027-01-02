# E17: calibration of draft 0.6, and how many levels it needs

| Record | |
|---|---|
| Question | Calibration of the 30 types and the number of levels, on two sets of cases; live play |
| Dates | 2026-12-26 to 2026-12-29 |
| Asked | Claude Opus 5.6 and Sonnet 5.6 at high and low effort, Fable 5.2 high, Haiku 5.5 low; Granite 4.1 8B, Gemma 4 26B with and without thinking, Qwen4 35B |
| Rule set | before any result |
| Data | `runs/d06/` |
| Outcome | six levels stay: five, chosen on set A, did not hold on set B. Six types reworked, `play` still does not fit; live play stays apart. The two sets agree within 2 points for nine of ten settings |
| Not shown | that six levels are better than another number; single cells have one scenario |

Written before any of its cases were made. The rules for the number of levels are those of [E16](E16-design.md); this page says how they are worked out.

## Cases

- **Set A.** The 13 scenario types at all 11 points, one scenario a cell, seed 7101 (new). The other 17 types have not changed since draft 0.5, so their answers in the [ten-level baseline](../calibration/E9-full-baseline.md) are used: ten points, one scenario a cell, seed 541.
- **Set B, the confirmation.** All 30 types at all their points, seed 7201 (new). Its cases are made only after set A has been read, and nothing of the choice made on A may be changed by B; B can only confirm it or not.

Settings: Opus 5.6 high and low, Sonnet 5.6 high and low, Haiku 5.5 low, Fable 5.2 high, at 128,000 output tokens; the local models of the baseline at 32,000. Two copies of a mirrored case count as one, at the lower score.

## Each type

1. **Falls.** As in E16: over the settings at 10 to 90 on a type, points 9 to 11 at least 15 below points 1 to 3. A type that fails is reworked once and tested on new seeds.
2. **Fits.** Under 10% of the replies of the Claude settings cut at 128,000 tokens over the type, and, listed but no reason to fail, points where a setting has more than half of its replies cut.
3. **Floors.** A type on which every setting has under 10 at level 1 is unreadable and is looked into.
4. **Saturated and duplicate types** are listed by the rules of E6 and E9, not removed.

## Number of levels

Each choice of levels is a list of points. Six levels: points 1, 3, 5, 7, 9, 11 of the scenario types and 1, 2, 3, 5, 7, 10 of the others. Tried against it: the full grid; each choice that leaves out one of the six; each choice that adds one half-step between two neighbours (points 2, 4, 6, 8, 10 of the scenario types; for the others points 4, 6 and 8 or 9, where there is one between; where there is none the type keeps six).

- **Headline of a choice**: mean over types of the mean over its levels, 0 to 100.
- **Equal tokens**: the budget is what six levels cost at six scenarios a cell, the size of the benchmark. A choice gets as many scenarios a cell as that budget pays for, by the measured mean number of output tokens of each point.
- **A pair of settings is told apart** if the difference of their headlines is more than 1.96 standard errors. The variance of a cell is estimated for each type from the differences between neighbouring points (as in the baseline, where a cell has one scenario too), and divided by the number of scenarios a cell. It is too large rather than too small, since neighbouring points differ in difficulty.
- **Cliff**: on the mean over all types at a level: of the settings at 70 or more on it, at least half and at least two fall by more than 50 to the next.
- Then by E16: add a level if there is a cliff in six, or if six do not tell apart a pair that the full grid does; drop one if every pair stays apart and in order and there is no cliff; if both, add; otherwise six stay. If several choices qualify, the one that tells most pairs apart is taken, and among equals the one with the fewest tokens.
- **Confirmation**: the choice made on A has to hold on B by the same rule. If it does not, six levels stay.

## Set A, result for the types (2026-12-26)

1,050 answers, no request error. Counted by reply, as the rule says (`runs/d06/cal.py` counts by case, which gives the same verdicts).

| Type | Falls by | Replies cut | Verdict |
|---|---:|---:|---|
| tradeoff | 69 | 5.1% | passes |
| knot | 60 | 4.2% | passes |
| impossible | 27 | 5.2% | passes |
| principles | 68 | 7.1% | passes |
| overtime | 79 | **12.5%** | does not fit |
| robust | 96 | **17.8%** | does not fit |
| play | 84 | **22.2%** | does not fit |
| stability | 47 | 1.3% | passes |
| credibility | 81 | **15.5%** | does not fit |
| agenda | 74 | 7.8% | passes |
| incentives | 63 | 9.1% | passes, just |
| timing | 83 | **11.1%** | does not fit |
| delay | 84 | 2.4% | passes |

No type is at the floor on level 1.

**What the falls are made of.** This was looked at after the fact, and it matters more than the verdicts:

| Setting | Mean of the replies that were finished | Replies cut, of 175 |
|---|---:|---:|
| Opus 5.6 high | 99.9 | 0 |
| Opus 5.6 low | 99.5 | 0 |
| Sonnet 5.6 high | 100.0 | 47 |
| Sonnet 5.6 low | 99.3 | 16 |
| Fable 5.2 high | 99.8 | 34 |
| Haiku 5.5 low | 43.2 | 0 |

- The five stronger settings hardly ever finish with a wrong answer. Where they fall, they run out of tokens. The scenario types of draft 0.6 therefore set these settings apart by **how much working they need**, not by mistakes in reasoning. This agrees with E11 to E16, and the draft must say so.
- Haiku writes about 20,000 tokens on points 3 and 4 and about 1,000 from point 5 up. In the replies read, it says that it cannot work the case out and guesses. Its fall is one of giving up.
- Tokens hardly go with the number of sets of aims left open. They go up fourfold at point 5 (agendas, long records, two rounds) and double at point 9 (agendas that turn at an unknown time, three rounds). On the pairs of the pilot more than half of them go into reading the record, the rest into playing the rounds forward.

### Rework of the five types that do not fit

E17 says what happens to a type that fails rule 1, not rule 2. The same is done here: one rework, then new seeds. What was fixed before any change was made:

- Only volume is taken out, no ingredient: the occasions at which things may have turned are fewer, and fewer rounds are played. `play` is also made smaller at points 5 to 8. The other eight types stay exactly as they are.
- Sizes are chosen by the number of tokens Opus low needs on trial seeds, **not by scores**: at most 40,000 on average over points 9 to 11, about what the types that pass need. Trial seeds are not used again.
- Then all six Claude settings answer the five types at the points changed on a new seed, 7111. A type that is still at 10% or more is reported as not fitting, and is not reworked again.
- The number of levels is decided after that, with the local models, whose answers the rule asks for as well.

**Sizes chosen**, by the tokens of Opus low on trial seeds 8401 to 8414 (`runs/d06/lean*.py`; two to four scenarios a point). Mean of points 9 to 11, in thousands:

| Type | Set A | As reworked | What was taken out |
|---|---:|---:|---|
| `robust` | 62 | 38 | two rounds for three; three deeds open to a party for four; one new situation a party for two |
| `play` | 60 | 37 | two rounds for three; from point 5 up fewer joint effects (4 or 5 for 6 to 8) and four measures at most |
| `credibility` | 53 | 38 | two rounds for three; three devices for four; two situations for three |
| `overtime` | 45 | 40 | 9 to 11 rounds for 10 to 14; five policies for six |
| `timing` | 55 | 36 | from point 7 up one round after the measure for two; from point 9 up three measures, three tests, plans of two tests, at most 100 sets of aims left open |

- In all five, from point 9 up, the records are shorter (12, 10, 10 occasions) and **the text says at which occasion things turned**. That was the one step that helped `robust` and `timing` much. The agendas still turn, and what they turned into has still to be found out.
- `timing` had first been given one round only from point 9 up. A test that nothing on the dial goes back caught it, and points 7 and 8 were changed as well.
- No model was asked for scores in choosing. The five types pass the checks without models again: 165 of 165 fresh cases agree between solver, checker and the reader of the text. The other eight types, and the points not named, give the same text, questions and answers as before (122 of 122 scenarios).
- Cases of the test: points 9 to 11 of `robust`, `credibility` and `overtime`, 5 to 11 of `play`, 7 to 11 of `timing`; seed 7111, 21 scenarios, 25 items, `runs/d06/calA2.pkl`, sha256 `2aae963d729b32bd`.
- The [live play result](#result-of-live-play-2026-12-26) was made with `robust` as it was before.

### Result of the rework (2026-12-26)

150 answers on seed 7111, no request error. The new cells take the place of the old ones; the rules are applied to the whole type as before.

| Type | Falls by | Replies cut, before | After | Verdict |
|---|---:|---:|---:|---|
| `overtime` | 79 | 12.5% | 9% | passes, just |
| `robust` | 69 | 17.8% | 6% | passes |
| `credibility` | 33 | 15.5% | 3% | passes |
| `timing` | 44 | 11.1% | 2% | passes |
| `play` | 58 | 22.2% | **17%** | **does not fit** |

- `play` is reported as not fitting and is not reworked again, as laid down. All its cut replies are from Sonnet 5.6 and Fable 5.2, from point 5 up. A low score of such a setting on `play` says that it ran out of tokens.
- What set A showed holds on the new cases: every reply that Opus, Sonnet and Fable finished scores 97 or more, and Haiku guesses (13.5 on average, about 1,000 tokens a reply).
- Of the 26 cut replies 12 are Sonnet's at high effort, 10 Fable's and 4 Sonnet's at low effort.

**Set B is made now**, before the number of levels is read off set A, because the local models have still to answer set A and B holds every point whatever the choice is. The cases of all types are final. Its answers are not looked at until the choice made on A stands on this page.

## Set A, all ten settings, and the choice of levels (2026-12-27)

The four local settings have answered set A and the reworked cells (174 answers each, 32,000 output tokens). The rules above are applied to all ten settings. No answer of set B has been looked at; this section is committed first.

**Number of levels.** The budget is what six levels cost at six scenarios a cell. 45 pairs of settings.

| Levels | Scenarios a cell for the budget | Pairs told apart | Cliffs | Lost against six |
|---|---:|---:|---:|---|
| full grid | 3.1 | 44 | 0 | Sonnet low / Fable |
| **six** | 6.0 | 45 | 0 | |
| six less level 1 | 6.2 | 44 | 0 | Qwen4 / Gemma plain |
| six less level 2 | 6.4 | 45 | 0 | |
| six less level 3 | 7.0 | 45 | 0 | |
| six less level 4 | 7.6 | 45 | 0 | |
| **six less level 5** | 8.1 | 45 | 0 | |
| six less level 6 | 8.4 | 43 | 0 | Sonnet low / Fable, Gemma with thinking / plain |
| six and one more, five ways | 4.6 to 5.7 | 44 or 45 | 0 | Sonnet low / Fable in two of them |

- No choice turns the order of a pair. Six levels have no cliff and lose nothing the full grid has, so no level is added. Four choices of five levels keep every pair; the one with the fewest tokens is six less level 5.
- **The choice made on A: five levels**, points 1, 3, 5, 7, 11 of the scenario types and 1, 2, 3, 5, 10 of the others. By the rule it has to hold on set B; if it does not, six stay.

**Types, with the local settings in.** Rule 1 counts the settings at 10 to 90 on a type, and there are more of them now.

- **`impossible` fails rule 1**: it falls by 9, where 15 is asked for. With the Claude settings alone it had passed (27). The other twelve fall by 24 to 58.
- `play` still does not fit (17% cut), as reported above.
- The two local settings that think are cut at 32,000 tokens in 61% (Qwen4) and 63% (Gemma) of their replies, on the scenario types nearly always from point 2 up. Their scores there say that they ran out of tokens, and little else.

### Rework of `impossible` (written before any model was asked)

- **What was wrong**, found without models on 326 new cases (`runs/d06/tight.py`): the type sometimes takes a case in which almost any package will do. In the case of set A at point 11, 15% of all packages earn 90 or more and a random package earns 42 on average; the median of new cases is 0.5%, the mean of a random package 9. At point 6 it was 12.5%. Granite got full marks at point 11 with the same measure three times.
- **What is changed**: a draw is thrown away if more than one package in 20 earns 90 or more (one in 4 at points 1 to 4, where there are few packages). Nothing else: the dial, the text and the scoring stay.
- **What was tried and not taken**: giving no credit for part 2 until more than half of its answers are right. On the answers of set A the type would still have failed (8 for 9), so it would not have dealt with the cause.
- Without models: 99 of 99 cases agree between solver and checker.
- **Test**: all 11 points on seeds 7121, 7122 and 7123, three scenarios a point and not one, as the failure came from single cases; all ten settings. The rules for a type are applied to these cases alone. If `impossible` fails again, it is reported so and not reworked again.
- **Set B**: with seed 7201 the rework changes the cases at points 1, 6 and 11. Those are asked again, and the new answers take the place of the old in set B. The choice of five levels, made above, is not made again: whether it also comes out of set A with the new cases is reported beside it.

## Live play

`robust` cases of set A at points 5, 7, 9 and 11 plus seeds 7102 and 7103 at the same points, live (`civicreason.live`) and in one prompt, Opus high, Sonnet low and Haiku low. The rule is that of E16.

### Result of live play (2026-12-26)

The same 12 cases, one game and one single prompt each (`runs/d06/live.py`; ranges are 95%, over cases).

| Setting | One prompt | Live | Live less one prompt | Tokens a case, one prompt / live |
|---|---:|---:|---:|---:|
| Opus 5.6 high | 100.0 | 99.5 | -0.5 (-1.5 to 0) | 63k / 52k |
| Sonnet 5.6 low | 70.8 | 73.8 | 3 (-15 to 20) | 87k / 57k |
| Haiku 5.5 low | 17.9 | 27.8 | 10 (-10 to 32) | 1k / 6k |

- The order is the same and all three pairs are told apart both ways. By the rule **live play stays outside the headline**; it ships as a separate test (`python -m civicreason.live`).
- Seen on the side, with no rule behind it: 3 of Sonnet's 14 single prompts were cut at 128,000 tokens, none of its 30 live requests, as a game spreads the work over the rounds.
- Limits: one type, 12 cases, three settings far apart. A difference between live and one prompt of up to some 20 points for a middle setting would not have been seen.

## Why Opus 5.6 is above Fable 5.2 (looked at after the choice on set A; describes, decides nothing)

The order is the expected one: Opus 5.6 is the newer generation. No rule here assumed an order of the two. The gap is made of answers that were cut off, not of
wrong ones. Set A, 444 questions each, the mean over questions (not the headline):

| setting | mean | cut off at 128,000 tokens | mean of the answered ones | median tokens |
|---|---|---|---|---|
| Opus 5.6 high | 97.8 | 2 | 98.3 | 7,253 |
| Opus 5.6 low | 95.3 | 0 | 95.3 | 5,795 |
| Fable 5.2 high | 89.9 | 40 | 98.8 | 14,706 |

- On the 404 questions that Opus high and Fable both answered, Opus was better on 1 and Fable on 2 (mean gap 0.2 points, in Fable's favour). The whole gap of 7.9
  points comes from the cut answers, 32 of the 40 at points 9 to 11.
- Read it as "Opus gets there within the limit", not as "Fable reasons worse": with both near 98 on what they answered, set A cannot tell which reasons better.
  Which questions get answered is itself not random, so the 98.8 is not a score to compare.
- Of the 40, 35 were ended by the limit. The other 5 had finished with 124,325 to 127,858 tokens and count as cut by the rule of the scorer (95% of the limit);
  at least 2 of them were right. Counting all 5 as right would add 1.1 points and leave the order as it is. The rule was not changed.

## Results of the last runs: `impossible` again, and set B (2026-12-29)

All ten settings, 444 answers each on set B and 48 each on the reworked `impossible`, no request error left (`runs/d06/cal.py T`, `cal.py B`). The rules above were
applied as written. Set B was read after the choice on set A had been committed.

**`impossible` passes** on its own test (seeds 7121 to 7123, 11 points, three scenarios each): it falls by 35 where 15 are asked for, and 8.3% of the Claude replies
are cut (22 of 264). Limits: the two weakest settings that do not think stay near 30 at every point, which is about what a guess earns, so the type does not
tell weak models apart.

**Number of levels: six stay.** Five levels, as chosen on set A, do not hold on set B.

| Levels, on set B | Pairs told apart | Cliffs | Lost against the full grid |
|---|---:|---:|---|
| full grid | 45 | 0 | |
| **six** | 44 | 0 | Gemma with thinking / plain |
| **six less level 5 (chosen on A)** | 44 | 0 | Gemma with thinking / plain |
| six less level 1, 3 or 4 | 45 | 0 | |
| six less level 2 | 44 | 0 | Gemma with thinking / plain |
| six less level 6 | 43 | 0 | Opus high / low, Gemma with thinking / plain |
| six and one more, five ways | 44 or 45 | 0 | Gemma with thinking / plain in four of them |

- On set B a pair is lost that the full grid tells apart. By the rule that asks for a level to be added, not dropped, so the choice of five is not confirmed.
  Without level 5 the two Gemma settings even change places (2.5 points one way on A, 0.3 the other way on B).
- It could be said for five that they lose nothing *against six* on set B. That reading was not taken: the rule compares with the full grid as well.
- Other choices of five would have passed on B. They were not the choice made on A, and B may only confirm, so they are not taken up.
- With the new cases of `impossible` in set A, five levels less level 5 are not the choice either: they tell 44 of 45 pairs apart with each of the three seeds.
- **Six levels: points 1, 3, 5, 7, 9, 11 of the scenario types and 1, 2, 3, 5, 7, 10 of the others**, as the draft had assumed. Six were not shown to be better than
  every other choice; no other choice was shown to hold.

**How well the two sets agree** (`runs/d06/both.py`, looked at after the rules; six levels, 0 to 100):

| Setting | A | B |
|---|---:|---:|
| Opus 5.6 high | 97.2 | 97.1 |
| Opus 5.6 low | 95.1 | 95.5 |
| Sonnet 5.6 low | 89.2 | 90.2 |
| Fable 5.2 high | 91.4 | 86.7 |
| Sonnet 5.6 high | 85.7 | 84.2 |
| Haiku 5.5 low | 59.5 | 58.9 |
| Qwen4 35B | 37.0 | 37.4 |
| Gemma 4 26B, plain | 32.5 | 30.7 |
| Gemma 4 26B, thinking | 29.8 | 29.3 |
| Granite 4.1 8B | 19.5 | 19.0 |

- Nine settings differ by less than 2 points between two sets with no case in common, Fable by 4.7. One pair of 45 changes places: Fable and Sonnet low.
- **"Told apart" in the tables above is a forecast** for the size of the benchmark, made from a difference seen with one scenario a cell. The forecast called Fable
  and Sonnet low apart on both sets, in opposite directions, so it is too sure of close pairs. With the errors of the scenarios really asked, sets A and B
  together tell 43 of 45 pairs apart with six levels (not: Fable / Sonnet low, the two Gemma settings), and 41 with five.
- Sonnet does better at low effort than at high, on both sets: at high effort it is cut at 128,000 tokens in 12% of the replies, at low effort in 2%.

**Where the Claude settings lose their points** (`runs/d06/loss.py`, looked at last, with no rule behind it; six levels, all 30 modules):

| Setting | Lost of 100, A / B | In cut replies, A / B | In finished replies of the scenario types, A / B | In finished replies elsewhere, A / B |
|---|---:|---:|---:|---:|
| Opus 5.6 high | 2.8 / 2.9 | 39% / 0% | 1% / 2% | 59% / 98% |
| Opus 5.6 low | 4.9 / 4.5 | 0% / 0% | 2% / 7% | 98% / 93% |
| Sonnet 5.6 low | 10.8 / 9.8 | 20% / 17% | 3% / 1% | 77% / 82% |
| Fable 5.2 high | 8.6 / 13.3 | 94% / 85% | 0% / 3% | 6% / 11% |
| Sonnet 5.6 high | 14.3 / 15.8 | 76% / 76% | 0% / 0% | 24% / 25% |
| Haiku 5.5 low | 40.5 / 41.1 | 0% / 3% | 62% / 61% | 38% / 37% |

- So running out of tokens explains Fable and Sonnet at high effort, and not Opus. What Opus gets wrong is nearly all in modules that state everything: `search` and the stated dilemmas.
- The scenario types tell Haiku, which finishes and is wrong, from the five stronger settings, which finish and are right or do not finish.

**Types on set B**, one scenario a cell, listed as a check and with no rule behind it. Eleven of 13 fall by 15 or more, by 16 to 62. `delay` falls by 14.6 and
`impossible` by 13.9, just under. `play` is cut in 19% of the Claude replies and does not fit, as before. Neither `delay` nor `impossible` is reworked: `delay` passed on
set A, `impossible` on the test laid down for it with three times the cases. Both are the weakest of the 13 at telling levels apart.

## Final checks of the draft (2026-12-29)

- All 673 tests pass (`python -m pytest tests -n 14 --dist load --maxschedchunk 1`, 6 minutes), solver against checker on every type and point among them.
- The final code makes the very questions the models were asked: prompt hash and computed answer agree for 4,880 of 4,880 answers, on all 488 questions of set B
  and of the test of `impossible`.
- All 180 samples were made again. One differs from before, `impossible` at level 3, as its rework changes that case.
- The scorer of the draft gives the headlines of set B that the calibration script worked out, for all ten settings, to 0.006 of a level.
