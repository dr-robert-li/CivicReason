# E12. Is an answer that must hold in the worst case harder? (2026-12-25)

- Question: [E11](E11-does-depth-count.md) found that added rules do not make cases harder. Does it make them harder when the answer has to hold whichever one thing goes wrong, with the size unchanged?
- Cases: `rescue` and `slots` at the size of level 7, 18 cases each on new seeds (711 to 728), each asked twice with the same figures: as it is (`base`) and in the worst case (`deep`). 36 pairs, 72 questions a model.
  - `rescue`: any one party may be lost and never pay; the grants, fixed beforehand, must be enough for all the others to pay whichever it is.
  - `slots`: any one network may turn out to carry twice the traffic; the largest total over all of them is to be as small as possible.
- Checked before asking, which E11 did not do: a case is used only if the choices are not fewer than before. For `rescue` that is the number of different sets of grants from which nothing can be taken, found from 200 random orders;
  for `slots` the number of plans that no swap improves. Also: adding to (`rescue`) or improving step by step (`slots`) a base answer does not reach the best; planning for one of the bad outcomes alone does not; the
  shortcuts fail; random tries followed by the simple method reach the best at most 2 times in 200 (`rescue`) or 3 in 20 (`slots`).
- Exactness: the `rescue` solver agrees with plain trial of every answer on 200 small cases, with an integer program on 40 other cases of this size and on the 18 used. `slots` tries all 5,040 plans, worked out in two ways.
- Dropped before any model was asked:
  - `colonies`: with any one flag lost no set of flags works at this size (0 of 43 draws); with a third round 10 of 125 draws were fit, and these looked like the same few networks again; with a line cut or a colony silent the base answer still
    worked in every case drawn, so the rule would have tested nothing.
  - `launch`: with any one expedition twice as slow the case gets smoother, not harder: 0 of 146 draws passed, most because simple improvement finds the best and fewer orders are left that no step improves.
- Models: Opus 5.6 high, Opus 5.6 low, Sonnet 5.6 high; limit 128,000 tokens; one mixed order. 216 requests. Files `runs/worst/`; hash of the cases `9771d5e618353d73`.

## Rule, written before any answer was in

The same as in E11.

1. Depth of this kind counts as a source of difficulty if all of these hold over the 36 pairs and three settings together:
   - the share right falls by 15 points or more from `base` to `deep`, and a permutation test that swaps the two versions within a case (the three settings kept together) gives a one-sided p under 0.05;
   - it falls for at least two of the three settings;
   - under 10% of the `deep` replies are cut off;
   - the median over the pairs of tokens on `deep` divided by tokens on `base` is at most 2.
2. A type is a candidate for deeper levels if its own share right falls by 20 points or more. This chooses what to test next on new seeds.
3. If the first two points of rule 1 hold and one of the last two does not, the rule adds work and not only depth, and is reported so.
4. If the first point fails, the search for depth in these types stops. Levels 8 to 10 are then described as harder search and sized so that replies fit the limit.

Limits known now: the filters choose cases that are hard in the worst case, not in the base version (about 1 `slots` draw in 200 is kept), as a real level would, so a fall says that such cases can be made, not that every
case with this rule is harder. Holding against several outcomes also means more checking; the last point of rule 1 is there for that. Two types only.
