# The ranking of generals: how it is made and what was tested

This is the method behind [the ranking by battles](https://masonpetrosky.github.io/generalship/ranking.html), which is also 40% of [the list of the greatest generals](greatest-generals-v1.md). The
[plain version](https://masonpetrosky.github.io/generalship/how-it-works.html) says the same in fewer words. Everything here is
primary-verified: the same AI agent that built it also checked it, and nobody else has.

**In short:** 2,645 generals from 14,732 battles between 1457 BC and 2017, ordered by the number of battles
they won beyond what an average general would have won in their place, with large battles and crushing victories counting for more. The list is broad and rough. For smaller sets of
battles with carefully checked numbers, see the [ratings from Bodart's lexicon](../artifacts/bodart-ratings-v8.md).

| Place | General | Won–lost–undecided | Average general | Score | 90% range | Likely place | Rating |
| ---: | --- | :---: | ---: | ---: | :---: | :---: | ---: |
| 1 | Napoleon | 69–11–3 | 38.5 | +49.4 | +39.1 to +59.9 | 1 | +2.69 |
| 2 | Timur (Tamerlane) | 22–1–0 | 11.9 | +14.7 | +4.8 to +24.6 | 2–53 | +2.98 |
| 3 | Nader Shah | 21–3–1 | 13.1 | +13.2 | +2.4 to +25.0 | 2–166 | +1.75 |
| 4 | Robert E. Lee | 9–11–7 | 5.2 | +13.0 | +7.3 to +18.9 | 2–22 | +1.64 |
| 5 | Yi Sun-sin | 11–0–0 | 3.7 | +12.0 | +7.7 to +15.9 | 3–22 | +3.89 |
| 6 | Mehmed the Conqueror | 21–3–1 | 13.8 | +11.1 | +4.6 to +17.7 | 2–59 | +2.25 |
| 7 | Walter Model | 8–8–0 | 2.5 | +10.3 | +6.5 to +14.1 | 4–29 | +2.51 |
| 8 | Skanderbeg | 17–2–0 | 8.2 | +10.3 | +2.4 to +17.6 | 2–174 | +2.07 |
| 9 | Frederick the Great | 17–5–1 | 10.9 | +10.2 | +4.1 to +16.4 | 3–72 | +1.66 |
| 10 | Maurice of Nassau | 32–4–0 | 19.1 | +10.0 | +5.0 to +14.8 | 4–48 | +2.55 |
| 11 | Ahmad Shah Durrani | 16–3–1 | 9.3 | +10.0 | +4.5 to +15.5 | 3–60 | +2.16 |
| 12 | Prince Eugene of Savoy | 15–3–2 | 8.3 | +9.7 | +5.5 to +13.7 | 5–43 | +2.45 |
| 13 | Ibrahim Pasha of Egypt | 17–4–0 | 11.9 | +9.3 | +2.3 to +17.3 | 3–182 | +1.72 |
| 14 | Hannibal | 16–8–3 | 7.2 | +8.8 | +3.4 to +14.1 | 4–104 | +1.95 |
| 15 | Stephen the Great of Moldavia | 15–1–1 | 9.3 | +8.7 | +1.9 to +16.1 | 3–249 | +1.99 |

The rating is the general's own part of the log odds in one battle. The score adds up what it was worth in all of them.
The [full table](../artifacts/ranking.csv) has these columns for everybody.

## Why this list exists

The earlier ratings covered 186 commanders from 1619 to 1905. The owner asked for the heavy hitters of all periods, for
everybody from the list that started this project (Ethan Arsht's of 2017), and for a description of who each general was. The
readers are people who like generals, not researchers. Army sizes may be guessed.

## The battles

The table is [`data/world/battles-v1.csv`](../data/world/battles-v1.csv). `python3 -m generalship.world_battles` checks that it
still follows from its sources.

- **Wikipedia.** The summary tables of 18,789 articles, read on 2026-12-22: everything that looks like a fight in the seven
  [lists of battles](https://en.wikipedia.org/wiki/Lists_of_battles), then the fights in the navigation boxes of the wars that
  these articles belong to. The tables are saved as they were, with the revision number of each article
  (`data/raw/wikipedia-2026-12-22/battle-tables.jsonl.gz`).
- **Added later.** 25 battles of the first 200 of [the greatest generals](greatest-generals-v1.md) that these tables lack, such as Alexander's siege of Aornos and Timur's
  siege of Smyrna. For 17 of them the article has no summary table, so we wrote one from its text ([`added-battles-v1.json`](../data/world/added-battles-v1.json)).
- **Bodart.** The 995 battles of `v8`, with troop numbers checked against the page. 985 are used. The other ten are
  counted in another way, for example as several battles or as part of a longer one.
- **Together.** 13,747 battles come only from Wikipedia, 216 only from the lexicon, and 769 are in both. Those
  take their army sizes from the lexicon. There are 10,929 field battles, 2,608 sieges and 1,195 sea battles.

A program reads each table: date, sides, commanders, army sizes and result. What it cannot read or gets wrong is decided by
hand and listed in [`data/world/decisions-v1.json`](../data/world/decisions-v1.json).

- **Who was in charge.** Three steps:
  1. The commander named first in the table. Where several nations fought side by side, the first one of each, at most three,
     and they share the battle equally.
  2. If the introduction of the article says that somebody else in the table led that side, that person counts instead. If it
     names several as leading together, they share.
  3. If the introduction says nothing about it, but the article about a commander in the table says that this person led or won
     the battle, this commander shares it.

  Kings, presidents and staff chiefs who were not on the spot are taken out (393 people). Everybody else in the table counts
  as having fought under those in charge, which earns nothing. A battle from Bodart's lexicon keeps its commander, unless the
  table and the introduction of the article both name somebody else.
- **How much of this was read.** The first step is done by the program. For the other two, only questionable cases were read: 625
  sides whose first commander did not fit the introduction, 371 battles named in the generals' own articles and 461 sides whose
  introduction names several leaders. Later on 2026-12-23 the articles about all battles led by the first 200
  of [the greatest generals](greatest-generals-v1.md) were read as well, in two rounds (1,788 battles for the first time; 33 more are only in the lexicon). In 86 of them somebody else had led, or shared the command.
  A third round read 248 more: the battles of 25 famous generals who are not in the first 100 ([`surprises-v1.json`](../data/world/surprises-v1.json)) and of people who came into the first 200 by the corrections. It changed the leaders of 59 battles. A fourth read 96 more, when crushing victories began to count for more and other people came near place 200. It changed the leaders of 16.
  With earlier decisions, the leaders of 1,136 battles are set by hand. In 49 of them nobody is charged on one side, because the table itself is not sure who led (“unknown”, “possibly”, “X or Y”) or names a figure of legend. The introductions of the others are saved in `data/raw/wikipedia-2026-12-22/battle-introductions.jsonl.gz`,
  the file of the same name of 2026-12-23 and `top-100-battle-introductions.jsonl.gz` and `places-101-200-battle-introductions.jsonl.gz` and `famous-battle-introductions.jsonl.gz` and `newcomer-battle-introductions.jsonl.gz`, and a test looks up every name there or in the table. In the other battles that did not look
  questionable, the first name in the table may still be the wrong one.
- **Who won.** From the result field. Of 13,747 battles only in Wikipedia, 772 count as undecided. 732 results that the
  program could not read, or read wrongly, were settled by hand, some of them from the text of the article.
- **Army sizes.** Every side of every battle has one, and the table says where it comes from (`basis_a`, `basis_b`):

  | Basis | Sides | What it is |
  | --- | ---: | --- |
  | `table` | 18,836 | A number in the strength field or the lexicon, the middle where it gives a range |
  | `units` | 531 | Worked out from units or words such as "several thousand" |
  | `shrunk` | 307 | A number from before 1500, made smaller |
  | `ours` | 786 | Our own estimate, by hand, for 455 battles of well-known generals ([`sizes-v1.json`](../data/world/sizes-v1.json)) |
  | `estimate` | 9,004 | Our own estimate, worked out from other battles |

  In 5,974 battles (41%) at least one side is an estimate of ours. The estimates by hand are educated guesses, not citations. Sentences with
  numbers of men from 428 of those articles, found by a program, helped with some of them and are saved in `data/raw/wikipedia-2026-12-23/size-passages.jsonl.gz`, but most say
  nothing about the missing army. The other estimates come from the enemy's size, the war, the period, the nation, the general and the losses
  (`generalship/army_sizes.py`).
- **Misread sizes.** On 2026-12-23 fixed rules picked out 1,968 sizes that looked suspicious: a unit number such as "47 Commando", an aircraft type, one contingent of several, or only the first day of a long battle. Agents read the tables
  behind 1,481 of them, and the other 487 were plain numbers that a program compared with the table. About 620 sizes in all were put right by hand. Where the table has no usable number, the size is estimated like any other.
- **Exaggerated armies.** Before 1500 a man count above a limit is replaced by the square root of the number times the limit. The limit is 20,000 where the
  table calls the number a claim or names a chronicler, and 60,000 where it says nothing or mixes old and modern numbers. A number that is
  only called modern stays. So 550,000 becomes 180,000. In 25 armies for which a table gives both, the chronicler's number was typically
  about four times the modern one. The limits are a judgement, not a measurement.
- **Who besieged whom.** The tables do not say it, so it comes from the introductions of the articles
  (`data/raw/wikipedia-2026-12-23/siege-introductions.jsonl.gz`). Two sets of rules read each one. The first looks for who attacked and who
  defended. The second looks for whether the place fell or held, and combines this with the winner. The besieger of 1,547 sieges was settled by
  reading, most of them because the two did not agree, and the 385 weakest cases on which they did agree were read too. An army that came to the rescue belongs to the besieged. For 14 sieges
  the besieger stays open, half of them articles about several sieges in a row, and [`data/world/besiegers-v1.json`](../data/world/besiegers-v1.json) gives the reason for each.
- **Nations.** Different names of one nation are merged by the patterns in [`data/world/nations-v1.json`](../data/world/nations-v1.json),
  for example UK, Great Britain and England. In civil wars whose parties are named after their leaders, such as those of
  Caesar and Pompey, both sides count as the same nation, because leader and party cannot be told apart.
- **No double counting.** An operation that contains other battles of the table goes out (74), and so does a fight within a longer battle that
  the same general led (83).
  On 2026-12-23 fixed rules also picked out 1,192 pairs that might be the same event twice: close in time, with the same leaders, similar names, or one named as part of the other. Agents read the tables of all of them. About 90 battles went out,
  as the same event under two names, as part of a longer battle, or as a campaign whose battles are all counted. Where that was not clear, both stay.
- **The order within a year.** It comes from the date in the table. The table has no day for some battles of the lexicon, so 972 dates were read from the lexicon ([`lexicon-dates-v1.json`](../data/world/lexicon-dates-v1.json)). The order only matters on the pages.

Not used: articles whose winner is unclear (1,463), without any known commander (709), about a whole war or campaign (557) or
about a fight after 2017 (479, because these articles still change every day), 188 as part of a longer battle that is counted as a whole, and 737 for smaller reasons, such as convoys, massacres and sources that call the
story a legend.

## The people

Everybody in charge in at least 3 battles gets a place. 426 others have only one or two: the names the owner asked for and
people with an article in at least 50 language editions of Wikipedia.

- **Arsht's names.** His data name 708 people with at least three battles. 667 are ranked here. 35 fought only under somebody
  else in our battles. 5 are rulers who gave orders from afar (Adolf Hitler, Joseph Stalin, Muammar Gaddafi, Ronald Reagan, Saddam Hussein). Both groups are on
  [the page with the short records](https://masonpetrosky.github.io/generalship/others.html). 1 is missing (Mike Inveso). Only the names were used, to
  see who was missing. A few entries of his that are not people, such as "Major general", were left out.
- **Descriptions.** 1,931 of the 2,645 were written for this project, 754 of them with a short story. They rest on the
  introductions of the articles and on single sentences from further down, both saved in
  the two files `introductions.jsonl.gz` and `more-introductions.jsonl.gz` in `data/raw`, and on the battles. 46 people have no article, so only the table speaks for them. A test looks up every number in them. Names and facts were compared with
  the sources by a program and by reading. The other 726 have Wikipedia's own short description, slightly shortened.
- **Longer stories.** The first 25 of [the greatest generals](greatest-generals-v1.md) have one of four paragraphs instead of the short story. So have some who were or nearly are among them, such as Ibn Saud and Marlborough. Each paragraph names the sentences it
  rests on, saved in `data/raw/wikipedia-2026-12-23/story-passages.jsonl.gz`, `more-story-passages.jsonl.gz`, `later-story-passages.jsonl.gz` and `genghis-story-passages.jsonl.gz`. A test looks up every number and name. 25 famous generals who were not among the first 100 have one as well, which ends with the reason
  ([`surprises-v1.json`](../data/world/surprises-v1.json), `famous-story-passages.jsonl.gz` and `hannibal-story-passages.jsonl.gz`). They are collected on [a page of their own](https://masonpetrosky.github.io/generalship/where-is-hannibal.html), except for Võ Nguyên Giáp, who has moved up since.
- **Rivals.** [A page of its own](https://masonpetrosky.github.io/generalship/rivals.html), worked out by `generalship/rivals.py`. It lists the 58 pairs among the 498 greatest who met in at least three battles, each in charge of one side, and in at least one of them
  both alone (otherwise two groups of commanders would make many rivalries). 14 famous pairs, chosen by hand, have a story ([`rivals-v1.json`](../data/world/rivals-v1.json), passages in `rival-story-passages.jsonl.gz`).
  The page changes no score.
- **Years of life.** From the first sentence of the article or its short description, for 2,477 of the 2,645. The others
  are people whose article does not give them there.

## The model

The chance of one side is a logistic function of four things, each counted as this side minus the other:

1. **Size of the armies:** a weight times the logarithm of their ratio, at most ten to one. Field battles, sieges, sea battles
   and battles with the lexicon's numbers have a weight of their own, and so have battles with a size that we estimated. Sizes before 1500 are
   not used here, only for how much a battle counts.
2. **Besieger:** a weight for the side that laid siege, one where the army sizes are known and one where they are estimated or from before 1500,
   because besiegers usually had more men.
3. **Nation:** a lasting part, and a part for each stretch of 25 years.
4. **The general in charge:** the average of all who shared the command. An unknown general is somebody new each time.

Undecided battles count as half a win for each side.

The parts of nations and generals are drawn from normal distributions around zero whose spreads the battles decide:
0.89 for nations, 0.90 for a nation in a period and 1.42 for generals. (Before battles got weights here they were 0.57, 0.54 and 0.63.) So a short record stays close to average. The estimate
uses 8 series of 3,000 random draws each (Gibbs sampling with Pólya-Gamma variables, as in `v8`; because battles have weights now, these are drawn from gamma distributions with the same mean and spread, and a test compares them with the exact ones).

**The score.** For each battle: the chance with this general minus the chance with an average one (part 4 set to
zero). For the average one, the army is also judged only by what others did with it until then (next paragraph). The difference is multiplied by the weight of the battle, and the score is the sum. It is not wins above replacement, because nobody knows what a
replacement general would have done. The website and the table also give the score for field battles, sieges and sea battles alone. It is the
same sum over part of the battles, for everybody with at least three of that kind.

**The army is judged by what others did with it, up to the general's last battle.** Until 2026-12-23 everything except the general stayed the same. The strength of a nation was then partly learned
from the general's own victories, and took a share of the credit for them. Macedon looked strong because Alexander won. Now both parts of the nation are estimated again for each general, in every fifth
random draw, without two groups of battles:

- **The battles this general led.** An army that nobody else had led by then comes out as average. This works both ways: whoever did no better than others did with the same army loses.
- **All battles after the general's last one.** What heirs do with an army later does not say how good it was when its founder got it. At first these counted, and Saladin fell from 192 to 1,895, mostly
  because the Ayyubids went on winning for decades after his death: 22 of the 24 battles without him are later. The owner asked about him, and that is how the mistake was found.

The chances, the weights and the predictions of hidden battles do not change, so no test can say that this is better. It is a choice about who gets the credit. Both steps were agreed with the owner, the
first with some of the resulting places in sight and the second before anybody had seen them.

- Up with the change, in places of that day: Saladin 192 to 52, Alexander the Great 72 to 38, Timur 10 to 4, Skanderbeg 26 to 5, Genghis Khan 366 to 151, Philip II of Macedon 850 to 251.
- Down: Robert E. Lee 3 to 9, Fedor von Bock 27 to 1,196. The German army won under others too while he served, and its defeats came after his dismissal.
- The strength of the enemy is still learned from all battles, also those that this general won and later ones. So a little of the credit still goes missing there.
- A short record says little about an army as well. Philip has only five battles in our table, because Methone, Byzantium and his defeats by Onomarchus have no article of their own. So Alexander loses next to nothing for the army he inherited.

**How much a battle counts.** The battles of one period are ordered by the size of both armies together, ships apart from men. The largest counts
almost 2, one in the middle 1, the smallest almost 0. The periods end in 500, 1500, 1650, 1789, 1816, 1870, 1914, 1939 and 1946. So
Cannae (1.87) counts almost as much as Borodino (1.99). This is a choice about what the list should value. No test can
say whether it is right. The owner asked for a sense of scale, and this strength was chosen among three before the final sizes were in.

**How clear a victory was.** The owner said on 2026-12-23 that a crushing win should not count the same as one that was barely won. This rule was written down before anybody's place under it was known:

- Every decided battle gets a margin between 0.5 (barely won) and 1.5 (crushing). It counts for both sides, so a crushing defeat costs more as well. An undecided battle has a margin of 1.
- The margin comes from the losses in the table of the article or in the lexicon. Two things are compared with all battles of the same kind and period: what share of the army the loser lost, and how many times the winner's losses that was. The two ranks are averaged and ranked again.
  At sea the ships lost count, and the men where no ships are named.
- Words such as "heavy" or "minimal" stand for a share of the army. Where only the loser's losses are known, the margin is pulled halfway to 1. Where nothing is known, it is 1.
- For the battles of everybody with a grade in the list of the greatest, the introduction of the article decides where the losses are missing: crushing is 1.4, clear 1 and narrow 0.6. James H. Wilson, who was graded last, is not included yet: his defeat at Ream's Station counts as an ordinary one.
- A battle's weight is its size (above) times its margin. The weight now also counts when the model works out how good somebody was: a battle with weight 2 tells it as much as two battles with weight 1.
  Before, size only counted when the points were added up. So Nelson's defeat with 167 men at Grand Turk said as much about him as Trafalgar did.
- Ships are not all alike. A ship of the line, a battleship or a carrier counts as one, a frigate or cruiser as half, a sloop, brig or destroyer as a fifth, and a boat as a tenth. Where the table only says "ships", each counts as one.

What came of it:

- The losses give a margin for 7,769 of the 13,918 decided battles. For 1,712 only the loser's are known, for 1,107 the introduction decides, and 3,330 have a margin of 1.
- Gaugamela has 1.49, Tsushima 1.41, the Nile 1.35, Cannae 1.27 and Trafalgar 1.26. Malplaquet has 0.65 and Boulogne (1801) 0.62.
- The introductions were read by agents. 160 battles with known losses were mixed in without telling them. Those they called crushing have an average margin of 1.21, clear ones 1.00, narrow ones 0.83. So the words agree with the numbers, but only roughly.
- Up in battle: Horatio Nelson 2,605 to 770, Võ Nguyên Giáp 2,532 to 251, Erich von Manstein 507 to 40, Robert E. Lee 14 to 4. Down: Walton Walker 217 to 1,593, Hannibal 5 to 14. Zama is not the reason, although this page said so at first. A test run gives him 8.85 points, 8.82 if Zama counts as an ordinary defeat and 9.42 without Zama, and he is 14th each time. His own score went up from 8.2 to 8.9, but others gained more. One of Nelson's defeats, San Juan (1780), is
  no longer his: John Polson led that expedition.
- Most of the change comes from the weights in the estimate, not from the margins alone. Generals now seem to differ more, so the best and the worst are further from average.

**Likely place.** All ranked generals are put in order in every saved random draw. The range holds nine of ten of a general's places. It is
wide because most scores are close together.

## What was tested

**Do names help to predict battles?** The battles were split into five parts, and each part was predicted from the other four.

| Battles | Number | Everything | Without names | Without the besieger |
| --- | ---: | --- | --- | --- |
| All that were decided | 13,918 | 66.9% right, log loss 0.604 | 65.8% right, log loss 0.618 | 66.3% right, log loss 0.607 |
| Both generals with at least five battles | 1,127 | 68.7% right, log loss 0.574 | 67.8% right, log loss 0.601 | 69.0% right, log loss 0.571 |
| Sieges | 2,534 | 72.9% right, log loss 0.560 | 72.4% right, log loss 0.570 | 69.6% right, log loss 0.582 |

Counting crushing victories for more did not make the predictions better or worse: log loss 0.6041, after 0.6039 before.

Correcting the sizes and the double battles did not make them better either: log loss 0.6042 after 0.6041, and 66.9% right after 67.3%, though the battles are not quite the same.

A coin flip has a log loss of 0.693. So names help, but only a little. Part of the gain can come from the way
battles are recorded: a general who loses badly often gets no further battle, so one known from other battles is more
likely to have won this one. The [forward test](../artifacts/bodart-forward-test-v1.md) with Bodart's battles avoids this, and names helped there too.

**Does it help to know who was besieging?** In sieges, clearly: 72.9% right instead of 69.6%. Over all battles the
gain is small, because only one in six is a siege. Where both generals had at least five battles, the predictions got a little worse
(log loss 0.574 instead of 0.571). We cannot say why, and it may be chance.

The besieger won 1,809 of the 2,524 decided sieges (72%). Before, the model gave besiegers only 58% in a random sample of 150
sieges read by hand, so everybody who besieged a lot looked better than they were. Titles such as "Capture of" or "Fall of" always mean that the attacker won.
Without these 389 the share is 67%. The rule was fixed before anybody looked at who gains from it.

**Did it help to look up who really led?** Not for the predictions. This was tested before the besieger was added. With the first name in the table alone, 66.9% of the hidden
battles were predicted right, and with the leaders corrected 66.8% (log loss 0.606 and 0.607, the average of three ways to split
the same battles). The leaders were corrected because the first name was wrong, for example at San Sebastián, where the table
starts with Wellington and Thomas Graham led the siege. The corrections to the battles of the first 200 made no difference either: log loss 0.603 before,
0.605 after the first hundred, 0.603 after the second and 0.604 after the third round, though the battles are not quite the same.

**How good are the estimates of army sizes?** Known sizes were hidden and estimated from the rest. With the enemy's size known, half of the estimates
were within a factor of 1.9 (4,414 sizes). With neither known, within 2.2 (8,824). Before 1500 both are 1.9. The other half were further off. The
estimates by hand could not be tested like this. Filling in the sizes changed the predictions of hidden battles very little:
log loss 0.6034 before, 0.6027 after.

**How much do army sizes say?** Much less than in the lexicon. An army twice as large won 67% of the time in the battles with the
lexicon's numbers, but only 55% in the field battles from Wikipedia, 54% in sieges, 55% at sea and 55% where we estimated a size, all else
being equal. Before 1500 the numbers cannot be right: the smaller army would have won 64% of the field battles. In a first version of
the table they made the predictions of hidden battles worse even with a small weight (log loss 0.638 instead of 0.618). With the exaggerated armies made smaller, the model
still found that the larger army lost more often before 1500 (a weight of −0.41). That would even have predicted hidden battles slightly better (log loss 0.6015), but it
is no real effect of having more men: chroniclers made the beaten army larger. It would credit winners for the exaggeration. That is
why these sizes only decide how much a battle counts.

**Do the two sources agree?** At the first build 772 battles were in both. In 700 they named the same winner and in 18 another one. In 28 Wikipedia
calls the battle undecided, and in 26 the comparison was not possible. Where they disagree, the battle counts as undecided,
except for 5 articles that tell of several fights, of which the lexicon means one.

**Were the winners read correctly?** A second program compared the nation that the result names with the nations on both
sides, in 13,233 battles. It found 59 doubtful ones, and one of them was wrong. 917 results name only a party, such as
"Government victory". The 367 of them that were not obvious were read one by one, and five were wrong.

That was not enough. Later the governor Ramón Blanco turned up with victories in battles that he had lost: "Filipino victory" had
also fitted the Spanish colony of the Philippines. So three more groups of results were read: 550 whose words do not fit the name of
the winning side, 217 where the introduction seems to name another winner, and 230 that fit both sides. 17 winners were turned
round and three battles became undecided. Two articles contradict themselves and are left out. The 47 tables with three sides were
read too, because the program sees only two of them. Six were corrected, for example Syracuse in 343 BC, where Timoleon won, and one
was left out. Other mistakes surely remain, in the articles and in the reading.

**Were the right people meant?** Every commander's battles were compared with the years of life, where these are known. In 35 battles
the link led to somebody else of the same name or to somebody already dead, for example to a living historian for a battle of
1779. Other links lead to a family, a rank or a title. There the name written in the table counts. In six battles the ruler named
first was a child under 13, and the next one named counts. 12 battles got another year. A test makes sure that no ranked general leads
a battle before the age of 13 or after death.

## How far to trust it

- **First place:** Napoleon, clearly. For 132 generals the whole 90% range lies above average, for 13 below.
- **Most of the list is close together.** 2,232 of 2,645 are within one win of average.
- **Many sizes are guesses.** They decide how much a battle counts, so a general with several wrong ones can move by many places.
- **It is not a measure of greatness.** The score knows nothing of conquests, planning or supply.
- **Wars with many articles help.** 34 of the 36 battles of Maurice of Nassau and 15 of the 25 of Mehmed the Conqueror are sieges, many of them small ones
  with an article of their own. That puts both higher than generals whose sieges nobody described. Since the model
  knows who was besieging, a siege won from outside counts for less, but the effect is still there.
- **A general and his nation.** If nearly all battles of a nation at one time had the same general, such as Alexander the Great, the battles cannot say how good the army was without them.
  It then counts as average. If it was in fact excellent, the general gets too much credit.
- **Winners' stories.** In Wikipedia's field battles since 1500 the larger army won only 55% of the time, in the lexicon's battles
  64%. So its choice of battles or its army sizes seem to lean towards victories against the odds.
- **Average is the same everywhere.** The model takes an average general to be equally good in every century. Nobody can check that.
- **No cause is proved.** The score says how a general's battles went compared with the model's expectation, not why.

## Files

| File | What it is |
| --- | --- |
| [`artifacts/ranking.md`](../artifacts/ranking.md), [`.csv`](../artifacts/ranking.csv) | The list |
| [`artifacts/world-ranking-v1.json`](../artifacts/world-ranking-v1.json) | The saved result of the model |
| [`data/world/battles-v1.csv`](../data/world/battles-v1.csv) | The battles |
| [`data/world/added-battles-v1.json`](../data/world/added-battles-v1.json) | Battles that the saved tables lack |
| [`data/world/people-v1.json`](../data/world/people-v1.json) | Names, descriptions, years of life |
| [`data/world/stories-v1.json`](../data/world/stories-v1.json) | Longer stories of the first 25 of the greatest generals |
| [`data/world/decisions-v1.json`](../data/world/decisions-v1.json) | What was decided by hand |
| [`data/world/lexicon-dates-v1.json`](../data/world/lexicon-dates-v1.json) | Day and month of the battles in the lexicon |
| [`data/world/sizes-v1.json`](../data/world/sizes-v1.json) | Army sizes estimated by hand |
| [`data/world/besiegers-v1.json`](../data/world/besiegers-v1.json) | Who besieged whom |
| [`data/world/nations-v1.json`](../data/world/nations-v1.json) | The names of each nation |
| `generalship/wikitext.py`, `army_sizes.py`, `world_battles.py`, `world_ranking.py`, `world_site.py` | Reader, table, model, pages |

`python3 -m generalship.world_ranking --run --write` works everything out again in about four minutes.
