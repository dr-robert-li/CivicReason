# E20: the Frontier list on more scenarios

| Record | |
|---|---|
| Question | Does the Frontier list hold on 16 scenarios a cell? |
| Dates | 2026-12-30 |
| Asked | Claude Opus 5.6 at high and low effort |
| Rule set | before any result |
| Data | `runs/e20/` |
| Outcome | In part: `slots` and `worlds` stay, `claims` and `launch` come on, `border`, `rescue` and `copies` go back to candidates |
| Not shown | that other models do worse too, or that a type which fails rule 4 gets no harder |

Written on 2026-12-30 before any case was made or any model asked.

## Why again

[E18](../draft-0.6/E18-frontier-entry.md) put five types on the list on three scenarios a cell. One scenario of three lost by one setting was enough to pass its test 4. If a type were no harder at all at the larger size,
a setting that is right half of the time would still seem to fall by 15 or more in about a third of draws. So passing said little, and the list was called provisional.

## What is run

- The five on the list, `border`, `rescue`, `slots`, `copies`, `worlds`, and the two candidates, `claims` and `launch`. `search` and `colonies` failed test 3 and are not asked again.
- Points 10 and 11 as made for E18 (`runs/d06/beyond.py`, unchanged), new seeds 7501 to 7516: 16 scenarios a cell.
- Claude Opus 5.6 at high and at low effort, as in E18, 128,000 output tokens. The local models are not asked: at point 10 all four have 0 on all seven types (set B), and a setting at 0 cannot do worse.
- `launch` is asked at point 10 first. Both settings had 0 there. If the mean of both is again under 15, it cannot fall by 15, point 11 is not asked, and it stays a candidate.

## Rules

1. **Exact.** Solver and checker agree on every scenario.
2. **Simple methods fail.** Random, do-nothing and the greedy method of the type earn under 40 on average.
3. **Fits.** Under 10% of the replies at point 11 cut, over both settings.
4. **Somebody does worse.** The mean of both settings, 32 replies a point, is at least 15 lower at point 11 than at point 10. Both settings count together, not the better looking of the two. With no true fall this is passed in at most 13% of
   draws; with a true fall of 30 it is passed in more than 90%.

All four met: the type is on the list, and the word provisional goes for it. Only 4 not met: it is a candidate, also when it is on the list now. 1, 2 or 3 not met: it is off. The three scenarios of E18 are not added in.

## Made before any model was asked (2026-12-30)

224 scenarios (`runs/e20/make.py`), `runs/e20/cases.pkl`, sha256 `8038493224483928a999582a4a80bad151f3fbc60bfb5ad65ab2a96388460eb9`. Solver and checker agree on all. Random answers and the greedy method earn 0 on every type (`claims` has no greedy method).
A scenario at point 11 takes 34 to 105 seconds to make on average, the slowest 198. Tests 1 and 2 are met by all seven.

## Result (2026-12-30)

448 replies, no request errors. `launch` had a mean of 22 at point 10, so point 11 was asked. Mean score of Opus, 16 scenarios a cell; "both" is 32 replies a point.

| Type | High, 10 to 11 | Low, 10 to 11 | Both, 10 to 11 | Falls by | Cut at 11 | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `claims` | 56 to 19 | 25 to 12 | 41 to 16 | 25 | 0 of 32 | on the list (was a candidate) |
| `slots` | 38 to 0 | 12 to 6 | 25 to 3 | 22 | 1 of 32 | stays on the list |
| `worlds` | 88 to 62 | 31 to 19 | 59 to 41 | 19 | 0 of 32 | stays on the list |
| `launch` | 25 to 6 | 19 to 0 | 22 to 3 | 19 | 0 of 32 | on the list (was a candidate) |
| `border` | 100 to 94 | 94 to 75 | 97 to 84 | 12 | 0 of 32 | candidate (was on the list) |
| `rescue` | 38 to 25 | 19 to 12 | 28 to 19 | 9 | 0 of 32 | candidate (was on the list) |
| `copies` | 31 to 38 | 0 to 25 | 16 to 31 | -16 | 0 of 32 | candidate (was on the list) |

Rules 1 to 3 are met by all seven; rule 4 decides. The list is now `slots`, `worlds`, `claims`, `launch`, and the word provisional goes.

What this does and does not say:

- Three of the five types that passed on three scenarios did not pass on sixteen. The doubt that led to this test was right.
- Failing rule 4 is not proof that a type gets no harder. A true fall of 10 to 15 would usually fail it, and `border` and `rescue` may have one. `copies` gave no sign of one.
- Rule 4 lets a type with no true fall through in up to 13% of draws, so one wrong entry among the seven is possible. The falls of `worlds` and `launch` are nearest the line.
- One model at two efforts was asked, and both efforts had the same scenarios. That another model does worse too is not shown.
- `slots` and `launch` are at 3 at point 11. There is no room left for a point 12 to be harder for Opus.
