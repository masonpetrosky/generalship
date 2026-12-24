# The greatest generals: how they are graded

The owner asked on 2026-12-23 for a list that looks at the full impact of a general and not only at battles, and for judgement where a
formula does not help. The first scale was written and committed before the first grade was given. The owner then asked whether Hannibal can really be blamed for losing
his war, and the grades turned out to pass over parts of the scale: the odds, and methods that others copied. So the scale below was made clearer, committed, and everybody was
graded again from the beginning.

## Who is graded

498 generals from the [ranking by battles](world-ranking-v1.md): its first 200, and others picked by hand because they are known for leading armies. Fame alone
is not enough: Copernicus once defended a castle and is not in the list. The rest keep their place in the ranking by battles.

## Three parts

| Part | Weight | Where it comes from |
| --- | ---: | --- |
| Battles | 40% | The score in the ranking by battles |
| Wars | 35% | Judgement, from −10 to 10 |
| What changed | 25% | Judgement, from −10 to 10 |

**Battles.** The battle score s becomes 10 · s / (|s| + 3), so that one very long career does not outweigh everything else.

**Wars.** Did the wars and campaigns this person directed succeed, and against what odds? Wars led by subordinates under their direction count. Lost ones count against them.
Four rules, the same for winners and losers:

1. **The odds.** What could a good general have reached with the same means against the same enemy? Winning against a much weaker enemy earns the lower end of a row or less. Losing to a much stronger one costs less.
2. **Their share.** Only what they decided counts, and only as far as they decided it. A general is not charged with fronts, supplies or politics that others were in charge of, and gets no credit for them either. A ruler or commander-in-chief answers for
   more than a general who was sent. Whoever chose to start a war answers for that choice.
3. **The whole career.** Won and lost campaigns are weighed together. A lost last war does not wipe out what was won before, and early victories do not wipe out the defeat.
4. **Single battles do not count here.** They have a part of their own. What counts is what campaigns achieved.

| Grade | Meaning |
| ---: | --- |
| 9 to 10 | Won several great wars against strong powers, or conquered great states |
| 7 to 8 | Won one great war against a strong power, or many against weaker ones |
| 4 to 6 | A decisive share in a great war that others directed, or won smaller wars in full charge |
| 1 to 3 | Successful campaigns that did not decide the war |
| 0 | Even, or no war directed |
| −1 to −3 | Campaigns that failed, or a lost war that few could have won or that others lost as much as they did |
| −4 to −6 | Lost a war they directed and had a fair chance to win |
| −7 to −10 | Lost a war that could have been won or avoided, through grave mistakes of their own |

**What changed.** What did their wars change, and did it last? Land won or lost, states founded, saved or destroyed, and armies or methods that others copied. This is about the size of
the effect of their wars, not about whether it was good. Religion, law and art do not count. Three rules, again for winners and losers:

1. **Their share.** As above: gains and losses count as far as this person brought them about.
2. **Not the same thing twice.** That a war was won or lost is already in the grade for wars. Here only what followed from it counts. A state that was going to fall anyway is not held against its last defender.
3. **Methods count for everybody.** A way of fighting that later armies are known to have copied or taught goes into the grade, also when its inventor lost. Being famous or admired is not enough. Effects in both directions are weighed against each other.

| Grade | Meaning |
| ---: | --- |
| 9 to 10 | Changed a large part of the world for centuries |
| 7 to 8 | Made, saved or destroyed a major state, for generations |
| 4 to 6 | A lasting effect on one state or region, or methods that others copied |
| 1 to 3 | A limited or short effect |
| 0 | None that can be seen, or gains and losses that balance |
| Below 0 | They themselves left their own state or cause smaller or ruined, and nothing else outweighs it |

**Together.** The three parts are first given the same average and the same spread among all graded generals, because otherwise the one with the widest grades would count for more than its
weight says. Then they are weighted. The total is shown on a scale where 50 is the middle of this group.

## How the grades are given

Ten Claude agents grade, each with about 100 people in random order, so that two of them grade everybody. They see the scale, the introduction of the Wikipedia article and the names of the wars. They do not see earlier grades, each other's grades, the battle
scores or the places. Where two grades are three or more points apart, another agent reads both opinions and decides by the scale. Otherwise the average counts. Nobody's grade is changed because of the place it leads to.

## How it went

- **Everybody was graded again.** All 497 people got new grades on 2026-12-23, not only those who had lost. If only the low grades had been looked at again, they could only have gone up. The new grades are in [`grades-v2.json`](../data/world/grades-v2.json)
  with the notes of both graders. The first ones stay in [`grades-v1.json`](../data/world/grades-v1.json).
- **Why.** Hannibal had −4.5 for his war and −4 for what changed. The first grade gave him the full price of a lost war, although Rome was much stronger and others lost the rest of it. The second one charged him with the same defeat again and left out Cannae, although
  methods that others copied were already in the scale.
- **The two grades agree better than before.** They are at most one point apart for 467 people on wars and 473 on what changed. It was 407 and 432 with the first scale. 13 people were settled by another agent.
- **What moved.** People who had a grade below 0 for wars gained 1.7 points on average, and those who had 5 or more lost 0.2. For what changed the numbers are +1.9 and 0. This is what the clearer rules ask for. Half of all places moved by 13 or fewer.
  71 people are still below 0 for wars, after 94, and 45 for what changed, after 74. Losing a war still costs: Joachim Murat, who failed when he fought for himself, fell from 234 to 361.
- **The graders are all Claude.** They saw the same introductions and learned from the same books, so agreeing proves less than it would with people. The rules about odds were written with Hannibal in mind, though the graders did not know that. This is not an independent review.
- **One more person.** James H. Wilson came into the first 200 by battles when double entries and misread army sizes were corrected later that day. Two agents graded him without seeing each other, any other grade or his place.
- **Who is in it.** The first 200 by battles must be graded. Whoever leaves the first 200 stays in the list.
- **The reasons.** One agent compared the reasons of the 145 people whose grades changed by 1.5 points or more with the new grades and wrote 29 new ones, and another checked those. They worked from their own knowledge and the introductions.
- **The total** gives each part the same average and spread in this group, adds them up with the weights, and puts the middle of the group at 50. So a total can change a little when people are added.
- **What it cannot do.** The parts overlap: whoever wins battles tends to win wars. Rulers get credit for what their generals won, and generals who served under others can hardly reach the top.
