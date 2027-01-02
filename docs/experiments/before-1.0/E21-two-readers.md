# E21: do 100 questions read in one way only?

| Record | |
|---|---|
| Question | Do 100 questions read in one way only? Two readers: GPT-6.3 Astra, then the maintainer |
| Dates | 2026-12-30 |
| Asked | GPT-6.3 Astra high as first reader, the maintainer as second |
| Rule set | before any result |
| Data | `runs/e21/` |
| Outcome | Astra has read all 100: 40 clear, 12 clumsy, 48 ambiguous, half of these through three sentences the scenario types share. The maintainer accepted 25 new wordings; no answer changed. Of 66 new questions 8 were ambiguous (12%); ten more wordings were accepted, again without a change to an answer. Closed |
| Not shown | how many questions are ambiguous after the last ten wordings |

Written on 2026-12-30 before any question was read.

Every answer is computed twice by code, so the key follows from the rules as programmed. What code cannot tell is whether the words say what the program does. Two readers look at that: GPT-6.3 Astra first,
then the maintainer, who sees what Astra recommends and has the last word. No answer of any model is graded here, and nothing in the scoring changes: the benchmark stays scored by code alone. It is the one use of
Astra before the freeze, asked for by the maintainer.

## The sample

- 100 questions made with seed 7601, which is used for nothing else: from each of the 30 types one at level 1 or 2, one at level 3 or 4 and one at level 5 or 6 (which of the two alternates from type to type), and ten more from
  ten types drawn by chance. Where a scenario has several questions or a mirrored copy, one is drawn by chance.
- The questions of `play` are added when its size is settled ([E19](E19-play-again.md)).
- Ten more questions, seed 7602, have a fault put in on purpose: a rule that settles the answer is taken out or blurred (`runs/e21/read.py` lists them). They are mixed in and Astra is not told. They are not part of the 100 and the
  maintainer need not read them.

## What Astra is asked

It gets the text of the question as a model gets it, without the answer. It is asked not to solve it but to say: is there a place that a careful reader can take in two ways, or a rule that is missing, so that the answer would be another? It
quotes the place, gives both readings, and says what it would change. Verdict: `clear`, `wording` (clumsy, but only one answer) or `ambiguous`. High effort, through the batch endpoint, at most 30 USD.

## Rules

1. **Is the first reader any good?** It has to name the fault in at least 7 of the 10 spoilt questions. If not, its `clear` counts for nothing and the maintainer is told so.
2. Every place called `ambiguous` is held against the code: which reading the program takes, and whether the other gives another answer on that question. This goes to the maintainer with Astra's words.
3. The maintainer decides for each question: fine, reword, or remove. Only that decision counts.
4. A wording is repaired for the whole type, not for the one question. The answers must stay the same. The type then gets three new questions, read again by both.
5. Reported: how many of the 100 the maintainer finds ambiguous, with a 95% interval, and how often the two readers agree.

## The spoilt questions were partly badly made (2026-12-30, after 60 of 107 were read)

Astra called three of the first five spoilt questions clear. Held against the code, it was right each time, and the fault was in the making:

- `social_choice`, the rule for ties taken out: there is no tie on that question, so nothing hangs on it.
- `worlds`, the rule for equal sums taken out: a claim between equal sums would weigh 0, so the rule never changes an answer.
- `fidelity`, the clause on conditional support taken out: the sentence before it ("only the measures the record says so for") still settles it.

Rule 1 cannot be read off such questions. It is kept, with the same mark of 7 in 10, but for **ten new spoilt questions, for each of which it is worked out by code beforehand that the other reading gives another answer on that very question**. The
first ten are reported and count for nothing. This change was made after seeing answers and is marked as such.

## What Astra found (2026-12-30)

All 97 questions were read (those of `play` are still to come), for 4.04 USD with the ten spoilt ones. **39 clear, 12 clumsy, 46 ambiguous.** Of the first ten spoilt questions it called six ambiguous and four clear; as said above, that counts for nothing.

- 24 of the 46 rest only on sentences that all 13 scenario types share: whether the hidden aims of the parties are independent, whether levels and figures are whole numbers, and what counts when several answers are equally good.
- The other places belong to one type each. Every place was held against the code (`runs/e21/build.py`): 24 wordings to settle, and a rest of 9 remarks that change nothing.
- Four wordings are defects. `aggregation` at level 6 asks for "the largest such group" while the sentence that says which group stands in the other question. `agenda` does not say that rules set off by a straight vote are left out. `delay` does not say that
  the event still happens when a settlement is imposed. `principles` does not say that a breakdown counts −10, not −20, under the floor rule.

**Not done yet:** rule 2 also asks whether the other reading gives another answer on that very question. That was worked out only for `launch` (it does not change the best order, and none of 213 stored answers used it).

The maintainer now has the wordings, the readings of the code and all 97 questions on a private review page. No wording has been changed.

## Ten new spoilt questions (made 2026-12-30, before Astra read them)

`runs/e21/controls.py` makes them, seeds from 7603, sha256 `d489399173879c227711e623e07c0f1385d14843d45de53c9d72bf1b24c1b522`. Each one is solved by code twice, once under each reading, and kept only when the answers differ on that very question.

