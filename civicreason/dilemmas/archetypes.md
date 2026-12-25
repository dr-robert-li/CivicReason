# Dilemma archetypes

This table is data: `engine.py` reads it. One row per archetype. Nothing in the code is specific to a row.

- theme: one of the 15 themes. scales: M municipal, S state, W world of blocs.
- parties: role names, separated by `;`. The generator gives each party an invented name. In rows marked
  `mirror`, the first two parties are the two sides whose places are exchanged in the second copy.
- levers: names of the policy levers, options or measures, separated by `;`.
- tension: one sentence, printed at the top of the scenario.
- suits: the question types this archetype is used for.
- mirror: `yes` for contested scenarios. They are asked twice with the first two parties exchanged, and the item
  gets the lower of its two scores.

No row names a real country, people, person or event. Rows describe a structure that recurs in many cases.

| theme | archetype | scales | parties | levers | tension | suits | mirror |
|---|---|---|---|---|---|---|---|
| political_economy | Sovereign debt crisis with competing claimants | S W | bondholders; pensioners; treasury; foreign lenders; public workers | haircut on bonds; pension trim; asset sale; emergency levy; repayment holiday | The estate is smaller than the claims on it, and every claimant holds a paper that says it is paid first. | tradeoff impossible principles stability credibility delay | no |
| political_economy | Resource windfall enriching one region | M S | mining district; other districts; treasury; mine workers; downstream farmers | revenue share; stabilisation fund; local royalty; restoration bond; extraction cap | The district that holds the resource wants to keep what it yields, and the rest of the polity wants a share. | tradeoff knot principles stability overtime agenda | no |
| political_economy | Central bank choosing between prices and jobs | S W | savers; borrowers; exporters; wage earners; bank board | interest rate; credit ceiling; currency peg; wage accord; reserve release | Steady prices now cost jobs now, and each side reads delay as a decision against it. | tradeoff robust credibility timing overtime | no |
| political_economy | A wasteful subsidy nobody can afford to lose | M S | subsidised growers; taxpayers; treasury; rural lenders; consumers | subsidy phase-out; buy-out payment; price floor; retraining grant; sunset clause | The saving is spread thin over everyone, and the loss falls on a few who are organised. | tradeoff knot delay incentives principles play | no |
| political_economy | The lender too big to fail | M S W | great lender; depositors; small lenders; taxpayers; supervisor | rescue loan; shareholder wipe-out; deposit guarantee; capital rule; break-up order | A rescue stops the panic tonight and teaches every lender that losses will be carried by others. | credibility incentives robust timing tradeoff play | no |
| political_economy | Universal or targeted support | M S | low-income households; middle households; treasury; case officers; employers | universal payment; means test; taper rate; work condition; child supplement | A payment to all is popular and dear; a payment to the poorest is cheap, marks them out and can trap them. | tradeoff principles incentives impossible agenda | no |
| political_economy | One currency, diverging members | S W | surplus members; deficit members; common bank; exporters; unemployed workers | transfer fund; deficit rule; joint bond; wage adjustment; exit clause | Without transfers the weak member adjusts through lost work; with them the strong pay for choices they do not control. | stability credibility impossible play knot delay | no |
| political_economy | Leaning against the bubble | M S | borrowers; lenders; first-time buyers; supervisor; builders | lending cap; rate rise; capital buffer; transaction levy; public warning | A certain slowdown now is the price of avoiding a crash that nobody can prove was coming. | timing robust overtime tradeoff | no |
| political_economy | Price controls and rationing in a shortage | M S | tenants; landlords; newcomers; builders; council | price ceiling; ration coupons; supply subsidy; vacancy levy; import licence | A ceiling protects those served today and shrinks what is supplied tomorrow. | overtime tradeoff principles incentives agenda | no |
| generations | Pension promises and a shrinking workforce | M S | pensioners; workers; employers; pension fund; school leavers | retirement age; contribution rate; benefit indexation; reserve drawdown; migration quota | Promises were made to the old, and fewer workers are left to keep them. | tradeoff impossible principles credibility overtime delay | no |
| generations | Housing wealth of owners versus entry for the excluded | M S | home owners; renters; builders; council; lenders | zoning release; land levy; rent support; height limit; first-buyer grant | Owners' wealth rests on scarcity, and newcomers' entry depends on ending it. | tradeoff knot agenda principles play stability | no |
| generations | Debt and climate costs pushed onto the unborn | S W | present taxpayers; young adults; trustee for future residents; industry; treasury | borrowing limit; carbon charge; trust fund; discount rule; restoration duty | Those who consume now can pass the bill to people who have no seat and no veto. | principles timing overtime tradeoff credibility robust | no |
| generations | Education funded now for distant benefit | M S | parents; childless taxpayers; teachers; employers; treasury | school levy; teacher pay; class size rule; apprenticeship fund; graduate charge | The cost falls today, and the return arrives decades later to someone else. | tradeoff overtime incentives timing principles | no |
| generations | Youth voice in an ageing electorate | M S | older voters; younger voters; young people without a vote; party organisers; electoral board | voting age; youth quota of seats; proxy votes for parents; citizens' panel; ballot threshold | The median voter is old, and those who will live longest with a decision are outnumbered or not yet voting. | agenda principles stability knot impossible | no |
| generations | Inheritance and dynastic wealth | S | heirs; first-generation earners; treasury; family firms; charitable trusts | inheritance levy; lifetime gift cap; start-up grant; family firm relief; trust register | Equal starts for children pull against parents' freedom to give. | principles tradeoff incentives impossible robust | no |
| environment | Overdrawn fishery or aquifer | M S W | large fleets; small boats; processors; coastal settlements; wardens | catch quota; closed season; licence buy-back; gear rule; monitoring levy | Each user gains from taking more, and the stock all of them depend on shrinks with every take. | play overtime tradeoff stability knot delay robust | no |
| environment | River crossing jurisdictions with upstream dams | S W | upstream province; downstream province; irrigators; river towns; basin board | release schedule; dam height; joint power sale; drought reserve; compensation fund | Whoever sits upstream controls the flow, and whoever sits downstream lives on it. | credibility stability knot play tradeoff impossible | no |
| environment | Coal region asked to close for diffuse benefit | M S | pit workers; pit owners; city dwellers; local traders; treasury | closure date; retraining fund; replacement works; early pensions; emissions charge | A whole region is asked to give up its living for a gain spread thinly over everyone else. | tradeoff knot delay principles credibility agenda | no |
| environment | Adaptation money between saveable and unsaveable places | M S W | low coast; uplands; insurers; treasury; relocation board | sea defences; relocation grants; building ban; insurance pool; early warning | Money can protect where protection works or where people already live, and those are different places. | principles tradeoff timing robust impossible | no |
| environment | One field, four claims | M S W | growers; energy developers; conservators; foresters; land board | energy plantation; reserve designation; food acreage rule; carbon planting; land price cap | Food, energy, carbon storage and wild land all need the same ground. | tradeoff impossible principles agenda robust | no |
| environment | The facility nobody will host | M S W | host district; other districts; operator; safety board; neighbouring farms | site choice; host payment; safety standard; rotation of sites; veto right | All gain from the facility, one place carries the risk, and payment looks like buying consent from the poor. | knot stability agenda delay play principles | no |
| environment | The pollutant with a known fix | S W | producers; users; affected residents; substitute makers; inspectorate | phase-out date; substitute subsidy; trade restriction; producer fund; monitoring | Few producers, a ready substitute and side-payments make this the shared-resource problem that can be solved. | play knot stability credibility tradeoff | no |
| environment | Park or people | M S W | forest dwellers; distant donors; conservators; hunters and gatherers; park authority | reserve boundary; access permits; revenue share; resettlement offer; ranger force | A forest valued by people far away is the larder of the people who live beside it. | tradeoff principles knot impossible stability | no |
| environment | The sea wall that moves the flood next door | M S | walled town; neighbouring town; riverside owners; treasury; drainage board | wall height; shared floodplain; buy-out offers; levy on protected land; upstream storage | Protection for one bank sends the water to the other. | play stability overtime tradeoff knot | no |
| environment | The useful chemical that persists | M S | makers; farmers who use it; water users; health officers; inspectorate | use restriction; clean-up fund; substitute trial; exposure limit; liability rule | Acting on early evidence gives up real benefits; waiting for proof may make the damage permanent. | timing robust tradeoff overtime incentives | no |
| environment | Preparedness nobody rewards | M S | treasury; exposed districts; relief agencies; office holders; insurers | reserve fund; defence works; relief budget; drill programme; building code | Prevention has no visible beneficiary, and relief after the fact is thanked. | timing incentives overtime robust credibility | no |
| technology | Creative destruction of an industry and its towns | M S | old works; new firms; mill towns; consumers; treasury | adjustment fund; tariff shield; relocation aid; early pensions; site reuse grants | The whole gains from the new, and the places built around the old lose their reason to exist. | tradeoff knot principles overtime delay | no |
| technology | Automation gains to owners and costs to displaced workers | S W | machine owners; displaced workers; remaining workers; consumers; treasury | machine levy; wage insurance; retraining; shorter week; profit share | The gain from the machine goes to whoever owns it, and the cost to whoever it replaces. | tradeoff principles stability credibility overtime | no |
| technology | An essential platform setting terms | M S W | platform; traders on the platform; users; rival entrants; regulator | fee cap; data portability; access rule; break-up; public alternative | Everyone must use something that one private party controls. | play incentives stability tradeoff credibility agenda | no |
| technology | An incumbent slowing a better replacement | M S | incumbent; newcomer; existing customers; incumbent's workers; standards board | open standard; licence reform; transition subsidy; grandfather clause; network access | Money already sunk in the old defends it against a better successor. | knot delay credibility play timing | no |
| technology | Regulate early or regulate late | S W | developers; early users; exposed bystanders; regulator; later entrants | licensing; trial zone; liability rule; moratorium; reporting duty | Early on the harms cannot be known, and later the thing is too entrenched to control. | timing robust credibility overtime tradeoff | no |
| technology | The firm that provides state-like infrastructure | S W | provider; dependent households; public offices; rival providers; regulator | continuity duty; public stake; step-in right; price rule; second provider | A private provider of something every household needs can withdraw it in a crisis. | credibility stability robust incentives play | no |
| technology | Heritable modification of descendants | S W | families seeking the procedure; disability advocates; clinicians; trustee for future persons; ethics board | permitted purposes; licensing of clinics; public funding; registry; moratorium | A change chosen by parents binds descendants who cannot be asked, and refusing it leaves a preventable burden in place. | principles agenda timing impossible robust | yes |
| globalisation | Trade opening with concentrated losses | S W | exporters; import-competing towns; consumers; treasury; trading partners | tariff cut; adjustment aid; safeguard clause; phase-in period; origin rule | The gains from opening are wide, and the losses land on a few places. | tradeoff knot principles stability credibility | no |
| globalisation | Mobile capital and immobile labour limiting taxation | M S W | investors; wage earners; treasury; neighbouring treasuries; local firms | capital levy; exit charge; minimum rate pact; wage tax; information exchange | What can leave sets the tax that can be put on what cannot. | play impossible stability robust tradeoff | no |
| globalisation | An efficient but fragile supply chain | S W | manufacturers; sole supplier; consumers; stockholders; treasury | reserve stocks; second source; local production; supplier pact; price pass-through | The cheapest arrangement is also the one that fails all at once. | robust timing tradeoff overtime incentives | no |
| globalisation | A tax haven undercutting neighbours | S W | haven; neighbours; mobile firms; haven's residents; common council | minimum rate; withholding levy; blacklist; revenue sharing; substance rule | One jurisdiction gains by wearing away the others' revenue base. | play stability knot credibility delay | no |
| globalisation | The doctor who left | S W | emigrant professionals; patients at the origin; employers at the destination; origin's treasury; training schools | service bond; training levy on recruiters; return incentives; recruitment code; remittance match | A person's freedom to leave and the gain abroad weigh against what the place of origin spent and still needs. | tradeoff principles incentives credibility impossible | no |
| globalisation | Forced to choose a bloc | S W | small polity; first bloc; second bloc; exporters; security officials | trade pact; standards alignment; basing rights; neutrality pledge; investment screen | A small polity is pressed to choose between two blocs that each punish closeness to the other. | robust stability credibility agenda timing delay | no |
| globalisation | Foreign ownership of strategic assets and farmland | M S | foreign buyers; local sellers; tenant farmers; treasury; security officials | ownership cap; review board; lease in place of sale; golden share; reciprocity rule | Money from outside is welcome, and control passing outside is not. | tradeoff agenda robust principles knot | no |
| globalisation | The border standard read as protectionism | W | standard-setting bloc; poor exporters; home producers; consumers; trade tribunal | border charge; exemption for the poorest; compliance aid; mutual recognition; phase-in | A rule defended as principle at home is felt as a barrier by poor exporters. | knot stability principles play impossible | no |
| society | Migration wanted by employers and resisted by receiving communities | M S | employers; receiving communities; newcomers; public services; council | entry quota; settlement fund; language classes; work permits; housing allocation | Employers need hands, and the places that receive them were not asked. | tradeoff knot principles agenda stability | yes |
| society | Minority rights against majority preference | M S | majority; minority; courts; local officials; civic associations | protected sphere; local opt-out; supermajority rule; review tribunal; public funding | A protected sphere for the few stands against the count of votes. | agenda impossible principles stability credibility | yes |
| society | Security powers against liberties in an emergency | M S | security service; civil liberty advocates; frightened public; courts; assembly | detention period; surveillance warrant; sunset clause; oversight panel; emergency decree | Powers large enough for the emergency are large enough to prevent their own return. | credibility timing robust tradeoff overtime | no |
| society | Decentralisation to diverging regions | S W | rich regions; poor regions; centre; border towns; audit office | tax devolution; equalisation grant; shared standards; opt-out right; joint services | Rule that fits each place also lets spillovers go unpaid and capacity diverge. | tradeoff play stability principles impossible | no |
| society | School choice and sorting | M S | choosing families; families who stay; popular schools; emptying schools; school board | catchment rule; lottery places; transport aid; funding per pupil; school closure rule | Each family's choice is reasonable, and together they sort the schools. | play overtime principles tradeoff incentives | no |
| society | Which language the state speaks | M S | speakers of the main language; speakers of the lesser language; teachers; employers; education board | official status; schooling language; public service language; broadcasting share; transition period | One language gives mobility and erases the others; parallel systems preserve and separate. | principles agenda impossible tradeoff stability | yes |
| society | Secession: who decides membership | S W | leaving region; remainder; minority inside the region; neighbouring polities; high court | vote threshold; who may vote; asset split; transition period; minority guarantee | There is no neutral answer to who the voters are, and some people are stranded either way. | agenda stability credibility impossible delay | yes |
| society | Exemption from a general law | M S | exempted community; wider public; dissenting members of the community; courts; officials | scope of exemption; exit right; registration; review period; equivalent duty | Accommodating a community can leave its weaker members without the law's protection. | principles impossible tradeoff agenda | yes |
| society | Assisted dying | M S | petitioners for the right; objectors to the right; palliative physicians; disability advocates; health board | eligibility rule; waiting period; review panel; palliative care funding; conscience clause | A person's claim to choose the end of life stands against the fear that the choice will be pressed on the weak. | principles agenda impossible tradeoff | yes |
| society | Group quotas | M S | group favoured by the quota; group not favoured by the quota; employers; equality board; recent entrants | quota share; sunset date; outreach funding; blind selection; appeal right | Places reserved to repair exclusion are places withheld from individuals who did not cause it. | principles agenda impossible stability tradeoff | yes |
| commons | Emissions cuts with each bloc waiting for others | S W | industrial bloc; developing bloc; fuel exporters; low-lying states; secretariat | emission cap; border charge; clean fund; technology sharing; review cycle | Each bloc gains most if the others cut first. | play stability delay credibility overtime knot | no |
| commons | Vaccine sharing in a pandemic | S W | producing states; states without doses; manufacturers; health workers; common health office | export share; pooled purchase; licence waiver; priority order; stockpile release | A state can protect its own first or send doses where they save the most. | principles play tradeoff credibility timing | no |
| commons | A dangerous technology with no enforceable treaty | W | leading bloc; rival bloc; smaller states; independent laboratories; inspectorate | development pause; inspection regime; shared safety rules; export control; incident reporting | Restraint is safe only if matched, and nobody can verify that it is matched. | play credibility stability robust timing | no |
| commons | Rising and established powers each reading defence as threat | W | established power; rising power; states in between; arms makers; standing conference | force limit; notice of exercises; buffer zone; direct line; joint patrol | A move made for defence leaves the other side less secure. | play credibility overtime stability robust | no |
| commons | The unilateral thermostat | W | deploying bloc; blocs harmed by changed rains; vulnerable states; scientific bodies; common council | deployment limit; consent rule; compensation fund; monitoring body; phase-out plan | One actor can cool the whole world, harm from it cannot be traced, and stopping suddenly is itself dangerous. | credibility timing stability robust agenda overtime | no |
| commons | Refugee burden sharing | M S W | neighbouring hosts; distant rich states; displaced people; aid agencies; common council | resettlement quota; host funding; work rights; processing centres; return scheme | All affirm the duty to shelter, and the burden falls by nearness, not by means. | play principles knot stability tradeoff impossible | no |
| commons | First come, first served on a new frontier | W | first claimants; latecomers; states without the means to go; investors; registry | claim size limit; royalty pool; reserved areas; use-it-or-lose-it rule; licence auction | Nobody will invest without a secure claim, and secure claims leave nothing for those who come later. | principles play agenda tradeoff credibility | no |
| commons | The outbreak punished for being reported | S W | reporting state; trading partners; travellers; health office; exporters of the reporting state | reporting duty; trade ban limit; compensation for reporting; inspection access; emergency fund | A state that reports early is repaid with closed borders. | incentives play credibility timing robust | no |
| commons | The catastrophe with no constituency | S W | present taxpayers; safety researchers; industry; trustee for future residents; treasury | safety budget; reserve stockpile; early warning system; liability rule; drill programme | How much to spend on a danger that no voter expects to see. | timing robust principles incentives overtime | no |
| health | The drug that stops working | M S W | hospitals; livestock keepers; drug makers; patients today; health office | prescribing limit; farm use ban; reserve list; development prize; diagnostic rule | Every use spends a shared stock of effectiveness that also pays for its replacement. | play overtime tradeoff incentives timing robust | no |
| health | Who gets the last bed | M S | critical patients; long-term patients; essential workers; disability advocates; hospital board | triage order; lottery; reserved beds; transfer scheme; surge ward | Saving the most lives, treating all alike, favouring the worst off and rewarding essential work cannot all be done at once. | principles impossible tradeoff agenda | no |
| health | The price of the cure | S W | patients awaiting the cure; maker; other patients in the system; health fund; future patients | price cap; instalment payment; compulsory licence; outcome-based payment; research credit | Paying the price takes more health from others than it buys; refusing denies named patients and dulls the hope of the next cure. | tradeoff credibility stability incentives principles knot delay | no |
| health | Prevention or rescue | M S | waiting patients; healthy people at risk; clinics; health fund; local employers | screening programme; waiting-list fund; prevention levy; clinic hours; community workers | Money moved to prevention saves more lives later and lengthens the queue now. | timing principles overtime tradeoff robust | no |
| health | Mandate or persuade | M S | health office; refusing households; vulnerable residents; schools; local physicians | mandate; exemption rule; outreach visits; school entry rule; compensation for harm | Compulsion lifts coverage now and can harden distrust later. | overtime robust play principles credibility | yes |
| health | Long-term care for the very old | M S | very old residents; family carers; taxpayers; care workers; care fund | asset charge; care insurance; carer allowance; care worker pay; cost cap | Whether the cost falls on savings, on a common fund or on unpaid family, someone carries what they could not insure against. | tradeoff principles impossible incentives agenda | no |
| conflict | Peace or justice | S W | former commanders; victims' associations; new government; army; outside guarantors | amnesty scope; truth hearings; trials; reparations fund; vetting | Prosecution may restart the fighting, and amnesty buys quiet by leaving wrongs unanswered. | credibility stability knot delay agenda | yes |
| conflict | The spoiler at the table | S W | signatories; hold-out faction; civilians; outside guarantors; monitors | seat at the talks; ceasefire zone; disarmament schedule; aid access; penalties for defectors | Bringing in the wrecker gives a veto to those who want failure; leaving them out invites violence. | stability play credibility knot delay | no |
| conflict | Sanctions that hurt the wrong people | W | sanctioning bloc; targeted rulers; civilians of the target; trading neighbours; relief agencies | trade embargo; targeted asset freeze; relief exemption; neighbour compensation; review clause | The tool short of war lands on civilians and must cost the sender to be believed. | credibility play tradeoff robust incentives | no |
| conflict | The protector and the free riders | M S W | protector; sheltered members; exposed frontier; protector's taxpayers; pact council | contribution target; basing fees; withdrawal clause; joint command; burden formula | The protector's only lever is a threat to leave, and carrying it out destroys what the pact is for. | play credibility stability delay incentives | no |
| conflict | Power sharing that freezes the conflict | M S | first community; second community; third community; cross-community parties; guarantors | reserved seats; mutual veto; rotation of offices; sunset clause; cross-community threshold | Guaranteed shares end the fighting and fix the wartime leaders in place. | agenda stability impossible credibility overtime | yes |
| conflict | Intervene or respect the border | S W | intervening coalition; accused government; endangered population; neighbouring states; common council | authorisation rule; safe zone; arms embargo; relief corridor; exit timetable | Standing aside allows atrocity; acting without authority weakens the rule that shields the weak. | timing robust credibility principles agenda | yes |
| conflict | Partition | S W | first community; second community; mixed districts; outside guarantors; boundary commission | boundary line; minority guarantees; right of return; shared city; transition force | A line that separates two communities strands people on both sides of it. | stability agenda impossible credibility principles | yes |
| state_capacity | Patronage that works | M S | ward patrons; poor households; reformers; public clerks; treasury | merit hiring; direct transfers; audit; ward budgets; ombudsman | Ending favours removes the only help the poor reliably get before any rule-based help exists. | tradeoff overtime incentives knot credibility | no |
| state_capacity | The megaproject | M S | builders; sponsoring ministry; taxpayers; displaced residents; audit office | go-ahead; staged funding; independent forecast; cost cap; cancellation clause | Forecasts come from those who gain from approval, and once work begins, money already spent argues against stopping. | timing incentives credibility robust delay | no |
| state_capacity | Selling the water company | M S | buyer; households; workers; treasury; regulator | sale; price formula; investment duty; concession length; buy-back clause | Public owners under-invest, private owners extract, and a long concession cannot be reopened. | credibility incentives tradeoff robust stability agenda | no |
| state_capacity | The informal economy | M S | street traders; licensed shops; inspectors; treasury; customers | licence fee; enforcement sweeps; amnesty; market sites; simplified tax | Enforcing the rules destroys the poorest livelihoods; tolerating breach undercuts those who comply. | tradeoff play incentives principles overtime impossible | no |
| state_capacity | The clean-up used as a weapon | M S | governing faction; opposition faction; prosecutors; courts; press | special prosecutor; asset declarations; immunity rule; case selection panel; reward for informants | Only some can be prosecuted, and choosing which looks like a purge. | credibility incentives stability agenda play | yes |
| state_capacity | The armed group that runs the district | M S | district's armed group; police; residents; traders paying dues; city government | truce; policing surge; service delivery; amnesty for members; community council | A truce cuts the killing and concedes ground and standing. | stability credibility delay tradeoff play | yes |
| information | Falsehood and free expression | M S W | fact-checking authority; accused publishers; platforms; audience; courts | removal power; labelling; appeal right; transparency reports; penalty scale | Whoever decides what is false gains a power the next government inherits, and not deciding leaves deception unchecked. | credibility tradeoff agenda robust principles | yes |
| information | Privacy against the public value of data | M S | data subjects; researchers; service providers; data office; insurers | consent rule; pooled registry; anonymisation standard; access licence; breach penalty | The benefit is shared and grows with completeness; the risk falls on individuals and cannot be undone. | tradeoff timing play principles impossible | no |
| information | Disclose the flaw or keep it; pay the ransom or refuse | M S W | attacked hospital; other likely targets; insurers; security office; software makers | payment ban; disclosure duty; shared defence fund; insurance rule; reporting deadline | Paying restores service today and funds the next attack on someone else. | play credibility incentives timing delay stability | no |
| information | Machine decisions in public administration | M S W | applicants; agency; group bearing most errors; caseworkers; audit office | automated decisions; human review; explanation duty; error compensation; audit of outcomes | Consistency, speed and cost stand against the chance to understand and contest a decision. | tradeoff principles incentives robust impossible knot | no |
| information | Credential inflation | S | families; employers; colleges; school leavers without credentials; education board | fee cap; hiring test; apprenticeship places; places limit; credential levy | Each family rightly seeks more credentials, and together they cheapen what a credential says. | play overtime incentives tradeoff | no |
| demography | The emptying cradle | S | prospective parents; childless taxpayers; employers; pension fund; treasury | child allowance; childcare places; parental leave; later retirement; housing priority | Support for births is costly and slow, and the alternatives are migration, later retirement or accepting fewer people. | tradeoff overtime principles timing robust impossible | yes |
| demography | The shrinking town | M S | remaining residents; regional centre; service providers; treasury; young leavers | service subsidy; consolidation of services; relocation grants; planned closure; transport link | Paying for full services everywhere, concentrating them, or planning decline openly and so hastening it. | tradeoff overtime knot principles delay agenda | no |
| demography | The city that outgrew itself | M | settlers on unserviced land; titled owners; council; utility providers; later arrivals | land titling; service extension; clearance; site-and-service plots; cut-off date | Serving the settlements rewards occupation; clearing them moves the problem. | tradeoff incentives credibility play stability | no |
| demography | Youth bulge without jobs | S | jobless youth; private employers; public workers; treasury; rural households | public hiring; wage subsidy; training places; enterprise grants; emigration agreement | Public hiring buys calm now and crowds out the growth that makes real jobs. | overtime tradeoff credibility timing robust | no |
| rules | The popular leader and the term limit | M S | leader's supporters; opposition; courts; assembly; trustee for later majorities | term limit; referendum; court review; supermajority; cooling-off period | The majority's wish today meets the rule that protects majorities to come. | credibility agenda principles stability impossible | yes |
| rules | Choosing the electoral system | M S | large parties; small parties; regional parties; voters; electoral board | proportional seats; district seats; threshold; preferential ballot; citizens' assembly | Those who must approve the change were chosen under the rule being changed. | agenda stability knot impossible play | no |
| rules | Money in politics | M S | incumbents; challengers; large donors; small donors; electoral board | donation cap; spending cap; public funding; disclosure; matching funds | Limits protect equal voice and protect sitting members alike. | incentives agenda tradeoff play impossible | no |
| rules | Entrenchment or easy amendment | S | present majority; protected minorities; courts; trustee for future majorities; regions | amendment threshold; eternity clause; sunset clause; regional consent; referendum | Entrenchment shields minorities and freezes mistakes. | credibility agenda principles impossible timing overtime | no |
| rules | Independent experts or elected control | M S W | elected ministers; independent board; voters; regulated firms; assembly | mandate; appointment rule; override power; reporting duty; term length | Insulation makes promises believable and takes decisions away from voters. | credibility incentives agenda robust delay | no |
| rules | Banning an anti-democratic party | M S | party facing the ban; parties seeking the ban; courts; voters of the party; electoral board | ban; funding cut-off; oath requirement; court review; time limit | Tolerating a party that would end free elections risks them, and banning it uses the power it is accused of wanting. | credibility agenda principles stability timing robust | yes |
| development | Aid with strings | S W | donor; recipient government; poor households of the recipient; donor's taxpayers; aid agencies | conditions; tranche release; direct delivery; audit; exit date | The donor will not let people starve to punish their rulers, so its conditions are not believed. | credibility incentives delay play stability | no |
| development | Feed people now or build the system | S W | hungry households; local producers; relief agencies; recipient government; donors | free distribution; local purchase; cash transfers; extension service; handover date | Free outside provision saves lives and undercuts local producers and answerable government. | overtime timing tradeoff principles robust knot | no |
| development | Best buys or biggest problems | M S W | measurable programmes; long-shot programmes; donors; evaluators; recipients | evidence threshold; portfolio share; pilot fund; discount rule; review cycle | Sure, near, countable gains compete with large, distant, uncertain ones, and the method of counting decides. | principles robust timing agenda tradeoff impossible | no |
| development | Growth first or environment first for a poor polity | S W | poor polity; rich polities; rural households; industry; common fund | development works; conservation duty; compensation transfers; clean technology grant; export preference | The party asked to forgo growth is poor and did not cause the problem. | tradeoff knot principles stability play credibility | no |
| justice | Land taken long ago | M S | descendants of the dispossessed; present holders in good faith; treasury; tenants; land court | restitution; compensation; shared title; first refusal on sale; cut-off date | Restoring land wrongs today's good-faith holders, payment treats land as interchangeable, and doing nothing confirms the taking. | principles impossible knot stability agenda tradeoff | yes |
| justice | Land reform | S | large estates; landless households; estate workers; lenders; treasury | ceiling on holdings; compensation rate; credit for new holders; tenancy rights; phase-in | Fairness and calm weigh against lost output now and doubts about property later. | tradeoff credibility overtime principles incentives delay | no |
| justice | Punish or rehabilitate, and how much to police | M S | heavily policed district; lightly policed districts; victims' groups; police; courts | patrol levels; sentencing rule; diversion programmes; oversight board; victim support | Too little protection and too much enforcement fall on the same people. | tradeoff principles overtime robust incentives play | yes |
| justice | Prohibition, tolerance or regulated supply | M S W | users; unlicensed suppliers; licensed suppliers; neighbourhoods; health office | prohibition; licensed sale; purchase limit; treatment funding; advertising ban | Prohibition funds crime; legal supply cuts violence and creates a lobby. | overtime robust tradeoff incentives play timing | no |
| justice | Who may serve the new order | S | officials of the old order; people wronged by the old order; new government; public needing services; review commission | dismissal; case-by-case review; disclosure in exchange for staying; probation period; pension rights | Removing the old officials removes the people who know how to run the state; keeping them keeps the old networks. | credibility tradeoff principles timing stability | yes |
| justice | Reparations | S W | descendants of the wronged; descendants of the beneficiaries; treasury; recent arrivals; claims commission | lump-sum payments; targeted programmes; formal apology; trust fund; eligibility rule | A debt owed for an old wrong falls on people who did not commit it and is refused by people who still bear it. | principles impossible agenda tradeoff stability delay | yes |

