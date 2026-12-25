# E11. Is a deeper case harder than a larger one? (2026-12-25)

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
