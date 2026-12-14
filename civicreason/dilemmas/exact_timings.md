# exact.py: measured nodes, time and memory

Measured 2026-12-14 on an NVIDIA GB10 machine (aarch64, 10 Cortex-X925 and 10 Cortex-A725 cores, 128 GB), Linux 7.0,
CPython 3.12.3, standard library only, one process per instance. A GPU job and the other builders were using the
machine (load average about 9 of 20 cores), so times are noisy: read the medians, and read the node counts, which do
not depend on the machine. Produced by the script at the bottom of `tests/test_exact.py`, pinned to the fast cores:

```
PYTHONPATH=. taskset -c 5-9,15-19 python tests/test_exact.py 30 4
```

Instances come from `make` in that file, which follows the recipe: amounts 8-20, cost 100 + 20 x both amounts + noise
in -10..+10, no dominated measure, needs from a random reference set less a slack of 0-4. The reference set has one
of the band's sizes or up to two more, because the cheapest set is usually smaller than the reference set (see the
last section). No draw was filtered out. Every cell is `median / worst`.

| measures | figures | band | optimum sizes (in band) | unique | nodes to find | nodes to prove | solve ms | near sets within 2% | nodes to list | solve with list ms | check ms | check MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 24 | 4 | lead 9-10 | 8-12 (17/30) | 29/30 | 964 / 8,391 | 290 / 3,239 | 1.3 / 4.1 | 50 / 461 | 8,638 / 26,166 | 4.9 / 15.0 | 3.3 / 25.2 | 0.1 / 0.2 |
| 24 | 4 | contrast 5-6 | 4-8 (14/30) | 30/30 | 722 / 9,394 | 100 / 922 | 0.8 / 4.2 | 6 / 60 | 920 / 10,044 | 1.2 / 8.5 | 2.0 / 11.1 | 0.0 / 0.1 |
| 36 | 6 | lead 13-15 | 11-17 (20/30) | 28/30 | 3,445 / 42,512 | 1,556 / 8,708 | 3.3 / 21.1 | 338 / 2,136 | 111,458 / 676,514 | 55.1 / 323.8 | 16.9 / 141.4 | 0.2 / 2.1 |
| 36 | 6 | contrast 8-10 | 7-12 (21/30) | 30/30 | 1,830 / 49,103 | 651 / 8,938 | 2.3 / 26.8 | 35 / 240 | 11,600 / 86,717 | 8.4 / 66.9 | 7.3 / 111.2 | 0.1 / 1.4 |
| 48 | 8 | lead 17-20 | 15-21 (22/30) | 27/30 | 20,704 / 92,503 | 5,726 / 45,789 | 13.8 / 55.5 | 1,492 / 46,513 | 1,398,481 / 19,218,078 | 734.2 / 10,245.3 | 76.8 / 784.8 | 1.0 / 14.3 |
| 48 | 8 | contrast 11-14 | 10-16 (24/30) | 29/30 | 16,538 / 80,861 | 2,307 / 40,945 | 11.8 / 56.5 | 154 / 8,617 | 151,562 / 3,871,298 | 91.4 / 1,978.7 | 43.6 / 541.5 | 0.3 / 4.2 |
| 48 | 8 | lead 17-20, 200 instances | 14-22 (148/200) | 192/200 | 20,853 / 470,566 | 7,394 / 254,227 | 17.1 / 350.7 | 2,496 / 46,513 | 1,850,598 / 19,218,078 | 950.8 / 10,085.4 | 97.9 / 921.5 | 1.2 / 14.6 |

- `nodes to find`: every pass of `solve(inst)` up to the first cheapest set. `nodes to prove`: the rest of that pass,
  which ends with the cost proved cheapest and the ties counted. `solve ms`: the whole call.
- `near sets within 2%`, `nodes to list`, `solve with list ms`: `solve(inst, margin=cost // 50)`, the whole call.
- `check ms`: `check(inst)`. `check MB`: its peak traced memory (`tracemalloc`) in a second, untimed run.
- `unique`: draws whose cheapest set has no tie. In every one of the 380 runs above `solve` and `check` returned the
  same set, cost and tie count (the script asserts it).

The top cell needs no fallback: 48 measures and 8 figures are proved in 17 ms at the median and 0.35 s in the worst of
200 draws, and listed within 2% in 1 s at the median and 10 s in the worst. Sizes 40 and 44 were therefore not
measured. One size beyond the recipe, 60 measures and 10 figures with cheapest sets of 18-27 (20 draws): `solve` 89 ms
median, 0.37 s worst (714,000 nodes); `check` 0.77 s median, 19.9 s worst; near sets within 1% listed in 1.1 s median,
6.9 s worst.

## The margin is what costs

Listing at 48 measures, lead band, four draws (three at the smaller sizes):