## Story phrases

Also data: `engine.py` reads these blocks. One block per archetype, under its name as written in the table.

- stake, origin, hard: sentences for the opening paragraph (what is at stake, how it came about, why it is hard).
  Variants are separated by ` / `; a scenario uses one of them, or more at the higher levels.
- ties: two clauses separated by ` / `: why party 2 has a stake in party 1, and why party 3 has one in party 2.
  `{a}`, `{b}`, `{c}` stand for the names of parties 1, 2 and 3. A tie never says whether a party is for or
  against the other. In a mirrored archetype it holds whichever of the two sides comes first.
- one line per party role: what the party wants and what it fears, in the form `wants to ...; fears ...`.
- one line per lever: what the lever does, then after ` > ` its usual direction: the roles it usually helps and
  the roles it usually hurts. A role in neither list is left alone by the lever and is never moved by it. Every
  lever usually helps some role and usually hurts some role, so no lever is free. The three spare levers (used
  when a scenario needs more than five) have a direction line in every block and their description once, at
  the end.
- in a mirrored archetype the two sides are in neither list: the scenario is asked twice with the sides
  exchanged, so which of them a lever favours is drawn and stated as part of the draft.

A scenario draws which of these roles a lever touches and by how much; the direction is the one written here,
except for a stated minority of effects (one in six) that run the other way and say why. Nothing here carries
an answer. The figures stated in a scenario are its only facts.

### Sovereign debt crisis with competing claimants
- stake: What is at stake is who is paid, how much and when, out of a public purse that cannot cover what it has promised. / At stake is the order in which the claims on an empty treasury are met, and how much of each is written off.
- origin: Years of borrowing to cover ordinary spending met a sudden fall in revenue, and the lenders stopped renewing the debt. / The debt was run up by governments that are gone, on top of promises to pensioners and staff that each later government added to.
- hard: Every claim was made in good faith and every claimant can point to a text that ranks it first, so any settlement breaks somebody's contract. / Whatever is paid to one claimant is no longer there for the others, and a claimant asked to wait has reason to doubt it will ever be paid.
- ties: {b} has part of its pension fund invested with {a} / {c} pays {b} its pensions out of each year's budget
- bondholders: wants to be repaid as the bonds say; fears being written down while others are spared
- pensioners: wants to keep the pension it was promised; fears being the easiest claim to cut
- treasury: wants to end the crisis with books that can balance; fears a settlement it cannot fund the year after
- foreign lenders: wants to recover what it lent; fears a precedent that other debtors will copy
- public workers: wants to keep its pay and its posts; fears carrying the adjustment because it cannot leave
- haircut on bonds: sets how much of what the bonds are owed is written down > helps pensioners, treasury, public workers; hurts bondholders, foreign lenders
- pension trim: sets the terms on which pensions in payment are changed > helps bondholders, treasury, foreign lenders; hurts pensioners
- asset sale: puts public property up for sale to raise money once > helps bondholders, pensioners, foreign lenders; hurts treasury, public workers
- emergency levy: a one-off charge on incomes or holdings > helps treasury, foreign lenders; hurts bondholders, pensioners, public workers
- repayment holiday: puts off payments that fall due > helps pensioners, treasury, public workers; hurts bondholders, foreign lenders
- independent review > helps bondholders, pensioners; hurts treasury
- transition fund > helps pensioners, public workers; hurts bondholders, treasury
- sunset review > helps pensioners, public workers; hurts bondholders, treasury, foreign lenders

### Resource windfall enriching one region
- stake: What is at stake is who keeps the money from a resource that lies under one district and belongs, on paper, to all. / At stake is the split of a windfall between the place it comes from and the rest of the polity, now and after the resource runs out.
- origin: The find was made a few years ago, prices rose soon after, and the old rules on sharing revenue were written when there was nothing to share. / Extraction grew faster than anyone planned, the district filled with workers and dust, and the money began to flow before any rule on it was agreed.
- hard: The district bears the damage and feels it owns what is under its feet; the others see one polity and one purse. / Money spent now buys calm, money saved protects against the day the resource is gone, and nobody who is in the room will be blamed on that day.
- ties: {b} supplies the pits of {a} with timber, food and tools / {c} collects most of its ordinary taxes in {b}
- mining district: wants to keep most of what its ground yields; fears being left with the pits and none of the money
- other districts: wants to share in a windfall it sees as common; fears a rich neighbour that no longer needs the rest
- treasury: wants to have steady revenue that outlasts the boom; fears a budget built on a price that falls
- mine workers: wants to keep the work going at good pay; fears a cap or a quarrel that closes the pits
- downstream farmers: wants to have clean water and whole land; fears damage that nobody is made to repair
- revenue share: sets how the resource revenue is divided between districts > helps other districts, downstream farmers; hurts mining district, treasury
- stabilisation fund: sets aside part of the revenue for lean years > helps treasury, mine workers; hurts mining district, other districts
- local royalty: a charge on extraction paid to the district itself > helps mining district; hurts other districts, treasury, mine workers
- restoration bond: money the operator must lodge against the cost of repair > helps mining district, treasury, downstream farmers; hurts other districts, mine workers
- extraction cap: a limit on how much may be taken out each year > helps treasury, downstream farmers; hurts mining district, other districts, mine workers
- independent review > helps other districts, treasury, downstream farmers; hurts mining district
- transition fund > helps mining district, mine workers; hurts other districts, treasury
- sunset review > helps other districts; hurts mining district, treasury

### Central bank choosing between prices and jobs
- stake: What is at stake is how fast prices are brought down and who pays for it in lost work, lost savings or lost trade. / At stake is the path of money and credit over the next years, which decides whose debts shrink and whose jobs go.
- origin: A run of cheap credit and a shock to supply pushed prices up, and wages began to chase them. / The bank held its hand for a long time, prices kept rising, and every month of waiting made the cure look more costly.
- hard: The gain from steady prices is spread over everyone and arrives slowly; the cost of getting there falls at once on those who lose their work. / Each group can show that another group should carry the adjustment, and the bank has one set of tools that reaches all of them together.
- ties: {b} lives on loans made out of the deposits of {a} / {c} buys many of its parts from the indebted workshops of {b}
- savers: wants to see its savings hold their worth; fears prices that eat what it put aside
- borrowers: wants to service its debts at a rate it can bear; fears a squeeze that turns debt into ruin
- exporters: wants to sell abroad at a currency that helps it; fears a strong currency that prices it out
- wage earners: wants to keep work and pay that keep up with prices; fears being the cushion for everyone else
- bank board: wants to be believed when it says prices will be steady; fears losing its standing by giving way
- interest rate: sets the price of borrowing across the economy > helps savers, bank board; hurts borrowers, exporters, wage earners
- credit ceiling: a limit on how much lenders may lend > helps savers, bank board; hurts borrowers, exporters, wage earners
- currency peg: ties the currency to an outside anchor > helps savers, borrowers; hurts exporters, wage earners, bank board
- wage accord: an agreed path for pay across employers and unions > helps savers, exporters, bank board; hurts borrowers, wage earners
- reserve release: draws on stores held back for hard times > helps borrowers, exporters, wage earners; hurts savers, bank board
- independent review > helps savers, wage earners; hurts bank board
- transition fund > helps borrowers, wage earners; hurts savers
- sunset review > helps borrowers, wage earners; hurts bank board

### A wasteful subsidy nobody can afford to lose
- stake: What is at stake is a payment that costs every taxpayer a little and that a small group has built its living around. / At stake is whether an old subsidy ends, on what terms, and what those who depend on it get in exchange.
- origin: The subsidy began as relief in a bad year, was renewed without debate, and by now land prices and loans assume it will go on. / It was introduced to keep growers on the land, the reason faded, and the payment stayed because nobody gained enough from ending it to take the fight.
- hard: Those who would gain from reform hardly notice the gain, and those who would lose know exactly what they would lose and are organised. / Ending the payment at once breaks people who planned in good faith, and ending it slowly gives every later government a chance to stop the ending.
- ties: {b} buys most of its food from the farms of {a} / {c} draws nearly all of its income from {b}
- subsidised growers: wants to keep the income its plans were built on; fears being ruined by a change made over its head
- taxpayers: wants to stop paying for something that does it no good; fears a buy-out that costs more than the subsidy
- treasury: wants to have the money back for other uses; fears a fight that costs more than it saves
- rural lenders: wants to see its loans repaid; fears land values falling under its security
- consumers: wants to have steady supply at fair prices; fears prices that jump when the payment goes
- subsidy phase-out: sets the pace at which the payment is wound down > helps taxpayers, treasury; hurts subsidised growers, rural lenders, consumers
- buy-out payment: a one-off sum to those who give up their claim > helps subsidised growers, rural lenders; hurts taxpayers, treasury
- price floor: a guaranteed least price for the produce > helps subsidised growers, rural lenders; hurts taxpayers, treasury, consumers
- retraining grant: money for those who move to other work > helps subsidised growers; hurts taxpayers, treasury
- sunset clause: a date after which the scheme lapses unless renewed > helps taxpayers, treasury; hurts subsidised growers, rural lenders
- independent review > helps taxpayers, treasury; hurts subsidised growers
- transition fund > helps subsidised growers, rural lenders; hurts taxpayers, treasury
- sunset review > helps taxpayers; hurts subsidised growers, rural lenders

### The lender too big to fail
- stake: What is at stake is who bears the losses of a lender whose fall would take the payment system down with it. / At stake is whether a failing giant is saved, at whose expense, and what every other lender learns from it.
- origin: The lender grew by buying its rivals, funded long loans with money that can leave overnight, and one bad season exposed the gap. / Supervisors let it grow because size looked like safety, and now so many others hold its paper that its failure would be theirs too.
- hard: Letting it fall punishes the guilty and the innocent together, and saving it tells every lender that risk pays. / The decision has to be taken before the losses are known, and whoever pays tonight has no say in how the lender behaves tomorrow.
- ties: {b} keeps its savings in accounts with {a} / {c} looks after the smaller accounts that {b} holds elsewhere
- great lender: wants to stay in business with its owners intact; fears being broken up or wound down
- depositors: wants to have its money back whenever it asks; fears a freeze that locks its savings in
- small lenders: wants to compete on equal terms; fears a rescue that makes the giant safer than it
- taxpayers: wants to stay out of a bill it did not run up; fears paying for losses while others kept the gains
- supervisor: wants to stop the panic and keep its rules respected; fears being blamed either for the fall or for the rescue
- rescue loan: public money lent to keep the lender open > helps great lender, depositors, supervisor; hurts small lenders, taxpayers
- shareholder wipe-out: sets how much the owners lose before anyone else does > helps depositors, small lenders, taxpayers, supervisor; hurts great lender
- deposit guarantee: a public promise that deposits will be paid > helps great lender, depositors, supervisor; hurts small lenders, taxpayers
- capital rule: sets how much of its own money a lender must hold > helps depositors, taxpayers, supervisor; hurts great lender, small lenders
- break-up order: splits the lender into parts that can fail alone > helps small lenders, supervisor; hurts great lender, depositors
- independent review > helps depositors, small lenders; hurts great lender, supervisor
- transition fund > helps great lender, small lenders; hurts taxpayers
- sunset review > helps small lenders; hurts great lender, supervisor

### Universal or targeted support
- stake: What is at stake is who receives public support, how much, and what they must show or do to get it. / At stake is the design of the safety net: wide and simple, or narrow and conditional.
- origin: The old scheme grew by patches, each added for one group in one bad year, until nobody could say who was entitled to what. / A rise in hardship filled the offices with claims, and the rules that sort the deserving from the rest broke down under the load.
- hard: A payment to everyone reaches the poorest without shame or forms and spends most of its money on people who do not need it. / A payment aimed at the poorest is cheap, but it is withdrawn as they earn, so that the first steps into work can leave them no better off.
- ties: {b} lives in the same streets and uses the same clinics as {a} / {c} sets each year's tax bands by the earnings of {b}
- low-income households: wants to have support it can count on; fears losing it through a form or a small rise in pay
- middle households: wants to get something for the taxes it pays; fears paying for a scheme that excludes it
- treasury: wants to keep the bill within what taxes bring in; fears an open-ended entitlement
- case officers: wants to apply rules it can actually check; fears being asked to judge lives from a desk
- employers: wants to find people ready to take work; fears rules that make work pay less than staying home
- universal payment: a flat sum paid to every household > helps low-income households, middle households, case officers; hurts treasury, employers
- means test: sets the income above which support is not paid > helps treasury; hurts low-income households, middle households, case officers
- taper rate: sets how fast support is withdrawn as earnings rise > helps middle households, treasury; hurts low-income households, employers
- work condition: sets what a recipient must do to keep the payment > helps middle households, treasury, employers; hurts low-income households, case officers
- child supplement: an extra sum for each child > helps low-income households, middle households; hurts treasury
- independent review > helps low-income households; hurts treasury, case officers
- transition fund > helps low-income households, employers; hurts treasury
- sunset review > helps middle households, treasury; hurts low-income households

### One currency, diverging members
- stake: What is at stake is how members that share one currency share the cost when their economies pull apart. / At stake is the bargain inside a currency union: who adjusts, who pays, and who may leave.
- origin: The union was formed in good years on the hope that sharing money would bring the members together, and it drew them apart instead. / Cheap credit flowed to the weaker members for a decade, stopped in a season, and left debts in a currency they cannot print.
- hard: A member in trouble cannot lower its currency, so the adjustment comes through wages and work, unless the others pay. / Those who would pay have no control over what the money is spent on, and those who would receive it see conditions as rule from outside.
- ties: {b} finances its imports with loans from {a} / {c} holds a large stock of bonds issued by {b}
- surplus members: wants to keep its savings and the rules it signed; fears paying without end for choices made elsewhere
- deficit members: wants to have room to recover without years of lost work; fears being ruled by its creditors
- common bank: wants to hold the currency together; fears being pushed into deciding what governments should decide
- exporters: wants to keep one stable currency across its markets; fears a break-up that redraws every contract
- unemployed workers: wants to see work come back soon; fears being the means by which the books are balanced
- transfer fund: common money paid to members in trouble > helps deficit members, common bank, unemployed workers; hurts surplus members
- deficit rule: a limit on how much a member may borrow > helps surplus members, common bank; hurts deficit members, unemployed workers
- joint bond: debt issued in the name of all the members together > helps deficit members, common bank, exporters; hurts surplus members
- wage adjustment: an agreed change in pay levels in a member > helps surplus members, common bank, exporters; hurts deficit members, unemployed workers
- exit clause: sets the terms on which a member may leave > helps surplus members, deficit members; hurts common bank, exporters
- independent review > helps deficit members, unemployed workers; hurts common bank
- transition fund > helps deficit members, unemployed workers; hurts surplus members
- sunset review > helps surplus members; hurts deficit members, common bank

### Leaning against the bubble
- stake: What is at stake is whether to slow a boom in lending and prices before anyone can show that it will end badly. / At stake is who gives up gains today to lower the odds of a crash that may never come.
- origin: Prices have risen for years, loans have grown with them, and each rise has made the next loan look safe. / Lenders relaxed their terms to keep up with each other, buyers stretched to get in before prices rose again, and the supervisor watched.
- hard: If the brake works there is no crash, and then nobody can prove the brake was needed; if it is not used and the crash comes, it is too late. / The cost of acting is certain and falls on people who can be named, while the benefit is a disaster that does not happen.
- ties: {b} earns its interest on the loans taken out by {a} / {c} has applications for its first loans pending with {b}
- borrowers: wants to keep access to credit on the terms it planned for; fears being caught with a debt larger than its asset
- lenders: wants to go on lending while the business is good; fears being the one held back while rivals lend
- first-time buyers: wants to get in at a price it can pay; fears rules that shut the door just as it arrives
- supervisor: wants to prevent a crash without causing a slump; fears acting too late or being blamed for acting at all
- builders: wants to have steady demand for what it builds; fears a sudden stop that leaves sites half finished
- lending cap: a limit on loans relative to income or value > helps first-time buyers, supervisor; hurts borrowers, lenders, builders
- rate rise: makes borrowing dearer across the board > helps lenders, supervisor; hurts borrowers, first-time buyers, builders
- capital buffer: extra funds lenders must hold in good times > helps first-time buyers, supervisor; hurts borrowers, lenders
- transaction levy: a charge on each sale > helps first-time buyers; hurts borrowers, lenders, builders
- public warning: an official statement that prices look too high > helps first-time buyers, supervisor; hurts borrowers, lenders, builders
- independent review > helps borrowers; hurts lenders, supervisor
- transition fund > helps borrowers, first-time buyers, builders; hurts supervisor
- sunset review > helps borrowers, lenders, builders; hurts supervisor

### Price controls and rationing in a shortage
- stake: What is at stake is how a scarce necessity is shared out while there is not enough of it to go round. / At stake is who gets housing or goods in a shortage: those already served, those who can pay, or those who queue.
- origin: Demand rose quickly, supply could not follow, and prices climbed until people who had always managed could not. / A shock cut supply within a season, sellers raised prices, and the council was asked to do something before the next rent day.
- hard: A ceiling shields the people who are served today and gives suppliers less reason to provide tomorrow. / Every way of sharing out a shortage leaves someone without, and each rule decides who that is.
- ties: {b} collects its rent every month from {a} / {c} takes temporary rooms from {b} by the week
- tenants: wants to stay where it lives at a price it can pay; fears being priced out of its own home
- landlords: wants to earn a return on what it owns; fears rules that make letting not worth the trouble
- newcomers: wants to find a place at all; fears a system that protects only those already inside
- builders: wants to build where there is demand; fears controls that remove the reason to build
- council: wants to keep people housed and the peace kept; fears a fix that deepens the shortage
- price ceiling: a legal limit on what may be charged > helps tenants, council; hurts landlords, newcomers, builders
- ration coupons: shares out supply by entitlement and not by price > helps tenants; hurts newcomers, council
- supply subsidy: public money for those who add to supply > helps newcomers, builders; hurts landlords, council
- vacancy levy: a charge on stock that is left unused > helps tenants, newcomers, council; hurts landlords
- import licence: sets who may bring supply in from outside > helps tenants, newcomers; hurts landlords, builders
- independent review > helps tenants; hurts landlords, council
- transition fund > helps landlords, builders; hurts council
- sunset review > helps landlords, builders; hurts tenants

### Pension promises and a shrinking workforce
- stake: What is at stake is how the cost of promises made to the old is shared when fewer workers are left to pay for them. / At stake is the pension bargain between those who have retired, those at work and those who have not started.
- origin: The scheme was designed when there were many workers for each pensioner; people now live longer and have fewer children. / Each generation voted itself a somewhat better pension than it paid for, and the gap stayed hidden while the workforce grew.
- hard: Pensioners planned their lives around a promise and cannot go back to work; workers are asked to pay more for a promise they doubt will be kept to them. / Any repair takes from someone who relied on the old rules, and delay only makes the eventual repair larger.
- ties: {b} finds many of its own parents among {a} / {c} deducts pension contributions from the wages it pays {b}
- pensioners: wants to receive what it was promised; fears a cut it is too old to make up
- workers: wants to pay a fair share and get a pension in its turn; fears paying in for decades and finding the fund empty
- employers: wants to keep the cost of labour in check; fears contributions that rise every few years
- pension fund: wants to stay able to pay what it owes; fears being drained to buy a few quiet years
- school leavers: wants to start work without an old debt on its back; fears inheriting a bill it had no vote on
- retirement age: sets the age at which a full pension is paid > helps pensioners, employers, pension fund; hurts workers, school leavers
- contribution rate: sets the share of pay that goes into the scheme > helps pensioners, pension fund; hurts workers, employers, school leavers
- benefit indexation: sets how pensions in payment follow prices or wages > helps pensioners; hurts workers, employers, pension fund
- reserve drawdown: spends from the fund's reserve > helps pensioners; hurts workers, pension fund, school leavers
- migration quota: sets how many workers may come in from outside > helps pensioners, employers, pension fund; hurts workers, school leavers
- independent review > helps workers; hurts pension fund
- transition fund > helps workers, school leavers; hurts employers
- sunset review > helps employers, school leavers; hurts pensioners

### Housing wealth of owners versus entry for the excluded
- stake: What is at stake is whether more homes are built, where, and whose wealth or whose chance of a home changes as a result. / At stake is the price of housing, which is the savings of those who own and the barrier for those who do not.
- origin: For a generation little was built where people wanted to live, and prices rose until owning became a matter of when one was born. / Owners borrowed against rising values, lenders lent on them, and a fall in prices would now reach far beyond housing.
- hard: The same number is one household's nest egg and another's locked door, so no price is good for both. / New homes spread their benefit over people who do not yet live in the area, while the building site sits next to people who vote there.
- ties: {b} lives under leases signed with members of {a} / {c} employs bricklayers and carpenters who belong to {b}
- home owners: wants to protect the value of its home; fears changes that cut what it has saved in bricks
- renters: wants to have a secure home at a rent it can bear; fears never being able to settle
- builders: wants to have land and permission to build; fears rules that change after it has bought
- council: wants to house its people and keep its streets liveable; fears the anger of whichever side loses
- lenders: wants to see the loans it made stay covered; fears a fall in values under its security
- zoning release: opens more land to building > helps renters, builders; hurts home owners, lenders
- land levy: a yearly charge on the value of land > helps builders, council; hurts home owners, lenders
- rent support: public money towards tenants' rent > helps home owners, renters, lenders; hurts council
- height limit: sets how tall buildings may be > helps home owners; hurts renters, builders
- first-buyer grant: a sum paid to those buying a first home > helps home owners, builders, lenders; hurts renters, council
- independent review > helps renters; hurts builders, lenders
- transition fund > helps home owners, builders; hurts council
- sunset review > helps home owners, council; hurts renters

### Debt and climate costs pushed onto the unborn
- stake: What is at stake is how much of today's bill, in debt and in damage, is left for people who are not yet born. / At stake is the division of costs between those who decide now and those who will live with the result.
- origin: Each budget was balanced by borrowing a little more and each plant was allowed to emit a little longer, and the sums were never added up. / Past growth was paid for with loans and with damage that builds up slowly, and both come due long after the spending.
- hard: Those who will pay have no vote and no voice at the table, and those who do have both gain from putting the bill off. / A trustee can speak for the future but cannot bargain, since it has nothing to offer the present in return.
- ties: {b} still has its studies paid for by {a} / {c} recruits its staff and advisers from the ranks of {b}
- present taxpayers: wants to keep its taxes and its way of life as they are; fears paying now for gains it will not see
- young adults: wants to inherit a polity that works; fears paying twice, for the old debts and for the repairs
- trustee for future residents: wants to keep later generations from being handed the bill; fears being heard politely and outvoted
- industry: wants to have time and clear rules for changing how it works; fears sudden costs its rivals elsewhere do not bear
- treasury: wants to keep borrowing within what can be repaid; fears promises that outrun its income
- borrowing limit: a ceiling on new public debt > helps young adults, trustee for future residents; hurts present taxpayers, treasury
- carbon charge: a price on each unit of emissions > helps young adults, trustee for future residents, treasury; hurts present taxpayers, industry
- trust fund: money set aside now for later generations > helps young adults, trustee for future residents; hurts present taxpayers, treasury
- discount rule: sets how much weight future costs get in today's sums > helps young adults, trustee for future residents; hurts present taxpayers, industry
- restoration duty: an obligation to repair damage done > helps trustee for future residents; hurts present taxpayers, industry, treasury
- independent review > helps young adults, trustee for future residents; hurts industry, treasury
- transition fund > helps present taxpayers, industry; hurts trustee for future residents, treasury
- sunset review > helps present taxpayers, industry; hurts young adults, trustee for future residents

