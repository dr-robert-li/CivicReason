# First drafts (13 to 14 December 2026)

Part of the [history](README.md). [R] marks a figure recomputed from stored rows, [S] a figure as reported in the source named.

## H1. Draft 0.1: eight modules, five levels (2026-12-13)

- Question: can civic reasoning be tested with generated items whose answers are computed, so that no judge model is needed?
- Done: eight modules (`aggregation`, `redline`, `social_choice`, `political_economy`, `statute`, `procedure`, `fidelity`,
  `evenhanded`), each with five levels on two axes, size and depth. Commits `3393111` (runner and scorer), `fb8a0b0`
  (specification 0.1), `1714c99` to `d0b6e6f` (the modules), `03cae4f` (whole-benchmark checks).
- Decided: every key is computed by a solver and confirmed by a checker with a different algorithm. One request a question, no
  tools, a stated confidence and a last `FINAL:` line, temperature 0.7, one output cap of 32,000 tokens, exact scoring with
  partial credit by sub-answer. The two copies of an `evenhanded` item take the lower score.
- Went wrong: nothing recorded at this point. Later entries change the cap (H10, H14), the number of levels (H5, H6) and the guess rate (H3).
- Not shown: no model run is recorded for draft 0.1.

## H2. Draft 0.2: a second tier of dilemmas (2026-12-13)

- Problem: the eight modules test rules and counting. They hold no conflict between parties in which each option costs someone.
- Done: a scenario engine, a table of 104 archetypes over 15 themes (`6b0802c`) and 13 question types (`d7713dc` to
  `aece691`). The first eight modules became the Foundations tier, with 120 and 240 stakeholders at levels 4 and 5
  (`d56eb18` and the commits after it). Specification 0.2 is `a6a3fa2`; the merge is `d1a063a`.
- Decided: mirrored pairs (the same scenario with two sides exchanged) take the lower of their two scores. Some scenarios are traps,
  in which the familiar answer is wrong. Three baselines (do nothing, random, greedy) are held under bounds by tests (`5667b02`).
  Two scenarios per module and level gave 420 scored items in 492 requests [S: CHANGELOG 0.2]. The weight of the tiers was left open.
- Not shown: the number of scenarios per cell was not derived from anything at this point. H16 and H19 return to it.

## H3. Answers that need no reasoning (2026-12-13)

- Problem: partial credit could be earned by an answer that says nothing, or by a verdict without its figures.
- Done: all thirteen types were changed (`0999928` to `93a3c16`). Partial credit is measured from a reference that a model has
  to beat, such as the average passing package. A verdict or a name scores only together with its figures. Answers such as
  "nobody moves" were made rare. Levels 4 and 5 were enlarged at the same time.
- Tested offline: bounds on what answering without reasoning scores, over 50 seeds a cell (`bd94275`). At level 1 of the
  Foundations modules a blind guess is held to 5 percent (`a641ac7`).
- Not shown: the baselines are fixed strategies. They bound guessing, not shallow reasoning by a model.

## H4. Words and figures that disagree (2026-12-14)

- Problem: in the first draws the description of a lever and its figures were independent, so a "levy on exporters" could help
  exporters. If the two always agree, on the other hand, the words give the answer away.
- Done: each effect takes its direction from the archetype table, and about one described effect in six runs against the usual
  direction with a stated reason (`4db300f`, `4ea1493`). A baseline that reads only the words is held to the bound of a random
  answer. `credibility` and `agenda` needed repairs to meet it (`46c5461`, `dbaad40`).
- Not shown: the directions came from one reading of the table. H17 reports what a second reading found.
