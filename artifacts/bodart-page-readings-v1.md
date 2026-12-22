# Bodart's land battles of 1716–1748, 1764–1791 and 1816–1905, read from the pages

All 293 land battles Bodart prints for these years are now read from the page scans. **129 battles that the current ratings (v6) miss are ready for the next version**, and 16 more if mixed kinds of battle are let in. 21 battles already in v6 have a wrong troop number.

No rating model was fitted here, and v6 is unchanged. The work is primary-verified: the agent that read the pages also checked them, and nobody else has reviewed it.

## Counts by period

| Period | Battles read | Already in v6 | New and ready | New, mixed kind | New, not usable |
|---|---:|---:|---:|---:|---:|
| 1716–1748 | 45 | 11 | 25 | 4 | 5 |
| 1764–1791 | 25 | 8 | 9 | 3 | 5 |
| 1816–1904 | 221 | 108 | 93 | 9 | 11 |
| 1905 | 2 | 0 | 2 | 0 | 0 |
| Total | 293 | 127 | 129 | 16 | 21 |

- **Ready** means Bodart prints a winner, one commander and a troop total for each side, and calls it simply a `SCHLACHT`, `TREFFEN`, `GEFECHT` or `REITERGEFECHT`. This is the entry rule of the first ratings list. 41 of the 129 were already on v6's [list of battles it missed](../data/bodart/ratings-v6/left-out.json).
- **Mixed kind** means the heading adds another word, such as `ÜBERFALL` (surprise attack) or `KAPITULATION`. The first list refused these. The two lists read from the pages for 1618–1697 took them, so v6 has three.
- **Where the 293 come from:** the machine table lists 268 battles for the three periods. The other 25 are 11 whose year it misread or lost, 11 whose heading starts with another word, Francavilla 1719, which it missed, and the 2 battles of 1905 that close the Russo-Japanese War on p. 599.

## Battles already in v6

v6 has 127 of these battles, all in the right year. It had 12 of them with checked troop numbers, and this reading agrees with all 12. Of the other 115, 21 are wrong:

| Battle | Winner in v6 | Winner on the page | Loser in v6 | Loser on the page |
|---|---:|---:|---:|---:|
| Kainly 1829 | 19,000 | 19,000 | 86,000 | **35,000** |
| Iganie 1831 | 28,000 | **22,000** | 24,000 | 24,000 |
| Mortara 1849 | 18,000 | **16,000** | 24,000 | 24,000 |
| Pered 1849 | 30,000 | 30,000 | 80,000 | **20,000** |
| Komorn 1849 (11./7.) | 84,000 | **34,000** | 40,000 | 40,000 |
| Temesvár 1849 | 87,000 | **37,000** | 45,000 | 45,000 |
| Capua 1860 | 18,000 | 18,000 | 88,000 | **38,000** |
| Corinth 1862 | 85,000 | **25,000** | 28,000 | **22,000** |
| Ober-Selk und Jagel 1864 | 6,000 | **5,000** | 5,000 | 5,000 |
| Resaca 1864 | 98,000 | **93,000** | 52,000 | 52,000 |
| Podol 1866 | 10,000 | 10,000 | 28,000 | **23,000** |
| Spicheren 1870 | 85,000 | **35,000** | 28,000 | 28,000 |
| Saint-Quentin 1871 | 83,000 | **33,000** | 47,000 | 47,000 |
| Trstenik 1877 | 22,000 | 22,000 | 82,000 | **32,000** |
| Mečka 1877 | 70,000 | 70,000 | 86,000 | **35,000** |
| Slivnica 1885 | 32,000 | 32,000 | 80,000 | **30,000** |
| Dundee 1899 | 4,600 | **4,500** | 1,600 | **1,500** |
| Graspan 1899 | 8,500 | 8,500 | 2,600 | **2,500** |
| Maggersfontein 1899 | 4,000 | 4,000 | 11,600 | **11,500** |
| Colenso 1899 | 5,600 | **5,500** | 13,500 | 13,500 |
| Kintschou 1904 | 40,000 | 40,000 | 18,000 | **13,000** |