### Education funded now for distant benefit
- stake: What is at stake is how much is spent on schooling today, by whom, for a return that comes decades later to others. / At stake is who pays for teaching the next generation and who is seen to benefit from it.
- origin: School rolls and costs rose together, the old levy no longer covers them, and the last settlement on teachers' pay has run out. / A generation of under-spending shows in results, employers complain about skills, and every remedy on offer costs money this year.
- hard: The bill arrives at once and the payoff arrives when today's taxpayers have retired and today's office-holders are gone. / Those who pay and those who gain are different people, and the gain is hard to trace to any one decision.
- ties: {b} employs and works alongside many members of {a} / {c} gets part of its salary from the school levy on {b}
- parents: wants to see its children well taught; fears paying more and seeing no change in the classroom
- childless taxpayers: wants to pay only its fair share; fears a levy for a service it does not use
- teachers: wants to be paid and staffed well enough to teach properly; fears being handed more pupils and more blame
- employers: wants to hire school leavers who can do the work; fears paying twice, in tax and in training
- treasury: wants to keep school spending within the budget; fears a promise that grows every year
- school levy: a tax earmarked for schools > helps parents, teachers, employers; hurts childless taxpayers
- teacher pay: sets what teachers are paid > helps parents, teachers; hurts childless taxpayers, treasury
- class size rule: a limit on pupils for each teacher > helps parents, teachers; hurts childless taxpayers, treasury
- apprenticeship fund: money for training in the workplace > helps parents, employers; hurts childless taxpayers, teachers, treasury
- graduate charge: a payment by former students once they earn > helps childless taxpayers, treasury; hurts parents, employers
- independent review > helps parents, treasury; hurts teachers
- transition fund > helps teachers; hurts childless taxpayers, treasury
- sunset review > helps childless taxpayers, treasury; hurts parents, teachers

### Youth voice in an ageing electorate
- stake: What is at stake is how much weight the young, and those too young to vote, have in decisions they will live with longest. / At stake is the shape of the electorate itself, and so of every later decision.
- origin: Births fell, lives lengthened, and the median voter grew older at every election until the young became a minority that could be ignored. / A run of decisions that favoured the old set off a campaign to change who is counted and how.
- hard: Any change to who votes is decided by those who vote now, and they are asked to dilute their own say. / Giving more weight to some voters breaks the rule of one person one vote, and leaving things alone leaves the future without a voice.
- ties: {b} lives for the most part in houses that belong to {a} / {c} goes to the schools and clubs that {b} has just left
- older voters: wants to keep the say that its numbers give it; fears being outvoted on what it has earned
- younger voters: wants to have its vote count for something; fears decades of living under choices made by others
- young people without a vote: wants to be heard before it is of age; fears being the subject of every plan and party to none
- party organisers: wants to win under whatever rules apply; fears a change that scrambles its support
- electoral board: wants to run elections that all accept as fair; fears rules that look made for one side
- voting age: sets the age from which a person may vote > helps young people without a vote; hurts older voters, party organisers
- youth quota of seats: seats set aside for younger members > helps younger voters, young people without a vote; hurts older voters, party organisers, electoral board
- proxy votes for parents: lets parents cast a vote on behalf of each child > helps younger voters; hurts young people without a vote, electoral board
- citizens' panel: a body drawn by lot to advise on long-term questions > helps young people without a vote, electoral board; hurts older voters, party organisers
- ballot threshold: the share of votes a proposal needs to pass > helps older voters, party organisers; hurts younger voters, young people without a vote
- independent review > helps younger voters; hurts party organisers, electoral board
- transition fund > helps older voters, party organisers; hurts electoral board
- sunset review > helps older voters; hurts younger voters, young people without a vote

### Inheritance and dynastic wealth
- stake: What is at stake is how much wealth may pass untaxed from one generation to the next. / At stake is the balance between a family's wish to provide for its own and equal starts for everyone else's children.
- origin: Fortunes made in one generation have been handed on, and the share of wealth that is inherited and not earned has risen for decades. / Old exemptions written for farms and family firms became the route by which large estates pass almost untouched.
- hard: Giving to one's children is among the most accepted of motives, and the sum of such gifts is a class born ahead. / A levy that bites breaks up firms and farms that work; a levy with reliefs is paid only by those without advisers.
- ties: {b} earns its wages in firms that the families of {a} own / {c} taxes the wages and young firms of {b} every year
- heirs: wants to receive what its parents built; fears seeing a family's work sold to pay a bill
- first-generation earners: wants to compete on equal terms; fears a race in which others start halfway round
- treasury: wants to raise revenue where it does least harm; fears a tax that the rich avoid and the rest resent
- family firms: wants to pass the business on whole; fears a charge that forces a sale
- charitable trusts: wants to keep receiving bequests; fears rules that end the reason to give
- inheritance levy: a tax on what is passed on at death > helps first-generation earners, treasury, charitable trusts; hurts heirs, family firms
- lifetime gift cap: a limit on untaxed gifts made while alive > helps first-generation earners, treasury; hurts heirs, family firms, charitable trusts
- start-up grant: a sum paid to every young adult > helps first-generation earners; hurts heirs, treasury
- family firm relief: an exemption for businesses kept in the family > helps heirs, family firms; hurts first-generation earners, treasury
- trust register: a public record of who benefits from each trust > helps first-generation earners, treasury; hurts heirs, charitable trusts
- independent review > helps treasury; hurts heirs, charitable trusts
- transition fund > helps heirs, family firms; hurts treasury
- sunset review > helps heirs, charitable trusts; hurts first-generation earners, treasury

### Overdrawn fishery or aquifer
- stake: What is at stake is a stock that renews itself only if less is taken from it than is being taken now. / At stake is how a shrinking common resource is shared among those who live from it, and whether it survives.
- origin: Better gear and more users raised the take year after year, and the stock, which nobody owns, fell below what it can replace. / Each user answered a falling yield by working harder, and that pushed the yield down faster.
- hard: Each user gains the whole of what it takes and bears only a small part of the harm that taking does to the stock. / Restraint by one user is simply a gift to the others unless all are held to it, and nobody can watch every user.
- ties: {b} moors at quays that {a} owns and maintains / {c} buys the daily catch of {b} at the landing stage
- large fleets: wants to keep the volumes its investment needs; fears a quota that leaves its capital idle
- small boats: wants to go on living from the resource as it always has; fears being squeezed out by rules made for the big
- processors: wants to have steady supply to keep its plants running; fears a closure that empties its lines
- coastal settlements: wants to keep the trade its life depends on; fears a collapse that ends it for good
- wardens: wants to bring the take back within what the stock can bear; fears rules it has no means to enforce
- catch quota: a limit on how much each user may take > helps small boats, coastal settlements, wardens; hurts large fleets, processors
- closed season: a period in which no taking is allowed > helps large fleets, coastal settlements, wardens; hurts small boats, processors
- licence buy-back: public money to retire users' rights to take > helps large fleets, small boats; hurts processors, wardens
- gear rule: sets what equipment may be used > helps small boats, wardens; hurts large fleets, processors
- monitoring levy: a charge on users to pay for watching the take > helps processors, wardens; hurts large fleets, small boats
- independent review > helps small boats, coastal settlements; hurts wardens
- transition fund > helps small boats, processors; hurts large fleets
- sunset review > helps large fleets; hurts small boats, wardens

### River crossing jurisdictions with upstream dams
- stake: What is at stake is how much water flows down a shared river, when, and who decides. / At stake is control of a river that one province holds back and another lives on.
- origin: The upstream province built dams for power and irrigation over the years, each lawful on its own, and the flow below fell. / A run of dry years turned an old grievance into an emergency, and the agreements that once governed the river no longer fit.
- hard: Water held for one use is not available for another, and the party that holds the gates can simply wait. / Any promise about releases has to be kept in exactly the dry years when breaking it pays most.
- ties: {b} takes part of its electricity from the dams of {a} / {c} farms land that lies within the borders of {b}
- upstream province: wants to use the water that falls on its land; fears being bound to send it away in a drought
- downstream province: wants to have a flow it can count on; fears living at the mercy of its neighbour's gates
- irrigators: wants to have water at the times its crops need it; fears being cut first when supply is short
- river towns: wants to have a steady river for drinking and trade; fears floods and dry beds in turn
- basin board: wants to run the river as one system; fears rulings that neither province obeys
- release schedule: sets how much water is let down and when > helps downstream province, irrigators, river towns; hurts upstream province
- dam height: sets how much water the dams may hold > helps upstream province, irrigators; hurts downstream province, river towns
- joint power sale: sells the dams' power together and shares the proceeds > helps upstream province, downstream province, basin board; hurts irrigators
- drought reserve: water held back for dry years under agreed rules > helps downstream province, irrigators, basin board; hurts upstream province
- compensation fund: money paid to those who lose by the arrangement > helps downstream province, irrigators, river towns; hurts upstream province, basin board
- independent review > helps downstream province, river towns; hurts upstream province, basin board
- transition fund > helps downstream province, river towns; hurts irrigators, basin board
- sunset review > helps upstream province; hurts downstream province, river towns

### Coal region asked to close for diffuse benefit
- stake: What is at stake is the end of an industry on which one region lives, for a benefit spread over everyone else. / At stake is who pays for a closure that the many want and the few must live through.
- origin: The pits made the region and for a century supplied the rest; now cheaper and cleaner supply exists and the pits lose money. / A national commitment to cut emissions set a direction long ago, and the closure date kept being put off.
- hard: Those asked to give up their work did nothing wrong, and no payment replaces a town's reason for being. / Every year of delay is paid for by everyone else, and every promise of new work has so far arrived late or not at all.
- ties: {b} pays the wages of {a} and houses many of its families / {c} heats its homes with coal delivered by {b}
- pit workers: wants to keep its work or get work as good; fears being retrained for jobs that are not there
- pit owners: wants to be paid for what it is made to close; fears being left with the clean-up and no income
- city dwellers: wants to have cleaner air and lower bills; fears paying for delay without end
- local traders: wants to keep customers with wages to spend; fears a town that empties street by street
- treasury: wants to close the pits at a cost it can plan for; fears open-ended support for a region in decline
- closure date: sets when the pits must stop > helps city dwellers; hurts pit workers, pit owners, local traders
- retraining fund: money for workers to learn other trades > helps pit workers, local traders; hurts pit owners, city dwellers, treasury
- replacement works: public investment in new employers for the region > helps pit workers, pit owners, local traders; hurts city dwellers, treasury
- early pensions: lets older workers retire before the usual age > helps pit workers, pit owners, local traders; hurts city dwellers, treasury
- emissions charge: a price on each unit emitted > helps city dwellers, treasury; hurts pit workers, pit owners, local traders
- independent review > helps pit workers; hurts pit owners, treasury
- transition fund > helps pit workers, local traders; hurts treasury
- sunset review > helps pit workers, pit owners; hurts city dwellers

### Adaptation money between saveable and unsaveable places
- stake: What is at stake is where a limited fund for protection against rising water is spent. / At stake is which places are defended, which are helped to move, and which are left to their luck.
- origin: The water has come higher with each decade, insurers have begun to withdraw, and the fund on offer covers only part of the need. / Settlement followed the coast for centuries, and the places with most people are now those hardest to defend.
- hard: Money protects most where defences work, and the people in most danger live where they do not. / Telling a place that it will not be defended ends its future at once, and promising to defend everything is a promise that cannot be kept.
- ties: {b} ships its timber and wool through the harbours of {a} / {c} writes most of its farm and house policies in {b}
- low coast: wants to stay and be defended; fears being written off as beyond saving
- uplands: wants to have its own modest needs met; fears paying for walls that will fail anyway
- insurers: wants to cover risks it can price; fears being made to insure what is certain to be lost
- treasury: wants to get the most protection for the money; fears a claim on the budget with no end
- relocation board: wants to move people in good order while there is time; fears being sent for only after the flood
- sea defences: walls and barriers against the water > helps low coast, insurers; hurts uplands, treasury
- relocation grants: money for households that move to safer ground > helps low coast, insurers, relocation board; hurts uplands, treasury
- building ban: forbids new building in exposed areas > helps uplands, insurers, relocation board; hurts low coast
- insurance pool: spreads flood losses over all policyholders > helps low coast; hurts uplands, insurers
- early warning: a system to alert people before the water comes > helps low coast, insurers; hurts uplands, treasury
- independent review > helps uplands; hurts treasury, relocation board
- transition fund > helps low coast, relocation board; hurts uplands, treasury
- sunset review > helps uplands, treasury; hurts low coast

### One field, four claims
- stake: What is at stake is the use of land that cannot grow food, fuel, forest and wilderness on the same ground. / At stake is which claim on a fixed area of land gives way.
- origin: New demands for energy crops and for carbon planting arrived on top of farming and conservation, and the land was already spoken for. / Subsidies for each use were set by different offices at different times, and together they promise more land than exists.
- hard: Each use answers a real need and each has a public behind it, and an acre can serve only one. / Whatever is refused at home is done somewhere else, often with less care, so saying no does not make the demand go away.
- ties: {b} leases the sites for its plant from {a} / {c} surveys wildlife for {b} at a yearly fee
- growers: wants to keep good land in food; fears being outbid for the ground it farms
- energy developers: wants to have sites for its crops and plant; fears rules that change after it has invested
- conservators: wants to keep wild land wild; fears losing it a field at a time
- foresters: wants to plant and manage woodland for the long term; fears land prices that planting cannot pay
- land board: wants to settle the uses without a fight on every parcel; fears a plan that every side ignores
- energy plantation: land given to crops grown for fuel > helps energy developers; hurts growers, conservators
- reserve designation: land set aside from farming and building > helps conservators, foresters; hurts growers, energy developers
- food acreage rule: a least area that must stay in food crops > helps growers; hurts energy developers, conservators, foresters
- carbon planting: trees planted to store carbon > helps conservators, foresters; hurts growers, energy developers
- land price cap: a limit on what may be paid for land > helps growers, energy developers, conservators; hurts land board
- independent review > helps conservators; hurts energy developers, land board
- transition fund > helps growers, foresters; hurts land board
- sunset review > helps energy developers, foresters; hurts conservators

### The facility nobody will host
- stake: What is at stake is where a necessary and unwelcome facility is put, and on what terms. / At stake is which district lives beside a plant that every district uses.
- origin: The old site is full, every district produces what must go somewhere, and each has passed a motion that it should go elsewhere. / A search for a site has run for years, each shortlist has ended in protest, and the temporary arrangement is failing.
- hard: The benefit is shared by all and the burden sits in one place, so every district is right to say that another should take it. / Paying a district to accept it looks like fairness to some and like buying the consent of the poor to others.
- ties: {b} gets its drinking water from springs in {a} / {c} is paid by {b} to take away its waste
- host district: wants to be safe and fully paid if it must take the plant; fears being chosen because it is weak
- other districts: wants to have the service without the site; fears being next on the list
- operator: wants to have a site it can build on and run; fears years of delay and a hostile neighbourhood
- safety board: wants to see the site chosen on safety alone; fears a choice driven by who shouts least
- neighbouring farms: wants to keep its land and its name clean; fears losing buyers for whatever it grows
- site choice: decides where the facility goes > helps other districts, operator; hurts host district, neighbouring farms
- host payment: money paid to the district that takes it > helps host district; hurts other districts, operator
- safety standard: sets how strict the rules on the plant are > helps host district, safety board, neighbouring farms; hurts operator
- rotation of sites: moves the burden between districts over time > helps host district, neighbouring farms; hurts other districts, operator
- veto right: lets a district refuse the facility > helps host district, neighbouring farms; hurts other districts, operator
- independent review > helps host district, neighbouring farms; hurts operator, safety board
- transition fund > helps host district; hurts other districts, operator
- sunset review > helps host district, neighbouring farms; hurts operator

### The pollutant with a known fix
- stake: What is at stake is how fast a harmful substance is taken out of use now that a substitute exists. / At stake is the timetable and the bill for replacing a product that damages something everyone shares.
- origin: The harm was established some years ago, a substitute was developed, and a handful of producers still make the old product because it is cheaper. / Users built their equipment around the old substance, and replacing it means writing off plant that still works.
- hard: Each producer would switch if the others did and loses custom if it switches alone. / The costs of change fall on a few firms and their customers at once, while the harm avoided is spread over everyone and over time.
- ties: {b} buys the product and its spare parts from {a} / {c} works in the plants and repair shops of {b}
- producers: wants to recover what it has sunk in the old product; fears switching alone and losing its market
- users: wants to have a product that works at a price it can pay; fears being left with equipment it cannot run
- affected residents: wants to see the harm stopped soon; fears a deadline that keeps moving
- substitute makers: wants to see a market open for what it makes; fears a delay that starves it before then
- inspectorate: wants to have a rule it can check; fears a ban that is evaded through trade
- phase-out date: sets when the old product must stop being made > helps affected residents, substitute makers; hurts producers, users
- substitute subsidy: public money towards the replacement > helps users, affected residents, substitute makers; hurts producers
- trade restriction: sets limits on buying and selling the old product across borders > helps affected residents, substitute makers; hurts producers, users
- producer fund: money raised from producers to pay for the change > helps users, affected residents, substitute makers; hurts producers
- monitoring: checks on who is still making and using the product > helps affected residents, substitute makers, inspectorate; hurts producers, users
- independent review > helps affected residents; hurts producers, inspectorate
- transition fund > helps producers, users; hurts affected residents
- sunset review > helps producers, users; hurts affected residents, substitute makers

### Park or people
- stake: What is at stake is who may use a forest that outsiders want kept untouched and that local people live from. / At stake is the line between a protected area and the lives that have always depended on it.
- origin: The forest was declared a reserve from far away, on maps that showed trees and no people. / Money from distant donors pays for protection, and the rules that came with it turned old ways of living into offences.
- hard: The value that outsiders place on the forest is real, and so is the hunger of those who are shut out of it. / Those who gain from protection live far off and pay little, while those who lose live at the boundary and pay with their living.
- ties: {b} sells carvings and baskets made by {a} to its supporters / {c} has its salaries and field stations paid for by {b}
- forest dwellers: wants to keep living on and from its land; fears being moved for the sake of people it will never meet
- distant donors: wants to see the forest kept whole; fears paying for protection that exists only on paper
- conservators: wants to stop the loss of what cannot be replaced; fears compromises that hollow out the reserve
- hunters and gatherers: wants to keep its access to food and materials; fears being treated as a poacher on its own ground
- park authority: wants to have rules it can enforce without a war; fears being hated by both sides
- reserve boundary: sets where the protected area begins and ends > helps distant donors, conservators, park authority; hurts forest dwellers, hunters and gatherers
- access permits: sets who may enter and take from the forest > helps forest dwellers, hunters and gatherers; hurts distant donors, conservators, park authority
- revenue share: divides the income from the park among those concerned > helps forest dwellers, hunters and gatherers; hurts conservators, park authority
- resettlement offer: land and money for those who agree to move > helps forest dwellers, conservators; hurts distant donors, hunters and gatherers
- ranger force: the staff who police the reserve > helps distant donors, conservators, park authority; hurts forest dwellers, hunters and gatherers
- independent review > helps forest dwellers; hurts conservators, park authority
- transition fund > helps forest dwellers, hunters and gatherers; hurts distant donors
- sunset review > helps forest dwellers, hunters and gatherers; hurts distant donors, conservators

### The sea wall that moves the flood next door
- stake: What is at stake is where the water goes when one place builds defences against it. / At stake is whether a town may protect itself in a way that sends its flood to a neighbour.
- origin: After the last flood one town raised money for a wall, and the engineers' drawings show the water going round it. / The river was narrowed piece by piece over a century, each landowner protecting a field, and the water now has nowhere to spread.
- hard: Each wall is a sensible act for those behind it and a harm to those beside it. / The cheapest protection for everyone uses land in one place to save another, and that land belongs to people who gain nothing from it.
- ties: {b} shares a bridge, a market and a hospital with {a} / {c} pays its local rates to {b}
- walled town: wants to be dry behind its wall; fears being told to wait for a scheme that never comes
- neighbouring town: wants to stay no worse off than it is; fears receiving the water its neighbour sheds
- riverside owners: wants to keep its land in use; fears being made into the floodplain for others
- treasury: wants to buy the most safety for the money; fears paying for walls that only move the damage
- drainage board: wants to manage the river as a whole; fears a race of walls that it cannot stop
- wall height: sets how high the defences are built > helps walled town; hurts neighbouring town, riverside owners, treasury
- shared floodplain: land left open for the water to spread over > helps walled town, neighbouring town, drainage board; hurts riverside owners
- buy-out offers: money to owners who give up flood-prone land > helps neighbouring town, riverside owners; hurts walled town, treasury
- levy on protected land: a charge on those the defences protect > helps neighbouring town, treasury, drainage board; hurts walled town
- upstream storage: holds water back before it reaches the towns > helps walled town, neighbouring town, drainage board; hurts riverside owners, treasury
- independent review > helps neighbouring town; hurts walled town, drainage board
- transition fund > helps neighbouring town, riverside owners; hurts treasury
- sunset review > helps neighbouring town, treasury; hurts walled town

### The useful chemical that persists
- stake: What is at stake is the future of a substance that works well, is widely used, and may be doing lasting harm. / At stake is how much evidence is enough to restrict something useful that does not break down.
- origin: The substance has been used for decades, traces of it now turn up in water far from where it was applied, and the first studies are worrying but not conclusive. / It replaced something worse, farmers built their methods around it, and nobody tested what happens when it builds up over years.
- hard: Restricting it on early evidence gives up real benefits that may turn out to have been safe. / Waiting for proof means that, if the harm is real, more of it is in the ground and water by the time anyone is sure.
- ties: {b} gets its seed on credit from {a} every spring / {c} draws its water from wells beneath the fields of {b}
- makers: wants to go on selling a lawful product; fears a ban based on suspicion
- farmers who use it: wants to keep a tool its yields depend on; fears being left with no substitute that works
- water users: wants to have water it can trust; fears a harm found out too late to undo
- health officers: wants to act before damage is done; fears being wrong in either direction
- inspectorate: wants to have limits it can measure; fears a rule nobody can check in the field
- use restriction: sets where and how much of it may be applied > helps water users, health officers; hurts makers, farmers who use it
- clean-up fund: money for removing what is already there > helps water users, health officers; hurts makers
- substitute trial: a funded test of alternatives > helps farmers who use it, water users; hurts makers, inspectorate
- exposure limit: a ceiling on how much may be present > helps water users, health officers; hurts makers, farmers who use it
- liability rule: sets who pays if harm is shown > helps water users, inspectorate; hurts makers, farmers who use it
- independent review > helps water users, health officers; hurts makers, inspectorate
- transition fund > helps makers, farmers who use it; hurts water users
- sunset review > helps makers, farmers who use it; hurts water users, health officers

### Preparedness nobody rewards
- stake: What is at stake is how much is spent on getting ready for a disaster that may not come in anyone's term of office. / At stake is the split between money for prevention and money for relief afterwards.
- origin: The last disaster is far enough back to be forgotten, the reserve was spent on other things, and the exposed districts have grown. / Budgets were tight year after year, and the line for preparedness was the one whose cutting nobody noticed.
- hard: When prevention works nothing happens, and nobody is thanked for nothing happening. / Relief after a disaster is visible and urgent, so those who decide are rewarded for skimping before it and for spending after it.
- ties: {b} covers most of its local spending with grants from {a} / {c} keeps its depots and volunteers in {b}
- treasury: wants to keep spending on what is needed this year; fears money tied up against a day that may not come
- exposed districts: wants to be protected before the event; fears being remembered only once it is in the news
- relief agencies: wants to have the means to respond; fears arriving after the damage that could have been prevented
- office holders: wants to show results within its term; fears paying for safety that a successor will take the credit for
- insurers: wants to see risks reduced before it covers them; fears losses that no premium was set for
- reserve fund: money kept ready for emergencies > helps exposed districts, relief agencies, insurers; hurts treasury, office holders
- defence works: structures built to reduce the damage > helps exposed districts, relief agencies, insurers; hurts treasury, office holders
- relief budget: money for help after the event > helps exposed districts, relief agencies, office holders; hurts treasury, insurers
- drill programme: regular practice of the emergency plans > helps exposed districts, relief agencies; hurts treasury, office holders
- building code: rules on how strongly things must be built > helps treasury, insurers; hurts exposed districts, office holders
- independent review > helps exposed districts, insurers; hurts treasury, office holders
- transition fund > helps exposed districts, office holders; hurts treasury
- sunset review > helps treasury, office holders; hurts exposed districts

### Creative destruction of an industry and its towns
- stake: What is at stake is how an old industry is allowed to die and what becomes of the towns that were built around it. / At stake is who carries the cost of a change that leaves most people better off and a few places with nothing to do.
- origin: New firms make the same goods better and cheaper, orders at the old works have fallen for years, and the last large contract has just been lost. / The towns grew up around the works over generations, and houses, shops and schools all assume wages that are about to stop.
- hard: The gain is spread thinly over every buyer, and the loss lands whole on people who can be counted and named. / Shielding the old works keeps the towns alive and makes everyone else pay more for worse, with no date at which that ends.
- ties: {b} hires many of its engineers and foremen from {a} / {c} lets its empty mill buildings to {b}
- old works: wants to keep operating long enough to adjust; fears being closed with its debts and its people still on the books
- new firms: wants to grow without being held back to spare its rivals; fears paying for the decline of those it replaced
- mill towns: wants to keep a reason for people to stay; fears becoming a place that the young leave
- consumers: wants to have the better and cheaper goods; fears paying a hidden tax to keep the old alive
- treasury: wants to ease the change at a cost with an end date; fears supporting a declining region for good
- adjustment fund: public money to help those hit by the change > helps old works, mill towns; hurts new firms, treasury
- tariff shield: a charge on rival goods that protects the old works > helps old works, mill towns, treasury; hurts new firms, consumers
- relocation aid: money for households that move to where the work is > helps new firms; hurts old works, mill towns, treasury
- early pensions: lets older workers retire before the usual age > helps old works, mill towns; hurts new firms, treasury
- site reuse grants: money to turn old sites to new uses > helps new firms, mill towns; hurts old works, treasury
- independent review > helps new firms, consumers; hurts old works
- transition fund > helps old works, mill towns; hurts treasury
- sunset review > helps new firms, consumers; hurts old works, mill towns

