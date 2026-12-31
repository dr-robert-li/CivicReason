# E26: the public set and the held-back set

Written on 2026-12-31 before either set was drawn.

## Why

The seeds in `config.json` were placeholders. Version 1.0 needs a set that anyone can run and check, and a second one that nobody can learn, against which the first is compared later (P4 and P9 in the [roadmap](../../../ROADMAP.md)). Both are prepared now and become fixed at the freeze.

## How they are drawn

- **Public:** six seeds, for n = 1 to 6 the first seven hexadecimal digits of the SHA-256 of `CivicReason 1.0 public seed n`, read as a number. Anyone can work them out, so nobody can have picked them.
- **Held back:** six numbers of 128 bits from the operating system's random source, written to a file outside the repository that only the maintainer's account can read. They are not shown on a screen, in a log or in this entry. The SHA-256 of the list, as the
  runner computes it for `--seeds-file`, is published here: it shows later that the set was not changed, and tells nothing about it.
- Neither set is drawn again because of what the check shows. Only if a scenario cannot be made at all is the whole set replaced, with n = 7 to 12 or six new numbers, and that is written down.

## Check, without any model (`runs/e26/check.py`)

1. All 1,080 scenarios of each set are made. Making one already requires that solver and checker agree. Every correct answer scores in full.
2. No question occurs in both sets, or in either set and in the rehearsal of [E24](E24-full-size.md).
3. The sets are alike. Over the 180 cells of type and level, the mean difference between the sets is within 2.5 standard errors of 0 for each of four measures: length of the text, and the scores of the three baselines that answer without reasoning
   (`do_nothing`, `random`, `greedy`; Dilemmas only). For the held-back set only means over all cells are printed.
