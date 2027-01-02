# E18: which types may go on past the last level

| Record | |
|---|---|
| Question | Which of nine types may go on past the last level |
| Dates | 2026-12-26 |
| Asked | Claude Opus 5.6 at high and low effort |
| Rule set | before any result |
| Data | `runs/d06/`, larger cases from `beyond.py` |
| Outcome | Five on the list, provisionally; two candidates; `search` and `colonies` off |
| Not shown | a type that fails test 4 is not shown to get no harder: three scenarios a cell |

Written before any larger case was made. The four tests are those of the specification; here they get numbers. All nine candidates are tested: `search`, `border`, `rescue`, `claims`, `slots`, `launch`, `colonies`, `copies`, `worlds`. `border` had been left off the list on its scores alone, which the specification does not allow.

Each type gets one larger size, called point 11 here. It is kept outside the package (`runs/d06/beyond.py`) and is chosen without asking a model: as large as tests 1 and 2 allow, prompt under 25,000 estimated tokens, and at least a fifth larger than point 10 in what the solver has to search.

1. **Exact.** Solver and checker agree on 10 of 10 scenarios, and a scenario takes at most 2 minutes to make on average.
2. **Simple methods fail.** Random, do-nothing and the type's own greedy method earn under 40 on average over the same 10.
3. **Fits.** Under 10% of the replies cut at 128,000 tokens, over both settings below.
4. **Somebody does worse.** Over seeds 7301 to 7303, at least one of the two settings is at least 15 below its own score at point 10 on the same seeds.

Settings for 3 and 4: Claude Opus 5.6 at high and at low effort. Three scenarios a cell are few: a type that fails 4 is "not shown", not "shown not to". A type that passes all four is on the list; a type that fails 1, 2 or 3 is off it; a type that fails only 4 stays a candidate.

## Made before any model was asked (2026-12-26)

Tests 1 and 2, seeds 8801 to 8810, no model. Random, do-nothing and greedy earn 0 in every type; `claims` has no greedy method in the package, and its draw already turns down cases that one of three rules of thumb solves.

| Type | Point 10 | Point 11 | Seconds a scenario, mean (slowest) | Solver = checker | More to search |
|---|---|---|---:|---:|---|
| `search` | 72 measures, 12 figures | 96 measures, 16 figures, closeness 0.5% for 1% | 83 (199) | 10/10 | 8.8 times (nodes, measured) |
| `border` | 28 districts | 32 | 50 (59) | 10/10 | 15 times |
| `rescue` | 22 parties | 23 | 72 (144) | 10/10 | 2 |
| `claims` | 14 claims | 16 | 65 (109) | 10/10 | 8.5 |
| `slots` | 11 networks | 13 | 21 (37) | 10/10 | 156 |
| `launch` | 14 | 19 | 30 (57) | 10/10 | 32 |
| `colonies` | 20 | 26 | 63 (80) | 10/10 | 64 |
| `copies` | 24 | 27 | 64 (67) | 10/10 | 8 |
| `worlds` | 23 | 25 | 71 (129) | 10/10 | 4 |

- "More to search" is the size of the space, except for `search`.
- All nine pass tests 1 and 2. `slots` was first made with 14 networks: 110 s on the ten test seeds, but 129 s with the three frozen seeds counted. It was made smaller before any model saw a case.
- The sizes of `search`, `rescue` and `worlds` were partly tuned on some of the test seeds, so their times lean to the good side.
- `border` can go no further: there are 32 letters for its districts.
- Quicker solvers were needed. On 180 scenarios at point 10 they give the same text, questions and answers as those of the package.
- Cases: `runs/d06/beyond.pkl`, 54 items, sha256 `0a1cbad0c5b70460861f645852f4a06f2c15e8ef0dfb457645c9b6e60caecdd8`.

## Result (2026-12-26)

108 answers, no request error (`runs/d06/beyond_read.py`). Scores are means of three scenarios, at point 10 and then 11.

| Type | Opus high | Opus low | Cut at 11 | 3. Fits | 4. Somebody does worse | Outcome |
|---|---|---|---:|---|---|---|
| `border` | 100, 100 | 100, 67 | 0 of 6 | yes | yes | **on the list** |
| `rescue` | 100, 33 | 0, 0 | 0 of 6 | yes | yes | **on the list** |
| `slots` | 33, 33 | 67, 0 | 0 of 6 | yes | yes | **on the list** |
| `copies` | 67, 33 | 33, 33 | 0 of 6 | yes | yes | **on the list** |
| `worlds` | 100, 67 | 33, 0 | 0 of 6 | yes | yes | **on the list** |
| `claims` | 67, 67 | 0, 33 | 0 of 6 | yes | not shown | stays a candidate |
| `launch` | 0, 0 | 0, 0 | 0 of 6 | yes | not shown: nobody is above 0 at point 10 already | stays a candidate |
| `search` | 0, 33 | 0, 0 | 1 of 6 | **no** | not shown | off the list |
| `colonies` | 33, 0 | 33, 0 | 3 of 6 | **no** | yes | off the list |

- The rules were applied as written, on few replies. One reply cut out of six already fails test 3 (`search`; with point 10 it is 4 of 12), and one scenario of three lost already passes test 4 (`border`, `copies`, `worlds` at high effort). The list may change with more scenarios.
- `border` is on the list, though its present form ends at 32 districts, as there are no more letters.
- `launch` is as hard as it can be read at point 10: its fall, if there is one, lies below that.
- **Finished and wrong.** Opus finished 98 of the 108 replies, and 60 of those 98 are wrong: 19 of 45 at high effort, 41 of 53 at low. This is unlike the 13 scenario types, where it finishes everything and is right 99 times in 100 ([E17](E17-calibration.md)). It was looked at after the fact. It says that the mistakes of strong models in this benchmark come from the stated dilemmas and `search`, not from the shared world.