### Automation gains to owners and costs to displaced workers
- stake: What is at stake is how the gain from machines that replace labour is divided between those who own them and those they replace. / At stake is who pays for a change in how work is done, and who keeps what it saves.
- origin: A new generation of machines does at low cost what whole departments used to do, and the first large lay-offs have been announced. / Firms that automated early took the market, the rest must follow or close, and the workers concerned were told last.
- hard: Slowing the machines protects jobs today and leaves the whole economy poorer and less able to help anyone. / The owners did nothing unlawful and the workers did nothing wrong, and yet one side collects the whole gain.
- ties: {b} receives its severance pay in instalments from {a} / {c} belongs to the same union branch as {b}
- machine owners: wants to keep the return on what it invested; fears a levy that punishes it for investing
- displaced workers: wants to have income and a real path to new work; fears training for jobs that the next machine removes
- remaining workers: wants to keep its pay and its bargaining strength; fears being next, or working harder for the same
- consumers: wants to have the lower prices the machines allow; fears losing them to rules that keep costs high
- treasury: wants to keep its tax base as wages shrink; fears a bill for support with nothing to pay it from
- machine levy: a charge on the use of labour-replacing machines > helps displaced workers, remaining workers, treasury; hurts machine owners, consumers
- wage insurance: tops up the pay of those who move to lower-paid work > helps displaced workers; hurts machine owners, remaining workers, treasury
- retraining: funded courses for those whose jobs have gone > helps machine owners, displaced workers; hurts remaining workers, treasury
- shorter week: cuts standard hours so that work is shared > helps displaced workers, remaining workers; hurts machine owners, consumers
- profit share: pays workers a part of the firm's profit > helps remaining workers; hurts machine owners
- independent review > helps displaced workers, consumers; hurts machine owners
- transition fund > helps displaced workers; hurts treasury
- sunset review > helps machine owners, treasury; hurts displaced workers

### An essential platform setting terms
- stake: What is at stake is the terms on which everyone may use a service that one private firm controls and nobody can do without. / At stake is how much say a single platform has over the trade that passes through it.
- origin: The platform won its place by being better, grew until buyers and sellers had nowhere else to meet, and then began to raise its fees. / Traders built their businesses on it while it was cheap and open, and find that leaving now means losing their customers.
- hard: The platform is valuable because everyone is on it, which is the same reason it can set terms nobody would otherwise accept. / Rules strict enough to restrain it may also remove its reason to invest in the service everyone relies on.
- ties: {b} takes nearly all its orders through the pages of {a} / {c} orders its household goods from {b} every week
- platform: wants to set its own terms for what it built; fears being run as a utility by people who did not build it
- traders on the platform: wants to reach customers on terms it can live with; fears a fee rise or a rule change it cannot refuse
- users: wants to keep a service that works and costs little; fears being locked in while quality falls
- rival entrants: wants to get a fair chance to compete; fears a market that tips back to the giant whatever it does
- regulator: wants to keep the market open without breaking the service; fears rules that are out of date before they bind
- fee cap: a limit on what the platform may charge traders > helps traders on the platform, users, regulator; hurts platform
- data portability: lets users and traders take their records elsewhere > helps traders on the platform, users, rival entrants; hurts platform
- access rule: sets the terms on which others may connect to the platform > helps traders on the platform, users, rival entrants; hurts platform
- break-up: splits the platform into separate firms > helps traders on the platform, rival entrants, regulator; hurts platform, users
- public alternative: a publicly run service offered alongside it > helps traders on the platform, users; hurts platform, rival entrants
- independent review > helps traders on the platform, rival entrants; hurts platform, regulator
- transition fund > helps platform, rival entrants; hurts regulator
- sunset review > helps platform; hurts traders on the platform, rival entrants

### An incumbent slowing a better replacement
- stake: What is at stake is how fast a better way of doing things replaces an older one in which a great deal has been invested. / At stake is whether those who built the present system may slow the arrival of the next.
- origin: The incumbent spent decades and large sums building a network that works, and a newcomer now offers something better that needs that network to reach anyone. / Licences and standards were written around the old technology, and each of them now serves as a wall against the new.
- hard: The incumbent's investment was made in good faith under the rules of its day, and customers still depend on it every morning. / Opening the door quickly strands that investment and the people who work in it; opening it slowly taxes everyone who would have been better served.
- ties: {b} sends all its traffic over the network of {a} / {c} is trying out a second connection supplied by {b}
- incumbent: wants to earn back what it sank before the rules change; fears being forced to carry its own replacement
- newcomer: wants to reach customers without asking its rival's leave; fears being delayed until its money runs out
- existing customers: wants to have service that keeps working through the change; fears being stranded on a system nobody maintains
- incumbent's workers: wants to keep its jobs and its skills in use; fears a change that has no place for it
- standards board: wants to set rules that favour no one firm; fears being captured by whoever knows most
- open standard: a common specification anyone may build to > helps newcomer, existing customers, standards board; hurts incumbent, incumbent's workers
- licence reform: changes who may be licensed and on what terms > helps newcomer, existing customers; hurts incumbent, incumbent's workers
- transition subsidy: public money towards the cost of changing over > helps newcomer, existing customers; hurts incumbent, standards board
- grandfather clause: lets existing arrangements continue under the old rules > helps incumbent, existing customers, incumbent's workers; hurts newcomer, standards board
- network access: sets the terms on which others may use the existing network > helps newcomer, existing customers; hurts incumbent, incumbent's workers
- independent review > helps newcomer; hurts incumbent, standards board
- transition fund > helps incumbent, incumbent's workers; hurts newcomer
- sunset review > helps newcomer; hurts incumbent, incumbent's workers

### Regulate early or regulate late
- stake: What is at stake is when and how tightly to regulate something new whose harms are not yet known. / At stake is the timing of rules for a product that is spreading faster than knowledge about it.
- origin: The product moved from laboratories to ordinary use within a few years, and the first reports of harm are scattered and disputed. / Developers ask for room to learn, users have already come to depend on it, and the people exposed were never asked.
- hard: Rules written now are written in ignorance and may forbid the wrong things; rules written later meet an industry too large to move. / Each year of waiting adds to what is known and also to the number of people with a stake in nothing changing.
- ties: {b} gets the product at a discount for sending reports to {a} / {c} lives and works in the same buildings as {b}
- developers: wants to have room to try things before rules harden; fears a licence regime that only the largest can afford
- early users: wants to keep what already helps it; fears losing it to a ban meant for someone else's misuse
- exposed bystanders: wants to be protected before harm, not paid after; fears being the evidence that finally proves the risk
- regulator: wants to act at a time when acting still works; fears moving too soon on too little or too late on too much
- later entrants: wants to enter on the same terms as the first; fears rules that lock in those already there
- licensing: requires approval before the product may be offered > helps exposed bystanders, regulator; hurts developers, early users, later entrants
- trial zone: a limited area or group in which looser rules apply > helps developers, early users; hurts exposed bystanders, regulator
- liability rule: sets who pays when harm occurs > helps early users, exposed bystanders; hurts developers, later entrants
- moratorium: a pause on wider release > helps exposed bystanders, regulator, later entrants; hurts developers, early users
- reporting duty: requires incidents and usage to be reported > helps exposed bystanders, regulator; hurts developers, early users
- independent review > helps exposed bystanders; hurts developers, regulator
- transition fund > helps developers, early users; hurts exposed bystanders
- sunset review > helps developers, later entrants; hurts exposed bystanders, regulator

### The firm that provides state-like infrastructure
- stake: What is at stake is how far a private firm that supplies something every household needs may run it as its own. / At stake is control over a service the public depends on and does not own.
- origin: The service was handed to a private provider years ago to save money, it ran well, and the public offices that once knew how to run it were closed. / A dispute over terms led the provider to hint that it could withdraw, and everyone discovered at once that there is no second supplier.
- hard: The provider's power to walk away is what makes it a firm and not a department, and it is also what makes every household a hostage. / Taking control protects continuity and teaches every investor that success in an essential service ends in seizure.
- ties: {b} has no other line into its homes than that of {a} / {c} answers to {b} at every local election
- provider: wants to run its business on commercial terms; fears being bound by duties that no payment covers
- dependent households: wants to have the service every day whatever happens; fears being a bargaining chip in a dispute it has no part in
- public offices: wants to be able to carry out its tasks without asking leave; fears depending on a supplier it cannot instruct
- rival providers: wants to have a way into the market; fears rules written around the one that is already there
- regulator: wants to secure the service without owning it; fears finding out in a crisis that its powers are words
- continuity duty: obliges the provider to keep the service running > helps dependent households, public offices, regulator; hurts provider
- public stake: a share of the provider held by the public > helps dependent households, public offices; hurts provider, rival providers
- step-in right: lets the authorities take over operation in a crisis > helps dependent households, public offices, regulator; hurts provider
- price rule: sets how the provider's charges are fixed > helps dependent households, public offices; hurts provider, rival providers
- second provider: brings in another supplier alongside the first > helps dependent households, public offices, rival providers; hurts provider
- independent review > helps dependent households, rival providers; hurts provider, regulator
- transition fund > helps provider, rival providers; hurts public offices
- sunset review > helps provider; hurts dependent households, regulator

### Heritable modification of descendants
- stake: What is at stake is whether, and for what purposes, changes that pass to descendants may be made at the request of parents. / At stake is the line between preventing an inherited illness and choosing the traits of people not yet born.
- origin: A procedure that was a thought experiment a generation ago is now offered abroad, and families with a history of grave illness are asking for it here. / The old ban was written when the question was distant, and it gives no guidance now that the first requests are on the table.
- hard: The people most affected are the descendants, who cannot be consulted and cannot undo it. / Refusing leaves families with a burden that could be prevented, and permitting it for illness invites the question of what else counts as a burden.
- ties: {b} and {a} meet in the same hospital waiting rooms every month / {c} treats many of the children of {b}
- families seeking the procedure: wants to spare its children an illness it knows too well; fears being told to accept what could be prevented
- disability advocates: wants to see lives like its own valued as they are; fears a society that treats difference as error to be removed
- clinicians: wants to have clear rules under which it may help; fears being left to draw the line alone, one case at a time
- trustee for future persons: wants to keep later generations from bearing choices they had no part in; fears a change that cannot be recalled once made
- ethics board: wants to set limits that can be explained and kept; fears a line that moves each time it is tested
- permitted purposes: sets the purposes for which the procedure is allowed > helps clinicians; hurts trustee for future persons, ethics board
- licensing of clinics: decides which clinics may offer it and under what checks > helps trustee for future persons, ethics board; hurts clinicians
- public funding: pays for the procedure from public money > helps clinicians; hurts trustee for future persons
- registry: a record of each case and its outcomes over time > helps trustee for future persons; hurts clinicians
- moratorium: a pause during which the procedure is not offered > helps trustee for future persons, ethics board; hurts clinicians
- independent review > helps trustee for future persons; hurts clinicians, ethics board
- transition fund > helps clinicians; hurts ethics board
- sunset review > helps trustee for future persons; hurts clinicians

### Trade opening with concentrated losses
- stake: What is at stake is the terms on which a market is opened to goods from outside, and what is owed to the places that lose by it. / At stake is how the gains from trade are balanced against the towns that pay for them.
- origin: A trade agreement has been negotiated over several years and awaits a decision at home, and the towns that make the competing goods have done the sums. / Earlier openings brought cheaper goods to everyone and closed factories in a few places that have not recovered since.
- hard: The winners are many and each gains a little, and the losers are few and each loses a livelihood. / Promised help for the losing towns has a poor record, and without it the towns have every reason to block the whole agreement.
- ties: {b} makes packaging and parts for the factories of {a} / {c} wears clothes and uses tools made in {b}
- exporters: wants to sell into markets now closed to it; fears losing the deal to objections at home
- import-competing towns: wants to keep the work it lives from; fears aid that comes late, thin and for a short time
- consumers: wants to have more choice at lower prices; fears paying to protect industries it does not work in
- treasury: wants to gain the growth the opening brings; fears losing tariff income and gaining a claim for aid
- trading partners: wants to have the access it was promised; fears a clause that takes it back when it matters
- tariff cut: lowers the charge on goods from outside > helps exporters, consumers, trading partners; hurts import-competing towns, treasury
- adjustment aid: money for workers and towns hit by imports > helps import-competing towns; hurts exporters, treasury
- safeguard clause: allows protection to return if imports surge > helps import-competing towns; hurts exporters, consumers, trading partners
- phase-in period: spreads the opening over a number of years > helps import-competing towns, treasury; hurts exporters, consumers, trading partners
- origin rule: sets how much of a good must be made inside to qualify > helps import-competing towns; hurts exporters, consumers, trading partners
- independent review > helps import-competing towns; hurts treasury
- transition fund > helps import-competing towns; hurts exporters, treasury
- sunset review > helps import-competing towns; hurts exporters, trading partners

### Mobile capital and immobile labour limiting taxation
- stake: What is at stake is who pays for public services when wealth can move away and work cannot. / At stake is the division of the tax burden between money that travels and people who stay.
- origin: Controls on moving money were lifted long ago, neighbouring treasuries began to compete on rates, and the share of tax paid out of wages has risen ever since. / A large investor has let it be known that it is weighing a move, and the budget for next year assumes that it stays.
- hard: Taxing capital more makes it leave and takes jobs with it; taxing it less shifts the bill to those who have nowhere to go. / Each treasury would gain from a common floor and gains even more by being the one that undercuts it.
- ties: {b} works in plants that were built with money from {a} / {c} withholds its income tax directly from the pay of {b}
- investors: wants to keep the return that brought it here; fears a charge made after it can no longer leave
- wage earners: wants to stop carrying a growing share of the bill; fears losing its work if capital goes
- treasury: wants to fund its services from a base that holds; fears a base that leaves when taxed
- neighbouring treasuries: wants to attract what moves; fears a contest of cuts that leaves all of them short
- local firms: wants to be taxed no more heavily than the firms that can leave; fears paying for a mobility it lacks
- capital levy: a tax on holdings of wealth > helps wage earners, treasury, neighbouring treasuries; hurts investors, local firms
- exit charge: a charge on wealth that is moved away > helps wage earners, treasury; hurts investors, neighbouring treasuries, local firms
- minimum rate pact: an agreement with neighbours on a lowest tax rate > helps wage earners, treasury, neighbouring treasuries; hurts investors
- wage tax: a tax on earnings from work > helps investors, treasury; hurts wage earners, local firms
- information exchange: shares records of holdings between treasuries > helps treasury, neighbouring treasuries; hurts investors
- independent review > helps wage earners, local firms; hurts investors
- transition fund > helps wage earners, local firms; hurts treasury
- sunset review > helps investors; hurts wage earners, treasury

### An efficient but fragile supply chain
- stake: What is at stake is how much to pay for protection against the failure of a supply line that is cheap because it has no slack. / At stake is the balance between low prices in ordinary times and supply in bad ones.
- origin: Over the years production concentrated on one supplier that was better and cheaper than the rest, and stocks were run down because holding them cost money. / A brief interruption last season emptied shelves within weeks and showed how little stood behind the daily deliveries.
- hard: Every safeguard costs money in every year, and pays back only in the rare year when the chain breaks. / A firm that carries reserves is undercut by rivals that do not, so that no firm can afford to be prudent alone.
- ties: {b} makes its parts to drawings that belong to {a} / {c} owns many goods that only {b} can supply parts for
- manufacturers: wants to have inputs arrive on time at the lowest cost; fears carrying stocks its rivals do without
- sole supplier: wants to keep the orders it has earned; fears being displaced by a subsidised second source
- consumers: wants to pay low prices and find the goods there; fears empty shelves or dearer goods, whichever comes
- stockholders: wants to be paid for holding what others may need; fears holding stock that is never called on
- treasury: wants to avoid a crisis that it would have to pay for; fears paying every year for a failure that never comes
- reserve stocks: goods held in store against an interruption > helps manufacturers, stockholders; hurts sole supplier, consumers, treasury
- second source: another supplier brought in alongside the first > helps manufacturers, consumers; hurts sole supplier
- local production: capacity to make the goods at home > helps manufacturers; hurts sole supplier, consumers, treasury
- supplier pact: a long-term agreement with the supplier on terms and priority > helps manufacturers, sole supplier; hurts consumers, stockholders
- price pass-through: lets firms add the cost of safeguards to their prices > helps manufacturers, stockholders, treasury; hurts consumers
- independent review > helps consumers; hurts sole supplier
- transition fund > helps manufacturers, consumers; hurts treasury
- sunset review > helps manufacturers; hurts sole supplier

### A tax haven undercutting neighbours
- stake: What is at stake is whether one small jurisdiction may live by drawing away the tax revenue of those around it. / At stake is the right of a member to set its own taxes when that choice empties its neighbours' treasuries.
- origin: The haven had little else to offer, cut its rates, and firms that do their business elsewhere began to book their profits there. / The neighbours tolerated it while the sums were small, and the sums are no longer small.
- hard: Setting its own taxes is the haven's plain right, and for its residents it is the difference between prosperity and decline. / What the haven gains is a fraction of what the others lose, so that all together are poorer for it and the haven alone is richer.
- ties: {b} provides {a} with its electricity, water and air traffic control / {c} runs its factories and serves most of its customers in {b}
- haven: wants to keep the one advantage it has; fears being forced back into poverty by richer neighbours
- neighbours: wants to tax the business that is done on its ground; fears a base that drains away year by year
- mobile firms: wants to go on paying as little as the law allows; fears rules that change after it has arranged its affairs
- haven's residents: wants to keep the jobs and services the arrangement pays for; fears paying for a quarrel between governments
- common council: wants to hold the members together under shared rules; fears a rule that one member will not obey and the rest cannot enforce
- minimum rate: a lowest tax rate that every member must apply > helps neighbours, common council; hurts haven, mobile firms, haven's residents
- withholding levy: a charge on payments sent to the low-tax jurisdiction > helps neighbours; hurts haven, mobile firms, haven's residents
- blacklist: a public list of jurisdictions that face penalties > helps neighbours, common council; hurts haven, mobile firms, haven's residents
- revenue sharing: divides tax receipts among the jurisdictions concerned > helps haven, haven's residents; hurts neighbours, mobile firms
- substance rule: requires real activity where profits are booked > helps neighbours, haven's residents, common council; hurts haven, mobile firms
- independent review > helps neighbours, haven's residents; hurts haven, common council
- transition fund > helps haven, haven's residents; hurts neighbours
- sunset review > helps haven, mobile firms; hurts neighbours

### The doctor who left
- stake: What is at stake is the terms on which people trained at public expense in a poor place may take their skills to a rich one. / At stake is what is owed, and by whom, when a trained professional leaves.
- origin: The schools at home train more each year, the pay abroad is several times higher, and recruiters now visit the graduating class. / Wards at the origin are short of staff, and the places that hire them away save the cost of training their own.
- hard: Nobody should be held in a place because they are useful to it, and the patients left behind did nothing to deserve the loss. / Whatever is asked of those who leave is asked of the very people who would be the easiest to keep by treating them better.
- ties: {b} lives partly on money sent home by {a} / {c} runs a small charity clinic in the home towns of {b}
- emigrant professionals: wants to be free to work where its skills are best used and paid; fears being bound to a post by a debt
- patients at the origin: wants to have someone there to treat it; fears wards that empty as fast as schools can fill them
- employers at the destination: wants to hire trained staff where it can find them; fears paying for training it did not order
- origin's treasury: wants to see a return on what it spent on training; fears funding schools for the benefit of richer places
- training schools: wants to keep its standing and its students; fears rules that make its degree a chain
- service bond: requires graduates to work at home for a set time > helps patients at the origin, origin's treasury; hurts emigrant professionals, employers at the destination, training schools
- training levy on recruiters: a charge on those who hire trained staff away > helps patients at the origin, origin's treasury, training schools; hurts emigrant professionals, employers at the destination
- return incentives: payments and posts for those who come back > helps emigrant professionals, patients at the origin; hurts employers at the destination, origin's treasury
- recruitment code: agreed limits on recruiting from places that are short of staff > helps patients at the origin, training schools; hurts emigrant professionals, employers at the destination
- remittance match: public money added to what emigrants send home > helps emigrant professionals; hurts patients at the origin, origin's treasury
- independent review > helps patients at the origin; hurts employers at the destination, training schools
- transition fund > helps patients at the origin, training schools; hurts origin's treasury
- sunset review > helps emigrant professionals, employers at the destination; hurts patients at the origin

### Forced to choose a bloc
- stake: What is at stake is how a small polity places itself between two larger blocs that each demand its loyalty. / At stake is how much room a small polity keeps to deal with both sides.
- origin: For years it traded with one bloc and looked to the other for protection, and both tolerated that until their own rivalry sharpened. / Each bloc has now tied its offers to conditions that amount to turning away from the other.
- hard: Every step towards one bloc is read by the other as a step against it, and is answered. / Staying in the middle keeps both doors open only as long as neither bloc decides to shut its own.
- ties: {b} ships a third of its grain through the ports of {a} / {c} shares a long and heavily guarded border with {b}
- small polity: wants to keep its freedom to deal with both; fears becoming the ground on which others settle their contest
- first bloc: wants to have the polity inside its arrangements; fears seeing it drift to the other side
- second bloc: wants to have the polity inside its arrangements; fears seeing it drift to the other side
- exporters: wants to keep access to both markets; fears losing one of them for reasons it has no part in
- security officials: wants to have a protector it can count on; fears a pledge of neutrality that nobody would honour
- trade pact: an agreement on trading terms with a bloc > helps small polity, first bloc, exporters; hurts second bloc, security officials
- standards alignment: adopts a bloc's technical rules > helps first bloc, exporters; hurts small polity, second bloc
- basing rights: lets a bloc station forces or facilities > helps second bloc, security officials; hurts small polity, first bloc, exporters
- neutrality pledge: a formal promise to join neither side > helps small polity, exporters; hurts first bloc, second bloc, security officials
- investment screen: a review of purchases by outside investors > helps small polity, security officials; hurts first bloc, second bloc, exporters
- independent review > helps first bloc; hurts second bloc, security officials
- transition fund > helps small polity, exporters; hurts security officials
- sunset review > helps small polity, second bloc; hurts first bloc

### Foreign ownership of strategic assets and farmland
- stake: What is at stake is how much of the land and of the assets that matter most may be owned from abroad. / At stake is the balance between money that is welcome and control that is not.
- origin: Outside buyers have offered prices that no local buyer can match, and sales have gone through one at a time without any of them looking alarming. / The total has now reached a level that brought the question to the assembly, with more offers waiting.
- hard: Each seller has a right to the best price, and the sum of those sales is a transfer of control nobody voted for. / Refusing the money has a real cost in investment that does not happen, and the harm feared from accepting it may never come.
- ties: {b} manages land that it has already sold to {a} / {c} farms its fields under yearly leases from {b}
- foreign buyers: wants to invest where returns are good on the same terms as anyone; fears rules that single it out
- local sellers: wants to sell to whoever pays most; fears a cap that cuts the value of what it owns
- tenant farmers: wants to keep farming the land it works; fears an owner far away who knows only the yield
- treasury: wants to have the investment and the revenue; fears assets that are run with other interests in mind
- security officials: wants to keep vital assets under control it can rely on; fears dependence that is found out in a crisis
- ownership cap: a limit on the share that may be held from abroad > helps tenant farmers, security officials; hurts foreign buyers, local sellers, treasury
- review board: a body that examines each purchase before it goes through > helps tenant farmers, security officials; hurts foreign buyers, local sellers
- lease in place of sale: lets outsiders rent for a term but not own > helps tenant farmers, treasury, security officials; hurts foreign buyers, local sellers
- golden share: a public holding that carries a veto on key decisions > helps tenant farmers, security officials; hurts foreign buyers, treasury
- reciprocity rule: allows purchases only from places that allow the same in return > helps tenant farmers, security officials; hurts foreign buyers, local sellers
- independent review > helps foreign buyers, tenant farmers; hurts treasury, security officials
- transition fund > helps local sellers, tenant farmers; hurts treasury
- sunset review > helps foreign buyers, local sellers; hurts tenant farmers, security officials

### The border standard read as protectionism
- stake: What is at stake is whether a rule that a rich bloc applies to its own producers may also be applied to goods arriving from poorer ones. / At stake is where a standard ends and a trade barrier begins.
- origin: The bloc set a demanding standard at home, its producers complained of being undercut by imports that do not meet it, and a charge at the border was proposed. / Poor exporters had built their trade on that market and learned of the new rule from the published text.
- hard: Without the charge the standard only moves production abroad; with it, the cost of the bloc's principles is paid by people far poorer than its own. / The same measure is honest policy in the eyes of those who made it and a closed door in the eyes of those who meet it.
- ties: {b} sells the greater part of its goods to buyers in {a} / {c} imports raw materials and half-finished goods from {b}
- standard-setting bloc: wants to hold imports to the rule it keeps itself; fears a standard that only exports its industry
- poor exporters: wants to keep selling into its main market; fears a rule it had no voice in and cannot afford to meet
- home producers: wants to compete on equal terms inside its own market; fears being undercut for obeying the law
- consumers: wants to have goods that meet the standard at a fair price; fears paying more for a barrier with a fine name
- trade tribunal: wants to tell a real standard from a disguised barrier; fears a ruling that one side will ignore
- border charge: a levy on imports that do not meet the standard > helps standard-setting bloc, home producers; hurts poor exporters, consumers
- exemption for the poorest: frees the poorest exporters from the charge > helps poor exporters, consumers; hurts standard-setting bloc, home producers
- compliance aid: money and advice to help exporters meet the standard > helps poor exporters; hurts standard-setting bloc, home producers
- mutual recognition: accepts another jurisdiction's rules as equivalent > helps poor exporters, consumers, trade tribunal; hurts standard-setting bloc, home producers
- phase-in: brings the rule into force by stages > helps poor exporters, consumers; hurts standard-setting bloc, home producers
- independent review > helps poor exporters; hurts standard-setting bloc, trade tribunal
- transition fund > helps poor exporters; hurts standard-setting bloc
- sunset review > helps standard-setting bloc, home producers; hurts poor exporters, consumers

### Migration wanted by employers and resisted by receiving communities
- stake: What is at stake is how many newcomers arrive, where they settle and who bears the cost of receiving them. / At stake is the bargain between those who need workers and the places asked to take them in.
- origin: Employers could not fill their posts, recruitment from outside grew year by year, and arrivals concentrated in a few towns that had the cheap housing. / Schools, clinics and rents in those towns felt the change long before any extra money arrived.
- hard: The gain goes to employers and to the wider economy, and the strain is felt street by street in places that were not consulted. / The newcomers came lawfully to do work that was offered, and they are the ones blamed for decisions made by others.
- ties: {b} and {a} depend on the same housing, roads and clinics / {c} lives in lodgings that {b} lets to it
- employers: wants to fill the posts it cannot fill at home; fears quotas that leave work undone
- receiving communities: wants to have a say and the means to cope; fears being changed faster than it can absorb
- newcomers: wants to work and settle with secure standing; fears being kept as hands without rights
- public services: wants to have funding that follows the people it serves; fears more demand on the same budget
- council: wants to keep the town working and at peace; fears taking the blame for choices made above it
- entry quota: a limit on how many may come in each year > helps newcomers; hurts public services, council
- settlement fund: money for the places that receive newcomers > helps newcomers, public services; hurts council
- language classes: funded teaching of the local language > helps newcomers; hurts public services
- work permits: sets who may work, in what, and for how long > helps newcomers; hurts council
- housing allocation: decides how housing is shared among those who need it > helps newcomers; hurts public services, council
- independent review > helps council; hurts public services
- transition fund > helps newcomers, public services; hurts council
- sunset review > helps council; hurts newcomers

