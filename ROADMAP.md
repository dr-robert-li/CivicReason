# Roadmap

Work that is planned but not started. What has changed so far is in [CHANGELOG.md](CHANGELOG.md); what the
benchmark is now is in [civicreason/SPEC.md](civicreason/SPEC.md).

## The freeze at 1.0

Aim: fix the specification and tag it 1.0, the first version under which results are published and compared.
Until then drafts are tagged as pre-releases (`v0.3.0` is the first) and may still change.

Status: not started. Calibration of draft 0.6, which comes before it, is done
([E17](docs/experiments/draft-0.6/E17-calibration.md)).

What the freeze has to settle, which is the list the specification keeps open:

- The levels: which points of each dial they are, and the rows behind the points. Calibration of 0.6 is done: there are six levels, after fewer and more
  were tried on two sets of cases ([E17](docs/experiments/draft-0.6/E17-calibration.md)). `search` and the eight stated dilemmas were set against target
  bands under version 0.5. What is known to be off is under "Known limits" in the specification: `play` is still cut often for Sonnet at high effort
  ([E19](docs/experiments/before-1.0/E19-play-again.md)), and `delay` and `impossible` tell levels apart least. Harder top levels are not looked for before 1.0: the one form that made strong models err was too
  long for the output limit ([E22](docs/experiments/before-1.0/E22-harder-not-longer.md)).
- A rehearsal at full size, six scenarios for each type and level, on two settings: done, all six of its rules are met and six scenarios stay ([E24](docs/experiments/before-1.0/E24-full-size.md)).
- The weight of each tier in the headline. Decided on 2026-12-30: every module and question type counts the same, because that is the weighting easiest to
  explain. The scorer has worked this way all along.
- Which modules are on the Frontier list. Settled on 16 scenarios a point ([E20](docs/experiments/before-1.0/E20-frontier-again.md)): `slots`, `worlds`, `claims` and `launch`; `border`, `rescue` and `copies` are candidates.
- The two seed sets, public and held back, six scenarios for each module and level. Both are drawn and wait for the freeze ([E26](docs/experiments/before-1.0/E26-two-sets.md)).
- Rows and wording of the archetype table. The usual direction of each lever for each role is no
  longer read by the generator; it can go.

After the freeze a change is a numbered amendment.

## A demonstration on frontier models

Aim: run the benchmark on a small set of current models, proprietary and open-weight, and show the result in
this repository as a chart of score by level for each model, with the table by level beside it. The point is to
show the shape of the scale, from models that leave the lower levels to models that are stopped by the top ones.

Status: not started. A pilot of ten configurations with such a chart is in [docs/leaderboard.md](docs/leaderboard.md). To be taken up again after the work this benchmark was built for is finished.

### What it costs

These figures were worked out for the ten levels of the versions before 0.6 and have not been worked out again. They do not
hold for 0.6, whose number of requests, questions and reply lengths are others.

The figures are estimates in US dollars for one scenario per module and level, which is 489 requests per model,
through one hosted provider at the prices it listed on 2026-12-15 (batch prices where it has them). The
full benchmark has six scenarios per module and level and costs six times as much.

| Model | Estimate | What the estimate rests on |
|---|---|---|
| GPT-6.3 Astra | about 21 | measured in calibration pilots, piece by piece over all ten levels |
| Gemini 3 Flash | about 11 | measured in calibration pilots |
| Claude Fable 5.2 | about 80 (60 to 100) | one pilot at level 5, at four times the cost of GPT-6.3 Astra at the same token price |
| Gemini 4 Neon | about 85 | pilots at levels 4 and 5, and about 0.39 a request on the search question of levels 8 to 10 |
| DeepSeek V4.1 Flash, Meta Muse Ember, Qwen4 35B | 2 to 6 each | the price list, assuming long reasoning; not run |
| GLM-5.4, MiniMax M4 | 10 to 45 each | the price list; depends on how long the model reasons; not run |

A request costs mostly what the model reasons: about 2.2 million prompt tokens go in over the 489 requests, and
between about 0.6 million and 10 million tokens come out, depending on the model. No request can cost more than
its prompt plus the output limit it is sent: the model's own maximum output, or 128,000 tokens where none is
given. The figures in these tables were worked out under the earlier cap of 64,000, and before the eight stated
dilemmas were added, which are 80 more requests per model at one scenario per module and level.

| Set | Models | Spend | Credit to hold |
|---|---|---|---|
| Lean | GPT-6.3 Astra, Gemini 3 Flash, three low-cost models | about 45 | about 60 |
| One more frontier model | the lean set and Claude Fable 5.2 or Gemini 4 Neon | about 130 | about 145 |
| Full | the lean set and both | 210 to 225 | about 240 |

"Credit to hold" is higher than the spend because the provider's batch endpoint sets aside a worst-case amount
for every batch in flight (the whole output cap for every request in it) and refuses a batch its balance does
not cover. With too little headroom a run still completes, in small batches one after another.

### To settle before it is run

- The specification says that no result is published under a draft, and allows calibration runs to be shown in a
  table labelled as an illustrative pilot (`docs/leaderboard.md` is the first). The demonstration is either
  labelled in the same way, or waits for the specification to be frozen at 1.0 (the scored seed
  set decided) and is its first result.
