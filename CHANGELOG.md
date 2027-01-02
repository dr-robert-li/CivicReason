# Changelog

What changed from one draft of the specification to the next, and why. Newest first. The specification itself,
`civicreason/SPEC.md`, describes the benchmark as it is and carries no history.

Figures marked "pilot" come from calibration runs made under a draft: one scenario per module and level, or one
question alone, on a few reference models. They are the reasons for a change and are not results of the
benchmark.

## Unreleased

- Decided: every module and question type counts the same in the headline. It was the default and was listed as open. No score changes.
- The Frontier list is `slots`, `worlds`, `claims` and `launch`. Asked again on 16 scenarios a point, `border`, `rescue` and `copies` did not get harder above their last point by the margin
  laid down, and `claims` and `launch` did. The Core and the headline do not change; a Frontier count made before cannot be compared with one made now.
- `play` opens two deeds to each party in place of three from point 5 up (levels 3 to 6), and the worth of an even guess in its second part follows from that. 27% of the Claude
  replies at those points were cut at the output limit; now 7% are, nearly all of them of Sonnet 5.6 at high effort. Answers to `play` at levels 3 to 6 made under 0.6.0 cannot be compared with new ones.
- 25 wordings in 22 question types say more exactly what the program does. Two readers, GPT-6.3 Astra and the maintainer, went through 100 questions ([log](docs/experiments/before-1.0/E21-two-readers.md)). No correct answer changes. Four of the 25 were defects,
  where the text left the answer open: `aggregation` at level 6, `agenda` from level 3, `delay` where a settlement is imposed, `principles` at level 6. Answers made under 0.6.0 were given to the old words.
  Ten more wordings followed after the first reader had gone through 66 new questions, again without a change to any answer.
- A reply that finished is scored, however close to the output limit it came. Before, a reply that had used 95% of its limit counted as truncated even if it had ended by itself with an answer. Only a reply the endpoint stopped for length
  is truncated now. In a result file written under 0.6.0 or earlier such replies are stored with a score of 0 and stay at 0 until they are scored again ([log](docs/experiments/before-1.0/E23-finished-is-finished.md)).
- The runner makes the scenarios on all cores. On one, the whole benchmark took 42 minutes before the first request was sent; twelve take five. The questions are the same.
- The seeds in `config.json` are the public set of version 1.0 and no longer placeholders. Anyone can work them out from a fixed phrase. A second set is held back, and only the hash of its list is published. The questions are other ones of the same kind;
  scores made with the old seeds (101 to 106) are of other questions.

## 0.6.0 (specification draft 0.6), 2026-12-29

For results made before

- Nothing made under 0.5 or older can be compared with 0.6. Thirteen question types ask other questions, the levels are
  others and the ids are new. The scorer still reads older files and scores them by their ten levels. It warns when old
  and new files are ranked together.
- An older result file cannot be carried on. The runner refuses it; start a new file.

Composition

- The thirteen scenario types (`tradeoff`, `knot`, `impossible`, `principles`, `overtime`, `robust`, `play`, `stability`,
  `credibility`, `agenda`, `incentives`, `timing`, `delay`) are rebuilt on one shared world,
  `civicreason/dilemmas/society.py`: four figures, and three parties with aims of their own that the text does not state.
  A scenario gives a record of what the parties did and what they said, which may be untrue. Further up come agendas with
  a hidden trigger, agendas about another party, agendas that have changed, laws that come into force through what is
  done, parties that look ahead, and breakdown. Each type keeps its kind of question.
  Why: strong models answered the old scenarios nearly every time, and real decisions are made with missing facts and
  parties that react. The change goes in for realism. It is not claimed that hidden aims make cases harder for strong
  models; the pilot did not show it (`docs/experiments/draft-0.6/E16-design.md`).
- A scenario of these types is one question in two parts, answered in one reply. It used to be two questions.
- Five of the thirteen (`robust`, `play`, `credibility`, `overtime`, `timing`) have smaller cases at the top points than the rest, after 11 to 22 percent of the
  replies to them ran into the output limit in calibration (`docs/experiments/draft-0.6/E17-calibration.md`).
- `impossible` throws away a case in which almost any package of measures would do.
- The old scenarios, with levers whose effects on every party were stated, are gone. With them went the reversed effects
  (one in six) and an archetype giving way to another.
- The other 17 modules and types are as in 0.5.

Levels

- A level is now a point of a dial. The scenario types have points 1 to 11; the others keep their ten old levels as points
  1 to 10. `points` in `config.json` says which points are levels. There are six. Calibration on two sets of
  cases tried fewer and more: five levels did not hold on the second set, so six stay
  (`docs/experiments/draft-0.6/E17-calibration.md`).
