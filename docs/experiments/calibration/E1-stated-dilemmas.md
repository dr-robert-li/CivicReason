# E1: Calibration of the eight stated dilemmas

| Record | |
|---|---|
| Question | can rows for the eight stated dilemmas follow the target bands? |
| Dates | 2026-12-22 to 2026-12-23 |
| Asked | Llama 3.3 70B, Gemma 3 27B, gpt-oss-20b medium, Claude Opus 5.6 high; GPT-6.3 Astra high as a check |
| Rule set | target bands, before |
| Data | `runs/frontier/` |
| Outcome | done, with misses |
| Not shown | the high anchor below level 7, the mid anchor above level 8, Astra on six types at levels 8 and 9 |

- Question: do rows exist for which weak, middling and strong models follow the target bands?
- Run: low anchors Llama 3.3 70B and Gemma 3 27B, mid anchor gpt-oss-20b at medium effort, high anchor Claude Opus 5.6 at high
  effort; GPT-6.3 Astra at high effort as a check only. The final figures are from seeds 511 to 516 and, for the rows
  changed last, 521 to 526. They and the misses are under "Known limits" in the [specification](../../../civicreason/SPEC.md).
- Went wrong: level 10 of `launch` and `copies` was made smaller, scored too high, and was put back on the strength of few results.
  All rows were then fixed and run on unused seeds, and only those runs are quoted.
- Tried and dropped: `border` with 26, 30 and 32 districts and stronger ties, on which the high anchor was right 8 times in 9;
  still smaller cases at level 7, which did not lift the mid anchor.
- Not shown: the high anchor below level 7, the mid anchor above level 8, Astra on six types at levels 8 and 9 (credit ran out).
