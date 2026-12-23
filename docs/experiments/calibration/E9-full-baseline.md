# E9. All 30 modules at all ten levels (2026-12-24, running)

- Question: how do models of different strength do on the whole benchmark, on one set of items? No model has run on all of it since draft 0.3.
- Run: one scenario a cell, seed 541, not used before; 574 requests a model; items as in v0.5.0. Claude models through the local bridge: Haiku 5.5 low,
  Sonnet 5.6 low and high, Opus 5.6 low and high, Fable 5.2 high. Then local models, named here before they are started. Files `runs/base/`.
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
