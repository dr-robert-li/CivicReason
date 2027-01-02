# E3: How weak models do on the lowest levels of the stated dilemmas

| Record | |
|---|---|
| Question | is `rescue` too hard at the lowest levels? |
| Dates | 2026-12-23 to 2026-12-24 |
| Asked | Granite 4.1 8B, GLM-4-9B-0414 |
| Rule set | before any result |
| Data | `runs/ladder/` |
| Outcome | yes for small models, for one insight they lack; left |
| Not shown | whether other wording would help weak models |

- Question: is `rescue` too hard at levels 1 and 2 for weak models in general, or for the two low anchors only?
- Run: Ministral-3-8B-Instruct-2512 and granite-4.1-8b, on this machine with vLLM, output limit 16,000; all eight types,
  levels 1 to 3, seeds 531 to 536; code v0.5.0. Files `runs/ladder/`.
- Rule: if `rescue` at level 1 is more than 25 points under the mean of the other seven for both models, its replies are read and
  the wording is checked before any row is changed. Otherwise it is left.
- Change before any result was read: the server did not start for Ministral with its default tokenizer. It is tried again with the
  model's own tokenizer, and GLM-4-9B-0414 takes its place if that fails too. The rule is the same.
- It failed the second time too, in the server's image processor and not in anything of the benchmark. GLM-4-9B-0414 runs in its place, on the same
  cases. No result had been read when the change was made.

## Result

Cases right of 6. granite had one reply cut at the limit, which counts as wrong.

| Type | granite 1 | 2 | 3 | GLM 1 | 2 | 3 |
|---|---:|---:|---:|---:|---:|---:|
| `rescue` | 0 | 1 | 1 | 0 | 0 | 0 |
| `border` | 5 | 1 | 1 | 2 | 0 | 0 |
| `claims` | 3 | 2 | 1 | 4 | 4 | 0 |
| `slots` | 5 | 2 | 0 | 3 | 0 | 0 |
| `launch` | 6 | 4 | 1 | 4 | 3 | 0 |
| `colonies` | 5 | 0 | 1 | 4 | 1 | 1 |
| `copies` | 5 | 5 | 3 | 3 | 3 | 1 |
| `worlds` | 5 | 3 | 0 | 3 | 3 | 0 |

- By the rule: `rescue` at level 1 is 81 points under the mean of the others for granite and 55 for GLM, so the replies were read and the wording checked.
- The wording: the rule that matters is stated ("the payments it has received", "A payment received can be used at once"), and the least totals of all six cases at level 1
  came out the same when every pair of grants was tried by a separate script that reads only the text.
- The replies: in 10 of the 12 at level 1 the model gives every party a grant, nearly always each party's own shortfall, and does not see that a payment one party makes
  pays for the next. In the other two (granite) it helps one party only, which works, but it is the dearer of the two. This one insight is what the
  type asks for, at any size, and a smaller case cannot take it away: level 1 already has two parties.
- Decision: nothing is changed. A hint in the text would give the answer away. The aim for level 1, a 2024-era model clearly above zero, is met by the low
  anchors (42). `rescue` stays a type that starts harder than its level says for small models.
- Not shown: whether other wording would help them. None was tried.
