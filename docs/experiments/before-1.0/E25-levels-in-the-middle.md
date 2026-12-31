# E25: do the scenario types show their levels for a setting in the middle?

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
