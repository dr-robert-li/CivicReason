# E14: Are consequences of consequences harder than the same amount of work?

| Record | |
|---|---|
| Question | are consequences of consequences harder than the same amount of work? |
| Dates | 2026-12-26 |
| Asked | Claude Opus 5.6 at high and low effort, Haiku 5.5 low |
| Rule set | before any result |
| Data | `runs/orders/`, trial code |
| Outcome | not shown (6 points, range -1 to 13); Opus has 100 at order 4 |
| Not shown | that deep cases are harder than wide ones with as much to work out |

- Question: a decision has effects, others react, the reactions have effects. Can a level be the number of rounds a plan has to look ahead, at a fixed size of case? And is that harder than a case with as much to work through and fewer rounds?
  [E11](E11-does-depth-count.md) to [E13](E13-missing-facts.md) could not tell depth from the amount of work.
- The case: four figures from 0 to 10 say how things stand. Each round the polity takes one of the measures (each with an exception that depends on the figures), an event may follow whose chance is one of the figures, and two parties react
  one after the other, each doing what is best for itself at once. The polity sees whether the event happened before it chooses again. The result is counted once, after the last round. The answer is a whole plan.
- Score of a plan: its average result, worked out in full. 0 is the plan that sees only what each measure itself does, 1 the best plan, in proportion between.
- **Order n**: n rounds, kept only if every plan made by looking fewer than n rounds ahead, and every plan that takes one measure throughout, has at most 0.7 of the way (and the way is at least 4 points long).

| Cells, 6 cases each (seeds 901 to 906) | Rounds | Measures | Different rounds to work out, mean | Along every history |
|---|---:|---:|---:|---:|
| deep1 | 1 | 4 | 4 | 4 |
| deep2 | 2 | 4 | 34 | 36 |
| deep3 | 3 | 4 | 197 | 292 |
| deep4 | 4 | 4 | 625 | 2,340 |
| wide3 | 2 | 10 | 203 | 210 |
| wide4 | 2 | 18 | 612 | 666 |
| wide4x | 2 | 32 | 1,899 | 2,080 |

wide3 and wide4 have as much to work out as deep3 and deep4 if equal states are noticed, wide4x as much as deep4 if they are not.

## The engine alone, before any model was asked

- A second engine that is given only the printed question, reads the rules back from the words and goes through every history in whole fractions agrees on the best result and on 50 random plans in all 42 cases. Lived through 40,000 times each, the
  averages differ by chance only (standard scores: mean -0.02, spread 0.92, largest 2.2).
- How far do effects reach? In 300 cases drawn without filters, of what can be gained over 8 rounds, looking 1, 2, 3, 4 and 5 rounds ahead reaches 0.42, 0.72, 0.83, 0.92 and 0.98 (cases with at least 4 points to gain, 28% of them). Far effects wash out. Cases
  of a given order have to be searched for: about 1 draw in 500 at order 4 and 1 in 1,000 at orders 5 and 6; none in 1,454 at order 7. So orders do not go on without limit in this world.

## Rule, written before any answer was in

Models: Opus 5.6 high, Opus 5.6 low, Haiku 5.5 low; limit 128,000; one mixed order; 126 requests. Ranges are 90%, with the seeds drawn again within cells.

1. Depth makes cases harder: the mean score falls by at least 15 points from deep2 to deep4, range above 0.
2. More than the amount of work does: wide3 and wide4 together score at least 10 points above deep3 and deep4 together, range above 0.
3. Room: Opus high has at most 90 on deep4.
4. It fits: under 10% of deep4 replies are cut, and the median tokens on deep3 and deep4 are at most twice those on wide3 and wide4.

If all hold, orders are a source of difficulty of their own and a ladder can be built on them. If 1 holds and 2 does not, orders are a way of adding work without a longer text and are to be described so. If 1 fails, or 3 fails, orders up to 4 give no room above
strong models at this size. Six cases a cell: single cells are for orientation. The words are a prototype's: some events and reactions have effects that make little sense, and would have to be given usual directions as the levers have now.

## Result (2026-12-26)

126 of 126 answered or cut, no errors. Cases, code and analysis unchanged from before the run (checked by hash).

| Mean score (median tokens) | deep1 | deep2 | deep3 | deep4 | wide3 | wide4 | wide4x |
|---|---:|---:|---:|---:|---:|---:|---:|
| Opus high | 100 (2.1k) | 100 (4.2k) | 100 (8.7k) | 100 (13.6k) | 100 (6.0k) | 100 (7.4k) | 100 (9.6k) |
| Opus low | 100 (1.9k) | 100 (3.8k) | 100 (6.1k) | 100 (12.0k) | 94 (4.9k) | 100 (5.1k) | 100 (7.3k) |
| Haiku low | 83 (4.7k) | 100 (19.3k) | 87 (54.5k) | 45 (79.8k) | 92 (49.5k) | 83 (75.8k) | 56 (40.4k) |
| All three | 94.4 | 100.0 | 95.7 | 81.8 | 95.5 | 94.4 | 85.3 |

| Rule | Met? |
|---|---|
| 1. deep2 at least 15 above deep4, range above 0 | yes, 18.2 (11.0 to 26.0), all of it Haiku |
| 2. wide3 and wide4 at least 10 above deep3 and deep4, range above 0 | **no**, 6.2 (-1.1 to 13.4) |
| 3. Opus high at most 90 on deep4 | **no**, 100 |
| 4. Under 10% of deep4 cut; tokens at most twice those of the wide cases | **no**: 11.1% cut (2 of 18, both Haiku); tokens 1.74 times |

- By the rule, orders are a way of adding work without a longer text, and up to order 4 at this size they give no room above strong models. That deep cases are harder than wide ones with as much to work out is not shown; with six cases a cell a
  difference of a few points cannot be ruled out either. Haiku's 45 against 83 on order 4 is for orientation only.
- Opus finds the best plan of an order 4 case, 625 different rounds, in 12 to 14 thousand tokens.
- E11 to E14 together: four ways of making a case deeper (rules that link steps, the worst case, missing facts, consequences of consequences), and at the sizes tried none takes Opus high below 94. In all four every rule of the case was stated in full, and
  then a strong model works it out. Not tried: cases in which the rules themselves have to be learned from what is known of the past, and larger cases of the new kinds.
