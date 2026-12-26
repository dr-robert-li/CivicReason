# E18: which types may go on past the last level

Written before any larger case was made. The four tests are those of the specification; here they get numbers. All nine candidates are tested: `search`, `border`, `rescue`, `claims`, `slots`, `launch`, `colonies`, `copies`, `worlds`. `border` had been left off the list on its scores alone, which the specification does not allow.

Each type gets one larger size, called point 11 here. It is kept outside the package (`runs/d06/beyond.py`) and is chosen without asking a model: as large as tests 1 and 2 allow, prompt under 25,000 estimated tokens, and at least a fifth larger than point 10 in what the solver has to search.

1. **Exact.** Solver and checker agree on 10 of 10 scenarios, and a scenario takes at most 2 minutes to make on average.
2. **Simple methods fail.** Random, do-nothing and the type's own greedy method earn under 40 on average over the same 10.
3. **Fits.** Under 10% of the replies cut at 128,000 tokens, over both settings below.
4. **Somebody does worse.** Over seeds 7301 to 7303, at least one of the two settings is at least 15 below its own score at point 10 on the same seeds.

Settings for 3 and 4: Claude Opus 5.6 at high and at low effort. Three scenarios a cell are few: a type that fails 4 is "not shown", not "shown not to". A type that passes all four is on the list; a type that fails 1, 2 or 3 is off it; a type that fails only 4 stays a candidate.
