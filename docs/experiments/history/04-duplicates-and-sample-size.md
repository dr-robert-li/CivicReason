# Duplicates, sample size and a second reading (19 to 21 December 2026)

Part of the [history](README.md). [R] marks a figure recomputed from stored rows, [S] a figure as reported in the source named.

## H15. Do two seeds give the same item? (2026-12-19)

- Question: how often do fresh seeds repeat a text, a structure or an answer?
- Run, offline: `runs/freeze/dups.py` on the code of draft 0.3, over 300 seeds a cell at levels 1 to 3, 100 at levels 4 to 7 and 12 at levels
  8 to 10. A "skeleton" is the prompt with digits and names masked. Two prompts are near if their sets of five-word runs overlap by 0.8 or more.
- Found [R, from `runs/freeze/dups_*.json`]:

  | Levels | Scenarios | Failed to generate | Same prompt | Same skeleton | Near pairs | Largest overlap |
  |---|---:|---:|---:|---:|---:|---:|
  | 1 to 3 | 18,900 | 0 | 0 | 840 | 9 | 0.824 |
  | 4 to 7 | 8,400 | 0 | 0 | 0 | 0 | 0.682 |
  | 8 to 10 | 756 | 0 | 0 | 0 | 0 | 0.361 |

  Most repeated skeletons are in `social_choice` at levels 1 to 3 (746 of 840). Answers do repeat at level 1, where few exist: the most
  frequent case is `impossible`, with 202 repeats in 300 seeds.
- Also found, as a design note that is not in the public documents: `procedure` and `evenhanded` take their outcome from the remainder of the
  seed, so a small set of seeds may never score some outcomes. Seeds 101 and 102 never score "enacted" in `procedure` from level 3 up.
- Not shown: the check predates `search` and the eight stated dilemmas. Those did repeat texts at their lowest levels, found on 23 December
  (H32). No check of that kind is stored for draft 0.5.

## H16. First power calculation: four scenarios a cell (2026-12-19)

- Question: how many scenarios per module and level are needed to separate models, and to separate neighbouring levels?
- Run, offline: `runs/freeze/power.py` on the pilot rows, with the result in `runs/freeze/power.txt`. The variance came mostly from files with one
  scenario a cell, where difficulty of a module and of a scenario cannot be told apart. One model had five.
- Found [S: `power.txt`; a model fitted to pilots, not a measurement]:
  - The headline of a middling model has a half-width of 1.9 points at two scenarios a cell, 1.3 at four and 1.1 at six.
  - A step of 20 points between neighbouring levels shows (80% power) from four scenarios in both tiers. A step of 15 needs six in Dilemmas
    and seven in Foundations.
  - Two models 5 points apart on the headline need two or three. A single cell has a half-width of 26 points at six, so it is never a score to compare.
- **Found, a fault in the printed intervals.** The scorer resamples the n scenarios inside each cell, which yields (n-1)/n of the variance. With one
  scenario the headline interval has no width. In a simulation through the scorer's own comparison, two equal models were called
  separable in 18% of 300 draws at n = 2, 8% of 300 at n = 4 and 4% of 150 at n = 8, where 5% is meant.
- Decided: the calculation recommended four. H19 replaced it. **The interval fault was not fixed** by v0.5.0 (it was on 24 December): the resampling in `civicreason/score.py`
  at v0.5.0 is the same, and neither the specification nor [scoring.md](../../scoring.md) mentions it. At six scenarios the printed headline interval is about 9%
  too narrow by the same formula.

## H17. A second reading of the archetype table (2026-12-19 to 20)

- Question: do the directions "helps" and "hurts" of 104 archetypes agree with the roles they belong to?
- Done: a second reader, which was an AI agent and not a person, read the 4,160 cells of the table and raised 202 flags. Every flag that was not acted on is in
  `runs/freeze/archetype_adjudication.md`: 130 on directions, 32 on ambiguous wording and 32 on wording that takes a side.
- Found: two archetypes named "sunset review" as a lever of their own although it is also a spare lever of every archetype, so
  two options of one item could read the same.
- Decided: that lever was renamed and may not occur twice, and eleven directions that contradicted the role's own stated want
  or fear were turned (`bb72c05`). Nine samples were made again.
