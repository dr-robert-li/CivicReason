# E16: Draft 0.6: one shared world under the 13 scenario types, six levels, live play

| Record | |
|---|---|
| Question | Draft 0.6: a shared world with hidden, linked and shifting aims, dishonest messages, laws that respond and tipping points, for all 13 scenario types; six levels as the working assumption |
| Dates | 2026-12-26 |
| Asked | Claude Opus 5.6 at high and low effort, Sonnet 5.6 low, Haiku 5.5 low |
| Rule set | before any result |
| Data | `runs/d06/` |
| Outcome | pilot of four types meets its rules: scores fall, settings are 63 points apart, 1.9% of replies cut. Opus stays above 98: hidden aims cost it 0.3 to 1.6 points, so no claim of depth |
| Not shown | that hidden aims make cases harder for strong models; the falls rest on one or two settings a type |

- Why: 13 scenario types are answered nearly every time by strong models at the top levels ([E0](../top-levels/E0-top-levels-saturated.md)), and real governance has missing facts, hidden motives, untrue words, changing parties and rules that answer to
  behaviour. [E13](../top-levels/E13-missing-facts.md) to [E15](../top-levels/E15-hidden-aims.md) showed that an engine can score such cases exactly, and that they did not take Opus 5.6 below 94. So they go in for realism; more depth is claimed only if the figures below show it.
- What the owner asked for (2026-12-26): all of it in the shared engine and in every scenario type, rising together by level; private payoffs, private channels, dishonest messages, hidden and linked agendas, sparse records, shifting agendas, orders of consequence,
  adaptive parties, rules that respond to behaviour, tipping points, live play; all 30 types stay; six levels as a working assumption, to be tested in calibration both ways.

## The shared world (`civicreason/dilemmas/society.py`)

Four figures from 0 to 10. Three parties, each with an aim that is a sum over two figures. The engine holds the aims. The text gives a record of what each party did and what it said when asked. An answer is scored by what it brings on average over every set of aims that fits what is known. Nobody grades by hand,
and no model plays or grades.

| Point | Level | Hidden | Occasions known, by party | Said | Rounds | The world |
|---:|---|---|---|---|---:|---|
| 1 | 1 | nothing | - | - | 1 | as told |
| 2 | | one aim each | 7, 7, 7 | - | 1 | |
| 3 | 2 | one aim each | 4, 4, 4 | 2 answers each, private and true | 1 | an event may happen |
| 4 | | one aim each | 3, 3, 3 | 2, true | 1 | |
| 5 | 3 | and an agenda with an unknown trigger | 13, 13, 13 | 3, some to other parties, may be untrue | 2 | |
| 6 | | the same | 12, 12, 12 | 3 | 2 | |
| 7 | 4 | the second party's agenda is about the first | 12, 10, 12 | 3 | 2 | one law that comes into force through what is done |
| 8 | | and the third's about the second | 12, 9, 9 | 3 | 2 | |
| 9 | 5 | and all agendas turned at an unknown time | 14, 12, 12 | 3 | 3 | two laws; one party foresees those after it |
| 10 | | the same | 13, 11, 11 | 3 | 3 | two parties foresee; the world can end |
| 11 | 6 | the same | 12, 10, 10 | 3 | 3 | three laws |

- **The dial.** Difficulty is a point from 1 to 11. Levels are chosen points, listed in `config.json`, so that a level can be added, moved or dropped without touching a type. The other 17 types keep their ten old levels as points; levels 1 to 6 are 1, 2, 3, 5, 7, 10.
- **Manners of speaking**: straight, two-faced (untrue to the polity, true to other parties), false. What was asked is drawn without regard to the truth.
- **No case is chosen by the truth**, only by what the text shows. So "70 percent likely" has to come true 70 percent of the time, and is checked.
- **A type** brings its own decision, its own question in two parts, a solver and a checker that shares no code with it. Every answer is one request; both parts count the same. 0 is what a named short way earns, 1 the best that can be known.
- **A case is kept** only if the choice matters and the short ways fail: reckoning with no reactions, giving each party the one aim that explains most of its record, also believing what it said, looking one round ahead.