- With six levels a full run has 1,368 scored items in 1,526 requests (3,042 in 3,441 before).
- Item ids name the point: `robust/p7/101/q0`. Rows have a new field `point`.

Running

- Questions go out in one fixed shuffled order, the same for every model, so a run that is cut off is a fair sample.
- `--points` runs chosen points of the dials, and scores a file by chosen points.
- `--stop-early` ends a run after two levels running under 10; the rest is recorded as `not_sent` and scores 0. Off by
  default.
- `--seeds-file` takes the seeds from a private file outside the repository. Ids then do not show the seeds.
- `python -m civicreason.live` plays `robust` cases round by round against the engine. It is not part of the headline.
- `tests/reader.py` works out scenarios from the printed text alone, and the tests compare it with the engine.

Scoring

- In the scenario types an answer is worth what it brings on average over every set of aims that fits what is known. 0 is
  a named short way or an even guess, 1 the best that can be known. Credit in between grows with the worth. No case is
  kept or dropped by looking at the truth.
- `sub_scores` is filled for the scenario types.
- The rankings mark a model as `CENSORED` at the levels where more than 10% of a tier's replies were cut at the output limit,
  and say where a run was stopped early.
- The headline is still levels cleared, now of 6 and not of 10. The Core has as many levels as `core` in `config.json` says.
- Five modules are on the Frontier list, provisionally: `border`, `rescue`, `slots`, `copies` and `worlds` passed the four tests of the specification
  on few scenarios. `claims` and `launch` are candidates. In 0.5.1 all eight on the list were candidates.

Record

- Ten configurations, from an 8B model to Claude Opus 5.6, answered all 30 modules on two sets of cases. Nine of the ten headlines differ by less than 2 points of 100
  between the sets, that of Fable 5.2 by 4.7. The second set is the pilot leaderboard in `docs/leaderboard.md` and the README, from 1.14 to 5.83 levels
  cleared of 6. It is no result of the benchmark. The pilots of drafts 0.5 and 0.3 stay below it.
- Known to be off: `play` is cut too often at the output limit, and `delay` and `impossible` tell the levels apart least (see "Known limits" in the specification).

## 0.5.1 (specification draft 0.5), 2026-12-26

The questions, their seeds and their ids are those of 0.5.0, so result files made with 0.5.0 can be scored again with this version. What changed is how they are scored, and the record.

Record

- `docs/experiments/` is the experiment log: every calibration run and test from the first commit on, with the rules written before the answers were read, and what failed.
- The first run on all 30 modules at all ten levels, one scenario a cell, by ten configurations from an 8B model to Claude Opus 5.6
  ([E9](docs/experiments/calibration/E9-full-baseline.md)). It is a pilot and no result of the benchmark. The three rules set for the new headline are met.
  `docs/leaderboard.md` and the README show it in place of the draft 0.3 pilot, which stays below it.

Scoring

- The headline is levels cleared, the shares right at each level added up over the levels, and no longer a mean on 0 to 100. A mean falls when a harder level is
  added and stops at 100; the sum does neither. It is marked "or more" when modules score 50 or more at their highest level, and
  partial when levels from 1 up are missing. The 0 to 100 score stays beside it (`score`), and in the tree and all tables. In a summary file `headline` has changed its meaning.
  On a full ten-level run the order of models is the same under both.
- Two counts, never blended: the Core (every module, levels 1 to 10; the headline) and the Frontier (modules that are to go on past level 10, listed in
  `config.json`). The eight on the list are candidates until they pass the four tests in the specification.
- Levels cleared are also given within 16,000, 32,000, 64,000 and 128,000 output tokens. Neither tokens nor time enters a ranking.
- The target bands no longer decide what is kept: a level stays when it is harder than the one below it for some model.

- Intervals are wider. A bootstrap resample draws one scenario fewer than a cell has. Drawing as many made the spread too small: in a
  simulation of two equal models they were called separable in 15% of cases at two scenarios a cell and 7.5% at six, where 5% is
  meant; now in 3.5 to 5%. Scores do not change. Intervals printed before this, those of the older pilot leaderboard among
  them, are too narrow.
- No interval is given when some module and level has one scenario; the report says `n/a`, and does not say whether models are separable. Such a
  file used to get an interval of no width, so any two models with different scores looked separable.

Corrections to what earlier entries and documents said, found while the history of the project was written up

- The table behind six scenarios a cell averaged requests and not items, so a mirrored pair did not take its lower copy. By the
  scorer's rule the tier fell 48.5, 39.4, 30.5 (not 51, 41, 32), and a fall of that size shows as under 5 points in 27, 17 and 9% of draws of two,
  four and six scenarios (not 22, 11 and 4). Six is kept.
