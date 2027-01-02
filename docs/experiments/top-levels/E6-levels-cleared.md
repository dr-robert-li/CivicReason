# E6: Levels cleared as the headline

| Record | |
|---|---|
| Question | does a count of levels cleared hold up as the headline? |
| Dates | 2026-12-24 to 2026-12-26 |
| Asked | the ten settings of E9 |
| Rule set | before any result |
| Data | `runs/base/` |
| Outcome | yes: all three rules met on ten configurations |
| Not shown | a sum does not separate two models that get everything right |

- Why: thirteen Dilemmas types are answered nearly every time by the strongest models at levels 8 to 10. Removing those levels, or
  weighting others more, would fit the benchmark to a target that is itself a choice, and again for each new model. In stored runs the same levels
  still separate a middling model from strong ones: gpt-oss-20b scored 0 on `knot` (18 cases), 2 and 9 on `tradeoff` (18 and 24) and 40 on
  `stability` (13), where GPT-6.3 Astra and Claude Fable 5.2 scored 100 on 3 to 15. The other ten types have no such answers.
- Change: the headline is the sum over levels of the share right, and not the mean. Nothing is removed and no weight is changed.
- Data: the full run of levels 1 to 10, one scenario a cell, on local models and Claude models, not yet made.

## Rules, written before that run

1. Order of levels. For each type, over the models with a score between 10 and 90 on it, the mean score at levels 6 to 10 is below that at levels 1 to 5.
   A type that fails is looked at and re-spaced, whatever its scores are. With one scenario a cell nothing finer can be read.
2. Adding levels. Levels cleared is computed from levels 1 to 8 and again from 1 to 10. For a model that scores under 10 at level 8 it may rise by at most 0.2.
   If it rises by more, guessing at the top levels has to be dealt with before 1.0.
3. Order of models. Every pair of models that is separable at the default weights keeps its order at tier weights of 0.3, 0.5 and 0.7, and with any one type left
   out. If a pair turns, the result is reported by tier and not as one number.

## What it cannot show

A sum does not separate two models that get everything right. Only harder cases do that, and whether each type has any is a separate question.

## Result (2026-12-26)

All three rules are met on the ten configurations of [E9](../calibration/E9-full-baseline.md): every type falls from levels 1 to 5 to levels 6 to 10, levels 9 and 10 add at most 0.12 to a configuration that is under 10 at level 8, and
none of the 42 pairs told apart turns at other tier weights or with a type left out. The headline stays levels cleared, as one number.
