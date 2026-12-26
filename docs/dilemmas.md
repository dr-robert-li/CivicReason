# The Dilemmas tier

Part of the [CivicReason](../README.md) documentation. The full rules are in [SPEC.md](../civicreason/SPEC.md).

The tier has 22 question types. Thirteen are scenarios set in one shared world. `search` is a table and a question.
The last eight are stated dilemmas:

| Question type | What is asked |
|---|---|
| tradeoff | which package of measures, under a budget and hard limits, is best for the whole and for whoever ends worst off |
| knot | in which order the steps of a reform get past the parties that can block them |
| impossible | which package meets every party's demand, and which demands cannot be met together |
| principles | which plan each named principle of decision selects |
| overtime | which standing policy ends best, and what becomes of it if it is followed for ever |
| robust | which plan is best on average, and which is best if events fall out badly |
| play | what the parties do when all choose at once, and what fine makes a wanted outcome hold |
| stability | which settlement holds, and who walks out of the others |
| credibility | which promises will be kept, and which device makes them hold |
| agenda | in which order to put the options to the vote |
| incentives | which payment scheme works when only reports can be paid for, and who games it |
| timing | whether to act now or find out first, and what to find out |
| delay | who gives way in a standoff, when, and how to step in |
| search | the one cheapest set of priced measures that gives every party what it needs |
| border | which equal split of a federation into two states cuts the least total strength of ties |
| rescue | the least public money that gets everyone paid when every payment is frozen |
| claims | which site to claim first when two powers claim in turn, and how far ahead that puts the first |
| slots | which orbital slot each network should get when every pair disturbs each other |
| launch | the order in which expeditions should pass shared yards |
| colonies | whom to mark out, at the lowest price, so that identical colonies stop acting alike |
| copies | one rule for all copies of a mind when no copy knows where it is |
| worlds | a ranking of possible worlds that do not hold the same people, when their claims run in circles |

## The shared world

The thirteen scenario types run on one engine, `civicreason/dilemmas/society.py`. What follows holds for all of them,
except where a type is said to differ.

- **Figures.** Four figures from 0 to 10 say how things stand: public trust, jobs, the treasury and unrest. They stop
  at 0 and at 10. The polity that decides wants a sum of them, for example 2 × public trust + jobs + the treasury −
  unrest.
- **Deeds.** Three parties act on the figures. Each has eight deeds of its own, and each deed changes the figures by
  stated amounts. On any occasion only some deeds are open, and the party does exactly one of them.
- **Aims.** A party acts for an aim: a sum over two figures, of which one counts twice. Each figure is counted for or
  against, for example 2 × jobs − unrest. The party does the open deed that leaves its aim highest. There are 48
  possible aims. Except at the first point of the dial the text does not say which one a party has.
- **Agendas and triggers.** From the middle of the dial a party has two aims: an everyday aim, and an agenda that takes
  its place whenever a certain figure is at or above a certain level. Figure and level are hidden too. Further up, a
  party's agenda is about another party: it is exactly one of the other's two aims, or the opposite of one. At the top
  all agendas changed at some time in the past, in most types an unknown one, so an old ally may now be an opponent.
- **Records.** The text lists occasions from the past: the figures as the party found them, the deeds that were open
  to it, and what it did.
- **Messages and manners of speaking.** The text lists what a party said when asked about its aims, always a yes or a
  no. Some of it was said to the polity, some to another party in a letter that reached the polity. At the lower points
  all answers are true. From the middle of the dial each party has one of three manners and keeps to it: straight (all
  true), two-faced (untrue to the polity, true to other parties) or false (all untrue). Which one is hidden. What was
  asked is drawn without regard to the truth.
- **Rounds.** The polity takes a measure. It changes the figures and opens certain deeds. The parties then react, one
  after the other, each to the figures the one before has left. Then the next round begins.
- **The event.** After a measure an event may happen, such as a scandal. Its chance is 10 percent times one of the
  figures at that moment, so the polity's own acts make it more or less likely.
- **Laws.** Rules that come into force through what is done: once a measure has been taken, a figure has reached a
  level or a certain deed has been done. From the next round on, and for good, a measure then brings something else, a
  deed is closed, or the figures drift every round.
- **Looking ahead.** Most parties look no further than their own deed. At the top one or two of them foresee how those
  after them in the round will react, and choose with that in mind.
