# E11: Is a deeper case harder than a larger one?

| Record | |
|---|---|
| Question | is a deeper case harder than a larger one? |
| Dates | 2026-12-25 |
| Asked | Claude Opus 5.6 at high and low effort, Sonnet 5.6 high |
| Rule set | before any result |
| Data | `runs/depth/`, trial code |
| Outcome | not with these rules: 78% right without, 83% with |
| Not shown | that no kind of depth is hard |

- Question: does a rule that makes later steps depend on earlier ones make a case harder for strong models, without only making the reply longer? See [E10](E10-depth-and-breadth.md).
- Cases: `rescue`, `claims` and `colonies`, at the sizes of level 7 and of level 9, six cases each on new seeds (701 to 706). Every case is asked twice with the same figures: as it is
  (`base`) and with one added rule (`deep`). 36 pairs, 72 questions a model.
- The added rules:
  - `rescue`: once half of the parties have paid, every party that has not yet paid gets a loan of a stated amount.
  - `claims`: a power that completes one of its own bonus pairs claims again at once.
  - `colonies`: in the second round a colony learns only the states of those linked colonies that had at least as many flagged lines as it had in the first.
- A case is used only if two exact methods agree on both versions, the shortcuts of the type fail on both, and the base answer is wrong once the rule is added. In `rescue`, taking money away from the base answer must
  not reach the best either; in `claims`, another first claim has to be right.
- Checked first: the added rules against plain trial of every answer on 190 small cases, no difference.
- Models: Opus 5.6 high, Opus 5.6 low, Sonnet 5.6 high; limit 128,000 tokens; the questions in one mixed order. 216 requests. Files `runs/depth/`.

## Rule, written before any answer was in

1. Depth counts as a source of difficulty if all of these hold over the 36 pairs and three settings together:
   - the share right falls by 15 points or more from `base` to `deep`, and a permutation test that swaps the two versions within a case (the three settings kept together) gives a one-sided p under 0.05;
   - it falls for at least two of the three settings;
   - under 10% of the `deep` replies are cut off;
   - the median over the pairs of tokens on `deep` divided by tokens on `base` is at most 2.
2. For comparison, the same figures for size: `base` at the size of level 9 against `base` at the size of level 7. Those are different cases, so no pairs.
3. A type is a candidate for deeper levels if its own share right falls by 20 points or more. With 12 cases a type this chooses what to test next and settles nothing.
4. If the first two points of rule 1 hold and the last two do not, the rule adds work and not only depth, and is reported so. If the first does not hold, these rules do not make cases
   harder for these models, and levels 8 to 10 need another source of difficulty.

A limit known now: an added rule also adds a sentence to read and changes the best answer's size. The test cannot tell those apart from depth.

## Result (2026-12-25)

216 of 216 answered or cut, no errors, 5.1 million output tokens. The cases and the rule above were unchanged from before the run (checked by hash).

| | Right, base % | Right, deep % | Cut, base / deep % | Median of tokens deep / base |
|---|---:|---:|---:|---:|
| All | 77.8 | 83.3 | 2.8 / 0.9 | 0.82 |
| Opus high | 88.9 | 94.4 | 5.6 / 2.8 | 0.85 |
| Opus low | 80.6 | 88.9 | 2.8 / 0.0 | 0.80 |
| Sonnet high | 63.9 | 66.7 | 0.0 / 0.0 | 0.81 |
| `rescue` | 77.8 | 86.1 | 0.0 / 0.0 | 0.83 |
| `claims` | 80.6 | 86.1 | 0.0 / 0.0 | 0.56 |
| `colonies` | 75.0 | 77.8 | 8.3 / 2.8 | 1.21 |
| Size of level 7 | 100.0 | 94.4 | 0.0 / 0.0 | 1.00 |
| Size of level 9 | 55.6 | 72.2 | 5.6 / 1.9 | 0.67 |

- By rule 1 depth does not count: the share right rose by 5.6 points (one-sided p for a fall 0.90) and fell for none of the settings.
- By rule 2, size alone took `base` from 100 to 55.6 percent, with median tokens from 6.6 to 31.2 thousand.
- By rule 3 no type is a candidate. By rule 4 these rules do not make cases harder for these models, and levels 8 to 10 need another source of difficulty.

## Why, looked at afterwards

- `claims` at the size of level 9: the rule broke the game. In best play Red made 11 of the 12 claims in all six cases, and the margin went from 2 to 11 up to 133 to 144. Red
  has only to start a run of pairs. This should have been seen before the questions were asked: no check looked at whether a case stays contested. Without those six cases the shares are 81.1 and 82.2, still no fall.
- `rescue` at the size of level 9: the loan cut the number of parties to be helped from 10 to 16 down to 8 or 9, so there was less to choose.
- `colonies`: the answer needs as many flags or one more, and the scores hardly moved.
- Of 17 wrong `deep` answers none was the answer without the rule: the models used the rule. 10 were choices that work and cost too much.
- What this shows: an added rule that makes steps depend on one another does not by itself make a case harder, and it can take choices away. It does not show that no kind of depth is hard. These were
  three rules on three types.
