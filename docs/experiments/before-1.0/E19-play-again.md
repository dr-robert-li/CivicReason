# E19: `play` made to fit

| Record | |
|---|---|
| Question | Can `play` be made to fit the output limit? |
| Dates | 2026-12-30 |
| Asked | Claude Opus 5.6 and Sonnet 5.6 at high and low effort, Fable 5.2 high, Haiku 5.5 low; Granite 4.1 8B, Gemma 4 26B with and without thinking, Qwen4 35B |
| Rule set | before any result |
| Data | `runs/e19/` |
| Outcome | Yes: two deeds open to each party in place of three; 2.8% of the Claude replies cut in the test (was 17 to 19%), 7% at points 5 to 11 with the pilot added, mostly Sonnet at high effort. Strong settings are near 100 on it |
| Not shown | that `play` is hard for strong settings: with the cuts gone they are near 100 |

Written on 2026-12-30 before any case was made or any model asked.

## Why again

[E17](../draft-0.6/E17-calibration.md) laid down that `play` is reworked once and then reported as it is. It was reported: 17 to 19% of the replies of the Claude settings are cut
at 128,000 tokens, where under 10% was asked for. A low score on it can mean a reply that ran out of tokens. Before the freeze this was put to the maintainer, who chose one more
rework and one more test over freezing it so. This is a change of the earlier rule and is marked as one.

What the answers of E17 show (`runs/d06/e19_look.py`; tokens and cuts, all from the sets already read):

- Every cut reply is from Sonnet 5.6 or Fable 5.2, from point 5 up. Up to point 4 none takes more than 57,000 tokens.
- On the same points and records the other scenario types take about 55,000 tokens on average over the Claude settings, `play` about 75,000. The record is the same, so what is too much is the
  part that is its own: three deeds open to each of three parties make 27 outcomes, weighed for each measure, event and set of aims.
- In E17 the size was chosen by the tokens of Opus at low effort. Opus needs far fewer than Sonnet and Fable, so that did not show the problem. Here it is chosen by the two settings that are cut.

## The change

Only volume is taken out, from point 5 up, no ingredient. Points 1 to 4 stay. Three sizes, each smaller than the one before:

| Size | Deeds open to each party | Outcomes | Measures at most | Situations asked in part 2 |
|---|---:|---:|---:|---:|
| now | 3 | 27 | 4 | 2 |
| A | 2 | 8 | 4 | 2 |
| B | 2 | 8 | 3 | 2 |
| C | 2 | 8 | 3 | 1 |

One mistake is put right with it: the worth of an even guess at an outcome was 1 in 28 at every point, which is right only for 27 outcomes and "none". It becomes one in the number of
outcomes and one. This touches the partial credit at points 1 and 2, where two deeds are open.

**Choosing the size.** Points 5, 7, 9 and 11, seeds 8601 and 8602, all three sizes, Sonnet 5.6 and Fable 5.2 at high effort: 16 replies a size. The largest size with at most 3 of 16 replies cut is
taken. A and B make the same cases at points 9 and 11, where there are three measures already; these are asked once and count for both. Scores are not read in choosing. If none has, the change is dropped and `play` stays as it is, reported as not fitting. The seeds are not used again.

## The test

All 11 points on seeds 7421, 7422 and 7423, all ten settings, Claude at 128,000 output tokens and the local models at 32,000. The rules for a type are those of E17, applied to these cases alone:

1. **Falls.** Over the settings at 10 to 90 on the type, points 9 to 11 at least 15 below points 1 to 3.
2. **Fits.** Under 10% of the replies of the six Claude settings cut, over the 11 points. Listed beside it: the share cut over points 5 to 11 alone, and points where a setting has more than half cut.
3. **Floors.** Not every setting under 10 at level 1.
4. The tests of the code: solver against checker and against the reader of the text, and simple methods below the marks that `tests/` sets.

If 1 and 2 are met the new size goes in, and the changed points of set B (seed 7201) are asked again so that the pilot leaderboard shows the benchmark as it is. If 2 fails again the smaller size still
goes in when it is cut less than now, is reported as not fitting, and there is no third rework. If 1 fails the change is dropped.

