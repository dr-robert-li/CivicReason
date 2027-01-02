# E8: Core, Frontier and token budgets

| Record | |
|---|---|
| Question | one count or two, and does time belong in it? |
| Dates | 2026-12-24 |
| Asked | nobody; stored replies read again |
| Rule set | afterwards |
| Data | stored runs up to 2026-12-24 |
| Outcome | two counts; tokens beside them, no time |
| Not shown | the runs were not made for this and efforts may differ |

Decisions on the form of the score, with what was looked at. The figures were read before any rule was written.

- Considered: keeping only the types that can grow. Against it: they are nearly all searches for a best combination, so vetoes, agendas, credibility and
  settlements would go; they were chosen because one strong model failed their prototypes (H30); models below the top would lose types that
  separate them; and no type has been shown to grow past level 10 (E7).
- Decided by the maintainer: all 30 modules stay as the Core, and a Frontier count stands beside it.
- The list of candidates: `search` and seven of the eight stated dilemmas. `border` is off it for now: Claude Opus 5.6 was right on 15 of 15 at level 10
  and GPT-6.3 Astra on 2 of 3. This rests on scores and not on the four tests, so all nine are to be tested.
- Correction: `claims` had been called saturated on 3 fresh cases of 3. Over all stored cases, tuning included, Opus has 7 of 12 and Astra 1 of 3.
- Considered: time as part of the score. gpt-oss-20b ran at a median of 64 tokens a second at one provider and 426 at another, so time measures the
  server. Tokens do separate strong models: on prompts both got right, Fable 5.2 used a median of 14,247 and Astra 3,111 (31 prompts), and Opus
  31,905 against 18,180 (22 prompts). The runs were not made for this and efforts may differ.
- Decided: token budgets are reported beside both counts and rank nothing. Fewer tokens are not better in themselves: Gemma 3 27B used about half
  of what gpt-oss-20b did (834 and 1,688 on 322 prompts both got right) and is the weaker model.