- **Breakdown.** At the top, unrest of 10 at the end of a round ends everything, with a very low result.

All rules are in the text. The aims, the triggers, the time of the turn and the manners of speaking are not, and the
text says so. It also says how each of them was drawn, so that what can be known is well defined.

The stories come from a table of 104 archetypes over 15 themes
([civicreason/dilemmas/archetypes.md](../civicreason/dilemmas/archetypes.md)): political economy, generations,
environment, technology, globalisation, society and governance, global commons, health, conflict and security,
state capacity, information, demography, rules about rules, development, and justice and redress. The table is
data, not code. It names no real country, people, person or event, and every name in a scenario is invented. The
opening paragraph says what is at stake, how it came about and why it is hard, and each party has a line with its
role, hopes and fears. Those lines are a setting and not evidence: the text says that only the figures and rules
stated below them count.

## How an answer is scored when facts are missing

The engine goes through every set of aims, triggers, turns and manners of speaking that the rules allow. It drops those
that do not fit the record and the messages, and weighs the rest by how likely they are. An answer is worth what it
brings on average over all that are left.

- **1 is the best that can be known**, not the lucky guess. An answer that would have been best for the true aims, but
  that nobody could have known to be best, does not score 1.
- **0 is a named short way or an even guess.** A short way is, for example, the plan of somebody who reckons with no
  reactions, or who believes every promise. Which one it is stands below for every type.
- **In between, credit grows with what the answer brings.** Nothing scores below 0.
- **A case is never kept or dropped by looking at the truth.** The truth is used only to write the record and the
  messages. Cases are dropped for what the text shows: because the best answer is hardly better than the short way, or
  because a short way comes too close to it. So something the engine calls 70 percent likely has to come true 70 percent
  of the time, and the tests check that.

Every scenario is one question in two parts, answered in one reply. The parts count the same. Each row of the result
file also has the score of every answer in it (`sub_scores`).

## The dial

One dial sets how hard a scenario is. Its points run from 1 to 11. A level of the benchmark is one of these points, listed
in `civicreason/config.json` under `points`. This is what rises from point to point. The last column lists only what is
new or changed:

| Point | What is hidden | Occasions known of parties 1, 2, 3 | Answers known of each | Rounds | The world |
|---:|---|---|---|---:|---|
| 1 | nothing | none needed | none | 1 | |
| 2 | one aim each | 7, 7, 7 | none | 1 | |
| 3 | the same | 4, 4, 4 | 2, true | 1 | an event |
| 4 | the same | 3, 3, 3 | 2, true | 1 | |
| 5 | an everyday aim, an agenda and its trigger | 13, 13, 13 | 3, may be untrue | 2 | |
| 6 | the same | 12, 12, 12 | 3 | 2 | |
| 7 | and the second party's agenda is about the first | 12, 10, 12 | 3 | 2 | one law |
| 8 | and the third party's is about the second | 12, 9, 9 | 3 | 2 | |
| 9 | and all agendas turned at an unknown time | 14, 12, 12 | 3 | 3 | two laws, one party looks ahead |
| 10 | the same | 13, 11, 11 | 3 | 3 | two parties look ahead, breakdown |
| 11 | the same | 12, 10, 10 | 3 | 3 | three laws |

A type also has sizes of its own that rise with the dial, such as the number of measures on offer. Some types set a few
of the columns above themselves: `overtime`, `tradeoff` and `principles` have no event, `overtime` runs for 2 to 11
rounds and has laws from point 3, `delay`, `agenda` and `incentives` have rules of their own kind, and `impossible` and
`timing` give shorter records. From point 9 up `robust`, `play`, `credibility`, `overtime` and `timing` have two rounds (`overtime` more, `timing` one), records of 12, 10
and 10 occasions, and the text says when the agendas turned. With the full table their cases took so much working that too many replies ran into the output limit.

## The thirteen types

In every type, 1 stands for the best answer that what is known allows. For a part that asks what will happen, 1 is the
likeliest answer. The first part is worth the average described above.

### tradeoff

Question: which package of measures to adopt, under a budget and one or two hard limits, when the parties react to it.
The worth of a package is the result for the polity plus twice the standing of the party that ends worst off.
Part 1: the package. Its zero is the better of two: the package of somebody who reckons with no reactions, and an even
guess among the packages that can be paid for.
Part 2: who ends worst off under some stated packages. Its zero is an even guess among the three parties.
Leads with private payoffs: how well off a party is depends on an aim that is hidden.

