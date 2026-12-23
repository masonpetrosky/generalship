# Generalship

**Who was the greatest general in history?** We asked the battles, 14,803 of them, from 1457 BC to 2017.
By our count the answer is Napoleon.

**[See the ranking of 2,607 generals](https://masonpetrosky.github.io/generalship/)**. Every general has a page that says who that was,
with all battles and the hardest wins.

| Place | General | Who was that? | Wins above average | Won–lost–undecided | Years |
|---:|---|---|---:|:---:|---|
| 1 | Napoleon | French emperor who beat almost every army in Europe | +26.5 | 70–11–3 | 1793–1815 |
| 2 | Maurice of Nassau | Dutch prince who turned the rebel army into one of the best in Europe | +8.6 | 32–5–0 | 1586–1624 |
| 3 | Mehmed the Conqueror | Ottoman sultan who took Constantinople at the age of 21 | +8.1 | 26–3–1 | 1453–1478 |
| 4 | Hannibal | Carthaginian general who crossed the Alps and nearly broke Rome | +5.9 | 15–9–3 | 219 BC–190 BC |
| 5 | Duke of Wellington | British general who drove the French out of Spain and won at Waterloo | +5.7 | 36–4–4 | 1799–1815 |
| 6 | Nathan Bedford Forrest | Confederate cavalry general known for fast, aggressive raids | +5.1 | 15–2–0 | 1861–1865 |
| 7 | Alexander Suvorov | Russian general who never lost a major battle | +4.9 | 22–1–0 | 1769–1799 |
| 8 | Timur (Tamerlane) | Conqueror from Central Asia, brilliant and extremely brutal | +4.9 | 20–0–0 | 1379–1403 |
| 9 | Robert E. Lee | Commander of the most powerful Confederate army in the American Civil War | +4.7 | 11–12–8 | 1861–1865 |
| 10 | Ahmad Shah Durrani | Afghan ruler who founded modern Afghanistan | +4.4 | 17–3–1 | 1748–1764 |
| 11 | Alexander Farnese, Duke of Parma | Italian general who won back the southern Netherlands for Spain | +4.4 | 17–3–0 | 1579–1592 |
| 12 | Nader Shah | Persian shah who rebuilt Iran’s power and invaded India | +4.4 | 21–3–1 | 1727–1745 |
| 13 | Julius Caesar | Roman general who conquered Gaul and then took over Rome | +4.2 | 21–3–0 | 58 BC–45 BC |
| 14 | Prince Eugene of Savoy | Austria’s greatest general in the wars against the Ottomans and Louis XIV | +3.8 | 15–2–2 | 1691–1717 |
| 15 | Charles XII of Sweden | Warrior king who fought Russia, Poland and Denmark at once | +3.7 | 20–5–1 | 1700–1718 |
| 16 | Murad II | Ottoman sultan who beat the crusaders at Varna | +3.6 | 13–3–1 | 1422–1450 |
| 17 | Mustafa Kemal Atatürk | Turkish field marshal who founded modern Turkey | +3.6 | 11–5–2 | 1911–1922 |
| 18 | J. E. B. Stuart | Lee’s cavalry commander and scout in the American Civil War | +3.6 | 9–4–9 | 1861–1864 |
| 19 | Belisarius | Byzantine general who won back North Africa and Italy for the empire | +3.4 | 13–2–1 | 528–559 |
| 20 | P. G. T. Beauregard | Confederate general who fired the first shots of the American Civil War | +3.3 | 11–2–3 | 1861–1864 |
| 21 | Gustavus Adolphus of Sweden | Swedish king who changed the course of the Thirty Years’ War | +3.3 | 17–4–1 | 1611–1632 |
| 22 | Joachim Murat | Napoleon’s dashing cavalry leader, later King of Naples | +3.3 | 14–6–1 | 1805–1815 |
| 23 | Ibrahim Pasha of Egypt | Egyptian general who beat the Ottoman sultan’s armies | +3.2 | 17–3–0 | 1817–1839 |
| 24 | Toyotomi Hideyoshi | Peasant’s son who became the ruler of all Japan | +3.1 | 15–0–1 | 1578–1590 |
| 25 | Stephen the Great of Moldavia | Prince who defended Moldavia against Ottomans, Hungarians and Poles | +3.1 | 15–1–1 | 1467–1502 |

[The full list](artifacts/ranking.md) is also here as a file ([CSV](artifacts/ranking.csv)).

## How it works

Napoleon won 70 of 84 battles. With the same armies, the same country and the same enemies, an average general
would have won about 41 of them. Some of the difference was probably luck, so the score is a bit lower: +26.5. A computer
model works out what an average general would have done from the size of the armies, how strong each country was at the
time, and who the opponent was. If you know baseball, this is the idea behind wins above replacement, except that we
compare with an average general.

Three things to know before you argue with the list:

- Most scores are close together. 2,480 of the 2,607 generals are within one win of average, so places in the middle mean little.
- It counts battles. Planning, supply and the art of avoiding a battle do not show up.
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
make reproduce                                     # rebuild every saved report
```

## More

- [Roadmap](docs/roadmap.md), [research log](docs/research-log.md) and [sources](docs/sources.md)
- [Methodology](docs/methodology.md), [evidence contract](docs/evidence-contract.md) and [feature admission](docs/feature-admission.md) of the older studies

The code is under the MIT licence. The sources keep their own terms: Wikipedia’s battle tables are used under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ([NOTICE](NOTICE.md)).
