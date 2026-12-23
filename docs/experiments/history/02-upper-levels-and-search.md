# Upper levels and the search question (14 to 15 December 2026)

Part of the [history](README.md). [R] marks a figure recomputed from stored rows, [S] a figure as reported in the source named.

The model rows behind this file are not in `runs/`. They were kept elsewhere, and `runs/freeze/power.txt` (19 December) is a summary
computed from them. Where [CHANGELOG.md](../../../CHANGELOG.md) and that summary differ, both figures are given. All pilots of
frontier models here were at medium reasoning effort, which was noticed only on 19 December (H13).

## H5. Levels 6 and 7: more rules (2026-12-14)

- Problem: level 5 did not hold strong models apart. Three frontier models scored 89 to 94 in Foundations and 97 to 100 in Dilemmas
  against a target of 25 to 35 [S: CHANGELOG 0.3].
- Done: levels 6 and 7 for every module and type, with rules that act on one another (`1e9568c` to `99e3421`, merge `5db82ca`).
- Found, one scenario a cell:

  | Model, tier | Source | Level 5 | Level 6 | Level 7 |
  |---|---|---:|---:|---:|
  | GPT-6.3 Astra, Dilemmas | CHANGELOG | 97 | 84 | 89 |
  | the same | `power.txt` | 96 | 81 | 87 |
  | GPT-6.3 Astra, Foundations | CHANGELOG | 89 | 85 | 88 |
  | the same | `power.txt` | 88 | 83 | 87 |
  | Gemini 3 Flash Preview, Dilemmas | `power.txt` | 82 | 56 | 34 |
  | Gemini 3 Flash Preview, Foundations | `power.txt` | 61 | 40 | 32 |

- Decided: more depth makes middling models fail and leaves strong ones where they were. Levels 8 to 10 should ask for something else.
- Not shown: at one scenario a cell a single module says nothing. The target of 25 to 35 at level 5 was withdrawn (`49aacb0`).

## H6. Levels 8 to 10: a best choice, and a first search that was too easy (2026-12-14)

- Done, Foundations: a best choice, or the one choice that fits, among more possibilities than can be listed (`f0d5ddb` to
  `db1c3d0`). GPT-6.3 Astra scored 72, 78, 56 at levels 8, 9, 10 [S: CHANGELOG] or 69, 75, 50 [S: `power.txt`].
  Gemini 3 Flash scored 17 at each [S: CHANGELOG] or 12, 12, 19 [S: `power.txt`].
- Done, Dilemmas: a search inside the scenario, over sets of measures, packages or settlements judged by the scenario's own rules
  (`c7bd0ce` to `2a0114a`, merge `83396f2`).
- Found: too easy. Astra scored 89, 81, 94 and the mid-tier model 53, 67, 60 [S: CHANGELOG]. Answers held at most four measures, which
  leaves about 4,000 to 41,000 candidate sets, and running each candidate through the scenario's rules kept the search small.
- Decided: abandoned within the same day (`37d02aa`).
- Not shown: Foundations at levels 6 to 10 has hardly been run since. The stored rows hold four such answers, all from H20 [R].

## H7. The covering search, its targets and its two bands (2026-12-14)

- Question: is there a search whose difficulty can be set by its size, and which does not test reading?
- Done: one item for every type: the cheapest set of priced measures such that every party gets what it needs. An exact solver and an
  independent checker (`eeee8ca`), the item as text (`ff4cb2e`), generator and filters (`bea1771`), a table-reading probe
  (`b24a3ea`). It scores 1 for the exact set and 0 otherwise. Menus had 24, 36 and 48 measures for 4, 6 and 8 parties.
- Target for the strongest reference model: 70 to 90, 45 to 65 and 20 to 40 percent at levels 8, 9 and 10. This is in the specification at `49aacb0`
  (14 December, 21:44), which says that the second stage was still in progress. It was written after the first stage. The same numbers later
  became the high band for every type (H26).
- Found, table reading: two models, 36 menus each, no error [S: `power.txt`]. Reading is not the obstacle.
- Found, stage 1, 17 items a level and band. The bands `contrast` and `lead` are a smaller and a larger set of measures in the best answer
  [S: `power.txt`]:

  | Astra, medium effort | Level 8 | Level 9 | Level 10 |
  |---|---:|---:|---:|
  | `contrast` | 76 | 59 | 47 |
  | `lead` | 71 | 29 | 24 |

  The mid-tier model answered 2 of 102 [S: CHANGELOG; the rates in `power.txt` agree].
- Decided: `contrast` at levels 8 and 9, `lead` at level 10 (`7c99bd5`, 14 December, 23:29). The changelog says a rule written before
  the second stage chose this. No dated copy of that rule was found.
- Found, stage 2, fresh items [S: CHANGELOG; the rates in `power.txt` agree]:

  | Model | Items a level | Level 8 | Level 9 | Level 10 | Cut at the 64,000 cap |
  |---|---:|---:|---:|---:|---|
  | GPT-6.3 Astra | 67 | 81 (54 right) | 46 (31) | 18 (12) | none |
  | Gemini 4 Neon | 20 | 100 (20) | 40 (8) | 0 (0) | 12 of 20 at level 9, 19 of 20 at level 10 |

  Six cut items were sent again with a cap of 128,000. All stopped at 65,536 reasoning tokens, which is that model's own limit.
- Where choosing and judging mix: stage 1 chose the band, and stage 2 used new items. Level 10 came out just under its target (18 against 20 to 40)
  and was kept.
- Not shown: for a model that runs out of tokens the item measures how much reasoning fits in its limit. The Astra figures are at medium effort
  and did not hold at high effort (H21).

## H8. The question of the type at levels 8 to 10 (2026-12-14 to 15)

- Problem: beside the first search each type asked its own question on a scenario smaller than at level 7, so difficulty went down
  from 7 to 8. `tradeoff` and `knot` asked a red-line question in its place.
- Done: first brought to the size of level 7 (`049e034` to `415cfd3`), the red-line question removed (`1fbff73`, `ec7f59d`), then
  made to grow at each level (`5e1d92f` to `ee4daf0`). A test holds the ladder: from level to level no size falls and one rises (`a119733`).
- Faults found in items: the settlement in `stability` never held at levels 8 to 10, so the verdict could be given without
  reading; it now holds in about a third (`d8a7752`). In `overtime` one shape could be written down without following it, and it is
  no longer drawn there (`5a36373`). `tradeoff` at level 10 could not be generated from one archetype at all, so an archetype without
  a usable scenario now gives way to the next (`e3b623c`).
- Found: Astra at medium effort, five scenarios a type and level, own question alone: 87, 86, 87, 77 at levels 7, 8, 9, 10
  [S: `power.txt`; the changelog agrees].
- Decided: the rows were left, because the search was to carry the fall. That choice is why the types set in a scenario have no room at the top
  (H24, and [E0](../top-levels/E0-top-levels-saturated.md)).

## H9. The search inside its scenario (2026-12-15)

- Question: does the item behave the same inside a scenario as alone?
- Run: Astra at medium effort, one scenario of each of 13 types at levels 8, 9 and 10, seed 9100 (`15ceb6e`).
- Found: 92, 46, 31, against 81, 46, 18 alone [S: CHANGELOG]. Thirteen scenarios a level cannot tell these apart. Nineteen wrong answers were
  tested against the scenario, and the key held each time.
- Not shown: only a strong model was run. A week later weaker models turned out to score much lower inside a scenario (H27).
- Outcome: draft 0.3 was tagged v0.3.0 on 15 December (`1bd9122`), with 840 scored items in 978 requests and two scenarios a cell.
