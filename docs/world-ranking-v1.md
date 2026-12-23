# The ranking of generals: how it is made and what was tested

This is the method behind [the public ranking](https://masonpetrosky.github.io/generalship/). The
[plain version](https://masonpetrosky.github.io/generalship/how-it-works.html) says the same in fewer words. Everything here is
primary-verified: the same AI agent that built it also checked it, and nobody else has.

**In short:** 2,652 generals from 14,792 battles between 1457 BC and 2017, ordered by the number of battles
they won beyond what an average general would have won in their place. The list is broad and rough. For smaller sets of
battles with carefully checked numbers, see the [ratings from Bodart's lexicon](../artifacts/bodart-ratings-v8.md).

| Place | General | Won–lost–undecided | Average general | Wins above average | 90% range | Rating |
| ---: | --- | :---: | ---: | ---: | :---: | ---: |
| 1 | Napoleon | 71–11–3 | 42.6 | +25.9 | +19.3 to +32.0 | +1.80 |
| 2 | Maurice of Nassau | 32–4–0 | 20.1 | +7.8 | +4.0 to +11.3 | +1.52 |
| 3 | Mehmed the Conqueror | 26–3–1 | 15.7 | +7.6 | +3.7 to +11.6 | +1.49 |
| 4 | Hannibal | 15–9–3 | 8.3 | +6.0 | +1.9 to +10.2 | +1.12 |
| 5 | Nathan Bedford Forrest | 15–2–0 | 7.1 | +5.1 | +2.6 to +7.4 | +1.43 |
| 6 | Alexander Suvorov | 21–1–0 | 13.3 | +4.6 | +2.1 to +7.0 | +1.37 |
| 7 | Timur (Tamerlane) | 20–1–0 | 12.8 | +4.5 | +1.6 to +7.9 | +1.45 |
| 8 | Nader Shah | 21–3–1 | 15.1 | +4.4 | +0.5 to +8.3 | +1.01 |
| 9 | Duke of Wellington | 33–5–4 | 29.6 | +4.4 | +0.3 to +8.1 | +0.76 |
| 10 | Julius Caesar | 21–3–0 | 14.6 | +4.3 | +1.2 to +7.0 | +1.07 |
| 11 | Ahmad Shah Durrani | 17–3–1 | 10.8 | +4.2 | +1.2 to +7.3 | +1.18 |
| 12 | Robert E. Lee | 10–12–8 | 8.6 | +4.1 | +0.1 to +8.1 | +0.66 |
| 13 | Prince Eugene of Savoy | 15–3–2 | 8.9 | +3.8 | +1.1 to +6.5 | +1.20 |
| 14 | Charles XII of Sweden | 20–5–1 | 15.3 | +3.7 | +0.3 to +7.1 | +0.85 |
| 15 | Murad II | 13–3–1 | 7.6 | +3.6 | +1.1 to +6.2 | +1.11 |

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
- **Bodart.** The 995 battles of `v8`, with troop numbers checked against the page. 991 are used. The other four are
  counted in another way, for example as several battles.
- **Together.** 13,801 battles come only from Wikipedia, 219 only from the lexicon, and 772 are in both. Those
  take their army sizes from the lexicon. There are 10,998 field battles, 2,575 sieges and 1,219 sea battles.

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
  introduction names several leaders. With earlier decisions, the leaders of 925 battles are set by hand. The introductions of these
  battles are saved in `data/raw/wikipedia-2026-12-22/battle-introductions.jsonl.gz`, and a test looks up
  every name there or in the table. In battles that did not look questionable, the first name in the table may still be the wrong one.
- **Who won.** From the result field. Of 13,801 battles only in Wikipedia, 781 count as undecided. 715 results that the
  program could not read, or read wrongly, were settled by hand, some of them from the text of the article.
- **Army sizes.** The strength field. The middle is taken where it gives a range. Words such as "several thousand" become a guess
  (`size_guessed`). 8,841 battles have both sizes. The 5,951 others count as a fight between equal armies.
- **Nations.** Different names of one nation are merged by the patterns in [`data/world/nations-v1.json`](../data/world/nations-v1.json),
  for example UK, Great Britain and England. In civil wars whose parties are named after their leaders, such as those of
  Caesar and Pompey, both sides count as the same nation, because leader and party cannot be told apart.
- **No double counting.** An operation that contains other battles of the table goes out (75), and so does a fight within a longer battle that
  the same general led (84).

Not used: articles whose winner is unclear (1,471), without any known commander (706), about a whole war or campaign (557) or
about a fight after 2017 (479, because these articles still change every day), and 1,002 for smaller reasons, such as convoys, massacres and sources that call the
story a legend.

## The people

Everybody in charge in at least 3 battles gets a place. 426 others have only one or two: the names the owner asked for and
people with an article in at least 50 language editions of Wikipedia.

- **Arsht's names.** His data name 708 people with at least three battles. 668 are ranked here. 34 fought only under somebody
  else in our battles. 5 are rulers who gave orders from afar (Adolf Hitler, Joseph Stalin, Muammar Gaddafi, Ronald Reagan, Saddam Hussein). Both groups are on
  [the page with the short records](https://masonpetrosky.github.io/generalship/others.html). 1 is missing (Mike Inveso). Only the names were used, to
  see who was missing. A few entries of his that are not people, such as "Major general", were left out.
- **Descriptions.** 1,931 of the 2,652 were written for this project, 700 of them with a short story. They rest on the
  introductions of the articles and on single sentences from further down, both saved in
  `data/raw/wikipedia-2026-12-22/introductions.jsonl.gz`, and on the battles. 44 people have no article, so only the table speaks for them. A test looks up every number in them. Names and facts were compared with
  the sources by a program and by reading. The other 721 have Wikipedia's own short description, slightly shortened.
- **Years of life.** From the first sentence of the article or its short description, for 2,492 of the 2,652. The others
  are people whose article does not give them there.

## The model

The chance of one side is a logistic function of three things, each counted as this side minus the other:

1. **Size of the armies:** a weight times the logarithm of their ratio, at most ten to one. Field battles, sieges, sea battles
   and battles with the lexicon's numbers have a weight of their own. Sizes before 1500 are not used.
2. **Nation:** a lasting part, and a part for each stretch of 25 years.
3. **The general in charge:** the average of all who shared the command. An unknown general is somebody new each time.

Undecided battles count as half a win for each side.

The parts of nations and generals are drawn from normal distributions around zero whose spreads the battles decide:
0.59 for nations, 0.59 for a nation in a period and 0.71 for generals. So a short record stays close to average. The estimate
uses 8 series of 3,000 random draws each (Gibbs sampling with Pólya-Gamma variables, as in `v8`).

**Wins above average.** For each battle: the chance with this general minus the chance with an average one (part 3 set to
zero), everything else staying the same. The score is the sum. It is not wins above replacement, because nobody knows what a
replacement general would have done.

## What was tested

**Do names help to predict battles?** The battles were split into five parts, and each part was predicted from the other four.

| Battles | Number | With names | Without names |
| --- | ---: | --- | --- |
| All that were decided | 13,969 | 67.0% right, log loss 0.607 | 65.3% right, log loss 0.624 |
| Both generals with at least five battles | 1,161 | 71.7% right, log loss 0.558 | 69.0% right, log loss 0.596 |

A coin flip has a log loss of 0.693. So names help, but only a little. Part of the gain can come from the way
battles are recorded: a general who loses badly often gets no further battle, so one known from other battles is more
likely to have won this one. The [forward test](../artifacts/bodart-forward-test-v1.md) with Bodart's battles avoids this, and names helped there too.

**Did it help to look up who really led?** Not for the predictions. With the first name in the table alone, 66.9% of the hidden
battles were predicted right, and with the leaders corrected 66.8% (log loss 0.606 and 0.607, the average of three ways to split
the same battles). The leaders were corrected because the first name was wrong, for example at San Sebastián, where the table
starts with Wellington and Thomas Graham led the siege.

**How much do army sizes say?** Much less than in the lexicon. An army twice as large won 67% of the time in the battles with the
lexicon's numbers, but only 55% in the field battles from Wikipedia, 59% in sieges and 54% at sea, all else
being equal. Before 1500 the numbers cannot be right: the smaller army would have won 64% of the field battles. In a first version of
the table they made the predictions of hidden battles worse even with a small weight (log loss 0.638 instead of 0.618). That is
why they are left out.

**Do the two sources agree?** 772 battles are in both. In 700 they name the same winner and in 18 another one. In 28 Wikipedia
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

- **First place:** Napoleon, clearly. For 42 generals the whole 90% range lies above average, for nobody below.
- **Most of the list is close together.** 2,531 of 2,652 are within one win of average.
- **Wars with many articles help.** 34 of the 36 battles of Maurice of Nassau and 16 of the 30 of Mehmed the Conqueror are sieges, many of them small ones
  with an article of their own. That puts both higher than generals whose sieges nobody described.
- **A general and his nation.** Someone who led nearly all battles of a nation at one time, such as Alexander the Great, shares the
  credit with its army, because the battles cannot tell the two apart.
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
| [`data/world/people-v1.json`](../data/world/people-v1.json) | Names, descriptions, years of life |
| [`data/world/decisions-v1.json`](../data/world/decisions-v1.json) | What was decided by hand |
| [`data/world/nations-v1.json`](../data/world/nations-v1.json) | The names of each nation |
| `generalship/wikitext.py`, `world_battles.py`, `world_ranking.py`, `world_site.py` | Reader, table, model, pages |

`python3 -m generalship.world_ranking --run --write` works everything out again in about three minutes.
