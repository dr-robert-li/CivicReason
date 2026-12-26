# Scoring and reading the output

Part of the [CivicReason](../README.md) documentation. The full rules are in [SPEC.md](../civicreason/SPEC.md).

## Score it

```
python -m civicreason.score results/*.jsonl --out results/summary.json
```

This prints a rank table and, per model, the headline, both tiers, each module and question type by level, and
the Dilemmas score by theme. Every score has its no-answer rate and its answered-only score beside it. The
summary file holds the whole score tree: whole file, tier, module or question type, level, scenario, item.

Under that comes a table by level: one row for the whole file, one per tier, one per tier and level. It shows
how many replies ran out of tokens, how many were complete but gave no usable answer, how many output tokens
a reply used and how they divide into reasoning and answer, and what the score would be within 16,000, 32,000, 64,000 and 128,000 output tokens. The line above the
tables names the output limit sent and the reasoning setting the file was run with, and says so when they are
mixed. The limit is the model's own maximum output (128,000 where none was given): a safety stop, not a budget
the models share. Two runs of one model at different limits differ only if replies were truncated at the limit. The reasoning effort is part of what a score is the score of: there is no
official effort, and one model at two efforts is two entries. The line also names a temperature or seed that was sent and that the endpoint
does not support for the model, which means it was not applied.

How much each tier counts in the headline is not decided yet. By default every module and question type counts
the same, which gives Foundations 8/30 and Dilemmas 22/30. `--tier-weights dilemmas=0.7,foundations=0.3` sets
other weights, and the output always shows the headline under several weights.

To see what is behind a score:

```
python -m civicreason.trace results/summary.json results/my-model.jsonl --node foundations/aggregation/3
python -m civicreason.trace results/summary.json results/my-model.jsonl --node dilemmas/knot/5
python -m civicreason.trace results/summary.json results/my-model.jsonl --item aggregation/p3/101/q0
```

The first two list every request under a node of the tree with its outcome and score (`--node /` is the
whole file). The third prints one item: its prompt, the reply, the reasoning, the expected answer and the score.

```
python -m civicreason.score --baselines
```

