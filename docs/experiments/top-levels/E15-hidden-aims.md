# E15: Is a case harder when the aims of the others are hidden, in layers?

| Record | |
|---|---|
| Question | is a case harder when the aims of the others are hidden, in layers? |
| Dates | 2026-12-26 |
| Asked | Claude Opus 5.6 at high and low effort, Haiku 5.5 low |
| Rule set | before any result |
| Data | `runs/aims/`, trial code |
| Outcome | told from hidden 23 points, all of it Haiku, which gave up; Opus high has 100 at every layer. The search for depth stops |
| Not shown | records that leave much more open were not tried |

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

## Result (2026-12-26)

216 of 216 answered, none cut, no errors. Cases, code and analysis unchanged from before the run (checked by hash).

| Mean score (median tokens) | 1 | 2 | 3 | 4 | 5 | all5 |
|---|---:|---:|---:|---:|---:|---:|
| Opus high, told | 100 (3.8k) | 100 (4.1k) | 100 (3.8k) | 100 (4.0k) | 100 (4.1k) | 100 (11.4k) |
| Opus high, hidden | 100 (9.7k) | 100 (21.2k) | 100 (21.8k) | 100 (18.9k) | 100 (29.3k) | 100 (38.5k) |
| Opus low, told | 100 (3.4k) | 100 (3.6k) | 100 (3.6k) | 100 (3.5k) | 100 (3.7k) | 100 (8.5k) |
| Opus low, hidden | 100 (8.0k) | 100 (15.9k) | 100 (17.0k) | 100 (15.7k) | 100 (21.3k) | 95.5 (27.5k) |
| Haiku low, told | 98.6 (7.9k) | 100 (10.0k) | 91.7 (10.2k) | 98.6 (11.7k) | 90.3 (10.4k) | 59.1 (3.2k) |
| Haiku low, hidden | 85.2 (33.2k) | 13.0 (1.8k) | 18.8 (1.9k) | 39.8 (2.2k) | 29.6 (1.9k) | 17.4 (1.2k) |

| Rule | Met? |
|---|---|
| 1. told at least 10 above hidden, layers 2 to 5, range above 0 | yes, 23.3 (20.4 to 26.0), all of it Haiku |
| 2. hid2 at least 10 above hid5, range above 0 | **no**, -5.6 (-11.3 to -0.4): the other way round |
| 3. Opus high at most 90 on hid5 and hidall5 | **no**, 100 |
| 4. Hiding costs the plan 10 more in the combined case | **no**, -14.7 (-29.8 to 1.6) |
| 5. Under 10% cut on hid5 and hidall5 | yes, none |

- By the rule the search for depth stops here. Levels 8 to 10 are to be described as more parts to work through, and room at the top comes from size.
- What hiding, layers and combining do change is the work: Opus high needs 4 thousand tokens when told, 21 at layer 2, 29 at layer 5 and 39 in the combined case. Its answers stay right.
- Haiku gave up: from layer 2 on it wrote 1 to 3 thousand tokens (33 at layer 1) and put its chance of being right at 2 to 8 percent in the replies looked at. Its scores there are those of the short ways. So its fall says that it did not try at low effort, not that it cannot; and rules 2 and 4 had
  little left to measure, as one model was at the ceiling and the other at the floor.
- Looked for a leak, as 72 of 72 is a lot: one turn each and no tools (the shim refuses anything else); the place of the right deed among the four is spread (51, 53, 39, 37); taking the deed of the most similar occasion is right in 33 to 56% of the situations. None found.
- What this does not show: the records nearly settle what a party will do (in 125 of the 144 situations of layers 2 to 5 one deed is certain). Records that leave much more open were not tried; there the best answer is an average over hundreds of possibilities, and a good guess would earn nearly as much.
- E11 to E15 together: five ways of making a case deeper, and none takes Opus high below 94 at the sizes tried.