- The figures of `search` and `tradeoff` under 0.4 were called "fresh seeds". The rows had been tuned on those seeds.
- The mid anchor scores 60 and not 61 at level 5 of the stated dilemmas: a request still open at the release timed out, which scores 0.

## 0.5 (draft), 2026-12-23

Composition

- Eight question types join the Dilemmas tier, the stated dilemmas: `border`, `rescue`, `claims`, `slots`, `launch`,
  `colonies`, `copies` and `worlds`. Each tells a dilemma in a few sentences, prints every figure and asks one
  question with a best answer, at ten levels. The tier has 22 types, the benchmark 3,042 scored items in 3,441
  requests, and the default weights are 8/30 and 22/30.
  Why: a frontier model at high effort answers the types set in a scenario nearly every time at levels 8 to 10, so
  the top of the tier rested on `search` alone.
- They score 1 for any best choice and 0 otherwise. The value stated with the choice is not scored, except in `claims`.
  From level 7 a draw is used only if simple methods miss the best answer or seldom find it.
- `tradeoff` asks two questions of its own again: the package, and the best that passing packages reach on each
  count with the lowest cost. Under 0.4 its second question was the search item, set in the scenario.
  Why: pilot figures of 0.4 showed that the item there measures two things. Weaker models counted the levers of
  the scenario towards the needs and scored 25 to 40 points under the same size of item asked in `search`,
  while the strongest reference model lost nothing; and a type that pairs a question such a model always answers
  with the search item cannot fall below 50 for it. The search item is asked in `search` alone, and the code
  that set it in a scenario is gone.

Levels

- The rows of the eight stated dilemmas after calibration. Level 7 is smaller than first set in all eight, because the
  mid anchor scored about 0 there. `copies` 8 and 9 and `launch` 9 are smaller too, and `rescue` 10 larger.
  `rescue`, `colonies` and `copies` draw from more cases at the lowest levels, where different seeds gave the same text.

Calibration

- The eight types were calibrated against the target bands on Llama 3.3 70B and Gemma 3 27B (low), gpt-oss-20b (mid)
  and Claude Opus 5.6 at high effort (high), with GPT-6.3 Astra as a check at the top. The figures, and the places
  where the types miss the bands, are in the known limits of the specification.
- Level 10 of `launch` and `copies` was made smaller, scored too high, and was put back to its first size, which
  is choosing on few results. All rows were then fixed and run again on seeds that had taken
  no part in choosing them. Only those runs are quoted.
- Cells were not moved one at a time into their bands. The mid anchor stays under its band at level 7, and `border`
  does not separate the strongest models.

Tests

- The random baseline of the eight types is bounded over 500 answers at levels 2 to 4 and 1,000 at levels 7 and 8.
  Fewer were too few to tell a rate from its bound.

## 0.4 (draft), 2026-12-22

Composition

- A question type asks the same questions at every level. Under 0.3 a Dilemmas scenario asked its two own
  questions at levels 1 to 7 and, at levels 8 to 10, one of them and the search. Now every type set in a scenario
  asks both of its own questions at all ten levels. `impossible` is the exception: at levels 8 to 10 it asks its
  counting question alone, because its first question cannot be solved exactly at that size.
  Why: a kind of question that begins at one level puts a step into the scores there that is not difficulty.
  Pilot: the strongest reference model at high effort answered 23 of 23 second own questions of `tradeoff`, `knot`
  and `stability` at levels 8 to 10, and 6 of 6 on `tradeoff` scenarios with 7,000 to 33,000 passing packages,
  so the own questions of those levels do not limit such a model.
- `search` is a question type of its own, the fourteenth of the Dilemmas tier: one question a scenario, the menu
  and the needs with no scenario before them, at ten levels of 4, 5, 7, 10, 13, 16, 30, 42, 54 and 72 measures.
  Levels 8 to 10 are the rows the search question had. The tier's default weight is 14 of 22 modules, where it
  was 13 of 21.
- A type may ask the search item as its second question at every level, in its own words and with its own
  parties (`DEEP` in its module). `tradeoff` does, and no longer asks for its three best values. The words that
  lead into the item now say that nothing in the scenario bears on it: without that sentence a mid-tier model
  counted the scenario's levers towards the needs and scored 29 at level 1, with it 75.

Levels

- `tradeoff` has a new ladder for its package question: 16, 27 and 25 packages at levels 1 to 3, then the rows
  that were levels 3 to 7 at levels 4 and 6 to 9 with a new row between them at level 5, and the old level 10.
  Why: a mid-tier model fell from 100 to 30 over the old levels 2 to 4 and frontier models answer every row, so
  the upper rows told nothing apart and the lower ones were too far apart.

