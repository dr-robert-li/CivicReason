# Reasoning effort and the size of the search (19 to 22 December 2026)

Part of the [history](README.md). [R] marks a figure recomputed from stored rows, [S] a figure as reported in the source named.

## H20. Claude Fable 5.2 at level 10 (2026-12-19)

- Question: does the cap of 64,000 tokens bind on a second frontier model at high effort?
- Run: eight questions at level 10, seed 101, through a local bridge; `aggregation`, `social_choice`, `tradeoff`, `knot`, two questions each.
  `runs/shim/fable-l10-test.jsonl`.
- Found [R]: 4 of 8 right, on 4,616 to 40,382 tokens. The other four were cut: two `aggregation` replies used 97,956 and 118,025
  tokens, and both search items are recorded with 256,000, which is two attempts of 128,000.
  The two `aggregation` replies held the right answer [S: `reports/Output token cap for reasoning models.md`].
- Decided: part of the case for H14.
- Not shown: anything about scores. Eight questions on one seed.

## H21. Medium against high effort (2026-12-19 to 20)

- Question: the menus of H7 were sized at medium effort. Do they hold at high effort?
- Run: GPT-6.3 Astra at high effort, one scenario of each of 13 types at levels 8, 9 and 10, seed 9100, cap 64,000. `runs/effort/astra-d8-9-high.jsonl`
  (64 answers, 9.61 USD) and `runs/effort/astra-d10-high.jsonl` (32 answers, 17.70 USD). The medium run is H9. Its rows are not stored here.
- Found. High effort is recomputed; medium is from the changelog:

  | Search item | Level 8 | Level 9 | Level 10 |
  |---|---:|---:|---:|
  | medium, scenarios | 92 | 46 | 31 |
  | high, scenarios (13 a level) [R] | 92 | 92 | 54 |
  | high, requests right [R] | 16 of 17 | 14 of 15 | 10 of 16 |
  | target | 70 to 90 | 45 to 65 | 20 to 40 |

  The question of the type at high effort scored 100, 100 and 97 [R]. The longest reply had 29,467 tokens.
- Two sets of figures exist for the same rows: by request, which gives 94, 93, 63, and by scenario with the lower copy of a pair, which gives
  92, 92, 54. The changelog uses the second.
- Decided by the maintainer: calibrate at high effort, and make the search larger (H22).
- Went wrong: the level 10 run passed its spending limit of 15 USD, because requests in flight are let finish.
- Not shown: how much of the gain is chance. It is one seed, though the same items.

## H22. Larger menus (2026-12-20 to 22)

- Question: which menu brings a frontier model at high effort back into the targets, and can it be generated?
- Tried offline (`runs/freeze/harder/`): menus of 36 to 84 measures. From 60 measures the filter "close rivals within 2 percent" stops working, because too
  many rivals qualify. At 72 measures it kept 0 items at 2 percent and 14 at 1 percent [R]. Menus of 78 and 84 kept 4 and 2 [R] and were not used.
- Chosen for the test: 42, 54 and 72 measures for 7, 9 and 12 parties.
- Run, seed 9100 again, high effort: Astra with a cap of 64,000 (`runs/effort/astra-harder-d8-9-high.jsonl`, `astra-harder-d10-high.jsonl`,
  88 answers, 23.62 USD) and Fable 5.2 with 128,000 (`runs/effort/fable-harder-d8-10-high.jsonl`, 61 answers).
- Found [R]:

  | | Level 8 | Level 9 | Level 10 |
  |---|---:|---:|---:|
  | Astra, search, scenarios | 75 (12) | 45 (11) | 23 (13) |
  | Astra, search, requests right | 12 of 15 | 6 of 13 | 6 of 16 |
  | Astra, question of the type | 97 | 100 | 100 |
  | Fable, search, requests right | 1 of 11 | 0 of 9 | 0 of 9 |
  | Fable, question of the type | 100 (9) | 100 (9) | 89 (9) |

  Of Fable's 29 search replies 28 were cut: 27 at 128,000 tokens, and one that ended by itself at 127,496 under the 95 percent rule. The
  changelog counts the 27. Every reply it finished was right.
- Decided by the maintainer: running into the model's own limit counts as not answering. The larger menus were adopted (`1e64c32`). The Fable run was stopped early,
  because the result was not going to change.
- Where choosing and judging mix: the menus were chosen with an eye on this model and judged on the seed that had shown the old ones to be too
  easy. There is no set-aside seed. H27 gives six fresh items a level, with 100, 33, 17.
