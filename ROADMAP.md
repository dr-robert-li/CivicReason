# Roadmap

Work that is planned but not started. What has changed so far is in [CHANGELOG.md](CHANGELOG.md); what the
benchmark is now is in [civicreason/SPEC.md](civicreason/SPEC.md).

## The freeze at 1.0

Aim: fix the specification and tag it 1.0, the first version under which results are published and compared.
Until then drafts are tagged as pre-releases (`v0.3.0` is the first) and may still change.

Status: not started. Calibration, which comes before it, is under way.

What the freeze has to settle, which is the list the specification keeps open:

- The levels: the level tables of every module and question type, the sizes and bands of the search question
  of Dilemmas levels 8 to 10, and numbers for the aim of shape (scores fall from level to level; level 10
  leaves room above the strongest reference model). No level is calibrated yet, and no model has run on the
  whole benchmark as it now stands.
- The weight of each tier in the headline.
- The number of scenarios per module and level and the scored seed set. The seeds in `config.json` are
  placeholders.
- The value of the output cap, now 64,000 tokens.
- Rows and wording of the archetype table. The usual direction of each lever for each role has had one reader.

After the freeze a change is a numbered amendment.

## A demonstration on frontier models

Aim: run the benchmark on a small set of current models, proprietary and open-weight, and show the result in
this repository as a chart of score by level for each model, with the table by level beside it. The point is to
show the shape of the scale, from models that leave the lower levels to models that are stopped by the top ones.

Status: not started. To be taken up again after the work this benchmark was built for is finished.

### What it costs

The figures are estimates in US dollars for one scenario per module and level, which is 489 requests per model,
through one hosted provider at the prices it listed on 2026-12-15 (batch prices where it has them). Two
scenarios per module and level, the full size of the benchmark with tighter intervals, cost twice as much.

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
its prompt plus 64,000 output tokens.

| Set | Models | Spend | Credit to hold |
|---|---|---|---|
| Lean | GPT-6.3 Astra, Gemini 3 Flash, three low-cost models | about 45 | about 60 |
| One more frontier model | the lean set and Claude Fable 5.2 or Gemini 4 Neon | about 130 | about 145 |
| Full | the lean set and both | 210 to 225 | about 240 |

"Credit to hold" is higher than the spend because the provider's batch endpoint sets aside a worst-case amount
for every batch in flight (the whole output cap for every request in it) and refuses a batch its balance does
not cover. With too little headroom a run still completes, in small batches one after another.

### To settle before it is run

- The specification says that no result is published under a draft. A chart in this repository is a published
  result. Either the demonstration is labelled as an illustrative pilot under the draft, with a sentence in the
  specification that allows it, or the specification is frozen at 1.0 first (tier weights and the scored seed
  set decided) and the demonstration is its first result.
- Which of the low-cost models are released as open weights has not been checked. It has to be before any is
  labelled that way.
- The estimates for the models that have not been run are from prices alone. A price pilot of a few requests
  per level on each model comes first, as in calibration.
- Open-weight models that fit a local machine can be run there at no cost and added to the same chart.

### Suggested order

1. Decide between the labelled pilot and the freeze.
2. Run the lean set. It shows the scale across strong and weak models at the lowest cost.
3. Add the dearer frontier models only if the chart from the lean set is worth extending.