## The size chosen (2026-12-30)

| Size | Sonnet 5.6 high, cut | Fable 5.2 high, cut | Both |
|---|---:|---:|---:|
| **A** | 1 of 9 | 0 of 9 | **1 of 18** |
| B | 3 of 9 | 1 of 9 | 4 of 18 |
| C | 3 of 9 | 0 of 8 | 3 of 17, one still open |

Size A is the largest with at most 3 cut and is taken; what is still open on C cannot change that. (Mirrored copies make 18 replies of 8 scenarios; the mark of 3 was kept.) B and C are not worse because they are smaller: the counts are small, and replies
of 90,000 to 128,000 tokens lie close to the limit on all three. The replies of Sonnet at size A took 90,000 to 128,000 tokens, those of Fable 70,000 to 114,000. So the margin is thin, and the test may still fail.

**Cases of the test**, made before any model saw one: all 11 points, seeds 7421 to 7423, 33 scenarios, 36 items, `runs/e19/test.pkl`, sha256 `05a63ae6bc168b1066b61854dafdc7c35cdb12249ffc9c7bfb625b318df7f425`. Without models: solver and checker agree on 220 of 220 other
fresh scenarios (seeds 8621 to 8640), and random answers, doing nothing and the greedy method earn 0 at every point.

## The Claude half of the test (2026-12-30, the local models are still being asked)

**Rule 2 is met.** 8 of 216 replies of the six Claude settings are cut, 3.7% (over points 5 to 11 alone: 8 of 144, 5.6%). Seven of the eight are from Sonnet at high effort, one from Fable. Sonnet at high effort has more than half cut at one point, 8.
Rule 1 is read when all ten settings are in (`runs/e19/result.py`).

**What this shows beside the rules** (`runs/e19/ceiling.py`, looked at after the fact, no rule behind it). With the cuts gone, the five settings above Haiku earn 99.7 on `play` at points 9 to 11: its hardest questions are no longer hard for them.
That is not the doing of the smaller size. On the old one their finished replies earned 100 as well, and it is the same on all 13 scenario types (sets A and B of E17, points 9 to 11, those five settings):

| | Replies | Cut | Finished | Mean of the finished |
|---|---:|---:|---:|---:|
| 13 scenario types | 470 | 101 | 369 | 99.5 |
| 9 types that state everything (`search` and the stated dilemmas, set B) | 90 | 14 | 76 | 28.9 |

- For these five settings the falls that E17 found on the scenario types come from replies cut at 128,000 tokens and hardly at all from wrong answers. Opus, which is never cut there, does not fall. E17 said where the points are lost; it did not say that this leaves
  the upper points of these types without any power to tell strong models apart.
- The types do tell Haiku and the local models from the strong ones, and from one another.
- What the 101 cut replies would have said is not known.
- Taking out cuts, as here, is right and makes this plainer: it raises Sonnet and Fable and lowers nobody. What to do about it is a question for the maintainer before 1.0.

## The verdict (2026-12-30, all ten settings)

360 replies, no request errors. **All four rules are met; size A goes in.**

| Setting | Mean, all points | Points 1 to 3 | Points 9 to 11 | Cut, of 36 |
|---|---:|---:|---:|---:|
| Opus 5.6 low | 100.0 | 100.0 | 100.0 | 0 |
| Opus 5.6 high | 99.8 | 99.2 | 100.0 | 0 |
| Sonnet 5.6 low | 99.6 | 100.0 | 100.0 | 0 |
| Fable 5.2 high | 97.0 | 100.0 | 100.0 | 1 |
| Sonnet 5.6 high † | 78.4 | 100.0 | 98.6 | 7 |
| Haiku 5.5 low † | 24.0 | 67.5 | 3.3 | 0 |
| Granite 4.1 8B † | 10.7 | 22.9 | 3.4 | 0 |
| Gemma 4, no thinking | 3.9 | 13.7 | 0.0 | 10 |
| Gemma 4, thinking | 1.9 | 1.4 | 0.0 | 28 |
| Qwen4 35B | 0.0 | 0.0 | 0.0 | 36 |

