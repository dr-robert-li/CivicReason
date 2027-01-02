# E25: do the scenario types show their levels for a setting in the middle?

| Record | |
|---|---|
| Question | Do the scenario types show their levels for a setting of middling strength? |
| Dates | 2026-12-31 |
| Asked | Claude Haiku 5.5 at medium and high effort |
| Rule set | before any result |
| Data | `runs/e25/` |
| Outcome | Hardly: Haiku at medium and high effort falls off a cliff of 70 points between levels 2 and 3 and is flat after it. Point 5 adds four difficulties at once; no other choice of the present points helps |
| Not shown | one model at two efforts; other models in the middle were not asked |

Written on 2026-12-31 before any model was asked.

## Why

[E24](E24-full-size.md) found that the 13 scenario types hardly show the levels for a strong and a weak setting. In the pilot one setting of ten fell in steps on them, Claude Haiku 5.5 at low effort (96, 65, 35, 16, 19, 24). Either the pilot had
too few settings of middling strength, or the levels of these types say little. This check asks two more settings that should lie in the middle.

## What is run

- Claude Haiku 5.5 at medium and at high effort, through the local bridge, 128,000 output tokens, 8 requests at once each.
- The 13 scenario types at their six levels, one scenario each (seed 101): 94 requests a setting. These are questions of E24, from the same frozen code (commit `89d45b9`), so Opus at low effort and Granite have answered them too.
- Nothing is tuned with this run. The points and rows stay as they are whatever comes out; if the rules are not met, what to do is the maintainer's decision.

## Rules, for each setting

1. **It falls.** The mean of levels 1 and 2 is at least 25 points above that of levels 5 and 6, and the 95% range of the difference (types drawn again) is above 0.
2. **In steps and not off a cliff.** At least two of the six levels have a mean between 25 and 75. A level near 0 or 100 says little about how far a setting gets.
3. **Not by being cut.** At most 10% of the replies are cut off.

- Both settings meet all three: the levels do their work in the middle, and the known limit is worded that way.
- One or none does: the known limit stays as it is, with these figures.
- If a figure of rule 1 or 2 lies within 5 points of its bound, the second scenario of each cell (seed 102) is added, for both settings, once; the rules are then read on both scenarios together.

## Result, 2026-12-31: one of the two settings meets the rules, and only just; the known limit stays

With one scenario a cell, figures of rule 2 lay within 5 points of a bound for both settings, so the second scenario was added as laid down (187 requests a setting, now 16 at once in place of 8). No errors. `runs/e25/read.py`, written before any score was looked at.

| Haiku 5.5, two scenarios a cell | Level 1 | 2 | 3 | 4 | 5 | 6 | 1. Fall | 2. Levels at 25 to 75 | 3. Cut |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| medium effort | 95 | 93 | 25 | 24 | 26 | 15 | 74 (67 to 80), met | 2, met by less than a point or two | 0.5%, met |
| high effort | 96 | 96 | 18 | 22 | 23 | 13 | 78 (67 to 88), met | 0, not met | 11.2%, not met |
| *Opus low, same questions (E24)* | 100 | 100 | 100 | 100 | 100 | 99 | | | 0% |
| *Granite, same questions (E24)* | 21 | 26 | 14 | 18 | 12 | 13 | | | 0.5% |

- It is a cliff and not steps. Between level 2 (point 3) and level 3 (point 5) the score drops by about 70 points, and from there on it is flat, not far above Granite. In effect these types have two levels for Haiku: before and after point 5.
- **Where it comes from.** From point 4 to point 5 the dial adds four things at once: an agenda beside the everyday aim, answers that may be untrue, a second round of consequences, and a longer record. The later points add to a case that such a model has already lost.
- **What it costs.** On these types Haiku has a mean of 43 at low effort (pilot), 46 at medium and 45 at high: three settings that the scale cannot tell apart there.
- By the rule the known limit stays, with these figures.

## Looked at afterwards: would other points of the present dial do better?

The pilot settings answered all 11 points on two sets of cases. Pairs of settings told apart, of 45, at six scenarios a cell, over all 30 types (sets A and B):

| Points of the scenario types | Set A | Set B |
|---|---:|---:|
| 1, 3, 5, 7, 9, 11 (now) | 45 | 44 |
| 1, 2, 4, 5, 7, 11 | 44 | 43 |
| 1, 3, 4, 5, 7, 11 | 44 | 43 |
| 1, 2, 3, 4, 5, 11 | 43 | 41 |

No. The step lies between two neighbouring points, so choosing among the points there are cannot soften it. Points between 4 and 5, which add the ingredients one after the other, would be new rows of the dial. Whether to try that before the freeze is the maintainer's decision.