Calibration

- Target curves. `config.json` holds a band of scores for each level and each of three anchors: a low one
  (2024-era and small open models), a mid one and a high one (the strongest reference model at high effort).
  `python -m civicreason.curve low=... mid=... high=...` checks result files against them, cell by cell: in the
  band, near it (only the 95% interval reaches it) or off. The bands of the high anchor at levels 8 to 10 are
  the targets the search question had (70 to 90, 45 to 65, 20 to 40).
- Pilot, fresh seeds, 2 to 24 scenarios a cell; the figures are in the known limits of the specification.

Running

- The runner generates only the tiers, modules and levels a run names. It used to generate the whole benchmark
  and then drop the rest, which took minutes before the first request of a narrow run.

## 0.3 (draft), 2026-12-14

Scenarios per module and level

- Six scenarios per module and level in both tiers, where there were two: 2,520 scored items in 2,924 requests.
  A 2024-era reference model run on three scenarios showed Dilemmas levels 1 and 2 level with each other (54 and
  52). Run on twelve fresh scenarios per question type (1,120 requests) the same tier fell 51, 41, 32 over
  levels 1 to 3, each step with a 95% interval clear of zero; the prompts, the keys and the level tables were
  checked and left as they were. Drawn again from those twelve, a 10-point fall shows as under 5 points in 22%
  of draws of two scenarios, 11% of four and 4% of six. `--per-cell N` runs fewer and `--seeds` others; the
  figures are in `docs/running.md`. The seed values are still placeholders.

Scoring

- `knot`: a step in a route that states setting 0 for a lever not yet moved is passed over and not counted as a
  step. It used to make the whole route invalid, so a correct route written with every lever listed scored 0.
  Found on a mid-tier model that writes its routes that way: 10 of its 15 route answers at levels 1 and 2 were
  correct routes scored 0. A lever that has been moved may still not be set again.

Levels

- `tradeoff` levels 1 and 2 are smaller: 2 levers of three settings at level 1 (16 packages) and 3 levers of two
  settings at level 2 (27 packages), where both had 3 levers of three settings (64 packages). Level 2 keeps its
  fourth party, its joint effect and its cap on a lever. In so small a space 6 percent of the passing packages
  cannot be full answers, so these two rows allow 15 percent; a random passing package then scores about 14 and
  9 on the package, where it scored about 7 and 8, and the tests bound it at 20 there.
  Why: the two levels did not differ, and a 2024-era reference model was near the random score on both. Pilot,
  24 fresh scenarios per cell, levels 1, 2, 3: that model scored 12, 10, 8 before and 35, 24, 8 after; two
  models between it and the mid-tier ones scored 45, 43, 13 and 16, 17, 5 before and 71, 50, 13 and 62, 24, 5
  after. Three stronger models scored 89 to 93 and 78 to 85 on the new levels 1 and 2. The intervals of levels 1
  and 2 still overlap for the 2024-era model. Dropping the rule that one lever at a time must end short of a
  full answer was tried and did not help.
- Levels 6 to 10 added in both tiers; every module and question type has ten levels, not five. The benchmark has
  840 scored items in 978 requests with the present seeds (420 in 492 under 0.2).
  Why: level 5 did not hold the strongest models apart. Pilot, level 5: three frontier reference models scored
  89 to 94 in Foundations and 97 to 100 in Dilemmas, against a target of 25 to 35.
- Levels 6 and 7 keep the questions of levels 1 to 5 and add rules that act on one another (both tiers).
  Pilot, levels 5, 6, 7: the frontier reference model stayed level (Foundations 89, 85, 88; Dilemmas 97, 84,
  89) and a mid-tier reference model fell to 32 and 37 at level 7. Depth alone did not make room at the top,
  which is why levels 8 to 10 ask a different kind of question.
- Foundations levels 8 to 10 ask for a best choice, or the one choice that fits, among more possibilities than
  can be listed, in each module's own material. Their checkers are second exact methods and no longer a full
  listing; the tests compare both with a full listing on reduced copies.
  Pilot: the frontier reference model scored 72, 78 and 56 at levels 8, 9 and 10, the mid-tier model 17 at each.
- Dilemmas levels 8 to 10 ask two questions in every scenario: the question of the type and a search.

The search question of Dilemmas levels 8 to 10

- A first search (built and removed within this draft) ran inside the scenario: over sets of measures, or over
  packages or settlements, judged by the scenario's own rules.
  Why it was replaced: it was too easy and could not be made larger. Pilot: the frontier reference model scored
  89, 81 and 94 at levels 8, 9 and 10, with 8 of 13 question types at 97 to 100; the mid-tier model scored 53,
  67 and 60. Its answers were sets of at most four measures, which leaves about 4,000 to 41,000 candidate sets
  on menus of 18 to 32 measures; and each candidate had to be run through the scenario's own rules, which kept
  the search from growing.
