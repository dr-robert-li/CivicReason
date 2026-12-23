# Experimental history, first commit to v0.5.0 (13 to 23 December 2026)

**These entries were written after the event, on 23 December 2026**, from stored result rows, the git log, the changelog, the specification, run scripts and the
working notes of the time. They are not a plan that was followed. Where a rule or target was set before its results, the entry
says so and names the dated source. Everywhere else, read the rule as written afterwards. These are calibration runs and not results of the benchmark.

How to read them:

- [R] marks a figure recomputed for this history from stored rows or stored outputs. [S] marks a figure as reported in the source named, not confirmed from rows.
- Scores run from 0 to 100. Unless an entry says otherwise they follow the scorer: a mirrored pair takes the lower of its two copies, a scenario is the mean of its
  questions, a cell is the mean of its scenarios, and a tier is the mean of its types. Failed requests are left out. Cut replies count as 0.
- "Cell" means one module or question type at one level. "Mid anchor" and the like are defined in H26.
- `runs/`, `reports/` and `research_notes/` are named as sources and are not in this repository. [files.csv](../files.csv) lists the result files with their hashes,
  apart from those named under the gaps below. Commit numbers are of this repository.
- "The maintainer" is the person who decides. Much of the work, this history included, was done by AI agents under the maintainer's direction, among them models of
  the Claude family, one of which is also an anchor.

## Entries

| Entry | Date | Question or problem | Outcome |
|---|---|---|---|
| **[First drafts](01-first-drafts.md)** | | | |
| H1 | 13 Dec | can items with computed answers test civic reasoning? | draft 0.1: eight modules, five levels |
| H2 | 13 Dec | no item holds a conflict between parties | draft 0.2: the Dilemmas tier, 13 types |
| H3 | 13 Dec | some answers score without reasoning | partial credit measured from a reference; tested bounds |
| H4 | 14 Dec | words and figures of a lever disagree | directions from a table, one in six reversed |
| **[Upper levels and search](02-upper-levels-and-search.md)** | | | |
| H5 | 14 Dec | level 5 does not separate strong models | levels 6 and 7: more rules did not help |
| H6 | 14 Dec | can a best choice be made hard? | first search too easy, dropped the same day |
| H7 | 14 Dec | is there a search whose size sets its difficulty? | covering search: 81, 46, 18 at medium effort |
| H8 | 14-15 Dec | the types' own questions got easier at level 8 | enlarged, with four item faults fixed; no fall for a strong model |
| H9 | 15 Dec | does the search behave the same in a scenario? | no difference seen on one strong model; v0.3.0 |
| **[Protocol, pilot, anchors](03-protocol-and-pilot.md)** | | | |
| H10 | 14 Dec | the output cap decides scores | 32,000 to 64,000; the 95 percent rule |
| H11 | 16 Dec | how many local requests at once? | 8 times the speed at 16 |
| H12 | 18 Dec | where do levels 1 to 5 stop separating models? | pilot leaderboard, 17 models, one scenario a cell |
| H13 | 19 Dec | which models should be anchors? | Llama 3.3 70B kept, unpinned; temperature and effort found misreported |
| H14 | 20 Dec | one cap binds one model only | each model at its own limit; effort a label |
| **[Duplicates and sample size](04-duplicates-and-sample-size.md)** | | | |
| H15 | 19 Dec | do seeds repeat items? | no equal prompt in 28,056 scenarios of draft 0.3 |
| H16 | 19 Dec | how many scenarios a cell? | four advised; printed intervals too narrow, fixed only after v0.5.0 |
| H17 | 19-20 Dec | do the archetype directions make sense? | 11 turned, 194 flags still open |
| H18 | 19-21 Dec | does a 2024 model score at level 1? | yes; levels 1 and 2 looked level |
| H19 | 20-21 Dec | do levels 1 to 3 fall, and at what sample? | yes; six a cell; the published table is too favourable |
| **[Effort and search size](05-effort-and-search-size.md)** | | | |
| H20 | 19 Dec | does 64,000 bind on a second model? | yes, on 4 of 8 |
| H21 | 19-20 Dec | do sizes set at medium effort hold at high? | no: 92, 92, 54 |
| H22 | 20-22 Dec | which menus bring the search back on target? | 42, 54, 72 measures: 75, 45, 23 |
| **[Composition and curves](06-composition-and-curves.md)** | | | |
| H23 | 21 Dec | `tradeoff` levels 1 and 2 too hard for weak models | 16 and 27 packages |
| H24 | 22 Dec | what if composition never changes? | adopted; own questions never fail a strong model |
| H25 | 22 Dec | a correct `knot` route scored 0 | scorer fixed |
| H26 | 22 Dec | what should the curve be? | bands for three anchors |
| H27 | 22 Dec | do `search` and `tradeoff` follow the bands? | mostly; v0.4.0 |
| H28 | 22-23 Dec | should types carry the search as second question? | no; undone after a day |
| **[The eight stated dilemmas](07-stated-dilemmas.md)** | | | |
| H29 | 22 Dec | which dilemmas have room at the top? | nine candidates and two reserves |
| H30 | 22-23 Dec | which make a strong model fail? | eight kept, five candidates rejected or replaced |
| H31 | 23 Dec | do small versions leave weak models a score? | yes |
| H32 | 23 Dec | rows that follow the bands | four rounds; set-aside seeds were used once to choose |
| H33 | 23 Dec | faults in items and scoring | wording, guessing and a test repaired |
| H34 | 23 Dec | do the top rows hold for a second strong model? | 6 of 22 at level 10; incomplete |

