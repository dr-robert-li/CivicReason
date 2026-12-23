# The eight stated dilemmas (22 to 23 December 2026)

Part of the [history](README.md). [R] marks a figure recomputed from stored rows, [S] a figure as reported in the source named. The question, rule and
outcome of the calibration are in [E1](../calibration/E1-stated-dilemmas.md). This file adds how the types were found and what each round gave.

## H29. Looking for problems with room at the top (2026-12-22)

- Problem: after H24 and H28 one type in fourteen could still make a frontier model fail. The maintainer asked for about eight more, on dilemmas from the
  scale of a nation to that of the universe, in which an equal split may be worse than an unequal one.
- Done: a literature review with six research notes (`reports/Civic problems from nation to cosmos.md`). It shortlisted nine: protect, attack, repair;
  assembly by lot; linked defaults; clashing treaties; closing windows; charter under light delay; point of no return; identical colonies;
  worlds with different people. Two were in reserve: copies that cannot tell which they are, and secession with shared life support.
- Decided before any model run: assembly by lot was left out, because its likely failures are slips with fractions. The others were a pool for eight places.
- Not shown: the report says itself that none of the nine had been tried on a model.

## H30. Prototypes on one strong model (2026-12-22 to 23)

- Question: which of them make a frontier model at high effort fail, at a size that can still be solved exactly?
- Run: Claude Opus 5.6 at high effort through a local bridge, limit 128,000 tokens, with 1 to 6 cases a type and size. `runs/frontier/opus-*.jsonl`, 256 different
  cases in 13 files [R]. This model was used because it cost no budget. On the same `search` cases it was right on 3 of 6 at level 9 and 1 of 6 at
  level 10 [R], where Astra had 2 of 6 and 1 of 6 (H27), and it was taken as a fair stand-in.
- Found [R], right of asked, in the order of the rounds. Sizes are from the drawing commands of the time:

  | Candidate | First sizes | Enlarged | Redrawn, round by round | Outcome |
  |---|---|---|---|---|
  | point of no return | 6 of 6 | - | - | dropped: 42 to 59 steps cost about 3,300 tokens |
  | protect, attack, repair | 5 of 6 | 4 of 4 | 3 of 3, 3 of 3 | dropped: comfortable at every size |
  | clashing treaties | 6 of 6 | 4 of 4 | 3 of 3 | dropped: comfortable at every size |
  | charter under light delay | 6 of 6 | 4 of 4 | 1 of 1, 3 of 3, 3 of 3, 1 of 1, 4 of 4, 8 of 8, 8 of 8 | dropped: never missed in 38 cases; replaced by `claims` |
  | closing windows | 6 of 6 | 3 of 4 | 1 of 3, 2 of 3, 4 of 4 (8 by 8), 1 of 4 (10 by 10) | hard, but the project's own solver could not prove 10 by 10; changed to one shared order |
  | the same, one shared order (`launch`) | - | - | 2 of 4, 3 of 4, 1 of 4, 0 of 4 at 10, 12, 13, 15 | kept |
  | linked defaults, as cheapest rescue (`rescue`) | 6 of 6 | - | 3 of 3, 2 of 3, 3 of 4 (21), 3 of 4 (23), 0 of 4 (19, each owing 12) | kept |
  | worlds with different people (`worlds`) | 6 of 6 | 4 of 4 | 2 of 2, 1 of 3 (24), 2 of 4 (24) | kept |
  | identical colonies (`colonies`) | 6 of 6 | - | 3 of 3, 2 of 3, 0 of 4 (22, all cut), 1 of 4 (3 cut) | kept, at 20 |
  | copies (`copies`) | 6 of 6 | 4 of 4 | 2 of 3, 2 of 3, 0 of 4, 1 of 4 | kept |
  | drawing a border (`border`) | - | - | 4 of 4 (20), 4 of 4 (28), 4 of 4 (22), 1 of 4 (28, every pair tied) | added outside the shortlist |
  | orbital slots (`slots`) | - | - | 3 of 4 (9), 1 of 4 (11) | added outside the shortlist |
  | first claims (`claims`), linear form | - | - | 16 of 16 | changed: a shortcut solved it in about 1,700 tokens |
  | first claims (`claims`), with paired sites | - | - | 4 of 4, 4 of 4, 2 of 4, 2 of 4 at 8, 10, 12, 14 | kept |

  Secession with shared life support is not in the stored cases. Why it was not drawn is not recorded.
