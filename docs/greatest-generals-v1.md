# The greatest generals: how they are graded

The owner asked on 2026-12-23 for a list that looks at the full impact of a general and not only at battles, and for judgement where a
formula does not help. This scale was written and committed before the first grade was given.

## Who is graded

497 generals from the [ranking by battles](world-ranking-v1.md): its first 200, and others picked by hand because they are known for leading armies. Fame alone
is not enough: Copernicus once defended a castle and is not in the list. The rest keep their place in the ranking by battles.

## Three parts

| Part | Weight | Where it comes from |
| --- | ---: | --- |
| Battles | 40% | The score in the ranking by battles |
| Wars | 35% | Judgement, from −10 to 10 |
| What changed | 25% | Judgement, from −10 to 10 |

**Battles.** The battle score s becomes 10 · s / (|s| + 3), so that one very long career does not outweigh everything else.

**Wars.** Did the wars and campaigns this person directed succeed, and against what odds? Wars led by subordinates under their direction count. Lost ones count against them.

| Grade | Meaning |
| ---: | --- |
| 9 to 10 | Won several great wars against strong powers, or conquered great states |
| 7 to 8 | Won one great war against a strong power, or many against weaker ones |
| 4 to 6 | A decisive share in a great war that others directed, or won smaller wars in full charge |
| 1 to 3 | Successful campaigns that did not decide the war |
| 0 | Even, or no war directed |
| −1 to −3 | Campaigns that failed |
| −4 to −6 | Lost the war they directed |
| −7 to −10 | Lost a war that could have been won or avoided, through grave mistakes of their own |

**What changed.** What did their wars change, and did it last? Land won or lost, states founded, saved or destroyed, and armies or methods that others copied. This is about the size of
the effect of their wars, not about whether it was good. Religion, law and art do not count.

| Grade | Meaning |
| ---: | --- |
| 9 to 10 | Changed a large part of the world for centuries |
| 7 to 8 | Made, saved or destroyed a major state, for generations |
| 4 to 6 | A lasting effect on one state or region, or methods that others copied |
| 1 to 3 | A limited or short effect |
| 0 | None that can be seen |
| Below 0 | Their own state or cause was left smaller or ruined |

**Together.** The three parts are first given the same average and the same spread among all graded generals, because otherwise the one with the widest grades would count for more than its
weight says. Then they are weighted. The total is shown on a scale where 50 is the middle of this group.

## How the grades are given

Claude gives the first grade with a one-line reason. Separate agents then grade the same people with this scale, without seeing the first grades. Where two grades are three or more points apart,
the case is looked at again. Otherwise the average counts. Nobody's grade is changed because of the place it leads to.

## How it went

- **497 people were graded on 2026-12-23.** The plan said about 350; more well-known commanders were added. The last 36 came in after a first look at the order, because names such as Hulegu Khan and Murad I were
  missing. They were graded in the same way.
  Another 37 came into the first 200 when the ranking by battles changed five times later that day. Whoever leaves the first 200 stays in this list. For the last eight both grades came from separate agents that saw only the scale and the articles, and no two were more than two points apart.
- **The two grades mostly agree.** They are at most one point apart for 407 people on wars and 432 on what changed. 45 people were settled by a second look, each with a reason in
  [the grades](../data/world/grades-v1.json). One of them, Ioan Culcer, was looked at again because the first grade made more of his command than there was.
- **The graders are all Claude.** They saw the same introductions from Wikipedia and learned from the same books, so agreeing proves less than it would with people. This is not an independent review.
- **The reasons were checked once more** by agents that had not graded those people. They corrected 28 of them, from their own knowledge and the introductions, without looking up further sources.
  For Jesús González Ortega, and the 13 who came last (Boris Sheremetev, Prince Henry of Prussia, Joseph E. Johnston, Alauddin Khalji, Filipp Golikov, Menshikov, Deng Hua, Liman von Sanders, Spinola, Franz von Mercy, Reşid Mehmed Pasha, Josip Jelačić and Xu Shiyou), only the first grader checked the reason.
- **The total** gives each part the same average and spread in this group, adds them up with the weights, and puts the middle of the group at 50. So a total can change a little when people are added.
- **What it cannot do.** The parts overlap: whoever wins battles tends to win wars. Rulers get credit for what their generals won, and generals who served under others can hardly reach the top.
