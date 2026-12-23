# The ranking of generals: how it is made and what was tested

This is the method behind [the public ranking](https://masonpetrosky.github.io/generalship/). The
[plain version](https://masonpetrosky.github.io/generalship/how-it-works.html) says the same in fewer words. Everything here is
primary-verified: the same AI agent that built it also checked it, and nobody else has.

**In short:** 2,607 generals from 14,803 battles between 1457 BC and 2017, ordered by the number of battles
they won beyond what an average general would have won in their place. The list is broad and rough. For smaller sets of
battles with carefully checked numbers, see the [ratings from Bodart's lexicon](../artifacts/bodart-ratings-v8.md).

| Place | General | Won–lost–undecided | Average general | Wins above average | 90% range | Rating |
| ---: | --- | :---: | ---: | ---: | :---: | ---: |
| 1 | Napoleon | 70–11–3 | 41.4 | +26.5 | +19.9 to +32.9 | +1.84 |
| 2 | Maurice of Nassau | 32–5–0 | 20.3 | +8.6 | +4.4 to +12.8 | +1.42 |
| 3 | Mehmed the Conqueror | 26–3–1 | 15.4 | +8.1 | +4.0 to +12.4 | +1.53 |
| 4 | Hannibal | 15–9–3 | 8.4 | +5.9 | +1.8 to +10.1 | +1.10 |
| 5 | Duke of Wellington | 36–4–4 | 30.2 | +5.7 | +1.5 to +9.7 | +0.91 |
| 6 | Nathan Bedford Forrest | 15–2–0 | 7.1 | +5.1 | +2.5 to +7.3 | +1.44 |
| 7 | Alexander Suvorov | 22–1–0 | 13.8 | +4.9 | +2.2 to +7.2 | +1.42 |
| 8 | Timur (Tamerlane) | 20–0–0 | 12.1 | +4.9 | +1.8 to +8.1 | +1.56 |
| 9 | Robert E. Lee | 11–12–8 | 8.9 | +4.7 | +0.6 to +9.0 | +0.72 |
| 10 | Ahmad Shah Durrani | 17–3–1 | 10.7 | +4.4 | +1.4 to +7.6 | +1.22 |
| 11 | Alexander Farnese, Duke of Parma | 17–3–0 | 10.0 | +4.4 | +1.6 to +7.2 | +1.19 |
| 12 | Nader Shah | 21–3–1 | 15.0 | +4.4 | +0.6 to +8.3 | +1.03 |
| 13 | Julius Caesar | 21–3–0 | 14.7 | +4.2 | +1.1 to +7.1 | +1.06 |
| 14 | Prince Eugene of Savoy | 15–2–2 | 8.8 | +3.8 | +1.2 to +6.0 | +1.25 |
| 15 | Charles XII of Sweden | 20–5–1 | 15.3 | +3.7 | +0.4 to +6.8 | +0.84 |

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
- **Together.** 13,812 battles come only from Wikipedia, 218 only from the lexicon, and 773 are in both. Those
  take their army sizes from the lexicon. There are 11,009 field battles, 2,574 sieges and 1,220 sea battles.

A program reads each table: date, sides, commanders, army sizes and result. What it cannot read or gets wrong is decided by
hand and listed in [`data/world/decisions-v1.json`](../data/world/decisions-v1.json).

- **Who was in charge.** The commander named first. Where flags show several nations, the first one of each nation, at most
  three. They share the battle equally. Kings, presidents and staff chiefs who were not on the spot are taken out
  (390 people). Everybody else in the table counts as having fought under them, which earns nothing.
- **Who won.** From the result field. Of 13,812 battles only in Wikipedia, 778 count as undecided. 693 results that the
  program could not read, or read wrongly, were settled by hand, some of them from the text of the article.
- **Army sizes.** The strength field. The middle is taken where it gives a range. Words such as "several thousand" become a guess
  (`size_guessed`). 8,844 battles have both sizes. The 5,959 others count as a fight between equal armies.
- **Nations.** Different names of one nation are merged by the patterns in [`data/world/nations-v1.json`](../data/world/nations-v1.json),
  for example UK, Great Britain and England. In civil wars whose parties are named after their leaders, such as those of
  Caesar and Pompey, both sides count as the same nation, because leader and party cannot be told apart.
- **No double counting.** An operation that contains other battles of the table goes out (75), and so does a fight within a longer battle that
  the same general led (83).

Not used: articles whose winner is unclear (1,471), without any known commander (706), about a whole war or campaign (557) or
about a fight after 2017 (479, because these articles still change every day), and 990 for smaller reasons, such as convoys, massacres and sources that call the
story a legend.

## The people

Everybody in charge in at least 3 battles gets a place. 433 others have only one or two: the names the owner asked for and
people with an article in at least 50 language editions of Wikipedia.

- **Arsht's names.** His data name 708 people with at least three battles. 664 are ranked here. 38 fought only under somebody
  else in our battles. 5 are rulers who gave orders from afar (Adolf Hitler, Joseph Stalin, Muammar Gaddafi, Ronald Reagan, Saddam Hussein). Both groups are on
  [the page with the short records](https://masonpetrosky.github.io/generalship/others.html). 1 is missing (Mike Inveso). Only the names were used, to
  see who was missing. A few entries of his that are not people, such as "Major general", were left out.
- **Descriptions.** 1,697 of the 2,607 were written for this project, 638 of them with a short story. They rest on the
  introductions of the articles and on single sentences from further down, both saved in
  `data/raw/wikipedia-2026-12-22/introductions.jsonl.gz`, and on the battle table. 42 people have no article, so only the table speaks for them. A test looks up every number in them. Names and facts were compared with
  the sources by a program and by reading. The other 910 have Wikipedia's own short description, slightly shortened.
- **Years of life.** From the first sentence of the article or its short description, for 2,447 of the 2,607. The others
  are people whose article does not give them there.

## The model

The chance of one side is a logistic function of three things, each counted as this side minus the other:

1. **Size of the armies:** a weight times the logarithm of their ratio, at most ten to one. Field battles, sieges, sea battles
   and battles with the lexicon's numbers have a weight of their own. Sizes before 1500 are not used.
2. **Nation:** a lasting part, and a part for each stretch of 25 years.
3. **The general in charge:** the average of all who shared the command. An unknown general is somebody new each time.

Undecided battles count as half a win for each side.

The parts of nations and generals are drawn from normal distributions around zero whose spreads the battles decide:
0.58 for nations, 0.59 for a nation in a period and 0.72 for generals. So a short record stays close to average. The estimate
uses 8 series of 3,000 random draws each (Gibbs sampling with Pólya-Gamma variables, as in `v8`).

**Wins above average.** For each battle: the chance with this general minus the chance with an average one (part 3 set to
zero), everything else staying the same. The score is the sum. It is not wins above replacement, because nobody knows what a
replacement general would have done.

## What was tested

**Do names help to predict battles?** The battles were split into five parts, and each part was predicted from the other four.

| Battles | Number | With names | Without names |
| --- | ---: | --- | --- |
| All that were decided | 13,983 | 67.2% right, log loss 0.605 | 65.4% right, log loss 0.623 |
| Both generals with at least five battles | 1,123 | 72.2% right, log loss 0.554 | 69.7% right, log loss 0.598 |

A coin flip has a log loss of 0.693. So names help, but only a little. Part of the gain can come from the way
battles are recorded: a general who loses badly often gets no further battle, so one known from other battles is more
likely to have won this one. The [forward test](../artifacts/bodart-forward-test-v1.md) with Bodart's battles avoids this, and names helped there too.

**How much do army sizes say?** Much less than in the lexicon. An army twice as large won 67% of the time in the battles with the
lexicon's numbers, but only 55% in the field battles from Wikipedia, 59% in sieges and 54% at sea, all else
being equal. Before 1500 the numbers cannot be right: the smaller army would have won 64% of the field battles. In a first version of
the table they made the predictions of hidden battles worse even with a small weight (log loss 0.638 instead of 0.618). That is
why they are left out.

**Do the two sources agree?** 773 battles are in both. In 701 they name the same winner and in 18 another one. In 28 Wikipedia
calls the battle undecided, and in 26 the comparison was not possible. Where they disagree, the battle counts as undecided,
except for 5 articles that tell of several fights, of which the lexicon means one.

**Were the winners read correctly?** A second program compared the nation that the result names with the nations on both
sides, in 13,233 battles. It found 59 doubtful ones, and one of them was wrong. 917 results name only a party, such as
"Government victory". The 367 of them that were not obvious were read one by one, and five were wrong. All six are corrected.
Other mistakes surely remain, in the articles and in the reading.

**Were the right people meant?** Every commander's battles were compared with the years of life, where these are known. In 17 battles
the link led to somebody else of the same name or to somebody already dead, for example to a living historian for a battle of
1779. In six the ruler named first was a child under 13. All are corrected, the children by counting the next one named, and two
battles got another year. A test makes sure that no ranked general leads a battle before the age of 13 or after death.

## How far to trust it

- **First place:** Napoleon, clearly. For 46 generals the whole 90% range lies above average, for nobody below.
- **Most of the list is close together.** 2,480 of 2,607 are within one win of average.
- **Wars with many articles help.** 34 of the 37 battles of Maurice of Nassau and 16 of the 30 of Mehmed the Conqueror are sieges, many of them small ones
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