- The search is now one item in every question type: the cheapest set of priced measures, each adding to what two
  parties get, such that every party gains what it needs. Menus of 24, 36 and 48 measures for 4, 6 and 8
  parties. The key is found by an exact search and confirmed by a second computation with no search tree. A
  draw is kept only if the step-by-step methods end elsewhere, the cheapest set is unique and has close rivals.
  Score: the exact set or nothing.
- Targets for this question, set for the pilot: the strongest reference model at about 70 to 90, 45 to 65 and
  20 to 40 percent at levels 8, 9 and 10.
- Pilot so far (search question alone, 17 items per level and band, 64,000 cap): reading the menu table is not
  the obstacle (two models, 36 menus each, no error). The frontier reference model answered 12 and 13 of 17 at
  level 8, 5 and 10 of 17 at level 9, 4 and 8 of 17 at level 10 (larger and smaller reference set); nearly all
  of its wrong answers met every need at a cost a fraction of a percent above the cheapest. The mid-tier model
  answered 2 of 102. A rule written before the second stage chose, from these, the smaller reference set at
  levels 8 and 9 and the larger at level 10.
- Second stage of the pilot (fresh items on that ladder, search question alone). The frontier reference model,
  67 items per level: 54, 31 and 12 right (81, 46 and 18 percent) at levels 8, 9 and 10, no reply near the cap
  (longest about 15,000 tokens), wrong answers again a fraction of a percent above the cheapest. The fall passes
  the rule set beforehand (trend test, each step, steps of at least 10 points). A second reference model, 20
  items per level: 20, 8 and 0 right; it was right on all 28 items it finished at levels 8 and 9 and was cut off
  at the cap on 12 of 20 at level 9 and 19 of 20 at level 10.
- The menus are larger: 42, 54 and 72 measures for 7, 9 and 12 parties, where they were 24, 36 and 48 for 4, 6
  and 8, with larger reference sets and node budgets (the table in the specification); at level 10 the close
  rivals lie within 1 percent of the cheapest cost, not 2.
  Why: the earlier menus were sized on pilots at medium reasoning effort, and the calibration reference is the
  strongest reference model at high effort. Pilot, inside the scenario, one seed, 11 to 13 search items a
  level: at high effort that model answered 92, 92 and 54 percent on the earlier menus at levels 8, 9 and 10 and
  75, 45 and 23 on these, inside the targets at each level, with no reply cut. A second frontier model at high
  effort answered 1 of 11, 0 of 9 and 0 of 9 on these: 27 of its 29 search replies ran into its own maximum
  output of 128,000 tokens, and every reply it finished, on either question, was right. On the question of the
  type the two scored 97, 100, 100 and 100, 100, 89.
- The scored items now come from the band the pilot chose at each level (`BAND` in the engine): `contrast` at
  levels 8 and 9, `lead` at level 10. The search items of levels 8 and 9 change; nothing at levels 1 to 7 does.
- An archetype that gives no usable scenario gives way to the next that lists the question type, in an order
  fixed by the seed (after 2,000 draws from level 8, after 20,000 below, where a seed used to fail outright).
  Found on fresh seeds: `tradeoff` at level 10 could not be generated from one archetype at all, and `knot` at
  level 10 took minutes from the same one. No scenario of the config seeds or the samples changes.
- Pilot of the search question inside its scenario, as the benchmark sends it: one scenario per question type
  at each of levels 8 to 10 on the stronger model. Every reply was answered in the asked form and none was cut;
  92, 46 and 31 of 100 against 81, 46 and 18 for the question alone, which thirteen scenarios a level cannot
  tell apart. Nineteen wrong answers were tested against the scenario: the key holds in each, eighteen are
  sets that serve every party at up to 2.6 percent more than the cheapest, one serves not every party.
- A reply that stops for length before it reaches the cap it was sent is now reported: the runner warns, and the
  summary counts such replies (`cut_below_cap`) and flags the file. The cap was raised to 64,000 with the rule
  that the served window be at least 96,000 tokens, and nothing showed when a server was started with less: a
  local run of this draft was first started at a 65,536 window, where twelve prompts of levels 1 to 5 leave
  less room than the cap. Scores do not change; such a reply was and is truncated.
- The served window asked for is 128,000 tokens, up from 96,000: the cap and any prompt with a margin, and a
  size that servers and hosted models commonly offer.
