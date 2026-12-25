# E15. Is a case harder when the aims of the others are hidden, in layers? (2026-12-26)

- Question: in [E11](E11-does-depth-count.md) to [E14](E14-orders.md) every rule of a case was stated, and Opus worked it out each time (94% or more). Here what the parties want has to be read from what they did. Does that give room above strong models, do layers
  add to it, and does it multiply with the other kinds of difficulty? This is the last attempt at depth before draft 0.6.
- Where the layers come from: ideas of the project's owner during the design (hidden agendas in layers; layers that follow the relations between the parties; everything combined in one case; agendas that change over time while core values stay).
- The case: four figures from 0 to 10. The polity takes a measure, then three parties react in turn, each with one of the four deeds the measure opens to it. A party does the deed that is best for its aim at once. An aim is a sum over two figures, one counting twice, for or against
  (48 possible). The record shows for each party the figures it found, the deeds open to it and what it did.

| Layer | What is hidden | Occasions in the record, by party |
|---|---|---|
| 1 | one aim each | 5, 5, 5 |
| 2 | an everyday aim, an agenda, and the figure and level (3 to 8) that bring the agenda into force | 14, 14, 14 |
| 3 | as 2, and the second party's agenda is about the first: its everyday aim, its agenda, or the opposite of either | 14, 10, 14 |
| 4 | as 3, and the third party's agenda is about the second | 14, 10, 10 |
| 5 | as 4, and at one occasion from 6 to 13 all agendas turned; everyday aims and triggers stayed | 18, 18, 18 |

- Three parties at every layer, so the layers are not a matter of more parties. The records do get longer from 1 to 2 and from 4 to 5.
- `told` and `hid`: every case is asked twice, with the same record and the same decision, once with the aims told and once with them hidden. `all5` is the combined case on the people of layer 5: two rounds, an exception in every measure, and an event that is counted at its worst.
- Question 1 is the decision (8 measures; in the combined case a plan out of 125), question 2 what a party would do in six situations. Each counts for half.
- Score with hidden aims: every set of aims that fits the record is counted (4 to 1,120 a case, equally likely beforehand, weighted by the pasts that lead to them). A plan is worth its average over them, 0 being the plan that takes no account of reactions and 1 the best. A forecast earns
  the chance of the deed named over the chance of the likeliest. With told aims the truth takes the place of the average. Nothing is graded by hand or by a model.
- A case is kept only if choices matter and short cuts fail: the best measure is at least 4 points above ignoring the reactions; it is the best both by the record and in truth; reading a party by its most frequent deed, or by the one aim that explains most, earns at most half of the
  way; from layer 3 the forecasts are at least 0.1 less sure if the link is not used; in layer 5 the old agendas mislead in at least two of the six situations.
- Size: 12 cells, 6 cases each (seeds 1001 to 1006), 72 questions a setting.

## The engine alone, before any model was asked

- A second engine that is given only the printed question, reads the rules and the record back from the words and tries every set of aims in whole fractions agrees on all 72 questions: the number of aims that fit, the value of every plan, the chance of every deed.
- Is a deed called p likely done p of the time? On 20,283 other sets of people, not filtered by what is asked: said 0.29, 0.49, 0.68, 0.86, done 0.30, 0.49, 0.67, 0.84. In layer 5 0.68 said against 0.61 done (383 deeds), the largest difference; the draws leave out agendas that
  hardly differ from the everyday aim, which the text does not say.
- Short ways as whole answers, layers 2 to 5: at random 0.19 to 0.26, most frequent deed 0.17 to 0.21, one aim 0.24 to 0.30. In layer 1 one aim earns 0.55.

## Rule, written before any answer was in

Models: Opus 5.6 high, Opus 5.6 low, Haiku 5.5 low; limit 128,000; one mixed order; 216 requests. Ranges are 90%, with the seeds drawn again within layers, twins together.

1. Hiding makes cases harder: over layers 2 to 5, told is at least 10 points above hidden, range above 0.
2. Layers add to it: hid2 is at least 10 points above hid5, range above 0.
3. Room: Opus high has at most 90 on hid5 and hidall5 together, also when replies that were cut are left out.
4. Combining multiplies: what hiding costs the plan is at least 10 points more in the combined case than in the single decision of layer 5, range above 0.
5. It fits: under 10% of the replies on hid5 and hidall5 are cut.

If 3 and 5 hold, hidden aims go into draft 0.6 as a source of difficulty at the top levels, with layers as the dial only if 2 holds, and relations are written for the archetypes. If 3 holds and 5 does not, one more test at a smaller size decides. If 3 fails, the search for depth stops here:
levels 8 to 10 are described as more parts to work through, and room at the top comes from size. Six cases a cell: single cells are for orientation.