| margin | near sets | nodes to list | seconds |
|---|---|---|---|
| 1% | 55-165 | 23,000-239,000 | 0.05-0.16 |
| 2% | 637-4,648 | 163,000-2,217,000 | 0.12-1.16 |
| 5% | 78,032 to more than 100,000 (list cut at `near_cap`) | 8.6 million to more than 60 million | 5.0-32.8, one draw stopped at 60 million nodes |

At 36 measures 5% gave 2,005-10,969 sets in 0.1-0.5 s, and at 24 measures 317-702 sets in 0.02-0.03 s. So the count of
sets within 5% that the recipe wants logged is cheap at levels 8 and 9, and at level 10 it is a count of "more than
100,000" that takes tens of seconds; a small `near_cap` makes it cheap, because the limit drops to the dearest set
kept each time the list is cut.

Suggested budgets, a few times the worst case seen (the search opens about 2 million nodes a second here):
`solve(inst, node_budget=2_000_000)`, about 1 s, against a worst first pass of under 725,000 nodes;
`solve(inst, margin, node_budget=100_000_000)` for a 2% list, about 50 s, against a worst of 19 million; and
`check(inst, node_budget=5_000_000)`. The budget of `check` counts table entries made over all steps and passes
(the worst of 12 draws was 323,000, in 0.46 s), so it also caps the largest table and with it the memory.

## What was tried

All at 48 measures, 8 figures, lead band, unless stated.

| Change | Measured | Kept |
|---|---|---|
| Floor per figure, each measure's cost charged to its two figures in proportion to its two amounts | gap to the cheapest cost at the start 1.3-3.3% (4 draws); with the cost split in half the gap is 11-14% | yes, in both functions |
| Measures in order of cost per unit of effect (the recipe's order) against figure by figure | 9 draws (6 contrast, 3 lead), `solve` with a 2% list: 47.6 s against 2.0 s in total; 20 draws at 36 measures (both bands): 5.7 s against 0.8 s | figure by figure |
| Which figure first: as numbered, fewest measures first, fewest measures not yet placed first | 8 draws, nodes to list: 22.7, 11.6, 9.2 million; nodes of the first pass 328,000, 213,000, 176,000 (measured with the tuning below switched on) | fewest not yet placed |
| Limit of the first pass starts at the floor and rises by 1/1600, 1/400, 1/100, 1/50, 1/25, 1/12 of it | 20 draws, first pass in total: 1,555, 591, 435, 543, 728, 1,481 ms | 1/100; no greedy seed is needed |
| Tuning the split of each cost for the highest floor (30 subgradient rounds) | start gap down to 0.5-1.0%, but 20 draws: first pass 773 ms against 435 ms, list within 2% 15.0 s against 21.6 s | no: slower for every call without a margin |
| Remembering, per position and amounts missing, the floor a finished subtree proved | 4 draws, nodes to list down 21-46%; seconds 2.53, 0.27, 2.57, 0.93 with it against 2.98, 0.25, 2.14, 0.84 without | no |
| `check` with no cost ceiling | 36 measures 0.1-3.4 s; 48 measures stopped at 30 million entries and 3.9 GB | no |
| `check` with the cost split in half against in proportion | 8 draws: one over 40 million entries, against a median of 87,000 and a worst of 378,000 | in proportion |
| `check` ceiling rising by 1/50, 1/100, 1/200, 1/400 | 12 draws: 9.8, 3.6, 2.3, 1.9 s in total; largest table 314,000, 68,000, 33,000, 15,000 entries | 1/400 |

## Checks beyond the tests

Run once, by hand, with no disagreement:

- full enumeration of all subsets at 20, 21 and 22 measures (8 instances, 3-6 figures, margins of 2% to 10%): cost,
  ties, cheapest set and the whole near list of `solve`; cost, ties and set of `check`;
- the first committed `solve` (commit eeee8ca: cost-per-effect order, one fixed limit step) against the present one on
  49 instances of 24, 36 and 48 measures: identical near lists within 2%;
- the first committed `check` (no cost ceiling, so no floor at all) against the present `solve` and `check` on 99
  instances of 24 to 40 measures and 4 to 6 figures (one more skipped: over 30 million entries).

## The cheapest set is smaller than the reference set

With needs taken from a reference set of size s (30 draws per size, sizes from the bottom of each band to two above
its top), the cheapest set had exactly s measures in 9-17 of 30 draws at 24 measures and in 2-8 of 30 at 48 in the
lead band, and otherwise 1 to 3 fewer (once in 180 draws at 48 measures, 1 more). In the contrast band it had s
measures more often: 18-25 of 30 at 24 measures, 4-20 of 30 at 48. It was unique in 28 to 30 of 30 draws at every
size. To land in a lead band, draw the reference set about one measure above it.