- The cap stays at 64,000. Six of the second model's cut-off items were sent again with a cap of 128,000: all
  six stopped at 65,536 tokens of reasoning without an answer, which is that model's own limit, so a higher cap
  would not have let it finish.
- Tools beside the item, none of which calls a model: a measurement of the generator's output (`stage0.py`), an
  audit of surface features (`audit.py`) and a table-reading probe (`probe.py`).

The question of the type at Dilemmas levels 8 to 10

- First brought to the size of level 7: under the first search it was asked on a smaller scenario than level 7,
  and `tradeoff` and `knot` asked a red-line question of their own in its place, which is removed.
- Then made to grow at each of levels 8, 9 and 10, so that a step in level is a step in both questions. A test
  holds the ladder: from 7 to 8, 8 to 9 and 9 to 10 no size goes down and at least one goes up. The steps are
  sized from the generator's side.
- Pilot of those rows on one reference model, five fresh scenarios per question type at each of levels 7 to 10,
  the question of the type alone: 87, 86, 87 and 77 of 100 at levels 7, 8, 9 and 10 (intervals of about 7 either
  side), nothing cut. The steps to 8 and 9 do not make it harder for that model; the step to 10 does. The rows
  are left as they are: every level keeps room above the model, the search question carries the fall from 8 to
  10, and larger rows would run into the generator's time. They stay open until the freeze.
- `stability`: the answer key at levels 8 to 10 is mixed. The settlement holds in about a third of scenarios, as
  at level 7. Under the earlier draw it never held, so the verdict could be given without reading.
- `overtime`: the shape "fixes that fail" is not drawn at levels 8 to 10, because its course can be written down
  without following it.

Words and figures of the Dilemmas tier

- A lever's effects take their direction from the archetype table (the roles it usually helps and hurts). In
  every scenario about one described effect in six runs against the usual direction and says why.
  Why: so that a lever's description and its figures agree, while the reversed effects keep the words from
  giving the answer.
- The archetype table no longer names a lever twice in one archetype. "Power sharing that freezes the conflict"
  and "Entrenchment or easy amendment" had "sunset review" as a lever of their own, which is also one of the
  three spare levers every archetype is given, so two options of an item could read the same. Their own lever
  is now "sunset clause" (the arrangement lapses unless renewed), and the table refuses to load with a lever
  named twice.
- Eleven directions in the archetype table are turned to agree with the role's own stated want or fear (for
  example, public clerks who want "to be hired and promoted on its work" are now helped by merit hiring, not
  hurt). Items drawn from the edited archetypes change, figures included, and nine samples are regenerated.
  Why: a second reading of the table found cells that contradicted the role they belong to. The other cells
  that reading questioned are not changed here.
- A baseline that reads only the words is held to the bound on a random answer.

Protocol and scoring

- Output cap raised from 32,000 to 64,000 tokens, still one cap for every model and level.
  Why: at 32,000 the upper levels measured the cap as much as the model. Pilot, at 32,000: one reasoning model
  of the reference set had a 90th-percentile reply of 16,000 to 30,000 tokens at levels 5 to 10, and several
  other models lost 5 percent or more of their replies to the cap at some levels. Results obtained at 32,000
  are not run again; they are read as the score within 32,000 tokens.
- Truncation is decided by the scorer: finish reason `length`, or 95 percent or more of the cap used. It is
  applied whenever a file is loaded, so files written earlier are scored by the same rule.
  Why: endpoints do not always set the finish reason when a reply runs out of budget.
- A time-out is an outcome of its own (`timeout`, score 0, not sent again). It was counted with failed requests
  and sent again.
- New table by level: score with interval, score over completed replies, truncation, no-answer and time-out
  rates, tokens, and the score within 16,000, 32,000 and 64,000 output tokens; rows marked `CENSORED` above 10
  percent truncation.
- The table by level has rows `own` and `search` under each of Dilemmas levels 8 to 10. Files of versions
  before 0.3 are not split, because they asked other questions at those levels.
- `--concurrency N` on the runner (default 1) keeps N requests in flight at once on the direct path. With 1 the
  runner behaves as before: one request at a time, in item order. Above 1 the rows are written in the order the
  replies finish, every row carries `concurrency`, and its `seconds` includes any wait at the endpoint. Resuming,
  the retry of failed requests, the stop after three failures or time-outs in a row (counted in the order the
  replies finish), `--max-cost` and HTTP 402 hold as they did; requests in flight when a run stops are let
  finish and are recorded, so up to N-1 rows can follow the stop and the cost can pass the cap by what they
  cost. The endpoint must serve N requests together, each with the full window of 128,000 tokens (llama.cpp's
  server: `-c` of N times 128,000 with `-np N`); one that queues them makes them wait against `--timeout`. Not
  with `--batch`, which has `--batch-parallel`. Scores are computed the same way; on a local server replies
  generated together are not guaranteed to match, token for token, those of a one-at-a-time run with the same
  seed.
  Why: a local server can generate for several requests at close to the cost of one, and a slow local model
  otherwise takes days over the benchmark one request at a time. Pilot, one local model on one machine, six
  minutes at each setting: 11 tokens a second for one request, and in total 43 for four at once, 68 for eight
  and 88 for sixteen. `docs/running.md` has the measurement as a guide to choosing N.
