# E4: Many yes/no levers in place of eight with several settings

| Record | |
|---|---|
| Question | do many yes/no levers keep the scenario types hard? |
| Dates | 2026-12-23 to 2026-12-24 |
| Asked | Claude Opus 5.6 high |
| Rule set | before any result |
| Data | `runs/top/`, trial code |
| Outcome | no, dropped |
| Not shown | other types, other models, more than 20 levers, or a small fall |

- Problem: the types set in a scenario are answered nearly every time by the strongest models at levels 8 to 10. All of them have at
  most eight levers, because an archetype has five and three spares. Earlier levels grew parties and settings instead.
- Idea: let each lever be used apart in two or three regions, on or off, with many joint effects, so that 12 to 20 choices bear on one
  another, as in `copies`, which stays hard. Offline (no model), cases with 16 to 20 levers take under a second to make, prompts are
  12,000 to 19,000 characters, and improving a random package one lever at a time found the best in 0 to 28 of 60 tries.
- Run: Claude Opus 5.6 at high effort through the local bridge; `tradeoff` (both questions) and `impossible` (its count) with 12, 16
  and 20 levers and 24, 40 and 110 joint effects; three cases each, 27 answers; draws the step-by-step method solves in more than 2
  of 60 tries are not used. A trial on untracked code, `runs/top/`.
- Rule: a question is worth bringing into the benchmark if its score falls as levers are added and is between 20 and 70 at one of the sizes.
  If it stays at 90 or more at 20 levers the idea has failed for it; if it is 0 at 12 levers the question asks too much and is
  changed. Three cases a cell choose nothing finer than that.

## Result

All 27 answers were right.

| Question | 12 levers | 16 levers | 20 levers |
|---|---|---|---|
| `tradeoff`, the package | 3 of 3 | 3 of 3 | 3 of 3 |
| `tradeoff`, the three best values | 3 of 3 | 3 of 3 | 3 of 3 |
| `impossible`, the count | 3 of 3, about 12,000 tokens a reply | 3 of 3, 25,000 | 3 of 3, 53,000 |

- Decision, by the rule above: the idea has failed for both types. The guess that eight levers were the cause of the saturation was wrong.
- Seen, and not tested: the replies to `impossible` grow about twofold with every four levers, so more levers would in the end meet the output limit.
  That would measure how much a model may write, and is not a reason to go on.
- Not shown: other types, other models, or more than 20 levers. Three cases a size would not show a small fall.
