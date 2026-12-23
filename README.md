# Generalship

**Who was the greatest general in history?** We asked the battles, 14,792 of them, from 1457 BC to 2017.
By our count the answer is Napoleon.

**[See the ranking of 2,652 generals](https://masonpetrosky.github.io/generalship/)**. Every general has a page that says who that was,
with all battles and the hardest wins.

| Place | General | Who was that? | Score | Won–lost–undecided | Years |
|---:|---|---|---:|:---:|---|
| 1 | Napoleon | French emperor who beat almost every army in Europe | +37.5 | 71–11–3 | 1793–1815 |
| 2 | Mehmed the Conqueror | Ottoman sultan who took Constantinople at the age of 21 | +9.5 | 26–3–1 | 1453–1478 |
| 3 | Robert E. Lee | Commander of the most powerful Confederate army in the American Civil War | +6.8 | 10–12–8 | 1861–1865 |
| 4 | Maurice of Nassau | Dutch prince who turned the rebel army into one of the best in Europe | +6.2 | 32–4–0 | 1586–1624 |
| 5 | Duke of Wellington | British general who drove the French out of Spain and won at Waterloo | +5.9 | 33–5–4 | 1799–1815 |
| 6 | Nader Shah | Persian shah who rebuilt Iran’s power and invaded India | +5.8 | 21–3–1 | 1727–1745 |
| 7 | Hannibal | Carthaginian general who crossed the Alps and nearly broke Rome | +5.5 | 15–9–3 | 219 BC–190 BC |
| 8 | Prince Eugene of Savoy | Austria’s greatest general in the wars against the Ottomans and Louis XIV | +5.4 | 15–3–2 | 1690–1717 |
| 9 | Alexander Suvorov | Russian general who never lost a major battle | +5.1 | 21–1–0 | 1769–1799 |
| 10 | Timur (Tamerlane) | Conqueror from Central Asia, brilliant and extremely brutal | +4.8 | 20–1–0 | 1365–1403 |
| 11 | Ahmad Shah Durrani | Afghan ruler who founded modern Afghanistan | +4.8 | 17–3–1 | 1748–1764 |
| 12 | Jean Victor Moreau | French general who won at Hohenlinden and became Napoleon’s rival | +4.7 | 16–5–0 | 1794–1800 |
| 13 | Ulysses S. Grant | Union general who won the American Civil War, later U.S. president | +4.7 | 14–2–5 | 1861–1865 |
| 14 | Frederick the Great | Prussian king who held out against half of Europe | +4.6 | 17–5–1 | 1741–1762 |
| 15 | P. G. T. Beauregard | Confederate general who fired the first shots of the American Civil War | +4.5 | 11–3–3 | 1861–1864 |
| 16 | Nathan Bedford Forrest | Confederate cavalry general known for fast, aggressive raids | +4.2 | 15–3–0 | 1861–1865 |
| 17 | Murad II | Ottoman sultan who beat the crusaders at Varna | +4.2 | 13–3–1 | 1422–1450 |
| 18 | Walter Model | German field marshal whom Hitler sent wherever the front was breaking | +4.2 | 8–8–0 | 1942–1945 |
| 19 | Julius Caesar | Roman general who conquered Gaul and then took over Rome | +4.2 | 21–3–0 | 58 BC–45 BC |
| 20 | Ibrahim Pasha of Egypt | Egyptian general who beat the Ottoman sultan’s armies | +4.2 | 17–3–0 | 1817–1839 |
| 21 | Stephen the Great of Moldavia | Prince who defended Moldavia against Ottomans, Hungarians and Poles | +3.6 | 15–1–1 | 1467–1502 |
| 22 | Mustafa Kemal Atatürk | Turkish field marshal who founded modern Turkey | +3.6 | 10–4–2 | 1911–1922 |
| 23 | J. E. B. Stuart | Lee’s cavalry commander and scout in the American Civil War | +3.5 | 9–4–9 | 1861–1864 |
| 24 | Charles XII of Sweden | Warrior king who fought Russia, Poland and Denmark at once | +3.5 | 20–5–1 | 1700–1718 |
| 25 | Yi Sun-sin | Korean admiral who beat the Japanese navy again and again | +3.5 | 11–0–0 | 1592–1598 |

The website also ranks field battles, sieges and sea battles by themselves. [The full list](artifacts/ranking.md) is also here as a file ([CSV](artifacts/ranking.csv)).

## How it works

Napoleon won 71 of 85 battles. With the same armies, the same country and the same enemies, an average general
would have won about 45 of them. Large battles count for more, up to twice as much as a middling one of the same age, and some
of the difference was probably luck, which we take off. That leaves a score of +37.5. A computer
model works out what an average general would have done from the size of the armies, who was besieging whom, how strong
each country was at the time, and who the opponent was. If you know baseball, this is the idea behind wins above
replacement, except that we compare with an average general.

Four things to know before you argue with the list:

- Most scores are close together. 2,507 of the 2,652 generals are within one win of average, so places in the middle mean little.
  The full list gives the range of places each one could just as well have.
- For 40% of the battles we found no size for at least one army, so we guessed it. The website marks these guesses with “about”.
- It counts battles. Conquests, planning, supply and the art of avoiding a battle do not show up.
- A general who led nearly all battles of a country shares the credit with its army, because nobody can tell the two apart.

[How the ranking works](https://masonpetrosky.github.io/generalship/how-it-works.html) says more in plain words. [The method and its tests](docs/world-ranking-v1.md) are for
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