- Left open: the 194 other flags have no ruling. The specification still says that the directions "have not been reviewed by a second reader", which
  is true of a person and disagrees with the changelog.
- Not shown: whether any flagged cell affects a score. Items state their effects in figures, so the keys do not depend on it.

## H18. A local reference run of Llama 3.3 70B (2026-12-19 to 21)

- Question: does the lowest level hold a typical 2024 model above zero, at a known precision?
- Run: Llama 3.3 70B Instruct as an 8-bit file (Q8_0) under llama.cpp; 8,000 output tokens, two requests at once; both tiers; seeds 101 to 103 at
  levels 1 and 2, seed 101 alone at level 3. `runs/local/llama-3.3-70b-q8.jsonl`: 350 answers, one without a usable answer.
- Found [R]. The first row is the scorer's rule, in which a mirrored pair takes the lower of its two copies. The second counts every
  request alike, and it is the one the changelog quotes ("54 and 52"):

  | Tier | How averaged | Level 1 | Level 2 | Level 3 |
  |---|---|---:|---:|---:|
  | Dilemmas | scorer's rule | 52.1 | 46.3 | 26.8 |
  | Dilemmas | each request alike | 54.0 | 51.8 | 28.7 |
  | Foundations | scorer's rule | 70.8 | 51.9 | 19.9 |
  | Foundations | each request alike | 71.9 | 54.5 | 19.9 |

- Read at the time: Dilemmas levels 1 and 2 are level with each other. That led to H19. **Under the scorer's own rule the gap was 6 points, not 2**, still well
  inside the noise of three scenarios.
- Went wrong: the machine paused for heat, and a memory guard stopped the server once.
- Not shown: Q8 against hosted precision. The hosted runs used other seeds.

## H19. Twelve scenarios, and the choice of six (2026-12-20 to 21)

- Question: do Dilemmas levels 1, 2 and 3 fall, and how many scenarios does it take to see it?
- Run: Llama 3.3 70B, hosted, six providers, 8,000 output tokens; 13 types, levels 1 to 3, seeds 201 to 212; 1,120 requests, 1.18 USD.
  `runs/l12/hosted-llama-d123.jsonl` and `hosted-llama-d123-b.jsonl`. `play` at level 3 has 8 of 12 seeds, because the cost limit stopped the run.
- Found [R]:

  | | Level 1 | Level 2 | Level 3 | Step 1 to 2 (95%) | Step 2 to 3 (95%) |
  |---|---:|---:|---:|---|---|
  | each request alike (quoted in the changelog and [running.md](../../running.md)) | 50.9 | 41.1 | 32.1 | -9.8 (-14.8 to -4.7) | -8.9 (-13.8 to -4.1) |
  | scorer's rule | 48.5 | 39.4 | 30.5 | -9.1 (-14.5 to -3.6) | -8.9 (-13.9 to -4.0) |

- Found, drawing k of the twelve scenarios again 4,000 times, step from level 1 to 2 [R]:

  | k | Shows as under 5 points, as published | the same by the scorer's rule | Flat or a rise, as published | by the scorer's rule |
  |---:|---:|---:|---:|---:|
  | 2 | 22% | 26% | 5% | 8.5% |
  | 3 | 16% | 22% | 2% | 4% |
  | 4 | 11% | 16% | 0.4% | 1.4% |
  | 6 | 4% | 8% | under 0.1% | under 0.1% |
  | 8 | 0.5% | 2% | under 0.1% | under 0.1% |

- **The published table is too favourable**, because `runs/l12/power.py` averages requests and does not take the lower copy of a pair. The choice of six
  survives: a fall of this size never showed as a rise at six in 4,000 draws. Its miss rate is 8%, not 4%.
- Tested and rejected: that a fault in the wording explained the flat levels of H18. Prompts, keys and level tables were checked and left.
- Decided by the maintainer: six scenarios a cell, 2,520 items in 2,924 requests (`18e2f84`). The present seeds are placeholders.
- Checked: the code at `18e2f84` makes all 1,120 prompts again with the stored hashes, and 220 of the 224 Dilemmas prompts of H18 [R]. The other four are
  from before the archetype edits of H17.
- Not shown: one model, one tier, three levels. Drawing from twelve understates the spread. The figures say nothing about Foundations or about a single type.
