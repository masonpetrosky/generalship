# Generalship

**Who was the greatest general in history?** By our count, Julius Caesar, a hair ahead of Napoleon.

**[See the 497 greatest generals](https://masonpetrosky.github.io/generalship/greatest.html)**, or [the ranking of 2,664 by battles alone](https://masonpetrosky.github.io/generalship/ranking.html).
Every general has a page that says who that was, with all battles and the hardest wins.

Looking for Hannibal, Nelson or Rommel? [Why 24 famous generals are not higher](https://masonpetrosky.github.io/generalship/where-is-hannibal.html).

| Place | General | Why | Total | Battles | Wars | What changed |
|---:|---|---|---:|---:|---:|---:|
| 1 | Julius Caesar | Conquered Gaul, won the civil war and opened the way from republic to empire. | 75 | 7 | 10 | 10 |
| 2 | Napoleon | Beat five coalitions and remade Europe, then lost it all in Russia, Spain and at Waterloo. | 75 | 9 | 8 | 7 |
| 3 | Mehmed the Conqueror | Took Constantinople, ended Byzantium and made the Ottomans the great power of the Balkans. | 74 | 8 | 9 | 9 |
| 4 | Timur (Tamerlane) | Never lost a war and shattered the Ottomans, the Golden Horde and Delhi, but built little that lasted. | 72 | 8 | 9 | 6 |
| 5 | Ulysses S. Grant | Split the Confederacy at Vicksburg, then planned and won the war that kept the United States together. | 72 | 7 | 9 | 8 |
| 6 | Frederick the Great | Held out against three great powers and made Prussia one of them. | 72 | 8 | 8 | 8 |
| 7 | Mustafa Kemal Atatürk | Beat the Greek invasion and founded modern Turkey out of a defeated empire. | 72 | 7 | 9 | 9 |
| 8 | Alexander the Great | Destroyed the Persian Empire in a few years and carried Greek rule as far as India. | 71 | 6 | 10 | 10 |
| 9 | Khalid ibn al-Walid | Broke Byzantine and Persian armies and opened the Near East to the Arab conquest. | 71 | 6 | 9 | 9 |
| 10 | Prince Eugene of Savoy | Broke the Ottoman hold on Hungary and made Austria a great power. | 71 | 8 | 8 | 7 |
| 11 | Yi Sun-sin | Cut the Japanese supply lines at sea and so saved Korea. | 71 | 8 | 8 | 7 |
| 12 | Duke of Wellington | Drove the French out of Portugal and Spain and ended Napoleon’s rule at Waterloo. | 70 | 7 | 9 | 7 |
| 13 | Georgy Zhukov | Stopped the Germans at Moscow and led the way to Berlin. | 70 | 6 | 9 | 8 |
| 14 | Ahmad Shah Durrani | Founded Afghanistan and broke the Marathas at Panipat, but could not hold the Punjab. | 70 | 8 | 8 | 7 |
| 15 | Nader Shah | Saved Persia from collapse and sacked Delhi, but his empire fell apart when he died. | 69 | 8 | 9 | 4 |
| 16 | Constantine the Great | Beat every rival and ruled the whole Roman Empire from a new capital. | 69 | 6 | 9 | 8 |
| 17 | Nurhaci | United the Jurchens and founded the power that would rule China for centuries. | 68 | 6 | 8 | 9 |
| 18 | Maurice of Nassau | Cleared the Spanish from the north of the Netherlands, and Europe copied his drill. | 68 | 8 | 6 | 7 |
| 19 | Gustavus Adolphus of Sweden | Saved the Protestant side in Germany and showed Europe a new way to fight. | 68 | 6 | 8 | 8 |
| 20 | Selim the Grim | Conquered Syria and Egypt in two years and so doubled the Ottoman Empire. | 67 | 5 | 10 | 9 |
| 21 | Muhammad | United Arabia, and the state he founded went on to conquer the Near East. | 67 | 5 | 9 | 10 |
| 22 | Cao Cao | Conquered northern China and laid the ground for the Wei state, but lost the south at Red Cliffs. | 67 | 7 | 7 | 7 |
| 23 | Murad II | Beat two crusades and put the Ottoman state back together after civil wars. | 67 | 7 | 7 | 5 |
| 24 | Cyrus the Great | Conquered Media, Lydia and Babylon and built the largest empire the world had seen. | 66 | 4 | 10 | 10 |
| 25 | Alexander Suvorov | Won wherever he was sent, against Ottomans, Poles and French, though Italy was soon lost again. | 66 | 7 | 7 | 5 |

Both lists are also here as files: [the greatest](artifacts/greatest-generals.md) ([CSV](artifacts/greatest-generals.csv)) and
[the ranking by battles](artifacts/ranking.md) ([CSV](artifacts/ranking.csv)). The website also ranks field battles, sieges and sea battles by themselves.

## How it works

Three things count, each from −10 to 10:

- **Battles (40%):** how much better somebody did in battle than expected. This is the ranking by battles, explained below.
- **Wars (35%):** whether the wars this person ran were won, and against what enemies.
- **What changed (25%):** how large the effect was and how long it lasted, not whether it was good.

The last two are judgements. The [scale](docs/greatest-generals-v1.md) was written first. Then Claude graded everybody, and separate Claude agents graded the same
people again without seeing those grades. Where they were far apart, the case was looked at once more.
[All the grades](data/world/grades-v1.json) are here to argue with.

### The ranking by battles

Napoleon won 69 of 83 battles. With the same armies, the same country and the same enemies, an average general
would have won about 39 of them. Large battles and crushing victories count for more, and some
of the difference was probably luck, which we take off. That leaves a score of +48.8. A computer
model works out what an average general would have done from the size of the armies, who was besieging whom, how strong
each country was at the time, and who the opponent was. If you know baseball, this is the idea behind wins above
replacement, except that we compare with an average general.

Three things to know before you argue with this ranking:

- For 40% of the battles we found no size for at least one army, so we guessed it. The website marks these guesses with “about”.
- It counts battles only. Conquests, planning, supply and the art of avoiding a battle do not show up here.
- An army counts as good only if it did well under other generals before or during somebody’s career. What it won later under the heirs does not count against its founder.

[How it works](https://masonpetrosky.github.io/generalship/how-it-works.html) says more in plain words. [The method and its tests](docs/world-ranking-v1.md) are for
people who want the details.

## Where the battles come from

Most battles come from the tables in Wikipedia’s articles, and 991 from a war lexicon that Gaston Bodart published in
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
