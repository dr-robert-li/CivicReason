# E26: the public set and the held-back set

| Record | |
|---|---|
| Question | Are the public and the held-back set sound and alike? |
| Dates | 2026-12-31 |
| Asked | nobody; solver and checker only |
| Rule set | before any result |
| Data | `runs/e26/` |
| Outcome | Alike, and every scenario is sound. One easy question of `copies` is in both by chance, since a few types have only some thousands of questions at levels 1 and 2. Both sets stay |
| Not shown | how often two sets share a question is a rough figure, for some types from a single repeat |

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

## Result, 2026-12-31: rules 1 and 3 are met, rule 2 is missed by one question; both sets stay

- Public: 236946307, 83094168, 20189345, 194407737, 93884616, 19503802. Held back: SHA-256 of the list `4251ec588f1451277d5f01420c99899a2ba013318e908e13fcbae52760799a3c`.
- **1. Met.** 1,080 scenarios in each set, 1,537 and 1,532 requests, every correct answer scores in full.
- **2. Missed by one.** One question of `copies` at level 1 is in both sets. None is in E24, and none occurs twice within a set.
- **3. Met.** No difference between the sets is larger than chance allows:

| Mean over the cells | Public | Held back | Difference | Standard error |
|---|---:|---:|---:|---:|
| Length of the text, characters | 9,809 | 9,819 | -10 | 21 |
| `do_nothing` | 12.6 | 12.5 | +0.2 | 0.7 |
| `random` | 18.2 | 17.0 | +1.2 | 1.2 |
| `greedy` | 25.3 | 25.0 | +0.3 | 1.2 |

**Why a question is shared** (looked at afterwards, `runs/e26/variety.py`). It is chance and no fault in the generator. 300 draws of every type at levels 1 and 2 gave repeats in five stated dilemmas. The number of repeats points to these numbers of different questions:

| Type | Level 1 | Level 2 |
|---|---:|---:|
| `claims` | about 1,400 | about 3,700 |
| `colonies` | about 4,100 | about 2,500 |
| `rescue` | about 6,400 | no repeat |
| `slots` | about 11,000 | no repeat |
| `copies` | about 11,000 | about 45,000 |

These are rough, some from a single repeat. With them two sets of six share a question in about 7% of draws. The other 25 types had no repeat.

**Decision.** Neither set is drawn again, by the rule above. The shared question can move a headline by at most 0.006 levels, and it is at the easiest level. What it does show is that holding back does not protect these few cells: somebody could make all their questions beforehand. The specification says so.

**A test changed with the seeds.** The order in which questions are sent hangs on their ids. A test asked for about half of every level in the first half of a sample of 150 questions; that fails for 31% of random seed lists and failed for this one. It now looks at all 1,080 scenarios, where the
first half holds 43% to 54% of every level.