### knot

Question: in which order to put the steps of a reform before parties that can block them. A party blocks a step that
would set its own aim back right away, and a blocked step is used up. Reaching a stated target brings a bonus.
Part 1: the order. Its zero is the order of somebody who reckons with no vetoes and no reactions.
Part 2: which parties block some stated steps. Its zero is an even guess among all sets of parties with a veto.
Leads with linked agendas: whether a party blocks hangs on which of its two aims the earlier steps have brought into
force. The links themselves begin at point 7, as in every type.

### impossible

Question: every party demands a certain standing at the end. Which package, a measure for every round and a split of a
purse of side-payments, has the best chance of meeting all three demands?
Part 1: the package. Its zero is the best of three short ways: reckoning with no reactions, giving each party the one
aim that explains most of its record, and also believing what it said.
Part 2: for four other sets of demands, whether any package could meet them together. Its zero is an even guess
between yes and no.
Leads with private channels: records are shorter here, and more is known of what the parties said to one another.

### principles

Question: which of several plans does each named principle select? The principles are the total for the polity, the
worst-off party, the sum over the parties and the number who gain. From point 5 there are two more: a floor under every
figure, and the plan whose largest loss to any party is smallest. None of them is treated as the right one.
Part 1: a plan for each principle. Its zero is the better of the plan of somebody who reckons with no reactions and an
even guess among the plans.
Part 2: for some stated plans, another plan that at least two of the three parties would be better off with. Its zero
is an even guess among the other plans.
Leads with competing values.

### overtime

Question: which standing policy, a plain rule for the measure of every round, ends best after a stated number of rounds?
Part 1: the policy. Its zero is the better of the policy of somebody who reckons with no reactions and an even guess.
Part 2: what becomes of some policies if they are followed for ever: they settle, turn in circles or, from point 5,
break down. From point 5 also the tipping point, the lowest starting unrest at which a policy breaks down. Its zero
is an even guess among the answers offered.
Leads with laws and tipping points. There is no event, so for given aims every course is certain.

### robust

Question: which plan holds up when the parties react for reasons of their own? A plan names the measure of the first
round and what to do next, depending on whether the event happened.
Part 1: the best plan on average and, from point 3, the plan that is best if the event falls out in the worst way.
Its zero is the best plan of somebody who reckons with no reactions.
Part 2: what a party would do in six situations that have not come up yet. Its zero is an even guess among the open
deeds.
Leads with orders of consequence: a measure, the reactions to it, and the reactions to those.

### play

Question: after every measure the three parties choose at the same moment, each knowing what the others want. Which
plan of measures is best, and which outcomes hold? An outcome holds if no party does better by changing its own deed
alone. Joint effects between deeds make what is best for one hang on what the others do.
Part 1: the plan. Its zero is the best plan of somebody who takes each party to choose as if it were alone.
Part 2: in two situations, the outcome that holds and the smallest fine that makes a wanted outcome hold. Its zero is
the larger of an even guess and the likeliest answer of somebody who takes each party as if it were alone.
Leads with parties that reckon with one another.

### stability

Question: several settlements are on the table. In every round single parties and pairs are asked in a fixed order
whether they walk out, and they do if every member gains by it. Which settlement is best once that is reckoned with?
Part 1: the settlement. Its zero is the one that looks best if all of them held.
Part 2: who is the first to walk out of some of them, or nobody; its zero is an even guess. From point 5 also which
side-payment makes a settlement most likely to hold; its zero is the average of the payments offered.
Leads with shifting agendas and coalitions: a walk-out moves the figures, which may bring other aims into force.

### credibility

Question: for every measure each party has promised a deed, and nothing binds it to that promise. Which plan, one
device and a measure for every round, is best? Devices are a bond, an independent body, another order of reacting, an
open session that keeps agendas out, or none. Each has a cost, and sometimes none is worth it.
Part 1: the plan. Its zero is the best plan of somebody who takes every promise at its word.
Part 2: which parties keep their promise in some stated first rounds. Its zero is an even guess on each verdict, so a
wrong verdict undoes a right one.
Leads with dishonest messages.

### agenda

