# E19: `play` made to fit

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