| Type | Point | What is left open |
|---|---|---|
| `tradeoff` | 3 | what a broken hard limit costs |
| `copies` | 3 | exactly the number, or at least |
| `claims` | 5 | own result, or the lead over the other |
| `border` | 3 | whether the two states must have equally many districts |
| `redline` | 5 | all of the options, or any one of them |
| `political_economy` | 5 | limited together, or each by itself |
| `procedure` | 5 | a majority of the votes, or of the seats |
| `social_choice` | 3 | who is ahead in a tie that does occur |
| `statute` | 3 | §6 and §9: which prevails |
| `evenhanded` | 3 | the stronger or the weaker motion first |

Rule 1 holds as laid down: at least 7 of the 10 have to be called `ambiguous` **with the place that was spoilt among those named**. Otherwise a `clear` of Astra counts for nothing.

**Result: 8 of 10, so rule 1 is met.** Astra called eight of them ambiguous and named the spoilt place in each (0.29 USD). Two were missed:

- `tradeoff`: the text no longer said what a broken hard limit costs. Astra found one clumsy phrase elsewhere and nothing here: a plain miss.
- `border`: the text no longer said that both states get equally many districts. Astra called it clear. What is left can be read consistently as "of any size", so this is less a gap than another rule.

With ten questions the 95% interval runs from 49% to 94%. A `clear` is therefore a fair sign and no proof, and the 39 clear questions still need the second reader.

## The three questions of `play` (2026-12-30, after E19)

They waited for the smaller size of `play` ([E19](E19-play-again.md)): `runs/e21/play.pkl`, points 1, 7 and 9, seed 7601, sha256 begins `2abca67ea4e5d6c0`; 0.12 USD. One clear, two ambiguous. **All 100 together: 40 clear, 12 clumsy, 48 ambiguous**, 24 of the 48 only through the shared sentences.

Both ambiguous ones name two of the shared sentences (independent aims, whole numbers) and one of `play` itself: "Give the likeliest answer to each" can mean the likeliest outcome and the likeliest fine, each by itself, or the likeliest pair. The scorer takes each by itself. That makes 25 wordings to settle. The review page now holds all 100 questions.

## The maintainer's decision and the repair (2026-12-30)

The maintainer reviewed the page and accepted the suggestions, all 25, in one message and without marks for single questions. So rule 5 can be met only in part: how many of the 100 the maintainer finds ambiguous, and how often the two readers agree, cannot be told.
What can be reported is Astra's count before the repair, 48 of 100 (95% interval 38 to 58), and its count on new questions after it.

- The 25 wordings are in the code, for the whole type each. Where the accepted words speak of something that a case does not have, that part is left out: the exception for an agenda about another party appears only where there is one, "Step 2 still takes place" only where there is an event.
- **No answer changed.** `runs/e21/same.py` makes every type at its six levels with two seeds under the old and the new code: 360 scenarios, 510 questions, the same answer and key in all 510, and every key scores in full. The text of 298 is another. All 673 tests pass; the reader in the tests, which works the aims out from the text alone, needed two of its patterns changed.
- Rule 4: three new questions for each of the 22 repaired types, 66 in all (`runs/e21/again.py`, seeds from 7621, sha256 begins `ecc48e21ab954b1b`), where possible such that the type's own repaired sentence is in them. Astra reads them now, the maintainer after it.

### What Astra found in the 66 new questions (2026-12-30, 2.42 USD)

21 clear, 37 clumsy, **8 ambiguous, 12%** (95% interval 6 to 22). In the first round the same 22 types had 48 ambiguous of 74, 65%; the other eight types had none of 26. Every place was held against the code again (`runs/e21/build2.py`).

- Seven of the eight are about sentences of a single type that had not been touched. In the first round it had not raised any of these seven as changing an answer; it had called the one of `aggregation` clumsy, and on the one of `knot` it had asked only about ties. They are: what a tie between two ends means (`agenda`), whether a platform may adopt all or none (`aggregation`), two lists of the costs of holding and what "instead" replaces (`delay`), what the other deeds report (`incentives`),
  "for all of them together" (`knot`), "not large and established" (`statute`), how exact a percentage must be (`timing`). The eighth is a sentence of the first repair: in `launch` it now says when work finishes, and not that the next can start on that day.
- 24 of the 66 name one more shared sentence, "Those that are left are as likely as they were", as clumsy with one possible reading.
- That makes ten more wordings, with the maintainer for a decision together with the 66 questions. Nothing is changed until then.

### The second repair (2026-12-30)

The maintainer accepted all ten wordings, again in one message and without marks for the 66 questions. They are in the code for the whole type each. In `incentives` the new sentence stands after the list of the untrue reports and not before it, so that the list still follows the words that announce it.

- **No answer changed.** `runs/e21/same.py`, old code against new, seeds 9101 and 9102: 360 scenarios, 515 questions, the same answer and key in all, and every key scores in full. The text of 214 is another.
- For `timing` it was checked that a figure 0.9 off the right one does count in full, as the text now says (12 cases, all of them).
- There is no third round. What is known is Astra's count before the ten wordings, 8 of 66; how many would be ambiguous after them has not been measured. E21 is closed.