## What was used both to choose and to judge

| Setting | Chosen on | Quoted from |
|---|---|---|
| band of the first covering search (H7) | stage 1, 17 items a level | stage 2, new items |
| larger menus of the search (H22) | seed 9100 | seed 9100; later six new items a level (H27) |
| `tradeoff` levels 1 and 2 of draft 0.3 (H23) | seeds 201 to 224 | the same |
| rows of `search` and `tradeoff` of draft 0.4 (H27) | seeds from 501 | the same |
| stated dilemmas, changed last (H32) | seeds 501 to 509 and 511 to 516 | seeds 521 to 526 |
| stated dilemmas, all other rows (H32) | seeds 501 to 509 | seeds 511 to 516, on which it was also decided to leave them |
| the choice of the eight types (H30) | Claude Opus 5.6 | the same model is their high anchor; a second model on 40 answers (H34) |

## Gaps in the record

What cannot be reconstructed:

- All model rows and replies from before 19 December: the pilots of levels 5 to 10, both stages of the covering search, the in-scenario search, the table-reading probe and every
  row of the pilot leaderboard. `runs/freeze/power.txt` and `power.json` are what is left of them here. The files were kept elsewhere, and
  whether they still exist was not checked.
- The medium-effort run that the high-effort run of H21 is compared with. Only its scores are left.
- The rows behind the speed measurement of H11.
- The rule said to have chosen the search bands before stage 2 (H7). No dated copy was found.
- The outputs of the key checks on the stated dilemmas (240 timed cases, the full listing at levels 1 to 5), and of the 12,000 random answers (H33).
- The precision at which hosted open models were served, from 20 December on. Rows name the provider and not the precision.
- Why Seed-OSS-36B-Instruct and Xing4.0-29B-A4B were stopped in the pilot, and why secession with shared life support was never drawn.
- No human has answered the items. No person has been recorded as reading the archetype table for a second time.

Files that are stored and not in [files.csv](../files.csv): the prototype answers of H30, `runs/frontier/opus-top.jsonl`, `opus-top2.jsonl`, `opus-big1.jsonl` and `opus-dense1.jsonl` to
`opus-dense10.jsonl` (no 7), with `opus-dense10-linear.jsonl`. They use another row format, without the hash of the prompt. Their cases are in
`runs/frontier/top.jsonl`, `top2.jsonl`, `big1.jsonl` and `dense*.jsonl`.

Claims in the documents that the rows do not confirm, or not as written:

| Claim | Where | What was found |
|---|---|---|
| A fall of 10 points shows as under 5 in 22, 11 and 4% of draws of 2, 4 and 6 scenarios | specification, changelog, [running.md](../../running.md) | 26, 16 and 8% by the scorer's own rule (H19); 27, 17 and 9 in a second set of draws, which the documents now give |
| The Dilemmas tier fell 51, 41, 32 | changelog 0.3 | 48.5, 39.4, 30.5 by the scorer's rule (H19) |
| Levels 1 and 2 were level, 54 and 52 | changelog 0.3 | 52.1 and 46.3 by the scorer's rule (H18) |
| Level 5 to 7 of the strong model: 97, 84, 89 and 89, 85, 88; Foundations 8 to 10: 72, 78, 56 | changelog 0.3 | 96, 81, 87 and 88, 83, 87; 69, 75, 50 in `power.txt`. The cause is not recorded. The same difference of averaging would explain the direction (H5, H6) |
| `tradeoff` level 1 after the change: 35 | changelog 0.3 | 38 with failed requests left out (H23) |
| "fresh seeds" for `search` and `tradeoff` | changelog 0.4, specification | rows were tuned on those same seeds (H27) |
| The lead-in sentence raised level 1 from 29 to 75 | changelog 0.4 | 29 is by request and 75 by item; by item it is 17 to 75, on 6 and 8 items (H27) |
| Quoted seeds "took no part in choosing the rows" | specification 0.5 | exact for 521 to 526 only (H32) |
| The mid anchor scored 61 at level 5 | specification 0.5 | 60 if the one time-out counts as 0, as the scorer has it (H32) |
| Directions "have not been reviewed by a second reader" | specification, known limits | an AI agent did a second reading on 19 December, with 194 flags open (H17) |
| Two models not separable if the interval of their difference includes zero | specification | the interval is too narrow at few scenarios: 18% false separations at two, 8% at four, by simulation (H16) |

Confirmed from rows, for the record: the high-effort search figures 92, 92, 54 and 75, 45, 23; every figure of the known limits of the specification for `search`, for the package question
of `tradeoff` and for the stated dilemmas, apart from the one above; the counts of cells in, near and off band for both; 10 of 15 `knot` routes; and 6 of 22 for the last check.