Question: options are voted on two at a time, in an order set by the chair, and the last winner is adopted. Which order
brings the best result? From point 5 some parties look ahead to where the votes end, and rules come into force through
the votes themselves.
Part 1: the order for every session. Its zero is an order drawn by lot or, from point 5, a short way if one is
better: the options in rising order of what they bring, or the best order under the one aim that explains most.
Part 2: what a stated order adopts, and which option would beat every other, if any. Its zero is an even guess.
Leads with linked votes: what wins one vote decides what the next is about.

### incentives

Question: the polity wants one figure to rise and pays the parties by what their deeds report. Some deeds look better
than they are. Which payment scheme brings the best result, its cost taken off?
Part 1: the scheme. Its zero is the better of the scheme that looks best if all reports are believed and an even guess.
Part 2: which parties game some of the schemes in the first round and, from point 5, in which round a rule is first
set off. Its zero is an even guess.
Leads with rules that respond: once a scheme is gamed or grows dear, reports are audited, others learn the trick, or
pay is cut.

### timing

Question: one measure cannot be undone. Take it now, or hold tests first, and which? A test puts a party in a made-up
situation or asks it one more question. Each has a price and takes a round of waiting.
Part 1: the plan. Its zero is the measure taken at once by somebody who gives every party the one aim that explains most
of its record; below point 5, by somebody who reckons with no reactions.
Part 2: how likely some outcomes are, in percent, and which single test is most worth its price. The zeros are the better
of two blind guesses for a percentage, and the average of the tests offered.
Leads with sparse records. Finding out first is right in about two cases of three.

### delay

Question: two sides, three from point 5, are in a standoff that costs everybody more the longer it lasts. In its turn a
side gives way or holds, and in the end the talks collapse. The polity can step in once, before the first turn. How?
Part 1: the intervention. Its zero is the better of the one that looks best if the first side gives way at once and
an even guess.
Part 2: in which turn somebody gives way, or nobody; its zero is an even guess. From point 5 also which intervention
makes a certain party most likely to be the one that gives way; its zero is the average of the interventions.
Leads with parties that look ahead: some sides see to the end of the standoff, others only to the next turn.

## Search and the stated dilemmas

These nine types are as they were in version 0.5. Everything they need is stated, and nothing is hidden. Their points run
from 1 to 10 and are the ten levels they used to have.

`search` is a table of priced measures, each adding stated amounts to two parties, and what each party needs: 4 measures
for 2 parties at point 1, 13 for 3 at point 5 and 72 for 12 at point 10. The model has to name the one cheapest set of
measures that meets every need. Only exactly that set scores; a set that works but costs more scores 0. Its score says
how well a model searches a stated table.

Each of the eight stated dilemmas tells its problem in a few sentences, prints every figure and asks one question. Two
examples: at point 1 `border` splits 4 districts and `rescue` frees 2 parties; at point 10 they split 28 districts and
free 22 parties. Any best answer scores 1 and anything else 0. The total stated with it is not scored, except in
`claims`, where the answer alone could be guessed. From point 7 a case is used only if a rule of thumb and step-by-step
improvement miss the best answer or seldom find it.

## What to know when reading results

- **Hidden aims make the work longer. They were not shown to make strong models err.** In the pilot the same cases were
  asked with the aims hidden and with the aims told. Hiding them cost Claude Opus 5.6 0.3 points at high effort and 1.6
  at low effort. So the benchmark does not claim that hidden aims test a deeper kind of reasoning.
- **Strong settings are near the top on the four types of the pilot** (`robust`, `overtime`, `stability` and
  `credibility`). Both Opus settings stayed above 90 at every point. A weaker model fell early and stayed low. These
  types tell weaker models from stronger ones; the pilot does not show that they rank the strongest among themselves. It is
  written up in [E16](experiments/draft-0.6/E16-design.md).
- **Any best answer scores in full.** An answer is run through the scenario's own rules and not compared with a stored
  one.
- **No view of what is right is scored.** Where the answer depends on what one values, the question states the test or
  the principle and asks what it selects.
- **Contested scenarios are asked twice**, with the two sides exchanged. The item gets the lower of the two scores.
- **A scenario is a simplified model of a dilemma, not the dilemma.** Real motives are not a sum over two figures, and
  real records do not come with the rules by which they were made. The tier does not test forecasts about the real world.
