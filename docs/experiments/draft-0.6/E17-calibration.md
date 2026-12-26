# E17: calibration of draft 0.6, and how many levels it needs

Written before any of its cases were made. The rules for the number of levels are those of [E16](E16-design.md); this page says how they are worked out.

## Cases

- **Set A.** The 13 scenario types at all 11 points, one scenario a cell, seed 7101 (new). The other 17 types have not changed since draft 0.5, so their answers in the [ten-level baseline](../calibration/E9-full-baseline.md) are used: ten points, one scenario a cell, seed 541.
- **Set B, the confirmation.** All 30 types at all their points, seed 7201 (new). Its cases are made only after set A has been read, and nothing of the choice made on A may be changed by B; B can only confirm it or not.

Settings: Opus 5.6 high and low, Sonnet 5.6 high and low, Haiku 5.5 low, Fable 5.2 high, at 128,000 output tokens; the local models of the baseline at 32,000. Two copies of a mirrored case count as one, at the lower score.

## Each type

1. **Falls.** As in E16: over the settings at 10 to 90 on a type, points 9 to 11 at least 15 below points 1 to 3. A type that fails is reworked once and tested on new seeds.
2. **Fits.** Under 10% of the replies of the Claude settings cut at 128,000 tokens over the type, and, listed but no reason to fail, points where a setting has more than half of its replies cut.
3. **Floors.** A type on which every setting has under 10 at level 1 is unreadable and is looked into.
4. **Saturated and duplicate types** are listed by the rules of E6 and E9, not removed.

## Number of levels

Each choice of levels is a list of points. Six levels: points 1, 3, 5, 7, 9, 11 of the scenario types and 1, 2, 3, 5, 7, 10 of the others. Tried against it: the full grid; each choice that leaves out one of the six; each choice that adds one half-step between two neighbours (points 2, 4, 6, 8, 10 of the scenario types; for the others points 4, 6 and 8 or 9, where there is one between; where there is none the type keeps six).

- **Headline of a choice**: mean over types of the mean over its levels, 0 to 100.
- **Equal tokens**: the budget is what six levels cost at six scenarios a cell, the size of the benchmark. A choice gets as many scenarios a cell as that budget pays for, by the measured mean number of output tokens of each point.
- **A pair of settings is told apart** if the difference of their headlines is more than 1.96 standard errors. The variance of a cell is estimated for each type from the differences between neighbouring points (as in the baseline, where a cell has one scenario too), and divided by the number of scenarios a cell. It is too large rather than too small, since neighbouring points differ in difficulty.
- **Cliff**: on the mean over all types at a level: of the settings at 70 or more on it, at least half and at least two fall by more than 50 to the next.
- Then by E16: add a level if there is a cliff in six, or if six do not tell apart a pair that the full grid does; drop one if every pair stays apart and in order and there is no cliff; if both, add; otherwise six stay. If several choices qualify, the one that tells most pairs apart is taken, and among equals the one with the fewest tokens.
- **Confirmation**: the choice made on A has to hold on B by the same rule. If it does not, six levels stay.

## Live play

`robust` cases of set A at points 5, 7, 9 and 11 plus seeds 7102 and 7103 at the same points, live (`civicreason.live`) and in one prompt, Opus high, Sonnet low and Haiku low. The rule is that of E16.

### Result of live play (2026-12-26)

The same 12 cases, one game and one single prompt each (`runs/d06/live.py`; ranges are 95%, over cases).

| Setting | One prompt | Live | Live less one prompt | Tokens a case, one prompt / live |
|---|---:|---:|---:|---:|
| Opus 5.6 high | 100.0 | 99.5 | -0.5 (-1.5 to 0) | 63k / 52k |
| Sonnet 5.6 low | 70.8 | 73.8 | 3 (-15 to 20) | 87k / 57k |
| Haiku 5.5 low | 17.9 | 27.8 | 10 (-10 to 32) | 1k / 6k |

- The order is the same and all three pairs are told apart both ways. By the rule **live play stays outside the headline**; it ships as a separate test (`python -m civicreason.live`).
- Seen on the side, with no rule behind it: 3 of Sonnet's 14 single prompts were cut at 128,000 tokens, none of its 30 live requests, as a game spreads the work over the rounds.
- Limits: one type, 12 cases, three settings far apart. A difference between live and one prompt of up to some 20 points for a middle setting would not have been seen.