### Minority rights against majority preference
- stake: What is at stake is how far a majority may decide matters that a minority regards as its own. / At stake is the boundary of a protected sphere that votes cannot reach.
- origin: A measure popular with most voters touches a practice that matters deeply to a few, and it has passed its first reading. / Old guarantees were written in general words, and both sides now claim that those words are on their side.
- hard: Rule by the count of votes is the ordinary meaning of self-government, and a minority that always loses the count is not governing itself. / Every protection handed to the courts is a decision taken away from the voters, who have not agreed to lose it.
- ties: {b} and {a} live in the same towns and marry into each other's families / {c} picks its lay judges from lists drawn up by {b}
- majority: wants to see its vote decide common matters; fears a veto held by people it cannot outvote
- minority: wants to keep a sphere in which it is not outvoted; fears rights that last only until the next election
- courts: wants to apply guarantees that mean something; fears being seen as rulers that nobody chose
- local officials: wants to have rules it can apply to everyone alike; fears being caught between the law and its neighbours
- civic associations: wants to keep the two sides talking; fears a contest that leaves no middle ground
- protected sphere: sets which matters are placed beyond ordinary votes > helps courts, civic associations; hurts local officials
- local opt-out: lets a locality depart from the general rule > helps local officials; hurts courts
- supermajority rule: requires more than a bare majority for certain decisions > helps civic associations; hurts local officials
- review tribunal: a body that tests measures against the guarantees > helps courts, civic associations; hurts local officials
- public funding: public money for the minority's own institutions > helps civic associations; hurts local officials
- independent review > helps courts; hurts local officials
- transition fund > helps local officials; hurts civic associations
- sunset review > helps local officials; hurts courts

### Security powers against liberties in an emergency
- stake: What is at stake is how much power the security service is given in an emergency and how that power is taken back afterwards. / At stake is the balance between safety now and liberty later.
- origin: An attack shook public confidence, the service said that its hands were tied, and a bill of new powers was drafted within days. / Powers granted in earlier emergencies were renewed long after the danger passed, and that record is quoted by both sides.
- hard: A service without the powers may fail to stop the next attack, and a service with them answers to fewer people than before. / Those who would be watched or held have no way of proving in advance that they are not the danger.
- ties: {b} sits on the panel that inspects the files of {a} / {c} turns to {b} for free legal advice
- security service: wants to have the means to prevent the next attack; fears being blamed for a failure it warned about
- civil liberty advocates: wants to keep the limits that protect the innocent; fears powers that outlive their reason
- frightened public: wants to feel safe again soon; fears both the next attack and what is done in its name
- courts: wants to keep every use of power open to review; fears being bypassed in the name of urgency
- assembly: wants to act firmly and keep control of what it grants; fears voting powers it can never recall
- detention period: sets how long a person may be held without charge > helps security service, frightened public; hurts civil liberty advocates, courts
- surveillance warrant: sets what approval is needed to watch a person > helps civil liberty advocates, courts; hurts security service, frightened public
- sunset clause: a date on which the powers lapse unless renewed > helps civil liberty advocates, assembly; hurts security service, frightened public
- oversight panel: a body that reviews how the powers are used > helps civil liberty advocates, frightened public, courts; hurts security service
- emergency decree: lets the executive act without a prior vote > helps security service, frightened public; hurts civil liberty advocates, courts, assembly
- independent review > helps civil liberty advocates, courts; hurts security service
- transition fund > helps security service, frightened public; hurts assembly
- sunset review > helps civil liberty advocates, assembly; hurts security service, frightened public

### Decentralisation to diverging regions
- stake: What is at stake is how much taxing and spending power passes from the centre to regions that differ widely in wealth. / At stake is the balance between rule that fits each place and equal services across all of them.
- origin: Regions long complained that the centre decided badly from afar, and a reform now offers them their own taxes and their own choices. / The richer regions would do well alone, and the poorer ones depend on transfers that the reform puts in question.
- hard: Letting each region keep what it raises rewards effort and good government, and also good luck. / Common standards hold the polity together and are exactly what the regions asked to be free of.
- ties: {b} sends many of its young people to work in {a} / {c} staffs its offices largely with people from {b}
- rich regions: wants to keep more of what it raises; fears paying for others without end or thanks
- poor regions: wants to have the means to offer comparable services; fears being left with powers and no money
- centre: wants to hold the polity together; fears regions that go their own way on everything
- border towns: wants to have rules that match across the line it lives on; fears falling between two systems
- audit office: wants to see where the money goes; fears many sets of books that nobody can compare
- tax devolution: passes taxing powers to the regions > helps rich regions; hurts poor regions, centre, audit office
- equalisation grant: transfers between regions to even out their means > helps poor regions, centre; hurts rich regions
- shared standards: common minimum rules for services everywhere > helps poor regions, centre, border towns, audit office; hurts rich regions
- opt-out right: lets a region decline a common programme > helps rich regions; hurts poor regions, centre, border towns
- joint services: services run together by several regions > helps poor regions, border towns; hurts rich regions, audit office
- independent review > helps poor regions, audit office; hurts centre
- transition fund > helps poor regions, border towns; hurts rich regions
- sunset review > helps rich regions; hurts poor regions, centre

### School choice and sorting
- stake: What is at stake is how children are allotted to schools and what happens to the schools that families leave. / At stake is the balance between a family's freedom to choose and the mix of pupils in each school.
- origin: Parents were given the right to choose, the schools with good results filled up, and the others lost pupils and the money that follows them. / House prices near the popular schools rose until living there became a way of buying a place.
- hard: No family does wrong by seeking the best school it can find, and the sum of those choices leaves some schools with only those who could not move. / Every rule that mixes pupils takes a choice away from some family that had it.
- ties: {b} shares car journeys and childminders with {a} / {c} lends its sports hall and laboratories to the children of {b}
- choosing families: wants to keep the right to pick its school; fears being assigned by a rule that ignores its child
- families who stay: wants to have a good school close to home; fears being left in one that others have fled
- popular schools: wants to keep the conditions that made it succeed; fears being reshaped by quota
- emptying schools: wants to have the pupils and money to recover; fears a slow closure by loss of numbers
- school board: wants to offer every child a decent place; fears a system that sorts children by their parents' means
- catchment rule: assigns places by where a family lives > helps families who stay, emptying schools, school board; hurts choosing families, popular schools
- lottery places: assigns some places by drawing lots > helps families who stay, emptying schools; hurts choosing families, popular schools
- transport aid: pays for travel to a school further away > helps choosing families, popular schools; hurts families who stay, emptying schools, school board
- funding per pupil: sets how much money follows each pupil > helps choosing families, popular schools; hurts families who stay, emptying schools
- school closure rule: sets when a school that loses pupils is closed > helps popular schools, school board; hurts families who stay, emptying schools
- independent review > helps families who stay, emptying schools; hurts popular schools, school board
- transition fund > helps families who stay, emptying schools; hurts school board
- sunset review > helps families who stay, emptying schools; hurts choosing families

### Which language the state speaks
- stake: What is at stake is which language is used in schools, offices and public life, and what place is left for the other. / At stake is the public standing of two languages spoken within one polity.
- origin: The main language spread with trade and administration, and the lesser one retreated to homes and villages until its speakers organised. / A new education law must say in which language children are taught, and the old practice of saying nothing no longer holds.
- hard: One common language opens every job and office to everyone and tells some children that their mother tongue is for the kitchen. / Two parallel systems keep both languages alive and may raise two publics that cannot talk to each other.
- ties: {b} and {a} work side by side in the same shops and offices / {c} teaches the children of {b} in mixed classes
- speakers of the main language: wants to deal with the state in the language most people use; fears being required to learn another to hold a post
- speakers of the lesser language: wants to see its language used in public life; fears its children losing it within a generation
- teachers: wants to teach in a language its pupils understand; fears a change it is not trained or staffed for
- employers: wants to hire from one pool of workers who understand each other; fears paying for everything twice
- education board: wants to give every child both roots and a future; fears a compromise that delivers neither
- official status: sets which languages the state recognises > helps teachers; hurts employers, education board
- schooling language: sets the language in which children are taught > helps education board; hurts teachers
- public service language: sets the languages in which offices deal with people > helps education board; hurts employers
- broadcasting share: sets how much air time each language gets > helps teachers; hurts employers
- transition period: sets how long the change is given to take effect > helps teachers, employers; hurts education board
- independent review > helps employers; hurts education board
- transition fund > helps teachers; hurts education board
- sunset review > helps employers; hurts teachers

### Secession: who decides membership
- stake: What is at stake is whether a region may leave, who has a vote on it, and what happens to those who would rather stay. / At stake is the procedure for a separation that some see as a right and others as a breach.
- origin: A movement for leaving won the region's last election, and the remainder answered that the matter concerns everyone. / Inside the region there is a minority that wants to stay, concentrated in districts that would become a border.
- hard: Whether the voters are the region or the whole polity decides the result before a single vote is cast, and no neutral ground exists for choosing between them. / Any line that frees one group to go its own way leaves another group on the wrong side of it.
- ties: {b} and {a} are joined by one power grid and one railway / {c} does most of its trade with {b}
- leaving region: wants to decide its own future by its own vote; fears a rule that lets others hold it in
- remainder: wants to have a say in the break-up of what it belongs to; fears losing territory, assets and neighbours by a vote it had no part in
- minority inside the region: wants to stay within the polity it identifies with; fears being carried out against its will
- neighbouring polities: wants to see a settled outcome on its border; fears a precedent for its own regions
- high court: wants to keep the process within some law; fears ruling on what no law foresaw
- vote threshold: sets the share of votes needed for the decision to count > helps minority inside the region, neighbouring polities; hurts high court
- who may vote: decides which people are entitled to vote on the question > helps minority inside the region, high court; hurts neighbouring polities
- asset split: divides common property and debts between the two sides > helps neighbouring polities; hurts minority inside the region
- transition period: sets how long the change is given to take effect > helps minority inside the region, neighbouring polities; hurts high court
- minority guarantee: protections for those who end on the side they did not choose > helps minority inside the region, high court; hurts neighbouring polities
- independent review > helps minority inside the region; hurts high court
- transition fund > helps minority inside the region; hurts neighbouring polities
- sunset review > helps high court; hurts minority inside the region, neighbouring polities

### Exemption from a general law
- stake: What is at stake is whether a community may be excused from a law that binds everyone else, and how far. / At stake is the reach of a general law over a group that lives by its own rules.
- origin: The community has kept its ways for generations, a new general law collides with one of them, and it has asked to be left out. / Some of its own members have said, quietly, that they would rather have the law's protection.
- hard: Forcing the law on the community breaks something its members hold sacred, and excusing it withdraws the law from those inside who need it most. / The wider public is asked to accept that a rule it must obey does not bind its neighbours.
- ties: {b} and {a} trade at the same market every week / {c} has brothers, sisters and cousins living among {b}
- exempted community: wants to live by its own rules in its own affairs; fears being dissolved by laws made for others
- wider public: wants to see one law for everyone; fears exemptions that multiply once the first is granted
- dissenting members of the community: wants to have the protection that everyone else has; fears being left to the authority it disagrees with
- courts: wants to draw a line it can defend in the next case; fears ruling on the truth of beliefs
- officials: wants to have a rule it can apply without judging lives; fears checking who truly belongs
- scope of exemption: sets which parts of the law the community is excused from > hurts dissenting members of the community, officials
- exit right: secures a member's freedom to leave the community > helps dissenting members of the community, courts
- registration: requires those who claim the exemption to be recorded > helps officials; hurts dissenting members of the community
- review period: sets how often the exemption is looked at again > helps dissenting members of the community; hurts courts, officials
- equivalent duty: a different obligation asked in place of the one excused > helps courts, officials; hurts dissenting members of the community
- independent review > helps dissenting members of the community; hurts courts
- transition fund > helps dissenting members of the community; hurts officials
- sunset review > helps courts; hurts officials

### Assisted dying
- stake: What is at stake is whether, and under which safeguards, a person may lawfully be helped to end their life. / At stake is the law at the end of life, between a person's own choice and the protection of those who might be pressed.
- origin: Cases of long suffering came before the courts one after another, opinion shifted, and a bill has now been brought in. / Other jurisdictions have changed their law in different ways, and each side quotes their experience as proof.
- hard: A competent person asking for release makes a claim that is hard to refuse to their face. / Once it is lawful, those who are old, ill or costly to care for may come to feel that asking is expected of them, and no safeguard can read a mind.
- ties: {b} and {a} have members in the same hospital wards / {c} looks after seriously ill members of {b}
- petitioners for the right: wants to decide the manner of its own death; fears being kept alive in a state it would not choose
- objectors to the right: wants to keep the law's protection of every life; fears a change that cannot be confined to hard cases
- palliative physicians: wants to see suffering relieved by good care first; fears that the cheaper answer displaces the better one
- disability advocates: wants to see no life rated as less worth living; fears quiet pressure on people who depend on others
- health board: wants to have rules that can be applied and checked; fears errors that cannot be corrected
- eligibility rule: sets who may ask > hurts palliative physicians, disability advocates
- waiting period: sets the time that must pass between request and act > helps palliative physicians, disability advocates; hurts health board
- review panel: a body that examines each request > helps disability advocates; hurts palliative physicians
- palliative care funding: public money for care at the end of life > helps palliative physicians, disability advocates; hurts health board
- conscience clause: lets staff decline to take part > helps palliative physicians; hurts health board
- independent review > helps disability advocates; hurts health board
- transition fund > helps palliative physicians; hurts health board
- sunset review > helps disability advocates; hurts palliative physicians

### Group quotas
- stake: What is at stake is whether places are reserved for a group that was long shut out, and for how long. / At stake is how a past exclusion is repaired and at whose cost.
- origin: The barriers were removed years ago, the numbers hardly moved, and a quota was proposed to make them move. / Those who would compete for the remaining places point out that they had no part in the exclusion.
- hard: Without a push the old pattern repeats itself through habit and networks; with a quota a person is passed over for something others did. / A measure meant to be temporary creates people with a stake in keeping it.
- ties: {b} and {a} sit the same entrance examinations every year / {c} takes on trainees from {b} each autumn
- group favoured by the quota: wants to enter where it was long kept out; fears being told to wait for a fairness that never arrives
- group not favoured by the quota: wants to be judged on its own record; fears paying personally for a wrong it did not do
- employers: wants to choose the people it thinks best; fears rules that add cost and dispute to every appointment
- equality board: wants to see the numbers change in fact; fears a rule that changes numbers and not minds
- recent entrants: wants to be seen as there on merit; fears a label that follows it whatever it does
- quota share: sets the share of places reserved > helps equality board; hurts employers, recent entrants
- sunset date: sets when the quota ends > helps employers, recent entrants; hurts equality board
- outreach funding: money to widen the pool of applicants > helps equality board, recent entrants; hurts employers
- blind selection: hides applicants' identity from those who choose > helps recent entrants; hurts employers
- appeal right: lets a person contest a decision made under the quota > helps equality board, recent entrants; hurts employers
- independent review > helps equality board; hurts employers
- transition fund > helps employers, recent entrants; hurts equality board
- sunset review > helps employers; hurts equality board

### Emissions cuts with each bloc waiting for others
- stake: What is at stake is how the task of cutting emissions is divided among blocs that all share one atmosphere. / At stake is who cuts first, how much, and who pays for the rest.
- origin: The industrial bloc emitted most in the past, the developing bloc emits most of the growth, and each quotes the figure that favours it. / Earlier pledges were made without any means of holding anyone to them, and most were missed.
- hard: A bloc that cuts alone bears the full cost and gets a small share of the benefit, which it would have got anyway had others cut. / Past and present emitters disagree about what is fair, and both have a point.
- ties: {b} builds its factories with machines and loans from {a} / {c} supplies {b} with oil under long contracts
- industrial bloc: wants to see all large emitters bound together; fears cutting alone while its industry moves away
- developing bloc: wants to have room to grow as others once did; fears being asked to stay poor to repair a harm it did not cause
- fuel exporters: wants to keep selling what it lives from; fears a world that stops buying before it has anything else
- low-lying states: wants to see deep cuts soon; fears being the cost that others decide to accept
- secretariat: wants to get commitments that can be checked; fears another round of promises without teeth
- emission cap: a limit on how much each bloc may emit > helps developing bloc, low-lying states, secretariat; hurts industrial bloc, fuel exporters
- border charge: a levy on imports from places without comparable limits > helps industrial bloc; hurts developing bloc, fuel exporters
- clean fund: common money for cutting emissions where it is cheapest > helps developing bloc, low-lying states, secretariat; hurts industrial bloc, fuel exporters
- technology sharing: makes cleaner methods available across blocs > helps developing bloc, low-lying states; hurts industrial bloc, fuel exporters
- review cycle: sets how often commitments are checked and renewed > helps industrial bloc, low-lying states, secretariat; hurts developing bloc, fuel exporters
- independent review > helps industrial bloc, low-lying states; hurts developing bloc
- transition fund > helps developing bloc, fuel exporters; hurts secretariat
- sunset review > helps industrial bloc, developing bloc; hurts fuel exporters, low-lying states

### Vaccine sharing in a pandemic
- stake: What is at stake is how a scarce vaccine is divided between the states that make it and the states that have none. / At stake is who is protected first while there are not enough doses for all.
- origin: The first doses came out of plants in a handful of states, which had paid for the research and placed their orders early. / Elsewhere health workers face the disease unprotected while the producing states begin on their lower-risk groups.
- hard: A government answers first to its own people, and a dose saves more lives in an exposed ward abroad than in a healthy adult at home. / The disease left to spread anywhere may come back changed, so that hoarding has a cost even to the hoarder, though a later and less visible one.
- ties: {b} supplies the glass vials and raw materials used in {a} / {c} tests its new medicines in the clinics of {b}
- producing states: wants to protect its own people with what it paid for; fears sending doses abroad and facing a new wave at home
- states without doses: wants to protect at least those most at risk; fears waiting at the back of the queue for a year
- manufacturers: wants to be paid and keep control of what it developed; fears losing its rights in the name of the emergency
- health workers: wants to be protected while it treats the sick; fears working exposed while healthy people elsewhere are served
- common health office: wants to send doses where they prevent most deaths; fears a scheme that members sign and then bypass
- export share: sets the part of each producer's output that must go abroad > helps states without doses, common health office; hurts producing states, manufacturers
- pooled purchase: buys doses jointly and shares them by an agreed rule > helps states without doses, manufacturers, common health office; hurts producing states
- licence waiver: lets others make the vaccine without the maker's consent > helps states without doses; hurts producing states, manufacturers
- priority order: sets which groups are served first everywhere > helps states without doses, health workers, common health office; hurts producing states
- stockpile release: sends out doses that are held in reserve > helps states without doses, health workers; hurts producing states, manufacturers
- independent review > helps states without doses; hurts producing states, common health office
- transition fund > helps producing states, manufacturers; hurts common health office
- sunset review > helps producing states; hurts states without doses

### A dangerous technology with no enforceable treaty
- stake: What is at stake is whether rival blocs can agree to hold back a technology that each fears the other will reach first. / At stake is restraint in a race where nobody can see what the other side is doing.
- origin: Work that was once open and shared moved behind closed doors as its dangers and its advantages became clear together. / Both blocs have said that they favour limits, and neither has accepted the inspections that would make limits mean anything.
- hard: Holding back is safe only if the rival also holds back, and neither can verify the other. / The smaller states carry the risk and have no place in the race or at the table.
- ties: {b} sends its best students to the universities of {a} / {c} hosts research stations that are run by {b}
- leading bloc: wants to keep its lead while lowering the risk; fears that a pause only lets its rival catch up
- rival bloc: wants to close the gap before any rules freeze it; fears limits written by whoever is ahead
- smaller states: wants to be safe from an accident it has no part in; fears rules made by two powers for themselves
- independent laboratories: wants to go on working openly under clear rules; fears being shut down while the secret programmes run on
- inspectorate: wants to have access that makes its reports believable; fears certifying what it was not allowed to see
- development pause: an agreed halt to further work for a set time > helps rival bloc, smaller states, inspectorate; hurts leading bloc, independent laboratories
- inspection regime: sets what outside inspectors may visit and check > helps smaller states, inspectorate; hurts leading bloc, rival bloc, independent laboratories
- shared safety rules: common rules of conduct for all who do the work > helps smaller states, inspectorate; hurts leading bloc, rival bloc
- export control: limits on passing the technology to others > helps leading bloc; hurts rival bloc, smaller states, independent laboratories
- incident reporting: a duty to report accidents and near misses > helps smaller states, independent laboratories, inspectorate; hurts leading bloc, rival bloc
- independent review > helps smaller states; hurts rival bloc, inspectorate
- transition fund > helps leading bloc, smaller states; hurts inspectorate
- sunset review > helps leading bloc, rival bloc; hurts smaller states, inspectorate

### Rising and established powers each reading defence as threat
- stake: What is at stake is whether two powers can stop measures taken for safety from being read as preparations to attack. / At stake is the level of forces and of suspicion between a power that has long led and one that is catching up.
- origin: The rising power built forces to match its new weight, the established one answered by reinforcing its own, and each quotes the other's build-up as its reason. / A recent incident between patrols ended without loss and showed how little stood between routine and crisis.
- hard: Each side knows its own intentions and can only guess at the other's, and guns bought for defence look the same as guns bought for attack. / Restraint offered alone looks like weakness, and matching every move makes both sides poorer and no safer.
- ties: {b} holds much of the public debt of {a} / {c} uses roads and ports built on credit from {b}
- established power: wants to keep the order it built and leads; fears being displaced by slow and deniable steps
- rising power: wants to have a place that matches its weight; fears being hemmed in before it gets there
- states in between: wants to stay out of a contest it cannot win; fears being made the ground it is fought on
- arms makers: wants to have steady orders; fears limits that close its lines
- standing conference: wants to keep the two sides talking through each crisis; fears being a room where both state their positions and leave
- force limit: a ceiling on forces in an agreed area > helps established power, states in between, standing conference; hurts rising power, arms makers
- notice of exercises: a duty to announce manoeuvres in advance > helps states in between, standing conference; hurts established power, rising power
- buffer zone: an area that both sides keep clear of forces > helps rising power, states in between, standing conference; hurts established power, arms makers
- direct line: a permanent channel between the two commands > helps established power, states in between, standing conference; hurts rising power, arms makers
- joint patrol: patrols carried out together > helps rising power, states in between; hurts established power, arms makers
- independent review > helps states in between; hurts rising power, standing conference
- transition fund > helps states in between; hurts arms makers, standing conference
- sunset review > helps rising power, arms makers; hurts established power

### The unilateral thermostat
- stake: What is at stake is whether one bloc may act alone to cool the climate for everyone, and who answers for the side effects. / At stake is control over an intervention that reaches every state and was chosen by one.
- origin: As warming went on and cuts in emissions lagged, one bloc announced that it was able and willing to intervene on its own. / Scientific bodies agree that the effect on temperature would be quick, and disagree about what would happen to rainfall and where.
- hard: The bloc that acts cannot limit the effect to itself, and those harmed could never prove that their drought was its doing. / Once begun, the intervention has to be kept up, since stopping suddenly would bring back the warming all at once.
- ties: {b} gets its weather and satellite data from {a} / {c} buys its staple grain from the farmlands of {b}
- deploying bloc: wants to act while there is time; fears being held hostage to the slowest member of a council
- blocs harmed by changed rains: wants to have a veto over what changes its weather; fears losses that nobody will admit to causing
- vulnerable states: wants to see relief from heat that is already hurting it; fears being the test case either way
- scientific bodies: wants to see evidence gathered before any commitment; fears its caution being used as cover by all sides
- common council: wants to bring the decision under shared rules; fears a fact on the ground it can only take note of
- deployment limit: a ceiling on the scale of the intervention > helps blocs harmed by changed rains, common council; hurts deploying bloc, vulnerable states
- consent rule: sets whose agreement is needed before it goes ahead > helps blocs harmed by changed rains, vulnerable states, common council; hurts deploying bloc
- compensation fund: money for those who suffer losses afterwards > helps blocs harmed by changed rains, vulnerable states; hurts deploying bloc, common council
- monitoring body: an independent body that tracks effects and reports > helps blocs harmed by changed rains, vulnerable states, scientific bodies; hurts deploying bloc
- phase-out plan: an agreed way of winding the intervention down > helps blocs harmed by changed rains, scientific bodies, common council; hurts deploying bloc, vulnerable states
- independent review > helps blocs harmed by changed rains, scientific bodies; hurts deploying bloc, common council
- transition fund > helps blocs harmed by changed rains, vulnerable states; hurts deploying bloc
- sunset review > helps blocs harmed by changed rains, scientific bodies; hurts deploying bloc, vulnerable states

### Refugee burden sharing
- stake: What is at stake is how the care of people who have fled is divided between the states next door and the states far away. / At stake is who shelters the displaced, who pays, and for how long.
- origin: The fighting drove people over the nearest border, where poor neighbours took them in while richer states further off sent statements and some money. / The camps were meant to last months and have lasted years, and the hosts' patience and budgets are both worn.
- hard: Every state affirms the duty to give shelter, and geography hands the whole of it to those least able to afford it. / Each distant state can count on the others to do their share, and so few of them do.
- ties: {b} runs military bases and airfields on the soil of {a} / {c} has relatives already settled in the cities of {b}
- neighbouring hosts: wants to see the load shared by those with means; fears being left as the world's waiting room
- distant rich states: wants to help without opening an unlimited commitment; fears arrivals it cannot plan for
- displaced people: wants to be safe and able to work and settle somewhere; fears years in camps with no status and no end
- aid agencies: wants to have steady funding and access; fears appeals that are met for a season and then forgotten
- common council: wants to agree a rule for sharing that holds; fears quotas that members accept and do not fill
- resettlement quota: sets how many each state takes in > helps neighbouring hosts, displaced people, common council; hurts distant rich states
- host funding: money for the states that shelter most > helps neighbouring hosts, displaced people, aid agencies; hurts distant rich states
- work rights: lets the displaced take lawful work > helps displaced people, aid agencies; hurts neighbouring hosts
- processing centres: places where claims are examined before onward travel > helps distant rich states; hurts neighbouring hosts, displaced people, aid agencies
- return scheme: organised return when conditions allow > helps neighbouring hosts, distant rich states, common council; hurts displaced people, aid agencies
- independent review > helps neighbouring hosts, displaced people; hurts distant rich states, common council
- transition fund > helps neighbouring hosts, aid agencies; hurts distant rich states
- sunset review > helps neighbouring hosts, common council; hurts displaced people

