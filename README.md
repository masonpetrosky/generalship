# Generalship

**Who was the greatest general in history?** By our count, Napoleon, just ahead of Timur.

**[See the 498 greatest generals](https://masonpetrosky.github.io/generalship/greatest.html)**, or [the ranking of 2,645 by battles alone](https://masonpetrosky.github.io/generalship/ranking.html).
Every general has a page that says who that was, with all battles and the hardest wins.

See it differently? [Move the sliders](https://masonpetrosky.github.io/generalship/greatest.html#yours) and decide yourself how much battles, wars and lasting change count.

Caesar against Pompey, Grant against Lee: [the great rivals, and who came out ahead when they met](https://masonpetrosky.github.io/generalship/rivals.html).

Who was better? [Compare any two generals](https://masonpetrosky.github.io/generalship/compare.html).

Looking for Hannibal, Nelson or Rommel? [Why 24 famous generals are not higher](https://masonpetrosky.github.io/generalship/where-is-hannibal.html).

| Place | General | Why | Total | Battles | Wars | What changed |
|---:|---|---|---:|---:|---:|---:|
| 1 | Napoleon | Beat five coalitions and remade Europe, then lost it all in Russia, Spain and at Waterloo. | 78 | 9 | 8 | 9 |
| 2 | Timur (Tamerlane) | Never lost a war and shattered the Ottomans, the Golden Horde and Delhi, but built little that lasted. | 76 | 8 | 10 | 7 |
| 3 | Mehmed the Conqueror | Took Constantinople, ended Byzantium and made the Ottomans the great power of the Balkans. | 76 | 8 | 9 | 9 |
| 4 | Julius Caesar | Conquered Gaul, won the civil war and opened the way from republic to empire. | 76 | 7 | 10 | 10 |
| 5 | Prince Eugene of Savoy | Broke the Ottoman hold on Hungary and made Austria a great power. | 74 | 8 | 10 | 8 |
| 6 | Alexander the Great | Destroyed the Persian Empire in a few years and carried Greek rule as far as India. | 73 | 6 | 10 | 10 |
| 7 | Frederick the Great | Held out against three great powers and made Prussia one of them. | 73 | 8 | 8 | 8 |
| 8 | Ulysses S. Grant | Split the Confederacy at Vicksburg, then planned and won the war that kept the United States together. | 72 | 7 | 9 | 8 |
| 9 | Khalid ibn al-Walid | Broke Byzantine and Persian armies and opened the Near East to the Arab conquest. | 72 | 6 | 9 | 9 |
| 10 | Ahmad Shah Durrani | Founded Afghanistan and broke the Marathas at Panipat, but could not hold the Punjab. | 72 | 8 | 8 | 7 |
| 11 | Nurhaci | United the Jurchens and founded the power that would rule China for centuries. | 71 | 6 | 9 | 9 |
| 12 | Duke of Wellington | Drove the French out of Portugal and Spain and ended Napoleon’s rule at Waterloo. | 71 | 7 | 9 | 6 |
| 13 | Mustafa Kemal Atatürk | Beat the Greek invasion and founded modern Turkey out of a defeated empire. | 70 | 7 | 8 | 8 |
| 14 | Constantine the Great | Beat every rival and ruled the whole Roman Empire from a new capital. | 70 | 6 | 9 | 8 |
| 15 | Maurice of Nassau | Cleared the Spanish from the north of the Netherlands, and Europe copied his drill. | 70 | 8 | 7 | 8 |
| 16 | Georgy Zhukov | Stopped the Germans at Moscow and led the way to Berlin. | 70 | 6 | 9 | 8 |
| 17 | Nader Shah | Saved Persia from collapse and sacked Delhi, but his empire fell apart when he died. | 70 | 8 | 9 | 4 |
| 18 | Yi Sun-sin | Cut the Japanese supply lines at sea and so saved Korea. | 70 | 8 | 7 | 6 |
| 19 | Selim the Grim | Conquered Syria and Egypt in two years and so doubled the Ottoman Empire. | 69 | 5 | 10 | 9 |
| 20 | Alexander Suvorov | Won wherever he was sent, against Ottomans, Poles and French, though Italy was soon lost again. | 69 | 7 | 8 | 6 |
| 21 | Gustavus Adolphus of Sweden | Saved the Protestant side in Germany and showed Europe a new way to fight. | 69 | 6 | 8 | 8 |
| 22 | Murad II | Beat two crusades and put the Ottoman state back together after civil wars. | 68 | 7 | 7 | 6 |
| 23 | Cyrus the Great | Conquered Media, Lydia and Babylon and built the largest empire the world had seen. | 68 | 4 | 10 | 10 |
| 24 | Cao Cao | Conquered northern China and laid the ground for the Wei state, but lost the south at Red Cliffs. | 67 | 6 | 8 | 7 |
| 25 | Genghis Khan | United the Mongols and built the army that conquered the largest land empire in history. | 67 | 3 | 10 | 10 |

Both lists are also here as files: [the greatest](artifacts/greatest-generals.md) ([CSV](artifacts/greatest-generals.csv)) and
[the ranking by battles](artifacts/ranking.md) ([CSV](artifacts/ranking.csv)). The website also ranks field battles, sieges and sea battles by themselves.

## How it works

Three things count, each from −10 to 10:

- **Battles (40%):** how much better somebody did in battle than expected. This is the ranking by battles, explained below.
- **Wars (35%):** whether the wars this person ran were won, and against what odds.
- **What changed (25%):** how large the effect was and how long it lasted, not whether it was good.

The last two are judgements. The [scale](docs/greatest-generals-v1.md) asks about the odds as well, so losing to a much stronger enemy costs less. It was written first. Then two separate Claude agents graded everybody
without seeing each other's grades. Where they were far apart, the case was looked at once more.
[All the grades](data/world/grades-v2.json) are here to argue with.

### The ranking by battles

Napoleon won 69 of 83 battles. With the same armies, the same country and the same enemies, an average general
would have won about 39 of them. Large battles and crushing victories count for more, and some
of the difference was probably luck, which we take off. That leaves a score of +49.4. A computer
model works out what an average general would have done from the size of the armies, who was besieging whom, how strong
each country was at the time, and who the opponent was. If you know baseball, this is the idea behind wins above
replacement, except that we compare with an average general.

Three things to know before you argue with this ranking:

- For 41% of the battles we found no size for at least one army, so we guessed it. The website marks these guesses with “about”.
- It counts battles only. Conquests, planning, supply and the art of avoiding a battle do not show up here.
- An army counts as good only if it did well under other generals before or during somebody’s career. What it won later under the heirs does not count against its founder.

[How it works](https://masonpetrosky.github.io/generalship/how-it-works.html) says more in plain words. [The method and its tests](docs/world-ranking-v1.md) are for
people who want the details.

## Where the battles come from

Most battles come from the tables in Wikipedia’s articles, and 985 from a war lexicon that Gaston Bodart published in
1908. The idea came from [Ethan Arsht’s ranking](https://github.com/ethanarsht/military_rankings) of 2017. We did not use his data, code or scores, only the names of his
generals, to make sure that nobody is missing.

This is a project for fun. AI collected the battles and wrote most of the descriptions. There will be mistakes, and
[corrections are welcome](https://github.com/masonpetrosky/generalship/issues).

## Older and deeper studies

Before the big list there were smaller studies with carefully checked numbers: 995 battles from Bodart’s lexicon, the American
Civil War and the Napoleonic Wars. They are in the [research notes](docs/research-overview.md).

## Run it

Python 3.11 or newer, nothing else to install. From the main folder:

```sh
python3 -m generalship site                        # build the website in _site/
python3 -m generalship.world_ranking               # check the saved ranking against the battles
python3 -m generalship.world_ranking --run --write # work out the ranking again (a few minutes)
make check                                         # all tests
make hooks                                         # test a clean copy before every push (needs Python 3.11 and 3.15)
make reproduce                                     # rebuild every saved report
```

## More

- [Roadmap](docs/roadmap.md), [research log](docs/research-log.md) and [sources](docs/sources.md)
- [Methodology](docs/methodology.md), [evidence contract](docs/evidence-contract.md) and [feature admission](docs/feature-admission.md) of the older studies

The code is under the MIT licence. The sources keep their own terms: Wikipedia’s battle tables are used under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ([NOTICE](NOTICE.md)).
