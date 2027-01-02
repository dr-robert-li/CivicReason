# E2: Whether the fall at level 7 is the benchmark's

| Record | |
|---|---|
| Question | is the fall at level 7 the benchmark's or one model's? |
| Dates | 2026-12-23 to 2026-12-24 |
| Asked | Claude Haiku 5.5 low, medium and high, Sonnet 5.6 low, medium and high, Opus 5.6 low |
| Rule set | before any result |
| Data | `runs/ladder/` |
| Outcome | that model's; the rows are left |
| Not shown | anything on one type alone, or models of other makers |

- Question: gpt-oss-20b falls from 22 at level 6 to 4 at level 7 on the stated dilemmas. Is the step too large, or is it that model?
- Run: Claude Haiku 5.5 at low and at high effort and Claude Sonnet 5.6 at medium effort, through a local bridge to the Claude
  command line (no temperature can be set; the command line adds a short preamble); eight types, levels 5 to 8, seeds
  531 to 533, 24 cases a level for each; code v0.5.0. Files `runs/ladder/`.
- Added before any result was read: Claude Opus 5.6 at low, Claude Sonnet 5.6 at low and at high and Claude Haiku 5.5 at medium effort,
  on the same cases, for a finer ladder of strength. The rule is the same.
- Rule: if every configuration that scores 40 or more at level 6 scores under 10 at level 7, the step is the benchmark's and a
  row is put between. If one of them lands from 10 to 60 at level 7, the step is gpt-oss-20b's and the rows are left.

## Result (read once, after all seven had finished)

Percent right of 24 cases a cell; in brackets the replies cut at the output limit of 128,000 tokens, which count as wrong.

| Model and effort | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|
| Haiku 5.5, low | 75 | 71 | 46 | 8 (2) |
| Haiku 5.5, medium | 92 | 88 | 42 (1) | 21 (3) |
| Haiku 5.5, high | 96 | 88 | 62 (3) | 12 (10) |
| Sonnet 5.6, low | 100 | 96 | 75 | 12 |
| Sonnet 5.6, medium | 100 | 100 | 88 | 4 |
| Sonnet 5.6, high | 100 | 100 | 92 | 54 (1) |
| Opus 5.6, low | 100 | 96 | 83 | 71 |

- Decision, by the rule: all seven score 40 or more at level 6, and two of them land between 10 and 60 at level 7 (46 and 42). None is under 10. The step
  is gpt-oss-20b's and the rows are left.
- Seen, and not asked beforehand: five of the seven fall from 42 or more at level 7 to 21 or less at level 8. By the same rule that step is not the benchmark's
  either, since Sonnet at high effort is at 54 and Opus at low at 71. But the sizes grow most between these two levels (parties in `rescue` from 8 to 15, worlds from
  10 to 17), so level 8 may be a coarse step for models of middling strength. To be read again on the full baseline, which has other seeds.
- Haiku at high effort lost 10 of 24 replies at level 8 to the output limit, so its 12 there is partly a matter of length.
- Not shown: anything on one type alone (3 cases a cell), or models other than Claude's. All seven come from one vendor.