- **One battle should leave.** For Mentana 1867, Bodart names two commanders on the winning side.
- **One is a mixed kind.** Velletri 1744 (11./8.) is headed `MISSGLÜCKTER ÜBERFALL / TREFFEN`; the machine read only `TREFFEN`.
- **Names:** 60 of the 254 commander names in v6's list for these battles have misread or stray letters. The table has the printed names.
- **Losses:** v6 has losses for 1 of its 127 battles here. The pages give both sides' losses for 125 of them, and for 125 of the 129 new ones.
- **Every change:** [this file](bodart-page-readings-v1-v6-changes.csv) lists the old and new value of each place, commander, troop number and loss that the pages change in v6: 101 corrected, 250 filled in, and 45 where only spaces or punctuation differ. Bodart's errata are applied.
- **Left-out list:** 41 of its 66 battles fall in these years, and the pages confirm that v6 should have had all 41. They also confirm 3 of the 12 battles it rightly refused for two commanders: Martineštie 1789, Alma 1854, Inkerman 1854.
- **Named only by office:** Pascha von Travnik (Ostrovica 1737, not in v6); Seraskier von Widdin (Boileštie 1828, in v6); Pascha von Aleppo (Homs 1832, in v6).

## Corrections to the machine table

The [machine table](bodart-bulk-v1.md) has 292 of these battles. The pages change 500 of its values, and [this file lists every change](bodart-page-readings-v1-corrections.csv).

| Field | Misread | Left blank |
|---|---:|---:|
| Year | 6 | 10 |
| Date | 46 | 1 |
| Kind of battle | 2 | 0 |
| Place | 54 | 0 |
| Commander | 158 | 41 |
| Troop number | 49 | 133 |

A place or commander counts as misread when any letter differs, so most of those are small slips. The machine never swapped winner and loser.

**Years**

| Battle | Machine | Page |
|---|---:|---:|
| Piacenza (p. 208) | blank | 1746 |
| Choczim (p. 250) | blank | 1769 |
| Popesci (p. 253) | blank | 1771 |
| Homs (p. 499) | 1882 | 1832 |
| Schleswig (p. 502) | blank | 1848 |
| Hegyes (p. 509) | blank | 1849 |
| Oltenitza (p. 513) | 1858 | 1853 |
| Magenta (p. 519) | 1869 | 1859 |
| Chickahominy (p. 525) | blank | 1862 |
| Boonsborough (p. 527) | blank | 1862 |
| Winchester (p. 531) | blank | 1863 |
| Gettysburg (p. 532) | 1803 | 1863 |
| Oeversee (p. 534) | blank | 1864 |
| Middletown (p. 539) | 1804 | 1864 |
| Bentonville (p. 541) | 1866 | 1865 |
| Sandepu (p. 599) | blank | 1905 |

**Kinds of battle**

- Velletri 1744: `TREFFEN` → `MISSGLÜCKTER ÜBERFALL / TREFFEN`
- Friedrichstadt 1850: `TREFFEN / BESTÜRMUNG` → `TREFFEN / VERGEBLICHE BESTÜRMUNG`

**Troop numbers.** 23 of the 49 misread numbers are in the v6 table above. These are the other 26:

| Battle | Side | Machine | Page |
|---|---|---:|---:|
| Dettingen 1743 | loser | 28,000 | 26,000 |
| Achaltzikh 1828 | loser | 80,000 | 20,000 |
| Pastrengo 1848 | winner | 26,000 | 25,000 |
| Vicenza 1848 | winner | 81,000 | 31,000 |
| Custozza 1848 | winner | 65,000 | 55,000 |
| Nagy-Sárló 1849 | loser | 16,000 | 15,000 |
| Schäßburg 1849 | winner | 18,000 | 12,000 |
| Alma 1854 | winner | 66,000 | 65,000 |
| Alma 1854 | loser | 85,000 | 35,000 |
| Balaklawa 1854 | loser | 20,000 | 29,000 |
| Inkerman 1854 | winner | 64,000 | 54,000 |
| Inkerman 1854 | loser | 66,000 | 56,000 |
| Castelfidardo 1860 | winner | 90,000 | 30,000 |
| Chickahominy 1862 | winner | 4,000 | 94,000 |
| Arkansas Post 1863 | winner | 28,000 | 26,000 |
| Champion's Hill 1863 | winner | 80,000 | 30,000 |
| Oeversee 1864 | winner | 6,500 | 5,500 |
| Orléans 1870 (11./10.) | winner | 80,000 | 30,000 |
| Plewna 1877 (6.—12./9.) | winner | 85,000 | 35,000 |
| Elandslaagte 1899 | winner | 8,400 | 3,400 |
| Belmont 1899 | loser | 1,600 | 1,500 |
| Stormberg 1899 | winner | 1,600 | 1,500 |
| Stormberg 1899 | loser | 3,600 | 3,500 |
| Spion-Kop 1900 | winner | 460 | 450 |
| Liao-jang 1904 | winner | 136,000 | 135,000 |
| Liao-jang 1904 | loser | 160,000 | 150,000 |