- **Falls:** over the three settings at 10 to 90 (†), from 63.5 to 35.1, by 28.4 (15 asked). The fall is Haiku's and Granite's. Sonnet at high effort is in the band only because replies at points 5 to 8 were cut, and it does not fall.
- **Fits:** 8 of 216 Claude replies cut, 3.7%.
- **Floors:** level 1 is far from the floor: five settings have 100.
- `play` now tells Haiku, Granite and the rest from the strong settings, and does not tell the strong settings apart except by cut replies.
- Every reply of Qwen4 and 28 of 36 of Gemma with thinking ran out at 32,000 tokens. Their marks say nothing about their reasoning on `play`.

**Next, as laid down:** points 5 to 11 of set B (seed 7201) are asked again with all ten settings. `runs/e19/changed.py` shows that these and no other questions of `play` differ from the stored ones, in the prompt or the right answer.
The new answers take the place of the old ones in the pilot leaderboard whatever they are.

## The pilot cells, Claude half (2026-12-30)

Replies cut at points 5 to 11, by size and set of cases:

| | Old size, set B | Old size, set A | New size, the test | New size, set B |
|---|---:|---:|---:|---:|
| Sonnet 5.6 high | 8 of 9 | 6 of 9 | 7 of 24 | 7 of 9 |
| Fable 5.2 high | 7 of 9 | 6 of 9 | 1 of 24 | 3 of 9 |
| Sonnet 5.6 low | 0 of 9 | 2 of 9 | 0 of 24 | 0 of 9 |
| Opus high, Opus low, Haiku | 0 of 27 | 0 of 27 | 0 of 72 | 0 of 27 |
| All six | 27.8% | 25.9% | 5.6% | **18.5%** |

- The test was read by its rule, on its own cases, and passed; the size stays. But set B is cut three times as often as the test, so the test was a lucky draw or set B is a hard one. The two together: 18 of 198 at points 5 to 11, 9.1%, just under the mark, against 27% before.
- The new size is clearly cut less than the old. It does not fit Sonnet at high effort: 14 of its 33 replies at these points are cut. The specification has to say so and not only "fits".

## The pilot cells, all ten settings (2026-12-30)

Mean over points 5 to 11 of set B, nine scenarios a setting, before and after:

| Setting | Old size | New size | Cut, old | Cut, new |
|---|---:|---:|---:|---:|
| Opus high, Opus low, Sonnet low | 100 | 100 | 0 of 27 | 0 of 27 |
| Fable 5.2 high | 22.2 | 66.7 | 7 of 9 | 3 of 9 |
| Sonnet 5.6 high | 11.1 | 22.2 | 8 of 9 | 7 of 9 |
| Haiku 5.5 low | 8.2 | 5.0 | 0 of 9 | 0 of 9 |
| Gemma 4, no thinking | 6.9 | 10.5 | 2 of 9 | 0 of 9 |
| Gemma 4, thinking | 0.0 | 4.4 | 8 of 9 | 4 of 9 |
| Granite 4.1 8B | 0.0 | 4.3 | 0 of 9 | 0 of 9 |
| Qwen4 35B | 0.0 | 0.0 | 9 of 9 | 9 of 9 |

In the pilot leaderboard the headline of Fable goes from 5.20 to 5.24 and that of Sonnet at high effort from 5.05 to 5.08; no other headline changes in its second decimal, no rank changes, and the same 41 of 45 pairs are told apart. Over the six levels `play` is now cut as often as `knot` and `agenda` (13.9% of the Claude replies each); before it was alone at the top with 19.4%.
Table and chart: `runs/d06/pilot.py` ([chart](E19-by-level.svg)); with `--old-play`, `runs/d06/cal.py` reads the old cells.

**Note of 2026-12-30:** replies that had finished with 95% or more of the limit used counted as cut when this was written. They have since been scored ([E23](E23-finished-is-finished.md)). In the test 6 of 216 Claude replies were really cut, 2.8%; at points 5 to 11 of the test and set B together 14 of 198, 7.1%, of which 13 are from Sonnet at high effort. Both rules stay met.