- Learned: the sizes at which published models of early 2026 failed were easy for this one. Size alone did little: 23 of 24 enlarged
  cases were right. Three properties did it, and they are those of the search item: figures close to one another, every choice tied to most others, and a
  draw thrown away if simple methods solve it. `rescue` became harder with fewer parties once each owed twelve others. Most
  misses were valid answers a little worse than the best [S: working notes of the time].
- Went wrong: random draws often fell into independent pieces with a few large figures that settled themselves. `opus-top2` was asked twice, and 48 rows hold 24
  cases. A general-purpose solver (OR-Tools) was used while exploring. The benchmark's own keys do not use it.
- Where choosing and judging mix: a type was kept because this model failed it, at up to four cases a size. The high anchor of the calibration is
  the same model. Selection of this kind makes the types look harder for it than they are, and `border` shows it: 1 of 4 as a prototype with 28
  districts, then 27 of 27 at levels 8 to 10 on the kept rows, level 10 having 28 districts again (H32) [R].
- Not shown: that these eight are the best of the pool, or that other strong models fail them (H34).

## H31. Weak models at the lowest sizes (2026-12-23)

- Question: do small versions leave a weak model something to score?
- Run: prototypes of eight types at four levels on Llama 3.3 70B and Gemma 3 27B, and at seven on gpt-oss-20b at medium effort; six cases a cell, seeds
  1 to 6. `runs/frontier/llama-low.jsonl`, `gemma-low.jsonl`, `oss-low.jsonl`.
- Found, mean of the types [R]:

  | Model | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
  |---|---:|---:|---:|---:|---:|---:|---:|
  | Llama 3.3 70B | 52 | 23 | 25 | 10 | - | - | - |
  | Gemma 3 27B | 50 | 33 | 19 | 6 | - | - | - |
  | gpt-oss-20b | 83 | 81 | 77 | 58 | 30 | 15 | 2 |

- Decided: the first ten-level rows (`bd2d6f2`). One of the eight types here was the charter, later dropped.

## H32. Rounds of calibration (2026-12-23)

- Run: anchors as in E1. Low anchors at levels 1 to 5, mid at 1 to 8, high at 7 to 10 (from the second round). Six cases a cell for low and mid, three to nine for high.
- Found, all eight types pooled [R]:

  | Round | Files in `runs/frontier/` | Seeds | Anchor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | first rows (`bd2d6f2`) | `cal-*` | 501-506 | low | 59 | 42 | 17 | 1 | 1 | | | | | |
  | | | | mid | 96 | 98 | 83 | 67 | 40 | 22 | 4 | 0 | | |
  | | | | high | | | | | | | | 79 | 58 | 54 |
  | chosen rows | `final-*` | 501-509 | low | 80 | 45 | 20 | 5 | 4 | | | | | |
  | | | | mid | 96 | 98 | 90 | 75 | 52 | 37 | 4 | 0 | | |
  | | | | high | | | | | | | 96 | 86 | 67 | 40 |
  | set-aside seeds | `hold-*` | 511-516 | low | 74 | 46 | 20 | 8 | 5 | | | | | |
  | | | | mid | 98 | 90 | 92 | 79 | 60 | 22 | 0 | 2 | | |
  | | | | high | | | | | | | 100 | 92 | 71 | 42 |
  | quoted | `fresh-*` | 511-516, 521-526 | low | 79 | 43 | 20 | 8 | 5 | | | | | |
  | | | | mid | 98 | 92 | 92 | 79 | 61 | 22 | 4 | 2 | | |
  | | | | high | | | | | | | 96 | 92 | 71 | 42 |

  By cell: 56 in band, 67 near and 5 off of 128 in the first round; 50, 83 and 3 of 136 in the quoted one.