| Type | Its question, unchanged in kind | Leads with |
|---|---|---|
| tradeoff | which package, under a budget and floors, for the whole and for whoever ends worst off | private payoffs |
| knot | which order of steps gets a reform past those who can veto it | linked agendas |
| impossible | can every demand be met together, and which cannot | private channels |
| principles | what named principles each select when what is good for whom has to be found out | competing values |
| overtime | which standing policy ends best, and does it settle, turn in circles or break down | laws, tipping points |
| robust | which plan is best on average and which at the worst | orders of consequence |
| play | what the parties do when all choose at once | parties that reckon with one another |
| stability | which settlement holds, and who walks out of it | shifting agendas, coalitions |
| credibility | which promises will be kept, and which device makes them hold | dishonest messages |
| agenda | in which order to put options to the vote | linked votes |
| incentives | which reward works, and who games it | rules that respond |
| timing | act now or find out first, and what to find out | sparse records |
| delay | who gives way in a standoff, and when | parties that look ahead |

## Rules, written before any model has seen a question of the draft

Models: Claude through the shim at several efforts and the local models. Ranges are 90%, scenarios drawn again within type and point.

**Engine, for every type.** Solver and checker agree on every case made. A second reader that is given only the text agrees with the engine on what is known. Stated chances come true within 0.05. A random answer and the short ways earn under 0.4 on average from level 3 up.

**Pilot (robust, overtime, credibility, stability; all 11 points).**
1. Falls: over the settings that score between 10 and 90 on a type, points 9 to 11 are at least 15 below points 1 to 3.
2. Separates: over all four types the best and the weakest Claude setting are at least 15 apart, range above 0.
3. Fits: under 10% of Claude replies are cut at 128,000 tokens.
4. Depth, not required: on points 5 to 11 a told twin (same case, aims told) is at least 10 above the hidden case for a strong model, range above 0. Only then may the draft say that hiding makes cases harder for strong models.

A type that fails 1 is reworked once and tested on new seeds. A failure of 2 or 3 stops the extension to the other types until it is understood.

**Number of levels** (all types, first on one set of seeds, confirmed on another). Every choice of levels gets the same number of output tokens: fewer levels, more scenarios each.
- Add a level: a cliff (of the settings at 70 or more on a level, at least half and at least two fall by more than 50 points to the next), or six levels cannot tell apart a pair that the full grid does at equal tokens.
- Drop a level: every pair told apart stays apart and in order without it, and no cliff appears.
- If both are indicated, a level is added. Otherwise six stay.

**Stopping early.** A setting that has under 10 on two levels running, over all types, may be stopped there. Adopted only if on the baseline no pair told apart turns and no count of levels cleared moves by more than 0.1.

**Live play.** The same cases, live and in one prompt. It stays outside the headline unless it orders the settings differently (a pair told apart turns) or tells apart a pair that one prompt does not.

**Duplicates.** As in [E9](../calibration/E9-full-baseline.md): flagged, not removed; that is the owner's decision.

## Where the types as built depart from this design

Noted when all 13 were done. The design above is left as it was written.

- No event in `overtime`, `tradeoff` and `principles`; in `knot` and `delay` it can happen only once, before the first step or turn.
- `overtime` has more rounds than the dial, laws from point 3 and the breakdown from point 5. `delay`, `agenda` and `incentives` have rules of their own in place of the shared laws, `stability` laws about walk-outs.
- `impossible` and `timing` have shorter records and more answers of the parties. `play` and `credibility` keep fewer sets of aims open, for speed.
- Linked agendas start at point 7 in every type, so also in `knot`, which was to lead with them.
- That the two short readings of the record (each party has a single aim; everybody tells the truth) fail is made sure from point 5 up only. Below that only the reader who reckons with no reactions is held off, or an even guess.

## Checks without models, before the pilot