This prints what answering without reasoning scores on every Dilemmas question type: doing nothing, answering at random,
and a short way (`greedy`). In the thirteen scenario types the short way takes every party for the one aim that explains
most of its record; it exists from point 5. In `search` and the stated dilemmas except `claims` it takes the
best-looking step until none helps. Read a model's Dilemmas scores against these. The table goes by the points of each type's dial (see
[Levels and points](#levels-and-points)), all of them and not only those that are levels; the points named in the rest of this paragraph are
of that dial. In every scenario type the tests keep each of the three under 40 on average over points 5, 9 and 11. A random
answer is not near 0 there, because credit grows with what an answer brings and some of the plans on offer are fair. On
`search`, doing nothing and the step-by-step baseline score 0 in every scenario. The eight stated dilemmas (`border` to
`worlds`) have so few possible answers at points 1 to 4 that a random one is right up to about half the time; from point 7 a
random answer and the rule of thumb score about 0.

## How a scenario with missing facts is scored

In the thirteen scenario types the text does not say what the parties want. The scorer goes through every set of aims that fits
the record and the messages, each by how likely it is, and takes what the answer brings on average. That is placed on a
scale from 0, a named short way or an even guess, to 1, the best that can be known. So 60 on a part means 60% of the
way from its zero to the best answer, and not a 60% chance of being right. The two parts of a scenario count the
same. The zero of every type is in [dilemmas.md](dilemmas.md). A row's `sub_scores` hold the score of each answer.

## Levels and points

Every module makes its scenarios at the points of a dial: point 1 is the easiest, and the last is 10 for some modules
and 11 for others. The benchmark's levels are chosen points, six for now. `points` in `civicreason/config.json` lists them
for every module: 1, 3, 5, 7, 9, 11 for the 13 scenario types and 1, 2, 3, 5, 7, 10 for the others. Level n is the
n-th point of the list. Ids name the point and not the level: `robust/p7/101/q0` is question 0 of the scenario
that `robust` makes at point 7 from seed 101.

A result file can hold any points. The scorer reads every row at the level its point has now, whatever levels the
file was run for, leaves out rows at other points and says how many there were. To score the same files by other levels:

```
python -m civicreason.score results/*.jsonl --points 1,2,3,5,7,9,11
python -m civicreason.score results/*.jsonl --points '{"robust": [1, 4, 7, 10]}'
```

The first gives every module these points as levels 1 to 7. The second changes the modules it names and leaves the others as
they are in the config. With `--points` the Core has as many levels as the longest list of a module that is not
on the Frontier list.

Files written before version 0.6 have no points. They are scored as before, with a Core of ten levels, and their
counts cannot be compared with those of newer files; the output warns when both are ranked together. If you give
`--points` for such a file, its old levels are taken as the points. For the 13 scenario types that is the old dial, which is not the new one.

## Read the output

- Levels cleared, the headline: the shares right at each level, added up over the levels. A model right on everything up to level 4, half the
  time at level 5 and never above has cleared 4.5. It is averaged over the modules (or question types) of a tier, then
  over the tiers (see above for the weights). Levels are in order but are not equal steps, so 4 is not twice 2.
- "OR MORE": some modules still score 50 or more at the highest level that was run, so where the model stops there is not known. They are listed
  under "at the top".
- "PARTIAL": not every level from 1 up was run, so the count is not comparable with a full one.
- CORE and FRONTIER: two rankings that are never blended. The Core is every module at as many levels as `core` in the config says, and is the headline. The Frontier is the few
  modules meant to go on past the Core's last level, at every level they have. Its list is provisional for now: five modules that passed the four tests of the specification on few scenarios. The two share their items up to that level.
- "CENSORED at level 5, 6" in a ranking line: at these levels more than 10% of a tier's replies were cut at the output
  limit. They count as wrong, so the score is a lower bound: with more room the model might have done better.
- "stopped early at level 4" in a ranking line: the run was made with `--stop-early` and ended after two levels running with a mean score
  under 10. The questions above are in the file as `not_sent`. They count as 0 in every score and in comparisons
  with other models, and as unanswered in the no-answer rate. In the table by level such a level has 0 replies and the mark `NOT SENT`.
- "levels cleared within output tokens": the count if a reply had to be finished within that many tokens. `n/a` means a reply was cut at a lower limit, so
  it cannot be said. Use it to see how much work a result took. It ranks nothing.
- Score, 0 to 100: the plain average over levels, then modules, then the weighted tiers. This is the scale of every other table.
- Theme scores: the Dilemmas items grouped by theme instead of by question type. They are a second view of the
  same items and are not added to the headline.
- The bracket after each score is a 95% interval. It says how much the score would move with a different draw
  of scenarios.
- "NOT SEPARABLE from next" means the difference between two neighbouring models could be chance on this set of
  items. Treat them as tied.
- `n/a` in place of an interval, and "SEPARABLE OR NOT: UNKNOWN", mean that some module and level has only one scenario. One
  scenario says nothing about the spread. Run two or more a cell to compare models.
- Outcomes per request: `answered` (a complete reply with a `FINAL:` line that parses), `no_answer` (a complete
  reply without one), `truncated` (ran out of tokens: the endpoint said so, or the reply used 95% or more of the
  output limit it was sent; it scores zero whatever it holds and stays in the count), `timeout` (no reply within the timeout), `api_error` (the
  request failed; it is sent again on the next run and is not scored). After an early stop there is also `not_sent`
  (never asked, scored 0). The scorer applies the truncation rule
  itself from what is stored with each row, so every result file is scored by the same rule, whatever cap it
  was run under. An unanswered item scores zero whatever the reason, and the benchmark does not guess the reason:
  there is no refusal detection. Where the endpoint itself gives a signal (cut for length, content filter,
  moderation error), it is kept as a label on the row and never changes a score.
- No-answer rate and answered-only score: how many items had no answer, and the score over the answered items
  alone. A large gap between the score and the answered-only score means missing answers, not wrong ones.
- Table by level, `dilemmas/8/own` and `dilemmas/8/search` (and the same under levels 9 and 10): only for result
  files of version 0.3, under which a Dilemmas scenario from level 8 asked one question of its type and the
  search item. The level's score is the mean over both; these two rows show each alone. Under this version the
  search item is the question type `search`, with its own rows in the score tree, and no file is split.
- Calibration check: `python -m civicreason.curve low=a.jsonl mid=b.jsonl high=c.jsonl` compares the score of
  each question type at each level with the target band of an anchor (a tier of model; the bands are in
  `config.json` under `calibration`). A cell is `in` its band, `near` when only its 95% interval reaches the
  band, or `off`. `--question 0` or `1` keeps one question of each scenario. The bands are targets for setting
  the level tables; the check is no part of a score. The ten bands belong to the ten levels before version 0.6. Level n of a
  newer file is held against the band of the old level that the default list of points gives it (level 6 against that of level 10). A `*` marks a
  cell of which more than 10% of the replies were cut at the output limit.
- Table by level, `completed`: the score over the replies that were neither truncated nor timed out. It stands
  beside the score and does not replace it: a model that runs out of tokens has not answered.
- Table by level, `tok p50`, `p90`, `max`: the output tokens of one reply, reasoning and answer together, as
  the endpoint counted them: the median, the 90th percentile and the largest over the row's replies.
- Table by level, `reas p50`, `ans p50`, `reas %`: the median reasoning tokens of a reply, the median answer
  tokens (output less reasoning), and the reasoning tokens as a share of the output tokens. They are taken over
  the replies for which the endpoint reported a reasoning count; the two medians come from different replies
  and need not add up to `tok p50`. `n/r` means not reported: the endpoint gave no reasoning count, and the
  scorer does not estimate one. The summary file has the same figures under `tokens` in each row of `levels`,
  with `reasoning_reported`, the number of replies that carried a count. These are tokens, not prices.
- Table by level, `<=16000`, `<=32000`, `<=64000`, `<=128000`: the score if the output cap had been that many tokens,
  worked out from the tokens each reply used. `n/a` means it cannot be known: some reply was cut at a lower cap,
  and nobody can say what it would have done with more. A file run under a lower cap gives the score within
  that cap.
- `CENSORED` after a row: more than 10% of its replies were truncated. Read its score as a lower bound.
- A `w` after an interval in the table by level: a Wilson interval, used where every item is simply right or
  wrong. It has width even when a model gets all of a level right or all of it wrong.
- At level 1 of `aggregation`, `social_choice`, `statute`, `procedure` and `evenhanded` an item scores only when
  every part of the answer is right. A blind guess scores at most 5 percent there; the tests check it.
- Calibration error: each reply also states how confident the model is. The calibration error says how far that
  confidence is from how often the model was right (0 is perfect). It is reported beside the score and is not
  part of it.
- There is no pass mark. The benchmark ranks; where to draw a line is for whoever uses it.

Samples of every module and question type at every level, with the computed answers, are in
[civicreason/samples/](../civicreason/samples/).