- Which of the low-cost models are released as open weights has not been checked. It has to be before any is
  labelled that way.
- The estimates for the models that have not been run are from prices alone. A price pilot of a few requests
  per level on each model comes first, as in calibration.
- Open-weight models that fit a local machine can be run there at no cost and added to the same chart.

### Suggested order

1. Decide between the labelled pilot and the freeze.
2. Run the lean set. It shows the scale across strong and weak models at the lowest cost.
3. Add the dearer frontier models only if the chart from the lean set is worth extending.

## A conference paper

Aim: submit the benchmark as a paper to a datasets and benchmarks venue (the NeurIPS track of that kind is the
first choice; a workshop, or the benchmark tracks of ACL or EMNLP, are the fallback). The paper reports the
full benchmark, at every level, on a spread of models, and documents the evidence listed below.

Status: not started. It depends on the freeze at 1.0 and on the full runs; the venue's current call for papers
(deadline, track name, required documents) has not been checked.

### The plan

Each line is a piece of work with its own status. P1 to P4 have to be decided before the full runs start, so
that no model is run twice. P5 to P9 are analyses of those runs. P10 and P11 need people, not compute. P12 to
P16 are writing.

| Id | Work | What is produced | Status |
|---|---|---|---|
| P1 | Freeze the specification at 1.0 (see "The freeze at 1.0") | one version for every result in the paper; no table mixes drafts | not started |
| P2 | Choose the number of scenarios per module and level from a power calculation on the pilot's variance | a seed count at which the intervals separate the models to be ranked | done: six, from a twelve-scenario run of one reference model on Dilemmas levels 1 to 3 before version 0.6 (`docs/running.md`); confirmed at full size under draft 0.6: ranges of 0.04 and 0.08 levels to either side ([E24](docs/experiments/before-1.0/E24-full-size.md)) |
| P3 | Fix the run settings: output cap, reasoning effort, temperature, precision of local files; choose two or three models for the ablations of P8 | a settings table that every run follows | not started |
| P4 | Split the seeds into a public set and a held-out set | a refreshable leaderboard and the material for P9 | both drawn, fixed at the freeze ([E26](docs/experiments/before-1.0/E26-two-sets.md)) |
| P5 | Run all levels on the chosen models, reference and open-weight | the main results: score by level for each model, with bootstrap intervals over scenarios and a statement of which differences in rank are significant | not started |
| P6 | Validity. Convergent: correlate scores with published scores on established reasoning benchmarks for the same models. Predictive: relate the score to results on a downstream drafting task. Construct: show that scores fall with level and why, from an error analysis of a few hundred responses | the validity section | not started |
| P7 | Stability: rerun a subset on other seeds and report the rank correlation between runs | the reliability section | not started |
| P8 | Confounds: report out-of-tokens and no-answer shares and an answered-only score beside every score; ablate precision (4-bit against full) and reasoning effort on the models chosen in P3; paraphrase the instructions on a subset and report how far scores move | the section on what the score does not measure | not started |
| P9 | Contamination: compare scores on the held-out seeds with scores on the public seeds | evidence that the public set has not been learned | not started |
| P10 | Ground truth: report the agreement of solver and checker over a large sample of generated items; verify a stratified sample of about 100 items by hand; have readers answer a sample without the key and repair or remove any template they find ambiguous | an error rate for the answer key | not started |
| P11 | Human baseline: a small timed study on the lower levels with a calculator and notes; for the upper levels, which cannot be worked out by hand, the solver's result is given as the ceiling and the reason is stated | the anchor for the scale | not started |
| P12 | Related work: reasoning benchmarks, legal reasoning benchmarks, computational social choice, generated benchmarks; what each lacks that this one has | the positioning section | not started |
| P13 | The claims: exact scoring with no judge model, resistance to contamination by generation, and exact scoring of decisions with missing facts; no claim that hidden aims test depth, which the pilot did not show (E16); and one finding from P5 to lead with | the introduction and abstract | not started |
| P14 | The documents the track asks for: a datasheet, the licence statement, a persistent identifier for the release, a hosting and maintenance plan, one command for each table | the supplementary material | not started |
| P15 | Ethics and limits: the items test the following of rules and arithmetic on contested topics, not opinions, with the mirrored and even-handed items as the safeguard; the benchmark is synthetic and in English and does not measure deliberation with people | the limitations and ethics statements | not started |
| P16 | Write the paper to the venue's template and page limit, and check the call for papers | the submission | not started |

### What the paper has to document

A reader of the paper should find each of these without opening the repository: the design of the levels; how items are generated and how the answer key is checked (P10); the settings of every run
(P3); the results with their intervals (P5); validity, stability and the confounds (P6 to P8); contamination
(P9); the human baseline (P11); related work (P12); limits and ethics (P15). The specification, the scoring
document and the leaderboard hold the same facts in full and are cited as the supplement.

### To settle before it is started

- Which venue and which year, from the current calls for papers.
- The list of models, and how many are run through a hosted provider, which is what the cost depends on (see
  "A demonstration on frontier models"). The demonstration and P5 can be the same runs.
- Who takes part in P10 and P11, and whether the human study needs an ethics review.