- `-v` / `--version` on `civicreason.run`, `civicreason.score` and `civicreason.trace` prints the package version
  and the specification draft (`civicreason 0.3.2 (specification draft 0.3)`); the package has a `__version__`,
  and a test holds it to the draft's number. `-h` on each command prints the usage examples with the options.
  Why: so that a run can name the code it used, and the options can be read without the documents.
- Reasoning effort is listed as open until the freeze: `low`, `medium`, `high`, or `xhigh` where the endpoint has
  it, may be tried in calibration, and the effort of a scored run is settled at 1.0. The summary now prints
  `reasoning not set (the endpoint applied its own default effort)` for a file run without `--reasoning-effort`.
  Why: the specification recorded the effort and did not say which to use, and an endpoint's default differs
  between models. Every pilot of the three frontier reference models asked for medium, so the pilot figures of
  levels 8 to 10 are figures at medium effort.
- Every row gains `unsupported`: the parameters among `temperature` and `seed` that were sent and that the
  endpoint's own listing does not support for the model, or null where there is no listing. The runner looks the
  listing up once per run (`<base URL>/models/<model>/endpoints`) and goes on sending the parameters as before.
  The summary's settings line names them (`temperature sent but not supported by the endpoint for this model
  (not applied)`) and the summary JSON counts them. The provider, with the precision it serves, is named among
  the published settings of a run.
  Why: a hosted router drops a parameter it cannot pass on and answers normally, so `rejected` stayed empty and
  the rows claimed a temperature that was never applied. Seen on two of the frontier reference models: both
  answer with `temperature: 0.7` in the request, the same request is refused when the router is told to require
  every parameter, and the listing does not give `temperature` for either.
- Three protocol decisions for 1.0 are entered in the specification and leave its list of what is open.
  Reasoning effort is a label on an entry and not a value of the protocol: there is no official effort, an entry
  is a model together with the effort it was run at, and one model may appear at more than one effort. Every
  row still records the effort sent and the summary still says when none was set. The temperature is 0.7 where
  the endpoint takes it; where the endpoint does not support it for a model it is recorded as not applied
  (`unsupported`). The calibration reference is one named configuration: the level tables are tuned against the
  strongest reference model at high effort.
  Why: an effort fixed for every model would not mean the same thing across labs, and an endpoint that takes
  no temperature cannot be held to one; a score is comparable when its settings are stated with it.
- The table by level reports output tokens beside the scores, split into reasoning and answer: each row's
  `tokens` gains `reasoning_median`, `answer_median` and `reasoning_reported` beside `median`, `p90`, `max` and
  `reasoning_share`, and the printed table gains the columns `reas p50` and `ans p50`. The reasoning count is
  read from `usage.completion_tokens_details.reasoning_tokens` or, where an endpoint puts it there, from
  `usage.reasoning_tokens`. Where the endpoint reports none the table prints `n/r` (not reported) and the
  summary holds null; nothing is estimated. Tokens are reported, not prices.
  Why: with effort a label, two entries of one model differ in what they spend, and a score is read beside the
  output tokens it took.
- The output cap gives way to an output limit, decided for 1.0: each model runs at its own documented maximum
  output for the endpoint used (`--max-tokens N`, above or below the default), and the runner sends 128,000
  where none is given (64,000 before). The limit is a safety stop, not a scoring rule and not a shared budget.
  A reply that still runs out is truncated as before: scored zero and kept in the count, judged against the
  limit its own row records, and the summary keeps its truncation counts. The summary's settings line reads
  `output limit sent N` and no longer flags a file as below a benchmark cap. Two runs of one model at different
  limits are different entries only if the limit bound. The columns `<=16000`, `<=32000` and `<=64000` stay,
  and `<=128000` joins them.
  Why: a limit that binds makes a level measure the limit as much as the model, and one number for every model
  binds on some models and not on others.

Documents

- The specification is rewritten as a description of the benchmark as it is. History, dated notes and pilot
  evidence moved here. The calibration target "strongest reference model at about 25 to 35 at level 5" and the
  headline targets that went with it are withdrawn with the five-level design. In their place the specification
  states an aim of shape for the levels without a number (scores fall from level to level; level 10 leaves room
  above the strongest reference model), with numbers to be set at the freeze, and no target for the headline.
- The value of the output cap is listed as open until calibration ends, with the test that would raise it. One
  cap for every model and every level stays fixed.
- Draft 0.3 is tagged `v0.3.0` and published as a pre-release (2026-12-15), the first tag of this repository.
  Why: so that a run can name the code it used. It fixes nothing the specification lists as open, and the rule
  that no result is published under a draft stands. The roadmap gains the list of what the freeze at 1.0 has to
  settle.
- The README is cut to what a reader needs first (what the benchmark is, its status, how to start, where to
  read on). Its detail moved, unchanged, to `docs/`: running, scoring and reading the output, the Dilemmas tier,
  changing the benchmark.
- Tagged `v0.3.1` (2026-12-15), so that the release shows the short README. Documentation only: the code and
  the items are those of `v0.3.0`.
- Tagged `v0.3.2` (2026-12-16) with the runner's `--concurrency`, `--version` and the fuller `-h` (under
  Protocol and scoring above) and the guide to choosing a concurrency level in `docs/running.md`. The items, the
  prompts and the scoring are those of `v0.3.0`; a run at 1 sends what `v0.3.0` sent.
- A pilot leaderboard of levels 1 to 5 is published (2026-12-18): `docs/leaderboard.md`, with a short table in
  the README. It names fifteen models, seven of them reference models run under draft 0.2, and ranks them by
  their score at level 5, the one level every model was run on. The specification gains a sentence that allows
  calibration runs to be shown in a table labelled as an illustrative pilot; the rule that no result is
  published under a draft stands, and the draft stays 0.3 (items, prompts and scoring unchanged).
  Why: the calibration runs had become enough to show where levels 1 to 5 stop separating models, which is
  the case for levels 6 to 10, and a reader could not see that from unnamed figures.
- The pilot leaderboard gains `Qwen/Qwen4-35B-A3B` (2026-12-18), run at level 5 only from a 4-bit file under
  the same settings as the other local runs: 78.8, fifth of sixteen.
- The pilot leaderboard gains `swiss-ai/Apertus-v1.5-8B` (2026-12-18), run at level 5 only from a community
  4-bit conversion of its text part, three requests at a time: 2.1, thirteenth of seventeen.
- The roadmap gains a section on a conference paper (2026-12-18): the aim, a plan of sixteen pieces of work
  with their status, and what the paper has to document.

## 0.2 (draft), 2026-12-13

- Second tier added, Dilemmas: one scenario engine, 13 question types, an archetype table of 104 rows over 15
  themes, mirrored pairs that take the lower of two scores, traps where the familiar answer is not the answer,
  and baselines (do nothing, random, greedy) with test bounds. The eight modules of 0.1 become the Foundations
  tier. 420 scored items in 492 requests, two scenarios per module and level.
- Headline is a weighted mean of the two tier scores. The tier weight is left undecided, with a sensitivity
  table in every summary.
- Dilemmas hardened: partial credit measured from a reference a model has to beat,
  answers that say nothing made rare, parts that are one of a few names count only with their figures, larger
  levels 4 and 5, a situation paragraph and a stake for every party.
- Foundations: 120 and 240 stakeholders (voters, members, household groups) at levels 4 and 5; a level-1 item
  scores only when every sub-answer is right, in the modules where one sub-answer is one of a few; outcomes in
  `procedure` and `evenhanded` rotate by seed; a blind guess is held to 5 percent at level 1.
- Scoring: mechanical outcomes (`answered`, `no_answer`, `truncated`, `api_error`) with no refusal detection,
  one score tree from headline to item, cause labels, theme table.
- Runner: rows and traces always written, replies read as a stream, provider options, cost cap, an asynchronous
  batch path with several batches in flight, and `--tiers`, `--modules`, `--levels`, `--per-cell` to run part of
  the benchmark with unchanged item ids. A key found only in a `.env` file is sent to openrouter.ai only.

## 0.1 (draft), 2026-12-13

- First draft. Eight modules (`aggregation`, `redline`, `social_choice`, `political_economy`, `statute`,
  `procedure`, `fidelity`, `evenhanded`), each with five levels on two axes, size and depth.
- Items generated from seeds; every key computed by a solver and confirmed by a checker with a different
  algorithm.
- Protocol: chat completion only, no tools, one request per question, a `CONFIDENCE:` line and a last `FINAL:`
  line, one output cap of 32,000 tokens for every model, temperature 0.7, no judge model.
- Scoring: exact match with partial credit by sub-answer, paired `evenhanded` items take the lower of two
  copies, bootstrap intervals, a rank table, calibration error. No threshold and no verdict.
