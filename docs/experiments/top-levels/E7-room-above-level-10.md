# E7: Can the stated dilemmas grow past level 10?

| Record | |
|---|---|
| Question | can the stated dilemmas grow past level 10? |
| Dates | 2026-12-24 |
| Asked | nobody; solver only |
| Rule set | none |
| Data | `runs/tools/grow.py` |
| Outcome | little room with the present solvers |
| Not shown | what a faster solver would do, or whether larger cases are harder for a model |

- Question: is there room for a level 11 with the present solvers?
- Run: offline, no model. One case (seed 701) of each type at the size of level 10 and at about 1.15 times it, stopped at 240 s, on a machine busy
  with other work. The time covers the whole of generation, with draws that are rejected and drawn again, and not one solution. No rule
  was written in advance. `runs/tools/grow.py`.

| Type | Level 10 | About 1.15 times |
|---|---:|---:|
| `colonies` | 3 s | 10 s |
| `launch` | 16 s | 105 s |
| `copies` | 18 s | over 240 s |
| `border` | 19 s | 203 s |
| `rescue` | 41 s | over 240 s |
| `claims` | 73 s | over 240 s |
| `slots` | 125 s | over 240 s |
| `worlds` | over 240 s | over 240 s |

- Read: for most types the solver, or how often a draw is rejected, leaves little room above level 10. An earlier try with a limit of 35 s was too short to
  show anything.
- Not shown: which of the two takes the time, what a faster solver would do, or whether a larger case is harder for a model. One case a
  size is a rough figure. `search` was not measured.
