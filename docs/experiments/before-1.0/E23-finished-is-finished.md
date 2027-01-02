# E23: a reply that finished is scored

| Record | |
|---|---|
| Question | Does the 95% rule for cut replies do any good? |
| Dates | 2026-12-30 |
| Asked | nobody; stored replies scored again |
| Rule set | before any result |
| Data | `runs/e23/`, `runs/d06/`, `runs/e19/`, `runs/e22/` |
| Outcome | No: it caught no reply that was really cut and set 47 finished ones to 0. It is dropped, the 47 are scored; no rank changes |
| Not shown | set A and the older pilots were not scored again |

Written on 2026-12-30 before any reply was scored again.

## Why

Until now a reply counted as cut, and scored 0, if the endpoint said it stopped for length **or** if it had used 95% or more of its output limit. The second half was there in case an endpoint does not say that it cut a reply
([H3](../history/03-protocol-and-pilot.md)). It also threw away replies that had ended by themselves just under the limit, with an answer. The maintainer decided on 2026-12-30 to drop it: the limit is a hard stop at the endpoint, and what a
reply would have said beyond it does not matter; a reply that ended before it is an answer like any other.

What the stored replies say (every result file in `runs/`, 29,831 rows):

- Every reply that came back has a finish reason. The runner treats a stream without one as a failed request, so a missing flag cannot pass for an answer.
- Of the 2,324 replies stopped for length, 2,312 had used 100% of the limit sent or more. The other 12 were stopped by something else, all of them below 95%. None was stopped between 95% and 100%, so the margin added no reply that the flag had missed there.
- Three replies, all from hosted providers of Llama 3.3 at a limit of 8,000, reached the limit exactly and were reported as `stop`. None of them has a `FINAL:` line, so they score 0 without the rule as well, as `no_answer` in place of `truncated`.

## The rule from now on

A reply is truncated if, and only if, the endpoint says it stopped for length. It then scores 0 whatever it holds. Every other reply is judged by its last `FINAL:` line.

## What is scored again

The rows behind numbers that are in use: set B of the pilot, the runs of E19 and the runs of E22. No model is asked again. The older pilots and the logs of closed experiments stay as they were written, under the rule of their time.

1. The question is built again with the version of the code that asked it. It counts as the same question only if the hash of its prompt is the one stored with the reply.
2. Control: every other reply to the same scenario that was scored at the time is scored again as well and has to get the stored score. One difference, and nothing is changed.
3. A changed row keeps its old outcome and score under `rescored`.
4. The new numbers take the place of the old ones whatever they are. The rules of E19 and E22 are applied again, and it is said here if a verdict changes.

## Result (2026-12-30)

47 replies had finished and stood at 0: 33 in set B, 2 in the runs of the reworked `impossible`, 8 in E19, 4 in E22 (`runs/e23/again.py`). All 47 were matched to their question by the hash of the prompt. The 546 controls all got the stored score.
Of the 29 Claude replies 27 are nearly or fully right (0.875 or more), one of Fable earns 0.78 and one of Haiku 0. Of the 18 replies of local models four are fully right.

| Setting | Levels cleared, before | After | Replies cut, before | After |
|---|---:|---:|---:|---:|
| Sonnet 5.6 low | 5.41 | 5.50 | 1.2% | 0.0% |
| Fable 5.2 high | 5.24 | 5.30 | 9.0% | 7.8% |
| Sonnet 5.6 high | 5.08 | 5.22 | 9.8% | 8.2% |
| Qwen4 35B | 2.25 | 2.26 | 56.6% | 56.2% |
| Gemma 4, no thinking | 1.84 | 1.85 | 17.2% | 16.0% |
| Gemma 4, thinking | 1.76 | 1.82 | 56.6% | 55.1% |

Opus at both efforts and Granite do not change, nor does Haiku, whose one such reply was at a point that is no level. No rank changes and the same 41 of 45 pairs are told apart ([chart](E23-by-level.svg)).

- **E19:** both rules stay met. In the test 2.8% of the Claude replies are cut (3.7% before).
- **E22:** rule 4 stays not met: 27 of 96 cut (31 before), where under 10% was asked. The form stays out.
- **`impossible`** falls by 17.1 on set B (13.9 before), so it now passes the mark of 15 that it had missed there. `delay` stays at 14.6. The number of levels is not affected: against the full grid six now lose no pair, where they lost one.
- Not scored again: set A of the calibration and the pilots of drafts 0.3 to 0.5. Statements that compare set A with set B rest on the old rule for both.
