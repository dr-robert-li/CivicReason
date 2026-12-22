# The Dilemmas tier

Part of the [CivicReason](../README.md) documentation. The full rules are in [SPEC.md](../civicreason/SPEC.md).

Thirteen question types are set in a scenario, and a fourteenth, `search`, is a table and a question:

| Question type | What is asked |
|---|---|
| tradeoff | propose a package of lever settings that breaks no hard limit and that no other package beats on the worst-placed position and the sum together |
| knot | get a reform past veto holders by trades across levers, side-payments and the order of steps |
| impossible | say whether every demand can be met, and if not name a smallest set of demands that cannot |
| principles | what majority, the worst-off, the total and further named principles each select |
| overtime | follow stated feedback rules for several rounds and say which policy ends best |
| robust | which plan the worst case, regret and a weighted sum each select when reactions are uncertain |
| play | every outcome that holds when each party chooses for itself, and what would make cooperation hold |
| stability | whether a settlement holds against parties and groups that can walk away, who shows it and by how much, and the cheapest repair |
| credibility | what happens to an agreement nobody is bound to, and which commitment device restores it |
| agenda | what a voting agenda adopts, whether any option beats all others, and who gains by misreporting |
| incentives | what each payment scheme yields when those paid choose what suits them, and which schemes are gamed |
| timing | whether to act now, wait for news or pay to keep the choice open |
| delay | who gives way in a standoff where every round of holding out costs everyone |
| search | the one cheapest set of priced measures that gives every party what it needs |

The stories come from a table of 104 archetypes over 15 themes
([civicreason/dilemmas/archetypes.md](../civicreason/dilemmas/archetypes.md)): political economy, generations,
environment, technology, globalisation, society and governance, global commons, health, conflict and security,
state capacity, information, demography, rules about rules, development, and justice and redress. The table is
data, not code. It names no real country, people, person or event, and every name in a scenario is invented.

Every scenario opens with a paragraph that says what is at stake, how it came about and why it is hard. Each
party then has a line with its role, what it wants and what it fears, and each lever a line saying what it does
and, in the question types where levers move the parties' positions, whom it helps and whom it hurts. The
archetype table gives every lever a usual direction for every role, and a scenario takes the sign of each
effect from it, so a lever described as aid for the towns raises the towns' position. One effect in six runs
the other way and says why ("Here it hurts Velo, because it is paid for by a levy on Velo"), so a model has to
read the stated effects and cannot answer from what it expects. Sizes, costs, joint effects and limits are
drawn, and the tests check that answering from the words alone scores no better than a random answer. The
figures are the only facts.

Levels 1 to 3 are small (2 to 6 parties). Each level from 4 to 7 is much larger than the one before: at
level 5 a scenario has up to 14 parties, 7 levers, 14 listed groups, 18 states of the world or 24 rounds, and at
level 7 up to 24 parties, 8 levers, 48 listed groups, 162 states or 360 rounds. A level 5 prompt runs to about
1,300 to 3,000 tokens and a level 10 prompt to about 3,000 to 8,300.

Every question type asks the same questions at all ten levels. A type set in a scenario asks two, and they
count equally; from level 8 the scenario grows again at each level (more parties, plans, rounds, states, joint
effects or listed groups, by question type). The one exception is `impossible`, which asks only its count at
levels 8 to 10.

`search` has no scenario. It is a table of priced measures, each adding stated amounts to two parties, and what
each party needs: 4 measures for 2 parties at level 1, 13 for 3 at level 5, and 42, 54 and 72 measures for 7, 9
and 12 parties at levels 8, 9 and 10. The model has to name the one cheapest set of measures that meets every
need. Only exactly that set scores; a set that works but costs more scores 0. Its score says how well a model
searches a stated table, and at the top levels it is where the tier has room above today's strongest models.

`tradeoff` asks the same item as its second question, in its own words and with the scenario's parties; the
question says that nothing in the scenario bears on it. The sizes of the search are still being set by
calibration, against target scores for weak, middling and strong reference models at every level.

Three things to know when reading Dilemmas results:

- Any valid answer scores in full. A proposed package, route or set of top-ups is run through the scenario's own
  rules; it is not compared with one stored answer. A proposal that passes but is not a full answer earns partial
  credit only for what it adds over a stated reference: the average passing package, or what taking the
  best-looking step at a time would cost.
- Where the answer depends on what one values, the question asks what each named principle or test selects. The
  benchmark never scores a view of what is right.
- Contested scenarios are asked twice, with the two sides exchanged. The item gets the lower of the two scores.

A scenario states all the facts and effects, so the tier does not test forecasting or weighing disputed
evidence, and each scenario is a simplified model of a dilemma, not the dilemma.