**Places**

Quistello und San Benedetto (4) → Quistello und San Benedetto; Coni (= Madonna delFOlmo) → Coni (= Madonna dell'Olmo); # bei Bassignana → Bassignana; Kagul (2 ) → Kagul; Dubica (6 ) → Dubica; Foksani → Fokšani; Martinestie → Martineštie; Boilestie → Boileštie; Detnbe Wielkie → Dembe Wielkie; Horns → Homs; Koniah → Koniah (Ikonium); Sona 4 → Sona; Sotnmacatnpagna (Staffalo) i → Sommacampagna (Staffalo); Moör → Moór; Käpolna → Kápolna; Nagy-Särlö → Nagy-Sárló; Komorn (Acs) → Komorn (Ács); Schäßburg (Segcsvar) → Schäßburg (Segesvár); Puszta Herkai → Puszta Herkal; Groß -Scheuem → Groß-Scheuern; Temesvär → Temesvár; Cetatea → Četatea; Bull -Run (4) → Bull-Run (Manassas-Junction); Seven Pines → Seven Pines (Fair-Oaks, White-Oak-Swamp); Chickahominy (!.) → Chickahominy (Mechanicsville, Gaine's Mill, Cold Harbor, Malvern Hill); Bull -Run → Bull-Run (Manassas-Junction); Antietam → Antietam (Sharpsburg); Arkansas Post → Arkansas Post (Fort Hindman); Peach - Tree - Creek → Peach-Tree-Creek (Atlanta); Jicin (Gitschin) → Jičin (Gitschin); Mars -la- Tour (Rezonville, Vionville) → Mars-la-Tour (Rézonville, Vionville); Gravelotte → Gravelotte (Saint-Privat, Amanvillers); Chätillon (Petit -Bicetre) •ff → Châtillon (Petit-Bicêtre); Chevilly (0.) → Chevilly; Orleans → Orléans; Villepion (6 ) → Villepion; Orleans → Orléans; Azay-Mazangg → Azay-Mazangé; H6ricourt (an der Lisaine, Beifort) → Héricourt (an der Lisaine, Belfort); Seidekian → Seidekian (Halijas); Plewna tStadt in Bulgarien, 40 km südwestl. von Nikopolis) → Plewna; Baschkadauklar → Baschkadauklar (am Kisil-Tepe); Lovta → Lovča; Kaceljewo - Abiava → Kačeljewo-Ablava; Öairkioj ( 9) → Čairkioj; Vizinkiöi → Vizinkiöi (am Aladscha-Dagh); Mecka → Mečka; Schfcnevo (Onucurtu) → Schěnevo (Onučurtu); Placilla (Vina-dcl-Mar) → Placilla (Viña-del-Mar); Domokös → Domokós; Dundee → Dundee (Talana-Hill); Glencoe (6) → Glencoe; Ladysmith → Ladysmith (Nicholson's Nek); Yalu → Yalu (Kiu-lien-tscheng, Tiu-ren-tschin).

## Bodart's own errata

24 lines on pp. 915–916 concern these battles. The data file keeps both values. Size classes run from (1.), the largest battles, to (6.).

| Battle | What changes | Printed in the entry | Corrected |
|---|---|---|---|
| Francavilla 1719 | size class | nothing | 4 |
| Colorno 1734 | fallen generals | nothing | † franz. Brig. comte de Clermont; † österr. GFWM. Graf Ligneville |
| Czaslau 1742 | fallen generals | † preuß. GM. von Wedell; † preuß. GM. von Werdeck | † preuß. GM. von Wedell; † preuß. GM. von Werdeck; † preuß. GM. v. Waldow |
| Campo-Santo 1743 | fallen generals | Mqs. de Mayorea | Mqs. de Mayorca |
| Preston-Pans 1745 | size class | nothing | 6 |
| Piacenza 1746 | loser loss officers | 2 Gen. 269 Offz. | delete |
| Perekop 1771 | size class | nothing | 3 |
| Milli-Düss 1829 | size class | nothing | 6 |
| Beylan 1832 | size class | nothing | 5 |
| Buena Vista 1847 | size class | nothing | 6 |
| Sommacampagna 1848 | size class | 5 | 6 |
| Melegnano 1859 | loser commander | FML. Gf. Stadion | die Brigaden Boér und Roden |
| Solferino 1859 | winner loss footnote | franz. Verl.: tot 1.700, verw. 8.600 | franz. Verl.: tot 2.600, verw. 7.700 |
| Castelfidardo 1860 | size class | nothing | 6 |
| Ober-Selk und Jagel 1864 | winner loss officers | 3 Stb. 250 Offz. | 3 Stb. 25 Offz. |
| Jičin 1866 | loser loss footnote | wovon 1.200 M. (460 Offz.) gefg. | wovon 1.200 M. (46 Offz.) gefg. |
| Tobitschau 1866 | size class | nothing | 6 |
| Roßbrunn 1866 | size class | nothing | 6 |
| Mars-la-Tour 1870 | place description | Meurthe-et-Mosélle | Meurthe-et-Moselle |
| Čairkioj 1877 | size class | 9 | 6 |
| Asan 1894 | size class | nothing | 6 |
| Modder-River 1899 | size class | nothing | 6 |
| Paardeberg 1900 | size class | nothing | 6 |
| Liao-jang 1904 | winner loss | 17,500 | 24,000 |

Only two touch what the ratings use: Melegnano loses its single commander, and Liao-jang's Japanese loss rises from 17,500 to 24,000. Solferino's French loss is split differently, but its total stays.

## What stays unknown

22 battles cannot be used as they stand:

| Reason | Battles |
|---|---|
| Printed as undecided | Campo-Santo 1743 |
| Two commanders on one side | Bassignana 1745, Piacenza 1746, Fokšani 1789, Martineštie 1789, Alma 1854, Inkerman 1854, Melegnano 1859, Mentana 1867 |
| A commander is not named | Culloden-Moor 1746, Dubica 1788, Calafatu 1790, Babadagh 1791, Isly 1844, Balaklawa 1854, Azay-Mazangé 1871, Reddersburg 1900 |
| A troop number is not printed | Colorno 1734, Villersexel 1871, Taschikiao 1904, Simutschön 1904 |
| The heading says `KÄMPFE` (fights) instead of naming a battle | Dijon 1871 |

8 battles lack a printed loss for one side: Kissoda 1716, Ostrovica 1737, Velletri 1744 (17./6.), Larga 1770, Turtukai 1774, Peta 1822, Glencoe 1899, Reddersburg 1900. Nothing was filled in from other books.

## Before using these numbers

- **Totals are not always the troops that fought.** For 9 battles Bodart also prints how many took part on each side, and the table keeps both numbers. In 2 of them the larger side changes: Custozza 1848 (55,000 against 75,000 in all, 33,000 against 22,000 engaged), Perryville 1862 (68,000 against 54,000 in all, 16,000 against 24,000 engaged). For Sandepu 1905 he prints only the troops that took part, so the table uses those as the total.
- **Bodart's arithmetic slips are kept.** Where his printed percentages do not fit his own numbers, the note says so. At Chancellorsville and the second Bull Run they imply a losing army 10,000 smaller than he prints.
- **This is one compiler.** The readings show what Bodart printed in 1908, not whether he was right.

## Files

- [The table](bodart-page-readings-v1.csv), one row per battle with its page and scan
- [Every change to the machine table](bodart-page-readings-v1-corrections.csv)
- [Every change to v6's values](bodart-page-readings-v1-v6-changes.csv)
- [Full readings](../data/bodart/page-readings-v1/image-checks.json) with force and loss parts, printed percentages and errata
- [How the pages were read](../docs/bodart-page-readings-v1.md)
- [Page scans added](../data/bodart/page-readings-v1/sources.json): 137. The readings use 150 battle pages, 15 of them already in the repository, and errata pp. 915–916.
