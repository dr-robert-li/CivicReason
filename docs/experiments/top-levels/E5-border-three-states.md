# E5: Dividing a federation into three states

| Record | |
|---|---|
| Question | do three states make `border` hard? |
| Dates | 2026-12-23 |
| Asked | nobody; solver only |
| Rule set | none |
| Data | `runs/top/border3.py` |
| Outcome | dropped |
| Not shown | whether a model finds three states harder |

- Problem: Claude Opus 5.6 at high effort answers `border` every time at levels 7 to 10, so the type does not separate the strongest
  models.
- Idea: three states of equal size in place of two, which gives many more divisions.
- Run: offline, no model. Ties from 1 to 9, three cases each at 12, 15, 18, 21 and 24 districts; how often swapping two districts at a
  time, from 60 random starts, ends at the best division, and how long the exact answer takes. `runs/top/border3.py`. No rule was
  written in advance.

| Districts | Starts of 60 that reach the best | Time for the exact answer |
|---:|---|---|
| 12 | 51, 36, 23 | under 0.1 s |
| 15 | 50, 32, 40 | 0.1 s |
| 18 | 24, 11, 12 | 2 to 3 s |
| 21 | 21, 13, 16 | 25 to 35 s |
| 24 | not known; the best division found was reached by 13 and 5 | over 60 s in both cases tried; the third was cut off before it was measured |

- Decision: dropped. A simple method finds the best division too often at every size that can be solved in reasonable time. In the present
  two-state type at most 1 start of 30 may do so from level 7.
- Not shown: whether a model finds three states harder. None was asked.
