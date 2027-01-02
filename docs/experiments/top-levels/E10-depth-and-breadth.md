# E10: Do levels 8 to 10 get deeper, or only larger?

| Record | |
|---|---|
| Question | do levels 8 to 10 get deeper, or only larger? |
| Dates | 2026-12-25 |
| Asked | nobody; replies of E9 read again |
| Rule set | afterwards |
| Data | `runs/base/` |
| Outcome | mostly larger; depth to be added and tested |
| Not shown | that depth is harder |

- Question: the levels were meant to grow in breadth and in depth. Do they, above level 7?
- Read: the level tables in the specification and in the code, and the baseline ([E9](../calibration/E9-full-baseline.md)), six Claude settings, one scenario a cell. The question was asked after the
  baseline had been read, so this describes it and tests nothing.

## Found in the design

- The 13 question types set in a scenario: new rules come in at levels 6 and 7. Levels 8 to 10 ask the same questions on larger scenarios; the specification says so. In some types more of the parts depend on
  one another (`robust`, `stability`). The test of the ladder only asks that no size falls and one rises.
- The eight stated dilemmas and `search`: the rules are the same at every level from 1 to 10. Only sizes and the number of links change. `colonies` has two rounds of exchange from level 3 to level 10.
- Foundations: level 8 asks a question of a new kind, a best choice among many. From 8 to 10 only the number of possibilities grows.
- So levels 8 to 10 do not meet the aim of growing in depth. The request of 22 December, for the types that became the eight stated dilemmas, named depth and breadth both.

## Found in the answers

| Opus 5.6 high, levels 6 to 10 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|
| 13 scenario types, right % | 100 | 100 | 100 | 100 | 99 |
| the same, median tokens (thousands) | 3.5 | 5.0 | 6.4 | 7.0 | 6.3 |
| 9 stated types, right % | 100 | 100 | 78 | 78 | 44 |
| the same, median tokens (thousands) | 3.1 | 7.9 | 33.7 | 35.2 | 42.1 |

- Larger scenarios do not trouble strong models in the 13 types. In the nine stated types they do, and the replies get about five times as long from level 7 to level 10.
- Fable 5.2 high on the nine types: cut off at 128,000 tokens on 33, 78 and 67 percent at levels 8, 9 and 10. Sonnet and Opus mostly finish and are wrong.
- Not shown: that depth is harder. Levels 6 and 7 of the 13 types added rules, and strong models still have 100. In mid-December it was noted that more depth made middling models fail and left strong ones where they were
  ([H5 and H6](../history/02-upper-levels-and-search.md)).

## A rule that stops replies which repeat themselves: dropped

- Replayed on the saved replies with visible text of 15,000 characters or more: 2,059 finished and 385 cut (some appear in two files). The measure is how far the last 15,000 characters compress.
- At a ratio of 15 it would have stopped 9 replies that went on to finish, 2 of them with credit, and caught 190 of the 385. At 50 it would still have stopped 3 that finished, one with
  part credit. A reply can leave a loop, so such a rule can change a score. It will not be used to stop or to score a reply.
