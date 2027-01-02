# Experiment log

What was run while the benchmark was built, why, what was found and what was decided, kept so that a paper can be written
from it. These are calibration runs and not results of the benchmark. Failures and changes of mind stay in.

| Entry | Question | Status |
|---|---|---|
| [history/](history/) | everything from the first commit to v0.5.0 | written afterwards |
| [E0](top-levels/E0-top-levels-saturated.md) | do the top levels have room above the strongest models? | no: 13 of 22 Dilemmas types are answered nearly every time |
| [E1](calibration/E1-stated-dilemmas.md) | can rows for the eight stated dilemmas follow the target bands? | done, with misses |
| [E2](calibration/E2-fall-at-level-7.md) | is the fall at level 7 the benchmark's or one model's? | that model's; the rows are left |
| [E3](calibration/E3-weak-models-lowest-levels.md) | is `rescue` too hard at the lowest levels? | yes for small models, for one insight they lack; left |
| [E4](top-levels/E4-many-yes-no-levers.md) | do many yes/no levers keep the scenario types hard? | no, dropped |
| [E5](top-levels/E5-border-three-states.md) | do three states make `border` hard? | dropped |
| [E6](top-levels/E6-levels-cleared.md) | does a count of levels cleared hold up as the headline? | yes: all three rules met on ten configurations |
| [E7](top-levels/E7-room-above-level-10.md) | can the stated dilemmas grow past level 10? | little room with the present solvers |
| [E8](top-levels/E8-core-and-frontier.md) | one count or two, and does time belong in it? | two counts; tokens beside them, no time |
| [E9](calibration/E9-full-baseline.md) | how do models do on the whole benchmark? | complete: ten configurations from 1.05 to 9.69 levels, 42 of 45 pairs told apart; chart by level |
| [E10](top-levels/E10-depth-and-breadth.md) | do levels 8 to 10 get deeper, or only larger? | mostly larger; depth to be added and tested |
| [E11](top-levels/E11-does-depth-count.md) | is a deeper case harder than a larger one? | not with these rules: 78% right without, 83% with |
| [E12](top-levels/E12-worst-case.md) | is an answer that must hold in the worst case harder, at the same size? | no: 98% right without, 93% with, replies three times as long |
| [E13](top-levels/E13-missing-facts.md) | can the engine score decisions made with missing facts? | the scoring works and tells Haiku from Opus; no room above Opus (100) |
| [E14](top-levels/E14-orders.md) | are consequences of consequences harder than the same amount of work? | not shown (6 points, range -1 to 13); Opus has 100 at order 4 |
| [E15](top-levels/E15-hidden-aims.md) | is a case harder when the aims of the others are hidden, in layers? | told from hidden 23 points, all of it Haiku, which gave up; Opus high has 100 at every layer. The search for depth stops |
| [E16](draft-0.6/E16-design.md) | Draft 0.6: a shared world with hidden, linked and shifting aims, dishonest messages, laws that respond and tipping points, for all 13 scenario types; six levels as the working assumption | pilot of four types meets its rules: scores fall, settings are 63 points apart, 1.9% of replies cut. Opus stays above 98: hidden aims cost it 0.3 to 1.6 points, so no claim of depth |
| [E17](draft-0.6/E17-calibration.md) | Calibration of the 30 types and the number of levels, on two sets of cases; live play | six levels stay: five, chosen on set A, did not hold on set B. Six types reworked, `play` still does not fit; live play stays apart. The two sets agree within 2 points for nine of ten settings |
| [E18](draft-0.6/E18-frontier-entry.md) | Which of nine types may go on past the last level | Five on the list, provisionally; two candidates; `search` and `colonies` off |
| [E19](before-1.0/E19-play-again.md) | Can `play` be made to fit the output limit? | Yes: two deeds open to each party in place of three; 2.8% of the Claude replies cut in the test (was 17 to 19%), 7% at points 5 to 11 with the pilot added, mostly Sonnet at high effort. Strong settings are near 100 on it |
| [E20](before-1.0/E20-frontier-again.md) | Does the Frontier list hold on 16 scenarios a cell? | In part: `slots` and `worlds` stay, `claims` and `launch` come on, `border`, `rescue` and `copies` go back to candidates |
| [E21](before-1.0/E21-two-readers.md) | Do 100 questions read in one way only? Two readers: GPT-6.3 Astra, then the maintainer | Astra has read all 100: 40 clear, 12 clumsy, 48 ambiguous, half of these through three sentences the scenario types share. The maintainer accepted 25 new wordings; no answer changed. Of 66 new questions 8 were ambiguous (12%); ten more wordings were accepted, again without a change to an answer. Closed |
| [E22](before-1.0/E22-harder-not-longer.md) | Can the top of the scenario types be made harder without being longer? | Harder, yes: Opus averages 67 on what it finishes. But Sonnet and Fable at high effort are cut on 25 of 32, so it does not go in |
| [E23](before-1.0/E23-finished-is-finished.md) | Does the 95% rule for cut replies do any good? | No: it caught no reply that was really cut and set 47 finished ones to 0. It is dropped, the 47 are scored; no rank changes |
| [E24](before-1.0/E24-full-size.md) | Does the benchmark run at its full size, and are six scenarios a cell enough? | Yes, both: 1,526 requests a setting without an error, all six rules met. Opus at low effort 5.74 (pilot 5.73), Granite 1.10 (1.14), ranges of 0.04 and 0.08 to either side. But the 13 scenario types hardly show the levels: Opus is near the top at every one, Granite near the floor |
| [E25](before-1.0/E25-levels-in-the-middle.md) | Do the scenario types show their levels for a setting of middling strength? | Hardly: Haiku at medium and high effort falls off a cliff of 70 points between levels 2 and 3 and is flat after it. Point 5 adds four difficulties at once; no other choice of the present points helps |
| [E26](before-1.0/E26-two-sets.md) | Are the public and the held-back set sound and alike? | Alike, and every scenario is sound. One easy question of `copies` is in both by chance, since a few types have only some thousands of questions at levels 1 and 2. Both sets stay |
| [E27](before-1.0/E27-a-smooth-climb.md) | Can the scenario types climb as smoothly as in draft 0.5? | so far yes: every setting whose replies are not cut off climbs without a cliff, and 44 of 45 pairs of settings are told apart; two local settings are still to finish with a larger limit |