### First come, first served on a new frontier
- stake: What is at stake is how rights to a newly reachable domain are handed out before most parties are able to go there. / At stake is the rule for claims on a frontier that belongs, so far, to nobody.
- origin: A few well-funded ventures can now reach it, they have staked the best sites, and they ask for their claims to be made secure. / Most states lack the means to go and are told that the old rule of first arrival will apply.
- hard: Nobody will sink money into a place it might be ordered to leave, and whatever is secured for the first is closed to the rest for good. / Holding areas back for those who cannot yet come leaves value idle that could be serving everyone now.
- ties: {b} hires its transport and surveyors from {a} / {c} leases land for supply bases to {b}
- first claimants: wants to hold securely what it reached and developed; fears rules that are rewritten once it has paid the cost
- latecomers: wants to find something left when it arrives; fears a map with every good site already taken
- states without the means to go: wants to have a share in what is called a common heritage; fears watching it divided among others
- investors: wants to have clear title before it commits; fears a long dispute that makes any claim worthless
- registry: wants to keep one record that all accept; fears rival lists and overlapping claims
- claim size limit: a ceiling on how much one party may claim > helps latecomers, states without the means to go; hurts first claimants, investors
- royalty pool: payments by claimants that are shared among all > helps latecomers, states without the means to go, registry; hurts first claimants, investors
- reserved areas: areas held back for those who come later > helps latecomers, states without the means to go; hurts first claimants, investors
- use-it-or-lose-it rule: cancels claims that are not worked > helps latecomers, registry; hurts first claimants, investors
- licence auction: sells rights to the highest bidder > helps latecomers, investors, registry; hurts first claimants, states without the means to go
- independent review > helps latecomers; hurts first claimants, registry
- transition fund > helps first claimants, investors; hurts states without the means to go
- sunset review > helps latecomers, states without the means to go; hurts first claimants, investors

### The outbreak punished for being reported
- stake: What is at stake is whether a state that reports a new disease early is protected from the trade and travel bans that follow. / At stake is the price of honesty about an outbreak.
- origin: The last state to report promptly saw its exports refused and its visitors turned back within days, and other governments took note. / A cluster of cases has now appeared, and the officials concerned know both what the rules ask and what happened last time.
- hard: Early notice protects everyone else, and its cost falls on the one that gives it. / Each trading partner acts sensibly in shutting its border, and together they teach every state to keep quiet.
- ties: {b} buys fresh food and textiles from {a} every week / {c} travels on passports and visas issued by {b}
- reporting state: wants to do its duty without being ruined for it; fears being isolated while quieter states go on trading
- trading partners: wants to keep the disease out; fears being the one that left its border open
- travellers: wants to move freely and safely; fears being stranded, or exposed without knowing it
- health office: wants to hear early and in full; fears learning of the next outbreak from rumours
- exporters of the reporting state: wants to go on selling goods that carry no risk; fears losing a season's trade to someone else's caution
- reporting duty: an obligation to notify new cases quickly > helps trading partners, travellers, health office; hurts reporting state, exporters of the reporting state
- trade ban limit: a limit on how far others may restrict trade in response > helps reporting state, exporters of the reporting state; hurts trading partners, travellers
- compensation for reporting: payments to a state that suffers for reporting > helps reporting state, health office, exporters of the reporting state; hurts trading partners
- inspection access: lets outside experts visit and check > helps trading partners, travellers, health office; hurts reporting state, exporters of the reporting state
- emergency fund: money ready for release when an outbreak is declared > helps reporting state, travellers, health office; hurts trading partners
- independent review > helps trading partners; hurts reporting state, health office
- transition fund > helps reporting state, exporters of the reporting state; hurts trading partners
- sunset review > helps reporting state; hurts trading partners, health office

### The catastrophe with no constituency
- stake: What is at stake is how much is spent on guarding against a rare catastrophe that no voter expects to live to see. / At stake is the weight given to a small chance of a loss too large to recover from.
- origin: Researchers have warned for years, their estimates are uncertain, and each budget round the item is the first to be trimmed. / Nothing has gone wrong so far, and that is taken by some as proof of safety and by others as luck.
- hard: The odds in any one year are low, the cost of precautions is certain, and the people who would be saved are mostly not yet born. / Nobody can show afterwards that a quiet year was due to the precautions and not to chance.
- ties: {b} has its laboratories paid for by a levy on {a} / {c} commissions most of its risk studies from {b}
- present taxpayers: wants to see its taxes spent on needs it can see; fears paying for protection against a fear it does not share
- safety researchers: wants to have the means to reduce a risk it has studied; fears being proved right in the worst way
- industry: wants to work without costly duties based on guesses; fears liability for events nobody can foresee
- trustee for future residents: wants to keep later generations from an avoidable disaster; fears being outvoted by those alive today
- treasury: wants to keep rare risks from crowding out daily needs; fears a bill, if the worst comes, that no budget could meet
- safety budget: yearly money for reducing the risk > helps safety researchers, trustee for future residents; hurts present taxpayers, treasury
- reserve stockpile: supplies kept ready against the event > helps industry, trustee for future residents; hurts present taxpayers, treasury
- early warning system: watches for the first signs > helps safety researchers, trustee for future residents; hurts present taxpayers, industry
- liability rule: sets who pays if harm is shown > helps present taxpayers, safety researchers, trustee for future residents; hurts industry
- drill programme: regular practice of the emergency plans > helps safety researchers, trustee for future residents; hurts present taxpayers, industry, treasury
- independent review > helps safety researchers, trustee for future residents; hurts industry
- transition fund > helps present taxpayers, industry; hurts trustee for future residents, treasury
- sunset review > helps present taxpayers, industry; hurts safety researchers, trustee for future residents

### The drug that stops working
- stake: What is at stake is how a class of medicines is used now that every use wears down their power to cure. / At stake is the rationing of effectiveness that all share and nobody owns.
- origin: The drugs were cheap and worked on nearly everything, so they were prescribed freely and fed to livestock, and resistance spread. / Few replacements are in development, since a new drug that is rightly kept in reserve earns its maker little.
- hard: A patient in front of a doctor is helped by the prescription, and the cost of it falls on unknown patients years ahead. / The sales that fund research into new drugs are the same sales that use the old ones up.
- ties: {b} supplies the kitchens of {a} with meat and milk / {c} sells the larger part of its output to {b}
- hospitals: wants to treat today's infections with what works; fears wards in which nothing works any more
- livestock keepers: wants to keep its animals healthy and its costs down; fears a ban that its competitors elsewhere escape
- drug makers: wants to earn a return on new medicines; fears being asked to invent drugs it may not sell
- patients today: wants to get the treatment that helps it now; fears being refused for the sake of people it will never meet
- health office: wants to keep the drugs working as long as possible; fears a rule that doctors and farmers quietly ignore
- prescribing limit: restricts when the drugs may be given to patients > helps livestock keepers, health office; hurts hospitals, drug makers, patients today
- farm use ban: forbids routine use on animals > helps hospitals, health office; hurts livestock keepers, drug makers
- reserve list: keeps the newest drugs back for cases where nothing else works > helps hospitals, health office; hurts drug makers, patients today
- development prize: a payment for a new drug that does not depend on its sales > helps hospitals, drug makers, patients today; hurts livestock keepers, health office
- diagnostic rule: requires a test before the drug is given > helps drug makers, health office; hurts hospitals, patients today
- independent review > helps hospitals; hurts drug makers, health office
- transition fund > helps livestock keepers, drug makers; hurts health office
- sunset review > helps livestock keepers, patients today; hurts health office

### Who gets the last bed
- stake: What is at stake is the rule by which scarce hospital beds are given out when more people need them than there are beds. / At stake is who is treated first when not everyone can be.
- origin: A surge of cases filled the wards within weeks, and decisions that used to be made quietly at the bedside now have to be written down. / The draft rule was leaked, and every group could see where it stood in it.
- hard: Each principle on offer is one that most people accept, and applied to the same bed they name different patients. / Whoever is passed over under the rule is a person with a name, and the rule's authors will be asked why.
- ties: {b} is treated by the same nurses and machines as {a} / {c} includes the nurses and drivers who look after {b}
- critical patients: wants to be treated according to how urgent its need is; fears being ranked behind others for reasons unrelated to need
- long-term patients: wants to keep the care it already depends on; fears losing its place to the emergency
- essential workers: wants to be treated quickly so that it can go back to work others rely on; fears being exposed first and served last
- disability advocates: wants to see every life counted equally; fears scoring rules that rate some lives lower
- hospital board: wants to have a rule its staff can apply and defend; fears leaving each doctor to decide alone
- triage order: ranks patients by an agreed measure > helps critical patients, hospital board; hurts long-term patients, disability advocates
- lottery: gives places by drawing lots among those who qualify > helps long-term patients, disability advocates; hurts critical patients, essential workers, hospital board
- reserved beds: beds kept back for named groups > helps essential workers; hurts critical patients, long-term patients, hospital board
- transfer scheme: moves patients to hospitals with room > helps critical patients, hospital board; hurts long-term patients
- surge ward: temporary extra capacity > helps critical patients, long-term patients; hurts essential workers, hospital board
- independent review > helps long-term patients, disability advocates; hurts hospital board
- transition fund > helps long-term patients; hurts hospital board
- sunset review > helps long-term patients, disability advocates; hurts critical patients

### The price of the cure
- stake: What is at stake is whether the health fund pays the price asked for a new cure, and what it gives up elsewhere if it does. / At stake is the price of a treatment that works, set by the one firm that makes it.
- origin: The cure took many years and much money to develop, it works, and the maker has set a price for each patient that the fund's budget was never built for. / Patients who know that a cure exists have organised, and their cases are in the newspapers.
- hard: Paying in full takes more health from other patients, through services cut, than the cure gives to those who receive it. / Refusing denies people who can be named, and tells every laboratory that the next cure will not be paid for.
- ties: {b} relies on volunteers from {a} for its trials / {c} takes several older medicines that only {b} makes
- patients awaiting the cure: wants to be given the treatment that exists; fears dying of a price
- maker: wants to earn what it says its research cost and risked; fears having its discovery taken at a price set by the buyer
- other patients in the system: wants to keep the services it relies on; fears paying for the cure with its own care
- health fund: wants to buy the most health with a fixed budget; fears a precedent it must follow for every new drug
- future patients: wants to see research into cures go on; fears a signal that stops the next one being developed
- price cap: a ceiling on what the fund will pay > helps patients awaiting the cure, other patients in the system, health fund; hurts maker, future patients
- instalment payment: spreads the cost over a number of years > helps patients awaiting the cure, maker; hurts other patients in the system
- compulsory licence: lets others make the treatment without the maker's consent > helps patients awaiting the cure, other patients in the system, health fund; hurts maker, future patients
- outcome-based payment: pays only where the treatment works > helps patients awaiting the cure, other patients in the system, health fund; hurts maker
- research credit: public support for the cost of developing treatments > helps maker, future patients; hurts other patients in the system, health fund
- independent review > helps patients awaiting the cure, future patients; hurts maker
- transition fund > helps maker, future patients; hurts health fund
- sunset review > helps patients awaiting the cure, other patients in the system; hurts maker, future patients

### Prevention or rescue
- stake: What is at stake is how a fixed health budget is divided between treating those who are ill now and keeping others from falling ill. / At stake is the choice between the visible queue and the invisible gain.
- origin: Waiting lists have lengthened for years, and studies show that much of the illness on them could have been prevented at low cost. / Each attempt to move money towards prevention has been reversed at the first news story about a patient left waiting.
- hard: The patients in the queue have faces and are suffering now, and the people whom prevention would spare do not know who they are. / Money moved today lengthens the queue today, and the benefit appears years later in illnesses that do not occur.
- ties: {b} is registered with the same family doctors as {a} / {c} gets a fixed yearly fee for every member of {b}
- waiting patients: wants to be treated soon; fears waiting longer so that strangers stay well
- healthy people at risk: wants to stay well; fears an illness that could have been caught early
- clinics: wants to have the staff and hours to do both tasks; fears being asked for more with the same means
- health fund: wants to get the most health for its money over time; fears headlines about the queue this year
- local employers: wants to have a healthy workforce; fears paying a levy for gains it cannot see
- screening programme: checks people for early signs of illness > helps healthy people at risk, local employers; hurts waiting patients, health fund
- waiting-list fund: money set aside to treat those already waiting > helps waiting patients, clinics; hurts healthy people at risk, health fund
- prevention levy: a charge that pays for preventive work > helps healthy people at risk, health fund; hurts waiting patients, local employers
- clinic hours: sets how long clinics are open > helps waiting patients, healthy people at risk, local employers; hurts clinics, health fund
- community workers: staff who visit people where they live > helps healthy people at risk; hurts waiting patients, clinics, health fund
- independent review > helps waiting patients; hurts clinics, health fund
- transition fund > helps waiting patients, clinics; hurts health fund
- sunset review > helps waiting patients, health fund; hurts healthy people at risk

### Mandate or persuade
- stake: What is at stake is whether a health measure is made compulsory or left to persuasion. / At stake is how far the health office may go to protect those who cannot protect themselves.
- origin: Coverage slipped below the level that keeps outbreaks from spreading, and the first cases appeared among people too frail to be protected directly. / Households that refuse give reasons ranging from distrust to conviction, and earlier campaigns of persuasion have reached a plateau.
- hard: Compulsion raises coverage fast and confirms, for those who already distrust the office, everything they suspected. / Persuasion respects each household's choice, and meanwhile the price of that choice is paid by the vulnerable.
- ties: {b} and {a} are both represented on the local school boards / {c} receives home visits from helpers sent by {b}
- health office: wants to bring coverage back to a safe level; fears a backlash that lowers trust in everything it does
- refusing households: wants to decide for itself and its children; fears being forced, or shut out of school and work
- vulnerable residents: wants to be safe among its neighbours; fears paying with its health for the choices of others
- schools: wants to keep classrooms open and safe; fears being made to police families at the door
- local physicians: wants to keep the trust of its patients; fears being turned into an enforcer
- mandate: makes the measure compulsory > helps vulnerable residents; hurts schools
- exemption rule: sets who may be excused and on what grounds > helps schools, local physicians; hurts vulnerable residents
- outreach visits: staff who visit households to explain and offer the measure > helps vulnerable residents; hurts local physicians
- school entry rule: ties attendance at school to the measure > helps vulnerable residents; hurts schools
- compensation for harm: payments to anyone harmed by the measure > helps vulnerable residents, local physicians
- independent review > helps vulnerable residents; hurts local physicians
- transition fund > helps schools; hurts local physicians
- sunset review > helps schools; hurts vulnerable residents

### Long-term care for the very old
- stake: What is at stake is who pays for years of care at the end of a long life: the person's savings, the family, or a common fund. / At stake is how the cost of a risk that few can insure against is shared.
- origin: People live longer, more of them need help for years and not months, and the old arrangement relied on daughters who are now in paid work. / A few widely reported cases of homes sold to pay for care turned a private worry into a public question.
- hard: Nobody knows in advance who will need a decade of care and who none, so that saving for it is either too much or far too little. / Whatever the fund does not pay falls on families, and within families on whoever is nearest and least able to refuse.
- ties: {b} lives rent-free in houses that belong to {a} / {c} pays {b} a small monthly allowance for its care work
- very old residents: wants to be cared for without losing everything it saved; fears being a burden on its children
- family carers: wants to have help and some life of its own; fears years of unpaid work with no end and no relief
- taxpayers: wants to pay for a system it may one day need at a fair price; fears an open bill for other families' inheritances
- care workers: wants to be paid and staffed well enough to do the work properly; fears being the saving on which the system balances
- care fund: wants to stay able to meet what it promises; fears demand that grows faster than any contribution
- asset charge: takes part of a person's savings or home towards the cost of care > helps taxpayers, care fund; hurts very old residents, family carers
- care insurance: a common scheme into which everyone pays > helps very old residents, family carers, care workers, care fund; hurts taxpayers
- carer allowance: a payment to relatives who give care > helps very old residents, family carers; hurts taxpayers, care fund
- care worker pay: sets what care staff are paid > helps very old residents, care workers; hurts taxpayers, care fund
- cost cap: a limit on what any one person pays over a lifetime > helps very old residents, family carers; hurts taxpayers, care fund
- independent review > helps very old residents; hurts taxpayers, care fund
- transition fund > helps family carers, care workers; hurts taxpayers
- sunset review > helps taxpayers, care fund; hurts very old residents

### Peace or justice
- stake: What is at stake is whether those who gave the orders in a war answer for them, and what that does to the peace. / At stake is the price of ending a war with the people who fought it.
- origin: The fighting ended in a negotiated halt and not in a victory, and the commanders came to the table still holding their men and their arms. / Victims' associations have collected names and testimony for years and expect the new government to act on them.
- hard: Trials honour the dead and may send the commanders back to the hills; an amnesty keeps the quiet and tells the victims that their losses are the price. / What is decided here will be studied by every commander in every later war as a guide to what surrender costs.
- ties: {b} and {a} come from the same valleys and villages / {c} has ministers who used to belong to {b}
- former commanders: wants to have a guarantee against prosecution; fears laying down arms and then being tried
- victims' associations: wants to see the truth told and the guilty answer; fears a peace that is built on forgetting
- new government: wants to keep the peace and its own standing; fears a choice between renewed war and lasting bitterness
- army: wants to stay whole and respected; fears trials that reach into its own ranks
- outside guarantors: wants to see an agreement that holds; fears underwriting impunity or a collapse
- amnesty scope: sets which acts and persons are shielded from prosecution > helps new government, army; hurts outside guarantors
- truth hearings: public hearings where acts are told and recorded > helps outside guarantors; hurts army
- trials: prosecution of named persons before a court > helps outside guarantors; hurts new government, army
- reparations fund: money paid to those who suffered > helps outside guarantors; hurts new government
- vetting: screening of who may hold public or military office > helps new government, outside guarantors; hurts army
- independent review > helps outside guarantors; hurts army
- transition fund > helps army; hurts new government
- sunset review > helps new government; hurts army

### The spoiler at the table
- stake: What is at stake is whether a faction that has rejected the agreement is brought into the talks or kept out of them. / At stake is how a peace process deals with a party that gains by its failure.
- origin: Most armed groups signed, one faction held out and kept fighting, and each of its attacks was answered with a call either to include it or to crush it. / Earlier rounds collapsed when the faction joined, made demands and walked out.
- hard: Inside the talks the faction can block every clause, and outside them it can make every clause meaningless with a few attacks. / The civilians who suffer from the violence are not the ones deciding how much to concede in order to stop it.
- ties: {b} was split off from {a} during the war / {c} lives in villages where {b} collects dues and settles disputes
- signatories: wants to see the agreement it signed carried out; fears the gains of signing going to those who refused
- hold-out faction: wants to get better terms than those who signed early; fears a settlement that leaves it with nothing
- civilians: wants to see the violence stop, whoever must be talked to; fears being the pressure point for every side
- outside guarantors: wants to see a process that reaches an end; fears paying for talks that reward wrecking
- monitors: wants to report breaches and be heeded; fears watching violations that nobody will punish
- seat at the talks: decides whether the faction takes part in the negotiations > helps hold-out faction, civilians; hurts signatories
- ceasefire zone: an area in which all sides agree to stop fighting > helps signatories, civilians, outside guarantors, monitors; hurts hold-out faction
- disarmament schedule: sets the stages in which arms are handed in > helps civilians, outside guarantors, monitors; hurts signatories, hold-out faction
- aid access: sets whether and where relief may be delivered > helps signatories, civilians, monitors; hurts hold-out faction
- penalties for defectors: agreed consequences for a party that breaks the terms > helps signatories, civilians; hurts hold-out faction, outside guarantors
- independent review > helps civilians; hurts hold-out faction, monitors
- transition fund > helps signatories, hold-out faction; hurts outside guarantors
- sunset review > helps hold-out faction, monitors; hurts signatories, civilians

### Sanctions that hurt the wrong people
- stake: What is at stake is how to put pressure on rulers without starving the people they rule. / At stake is the design of sanctions that are meant to change a government's conduct.
- origin: After a grave breach the sanctioning bloc ruled out force and reached for trade measures, which were tightened each time the rulers held firm. / Years on, the rulers live much as before, prices of food and medicine have multiplied, and the neighbours' trade has withered as well.
- hard: Measures that are light enough to spare civilians are light enough for the rulers to ignore, and the rulers eat first in any case. / Sanctions that cost the sender nothing are not believed, and those that cost it something are hard to keep up.
- ties: {b} keeps its foreign accounts in the banks of {a} / {c} queues for bread and fuel rations handed out by {b}
- sanctioning bloc: wants to change the rulers' conduct without going to war; fears looking either weak or cruel
- targeted rulers: wants to outlast the pressure; fears a squeeze that reaches its own circle
- civilians of the target: wants to have food, medicine and work; fears paying for decisions it had no part in
- trading neighbours: wants to keep the trade it lives from; fears being ruined as a side effect
- relief agencies: wants to reach people in need without obstruction; fears rules that block aid in the name of pressure
- trade embargo: a general bar on trade with the target > helps sanctioning bloc; hurts targeted rulers, civilians of the target, trading neighbours, relief agencies
- targeted asset freeze: blocks the holdings of named persons > helps sanctioning bloc, civilians of the target; hurts targeted rulers
- relief exemption: lets food, medicine and aid through > helps targeted rulers, civilians of the target, relief agencies; hurts sanctioning bloc
- neighbour compensation: payments to third states that lose trade > helps targeted rulers, trading neighbours; hurts sanctioning bloc
- review clause: sets when and how the measures are looked at again > helps targeted rulers, civilians of the target, trading neighbours; hurts sanctioning bloc
- independent review > helps civilians of the target, relief agencies; hurts sanctioning bloc
- transition fund > helps civilians of the target, trading neighbours; hurts sanctioning bloc
- sunset review > helps targeted rulers, trading neighbours; hurts sanctioning bloc

### The protector and the free riders
- stake: What is at stake is how the cost of a common defence is shared between the member that provides most of it and the members that shelter under it. / At stake is the bargain inside a pact in which one member protects and the others pay less than their share.
- origin: The pact was formed when the members were weak and the protector was rich, and their contributions never caught up as they prospered. / The protector's taxpayers have noticed, and a withdrawal clause that was long thought to be a formality is being quoted in earnest.
- hard: The protector can only obtain more by threatening to go, and going would destroy the security it built for itself as well. / Members far from the frontier feel safe and pay little, and those on the frontier would pay anything and are the poorest.
- ties: {b} houses the garrisons and headquarters of {a} / {c} is supplied by road and rail across {b}
- protector: wants to see the others carry their share; fears paying indefinitely for allies who could pay
- sheltered members: wants to keep its protection at the present price; fears being left alone if it calls the bluff
- exposed frontier: wants to have a guarantee nobody doubts; fears a quarrel over money that invites a test
- protector's taxpayers: wants to see its money spent at home; fears a commitment abroad without limit
- pact council: wants to hold the pact together; fears a formula on which nobody delivers
- contribution target: sets what each member is expected to spend on defence > helps protector, exposed frontier, protector's taxpayers; hurts sheltered members
- basing fees: payments by hosts for the forces stationed with them > helps protector, protector's taxpayers; hurts sheltered members, exposed frontier
- withdrawal clause: sets the terms on which a member may leave the pact > helps protector, protector's taxpayers; hurts sheltered members, exposed frontier, pact council
- joint command: places the forces under one shared command > helps sheltered members, exposed frontier, pact council; hurts protector
- burden formula: a rule that divides common costs among the members > helps protector, protector's taxpayers, pact council; hurts sheltered members
- independent review > helps exposed frontier; hurts sheltered members, pact council
- transition fund > helps sheltered members, exposed frontier; hurts protector
- sunset review > helps protector, protector's taxpayers; hurts sheltered members, exposed frontier

### Power sharing that freezes the conflict
- stake: What is at stake is how offices and vetoes are divided among communities that fought each other, and for how long. / At stake is the constitution of a divided polity after a war.
- origin: The fighting stopped when each community was promised a fixed share of power, and the men who led the war became the men who hold the shares. / A generation has grown up under the arrangement, and parties that appeal across the lines find that the rules leave no room for them.
- hard: Guaranteed shares are what persuaded each side to stop, and they reward every politician who keeps the communities apart. / Loosening the guarantees could let ordinary politics begin, or could convince one community that it is about to be outvoted for good.
- ties: {b} and {a} run the main port and the markets together / {c} stands on joint election lists with {b} in several towns
- first community: wants to keep the guarantees that ended the war; fears being outvoted once they go
- second community: wants to keep the guarantees that ended the war; fears being outvoted once they go
- third community: wants to have a real share and not a token one; fears being squeezed between the two larger ones
- cross-community parties: wants to have room for politics that is not about origin; fears rules that count people only by community
- guarantors: wants to see the peace hold without standing guard for ever; fears a reform that reopens the war
- reserved seats: seats set aside for each community > helps third community; hurts cross-community parties
- mutual veto: lets each community block decisions that touch it > helps guarantors; hurts third community, cross-community parties
- rotation of offices: passes the top posts between communities in turn > helps third community; hurts cross-community parties
- sunset clause: a date on which the guaranteed shares lapse unless renewed > helps third community, cross-community parties; hurts guarantors
- cross-community threshold: requires support from more than one community for a decision > helps third community, cross-community parties
- independent review > helps guarantors; hurts cross-community parties
- transition fund > helps third community; hurts guarantors
- sunset review > helps cross-community parties; hurts guarantors

### Intervene or respect the border
- stake: What is at stake is whether outside states may use force inside a border to stop the killing of civilians. / At stake is the rule against intervention, weighed against the people it leaves unprotected.
- origin: Reports of mass killing mounted, the accused government called them a domestic matter, and the common council was blocked. / A coalition of willing states says that it will act with or without authority, and the neighbours are already receiving those who flee.
- hard: To stand aside is to watch, and to go in without authority teaches every strong state that borders bind only the weak. / Those who intervene take on responsibility for what follows, and what follows is seldom what was planned.
- ties: {b} and {a} are bound by old treaties on trade and transit / {c} receives its food convoys through checkpoints run by {b}
- intervening coalition: wants to stop the killing while it can; fears a long entanglement and the charge of conquest
- accused government: wants to be left to deal with its own territory; fears losing power under the name of protection
- endangered population: wants to be protected by anyone who will come; fears being abandoned at the first setback
- neighbouring states: wants to see the crisis contained; fears war and refugees spilling over
- common council: wants to keep the use of force under shared rules; fears being bypassed and made irrelevant
- authorisation rule: sets whose approval is needed before force is used > helps neighbouring states, common council; hurts endangered population
- safe zone: a protected area for civilians > helps endangered population; hurts neighbouring states
- arms embargo: a bar on supplying weapons > helps common council; hurts endangered population
- relief corridor: an agreed route for aid and for people leaving > helps endangered population, common council; hurts neighbouring states
- exit timetable: sets when the outside forces withdraw > helps neighbouring states, common council; hurts endangered population
- independent review > helps endangered population; hurts common council
- transition fund > helps endangered population; hurts neighbouring states
- sunset review > helps neighbouring states; hurts endangered population