- What changed between the rounds:
  - After the first: smaller low rows in `rescue`, `claims` and `colonies`, larger rows at level 10 in `rescue`, `claims`, `copies` and `worlds` (`be10d31`). Draws that a
    random answer solves more than 12 times in 20 are thrown away (`3bfa4eb`).
  - During the second: smaller level 10 rows of `launch` and `copies` gave 4 of 6 and 3 of 6 where the larger gave 1 of 6 each, and the larger were put back [R].
    A change to `colonies` gave 6 of 6 and was put back as noise. `border` with 26, 30 and 32 districts gave 8 of 9 and was put back [R].
  - After the set-aside seeds: level 7 was made smaller in all eight types, `rescue` 1 and 2, `copies` 1 and `colonies` 1 draw from more cases (`40e0b38`). These rows were
    run on seeds 521 to 526.
- **The set-aside seeds were used once to choose.** The script that ran them (`runs/frontier/holdout.sh`, 23 December, 14:56) says that no row is changed on the
  strength of them. Three hours later `holdout2.sh` ran the rows changed "after the first held-out runs". Level 7 moved because the mid anchor had 0 of 48 there. The
  changed rows are quoted from new seeds. The unchanged rows are quoted from the seeds on which it was decided to leave them. The specification says the
  seeds "took no part in choosing the rows", which is exact for 521 to 526 only.
- What it bought: the mid anchor went from 0 to 2 of 48 at level 7.
- Went wrong: at the lowest levels different seeds gave the same text in `rescue`, `colonies` and `copies`. The duplicate check of H15 was not
  run on these types.
- Checked: the code of v0.5.0 makes all 959 prompts of the four quoted files again with the stored hashes [R].
- Small print: the mid file drops 5 failed requests and one time-out. With the time-out counted as 0, which is the scorer's rule, level 5 is 60, not 61 [R].
- Not shown: as in E1. The high anchor rests on three cases a type and level.

## H33. Faults found in items and scoring (2026-12-23)

- `slots`: a reply left the quotes out of its list, which the prompt invited, and scored 0. The wording was changed. The earlier rows were kept, as the case is
  the same (`runs/frontier/merge.py`).
- `slots`, level 8, seed 503: a reply with a best arrangement at 122,108 tokens counts as cut (H10). The rule was left.
- Guessing: at level 1 there may be only two possible answers, so a random valid answer can be right about half the time. The tests allow 55% at level 1, 45% at
  levels 2 to 4 and 5% at levels 5 and 6. Partial credit does not exist in these types.
- A test of the random baseline failed on 2 hits in 100 draws. Over 12,000 draws the rate was 0.52% against a bound of 1% [S: working notes of the time]. The test
  now draws 1,000 (`40e0b38`).
- Keys: solver and checker agreed in a timing run of 240 cases, and a full listing of answers at levels 1 to 5 agreed for all eight types [S: working notes of the time].
  The outputs of these checks are not stored.
- Planned and not done: a second question for each type, to be kept only if it added something. No run of it is stored. The types ask one question at v0.5.0.

## H34. A check on a second strong model (2026-12-23)

- Question: do the top rows, chosen on Claude Opus 5.6, also hold for GPT-6.3 Astra?
- Run: Astra at high effort, limit 128,000. `border` and `rescue` at levels 7 to 10, seeds 501 to 503 (`val-astra.jsonl`, 24 answers), then the other six at level 10, seeds
  511 to 513 (`val2-astra.jsonl`, 16 answers). 19.13 USD.
- Found [R]: level 10 over all eight types 6 of 22 (27%): `border` 2 of 3, `rescue` 0 of 3, `claims`, `colonies`, `copies` and `slots` 1 of 3 each,
  `launch` 0 of 3, `worlds` 0 of 1. On `border` and `rescue` 6 of 6, 5 of 6 and 6 of 6 at levels 7, 8 and 9. The level 7 cases
  are of the larger rows replaced later (H32). The other 34 prompts are those of v0.5.0 [R]. `fresh-astra.jsonl` lacks one late answer (`worlds`, wrong).
- Went wrong: the budget ran out, so six types have no Astra result below level 10, and `worlds` has one.
- Where choosing and judging mix: none of these results chose a row. Seeds 501 to 503 had been used to choose rows on the other model.
- Not shown: a fall from level 7 to 10 on this model for six of the eight types. The lower limit of a 95% interval on 6 of 22 is about 13%, the upper about 48%.
- Outcome: v0.5.0 (`ad78975`, `655113b`): 3,042 scored items in 3,441 requests, and 22 types in the Dilemmas tier.
