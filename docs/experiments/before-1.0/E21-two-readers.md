# E21: do 100 questions read in one way only?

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
