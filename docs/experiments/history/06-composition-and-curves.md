# Easier low levels, composition and target curves (21 to 23 December 2026)

Part of the [history](README.md). [R] marks a figure recomputed from stored rows, [S] a figure as reported in the source named.

## H23. Making `tradeoff` levels 1 and 2 easier (2026-12-21)

- Problem: Llama 3.3 70B scored about the same at levels 1, 2 and 3 of `tradeoff`, near what a random passing package scores (H19).
- Run: candidate rows for level 1 (named here by their number of packages) and for level 2, 24 scenarios each, seeds 201 to 224, on six models.
  `runs/easier/`, code copy `runs/src-easier`, 1.88 USD in all.
- Found, level 1, Llama 3.3 70B [R, scorer's rule, failed requests left out]:

  | Row | 64 (old) | 64, step-by-step filter off | 27 | 25 | 16 | 16, tighter (adopted) | 9 |
  |---|---:|---:|---:|---:|---:|---:|---:|
  | Score | 12 | 16 | 18 | 27 | 36 | 38 | 74 |

  The 16-package row on seeds 225 to 248 gave 32.
- Found, old rows against new, levels 1, 2, 3 [R; level 3 was not changed]:

  | Model | Old 1, 2 | New 1, 2 | Level 3 |
  |---|---|---|---:|
  | Llama 3.3 70B | 12, 10 | 38, 24 | 8 |
  | Gemma 3 27B | 16, 17 | 62, 24 | 5 |
  | gpt-oss-20b, low effort | 45, 43 | 71, 50 | 13 |
  | gpt-oss-20b, medium effort | not run | 93, 85 | not run |
  | GPT-4.1 mini | not run | 95, 84 | not run |
  | DeepSeek chat v3 (0324) | not run | 89, 78 | not run |

  The changelog gives 35 for Llama at level 1 and 93 and 78 for GPT-4.1 mini, because the script of the time counted failed requests as 0.
- Decided by the maintainer: 16 packages at level 1 and 27 at level 2. The row of 9 was turned down as too steep a change. Adopted in `91d8e70`.
- Went wrong: the runner generated the whole benchmark before dropping what a narrow run did not ask for. Fixed in draft 0.4.
- **Chosen and judged on the same data.** The adopted row was picked on seeds 201 to 224 and is quoted from them. The changelog calls them fresh, which
  is true of earlier runs only. The second batch (225 to 248) tested the looser 16-package row, not the adopted one. It fell from 36 to 32.
- Not shown: the 95% intervals of levels 1 and 2 are 25 to 50 and 15 to 34 for Llama, so its step is not established.

## H24. A slice of the benchmark with fixed composition (2026-12-22)

- Problem: under draft 0.3 a type asked its two own questions up to level 7, then one of them and the search. A new kind of
  question at level 8 puts a step into the scores that is not difficulty.
- Run: `tradeoff`, `knot` and `stability` with both own questions at all ten levels (seeds 401 to 406), and the search alone as a ladder of eight
  levels (seeds 401 to 412). `runs/slice/`, code copy `runs/src-slice`. The three cheaper models took 3.07 USD.
- Found, mean of the three types, 18 scenarios a level [R]:

  | Own questions | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | gpt-oss-20b, medium | 70 | 68 | 54 | 32 | 34 | 22 | 17 | 9 | 6 | 9 |
  | Gemma 3 27B | 45 | 26 | 10 | 4 | 1 | 2 | 4 | 0 | 2 | 0 |
  | Llama 3.3 70B | 41 | 21 | 1 | 6 | 4 | 1 | 1 | 3 | 2 | 0 |

- Found, search alone, 12 items a level [R]:

  | Search | 1 | 2 | 3 | 4 | 5 | 6 to 8 |
  |---|---:|---:|---:|---:|---:|---:|
  | gpt-oss-20b, medium | 83 | 92 | 58 | 33 | 17 | 0 |
  | Gemma 3 27B | 58 | 25 | 0 | 0 | 0 | 0 |
  | Llama 3.3 70B | 17 | 8 | 0 | 0 | 0 | 0 |

- Found, the strongest model: GPT-6.3 Astra at high effort answered 23 of 23 second own questions at levels 8 to 10 on 1,302 to 7,370 tokens, and
  6 of 6 on level 10 `tradeoff` scenarios with a much larger space (7,000 to 33,000 passing packages [S: CHANGELOG 0.4]) [R for the scores].
- Went wrong: the planned Astra run (levels 7 to 10, four scenarios) did not fit the budget, and two small probes took its place.
- Read as: larger scenarios add things to keep track of. They do not add choices that have to be settled together, because no type has more than eight
  levers. Weak models lose track and strong ones do not. This diagnosis was written after the results. It is the reason for the stated
  dilemmas (H29) and for [E4](../top-levels/E4-many-yes-no-levers.md).
- Decided by the maintainer: the same questions at every level, and the search as a type of its own.

## H25. A correct `knot` route scored 0 (2026-12-22)

- Found while reading H24: gpt-oss-20b lists every lever in a route, with setting 0 for those it leaves alone. The scorer took such a step as invalid.
- Checked: 15 route answers at levels 1 and 2. Scored again with the present scorer, 10 of the 13 that had 0 are right [R; all 15 keys unchanged].
- Fixed: a step that sets an unmoved lever to 0 is passed over (`69a85b1`).
- What it touches: the H24 table keeps the scores of the time. With the fix gpt-oss-20b has 84 and 79 at levels 1 and 2, not 70 and 68, and nothing
  else changes at levels 1 to 7 for the three cheaper models [R]. The pilot leaderboard was not scored again. Whether its rows are affected is not recorded.

## H26. Target curves and anchors (2026-12-22)

- Problem: "scores fall from level to level" cannot be tested. A target needs numbers and named models.
- Decided by the maintainer: a band of scores for each level and three tiers of model, stored in `civicreason/config.json` and
  checked by `python -m civicreason.curve` (`c9f162e`):

  | Anchor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---|---|---|---|---|---|---|---|---|---|
  | low | 60-80 | 35-55 | 20-40 | 0-20 | 0-10 | 0-10 | 0-10 | 0-10 | 0-10 | 0-10 |
  | mid | 90-100 | 90-100 | 70-90 | 50-70 | 40-60 | 20-40 | 10-30 | 0-20 | 0-15 | 0-10 |
  | high | 95-100 | 95-100 | 95-100 | 95-100 | 95-100 | 95-100 | 85-95 | 70-90 | 45-65 | 20-40 |

- Anchors: Llama 3.3 70B and Gemma 3 27B pooled (low), gpt-oss-20b at medium effort (mid), GPT-6.3 Astra at high effort (high).
- Set in advance? The high bands at levels 8 to 10 are the search targets of 14 December (H7). The other bands were accepted after H24 had shown how
  these same models score, and before the runs of H27.
- Not shown: the bands are a design wish, not a finding. One model stands for the middle, so a quirk of that model looks like a fault of the
  benchmark. [E2](../calibration/E2-fall-at-level-7.md) tests such a case.

## H27. Draft 0.4: the first calibration to the curves (2026-12-22)

- Run: `search` at ten levels, and `tradeoff` with the search item as its second question. Low anchors 12 scenarios each, seeds 501 to 512; mid 8 to
  12, seeds from 501; high 2 to 6, seeds from 501. `runs/curve/`, final selection `runs/curve/final/`.
- What changed on the way:
  - `search`: levels 2 and 3 were eased to 5 and 7 measures. Level 6 was eased to 16, after which the mid anchor scored 17. Level 7 was tried with 24
    measures (mid 0 of 12, high 6 of 6) and put back to 30 (mid 0 of 12, high 5 of 6). The final ladder has 4, 5, 7, 10, 13, 16, 30, 42, 54
    and 72 measures.
  - `tradeoff`: levels 2 and 3 were in the wrong order for the low anchors and were swapped.
  - Lead-in: the mid anchor added the levers of the scenario to the needs of the search. A sentence that nothing in the scenario bears on it
    was added. Its level 1 went from 2 of 7 requests (29%) to 6 of 8 items (75%) [R]. By item the first is 17, not 29.
- Found, `search` [R]: 23 cells, 14 in band, 9 near, 0 off.

  | Anchor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | low (23 to 24) | 75 | 33 | 21 | 0 | 4 | - | - | - | - | - |
  | mid (11 to 12) | 100 | 92 | 100 | 67 | 36 | 17 | 0 | 0 | - | - |
  | high (3 to 6) | 100 | 100 | 100 | 100 | 100 | 100 | 83 | 100 | 33 | 17 |

- Found, `tradeoff`, both questions together [R]: 27 cells, 18 in band, 7 near, 2 off.

  | Anchor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | low (24) | 42 | 46 | 23 | 1 | 0 | 0 | 0 | - | - | - |
  | mid (8) | 88 | 88 | 81 | 56 | 40 | 13 | 13 | 6 | 6 | 0 |
  | high (2 to 4) | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 50 |

- Found, the same size of search alone and inside `tradeoff` [R]: low anchors at level 1 75 and 38; mid anchor at levels 1 to 5 100, 92, 100, 67, 36 and
  75, 100, 75, 38, 12. The two were asked on different items.
- **Chosen and judged on the same data.** Every version of a row ran on seeds from 501 up, and the quoted figures come from the same seeds. The changelog
  and the specification call them "fresh seeds", which is true of earlier runs, not of the rows chosen here.
- Checked: the code at tag v0.4.0 was used to make the prompts of `runs/curve/final/` again, at all levels but 9 and 10 of `search`. All prompts of `search` and
  of the package question match the stored hashes. The second question of `tradeoff` differs at levels 5 to 7 for the low anchors and
  at level 6 for the mid anchor, so those cells are from an earlier wording or size [R]. All of them scored 0.
- Not shown: any of the other twelve types on the curves. No model ran the whole benchmark. The high anchor has two scenarios a cell at levels 1 to 6 of `tradeoff`.

## H28. The composition change that lasted a day (2026-12-22 to 23)

- Question: should each type ask the search as its second question, as `tradeoff` did in 0.4?
- Found: no. The item inside a scenario also measures whether a model keeps two problems apart, which cost weaker models 25 to 40
  points at some levels and the strongest nothing at levels 1 to 9 (H27). And a type that pairs a question such a model always answers with the search
  cannot fall below 50 for it: the one high cell off its band is that one.
- Decided by the maintainer: `tradeoff` asks two questions of its own again, and the search is asked in `search` alone (`759e37f`). New hard types would have to
  carry the top (H29).
- Went wrong: v0.4.0 was tagged at 22:16 on 22 December with a composition that was undone at 00:18. No results were published under it.
- Not shown: the second question of `tradeoff` has not been run on the present rows.