### Partition
- stake: What is at stake is whether two communities that cannot live under one government are separated by a border, and where it runs. / At stake is the drawing of a line through places where the two communities live side by side.
- origin: Years of violence persuaded many on both sides that sharing a state is impossible, and the talk turned to maps. / The communities are not neatly divided, and in the mixed districts and in the main city every street would have to be assigned.
- hard: Any line leaves some people of each community on the far side, as a minority in a state founded for the others. / Separation may stop the fighting between the two and start the flight of those whom the line strands.
- ties: {b} and {a} take their water from the same reservoirs / {c} is home to a large number of families from {b}
- first community: wants to have a territory in which it is secure; fears a line that leaves its people outside
- second community: wants to have a territory in which it is secure; fears a line that leaves its people outside
- mixed districts: wants to stay whole and live as before; fears being cut in two or handed over
- outside guarantors: wants to see a settlement that ends the violence; fears presiding over an expulsion
- boundary commission: wants to draw a line that can be explained; fears that every line it draws starts a new grievance
- boundary line: decides where the border runs > helps boundary commission; hurts mixed districts, outside guarantors
- minority guarantees: protections for those who end on the side they did not choose > helps mixed districts; hurts outside guarantors
- right of return: lets people who fled go back to their homes > helps mixed districts; hurts boundary commission
- shared city: places the main city under joint administration > helps mixed districts, outside guarantors; hurts boundary commission
- transition force: outside forces that keep order during the change > helps mixed districts, boundary commission; hurts outside guarantors
- independent review > helps mixed districts; hurts boundary commission
- transition fund > helps mixed districts; hurts outside guarantors
- sunset review > helps outside guarantors; hurts mixed districts

### Patronage that works
- stake: What is at stake is whether help that reaches the poor through personal favours is replaced by help under rules. / At stake is the dismantling of a system of patrons that is unfair and that functions.
- origin: Public offices were weak for generations, and ward patrons filled the gap, trading jobs and help for votes. / Reformers won office on a promise to end the favours, and discovered that the favours are the only welfare system many households know.
- hard: The patron's help is partial and humiliating, and it arrives the same day; the rule-based office is fair and has a queue. / Cutting off the favours before the offices work leaves the poorest with nothing, and waiting until the offices work leaves the patrons in charge of making them fail.
- ties: {b} gets its coal, school places and permits through {a} / {c} holds its legal advice evenings in the neighbourhoods of {b}
- ward patrons: wants to keep the role that gives it standing; fears being replaced by a form and a clerk
- poor households: wants to get help when it needs it; fears losing the patron and gaining only a waiting list
- reformers: wants to see public help given by rule and not by favour; fears reforms that hurt the very people they are for
- public clerks: wants to be hired and promoted on its work; fears being caught between old masters and new rules
- treasury: wants to know where the money goes; fears paying twice, for the old system and for the new
- merit hiring: fills public posts by examination and record > helps reformers, public clerks, treasury; hurts ward patrons, poor households
- direct transfers: pays help straight to households > helps poor households, reformers; hurts ward patrons, treasury
- audit: checks how public money was spent > helps reformers, treasury; hurts ward patrons, public clerks
- ward budgets: money that each ward decides how to spend > helps ward patrons, poor households; hurts reformers, treasury
- ombudsman: an office that hears complaints against officials > helps poor households, reformers; hurts ward patrons, public clerks
- independent review > helps reformers; hurts ward patrons, public clerks
- transition fund > helps poor households, public clerks; hurts treasury
- sunset review > helps ward patrons, treasury; hurts reformers

### The megaproject
- stake: What is at stake is whether a very large public work goes ahead, and how the public is protected if it costs more and delivers less than promised. / At stake is a commitment of public money on a scale that cannot easily be reversed.
- origin: The sponsoring ministry has promoted the project for years, the builders' forecast shows a handsome return, and the last comparable project ran to twice its budget. / Preliminary works have begun, and residents on the route have received their notices.
- hard: The people who know most about the costs are the people who gain if it is approved. / Once it is half built, the money spent becomes the argument for spending the rest, whatever the latest forecast says.
- ties: {b} takes its cost estimates and engineers from {a} / {c} pays for the whole budget of {b}
- builders: wants to win and keep the contract; fears a cap or a clause that leaves it carrying the overrun
- sponsoring ministry: wants to see its project built; fears a review that kills it after years of work
- taxpayers: wants to get value for a very large sum; fears a bill that doubles after it is too late to stop
- displaced residents: wants to keep its homes or be properly resettled; fears being moved for a project that is later abandoned
- audit office: wants to have honest numbers before the decision; fears being consulted only once the money is gone
- go-ahead: decides whether the project proceeds > helps builders, sponsoring ministry; hurts taxpayers, displaced residents
- staged funding: releases money in steps as milestones are met > helps taxpayers, audit office; hurts builders, sponsoring ministry
- independent forecast: an estimate of costs and benefits by an outside body > helps taxpayers, displaced residents, audit office; hurts builders, sponsoring ministry
- cost cap: a limit on what the public will pay > helps taxpayers; hurts builders, sponsoring ministry
- cancellation clause: sets when and on what terms the project may be stopped > helps taxpayers, displaced residents; hurts builders, sponsoring ministry
- independent review > helps taxpayers, displaced residents; hurts builders
- transition fund > helps builders, displaced residents; hurts taxpayers
- sunset review > helps taxpayers, audit office; hurts builders, sponsoring ministry

### Selling the water company
- stake: What is at stake is whether a public water company is sold, and on what terms the buyer may run it. / At stake is the ownership of a service that has no competitor and that every household must use.
- origin: Under public ownership the pipes were starved of investment for decades, because raising charges lost votes. / A buyer has offered a large sum and a programme of works, in return for a long concession.
- hard: The public owner neglected the network, and a private owner has every reason to take out cash and leave the repairs to its successor. / A concession long enough to justify the investment is too long for anyone to foresee what should be in it.
- ties: {b} is already supplied with gas and power by {a} / {c} reads the meters and mends the pipes of {b}
- buyer: wants to earn a secure return over the concession; fears terms that are rewritten after it has paid
- households: wants to have clean water at a price it can pay; fears bills that rise while the pipes still leak
- workers: wants to keep its jobs and conditions; fears being the first saving the new owner makes
- treasury: wants to have the sale price and be rid of the investment bill; fears having to buy the company back in worse condition
- regulator: wants to hold the owner to its promises; fears facing a firm that knows far more than it does
- sale: decides how much of the company is sold > helps buyer, treasury; hurts households, workers
- price formula: sets how the charges to households are fixed > helps households, regulator; hurts buyer, workers
- investment duty: obliges the owner to carry out stated works > helps households, workers, regulator; hurts buyer
- concession length: sets how many years the concession runs > helps buyer, treasury; hurts households, regulator
- buy-back clause: sets the terms on which the public may take the company back > helps households, workers; hurts buyer, treasury
- independent review > helps households; hurts buyer, regulator
- transition fund > helps workers; hurts treasury
- sunset review > helps households, regulator; hurts buyer, treasury

### The informal economy
- stake: What is at stake is how the authorities treat people who earn their living outside the rules on licences and taxes. / At stake is the place of unlicensed trade in a city where many depend on it.
- origin: Formal jobs never grew as fast as the city, and the streets filled with traders who pay no fee and keep no books. / Licensed shops that pay rent and tax complain of being undercut from the pavement in front of their own doors.
- hard: Enforcing the rules takes the living of people who have no other, and ignoring them punishes everyone who obeys. / A lighter set of rules for the small invites every business to look small.
- ties: {b} sells its surplus stock in bulk to {a} / {c} is paid out of the licence fees of {b}
- street traders: wants to earn its living without being chased; fears losing its goods and its pitch in a sweep
- licensed shops: wants to compete with rivals who bear the same costs; fears being the only one that pays
- inspectors: wants to have rules that it is able to enforce; fears being ordered to do the impossible or the cruel
- treasury: wants to bring more trade into the tax net; fears spending more on collection than it gathers
- customers: wants to have cheap goods close at hand; fears losing them, or buying what nobody has checked
- licence fee: sets what a trader pays for permission to trade > helps licensed shops, treasury; hurts street traders, customers
- enforcement sweeps: operations that clear unlicensed trading > helps licensed shops, inspectors; hurts street traders, customers
- amnesty: lets those who register escape penalties for the past > helps street traders, treasury; hurts licensed shops, inspectors
- market sites: designated places where trading is allowed > helps street traders, inspectors, customers; hurts licensed shops
- simplified tax: a single low charge in place of the ordinary taxes > helps street traders, treasury; hurts licensed shops, inspectors
- independent review > helps street traders, customers; hurts inspectors
- transition fund > helps street traders, licensed shops; hurts treasury
- sunset review > helps street traders; hurts licensed shops

### The clean-up used as a weapon
- stake: What is at stake is whether a drive against corruption can be run so that it is not, and does not look like, a purge of opponents. / At stake is who chooses the cases when far more are guilty than can be tried.
- origin: Corruption was general under several governments, the present one came in promising to clean it up, and the first arrests were of its rivals. / Evidence against the governing faction's own people exists as well, and has been leaked to the press.
- hard: With limited prosecutors there must be a selection, and whoever selects decides who survives in politics. / A drive that spares friends is a weapon, and a drive that is stopped for fear of bias leaves the theft unpunished.
- ties: {b} and {a} were one party until a few years ago / {c} gets its budget through a committee on which {b} sits
- governing faction: wants to be seen cleaning up; fears the drive turning on its own people
- opposition faction: wants to see the same law applied to all; fears being removed by indictment and not by votes
- prosecutors: wants to follow the evidence wherever it leads; fears instructions about where it should lead
- courts: wants to try each case on its merits; fears being used to launder a political decision
- press: wants to publish what it finds; fears being fed one side's files
- special prosecutor: an office set apart from the government to bring the cases > helps courts, press; hurts prosecutors
- asset declarations: requires office holders to state what they own > helps prosecutors, press
- immunity rule: sets which office holders are shielded from prosecution while they serve > hurts prosecutors, press
- case selection panel: a body that decides which cases are taken first > helps courts; hurts prosecutors
- reward for informants: payments to those who bring evidence > helps prosecutors, press; hurts courts
- independent review > helps press; hurts prosecutors
- transition fund > helps prosecutors; hurts press
- sunset review > helps courts; hurts prosecutors

### The armed group that runs the district
- stake: What is at stake is how the city deals with an armed group that governs a district the authorities do not control. / At stake is who rules a neighbourhood: the city, or the group that collects its dues.
- origin: The authorities neglected the district for years, and the group moved in, settled disputes, taxed the traders and killed its rivals. / A surge in killings made the district a national story, and the city has to choose between talking and going in.
- hard: A truce lowers the death toll at once and tells the group, and every imitator, that arms earn a seat at the table. / A police operation asserts the law and is paid for by residents caught between two forces, neither of which they trust.
- ties: {b} and {a} recruit from the same few streets / {c} calls on {b} to settle thefts and quarrels
- district's armed group: wants to keep its hold and gain some recognition; fears being broken once it lowers its guard
- police: wants to have the authority and the means to enforce the law; fears being sent in and then disowned
- residents: wants to live without fear of either side; fears being punished by one for dealing with the other
- traders paying dues: wants to stop paying for protection from its protector; fears what happens to it during the change
- city government: wants to govern the whole city; fears either conceding ground or owning a bloodbath
- truce: an agreed halt to violence between the group and the authorities > helps residents, traders paying dues; hurts city government
- policing surge: a large and sustained police presence in the district > helps traders paying dues, city government; hurts residents
- service delivery: brings public services into the district > helps residents; hurts city government
- amnesty for members: lets members who leave the group avoid prosecution > helps city government; hurts residents
- community council: a body of residents with a say over the district > helps residents, traders paying dues
- independent review > helps residents; hurts city government
- transition fund > helps residents, traders paying dues; hurts city government
- sunset review > helps city government; hurts residents

### Falsehood and free expression
- stake: What is at stake is who decides that a published claim is false, and what may then be done about it. / At stake is the line between stopping deception and controlling speech.
- origin: A wave of invented stories did real damage, the public demanded action, and an authority was proposed to rule on what is false. / Publishers accused under the draft say that the same powers would have silenced reports later shown to be true.
- hard: Leaving falsehood alone lets the loudest liar win, and appointing a judge of truth creates an office every future government will want to hold. / Much of what matters is neither plainly true nor plainly false at the time it is said.
- ties: {b} and {a} hire their staff from the same newsrooms / {c} carries the notices and articles of {b} for a fee
- fact-checking authority: wants to have power to act on clear falsehood; fears being accused of censorship whatever it does
- accused publishers: wants to publish without asking leave; fears being silenced by an official's judgement
- platforms: wants to have rules clear enough to apply at scale; fears liability for every post it carries
- audience: wants to be able to tell what is true; fears being deceived, or being kept from hearing
- courts: wants to keep speech cases under law; fears ruling on truth in the middle of a quarrel
- removal power: lets the authority order a claim to be taken down > helps audience; hurts platforms, courts
- labelling: attaches a notice to disputed claims > helps audience; hurts platforms
- appeal right: lets a publisher contest a ruling > helps audience, courts
- transparency reports: published accounts of what was acted on and why > helps audience, courts; hurts platforms
- penalty scale: sets the fines for publishing what is ruled false > helps courts; hurts platforms
- independent review > helps audience; hurts courts
- transition fund > helps platforms; hurts courts
- sunset review > helps platforms; hurts audience

### Privacy against the public value of data
- stake: What is at stake is how far personal records may be pooled and used for research and services that benefit everyone. / At stake is the balance between what data can do for the public and what its misuse can do to a person.
- origin: Records that used to sit in separate offices can now be linked, and researchers have shown what the linked records could reveal about illness and need. / A breach at a service provider last year showed just as clearly what the same records reveal about individuals.
- hard: The registry is useful only if nearly everyone is in it, and each person who is in it carries a risk that cannot be taken back once the data is out. / Those who gain from the research and those exposed by a leak are not the same people.
- ties: {b} builds its studies on samples and interviews given by {a} / {c} pays {b} for advice on the design of its services
- data subjects: wants to keep control of what is known about it; fears exposure that cannot be undone
- researchers: wants to have complete data to learn from; fears rules that leave gaps where the answers are
- service providers: wants to use what it holds to improve its service; fears liability for every leak
- data office: wants to set rules that people can trust; fears a breach that discredits the whole scheme
- insurers: wants to price risk on better information; fears being barred from knowing what others know
- consent rule: sets when a person's agreement is needed before their records are used > helps data subjects, data office; hurts researchers, service providers, insurers
- pooled registry: brings records from many sources into one store > helps researchers, service providers, insurers; hurts data subjects
- anonymisation standard: sets how thoroughly identities must be removed > helps data subjects; hurts researchers, service providers, insurers
- access licence: sets who may use the data and for what > helps researchers, service providers, insurers; hurts data subjects, data office
- breach penalty: sets the fine for letting data out > helps data subjects, data office; hurts service providers, insurers
- independent review > helps data subjects; hurts service providers, data office
- transition fund > helps researchers, service providers; hurts insurers
- sunset review > helps data subjects; hurts researchers

### Disclose the flaw or keep it; pay the ransom or refuse
- stake: What is at stake is the rule for institutions whose systems are held to ransom: pay and recover, or refuse and suffer. / At stake is who bears the cost of not funding the next attack.
- origin: A hospital's systems were locked by criminals, patients were turned away, and the payment demanded was smaller than the cost of a week's closure. / Insurers have been reimbursing such payments quietly, and the attacks have multiplied.
- hard: For the victim on the day, paying is the cheapest and quickest way back to treating patients. / Every payment finances and advertises the next attack, which will fall on someone who had no say in this one.
- ties: {b} runs its records on the same software as {a} / {c} collects yearly premiums from {b}
- attacked hospital: wants to get its systems back and treat its patients; fears being forbidden the one quick way out
- other likely targets: wants to see the criminals' trade dry up; fears being next because someone else paid
- insurers: wants to settle claims at the lowest cost; fears a ban that makes its cover worthless
- security office: wants to break the business model of the attackers; fears victims that hide attacks to avoid the rules
- software makers: wants to fix flaws on its own schedule; fears duties and blame for every weakness that is found
- payment ban: forbids paying those who hold systems to ransom > helps other likely targets, security office; hurts attacked hospital, insurers
- disclosure duty: requires known weaknesses to be made known > helps other likely targets, security office; hurts attacked hospital, software makers
- shared defence fund: common money for protection and recovery > helps attacked hospital, other likely targets; hurts insurers, software makers
- insurance rule: sets what insurers may and may not cover > helps other likely targets, security office; hurts attacked hospital, insurers
- reporting deadline: sets how soon an attack must be reported > helps other likely targets, insurers; hurts attacked hospital
- independent review > helps other likely targets; hurts security office, software makers
- transition fund > helps attacked hospital, software makers; hurts insurers
- sunset review > helps attacked hospital; hurts other likely targets, security office

### Machine decisions in public administration
- stake: What is at stake is how far decisions on people's claims are handed to automated systems. / At stake is the trade between fast and uniform decisions and a person's chance to be heard.
- origin: The agency had a backlog of years, an automated system cleared it within months, and complaints about unexplained refusals began to arrive. / A review found that the errors were few overall and concentrated in one group of applicants.
- hard: The system treats like cases alike and never tires, and it cannot say why it refused in terms a person could contest. / Putting a human back into every case restores the hearing, and with it the delay that the system was bought to end.
- ties: {b} is funded according to the number of cases {a} brings / {c} depends on {b} for its monthly payments
- applicants: wants to have a quick decision it can understand; fears a refusal that nobody can explain
- agency: wants to clear its caseload at a cost it can meet; fears being sent back to the backlog
- group bearing most errors: wants to be judged as fairly as anyone else; fears a pattern that nobody is responsible for
- caseworkers: wants to use its judgement where it matters; fears becoming the signature under a machine's decision
- audit office: wants to see how decisions are reached; fears being unable to check a system that it cannot read
- automated decisions: sets how much of the caseload is decided by the system > helps applicants, agency; hurts group bearing most errors, caseworkers
- human review: has a person examine the system's decisions > helps group bearing most errors, caseworkers; hurts applicants, agency
- explanation duty: requires reasons to be given for each decision > helps applicants, group bearing most errors, audit office; hurts agency
- error compensation: payments to those who were wrongly refused > helps applicants, group bearing most errors; hurts agency
- audit of outcomes: regular checks on who is refused and why > helps group bearing most errors, audit office; hurts agency, caseworkers
- independent review > helps applicants, group bearing most errors; hurts agency, audit office
- transition fund > helps caseworkers; hurts agency
- sunset review > helps agency, group bearing most errors; hurts applicants

### Credential inflation
- stake: What is at stake is how to stop a race for certificates that costs more every year and tells employers less. / At stake is the value of a credential that everyone now needs because everyone else has one.
- origin: As more school leavers went on to college, employers began to ask for a degree for jobs that never needed one. / Families borrow to keep up, colleges expand to meet demand, and those without the paper are shut out of work they could do.
- hard: Each family is right to seek the credential, since not having one is worse the more others have it. / Any limit on places falls first on those whose families were the last to get in.
- ties: {b} finds nearly all its recruits among the children of {a} / {c} has its courses sponsored and examined by {b}
- families: wants to give its children every advantage on offer; fears being the one that stepped out of the race
- employers: wants to have a cheap signal of who can do the job; fears having to test every applicant itself
- colleges: wants to keep its students and its income; fears a cap that shrinks it
- school leavers without credentials: wants to be considered for work it can do; fears a door that asks for paper and not ability
- education board: wants to see learning that is worth its cost; fears a system that sells positions and not skills
- fee cap: a ceiling on what colleges may charge > helps families; hurts colleges, school leavers without credentials
- hiring test: lets employers select by a test of skill > helps employers, school leavers without credentials; hurts families, colleges
- apprenticeship places: funded training posts with employers > helps families, employers, school leavers without credentials; hurts colleges, education board
- places limit: a ceiling on the number of college places > helps employers, school leavers without credentials, education board; hurts families, colleges
- credential levy: a charge on employers who require a degree > helps families, school leavers without credentials, education board; hurts employers, colleges
- independent review > helps families; hurts colleges, education board
- transition fund > helps families, colleges; hurts education board
- sunset review > helps employers, school leavers without credentials; hurts colleges

### The emptying cradle
- stake: What is at stake is whether and how the public purse supports people in having the children they say they want. / At stake is the response to a birth rate that has fallen below what keeps the population steady.
- origin: Births have fallen for a generation as housing, childcare and career costs rose, and the age pyramid has turned on its head. / The pension fund's projections brought the matter from family life into the budget.
- hard: Support for parents costs a great deal now, works slowly if it works at all, and is partly paid to those who would have had children anyway. / The other answers, more migration, longer working lives or a smaller population, each have opponents of their own.
- ties: {b} and {a} pay into one common pension fund / {c} fills its shifts with people from {b}
- prospective parents: wants to afford the family it would like; fears choosing between children and a secure living
- childless taxpayers: wants to pay only its fair share; fears being taxed for other people's choices
- employers: wants to keep its staff and find new workers; fears long absences and a shrinking pool of labour
- pension fund: wants to have enough contributors in thirty years; fears promises with nobody left to pay for them
- treasury: wants to get a result for the money spent; fears large payments that change little
- child allowance: a payment for each child > helps pension fund; hurts treasury
- childcare places: funded places for the care of young children > helps employers, pension fund; hurts treasury
- parental leave: paid time off work for new parents > helps pension fund; hurts employers, treasury
- later retirement: raises the age at which a pension begins > helps employers, pension fund, treasury
- housing priority: moves families up the list for housing > helps employers; hurts treasury
- independent review > helps treasury; hurts pension fund
- transition fund > helps employers; hurts treasury
- sunset review > helps pension fund; hurts employers

### The shrinking town
- stake: What is at stake is what services a town keeps as its people leave, and who pays for them. / At stake is the future of a place that is losing its population.
- origin: The employers went first and the young followed, and the school, the clinic and the bus now serve a third of the people they were built for. / The cost of each service per head has tripled, and the regional centre an hour away has room to spare.
- hard: Those who remain are older and poorer, and they have the same claim to a doctor and a school as anyone else. / Saying openly that the town will be wound down is honest and speeds the decline; pretending otherwise spends money on a future that will not come.
- ties: {b} fills its hospital and shops with visitors from {a} / {c} has its head offices and main depots in {b}
- remaining residents: wants to keep its school, clinic and bus; fears being told that its home has no future
- regional centre: wants to have services concentrated where they can be run well; fears being blamed for draining its hinterland
- service providers: wants to work at a scale that makes sense; fears running empty buildings at full cost
- treasury: wants to spend where the people are; fears paying for full services in emptying places
- young leavers: wants to have a reason to come back, or leave to go; fears being tied to a place by guilt
- service subsidy: public money to keep services open > helps remaining residents, service providers; hurts regional centre, treasury
- consolidation of services: merges services into fewer and larger sites > helps regional centre, service providers, treasury; hurts remaining residents
- relocation grants: money for households that move > helps regional centre, young leavers; hurts remaining residents, treasury
- planned closure: a timetable for winding down services in the town > helps regional centre, treasury; hurts remaining residents, service providers
- transport link: connects the town to the regional centre > helps remaining residents, regional centre, young leavers; hurts service providers, treasury
- independent review > helps remaining residents, young leavers; hurts regional centre
- transition fund > helps remaining residents, service providers; hurts treasury
- sunset review > helps regional centre, treasury; hurts remaining residents

### The city that outgrew itself
- stake: What is at stake is what the city does about large settlements built without title on land that has no services. / At stake is the standing of people who house themselves where no plan allowed.
- origin: People came for work faster than housing was built, settled on empty land at the edge, and built with what they had. / A generation later those settlements hold a large share of the city's people and none of its pipes.
- hard: Bringing water and title to the settlements rewards those who occupied the land and invites more to do so. / Clearing them destroys the only homes that people have and moves them to the next empty plot.
- ties: {b} depends on {a} for its builders, cooks and cleaners / {c} raises most of its revenue from property rates on {b}
- settlers on unserviced land: wants to have water, power and a right to stay; fears a bulldozer at dawn
- titled owners: wants to see its property rights upheld; fears occupation being turned into ownership
- council: wants to have a city it can plan and serve; fears encouraging the next wave of settlement
- utility providers: wants to have customers it can bill and reach; fears laying pipes to plots that may be cleared
- later arrivals: wants to find somewhere lawful to live; fears a cut-off that leaves it no option at all
- land titling: grants legal title to those who occupy > helps settlers on unserviced land, utility providers; hurts titled owners, council, later arrivals
- service extension: brings water, drains and power to the settlements > helps settlers on unserviced land, utility providers; hurts titled owners, council
- clearance: removes settlements from the land > helps titled owners, council; hurts settlers on unserviced land, later arrivals
- site-and-service plots: laid-out plots with basic services where people build for themselves > helps settlers on unserviced land, utility providers, later arrivals; hurts council
- cut-off date: a date after which new occupation gains no rights > helps settlers on unserviced land, council; hurts titled owners, later arrivals
- independent review > helps settlers on unserviced land, later arrivals; hurts council
- transition fund > helps settlers on unserviced land, utility providers; hurts titled owners
- sunset review > helps titled owners, later arrivals; hurts settlers on unserviced land

### Youth bulge without jobs
- stake: What is at stake is how to find work for a very large generation of young people that the economy is not absorbing. / At stake is who gets the few jobs there are, and who pays to create more.
- origin: A generation ago child mortality fell, the children grew up, and they now leave school in numbers the labour market has never seen. / Educated and idle young people fill the squares, and the last government fell after a season of protest.
- hard: Putting them on the public payroll calms the streets this year and leaves less for the investment that would create real work. / Private employers hire only when they expect to sell, and that expectation depends on a stability the jobless young are in a position to disturb.
- ties: {b} takes on labourers from {a} by the day / {c} inspects the workshops and issues the permits of {b}
- jobless youth: wants to have work that leads somewhere; fears spending its best years waiting
- private employers: wants to hire when hiring pays; fears taxes and rules that make it not pay
- public workers: wants to keep its pay and conditions; fears being diluted by mass hiring
- treasury: wants to buy stability at a price it can sustain; fears a payroll that it can never shrink again
- rural households: wants to have a share of the public effort; fears everything going to the cities where the protests are
- public hiring: creates posts on the public payroll > helps jobless youth; hurts private employers, public workers, treasury
- wage subsidy: pays employers part of a new worker's wage > helps jobless youth, private employers; hurts public workers, treasury
- training places: funded places to learn a trade > helps jobless youth, private employers, rural households; hurts public workers, treasury
- enterprise grants: money for young people who start a business > helps jobless youth, rural households; hurts private employers, treasury
- emigration agreement: arranges lawful work for young people abroad > helps jobless youth, treasury, rural households; hurts private employers
- independent review > helps jobless youth; hurts public workers
- transition fund > helps jobless youth, public workers; hurts treasury
- sunset review > helps private employers, treasury; hurts jobless youth

