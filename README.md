# Generalship

**Who was the greatest general in history?** We asked the battles, 14,792 of them, from 1457 BC to 2017.
By our count the answer is Napoleon.

**[See the ranking of 2,652 generals](https://masonpetrosky.github.io/generalship/)**. Every general has a page that says who that was,
with all battles and the hardest wins.

| Place | General | Who was that? | Wins above average | Won–lost–undecided | Years |
|---:|---|---|---:|:---:|---|
| 1 | Napoleon | French emperor who beat almost every army in Europe | +23.8 | 71–11–3 | 1793–1815 |
| 2 | Maurice of Nassau | Dutch prince who turned the rebel army into one of the best in Europe | +6.5 | 32–4–0 | 1586–1624 |
| 3 | Mehmed the Conqueror | Ottoman sultan who took Constantinople at the age of 21 | +5.9 | 26–3–1 | 1453–1478 |
| 4 | Hannibal | Carthaginian general who crossed the Alps and nearly broke Rome | +5.4 | 15–9–3 | 219 BC–190 BC |
| 5 | Nathan Bedford Forrest | Confederate cavalry general known for fast, aggressive raids | +4.8 | 15–2–0 | 1861–1865 |
| 6 | Alexander Suvorov | Russian general who never lost a major battle | +4.4 | 21–1–0 | 1769–1799 |
| 7 | Duke of Wellington | British general who drove the French out of Spain and won at Waterloo | +4.1 | 33–5–4 | 1799–1815 |
| 8 | Robert E. Lee | Commander of the most powerful Confederate army in the American Civil War | +3.8 | 10–12–8 | 1861–1865 |
| 9 | Nader Shah | Persian shah who rebuilt Iran’s power and invaded India | +3.6 | 21–3–1 | 1727–1745 |
| 10 | P. G. T. Beauregard | Confederate general who fired the first shots of the American Civil War | +3.4 | 11–3–3 | 1861–1864 |
| 11 | Julius Caesar | Roman general who conquered Gaul and then took over Rome | +3.4 | 21–3–0 | 58 BC–45 BC |
| 12 | Ahmad Shah Durrani | Afghan ruler who founded modern Afghanistan | +3.4 | 17–3–1 | 1748–1764 |
| 13 | Prince Eugene of Savoy | Austria’s greatest general in the wars against the Ottomans and Louis XIV | +3.3 | 15–3–2 | 1690–1717 |
| 14 | Charles XII of Sweden | Warrior king who fought Russia, Poland and Denmark at once | +3.3 | 20–5–1 | 1700–1718 |
| 15 | J. E. B. Stuart | Lee’s cavalry commander and scout in the American Civil War | +3.2 | 9–4–9 | 1861–1864 |
| 16 | Mustafa Kemal Atatürk | Turkish field marshal who founded modern Turkey | +3.0 | 10–4–2 | 1911–1922 |
| 17 | Ibrahim Pasha of Egypt | Egyptian general who beat the Ottoman sultan’s armies | +3.0 | 17–3–0 | 1817–1839 |
| 18 | Timur (Tamerlane) | Conqueror from Central Asia, brilliant and extremely brutal | +3.0 | 20–1–0 | 1365–1403 |
| 19 | Jean Victor Moreau | French general who won at Hohenlinden and became Napoleon’s rival | +2.9 | 16–5–0 | 1794–1800 |
| 20 | Murad II | Ottoman sultan who beat the crusaders at Varna | +2.8 | 13–3–1 | 1422–1450 |
| 21 | Frederick the Great | Prussian king who held out against half of Europe | +2.7 | 17–5–1 | 1741–1762 |
| 22 | Joachim Murat | Napoleon’s dashing cavalry leader, later King of Naples | +2.7 | 15–6–1 | 1805–1815 |
| 23 | Gustavus Adolphus of Sweden | Swedish king who changed the course of the Thirty Years’ War | +2.6 | 17–4–1 | 1611–1632 |
| 24 | Skanderbeg | Albanian leader who held off the Ottomans for 25 years | +2.6 | 17–2–0 | 1443–1466 |
| 25 | Ulysses S. Grant | Union general who won the American Civil War, later U.S. president | +2.6 | 14–2–5 | 1861–1865 |

The website also ranks field battles, sieges and sea battles by themselves. [The full list](artifacts/ranking.md) is also here as a file ([CSV](artifacts/ranking.csv)).

## How it works

Napoleon won 71 of 85 battles. With the same armies, the same country and the same enemies, an average general
would have won about 44 of them. Some of the difference was probably luck, so the score is a bit lower: +23.8. A computer
model works out what an average general would have done from the size of the armies, who was besieging whom, how strong
each country was at the time, and who the opponent was. If you know baseball, this is the idea behind wins above
replacement, except that we compare with an average general.

Three things to know before you argue with the list:

- Most scores are close together. 2,557 of the 2,652 generals are within one win of average, so places in the middle mean little.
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
make hooks                                         # test a clean copy before every push (needs Python 3.11 and 3.15)
make reproduce                                     # rebuild every saved report
```

## More

- [Roadmap](docs/roadmap.md), [research log](docs/research-log.md) and [sources](docs/sources.md)
- [Methodology](docs/methodology.md), [evidence contract](docs/evidence-contract.md) and [feature admission](docs/feature-admission.md) of the older studies

The code is under the MIT licence. The sources keep their own terms: Wikipedia’s battle tables are used under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ([NOTICE](NOTICE.md)).