## Rules for an entry

- Every entry from E0 on opens with the same record: question, dates, who was asked, when the rule was set, where the data are, outcome, and what
  is not shown. Question and outcome are those of the table above. The records were added on 2027-01-02 from the entries; the text below them was
  not changed, apart from the form of the titles. A test checks the form. The entries under [history/](history/) have a form of their own, described there.
- Written before the results are looked at: the question, what is run (models, effort, levels, seeds, code) and the rule by
  which the result will be read. A rule written afterwards is marked so.
- Added afterwards: the figures with their numbers of cases, the decision, and what the run does not show.
- Seeds used to choose a setting are never quoted as evidence for it.

## The data

Raw rows and full replies (`runs/`) are not in this repository; a private copy is kept outside it. [files.csv](files.csv) lists
every result file with its model, effort, levels, seeds and hash. Each row holds the hash of its prompt, and prompts can be made
again from the module, level, seed and commit.

Every row in the result files has the same fields, with these differences:

- `point`, the step of the dial, came with draft 0.6; rows from before have `level` alone.
- `concurrency` is missing where requests went through a batch endpoint (681 rows, which have `batch`) and in 319 early rows; `unsupported` in two files of draft 0.3.
- `pair` and `canon` are there only for questions asked in two wordings, `error` only after a failed request, `rescored` and `recapped` only where a
  row was scored again (91 rows; the old outcome and score are kept inside).
- `spec_version` is the version of the benchmark the code started from. Trials such as E22 and E27 changed the code and still say 0.6; their folder tells them apart.
