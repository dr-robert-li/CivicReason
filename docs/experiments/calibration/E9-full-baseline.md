# E9. All 30 modules at all ten levels (2026-12-24, running)

- Question: how do models of different strength do on the whole benchmark, on one set of items? No model has run on all of it since draft 0.3.
- Run: one scenario a cell, seed 541, not used before; 574 requests a model; items as in v0.5.0. Claude models through the local bridge: Haiku 5.5 low,
  Sonnet 5.6 low and high, Opus 5.6 low and high, Fable 5.2 high. Then local models, named here before they are started. Files `runs/base/`.
- Local models, named before any of them was started and before any answer of this run was read: granite-4.1-8b; Gemma 4 26B A4B (NVFP4) with thinking off and
  again with it on; Qwen4 35B A3B (Q4_K_M, its server's default). The output limit is 32,000 for the two that do not think at length, granite and Gemma with
  thinking off, so that a reply that repeats itself for ever ends; it is 128,000 for the others. A model that turns out too slow for this machine is
  stopped and named here.
- It is a pilot. One scenario a cell says nothing about a single cell, and by the specification the interval of a headline from it is too
  narrow to be read.

## Rules, written before any answer was in

1. The three checks on levels cleared are in [E6](../top-levels/E6-levels-cleared.md).
2. Level 8 (seen in [E2](E2-fall-at-level-7.md)). Over the eight stated dilemmas, take the configurations at 40 or more at level 7. If more than half of them are under
   15 at level 8, a smaller row for level 8 is tried on new seeds. Otherwise the rows are left.
3. Duplicates. A Core module is a candidate for removal only if leaving it out turns no pair of models that are separable, and another module of its tier orders the
   models the same way (rank correlation of 0.9 or more on levels cleared). Being answered every time by strong models is not a reason. A candidate is
   checked again on six scenarios a cell before anything is removed.
4. Foundations at levels 6 to 10 has almost no answers so far. A module on which every configuration has 90 or more at levels 6 to 10 is listed as saturated for these models, and nothing
   is removed for it.

## Progress, 2026-12-24 (interim; no rule has been applied yet)

- Complete, 584 requests each: Haiku 5.5 low, Sonnet 5.6 low and high, Opus 5.6 low and high. (The number of requests was given as 574 above; it is 584.)
- Fable 5.2 high stopped at 191 usable answers, nearly all in the Foundations: the subscription's limit for Fable was reached. It resets on 26 December at 17:00
  (Brisbane). The four refused requests are recorded as errors and are asked again on a resume. Its partial score is not to be read.
- granite-4.1-8b is running, at about 59 tokens a second over 12 replies at once. The other local models wait for it.
- Fault found in the scorer: with one scenario a cell the interval had no width (Opus high "9.69 [9.69, 9.69]"), and every pair with different scores was called
  separable. The scorer now gives no interval for such a file.
- Method added AFTER the five files had been scored, since check 3 of E6 needs to know which pairs are separable and no method for one scenario a cell had been named:
  levels 1-2, 3-4, 5-6, 7-8 and 9-10 of a module are taken as two draws of one cell (collapsed strata), and the variance of their sum is estimated by the
  square of their difference. Levels differ in difficulty, so the ranges are too wide on average, not too narrow. `runs/tools/pilot.py`.

| Setting | Core, levels cleared | Range | Frontier candidates | Range |
|---|---:|---|---:|---|
| Opus 5.6 high | 9.69 | 9.51 to 9.86 | 8.88 | 8.23 to 9.52 |
| Opus 5.6 low | 9.31 | 9.12 to 9.51 | 7.88 | 7.23 to 8.52 |
| Sonnet 5.6 high | 9.31 | 9.13 to 9.49 | 7.62 | 6.98 to 8.27 |
| Sonnet 5.6 low | 8.86 | 8.66 to 9.05 | 6.75 | 6.15 to 7.35 |
| Haiku 5.5 low | 7.29 | 7.05 to 7.53 | 5.75 | 5.26 to 6.24 |

All pairs are separable by this method on both counts, except Opus low and Sonnet high.