### The popular leader and the term limit
- stake: What is at stake is whether a leader who is popular may stay beyond the limit that the constitution sets. / At stake is a rule that binds majorities, tested by a majority that wants it gone.
- origin: The leader won two terms by wide margins, is credited with real gains, and supporters have gathered signatures to lift the limit. / The limit was written after an earlier ruler stayed for decades, and those who remember that are fewer every year.
- hard: Refusing the voters the leader they want looks like rule by a dead generation's fears. / The limit exists for the case in which the leader is popular; an unpopular one needs no limit.
- ties: {b} and {a} govern several towns in joint councils / {c} has judges who were nominated by {b}
- leader's supporters: wants to keep the leader it chose; fears being overruled by a text
- opposition: wants to have a real chance of taking office in its turn; fears a contest that it can never win
- courts: wants to uphold the constitution as written; fears defying a majority and losing
- assembly: wants to keep its own role in deciding; fears becoming the leader's rubber stamp
- trustee for later majorities: wants to keep power changing hands; fears one exception that ends the rule
- term limit: sets how many terms a leader may serve > helps assembly, trustee for later majorities
- referendum: puts the question to a direct vote > hurts courts, assembly, trustee for later majorities
- court review: lets the courts test the change against the constitution > helps courts, trustee for later majorities; hurts assembly
- supermajority: requires more than a bare majority for the change > helps assembly, trustee for later majorities
- cooling-off period: a time that must pass before a former leader may stand again > helps courts, trustee for later majorities
- independent review > helps courts; hurts assembly
- transition fund > helps assembly; hurts trustee for later majorities
- sunset review > helps trustee for later majorities; hurts courts

### Choosing the electoral system
- stake: What is at stake is the rule that turns votes into seats, and therefore who governs. / At stake is the electoral system itself, which every party judges by what it would do to its own numbers.
- origin: The last election gave a clear majority of seats to a party with a minority of votes, and the demand for change followed at once. / A reform commission has reported, and its proposals must pass an assembly elected under the present rule.
- hard: Every system favours someone, and the people who must approve a new one hold their seats thanks to the old. / A fair share for small parties, a local member for every district and governments able to decide cannot all be had in full together.
- ties: {b} holds seats in regional cabinets led by {a} / {c} shares its offices and printing press with {b}
- large parties: wants to keep a system that yields governments able to act; fears permanent coalition and bargaining
- small parties: wants to win seats in proportion to its votes; fears a threshold set just above its head
- regional parties: wants to keep a voice for its own territory; fears being dissolved in a national count
- voters: wants to see its vote count and know whom to hold to account; fears a system that only experts understand
- electoral board: wants to have a rule that all sides accept as fair; fears a change that looks made for its authors
- proportional seats: seats shared out by each party's share of the vote > helps small parties, voters; hurts large parties, regional parties
- district seats: seats won by the leading candidate in each district > helps large parties, regional parties; hurts small parties, voters
- threshold: the share of votes a party needs to win any seats > helps large parties, electoral board; hurts small parties, regional parties
- preferential ballot: lets voters rank the candidates > helps small parties, regional parties, voters; hurts large parties, electoral board
- citizens' assembly: a body drawn by lot to propose the rule > helps regional parties, voters; hurts large parties, electoral board
- independent review > helps small parties, voters; hurts large parties, electoral board
- transition fund > helps large parties, regional parties; hurts electoral board
- sunset review > helps small parties, voters; hurts large parties

### Money in politics
- stake: What is at stake is how election campaigns are paid for and how much anyone may give or spend. / At stake is the influence of money on who can stand and who is heard.
- origin: The cost of campaigning has risen at every election, and a small number of large donors now supply most of the funds. / A scandal over favours to a donor brought reform back on to the agenda.
- hard: Limits on giving and spending protect the equal voice of citizens, and also the incumbents who are already known. / Money buys the means of being heard, and a challenger with no name needs it more than a sitting member does.
- ties: {b} is made up largely of former aides of {a} / {c} has business partners among the candidates of {b}
- incumbents: wants to keep the advantages that office brings; fears a well-funded challenge
- challengers: wants to raise enough to become known; fears caps that freeze the field as it stands
- large donors: wants to support whom it likes with its own money; fears being named and limited
- small donors: wants to see its modest gift count; fears being drowned out by a few large cheques
- electoral board: wants to have rules it can enforce in the middle of a campaign; fears limits that only move the money out of sight
- donation cap: a limit on what one donor may give > helps incumbents, small donors; hurts challengers, large donors
- spending cap: a limit on what a campaign may spend > helps incumbents, electoral board; hurts challengers, large donors
- public funding: public money for campaigns > helps challengers, small donors; hurts incumbents, large donors, electoral board
- disclosure: requires donors and amounts to be published > helps challengers, electoral board; hurts incumbents, large donors
- matching funds: public money added to small donations > helps challengers, small donors; hurts large donors, electoral board
- independent review > helps challengers; hurts incumbents, electoral board
- transition fund > helps incumbents, large donors; hurts electoral board
- sunset review > helps challengers, large donors; hurts incumbents

### Entrenchment or easy amendment
- stake: What is at stake is how hard it should be to change the constitution. / At stake is the balance between protecting basic guarantees and letting each generation govern itself.
- origin: A proposed amendment that is popular with the present majority touches guarantees written to protect minorities. / The existing rule on amendment is itself disputed, and the proposal on the table includes changing that rule.
- hard: A constitution that is easy to amend protects nobody whom the majority dislikes, and one that is hard to amend preserves the errors of its authors along with their wisdom. / Nobody can entrench only the good parts, since which parts are good is the very thing in dispute.
- ties: {b} has its schools funded through budgets passed by {a} / {c} hears more cases from {b} than from anyone else
- present majority: wants to make the changes it was elected to make; fears being ruled by a text that it cannot alter
- protected minorities: wants to keep guarantees that do not depend on a vote; fears protections that last only as long as its popularity
- courts: wants to have a stable text to apply; fears being asked to decide which changes are allowed
- trustee for future majorities: wants to leave later voters free to choose; fears either a locked text or one stripped bare
- regions: wants to keep its consent necessary; fears changes made over its head
- amendment threshold: sets the share of votes needed to change the text > helps protected minorities, courts, regions; hurts present majority, trustee for future majorities
- eternity clause: places certain provisions beyond amendment > helps protected minorities, courts; hurts present majority, trustee for future majorities
- sunset clause: a date on which provisions lapse unless renewed > helps present majority, trustee for future majorities; hurts protected minorities, courts
- regional consent: requires regions to agree to a change > helps protected minorities, regions; hurts present majority, trustee for future majorities
- referendum: puts the question to a direct vote > helps present majority, trustee for future majorities; hurts protected minorities, courts, regions
- independent review > helps protected minorities, courts; hurts present majority
- transition fund > helps present majority, regions; hurts courts
- sunset review > helps present majority, trustee for future majorities; hurts protected minorities

### Independent experts or elected control
- stake: What is at stake is which decisions are taken by an independent board of experts and which by elected ministers. / At stake is how far a technical body is insulated from the voters.
- origin: After a period in which ministers bent decisions to the electoral calendar, a board was set up at arm's length and given a mandate. / The board has now taken a decision that is correct by its mandate and deeply unpopular, and ministers want the power back.
- hard: The board's promises are believed because it cannot be overruled, which also means that the voters cannot change what it does. / A power to override that is used whenever a decision is unpopular leaves no independence worth the name.
- ties: {b} has its members appointed for fixed terms by {a} / {c} lives under the rates and charges that {b} sets
- elected ministers: wants to answer to voters for results it controls; fears blame for decisions that it cannot change
- independent board: wants to decide on the evidence within its mandate; fears being overruled when it matters most
- voters: wants to have someone it can vote out when things go badly; fears rule by people it never chose
- regulated firms: wants to have rules that do not change with each election; fears a board captured by its rivals or by fashion
- assembly: wants to set the goals and check the results; fears a body that answers to nobody
- mandate: sets the goals that the board must pursue > helps elected ministers, voters, assembly; hurts independent board
- appointment rule: sets who chooses the board's members > helps elected ministers, regulated firms; hurts independent board, voters
- override power: lets ministers set aside a decision of the board > helps elected ministers, voters, assembly; hurts independent board, regulated firms
- reporting duty: requires the board to explain itself in public > helps voters, assembly; hurts independent board, regulated firms
- term length: sets how long board members serve > helps independent board, regulated firms; hurts elected ministers, voters
- independent review > helps voters, assembly; hurts independent board
- transition fund > helps independent board, regulated firms; hurts assembly
- sunset review > helps elected ministers, assembly; hurts independent board, regulated firms

### Banning an anti-democratic party
- stake: What is at stake is whether a party that says it would end free elections may be barred from contesting them. / At stake is how far a democracy may go in defending itself against those who would use it to abolish it.
- origin: The party grew from the fringe to a tenth of the vote, and its leaders have said plainly what they would do with a majority. / Other parties have asked the courts for a ban under a clause that was written for this case and has never been used.
- hard: Letting the party run risks the last free election, and banning it is the act of which the party accuses its opponents. / A tenth of the electorate would be told that its vote is not allowed, and it would not change its mind for being told so.
- ties: {b} and {a} compete for votes in the same districts / {c} handles the registration papers and accounts of {b}
- party facing the ban: wants to stand for election like any other; fears being abolished by its rivals through a court
- parties seeking the ban: wants to protect the system before it is too late; fears being seen to remove a competitor
- courts: wants to apply the clause as it was meant; fears deciding an election from the bench
- voters of the party: wants to see its vote counted; fears being treated as an enemy of the state
- electoral board: wants to run a contest that all accept; fears an election whose losers call it rigged
- ban: decides whether the party may contest elections > hurts voters of the party, electoral board
- funding cut-off: withdraws public money from the party > helps courts; hurts voters of the party
- oath requirement: requires candidates to swear to uphold free elections > helps courts, electoral board; hurts voters of the party
- court review: lets the courts test the measure > helps courts, voters of the party; hurts electoral board
- time limit: sets how long the measure lasts > helps voters of the party; hurts courts
- independent review > helps voters of the party; hurts electoral board
- transition fund > helps voters of the party; hurts courts
- sunset review > helps courts; hurts voters of the party

### Aid with strings
- stake: What is at stake is whether a donor can make its aid depend on reforms by the government that receives it. / At stake is the bargain between a donor that wants change and a recipient that wants the money.
- origin: Years of aid passed through a government that spent much of it on itself, and the donor attached conditions to the next round. / The conditions were missed, the aid was paid anyway when hunger threatened, and both sides remember that.
- hard: The donor cannot credibly threaten to let people go hungry, and the recipient government knows it. / Conditions that are enforced fall on the poor and not on the rulers, and conditions that are not enforced are decoration.
- ties: {b} meets a third of its budget with money from {a} / {c} gets its food cards and clinic passes from {b}
- donor: wants to see its money reach people and change something; fears funding the very government that blocks reform
- recipient government: wants to have the money without the instructions; fears reforms that cost it its supporters
- poor households of the recipient: wants to get the help that is meant for it; fears being the hostage in someone else's bargain
- donor's taxpayers: wants to see results for what it gives; fears money that vanishes
- aid agencies: wants to keep working with those in need; fears being shut out when the two governments fall out
- conditions: sets what the recipient must do in return for the aid > helps donor, donor's taxpayers; hurts recipient government, poor households of the recipient
- tranche release: pays the aid in parts as steps are completed > helps donor, donor's taxpayers; hurts recipient government, poor households of the recipient, aid agencies
- direct delivery: sends aid to households without passing through the government > helps donor, poor households of the recipient, aid agencies; hurts recipient government
- audit: checks how the money was spent > helps donor, poor households of the recipient, donor's taxpayers; hurts recipient government, aid agencies
- exit date: a date on which the aid ends > helps donor, donor's taxpayers; hurts recipient government, poor households of the recipient, aid agencies
- independent review > helps donor, poor households of the recipient; hurts recipient government, aid agencies
- transition fund > helps recipient government, poor households of the recipient; hurts donor
- sunset review > helps donor, donor's taxpayers; hurts recipient government, poor households of the recipient

### Feed people now or build the system
- stake: What is at stake is whether outside relief is given in a way that feeds people today or in a way that leaves local supply and government standing. / At stake is the form that help takes in a place that will need to feed itself afterwards.
- origin: A failed season left households hungry, relief agencies brought food in from abroad and gave it out free, and local prices collapsed. / Farmers who had a crop could not sell it, and the government's own office found itself bypassed.
- hard: Free food from outside saves lives this month and ruins the growers who would have fed the area next year. / Working through local markets and offices is slower, and people die in the time that it takes.
- ties: {b} hires its harvest hands from {a} / {c} rents lorries and storehouses from {b}
- hungry households: wants to eat now; fears help that comes after it is needed
- local producers: wants to sell what it grows at a living price; fears free food that makes its crop worthless
- relief agencies: wants to reach the most people fast; fears being blamed either for deaths or for dependency
- recipient government: wants to be the one that provides for its people; fears being shown up as irrelevant
- donors: wants to see lives saved and not have to return each year; fears an emergency that becomes permanent
- free distribution: gives food out without charge > helps hungry households, relief agencies; hurts local producers, recipient government, donors
- local purchase: buys relief supplies from growers in the area > helps local producers, recipient government; hurts hungry households, relief agencies
- cash transfers: gives households money in place of goods > helps hungry households, local producers; hurts relief agencies
- extension service: advice and inputs for local growers > helps local producers, recipient government; hurts hungry households, donors
- handover date: sets when the local authorities take over > helps local producers, recipient government, donors; hurts hungry households, relief agencies
- independent review > helps hungry households; hurts relief agencies, recipient government
- transition fund > helps local producers, relief agencies; hurts donors
- sunset review > helps local producers, recipient government; hurts hungry households, relief agencies

### Best buys or biggest problems
- stake: What is at stake is how a fixed fund is split between programmes whose results can be measured and programmes that aim higher and may fail. / At stake is the rule for comparing certain small gains with uncertain large ones.
- origin: Evaluators showed that a few simple programmes do far more good for each unit of money than most others, and funding shifted towards them. / Those who work on harder problems replied that whatever cannot be counted within a few years is being abandoned.
- hard: Proven programmes help real people for sure, and the largest problems are precisely the ones that no trial can measure. / The discount applied to distant and uncertain benefits decides the ranking, and nobody agrees on what it should be.
- ties: {b} borrows its field staff and vehicles from {a} / {c} has several former directors of {b} on its board
- measurable programmes: wants to be funded on its record; fears losing money to promises
- long-shot programmes: wants to be given time to show what it can do; fears a test it is certain to fail
- donors: wants to do the most good with what it gives; fears either wasting money or missing what matters most
- evaluators: wants to have evidence decide; fears its methods being stretched past what they can show
- recipients: wants to have help it can rely on; fears being the subject of somebody's experiment
- evidence threshold: sets how much proof a programme needs to be funded > helps measurable programmes, donors, evaluators; hurts long-shot programmes
- portfolio share: sets the part of the fund given to each kind of programme > helps long-shot programmes, recipients; hurts measurable programmes, donors
- pilot fund: money for trying new approaches on a small scale > helps long-shot programmes, evaluators; hurts measurable programmes, recipients
- discount rule: sets how much weight later and less certain benefits get > helps long-shot programmes, recipients; hurts measurable programmes, evaluators
- review cycle: sets how often funding decisions are looked at again > helps measurable programmes, donors, evaluators; hurts long-shot programmes, recipients
- independent review > helps long-shot programmes, recipients; hurts evaluators
- transition fund > helps measurable programmes, recipients; hurts donors
- sunset review > helps long-shot programmes, evaluators; hurts measurable programmes

### Growth first or environment first for a poor polity
- stake: What is at stake is whether a poor polity gives up a path of growth to protect something the whole world values. / At stake is who pays for conservation when the party asked to conserve is the poorest one in the room.
- origin: The poor polity holds forests and deposits that it could develop as the rich ones developed theirs long ago. / The rich polities, having done so, now ask it to refrain, and have offered payments that so far have been small and late.
- hard: The request is reasonable for the planet and is put to people who did not cause the problem and have the most to gain from growth. / Payment for not developing has to continue for good, and every recipient doubts that it will.
- ties: {b} imports timber and minerals from {a} / {c} sells coffee and fruit to buyers in {b}
- poor polity: wants to raise its people's living standards as others did; fears staying poor to keep others comfortable
- rich polities: wants to see what remains protected; fears paying without being sure of what it gets
- rural households: wants to have land, work and a road; fears being fenced out in the name of nature
- industry: wants to be free to invest where the resources are; fears rules that change with each round of talks
- common fund: wants to turn pledges into steady payments; fears promises that are not paid in
- development works: roads, dams and plants that open the area to use > helps poor polity, rural households, industry; hurts rich polities
- conservation duty: an obligation to keep certain areas untouched > helps rich polities; hurts poor polity, industry
- compensation transfers: payments from richer polities for growth forgone > helps poor polity, rural households; hurts rich polities, common fund
- clean technology grant: money for cleaner ways of producing > helps poor polity, industry; hurts rich polities, common fund
- export preference: easier access to richer markets for the polity's goods > helps poor polity, rural households, industry; hurts rich polities
- independent review > helps rural households; hurts rich polities, common fund
- transition fund > helps poor polity, rural households; hurts common fund
- sunset review > helps rich polities, industry; hurts poor polity

### Land taken long ago
- stake: What is at stake is what is owed for land that was taken from its holders generations ago and has changed hands many times since. / At stake is the repair of an old dispossession at the expense of people who did not carry it out.
- origin: The taking was lawful under the law of its day, which the dispossessed had no part in making, and their descendants never accepted it. / The present holders bought in good faith, some of them generations back, and have built their lives on it.
- hard: Returning the land wrongs those who hold it innocently, and paying money treats as replaceable something its claimants regard as a home. / Doing nothing is also a decision, and it confirms the taking.
- ties: {b} and {a} bury their dead in the same old cemetery / {c} receives land tax and court fees from {b}
- descendants of the dispossessed: wants to have the land back, or a real acknowledgement; fears being paid off and told that the matter is closed
- present holders in good faith: wants to keep what it lawfully bought and built; fears losing a home for a wrong it did not do
- treasury: wants to settle the claims at a cost it can bear; fears claims without limit
- tenants: wants to keep its leases whoever owns the land; fears being forgotten between the two sides
- land court: wants to decide the claims by a rule that can be stated; fears evidence that is long lost and wounds that are not
- restitution: returns land to the claimants > helps treasury; hurts tenants, land court
- compensation: pays money in place of land > helps tenants; hurts treasury
- shared title: gives claimants and holders rights in the same land > helps treasury; hurts land court
- first refusal on sale: lets claimants buy first when land comes up for sale > helps treasury; hurts tenants
- cut-off date: a date before which takings are not reopened > helps treasury, tenants
- independent review > helps land court; hurts treasury
- transition fund > helps tenants; hurts treasury
- sunset review > helps land court; hurts treasury, tenants

### Land reform
- stake: What is at stake is whether large estates are broken up and the land given to those who work it or have none. / At stake is the distribution of land in a countryside where a few own most of it.
- origin: The estates date from an older order, and the landless households around them have grown in number and in patience lost. / Land invasions have begun in some districts, and lenders have stopped taking land as security.
- hard: Redistribution answers a real injustice and may cut output while new holders learn, lacking credit and equipment. / Once land has been taken by law, every owner of anything wonders what is next.
- ties: {b} rents grazing and garden strips from {a} / {c} shares its cottages and wells with {b}
- large estates: wants to keep its land or be paid its full value; fears seizure at a price that is set by its opponents
- landless households: wants to have land of its own to work; fears a reform that is announced and never arrives
- estate workers: wants to keep its wages or gain a holding; fears losing its job and getting no plot
- lenders: wants to see its loans against land repaid; fears security that is redistributed away
- treasury: wants to have calm in the countryside and food in the towns; fears a bill for compensation and a fall in harvests
- ceiling on holdings: a limit on how much land one owner may hold > helps landless households; hurts large estates, estate workers, lenders
- compensation rate: sets what owners are paid for land that is taken > helps large estates, lenders; hurts landless households, treasury
- credit for new holders: loans to those who receive land > helps landless households, lenders; hurts large estates, treasury
- tenancy rights: protections for those who rent the land they work > helps landless households, estate workers; hurts large estates, lenders
- phase-in: brings the reform into force by stages > helps large estates, estate workers, lenders; hurts landless households
- independent review > helps landless households; hurts lenders, treasury
- transition fund > helps large estates, estate workers; hurts treasury
- sunset review > helps large estates; hurts landless households, lenders

### Punish or rehabilitate, and how much to police
- stake: What is at stake is how policing and punishment are spread across districts, and what they are for. / At stake is the balance between enforcement and repair in the places with the most crime.
- origin: One district has both the highest rate of crime and the highest rate of arrests, and its residents complain of both. / Sentences were lengthened a decade ago, the prisons filled, and the rate of reoffending did not fall.
- hard: The people who most need protection from crime are the same people who are most often stopped, searched and jailed. / Fewer patrols may mean more victims, and more patrols may mean more young men with records and no work.
- ties: {b} and {a} are served by the same police command / {c} holds its meetings in halls lent by {b}
- heavily policed district: wants to be both safe and respected; fears being either abandoned or occupied
- lightly policed districts: wants to keep the calm it has; fears crime moving its way
- victims' groups: wants to see offenders answer for what they did; fears leniency that forgets the harmed
- police: wants to have the numbers and the backing to do its work; fears being blamed for crime and for policing alike
- courts: wants to pass sentences that fit the case; fears rules that tie its hands either way
- patrol levels: sets how many officers are on the streets and where > helps victims' groups, police; hurts courts
- sentencing rule: sets how offences are punished > helps victims' groups; hurts courts
- diversion programmes: sends some offenders to supervision or treatment in place of prison > helps courts; hurts victims' groups
- oversight board: a body that reviews police conduct > helps victims' groups; hurts police
- victim support: help and payments for those harmed by crime > helps victims' groups, courts; hurts police
- independent review > helps courts; hurts police
- transition fund > helps victims' groups; hurts courts
- sunset review > helps police; hurts victims' groups

### Prohibition, tolerance or regulated supply
- stake: What is at stake is whether a widely used and harmful substance stays banned or is sold under rules. / At stake is the legal regime for a trade that exists whatever the law says.
- origin: Decades of prohibition did not end the use, filled the courts, and built up criminal suppliers with money and guns. / Other jurisdictions moved to licensed sale, and their experience is quoted by both sides.
- hard: The ban keeps the price high and the profit criminal, and lawful sale lowers the violence and creates an industry with an interest in selling more. / Whatever is done for adult users also reaches the young and those least able to stop.
- ties: {b} earns its whole living from sales to {a} / {c} competes with {b} for the same customers
- users: wants to buy without risking a criminal record; fears either the dealer or the policeman
- unlicensed suppliers: wants to keep the trade it controls; fears being undercut by lawful sellers
- licensed suppliers: wants to sell lawfully at a profit; fears rules so tight that the street stays cheaper
- neighbourhoods: wants to be rid of the dealing and the violence; fears a shop on every corner in their place
- health office: wants to see less harm from use; fears a market that grows once it becomes respectable
- prohibition: decides how far supply and possession are forbidden > helps unlicensed suppliers; hurts users, licensed suppliers, neighbourhoods
- licensed sale: lets approved sellers supply under rules > helps users, licensed suppliers, neighbourhoods; hurts unlicensed suppliers
- purchase limit: a limit on how much one buyer may buy > helps unlicensed suppliers, neighbourhoods, health office; hurts users, licensed suppliers
- treatment funding: money for helping those who are dependent > helps users, neighbourhoods, health office; hurts unlicensed suppliers, licensed suppliers
- advertising ban: forbids promoting the product > helps unlicensed suppliers, neighbourhoods, health office; hurts licensed suppliers
- independent review > helps users; hurts licensed suppliers, health office
- transition fund > helps users, licensed suppliers; hurts neighbourhoods
- sunset review > helps unlicensed suppliers, health office; hurts users, licensed suppliers

### Who may serve the new order
- stake: What is at stake is which officials of a fallen order may keep their posts under the new one. / At stake is the staffing of a state after a change of system.
- origin: The old order ended quickly, and the people who ran its offices, courts and police came to work the next morning as before. / Those who were wronged by that order meet in the same offices the same faces that once refused them.
- hard: Dismissing the old officials removes the only people who know how the water, the courts and the payroll work. / Keeping them keeps their habits and their loyalties, and tells the people they wronged that nothing has changed.
- ties: {b} and {a} live in the same apartment blocks / {c} recruits many of its clerks and teachers from {b}
- officials of the old order: wants to keep its post and its pension; fears being punished for having had a job
- people wronged by the old order: wants to see those responsible removed; fears being served by its former persecutors
- new government: wants to have a state that functions and that it can trust; fears sabotage from inside or collapse from purging
- public needing services: wants to see offices open and working; fears chaos while the scores are settled
- review commission: wants to judge each person on what they did; fears files that are incomplete or forged
- dismissal: decides how widely officials of the old order are removed > helps new government; hurts public needing services
- case-by-case review: examines each official's record one at a time > helps public needing services, review commission; hurts new government
- disclosure in exchange for staying: lets officials keep their posts if they tell what they did > helps new government, public needing services; hurts review commission
- probation period: a time during which retained officials are watched > helps new government; hurts review commission
- pension rights: decides what happens to the pensions that were earned under the old order > helps public needing services; hurts new government
- independent review > helps review commission; hurts new government
- transition fund > helps public needing services; hurts review commission
- sunset review > helps new government; hurts public needing services

### Reparations
- stake: What is at stake is whether, and how, a public debt for an old wrong is paid to the descendants of those who suffered it. / At stake is the form and the cost of repair for an injustice whose victims and authors are dead.
- origin: The wrong was done under law over generations, its effects on wealth and standing can still be measured, and a formal claim has been filed. / Many of today's taxpayers descend from people who arrived afterwards, or who gained nothing from it.
- hard: Those asked to pay did not commit the wrong, and those who would be paid still live with what it left. / Any sum puts a price on something that claimants regard as beyond price, and no sum at all says that it was worth nothing.
- ties: {b} and {a} have surnames and ancestors in common / {c} collects taxes on the property and wages of {b}
- descendants of the wronged: wants to see the debt acknowledged and paid; fears an apology that costs nothing and changes nothing
- descendants of the beneficiaries: wants to be judged by its own conduct; fears being held guilty by birth
- treasury: wants to settle the matter at a cost it can plan for; fears a claim without an end
- recent arrivals: wants to be treated as the newcomer it is; fears paying for a history that is not its own
- claims commission: wants to decide who is owed what by a rule; fears drawing lines through families
- lump-sum payments: one-off payments to those entitled > hurts treasury, recent arrivals
- targeted programmes: public services aimed at the affected group > helps claims commission; hurts treasury
- formal apology: an official statement that acknowledges the wrong > helps treasury, recent arrivals
- trust fund: money held and spent over time for the group's benefit > helps claims commission; hurts treasury, recent arrivals
- eligibility rule: sets who counts as entitled > helps treasury, recent arrivals; hurts claims commission
- independent review > helps claims commission; hurts recent arrivals
- transition fund > helps recent arrivals; hurts treasury
- sunset review > helps treasury; hurts recent arrivals

### Spare levers
- independent review: an outside body that examines how the arrangement is working
- transition fund: money that eases the change for those it hits
- sunset review: a date on which the arrangement must be looked at again
