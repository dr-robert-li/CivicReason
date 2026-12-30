# E24: a rehearsal of the benchmark at its full size

Written on 2026-12-30 before any model was asked.

## Why

No model has run on the whole of draft 0.6. The pilots had one scenario for each type and level; the benchmark has six. This run is to show that the ordinary command gets through at that size, what it takes, and
whether six scenarios give a headline as precise as the pilot suggests. It is a rehearsal and not a result: the seeds are the placeholders of `config.json` and the specification is not frozen.

## What is run

- All 30 types, six levels, the six seeds of `config.json` (101 to 106). No question of draft 0.5 or 0.6 has been asked with these seeds, and nothing was tuned on them.
- Two settings, one near the top of the pilot table and one at its foot, both hardly ever cut in it: Claude Opus 5.6 at low effort (local bridge, limit 128,000 tokens, 16 requests at once) and
  Granite 4.1 8B (vLLM on our machine, limit 32,000, 40 at once; the pilot had 12).
- The code of commit `89d45b9`, copied to `runs/e24/code`, with the ordinary command. The scenarios are made once beforehand, several at a time, and read from disk (`runs/e24/fill.py`, `go.py`), so that the GPU does not wait for them.
- Granite runs in three turns (two scenarios a cell, then four, then six), each under the lock shared with another project. The last turn is the full command, which also asks again whatever is missing.
- A run that stops, for example at a usage limit, is carried on with the same command. Every stop is written down here.

## Rules

1. **It gets through.** Every request is on record in both files, none ends as an error, both models were given the same prompts, and every reply scored again from its stored text gives the stored score.
2. **Six are enough.** The 95% range of each headline is at most 0.10 levels to either side. If it is wider for either setting, the number of scenarios is decided again before the freeze.
3. **The pilot was right.** Each headline differs from that of the pilot (Opus low 5.73, Granite 1.14) by no more than chance allows: 1.96 times the standard error of the difference, with the pilot's own ranges. The wording of 35 places and the size of `play` have changed since most of the pilot's answers were made, so a miss can have that reason too.
4. **Levels get harder.** For neither setting is a level's score above that of the level below it by more than chance (95% range of the difference, scenarios drawn again).
5. **It fits.** At most 5% of the replies of either setting are cut off.
6. **Every type tells them apart.** In each of the 30 types Opus clears more levels than Granite, with a 95% range of the difference above 0. A type that fails is looked at before the freeze; none is dropped for it, since all 30 stay.

Reported without a rule: time, tokens and what the run would cost at list price; the spread of the headline with one to five scenarios; how well stated confidence matches.
How high either model scores is not a criterion.