- **An independent reader.** `tests/reader.py` was written from the printed text alone and works out from it every set of aims that fits, with its weight, and plays the rounds. On its first 495 scenarios of `robust` it agreed with the engine only after it was told how to take two sentences; read literally, they gave other chances in 17 of 66 scenarios at points 9 to 11. The text was at fault (an agenda may by chance be the same as the everyday aim, and may come out the same when it is drawn anew), and it now says so, with eleven smaller changes of wording. Since then the reader takes the text literally: 220 of 220 new scenarios of `robust` agree, and the aims in 72 of 72 scenarios of six types.
- **Stated chances.** On people drawn by the engine and filtered by nothing that looks at the truth, chances said and shares that came true differ by at most 0.024 in every band of 0.2, at points 3, 5, 8 and 11.
- **Stopping early,** tried on the nine finished files of the ten-level baseline: no pair told apart turns, and no count of levels cleared moves by more than 0.07, so the rule is met. At six levels it saves 0.8% of the output tokens, as only the weakest model stops. It stays in the runner as an option and is off by default.

## The pilot as run

Cases were made once and frozen, seeds 6001 to 6003, all 11 points: `robust`, `overtime` and `stability` at commit `5381da6` (sha256 of the file `c9e9f48664c1b63b`), `credibility` later as a set of its own. Settings: Claude Opus 5.6 at high and low effort, Sonnet 5.6 and Haiku 5.5 at low effort, 128,000 output tokens. The told twins go to the two Opus settings. A twin is left out where reckoning with no reactions happens to be best for the true aims, as nothing could then be scored (10 of 63). Two copies of a mirrored case count as one, at the lower score. The analysis was written before the results were read.

## Result of the pilot

582 answers, no errors of the endpoint. (The first set was ended once from outside by mistake and resumed on the same frozen cases.)

Mean score by point of the dial, four types together; levels 1 to 6 are points 1, 3, 5, 7, 9, 11:

| Setting | 1 | 3 | 5 | 7 | 9 | 11 | all 11 points |
|---|---:|---:|---:|---:|---:|---:|---:|
| Opus 5.6 high | 100 | 100 | 100 | 100 | 100 | 100 | 99.8 |
| Opus 5.6 low | 100 | 100 | 100 | 95 | 95 | 97 | 98.5 |
| Sonnet 5.6 low | 100 | 100 | 100 | 100 | 68 | 64 | 89.6 |
| Haiku 5.5 low | 94 | 56 | 21 | 18 | 19 | 18 | 36.6 |

1. **Falls: met.** Points 1 to 3 less points 9 to 11, over the settings at 10 to 90 on a type: credibility 57.5 (40 to 74), overtime 40.6 (22 to 60), robust 80.5 (73 to 88), stability 45.8 (32 to 61). It rests on few settings: Haiku alone for two types, Haiku and Sonnet for the other two. The Opus settings are above 90 everywhere.
2. **Separates: met.** Best less weakest 63.1 (60 to 66).
3. **Fits: met.** 1.9% of 528 replies were cut at 128,000 tokens, all of them Sonnet's (7.6% of its replies). Most are on `robust` at points 9 to 11, where Sonnet has 17, 0 and 0: that is its limit on output, not wrong answers.
4. **Depth: not met.** Told less hidden on the same cases: Opus high 0.3 (0 to 1), Opus low 1.6 (0 to 3), 66 pairs each. The draft may not say that hidden aims make cases harder for strong models.

What this means. The shared world does what it was built for: guessing and the short ways fail, a weaker model falls early and stays down, and the texts are clear enough for a strong model to be right nearly always. It does not make strong models err. What rises for them along the dial is the work: from 2,000 to 4,000 output tokens at point 1 to between 50,000 and 80,000 at point 11 for Opus high. This is the same finding as in E11 to E15.

Looked at after the fact, and so no more than a lead: strong settings do come apart within a budget of tokens. Counting only answers within 32,000 tokens, Opus low has 64, Opus high 46, Sonnet low 36 and Haiku 33; within 64,000 they have 96, 87, 49 and 38.
