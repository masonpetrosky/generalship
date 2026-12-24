# Research log

Detailed notes on completed research passes, reviews and source investigations. Entries are kept
as originally written, so counts and statuses are as of each entry; the [README](../README.md) and
[roadmap](roadmap.md) give the current state. Each campaign's first pass also has its own record in
[`docs/research/`](research/) (`*-first-pass-v1.md`), and review responses are under
[`artifacts/review-results/`](../artifacts/review-results/).

Terms used below: *the primary* is the main AI agent that prepares and maintains the evidence, as
distinct from the separate reviewer; *the owner* is the project maintainer; *Astra `xhigh`* and
*Opus 5.5 `high`* are the separate AI reviewers (GPT-6 Astra at `xhigh` reasoning effort until
2026-09-24, then Claude Opus 5.5 at `high`). *Frozen* records and campaign groups are those of the
127-engagement 1862–1863 pilot cohort.

## Compare two generals, 2026-12-23

The owner asked for a page that puts any two generals side by side: `compare.html`, made by `generalship/world_compare.py`. It shows the numbers that are already on their own pages, and the battles they fought against or beside each other.
"Best wins" are those that brought most to the score (weight times the chance that an average general would have failed), "worst defeats" those that cost most. No new data and no change to any score.

## The great rivals, 2026-12-23

The owner asked for a page about generals who fought each other. It uses the battles as they are and changes no score.

- **Who met most often:** all 58 pairs among the 498 greatest with at least three meetings. Five more had three, but never one in which both commanded alone, such as Zhukov and Manstein, so they are left out. Most meetings: Napoleon and Blücher, and Sherman and Johnston, 11 each.
- **Stories:** 14 famous pairs chosen by hand, because duels such as Scipio against Hannibal were settled in one battle. Four agents wrote them from 78 saved articles, and four others compared every sentence with the text and corrected it. The main author read them all. A test looks up numbers and names.
- **Limits:** the table has the five fights at Kawanakajima as one battle, and the page says so. A pair can meet in fewer battles here than in books, because only battles with a clear result and known commanders are in the table.

## Double battles, misread armies and sliders, 2026-12-23

The owner approved fixing the data first and then putting sliders on the page of the greatest generals. Before, single mistakes had been corrected when somebody noticed them. This time fixed rules searched the whole table, whoever led.

- **Twice the same event:** 1,192 suspicious pairs, all read by agents, about 90 battles taken out. Three more turned up afterwards by comparing losses and dates (Beilan and Belen Pass, Operation Kheibar in the Battle of the Marshes, Snuol in Toan Thang 1/71). Earlier decisions by hand and pairs that are really separate fights stayed, such as Párkány, Velletri and Devil's Bridge.
- **Misread army sizes:** 1,968 suspicious sizes, 1,481 read by agents, 487 plain numbers compared by a program, about 620 put right. Typical: "47 Commando" read as 47 men, or only the first day of a long battle.
- **Leaders:** in 49 battles whose table says "unknown", "possibly" or "X or Y", nobody is charged on that side.
- **Order and names:** the battles of one year now stand in the right order, also those of the lexicon. 59 people show the country readers would look for (Marlborough: England, not a coalition), and the search knows other names such as Bonaparte. None of this touches the scores.
- **What moved, by battles:** Nikolai Vatutin 28 to 87, Erich von Manstein 40 to 106 and José Félix Estigarribia 91 to 171. Some of their battles had counted twice. Up: Emilio Aguinaldo 289 to 192, Guru Gobind Singh 312 to 201.
- **What moved among the greatest:** Pyotr Rumyantsev 297 to 198 (an assault within the siege of Kolberg had counted as a battle of its own), Subutai 258 to 158 (he is no longer charged with Samara Bend, where the table is not sure who led). Timur and Mehmed passed Caesar, who is now 4th, by a tenth of a point. Genghis Khan came into the first 25, Muhammad is 26th.
- **Predictions:** log loss 0.6042 after 0.6041, and 66.9% right after 67.3%, on slightly different battles. So the corrections did not make them better.
- **Sliders:** the page works out the total in the reader's browser, by the same rule as `greatest.py`. A test compares the two orders. Without JavaScript the page shows our list as before.
- **Limits:** the rules only find what looks suspicious, so mistakes that look normal are still there. The agents are the same model as the author, and nobody else has checked this.

## Was it Hannibal's fault? Everybody graded again, 2026-12-23

The owner found Hannibal too low (371st of the greatest) and asked whether he can be blamed for losing the war, whether anybody would have won it or Zama, and what became of Cannae.

- **What was wrong:** the graders gave the full price for a lost war although the scale asks for the odds, charged the same defeat again under what changed, and left out the methods that others copied. 66 people were below zero on both grades.
- **What was done:** the scale was made clearer for winners and losers alike and committed (`a9471b9`) before any new grade. Then all 497 people were graded again by ten agents, two for each person, in two random orders and without the old grades, the places or the reason. Grading only the low ones
  again would have pushed them up by itself. Nothing was changed after the places were known.
- **Agreement:** at most one point apart for 467 people on wars (407 before) and 473 on what changed (432 before). 13 were settled by another agent.
- **Hannibal:** wars −4.5 to −1.5, what changed −4 to +2, place 371 to 237. He stays behind Scipio (28 to 40) because the war he began was lost.
- **Others:** Robert E. Lee 349 to 226, Nathan Bedford Forrest 265 to 147, Manstein 223 to 127. Murat fell from 234 to 361. Prince Eugene rose from 10 to 5.
- **The first place:** Napoleon passed Julius Caesar again, 77.3 to 75.9, because both graders gave the wars of Napoleon a 9 for what they changed (7 before). The first 25 are the same people as before, in another order.
- **Zama:** the text said that Hannibal fell in battle because Zama was a crushing defeat. That had not been tested and is wrong. With Zama as an ordinary defeat he has 8.82 points instead of 8.85, without Zama 9.42, and he is 14th each time. The model gives an average general in his place 7 chances in 100. With Cannae as an
  ordinary win he would have 8.56.
- **Limits:** the graders are the same model as the author, and the new rules were written after a complaint about one person. This work was checked by its author and by agents of the same model, not reviewed by anybody else.

## Crushing victories count for more, 2026-12-23

The owner said that Nelson's place felt wrong and that a crushing win should not count the same as one that was barely won. Nelson was 336th of the greatest and 2,605th in battle.

- **Two mistakes in his record:** he was given half of the defeat on the San Juan (1780), although John Polson led that expedition and Nelson only commanded the ships. And 25 French boats at Boulogne (1801) counted like 25 ships of the line, so that failed raid weighed almost as much as Trafalgar.
- **A weakness of the model:** the size of a battle counted only when the points were added up. When the model worked out how good somebody was, Trafalgar said no more than a skirmish. A bonus for crushing victories in the old place would even have hurt a general with a rating below average, because the
  score multiplies the rating. So the weight now counts in both places.
- **The rule:** size times margin, 0.5 to 1.5, from the losses of both sides. It is in [the method](world-ranking-v1.md) and was written there before the first run. Nothing in it was changed after the places were known. The short check run after the calculation was made longer, because the wider spread made short runs too noisy.
- **What was read:** the introductions of 1,501 battles of graded generals without the losses of both sides (314 fetched for this), and then 96 battles of people near place 200. 16 more leaders and one result (the Iron Gate, 1442) were corrected. Sizes from Bodart's lexicon were left as they are where an article gives others.
- **Nelson** is now 189th of the greatest and 770th in battle. He still has four defeats, and British ships won most sea battles without him.
- **The first place:** Julius Caesar passed Napoleon by less than a tenth of a point. Napoleon still leads by far in battle, but the points for battles level off at the top, so a longer lead there adds little. The two are as good as equal.
- **First 25:** Selim I, Cyrus and Nurhaci came in, and Toyotomi Hideyoshi, Ibn Saud and Stephen the Great went out. Selim, Cyrus, Marlborough (26th) and Scipio (28th) got longer stories, checked against saved sentences by a second agent. Võ Nguyên Giáp rose from 245 to 71 and left the page "Where is Hannibal?".
- **New grades:** Menshikov, Deng Hua, Liman von Sanders, Spinola, Franz von Mercy, Reşid Mehmed Pasha, Josip Jelačić and Xu Shiyou, each graded by two agents that saw no other grades. No grade given earlier was changed.
- **Hidden battles:** log loss 0.6041 after 0.6039. The new weights do not predict better. They are a choice about what a win is worth.
- **Limits:** losses in old tables are as unreliable as army sizes. 3,351 decided battles say nothing about losses and count as ordinary victories, and most battles of generals without a grade were not read for this.
- This work was checked by its author and by agents of the same model, not reviewed by anybody else.

## Where is Hannibal? 25 famous generals further down, 2026-12-23

Many readers will look for Hannibal, Lee, Nelson or Rommel near the top and not find them. The owner agreed to check their battles, write their stories and explain their places on a page of its own.

- **Who:** 25 famous names outside the first 100 of the greatest, chosen by hand before anything was read. The list is in [`surprises-v1.json`](../data/world/surprises-v1.json).
- **What was read:** every article about a battle that one of them led and that nobody had read before, and those of people whom the corrections moved close to place 200. 248 battles were read for the first time.
- **Leaders:** those of 59 battles were changed, about 1 in 4. That is far more than in the first two rounds. Some of it is shared command, but many were plain mistakes: Fitz John Porter and not McClellan led at Malvern Hill and Gaines’ Mill,
  Rehnskiöld commanded at Poltava because Charles XII was wounded, Rommel shared the command against Battleaxe, and Rupertus and not Vandegrift held Henderson Field.
- **Results and missing battles:** the Tagus (220 BC) and Savannah (1864) had no readable winner and are now in. Marietta and the Tianshui revolts are out, because the first is counted battle by battle and the second is not one battle. The siege of the legations in Peking had been
  left out by mistake since the first version: a leader set by hand stood on the wrong side, so the same man led both. All leaders set by hand were then compared with the sides of the tables, and no other mistake of this kind was found.
- **The greatest generals:** Hannibal 317 to 298, Lee 316 to 338, Nelson 323 to 336, Rommel 352 to 321, Subutai 167 to 145, Charles XII 429 to 443. None of the 25 reached the first 100, and no grade was changed. Outside the 25, McClellan fell from 83 to 257 in battle and Vandegrift from 174 to 338,
  and Joseph E. Johnston rose from 307 to 160.
- **New grades:** Boris Sheremetev, Prince Henry of Prussia, Joseph E. Johnston, Alauddin Khalji and Filipp Golikov came into the first 200 by battles. An agent graded them without seeing the first grades, and no two grades were three points apart.
  This moved the common scale a little, and Murad II passed Nurhaci for place 25. So he has a longer story too, and Nurhaci keeps his.
- **The stories:** four paragraphs each, and the last one says why this person is not higher. Agents compared every sentence with its sources and asked for 51 corrections, which were made: wrong order, missing crimes, claims such as "his greatest win" that no source makes,
  and phrases too close to the article.
- **Hidden battles:** 67.2% right instead of 67.4%, log loss 0.604 instead of 0.603. As before, correcting leaders does not make the predictions better.
- **Not changed, and why:** at Gonaïves (1794) two articles contradict each other about whether Toussaint Louverture was there. Sanfengshan stays with Tolui, whom the introduction credits, and not with Subutai. A few battles are missing because the program takes a heading in the table for a commander on both sides
  (Akhaltsikhe, Engen, Azov 1637 and 1736).
- This work was checked by its author and by agents of the same model, not reviewed by anybody else.

## Who really led the battles of places 101 to 200, 2026-12-23

The owner agreed to the same check for the next hundred of the greatest generals, and to short stories for everybody in the first 200 who had none.

- **What was read:** the articles about 898 battles, 612 of them for the first time. That includes the battles of people who came into the first 200 through the corrections, such as Joan of Arc, Henry V and Nathan Bedford Forrest.
  Together with the first hundred, every article about a battle led by one of the first 200 has now been read. 33 battles are only in Bodart's lexicon.
- **Leaders:** 39 were wrong, about 6 in 100 of the newly read battles. Examples: Surrey and not Edward I won at Dunbar in 1296, Ranjit Singh’s general Misr Diwan Chand took Multan and won at Shopian, Dobbie, Lloyd and Park held Malta and not
  Andrew Cunningham, and Papagos sat in Athens while others fought three battles in Albania and Epirus. Joan of Arc was captured early in the siege of Compiègne, which others won months later. No result had to be changed.
- **Missing battles:** 13 were added. Four were in the saved tables, but their result or date could not be read (Laguna 1839, Curitibanos, Birten, Chem River). The other nine are in
  [`added-battles-v1.json`](../data/world/added-battles-v1.json): Caerlaverock, Fréteval, the third siege of Kolberg, Caesarea, Mopsuestia, Tarsus, and three fights of Akbar in Gujarat. None of the nine has a table of its own, so we wrote
  one from the text, and most of their army sizes are our guesses.
- **Left out on purpose:** battles that somebody else led (Weardale), raids and whole campaigns (Burnt Candlemas, Garha), and fights that an article only names (Ryabaya Mogila). The other battles that the articles mention have no article of their own.
- **A rule put right:** if the winner in an article is unclear and the lexicon decides, leaders set by hand and other named commanders were ignored. This gave other commanders to 23 battles and the command at Olszynka Grochowska to Chłopicki.
- **Ranking by battles:** Alexandros Papagos 183 to 344, Manuel Baquedano 180 to 291, Ranjit Singh 189 to 292, Aurangzeb 92 to 155, Andrew Cunningham 135 to 215;
  Richard the Lionheart 187 to 147, the Great Condé 105 to 77, Takeda Shingen 70 to 52. Napoleon stays first.
- **The greatest generals:** Nikephoros II Phokas 193 to 120, Akbar the Great 143 to 93, Ferdinand II of Aragon 159 to 122; Papagos 175 to 233, Leon Trotsky 106 to 138, Cunningham 137 to 178.
  The first 25 are the same people. No grade changed, and nobody new needed one.
- **Hidden battles:** 67.4% right instead of 67.2%, log loss 0.603 instead of 0.605. Splits and battles are not quite the same, so this says little.
- **Short stories:** 45 were written in our own words and checked against the introductions, saved sentences and our battle table. A test looks up every number in them, not the other facts, which were compared by reading.
- This work was checked by its author and not reviewed by anybody else.

## Longer stories for the first 25, 2026-12-23

The owner asked for the stories after they were suggested as the next step and as a possible start for a video script.

- **What they are:** four short paragraphs each, 216 to 284 words: how somebody rose, the greatest win, the worst mistake or darkest side, and why the place is so high. They replace the short story on the
  pages of these 25. Muhammad and Stephen the Great had none before.
- **How they were checked:** written in our own words from the articles about the 25 and their main battles. Every paragraph names the sentences it rests on
  ([`stories-v1.json`](../data/world/stories-v1.json)), and these were read again after writing. After that, 80 of the 438 sentences were corrected or reworded, many because the source did not carry a detail. A test looks up every number in the sentences of its
  paragraph and every name in those of its story. Names that open a sentence are not covered by the test, only by reading.
- **Limits:** the only source is Wikipedia, so its mistakes are in here too. Where the articles disagree, the story takes the more careful version or leaves the point out. Old accounts, such as Caesar's pirates or Khalid's camels, are told as
  stories. Which win was the greatest and which mistake the worst is our own judgement. This work was checked by its author and not reviewed by anybody else.
- No grade, battle or place changed. If somebody new enters the first 25, a test fails until there is a story.

## Who really led the battles of the first 100, 2026-12-23

Both lists credit most battles to whoever Wikipedia's table names first. So far only questionable cases had been read. The owner agreed to read the article about every battle led by one of the
first 100 of the greatest generals.

- **What was read:** 1,372 battles, 1,176 of them for the first time. That includes Hernán Cortés, Henry IV of France, Lord Roberts and Tilly, who were in the first 100 after one of the calculations. 13 more are only in Bodart's lexicon and have no article.
- **Leaders:** 47 were wrong, about 4 in 100 of the newly read battles. Most were rulers credited with what their officers did: Mehmed II for five battles, Shapur II, Akbar, Abbas and Peter the Great
  for two or three each, Napoleon for the sieges of Toulon and Fort Bard. At Leipzig, Schwarzenberg now shares the command with Alexander I, Blücher and Bernadotte. At Khan Baghdadi another Mustafa Kemal was meant.
  No result had to be changed.
- **Missing battles:** 20 were added. Four were in the saved tables but could not be read by the program (Chrysopolis, Orbic, Panamarathukotta, Mankot). The other 16 are in
  [`added-battles-v1.json`](../data/world/added-battles-v1.json), among them Alexander's Aornos and Mallian campaign, Timur's Smyrna and Baghdad, Nobunaga's three sieges of Nagashima and William the Conqueror's
  defeats at Dol and Sainte-Suzanne. One battle left the table, because neither commander is known any more (Acre 1179).
- **Left out on purpose:** articles about whole campaigns or several battles at once, sieges without a clear result (Thimert, Prague 1757) and Slobodyshche, which may never have happened. About 80 battles that
  the articles mention have no article of their own.
- **Ranking by battles:** Mehmed the Conqueror 2 to 14, Peter the Great 55 to 107, Shapur II 143 to 1,619, Akbar the Great 343 to 1,380, Jean Victor Moreau 18 to 26;
  Alexander the Great 38 to 30, Gebhard Leberecht von Blücher 342 to 185, Robert Blake 133 to 102. Napoleon stays first with 69 of 83 battles (before: 71 of 85).
- **The greatest generals:** Mehmed the Conqueror 2 to 4, Timur 4 to 3, Alexander the Great 8 to 6, Peter the Great 20 to 35, Akbar the Great 79 to 143, Shapur II 84 to 237;
  Constantine the Great 29 to 19, Blücher 181 to 138.
  No old grade changed. Jesús González Ortega came into the first 200 by battles in a first calculation (now 208) and was graded, so 484 are in the list.
- **A rule put right:** for battles where the lexicon decides the winner, a leader set by hand was ignored. That mattered only at Párkány, where Sobieski and Charles of Lorraine now share the command.
- **Hidden battles:** 67.2% right instead of 67.4%, log loss 0.605 instead of 0.603. This was not expected to help the predictions, and it did not. Splits and battles are not quite the same.

## What heirs did with an army later no longer counts, 2026-12-23

The owner asked why Saladin had fallen to 1,895 in battle, agreed to the correction and asked about Philip II of Macedon too.

- **The mistake:** in the version below, 22 of the 24 battles that others led with Saladin's army were fought after his death. They made the army look good and took credit from the man who built it.
- **The correction:** an army is judged only by what others did with it up to the general's last battle ([method](world-ranking-v1.md)). It was agreed before the results were known. Chances, weights and hidden battles are as before.
- **Ranking by battles:** Saladin 1,895 to 52; Philip II of Macedon 797 to 251; Alexander the Great 38 to 38; Genghis Khan 265 to 151; Scipio Africanus 240 to 250; Hannibal 6 to 7; Robert E. Lee 8 to 9; Fedor von Bock 32 to 1,196. Bock and Guderian fall because Germany's later defeats no longer make their army look weaker than it was in their time.
- **The greatest generals:** Saladin 212 to 39; Philip II of Macedon 105 to 63; Alexander the Great 7 to 8; Genghis Khan 41 to 28; Scipio Africanus 54 to 50; Hannibal 304 to 316; Robert E. Lee 303 to 315; Fedor von Bock 231 to 430. 14 people who are new in the first 200 by battles were graded, so 483 are in the list. No old grade changed.
- **Philip has only five battles.** Methone, Byzantium and his defeats by Onomarchus are told inside longer articles and have no table of their own.

## An army is judged by how it did under others, 2026-12-23

The owner agreed to the other way to score that the entry below on Alexander, Scipio and Genghis Khan calls "tried but not adopted".

- **What changed:** for the average general, the nation's strength is estimated without the battles of the general in question ([method](world-ranking-v1.md)). Chances, weights and hidden battles are exactly as before.
- **Ranking by battles:** Alexander the Great 72 to 38; Timur (Tamerlane) 10 to 3; Skanderbeg 26 to 5; Genghis Khan 366 to 265; Scipio Africanus 219 to 240; Hannibal 7 to 6; Robert E. Lee 3 to 8; Saladin 192 to 1,895. Saladin's fall was checked: his relatives and officers won 18 of 24 other battles with the same army.
- **The greatest generals:** Alexander the Great 14 to 7; Timur (Tamerlane) 9 to 4; Skanderbeg 46 to 30; Genghis Khan 51 to 41; Scipio Africanus 48 to 54; Hannibal 294 to 304; Robert E. Lee 262 to 303; Saladin 85 to 212. Nine people who are new in the first 200 by battles were graded, so 469 are in the list. No old grade changed.

## The greatest generals: battles, wars and what changed, 2026-12-23

The owner asked for the full impact of a person and not a list of battles, and allowed judgement and subagents. [The scale](greatest-generals-v1.md) was committed (`342f2cf`) before the first grade.

- **460 generals, two judged parts each.** First grades by Claude, second ones by four separate Claude agents without the first. Within one point for 376 people on wars and 400 on what changed; 42 settled
  by a second look.
- **The top:** Napoleon, Mehmed the Conqueror, Julius Caesar, Duke of Wellington, Ulysses S. Grant, Prince Eugene of Savoy, Mustafa Kemal Atatürk, Frederick the Great, Timur (Tamerlane), Khalid ibn al-Walid.
- **The three from the entry below:** Alexander 14, Scipio 48, Genghis Khan 51. Lee is 262, Hannibal 294, Forrest 146.
- **On the website** this list comes first. The ranking by battles stays as "best in battle", unchanged.
- **Limits:** all graders are the same model; the 27 corrected reasons were checked from knowledge and saved introductions, not from new sources.

## Why Alexander, Scipio and Genghis Khan are low, and no ranges on the public pages, 2026-12-23

The owner asked whether these three places are deserved, and does not want the uncertainty shown to readers. The ranges are off the public pages. No score changed.

- **Their results are read correctly.** Alexander 15–0, Scipio 6–1 (he gave up the siege of Utica), Genghis Khan 8–2 (Dalan Baljut and Khalakhaljid Sands).
- **Some battles are missing.** Aornos and the Mallian campaign have articles that are not in the table. The sieges of Western Xia and Scipio's battle at the Ebro in 206 BC have none.
- **Two other models did not help.** Without the strength of a nation in 25 years, predictions got worse (log loss 0.6090 instead of 0.6023), and so they did when old army sizes counted (0.6037).
  Alexander stayed between 65 and 75, Genghis Khan between 317 and 477, Scipio between 209 and 238.
- **One other way to score, tried but not adopted:** judge an army only by how it did under other generals. Now Macedon's strength is mostly learned from Alexander's own wins and then takes part of the
  credit. Applied to everybody, Alexander goes from 71 to 37, Genghis Khan from 352 to 284, Scipio from 221 to 234. Timur rises to 3, Skanderbeg to 5, Lee falls to 9. The chances and the predictions
  stay the same. These are short runs of a prototype.

## A size for every army, and large battles count for more, 2026-12-23

The owner asked for a sense of scale, and for best estimates wherever a size is missing or an old number is exaggerated. This reverses
the decision of the same day not to weight battles by size.

- **Every army has a size now.** Before, 5,958 of the 14,792 battles lacked one. 748 were estimated by hand, 9,033 worked out from other battles, and 301
  numbers from before 1500 made smaller. Hidden sizes were met within a factor of 1.9 (enemy known) or 2.2 (unknown) half of the time.
- **Large battles count up to double**, compared with other battles of their time. Three strengths were tried, and the middle one was taken.
- **Old sizes still do not say who should have won.** A first run let them. The model then found that larger armies lost more often before 1500 (weight −0.41), because
  chroniclers made the beaten army larger. That run was dropped, although it predicted hidden battles slightly better (log loss 0.6015).
- **Predictions hardly changed:** 67.4% right before and after, log loss 0.6034 to 0.6027.
- **Selma** is now a defeat of Forrest. The article says that Richard Taylor gave Forrest the command of the defence and left.
- **Each place comes with a range.** For most generals it is very wide, for example 2 to 1,044 for Lee.

| Place | General | Score | Likely place | Place before | Score before |
| ---: | --- | ---: | :---: | ---: | ---: |
| 1 | Napoleon | +37.5 | 1 | 1 | +23.8 |
| 2 | Mehmed the Conqueror | +9.5 | 2–31 | 3 | +5.9 |
| 3 | Robert E. Lee | +6.8 | 2–1,044 | 8 | +3.8 |
| 4 | Maurice of Nassau | +6.2 | 3–49 | 2 | +6.5 |
| 5 | Duke of Wellington | +5.9 | 2–517 | 7 | +4.1 |
| 6 | Nader Shah | +5.8 | 2–1,386 | 9 | +3.6 |
| 7 | Hannibal | +5.5 | 3–141 | 4 | +5.4 |
| 8 | Prince Eugene of Savoy | +5.4 | 3–151 | 13 | +3.3 |
| 9 | Alexander Suvorov | +5.1 | 5–71 | 6 | +4.4 |
| 10 | Timur (Tamerlane) | +4.8 | 3–245 | 18 | +3.0 |
| 11 | Ahmad Shah Durrani | +4.8 | 3–1,020 | 12 | +3.4 |
| 12 | Jean Victor Moreau | +4.7 | 3–1,299 | 19 | +2.9 |
| 13 | Ulysses S. Grant | +4.7 | 3–2,287 | 25 | +2.6 |
| 14 | Frederick the Great | +4.6 | 3–2,480 | 21 | +2.7 |
| 15 | P. G. T. Beauregard | +4.5 | 5–187 | 10 | +3.4 |
| 16 | Nathan Bedford Forrest | +4.2 | 8–111 | 5 | +4.8 |
| 17 | Murad II | +4.2 | 5–402 | 20 | +2.8 |
| 18 | Walter Model | +4.2 | 4–906 | 28 | +2.4 |
| 19 | Julius Caesar | +4.2 | 6–325 | 11 | +3.4 |
| 20 | Ibrahim Pasha of Egypt | +4.2 | 4–776 | 17 | +3.0 |

The scores before and after do not measure the same thing, because battles counted the same before.

## Full checks moved from GitHub to the owner's Mac, 2026-12-23

GitHub's Macs were often not available, so its checks stalled, and one commit (`3d03e41`) was pushed although a local check had failed. The owner agreed to run the full checks locally. A hook now tests a clean copy of every pushed commit on Python 3.11 and 3.15 and stops the push if anything fails (`scripts/check_push.py`). GitHub keeps the lint and type checks and publishes the website. No data and no result changed. The cost: no other computer tests the code routinely any more.

## Who was besieging, and a list for each kind of battle, 2026-12-23

The owner agreed to two changes. The model learns who besieged whom, and readers can look at field battles, sieges and sea battles by themselves. Weights by the size of a battle were dropped: army sizes are missing for 40% of the battles and unreliable before 1500.

**Result.** Napoleon still leads and the next five are the same.

| Place | General | Won–lost–undecided | Wins above average | Place before | Score before |
| ---: | --- | :---: | ---: | ---: | ---: |
| 1 | Napoleon | 71–11–3 | +23.8 | 1 | +25.9 |
| 2 | Maurice of Nassau | 32–4–0 | +6.5 | 2 | +7.8 |
| 3 | Mehmed the Conqueror | 26–3–1 | +5.9 | 3 | +7.6 |
| 4 | Hannibal | 15–9–3 | +5.4 | 4 | +6.0 |
| 5 | Nathan Bedford Forrest | 15–2–0 | +4.8 | 5 | +5.1 |
| 6 | Alexander Suvorov | 21–1–0 | +4.4 | 6 | +4.6 |
| 7 | Duke of Wellington | 33–5–4 | +4.1 | 9 | +4.4 |
| 8 | Robert E. Lee | 10–12–8 | +3.8 | 12 | +4.1 |
| 9 | Nader Shah | 21–3–1 | +3.6 | 8 | +4.4 |
| 10 | P. G. T. Beauregard | 11–3–3 | +3.4 | 16 | +3.6 |

- **Besiegers won 72% of the sieges** (1,798 of 2,509). A random sample of 150 read beforehand gave 74%. The old model had given them only 58% in that sample.
- **Predictions of hidden sieges** went from 68.2% to 72.5% right (log loss 0.5925 to 0.5562, 2,519 sieges). Over all battles it is 67.1% to 67.4% (0.6072 to 0.6034).
- **One group got worse.** In the 1,161 battles where both generals have at least five, it went from 72.1% to 71.3% right (log loss 0.5586 to 0.5672). The reason is unknown.
- **Who lost most.** Napoleon −2.1 (place 1 to 1); Mehmed the Conqueror −1.7 (place 3 to 3); Timur (Tamerlane) −1.5 (place 7 to 18); Maurice of Nassau −1.3 (place 2 to 2); Toyotomi Hideyoshi −1.1 (place 25 to 35); Alexander Farnese, Duke of Parma −1.1 (place 17 to 27). Napoleon lost much without many sieges, because generals as a whole now differ less (0.65 instead of 0.71), so every score is pulled a little further towards average.
- **Maurice of Nassau stays second.** He took 24 of the 26 places he besieged and saved 6 of 8.
- **Each kind by itself.** Field battles (1,629 generals): Napoleon (+21.9), Hannibal (+4.8), Nathan Bedford Forrest (+4.8). Sieges (242): Maurice of Nassau (+6.0), Mehmed the Conqueror (+2.6), Alexander Farnese, Duke of Parma (+1.9). At sea (103): Yi Sun-sin (+2.3), Michiel de Ruyter (+1.3), Miguel Grau (+0.9).

**How the besiegers were found.** Two sets of rules read the introductions of the articles. Where they disagreed or found too little, the text was read, and so were the 385 weakest cases on which they agreed. That turned up 14 wrong ones. All in all 1,526 of 2,593 were settled by reading. In a random sample of 110 on which the rules had agreed, two were wrong, both among those weaker cases. 14 stay open, each with its reason.

**Kinds put right.** 41 sieges had been filed as sea or field battles, among them Alexander's siege of Tyre and the Great Siege of Gibraltar, and 23 captured ships, bridges and hills as sieges. The sieges now count soldiers instead of ships where the article gives both.

**Limits.** An article called "Capture of" or "Fall of" always tells of a place that fell. Without these 389, besiegers won 67%. So the model gives besiegers perhaps a little too much, and generals who took many places a little too little. The second set of rules uses the winner, so a wrong winner can also lead to a wrong besieger.

## Who really led: commanders and winners corrected, 2026-12-23

The first list credited most battles to the commander named first in Wikipedia's table. That was wrong in some famous ones. At San Sebastián in 1813 the table starts with Wellington, but Thomas Graham led the siege. So the cases that looked questionable were read, and the ranking was worked out again.

**Result.** [One list](../artifacts/ranking.md) of 2,652 generals and admirals from 14,792 battles ([method](world-ranking-v1.md)). Since the first version other leaders count in 742 battles, 22 battles have another result, 14 left the table and 3 are new.

| Place | General | Won–lost–undecided | Wins above average |
| ---: | --- | :---: | ---: |
| 1 | Napoleon | 71–11–3 | +25.9 |
| 2 | Maurice of Nassau | 32–4–0 | +7.8 |
| 3 | Mehmed the Conqueror | 26–3–1 | +7.6 |
| 4 | Hannibal | 15–9–3 | +6.0 |
| 5 | Nathan Bedford Forrest | 15–2–0 | +5.1 |
| 6 | Alexander Suvorov | 21–1–0 | +4.6 |
| 7 | Timur (Tamerlane) | 20–1–0 | +4.5 |
| 8 | Nader Shah | 21–3–1 | +4.4 |
| 9 | Duke of Wellington | 33–5–4 | +4.4 |
| 10 | Julius Caesar | 21–3–0 | +4.3 |

- **Leaders.** If the introduction of an article says that somebody else in the table led, that person counts. If it names several as leading together, they share. If it says nothing, but the article about a commander in the table says that this person led or won the battle, this commander shares it. The introductions behind these decisions are saved now, and a test looks up every name that was set by hand, there or in the table.
- **Winners.** The governor Ramón Blanco stood in the list with nine victories and no defeat, because "Filipino victory" had also fitted the Spanish colony of the Philippines. Reading everything that looked similar found 17 battles with the wrong winner, among them Imus (1896) and Great Bridge (1775). Tables with three sides were read by hand, because the program sees only two.
- **Not real battles.** One had been fought in a computer game (B-R5RB), and three may be legends.
- **Names.** Some links led to a family, a rank or a namesake. Sides called "Rebels" or "Coalition" had been treated as one nation across the centuries. About 180 battles got a proper name instead.
- **Who they were.** 1,931 descriptions are written for this list now, 700 of them with a short story.
- **Names from Arsht's data.** 668 of the 708 are ranked now, 34 fought only under somebody else.

**It did not make the predictions better.** With the same three ways to hide battles, the old leaders gave 66.9% right and the corrected ones 66.8% (log loss 0.606 and 0.607). In the saved test the model names 67.0% of the winners with names and 65.3% without (log loss 0.6070 and 0.6235, 13,969 battles). Where both generals have at least five battles it is 71.7% and 69.0%. The leaders were corrected because they were wrong, not because it helps the model.

**Limits.** Only what looked questionable was read: 625 sides whose first commander did not fit the introduction, 371 battles named in the generals' own articles, 461 sides whose introduction names several leaders, and about a thousand results. In the other battles the first name may still be the wrong one. Battles from Bodart's lexicon keep its commander, unless the table and the introduction of the article both name somebody else.

## A ranking of all history, for everybody, 2026-12-22

The owner found the explorer cluttered and too academic. The pages should be for people on the internet who like generals, without comparisons of versions. They also asked for the heavy hitters, at least everybody from the list that started this project, and for a description of who each general was. So Wikipedia, until then an open decision, became a source. Army sizes may be guessed.

**Result.** [One list](../artifacts/ranking.md) of 2,607 generals and admirals from 14,803 battles between 1457 BC and 2017 ([method](world-ranking-v1.md)). It replaces the list of 186 commanders. The ratings of `v8` and their tests stay as they are.

| Place | General | Won–lost–undecided | Wins above average |
| ---: | --- | :---: | ---: |
| 1 | Napoleon | 70–11–3 | +26.5 |
| 2 | Maurice of Nassau | 32–5–0 | +8.6 |
| 3 | Mehmed the Conqueror | 26–3–1 | +8.1 |
| 4 | Hannibal | 15–9–3 | +5.9 |
| 5 | Duke of Wellington | 36–4–4 | +5.7 |
| 6 | Nathan Bedford Forrest | 15–2–0 | +5.1 |
| 7 | Alexander Suvorov | 22–1–0 | +4.9 |
| 8 | Timur (Tamerlane) | 20–0–0 | +4.9 |
| 9 | Robert E. Lee | 11–12–8 | +4.7 |
| 10 | Ahmad Shah Durrani | 17–3–1 | +4.4 |

- **Names from Arsht's data.** Only the names were used, to see who was missing. Of 708 with at least three battles there, 664 are ranked here, 38 fought only under somebody else, 5 are rulers who gave orders from afar, and 1 was not found (Mike Inveso).
- **Do names help?** On hidden battles the model names 67.2% of the winners with the generals' names and 65.4% without (log loss 0.6047 and 0.6228, 13,983 battles). Where both generals have at least five battles it is 72.2% and 69.7%.
- **Who they were.** Every general has a description. 1,697 were written for this list, 638 of them with a short story, from the introductions of the articles, which are saved. The other 910 have Wikipedia's short description.

**How it was done.** A program read the summary tables of 18,789 articles, found through Wikipedia's lists of battles and the navigation boxes of the wars, and took the date, the sides, the commanders, the army sizes and the winner from each. What it could not read or got wrong was decided by hand: 693 winners, the commanders of 280 battles, and 642 articles that are not about one battle or cannot be used for another reason. The model is that of `v8`, with stretches of 25 years for a nation's strength at the time, weights of their own for sieges and sea battles, and undecided battles as half a win for each side.

**Mistakes, found and corrected before publication.**

- Army sizes from before 1500 made the predictions of hidden battles worse, because the chronicles exaggerate. They are left out.
- Two checks of the winners found six wrong ones.
- The first draft of the pages gave the years of reign as years of life for about 35 rulers, Napoleon among them. The years now come from the first sentence of each article. Comparing them with the battles then showed 17 battles with the wrong person, for example a living historian at a battle of 1779, six led by a child, and two wrong years. After that the ranking was worked out again.
- The first draft left out war crimes and massacres in the descriptions of about 80 people, many of them convicted. They are named now, as far as the articles name them.
- Five rulers from Arsht's data had been counted as missing, though they are in the articles as heads of state.

**The website.** The first page shows the first 25, the ranking page everybody, with a search. Each general has a page that says who that was and shows the record, the hardest wins and all battles. "How it works" explains the score in plain words. No public page compares versions any more. The explorer is gone, and its address leads to the ranking. Reports and designs are under "research notes".

**Limits.** Every battle counts the same, and Wikipedia covers some wars siege by siege. 34 of the 37 battles of Maurice of Nassau, who is second, are sieges. 2,480 of the 2,607 are within one win of average, so their places say little. The tables were read by a program and checked in parts, so mistakes remain.

## One list of all 186 commanders, 2026-12-22

The owner asked: "Do we actually have like a full general rankings list anywhere? That's the whole point of this." There was none. The ratings of `v8` were split into 36 lists, because no battles link those groups of commanders. The report printed the first 30 of the largest one, and the small ones in a separate table. The other 60 of the largest one stood only in a table file and in the explorer.

Now there is [one list](../artifacts/ranking.md) with places 1 to 186. It also has its own page on the website, where it can be sorted by any column, and the first 20 stand at the top of the README.

- **Order:** by wins above average, which counts the whole career. By the rating per battle, a commander with three battles can come third (Bianchi). The rating stands beside it.
- **Guess:** groups that no battles link are compared as if an average commander had been equally good in every war. The reports on `v8` and on wins above average still keep the groups apart, and now point to the list.
- **Limits:** only Napoleon's place is certain. 169 of the 186 are within one win of average, and from place 50 to place 120 the number falls by only 0.4 wins. Nobody from before 1618 or after 1905 is in the list.

Nothing was fitted, and no rating changed. The list is made from the saved results (`generalship/ranking.py`).

## Search for a larger list of battles before 1789, 2026-12-22

In the forward test only 78 battles before 1789 count, and about 290 are needed for a clear answer. The owner agreed to a search for a larger list. It was only a search: no source was added, no model was fitted and no rating changed. While it was running, the owner relaxed the standard: "I'm fine with making educated guesses about army sizes. This is just a fun activity. It doesn't have to be maximally academically rigorous." So lists without army sizes were looked at again, and Wikipedia, which had been set aside, was counted properly.

**Result.** The old books do not have enough battles, even if missing army sizes are guessed. Wikipedia's [list of battles from 1601 to 1800](https://en.wikipedia.org/wiki/List_of_battles_1601%E2%80%931800) comes much closer.

| Battles before 1789 | New ones | Would count | Chance of a clear answer |
| --- | ---: | ---: | ---: |
| Bodart alone | – | 78 | 39% |
| with Harbottle, two websites and Carrington, sizes printed | 78 | 91 | 43% |
| the same, missing sizes guessed | 139 | 101 | 46% |
| with Wikipedia, sizes printed | about 430 | about 140 | about 56% |
| **with Wikipedia, missing sizes guessed** | **about 550** | **about 170** | **about 62%** |
| with all of them | about 630 | about 200 | about 68% |

A battle counts if a commander already has three battles in earlier years. A clear answer means that commander names show a clear gain, if `v8` is right. Except for Bodart and Harbottle the numbers are quick estimates.

- **Wikipedia's list.** It links 1,228 articles on battles from 1618 to 1788. About 760 tell of a land battle and name a commander on each side and the winner in the summary box. About 630 of these also give both army sizes. About 200 are on Bodart's list already.
- **New commanders.** 113 instead of 58 would have three or more battles before 1789. Among those with fewer than three in Bodart are Nader Shah (14), Stefan Czarniecki (12), Cornwallis (8), Montrose and Prince Rupert (6 each).
- **The catch.** Ethan Arsht started his ranking from [Wikipedia's lists of battles](https://towardsdatascience.com/napoleon-was-the-best-general-ever-and-the-math-proves-it-86efed303eeb/) too. None of his data would be used, but the source would be the same, and the owner wanted this project to be independent of his work. That is an [open owner decision](roadmap.md#open-owner-decisions).
- **How good is it?** On the battles that both have, Wikipedia names the same winner as Bodart in 167 of the 172 that could be compared; two of the five others are reading errors of the program. The same army is the larger one in 139 of 166. But in Wikipedia's new battles the larger army won only about half the time (163 of 337), against 57% in Bodart (178 of 310). So its choice of battles or its army sizes may be lopsided, for example towards victories against the odds.

**The other lists.**

- **Good, but small:** the websites Kronoskaf on the [Seven Years' War](https://www.kronoskaf.com/syw/index.php?title=Battles) and the [War of the Spanish Succession](https://www.kronoskaf.com/wss/index.php?title=Battles) (31 new battles, 13 of them doubtful) and Carrington's [*Battle Maps and Charts of the American Revolution*](https://archive.org/details/battlemapsandcha00carriala) of 1881 (about 18).
- **Commanders and winners, but hardly any army sizes:** 65 battles that Harbottle tells without both sizes, and Rothenburg's [*Schlachten, Belagerungen und Gefechte*](https://archive.org/details/bub_gb_ILERAAAAYAAJ) of 1835. His volumes on 1618–41 give about 90 fights a heading of their own (65 to 115, from a sample of 45 pages). Of 13 new ones, about half name both commanders and none gives both sizes. That could bring some 50 battles after much reading in old print.
- **No commanders:** [*Österreichs Kriege seit 1495*](https://books.google.com/books?id=63xJAAAAYAAJ) (1878) lists dozens of fights of the imperial armies on a page, with the day and often who won. Straehle's *Lexicon* (1853) does the same for Prussia.
- **No winner:** Zur Nedden's [*Schlachten-Calender*](https://archive.org/details/11062324bsb) (1820).
- **One-sided or thin:** the Russian army's [index of 1695–1800](https://archive.org/details/hronologicheskijukazatelvoennyhdejstvij29) often leaves out the enemy's commander. Mankell, Quincy, Lühe, Decker, Borthwick (1866), Helmuth (1864) and *Victoires et conquêtes* are narratives, or have mainly the well-known battles that Bodart has too.
- **Not measured:** Dawson's *Battles of the United States*, Bosscha's book on the Dutch wars, Grant's *British Battles* and Bodart's own sieges.

**How it was done.** The books were read on the web, most of them in samples. For Wikipedia a program read the summary box of 1,165 articles and took the first-named commander on each side. Its names were matched to Bodart's by surname, the frequent ones by hand. Battles were matched by year, place and commanders, and the doubtful pairs and Bodart's unmatched battles were checked by eye. In a random sample of 24 new ones, 22 were land battles, one was a sea fight and one a siege. Sieges and most sea fights were then removed, but a few may still be counted. The counts come from the forward test's own code, and a separate recount gave the same numbers. If one commander in ten were read wrongly, about 160 battles would count instead of 170. None of this is a data set: before a battle is used, its article has to be read.

**Mistakes, found and corrected.** The first counts of Wikipedia were wrong in both directions. Pictures of flags had been taken for commanders, and first names had led to the wrong people, such as Karl Evald von Rönne for Charles XII. 30 battles on Bodart's list had been counted as new, mostly because the names differ, such as White Mountain and Prag, or Saratoga and Stillwater. Eight new ones had been taken for battles of his. The number that would count had stood at 200 before these corrections and is now about 170. Two battles that stand in both Harbottle and Kronoskaf had been counted twice. A scan catalogued as Rothenburg's dictionary of all battles in Germany is in fact his volume on 1809; the dictionary itself was not found.

## How much do the ratings depend on exact army sizes? (`bodart-army-sizes-v1`), 2026-12-22

The check of Harbottle's book had shown how far two books differ on army sizes, while `v8` takes Bodart's as exact. The owner agreed to a test of how much this matters ([design](bodart-army-sizes-v1.md), [report](../artifacts/bodart-army-sizes-v1.md), [table](../artifacts/bodart-army-sizes-v1.csv)). The design, code, tests and a trial on invented winners were pushed first (`121c357`), then the result of the single run (`2252598`). `v8`'s model was fitted again to 40 lists in which all 995 battles have other army sizes. The invented errors follow the differences between Harbottle and Bodart in 97 battles, large ones and one-sided ones included. No new source was used.

**Primary-verified results.** The ratings hardly depend on exact army sizes. What troop numbers count for does.

| Army sizes differ from Bodart's by | A typical rating moves by | Agreement with `v8`'s order | Napoleon first | Slope for troop numbers |
| --- | ---: | ---: | ---: | ---: |
| a third of the difference between the books | 0.06 points | `0.992` | 40 of 40 | 1.56 |
| 0.7 of it (both books equally wrong) | 0.10 points | `0.978` | 40 of 40 | 1.00 |
| **the whole difference** | 0.13 points | `0.966` | 40 of 40 | 0.65 |

A rating's own uncertainty, which comes from the small number of battles, is typically 1.1 points. `v8`'s slope is 1.97.

- **By the rules fixed in the design,** the ratings move by 0.19 of their uncertainty (up to a third counts as "hardly"), the order changes less than with `v7`'s assumptions (`0.940`), and 33% of the slope is left (less than two thirds counts as "strongly").
- **This is what `v8` itself would lead to expect.** In the 22 invented worlds the middle move was 0.16 of the uncertainty (0.08 to 0.27), the agreement 0.97 (0.94 to 0.98), and 36% of the slope was left (1% to 68%).
- **The real sizes of other books,** known for 125 battles, move the ratings by 0.07 of their uncertainty. Invented errors in the same battles move them by 0.06 (0.01 to 0.11). So the invented errors are about as large as they should be. William T. Sherman changes most (`+0.18` to `+0.60`).
- **Napoleon.** If his armies had been 1.5 times as large as Bodart says in all his battles, he would come third. Even with twice as many men his interval would exclude zero (+0.26 to +2.69).
- **The lean against the winners** causes a part of the drop in the slope: without it, about 1.18 would be left instead of 0.65. How strong this lean is, is itself uncertain (0.09 ± 0.05).

**Worked out after the run: who moves.** If troop numbers count for less, a commander with the larger army gets more credit for a victory and less blame for a defeat. So the ratings of the 28 commanders of the largest network whose armies were typically more than 1.25 times the enemy's rise by 0.24 on average (correlation of the change with the size of the armies: 0.76). Schwarzenberg moves most: he would rise from rank 16 to 7, while Bianchi would fall from 3 to 6 and Wittgenstein from 5 to 10. For the same reason the intervals of Eugene of Savoy, Suvorov and Wellington would just exclude zero.

**What it means for `v8`.** `v8` did not change. Its order can be read as before. Its statement that an army twice as large wins 80% of otherwise even battles depends on Bodart's numbers: with sizes from a book that differs as much as Harbottle's it would be 61%. The test does not say which is right. It adds errors and cannot take Bodart's own away. The wins above average also rest on this slope. How they would change was not tested.

**How it was done.** Each list gets one chain of 400 steps. At every step a rating counts with the middle of its distribution instead of a random draw, which makes so short a chain steady: fitted again to the same list, a rating varies by 0.05 of its uncertainty, and this noise is taken out of all moves. The trial took 121 chains in 7 minutes, the run 184 in 10. The strengths in the Napoleonic dossiers could have been a third comparison for 189 battles. They are written as text, often for one side or a part of an army, so they were not used.

**Checks.** The default action recomputes every summary from the saved chains and repeats the start of 12 of them. A recount with separate code found no wrong number. A second method with separate code and other mathematics (expectation propagation, spreads fixed at `v8`'s middle values) rated 11 of the lists again. On the unchanged list its ratings differ from `v8`'s by 0.03 of their uncertainty. On the first 8 lists with the whole difference it moves the ratings by 0.18 of their uncertainty, the run by 0.20. The 40 invented lists have the measured spread (0.52). In 18% of their battles the other army becomes the larger one, and in the real comparison in 22 of 97.

**Mistakes, found and corrected.** Before the design was fixed, the invented errors were too large in the middle (typically 0.31 instead of 0.24, as a logarithm); now they follow the measured ones. The design does not say that in 6 of the 34 Civil War battles our own estimate also uses Bodart's number, which makes the two look a little more alike; the report says it. The report first called its ranges "nine of ten lists", but they hold 38 of the 40: a rounding error in the computer left out one list at each end instead of two. The words were corrected, the numbers are the same.

## Check of Harbottle's *Dictionary of Battles* (`harbottle-check-v1`), 2026-12-22

The forward test left open whether commander names help before 1789, because Bodart has too few battles of the same men. The owner approved the download of one possible second source, T. B. Harbottle's *Dictionary of Battles* (1904), and asked how many of its battles are usable ([report](../artifacts/harbottle-check-v1.md), [table](../artifacts/harbottle-check-v1.csv), [readings](../data/harbottle/v1/battles.json), [source](source-additions.md#harbottles-dictionary-of-battles-2026-12-22)). Usable means that the book gives what `v8` needs: a year, a winner and, for both sides, a named commander and the size of the army. No model was fitted and no rating changed.

**Primary-verified results.** The book is not enough.

| Land battles | before 1618 | 1618–1788 | since 1789 | All |
| --- | ---: | ---: | ---: | ---: |
| In the book | 560 | 253 | 561 | 1,374 |
| Also on Bodart's list | 0 | 146 | 281 | 427 |
| Not usable | 474 | 76 | 224 | 774 |
| **New and usable** | **86** | **31** | **56** | **173** |

- **Only 2 of the 31 would count before 1789:** Werben 1631 and Splitter 1679. A battle counts in the forward test if a commander already has 3 battles in earlier years. That makes 80 battles instead of 78. Since 1789 it would be 229 instead of 221, and before 1618 there would be none.
- **About 300 would be needed.** This follows from the 40 invented worlds of the forward test's trial: 292 battles for a clear answer in 80% of cases if `v8` is right (95% range 108 to 1,021). With 78 battles the chance is 39%, with 80 it is 40%.
- **In the new battles the larger army rarely won:** 51 of 157 times (32%), on Bodart's list 610 of 967 (63%). In 93 compared battles in which both books have a larger army, it won 38 by Harbottle's sizes and 48 by Bodart's (the winner is Bodart's both times; where Harbottle names one too, each book's own numbers and winner give 34 against 44 of 86). Ancient and colonial wars explain only a part, because from 501 to 1617 the larger army won 7 of 39 times. Mixed into the ratings, the new battles would make a larger army look less useful than it is in Bodart's. This was noticed only when the finished table was counted once more. Worked out beside the project: next to its opponent, the winner's army is smaller in Harbottle than in Bodart in 57 battles and larger in 36 (sign test, p = 0.04), by 11% on average (95% interval 1% to 19%). In a simple fit of the winner on the ratio of the armies, the slope (how much a larger army helps) falls from 0.73 on Bodart's list to 0.25 with the new battles added.
- **The books agree on winners, much less on sizes.** Of 113 compared battles, 101 have the same winner, 2 the other one, and in 10 Harbottle is unclear. The ratio of the armies typically differs 1.28 times, and in 22 of 97 battles the books disagree on which army was larger. No sides were mixed up: all 33 large or contrary differences were read again. Of 430 matched entries with a year, 18 have another year than Bodart.

**What it means.** The question of the commanders before 1789 stays open. A new version of the ratings from this book would gain little there and bring in less certain army sizes and a lopsided choice of battles. The comparison itself is useful: it shows how uncertain such numbers are, and `v8` takes them as exact ([roadmap](roadmap.md#next-queued-options)).

**How it was done.** A program splits the text into 1,902 entries and sorts them. All land battles that are not on Bodart's list and have an army size were read by eye, and every number and name used was checked against its entry by program. Matches with Bodart were proposed by a program from year, place and commanders. At the end all of them, and all battles since 1618 without one, were compared once more by the day of the battle, and every doubtful case was read next to Bodart's entry. Counting uses the forward test's own code and reproduces its 299 battles.

**Worked out beside the project.** Could the new battles test the finished `v8` once more? In 32 of the 173 `v8` knows a commander. If the model is right, names would show a clear gain on them in only about 9% of invented cases. Together with the 64 battles of the project's Civil War list it is about 19%, hardly more than with those alone. That is too weak. The gains of the 40 invented worlds before 1789 were computed from that trial's saved passes, which give the published gains for all rated battles exactly. They are stored with the readings, but the checks do not repeat the passes.

**Mistakes, found and corrected.** The first program did not read years printed as "480 B.C.", so 28 land battles had not been seen; 10 of them are usable. It overlooked army sizes after "over" and close to guns or distances. That added Mohács (1526), and five more battles that give only one size. It matched some battles wrongly, such as Bautzen with Lützen and a sea fight with a land battle. Looking through all matches did not find every error: only the comparison by day showed that three entries stood for the wrong one of two battles at the same place (Oporto 1809, Komorn 1849, Polotsk 1812), that Bodart lacks two others (Choczim 1769 as Harbottle tells it, Komorn in April 1849), and that 32 entries on Bodart's list had been missed, such as the Boyne 1690 and the second Bull Run 1862. None of these gives the sizes of both armies, so the usable battles stayed the same. One battle before 1789 was missing from the comparison (Krotzka 1739) and was added. Morat and Palermo are misprinted by 270 and 12 years. The check now fails if a land battle with these numbers has no answer.

## Forward test of commander names (`bodart-forward-test-v1`), 2026-12-22

The owner agreed to a test in which every battle is predicted only from earlier ones ([design](bodart-forward-test-v1.md), [report](../artifacts/bodart-forward-test-v1.md), [table](../artifacts/bodart-forward-test-v1.csv)). `v8`'s own tests had also known later years. That gave commander names a hint, because whoever is known from later years had probably won. The design, code, tests and a trial on invented winners were pushed first (`e17530c`), then the result of the single run (`fa7cd16`). `v8`'s model went through the 169 years with a battle, from 1619 to 1905. For each year it estimated everything anew from the years before and predicted the battles of that year.

**Primary-verified results.** Names pass on all four sets of battles. The gain is the log score with names minus the log score without them, added up over the battles.

| Battles | Number | Gain | Largest in 20 worlds in which commanders do not matter | Largest with 19 shuffled lists | Log loss with names, without names, with troop numbers only |
| --- | ---: | ---: | ---: | ---: | --- |
| **With a commander who has at least 3 earlier battles** | 299 | `+14.3` | +3.4 | +2.4 | `0.5185`, `0.5666`, `0.6551` |
| The same without Napoleon's | 245 | `+6.0` | +2.6 | +2.4 | `0.5547`, `0.5795`, `0.6545` |
| All | 995 | `+22.5` | +7.1 | +4.2 | `0.5911`, `0.6137`, `0.6690` |
| All without Napoleon's | 929 | `+14.7` | +6.2 | +4.0 | `0.6048`, `0.6207`, `0.6705` |

By the rule fixed in the design, a commander's earlier battles help to predict his next ones, and not only in Napoleon's case. The gain is about as large as expected if `v8` is right: 5 of 20 lists with winners invented by its rules gained more.

- **Ratings keep their promise.** In the 299 battles, ratings from earlier years promised 35.9 more wins than average commanders would have brought, and 35.6 came. That is `0.99` for each one promised (0.55 to 1.54), and `0.92` without Napoleon's battles (0.16 to 1.75).
- **With one or two earlier battles the help is not clear.** In the 249 battles in which no commander had more, names change the log loss by `-0.0076` (-0.0330 to +0.0120), and the model names fewer winners with them (176) than without them (185).
- **Names help a little even where nobody is known yet** (447 battles, `-0.0137`, -0.0244 to -0.0049). That can come from knowing better which earlier wins to credit to a nation.

**Worked out after the run.**

- **Mostly since 1789.** The 221 battles since 1789 bring `+13.5` of the `+14.3`. In the 78 before, the gain is `+0.8`, and 2 of 19 shuffled lists gained more. Even in the 20 invented worlds in which `v8` is right, the middle gain there was only +1.1. So these battles are too few, and for commanders such as Turenne, Eugene of Savoy or Frederick the Great the question stays open.
- **Napoleon counts most.** He commanded in 54 of the 299 battles, and they bring `+8.3`. If one more commander is left out with him, whoever he is, names still gain more than all 19 shuffled lists. The gain is then smallest without Wellington (`+4.2`).
- **Ratings below average again show nothing.** Only 72 of 389 cases are rated below average. In the invented worlds, where results have no influence on who fights again, it was half of them (middle value 195). So men with a poor record rarely got another battle. These 72 cases should have brought 36.6 wins, and 39.1 with average commanders. They won 43. Luck alone moves such a number by about 3.8.

**What it means for `v8`.** The hint had left open whether `v8`'s gain for hidden years was real. Here no such hint is possible, and names help clearly. `v8` did not change. Its report, the report on wins, the explorer and the README now say what came out.

**Before the design was fixed.** Everything was tried on invented winners. At first the gain over all 995 battles was to decide, with a mark of +3, at which the winners are 20 times as probable with names as without. The trial showed that this is not enough. A gain can come from battles in which nobody is known yet, and shuffled names alone reached +4.5. So the battles with a rated commander decide, and the marks come from worlds in which commanders do not matter and from shuffled lists. The second question could not rest on its interval alone, which would have spoken for the ratings in 2 of those 20 worlds. In 17 of the 20 worlds in which `v8` is right, the final rule finds that names help.

**How it was done.** At every step the chances are averaged over all possible ratings, while `v8` draws one set. Both ways give the same chances. For the same precision the averaging needs about a sixth of the computing time once 600 battles are known, and about two fifths with 300 (measured afterwards on invented winners). The trial took 100 passes through the years and the single run 41, in 19 minutes.

**Checks.** The default action recomputes every summary and repeats the first 12 years of 15 passes. A recount with separate code found no wrong number. A second method with separate code and other mathematics (expectation propagation instead of random draws, spreads fixed at `v8`'s middle values) predicted all 995 battles once more. Its chances typically differ by 0.005 from those of the module with the same spreads, which is the module's random noise, and the gains agree: `+18.1` and `+17.7` on the 299 battles. Both are larger than in the run, because these spreads come from all battles. The figures for the invented worlds before 1789 and below average, the recount and the second method were worked out beside the project and are not saved in it.

**Mistakes, found and corrected.** Before the run: the first rule was too weak (see above). A sentence prepared for one of the possible outcomes named a cause that the test cannot show. Another would have called almost any gain "within the range to expect", so the report now says how many invented lists gained more. After publishing: this entry gave a figure for the time saved by the averaging that had not been measured. It has been measured now.

**What follows.** What stays open are the commanders before 1789, and that needs more battles than Bodart gives. T. B. Harbottle's *Dictionary of Battles* (1904) could bring them ([roadmap](roadmap.md#next-queued-options)). It has not been downloaded.

## Wins above an average commander (`bodart-wins-above-average-v1`), 2026-12-22

The owner agreed to turn the ratings into wins above an average commander ([design](bodart-wins-above-average-v1.md), [report](../artifacts/bodart-wins-above-average-v1.md), [table](../artifacts/bodart-wins-above-average-v1.csv), [explorer](https://masonpetrosky.github.io/generalship/bodart/explorer.html)). The design, code, tests and a trial on invented winners were pushed first (`43e0b6c`), then the result of the single run (`09414a5`). For each battle of a ranked commander the model gives the chance of winning with him, and with an average commander in his place. The differences, added up over his battles, are his wins above average. It is called that and not WAR, because nobody has defined who the replacement would be.

**Primary-verified results.**

- **The list.** In the largest network Napoleon `+20.8` (+12.3 to +29.0); Frederick the Great `+3.4` (0.0 to +7.1); Wellington `+3.3` (+0.2 to +7.9); Archduke Karl `+2.8` (-1.2 to +7.0); Wittgenstein `+2.0` (0.0 to +4.1); Moreau `+1.8` (-1.8 to +5.0); Suvorov `+1.6` (0.0 to +3.2); Gouvion Saint-Cyr `+1.4` (-0.6 to +3.2). The ranges in brackets hold 95% of the draws.
- **Napoleon** won 56 of 66 battles. With an average commander in his place the model expects 33.7. Of the other 22.3, it credits him with 20.8 and leaves 1.5 to luck and to what it does not see.
- **Do the wins hold up in years hidden from the model?**

| Winners hidden | Battles | Promised | Came | Came for each promised (95% interval) |
| --- | ---: | ---: | ---: | --- |
| **Other years** | 502 | `63.0` | `54.5` | `0.86` (0.52 to 1.43) |
| Other years, without Napoleon's battles | 436 | `40.7` | `31.0` | `0.76` (0.27 to 1.55) |
| Other decades | 341 | `40.7` | `26.4` | `0.65` (0.27 to 1.56) |
| Other decades, without Napoleon's battles | 275 | `24.5` | `10.8` | `0.44` (-0.37 to 1.71) |

By the rule fixed in the design, the ratings keep their worth in years they were not estimated from. For hidden decades without Napoleon's battles the interval includes zero.

**What the check also showed, worked out after the run.** Commanders whom their other years put below average were promised 6.4 fewer wins than average ones and had 17.4 more. The reason is a hint that the design overlooked: a commander who loses a battle is often not given another. In `430` battles only one side's commander fought again in a later year, and that side had won `337` of them (78%). So whoever is known from later years had probably won the hidden battle.

- **The answer stands without the hint.** Where the model knew at least three of a commander's battles from earlier years, `0.89` wins came for each one promised (0.57 to 1.22). Those above average were promised 39.4 more wins and had 41.1 more. Those below again did no worse than average ones. So the list shows who stood out, not who was worse than average.
- **`v8` profits from the hint too.** Commander names lower its log loss by `0.0357` per battle for hidden years and by `0.0198` for hidden decades. In the battles without the hint it is `0.0206` (interval -0.0043 to +0.0524) and `0.0119` (-0.0058 to +0.0262), so neither gain is certain there. All earlier checks on hidden years and decades have the same weakness.
- **The final test does not rest on it.** In its 80 battles without the hint, names gain `0.0940` per battle, as much as in all 107 (`0.0904`). With so few battles that is not certain by itself (-0.0154 to +0.1540).

The reports on wins and on `v8` and the explorer now say so. The run files are unchanged.

**How it was done.** `v8` saved its ratings but not the chances in each battle. So 65 of its chains of random draws were repeated from their seeds and watched. Every repeated chain gave exactly the numbers that `v8` had saved. Nothing was fitted anew, and `v8` did not change.

**Before the design was fixed.** All trials used invented winners. The first draft replaced only a commander's lasting rating, and its 95% ranges held the true number in only 93% of cases. Longer chains did not help. With truths drawn from the model's own assumptions the ranges held 97%, so the code was not to blame. Counting his good and bad years as well was better in every respect that was checked, and the design does so. In the official trial its ranges held 95% in 36 worlds like `v8`'s and 94% in 18 others.

**Checks.** The default action recomputes every summary, repeats the start of several chains and compares the printed files. A recount with separate code found no wrong total, range or place. In all 332 battles with ranked commanders on both sides, the two sides' chances add up to 1. A fit with a different method gave wins above average that correlate `0.9994` with these, and the same first ten in the same order; it put no commander more than 16 places away.

**Mistakes, found and corrected.** The prepared report had no words for the case that commanders below average did better than average, and printed "6.4 fewer were promised, and it was -17.4". It also called a root mean square the "typical" size of a number. The published run (`09414a5`) still has that wording. The report was changed after the run in these points, and the part on the hint, a word on surprising places and the two other results for Napoleon were added.

**What follows.** The best next step is a test without the hint: predict each battle only from earlier ones ([roadmap](roadmap.md#next-queued-options)). It needs new fits but no new data. For battles that no fit has seen, T. B. Harbottle's *Dictionary of Battles* (1904) is a possible source; it has not been downloaded. The project's own Civil War list would be too weak: only `64` of its battles that are new to `v8` have troop numbers for both sides and a commander whom `v8` knows, and `35` more lack a troop number. If the model is right, commander names would show a clear gain on the 64 in only 19% of cases (computed without reading their winners).

## Bodart ratings v8: every usable battle of the book, 2026-12-22

The owner agreed to build `v8` ([design](bodart-ratings-v8.md), [report](../artifacts/bodart-ratings-v8.md), [table](../artifacts/bodart-ratings-v8.csv), [explorer](https://masonpetrosky.github.io/generalship/bodart/explorer.html)). The design, battle list, code and tests were pushed first (`3008250`), then the result of the single fit (`f35062b`). `v8` uses the model of `bodart-spreads-v1`, which had passed the test on unseen battles, and all 995 usable land battles of the book: the 888 of `v7` and the 107 of the test. It needed no new source.

**Primary-verified results.**

| Log loss per battle on the 995 battles | Other decades | Other years |
| --- | ---: | ---: |
| Troop numbers only | `0.6667` | `0.6653` |
| + nations | `0.6109` | `0.5750` |
| `v7`'s model | `0.5955` | `0.5682` |
| **+ commanders: `v8`** | `0.5910` | `0.5393` |

- **Commander names help to predict other decades:** `-0.0198` per battle (95% interval -0.0317 to -0.0047), and other years `-0.0357` (-0.0617 to -0.0152). `v7` had left the first question open. If every decade counts the same, the changes are `-0.0035` (-0.0221 to +0.0153) and `-0.0176` (-0.0365 to +0.0035).
- **Against `v7`'s model** the change is `-0.0045` (-0.0239 to +0.0101) for other decades and `-0.0290` (-0.0787 to +0.0068) for other years. Both intervals include zero.
- **The order.** 186 commanders are ranked (`v7`: 167). The largest network now has 293 commanders, 90 of them ranked (`v7`: 219 and 71), and reaches back to Frederick the Great. It is led by Napoleon `+2.64`, Wellington `+2.10`, Bianchi `+1.97`, Suvorov `+1.81`, Wittgenstein `+1.61` and Frederick `+1.49`. Eugene of Savoy `+1.93` comes before Marlborough `+1.29` in the network of 1688–1717. Only Napoleon's interval excludes zero (1.34 to 3.94).
- **The spread between commanders** is `1.35` (0.86 to 1.89), where `v7` assumed 0.5 and the spreads study found `1.18`. Counted in troops, one step is worth 99% more (63% to 152%).

**Reading it.** These points were worked out after the fit and decide nothing. The extra fits are not saved here.

- **The gain is not only Napoleon's.** Over the 929 battles without him, commander names save `0.0121` per battle for other decades (0.0011 to 0.0246) and `0.0247` for other years (0.0094 to 0.0467). His 66 battles supply 43% of the whole gain for other decades and a little over a third for other years. The models had still learned from his other battles.
- **It comes from some decades more than others.** Without Napoleon, names help to predict 16 of the 29 decades. The 1870s gain most, the 1760s lose most.
- **The order moved little.** For the 71 commanders whom `v7` and `v8` both rank in the largest network, the rank correlation is 0.89. The new battles alone leave it at 0.95 or 0.96, the new model alone at 0.93 or 0.94, depending on which is changed first.
- **The limit on the spreads matters little.** Beforehand every spread from 0 to 2 is taken to be equally likely, and the ranges of nations and commanders end close to 2. With a limit of 4, commanders have a spread of `1.47` (0.95 to 2.17). The estimates grow by about 10%, the rank correlation is 0.999, and nobody moves by more than 4 places, but Bianchi and Wellington swap.
- **Two places need a word.** Bianchi is third after three victories, two of them over armies more than twice the size of his: Davout's at Pressburg (1809) and Murat's at Tolentino (1815). Alvinczy is seventh with two wins and two losses, all against Napoleon.

**Checks.** A recount of the records, networks, ranks, ranges and scores from the battle list and the saved draws found no difference. A second fit with separate code and another method, the most likely ratings at the median spreads, gives nearly the same order in the largest network (rank correlation 0.998, at most 6 places apart). The same method predicts other decades with a log loss of `0.5885`, where the run has `0.5910`, and `0.6108` without commanders, where it has `0.6109`.

**A mistake in a check.** After the fit, the routine that repeats the first steps of 13 chains failed for 5 of them. The mistake was in the routine: it kept the first steps, while the fit throws them away, and keeping one takes extra random numbers for the 31 ranked commanders whose battles all fall in one year. The test had no such commander. The routine now does what the fit did and reproduces all 13 starts exactly. No number of the run changed.

**Added to the report after the fit:** two sentences in the opening, on the easier task of the final test and on decades that count the same; the paragraph on surprising places; the sentence with the changes when every decade counts the same; and the limit on the spreads.

**What follows.** The ratings can now be turned into wins above an average commander, the WAR-style number of the first direction. A fresh test needs another source, because Bodart's book has no unseen battle left. Both are in the [roadmap](roadmap.md#next-queued-options).

## One test on every battle the model had never seen (`bodart-final-test-v1`), 2026-12-22

The owner agreed to use the reserved entries of 1814–1815 for one test, together with the 69 battles made ready for `v8` ([design](bodart-final-test-v1.md), [report](../artifacts/bodart-final-test-v1.md), [table](../artifacts/bodart-final-test-v1.csv)). Each step was pushed before the next began: the design, code and tests (`2e359e4`), the list of battles (`bc723cb`), every prediction (`06b2dbf`) and the single comparison with the winners (`69e24de`). After the run, one sentence and one link were added to the report.

**Primary-verified results.** The gain is the log loss per battle that the model of `bodart-spreads-v1` saves against a simpler one.

| Question | All 107 battles | The 89 without Napoleon |
| --- | --- | --- |
| Do commander names help to predict who won? | `+0.0904`, **yes** | `+0.0430`, **yes** |
| Is the whole model better than troop numbers alone? | `+0.1395`, **yes** | `+0.1173`, **yes** |
| Is it better than `v7`'s model? | `+0.0572`, **yes** | `+0.0598`, **yes** |

A yes needed a larger gain than in 95% of 10,000 invented worlds in which the simpler model is right. Each of the six was larger than in at least 99.8%. Log loss is `0.5086` for the new model, `0.5658` for `v7`'s, `0.5989` with nations but no commanders and `0.6481` with troop numbers only. The four called 78, 76, 71 and 74 of the 107 battles right, so names improve the chances more than the number of right calls. By the rule fixed in advance, `v8` uses the new model. A separate recount from the page readings and the saved draws gave the same totals.

**Reading it.** These points were worked out after the run and decide nothing. The extra fits are not saved here.

- **Part of the gain is probably luck.** Even if the new model is right, names were expected to save only 4.0 in total, and they saved 9.7. As much as that comes up in 6% of the worlds the model describes.
- **Both parts of the list agree.** Against the model without commanders, the gain in the 69 battles from other years is larger than in 99.1% of its worlds, and in the 38 of 1814–1815 larger than in 99.9%. Without Napoleon it is 98.9% and 99.0%.
- **Napoleon's old battles matter too.** The second column leaves out his new battles, but the models had learned from his 48 old ones. Fitted without those as well, names save `+0.0312` per battle instead of `+0.0430`, still more than in 99.4% of the worlds. About a quarter of the gain in other men's battles therefore comes from what his old ones teach the model, probably about France.
- **The names carry over to other years, but mostly to nearby ones.** 61 of the new battles have a commander whom the old list knows, but only from other years. They supply 8.5 of the 9.7, and without Napoleon 2.8 of 3.8. The 20 with a commander known from the same year supply 0.3. In 33 of the 61 the nearest known battle is one year away, often in the same war, and in only 3 it is more than five. The test says little about longer gaps.
- **Not all of it comes from the names themselves.** The 26 battles without a known commander supply 0.8. A model with commanders also judges nations and troop numbers differently.
- **No single battle decides it.** Without Napoleon's battles and the three where names helped most, the gain is still larger than in 98.5% of the worlds.

**The reserved battles.** The reserve had 52 entries, 40 of them land battles. All 40 were read from the scans of pp. 469–489 ([readings](../data/bodart/final-test-v1/readings.json), [names and nations](../data/bodart/final-test-v1/decisions.json)). They agree with the transcription of October wherever it gives a value, except for one size class that Bodart's errata correct. 38 can be used. Namur and Belfort print no troop numbers. At Gilly only the numbers that fought are printed. They stand for the totals, as at Sandepu (1905) in `v7`, and without Gilly no answer changes. With two more spellings, the index rule settled 78 of the 81 names in the usable battles. Avis, Ney and the Starhemberg of 1814 have no entry. Seven sides are called only "Verbündete" (allies) and have `v7`'s code for that.

**Correction.** The entry [on what such a test could show](#what-one-test-on-all-unseen-battles-could-show-2026-12-22) says that the 31 and the 38 battles had never been in a fit. Melegnano (1859) was in `v1` to `v5` and three studies of that time, with another losing commander. Four battles of 1806–1811 were in two early studies of troop numbers alone. None was in `v6`, `v7` or the studies that led to the new model. The design also describes [two slips](bodart-final-test-v1.md#10-what-was-already-seen) before the test, in which a little more was displayed than intended.

**What follows.** The reserve is used up, and Bodart's book has no unseen battle left. Later models can be compared by leaving out years or decades, but a fresh test needs another source. `v8` can now be built from 995 battles: the 888 of `v7` and these 107. It would have 982 commanders, 186 of them with the three battles needed for a ranking (`v7`: 167). The test treated Leslie and Fairfax at Marston Moor as different men from their namesakes. `v8` can do the same unless a source settles it.

## The last 30 pages, 2026-12-22

The owner approved the download of the last 30 battle pages of Bodart that had no scan here ([sources](source-additions.md)). All 55 land battles on them have been read ([readings](../data/bodart/ratings-v8/page-readings.json), [commanders](../data/bodart/ratings-v8/page-battles.json)). Nothing was fitted to them, no rating was compared with their results, and no reserved entry was opened. One simple count was displayed while the list was checked: the larger side won 25 of the 38 new battles.

| Land battles on the 30 pages | |
| --- | ---: |
| New and usable, among them Denain, Maxen, Ticonderoga and Burkersdorf | 36 |
| New and usable, under joint command: Stuhm and Malplaquet | 2 |
| New, but a troop number or a commander is not printed | 4 |
| In `v7` from machine-read text, now checked | 13 |

**The whole book.** With the 31 joint commands below, 69 battles are ready for `v8`, which would have 957 battles and 965 commanders. Of the 1,042 land battles found in the book, 40 are reserved and 45 cannot be used: 22 lack a troop number, 18 a commander, and 5 are printed as undecided. The reserved ones are now the only land battles whose troop numbers have not been checked against the page.

**A wrong number in `v7`.** Twelve of the 13 machine-read battles had the right troop numbers. At Lutternberg (1762) the losers had 13,000 men, not 18,000. Their printed loss of 2,400 is given as 18.5%, which fits only 13,000. `v7` stays as published, and `v8` will use the right number. The 13 battles now have their losses too, as far as Bodart prints them.

**How the readings were checked.** Every number was compared with the machine-read text of the page. Where the two differed and Bodart's own sums did not already settle it, the place was enlarged. The scan bore out the reading each time: the machine takes bold 2s for 8s or 9s, 3s for 8s and 5s for 6s. The code repeats Bodart's sums and percentages. One sum is wrong in print: at Wangen, 300 and 400 are added up to 1,000.

**Misprints.** Kloster Camp is printed under 1759 but belongs to 1760. It stands between October and November 1760, and two lists elsewhere in the book give that year. The errata correct "Montealm" at Ticonderoga to Montcalm. "Marlhorough" at Wanghe is read as Marlborough.

**The names.** `v7`'s rule settled 97 of the 104 names in the usable battles, with two more spellings. Seven were decided by hand, three of them as in `v7`. Only the Duke of Pfalz-Zweibrücken (Strehla, 1760) is new without an index entry.

**A further check for gaps.** Outside 1814–1815, the machine text shows 665 land battles of the printed index legibly. Each is in the list or stands in the book under another heading, such as an assault, with one exception: Malplaquet.

**What they add.** Counting the joint commands, 13 more commanders than in `v7` would reach the three battles needed for a ranking: Marlborough (6 battles), Laudon and Broglie (4 each), Villars, Villeroi, Soubise, Rohan, Kléber, Burgundy, Braunschweig-Bevern, Frederick William of Brandenburg, Max Emanuel of Bavaria and Charles Emmanuel of Sardinia. The largest network grows from 219 to 274 commanders.

## What one test on all unseen battles could show, 2026-12-22

The model of `bodart-spreads-v1` was chosen on `v7`'s 888 battles. Apart from the reserved entries, two groups of battles have never been in a fit: the 31 with joint commands and about 38 usable ones on the 30 pages without a scan. This calculation asks what a test on all of them could show. Every winner was invented from the models' own draws. No result of a new battle was compared with a prediction, and no reserved entry was opened.

**The criterion matters.** The earlier figures for the final test (34% and 59%) asked for a clearly better average log loss. `v7`'s shuffled-name tests ask something else: is the gain larger than in 95% of worlds in which the names carry no information? The table uses this second criterion, with invented winners instead of shuffled names.

| If the new model is right, how often is it clear that | 40 reserved battles | the 69 others | all 109 |
| --- | ---: | ---: | ---: |
| commander names carry information | 30% | 38% | 52% |
| the whole model is better than troop numbers | 87% | 98% | 100% |
| the new model is better than `v7`'s | 49% | 61% | 79% |

If `v7`'s model is right instead, the first two rows are 8%, 21% and 21%, and 70%, 86% and 97%. The third is then 5% by construction. By the older criterion all 109 battles would give 32%, 79% and 42%.

**Stand-ins.** The battles of 1812–1813 stand in for the reserved ones, as before. For the unread pages the machine-read text supplies years, nations, troop numbers and commanders as far as it is legible, and missing troop numbers were drawn from `v7`'s list. Using only half of the draws moves a figure by at most 3 points. This was a planning calculation, and its code is not kept in the repository. With 90 usable battles instead of 109 the last column becomes 46%, 99% and 72%.

**What follows.** One test on all unseen battles tells more than the reserved ones alone, but only if it is made before these battles are added to the ratings. The suggested order is therefore: read the 30 pages, fix one test for all unseen battles, run it once, and then build `v8` from everything. Using the reserved entries remains the owner's decision.

## Joint commands ready for v8, 2026-12-22

`v7` left out 33 battles because Bodart names two or more commanders for one side. 31 of them can now join the list. Nothing was fitted to them.

**The model.** `bodart_spreads` now accepts a side with several commanders and counts it as the average of their ratings. Sides with one commander are calculated as before, and the saved study still verifies. The sampler stays exact: in a test where its draws have to keep the distribution they start from, all ten quantities that were followed ended within 1.6 standard errors of the right value.

**The names.** Each of the 81 men was matched to Bodart's printed index by `v7`'s rule ([record](../data/bodart/ratings-v8/joint-commands.json)). Twelve needed a decision by hand: ten have no entry, one entry leaves the page out, and in one case two entries fit. For 13 of the battles there was no full reading that also gave the nations. They were read from their scans ([readings](../data/bodart/ratings-v8/joint-readings.json)) and agree with the older readings of the same pages and with the Napoleonic transcription.

**Two battles stay out.** The page with Stuhm (1629) has no scan here. For Mentana (1867) the winners' printed 3,000 men are the papal troops alone, without the French brigade that fought beside them. `v6` had used that number.

**One judgement.** For Melegnano (1859) the errata name "die Brigaden Boér und Roden" as the losers. The page lists the Austrian major general Boér among the dead, so the brigades are taken to be named after the men who led them.

**What they add.** The list would grow from 888 to 919 battles and from 885 to 923 commanders. Eight more commanders reach the three battles needed for a ranking: Marlborough (from 2 to 4), Kléber, Laudon, Soubise, Burgundy, Frederick William of Brandenburg, Max Emanuel of Bavaria and Charles Emmanuel of Sardinia. The largest network grows from 219 to 238 commanders.

**Still open.** The index has one entry for Leslie at Marston Moor (1644) and Dunbar (1650), and one for Fairfax at Marston Moor and Naseby (1645). Each may stand for two men. This has to be settled with a source before the design of `v8` is fixed.

## How much do commanders differ, and how much do nations? (`bodart-spreads-v1`), 2026-12-22

`v7` assumes how far apart nations and commanders are. This study estimates it from the results of the same 888 battles ([design](bodart-spreads-v1.md), [report](../artifacts/bodart-spreads-v1.md), [table](../artifacts/bodart-spreads-v1.csv)). The owner had left the choice of work to the primary overnight. The design, code, tests and 192 invented worlds were pushed as `9074b65` before the single run on the real winners. After the run the wording of the report was improved, and a comparison with `v7` counted in troops was added and marked as worked out after the run.

**Model.** `v7` with estimated spreads and two new parts: a nation's strength at the time, which fades over the years, and a commander's single years. A spread is the standard deviation of a part, called one step below. All spreads are estimated together with the ratings, by random draws from their joint distribution.

**Primary-verified results** (medians with 95% ranges):

| Differences between | Spread, log-odds | One step is worth, in troops | Share of the differences |
| --- | --- | --- | --- |
| Troop numbers | | | `15%` (9% to 22%) |
| Nations, lasting | `1.42` (0.29 to 1.97) | `105%` (16% to 205%) | `32%` (2% to 55%) |
| Nations, at the time | `1.31` (0.72 to 1.95) | `95%` (46% to 187%) | `27%` (9% to 57%) |
| Commanders, lasting | `1.18` (0.72 to 1.80) | `83%` (51% to 140%) | `23%` (10% to 40%) |
| Commanders, in one year | `0.27` (0.01 to 0.90) | `15%` (1% to 53%) | `1%` (0% to 10%) |

Commanders differ in a lasting way. None of the 2,000 saved draws puts their spread below 0.1, while some did in each of the 96 invented worlds without lasting differences. Against `v7`, log loss per battle changes by `-0.0079` [`-0.0281`, `+0.0078`] for other decades (to `0.5927`) and by `-0.0229` [`-0.0666`, `+0.0070`] for other years (to `0.5539`). Both changes are below zero, so by the rule fixed in the design the next version estimates its spreads. Both intervals include zero, so the gain itself is not certain.

**Reading it.** These points were worked out after the run and decide nothing. The last five come from extra runs whose draws are not saved here.

- **Part of the rise from 0.5 to 1.18 is a change of scale.** The slope for troop numbers rises too, from `1.11` to `1.96`. Counted in troops, one step was worth 57% in `v7` and is worth 83% here, and 57% lies inside the new range. Napoleon goes from about 2.7 to about 3.0 times his numbers.
- **The gain over `v7` is uneven.** The 32 battles between France and Prussia in 1870–71 supply 44% of it for other years, and the 23 between Russia and the Ottomans in 1877–78 supply 52% of it for other decades. Without these wars the changes are `-0.0134` and `-0.0039`.
- **The spread comes from the names.** The model was fitted to the real winners again, but with the commander names shuffled among the sides that one nation fought in the same decade, as in `v7`'s name tests. The estimate falls from `1.18` to typically `0.25`, and the largest of 99 shuffles gives `0.74`. With names shuffled within one nation and year, 20 shuffles give typically `0.31` and at most `0.86`.
- **Commanders help within the new model.** Compared with the same model without its commander parts, they change log loss by `-0.0169` [`-0.0278`, `-0.0037`] per battle for other decades and by `-0.0247` [`-0.0322`, `-0.0163`] for other years. Leaving Napoleon's battles out of the comparison, it is `-0.0092` [`-0.0158`, `-0.0012`] and `-0.0177` [`-0.0283`, `-0.0093`]. With decades weighted equally, the gain stays for other years (`-0.0181` [`-0.0324`, `-0.0030`]) and is gone for other decades (`+0.0002` [`-0.0152`, `+0.0187`]).
- **The limit of 2 on every spread** does not decide the result for commanders. With a limit of 4 their spread is `1.25` (0.74 to 1.94). The lasting spread between nations becomes `1.59` (0.17 to 3.01), so that range does depend on the limit.
- **The eras agree.** Fitted separately to the battles before 1792 (270), of 1792–1815 (407) and after 1815 (211), the model puts the lasting spread between commanders at `1.19` (0.19 to 1.95), `0.94` (0.41 to 1.65) and `1.24` (0.16 to 1.95). Each era alone says little.
- **What the final test could show if this model is right.** The calculation under [Preparing v8](#preparing-v8-2026-12-22) was repeated with it. 40 battles would clearly show that commanders improve the predictions in 34% of cases, against 11% under `v7`'s model. They would clearly show that the whole model improves on troop numbers in 59%, against 28%.

## May a nation's rating change over time? (`bodart-nation-drift-v1`), 2026-12-22

A test suggested by `v7`'s largest misses ([design](bodart-nation-drift-v1.md), [report](../artifacts/bodart-nation-drift-v1.md), [table](../artifacts/bodart-nation-drift-v1.csv)). The owner had left the choice of work to the primary overnight. The design, code, tests and simulations with invented winners were pushed as `3d07846` before the single run. After the run the wording of the report was improved, and one section on why the two answers differ was added and marked as worked out after the run.

**Model.** `v7` with one change: a nation has a rating for every decade in which it fought, and the link between two of them halves every 200 years.

**Primary-verified results** (log loss, lower is better):

| Predicting | Model | Per battle | Decades weighted equally |
| --- | --- | ---: | ---: |
| Other decades | + one rating per nation | `0.6132` | `0.6266` |
| Other decades | + one rating per nation, and commander (`v7`) | `0.6006` | `0.6230` |
| Other decades | + drifting nation ratings | `0.6142` | `0.6113` |
| Other decades | + drifting nation ratings, and commander | `0.6013` | `0.6091` |
| Other years | + one rating per nation | `0.5972` | `0.6058` |
| Other years | + one rating per nation, and commander (`v7`) | `0.5768` | `0.5900` |
| Other years | + drifting nation ratings | `0.5761` | `0.5817` |
| Other years | + drifting nation ratings, and commander | `0.5596` | `0.5719` |

Drift minus `v7` is `-0.0172` [`-0.0525`, `+0.0049`] per battle for other years and `+0.0007` [`-0.0208`, `+0.0143`] for other decades. With decades weighted equally it is `-0.0181` [`-0.0388`, `-0.0009`] and `-0.0138` [`-0.0295`, `+0.0005`]. It beats 999 of 999 invented worlds in which nations never change for other years (pass) and 774 for other decades (not shown). Without the 23 battles of 1877–78 between Russia and the Ottomans, the changes are `-0.0100` and `+0.0101`. By the rule fixed in the design the result is **mixed**, and one rating per nation stays.

**Reading it.** These points were worked out after the run and decide nothing.

- Drift gains where the model can still see the rest of the war: `-0.0273` per battle in the 703 battles whose two nations also met in other years of that decade, `+0.0211` in the other 185.
- A gain this large for other years, with none for other decades, came up in 1 of 1,494 invented worlds. Neither one rating per nation nor a slow drift describes the results well. An army's strength seems to change from war to war.
- With drifting nations, commander names still pass both shuffled-name tests (999 and 960 of 999). The ranking hardly moves: the rank correlation with `v7` in the largest network is `0.99`. Seven of the ten commanders whose estimates move most fought in 1870–71 or 1877–78, such as Osman Pasha (`+0.49` to `+0.30`) and Friedrich Karl of Prussia (`+0.49` to `+0.31`).

## Preparing v8, 2026-12-22

Groundwork for the next version of the ratings. It uses only sources already in the repository. Nothing was fitted to new battles, and none of the 52 entries reserved for the final test was opened.

**One battle is missing from the machine-read table.** Malplaquet (1709) is on p. 160, where the layout file has broken coordinates and the heading was lost. No other gap was found. The number of battle headings in the book's plain text matches the table on every page except this one and three where the difference is explained. Outside the pages with entries of 1814–1815, each of 1,377 place descriptions was also matched to a row, 44 of them by hand. The book therefore has at least 1,042 land battles, not 1,041. Bodart names both Marlborough and Eugene for Malplaquet, so `v7` would have left it out as a joint command. There is no scan of p. 160 here.

**Joint commands.** 25 of the 33 battles left out for this reason already had full page readings. Seven more were known only from the Napoleonic transcription: Weissenburg (p. 285), Rawka (p. 292), Schänzel (p. 294), Quibéron (p. 303), Lübeck (p. 376), Innsbruck (p. 406) and Chiclana (p. 422). They were compared with their scans, and the names, troop numbers and losses all agree. Only Stuhm (p. 53) has no scan. In the 32 battles 59 men share a command; 31 of them also have battles of their own in `v7`.

**How to share the credit.** Three ways were compared on invented results: leave these battles out, credit only the first man named, or credit the average of the commanders' ratings. The invented truth was in turn the average, the better man, the first named and the worse man, with 60 draws each. For the 59 men, crediting the average came closer to their true ratings than leaving the battles out in all four cases, and closer than crediting the first named in three. The differences are small (`0.0015` to `0.0029`, against a typical error of `0.49`), because 32 battles say little about 59 men. This is a suggestion for the design of `v8`.

**What the final test could show.** At most 40 of the 52 reserved entries are land battles. To see what 40 battles can show, the 68 battles of 1812–1813 stood in for them. They were predicted by `v7`'s model fitted without those two years, and winners were invented from the ratings and their uncertainty. In each draw, 40 of the battles were compared with a one-sided 95% test.

| If this is true | Commanders clearly improve on troop numbers and nation | The whole model clearly improves on troop numbers |
| --- | ---: | ---: |
| `v7`'s estimates are right, within their uncertainty | 11% | 28% |
| Commanders differ twice as much as `v7` assumes | 33% | 27% |
| Commanders differ three times as much | 49% | 31% |

Whatever the truth, one look at 40 battles will probably not settle the question.

## Bodart ratings v7 (`bodart-ratings-v7`), 2026-12-22

The current ratings ([design](bodart-ratings-v7.md), [report](../artifacts/bodart-ratings-v7.md), [table](../artifacts/bodart-ratings-v7.csv)). The owner chose to build v7 once the page readings were finished. The design, code, tests and battle list were pushed as `8e1bc50` before the single fit. It uses [14 new page scans](source-additions.md), downloaded with the owner's approval. After the run only the wording of the report changed, and one paragraph on the new battles was added and marked as worked out after the fit.

**Battle list.** 888 battles, 1619–1905, 875 with checked troop numbers: v6's 674 without Mentana, 145 from the page readings and 70 read for v7. The other land battles found in the book are reserved (40), on pages without a scan (40), under joint command (33), without a troop number (18) or a commander (17) for one side, or undecided (5).

**Corrections to earlier statements.**

- v6's report, the README and the roadmap said that 66 battles were missing from v6 by mistake. That was too low. It counted only battles whose troop numbers the machine had read, and missed others such as Leipzig, Malojaroslavets and Abukir.
- Losses for 33 battles of 1792–1815 were missing from v6 although Bodart prints them for both sides, because an extraction step had dropped them. Wolkowisk 1812 had the subtotal 1,300 instead of 1,800. Only the graded model uses losses.
- Bodart's own index is not complete. It has no entry for Ney or Desaix, among others, and 40 of its entries leave out or misprint a page needed here. Those sides are settled by hand, each with its reason.

**Primary-verified results** (log loss, lower is better; equal odds score `0.6931`):

| Predicting | Model | Per battle | Decades weighted equally |
| --- | --- | ---: | ---: |
| Other decades | Troop numbers only | `0.6693` | `0.6917` |
| Other decades | + nation | `0.6132` | `0.6266` |
| Other decades | + nation and commander (v7) | `0.6006` | `0.6230` |
| Other years | Troop numbers only | `0.6698` | `0.6916` |
| Other years | + nation | `0.5972` | `0.6058` |
| Other years | + nation and commander (v7) | `0.5768` | `0.5900` |

On the 673 battles both rated, v7 minus v6 across decades is `-0.0007` [`-0.0131`, `+0.0151`] per battle and `-0.0005` [`-0.0355`, `+0.0330`] with decades weighted equally: a tie.

**Do the names still matter?** v6's two tests were repeated on this list without Napoleon (840 battles). Real names beat 998 of 999 shuffles when predicting other years and 965 of 999 when predicting other decades. Both pass; v6 had 966 and 826. By the rule fixed in the design, the report and explorer call the evidence across decades unsettled, because most of the battles are the same.

**A fresh test of v6.** The 215 new battles were predicted by v6's model, fitted to its own 674. Log loss per battle is `0.6731` from troop numbers alone, `0.6468` with nation and `0.6285` with commanders. Without Napoleon (205 battles, fitted to 636), real names beat 997 of 999 sets of shuffled ones (pass). Simulations before the fit gave this test only a 22% chance of passing if v6's estimates were exactly right, and 5% if commanders added nothing, so the design counts a pass as modest support.

**Reading it.** These points were worked out after the run and decide nothing.

- The clear pass suggests that commanders differ more than v6's estimates say, which the model pulls toward zero on purpose. With differences twice as large, the test would pass about half the time (52%); three times, 78%.
- Commanders take log loss across decades from `0.6132` to `0.6006`, a change of `-0.0126` [`-0.0190`, `-0.0046`]. With decades weighted equally they add only `-0.0036` [`-0.0108`, `+0.0047`], and without Napoleon `-0.0039` per battle.
- The new battles are harder to predict from other decades: v7 scores `0.6899` on them, troop numbers alone `0.6755` and nation without commanders `0.6980`. v7 falls behind troop numbers there because of the war of 1877–78. The Ottomans won 9 of its 23 battles, but in other decades they won 19 of 74, mostly with the larger army, so v7 gave them 12% on average. Without that war the three scores are `0.6561`, `0.6786` and `0.6634`.
- Grant (`+0.37`) and Lee (`+0.22`) now lead the Civil War network. Osman Pasha (`+0.49`) and Mukhtar Pasha (`+0.43`) are ranked for the first time, helped by the low estimate for the Ottomans.
- The order moved little: among the 63 commanders ranked in the largest network of both versions, the rank correlation is `0.92`.

## Bodart page readings for 1716–1905 (`bodart-page-readings-v1`), 2026-12-22

All 293 land battles that Bodart prints for 1716–1748, 1764–1791 and 1816–1905, read from the page scans ([report](../artifacts/bodart-page-readings-v1.md), [method](bodart-page-readings-v1.md), [table](../artifacts/bodart-page-readings-v1.csv)). These are the years where the machine-read table is weakest: it lists 268 land battles for the three periods, and v6 has 125 of them. This was a reading job. No model was fitted, and `bodart-ratings-v6` is unchanged. The owner approved the 137 page downloads on 2026-12-22.

| Period | Read | In v6 | New and ready | New, mixed kind | New, not usable |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1716–1748 | 45 | 11 | 25 | 4 | 5 |
| 1764–1791 | 25 | 8 | 9 | 3 | 5 |
| 1816–1904 | 221 | 108 | 93 | 9 | 11 |
| 1905 | 2 | 0 | 2 | 0 | 0 |
| Total | 293 | 127 | 129 | 16 | 21 |

**For the next ratings version.**

- 129 battles are ready under the first list's entry rule. 41 of them are on v6's list of 66 battles missed by mistake, and the pages confirm all 41. With the 25 other battles on that list, and without Mentana, v7 could have 827 battles.
- 16 more are mixed kinds, such as `ÜBERFALL und TREFFEN` (surprise attack and battle). Whether to let them in is a design choice; v6 has three.
- 21 of the new battles cannot be used: one undecided, seven with two commanders on one side, eight with no commander named, four with no troop number and the `KÄMPFE` (fights) at Dijon.

**Errors in v6.** 115 of its battles here had unchecked troop numbers, and 21 of those are wrong. In 12 of the 23 wrong numbers a 3 was read as an 8, as at Spicheren (85,000 for 35,000) and Saint-Quentin (83,000 for 33,000). Mentana 1867 should leave, because Bodart names two commanders for the winners. 60 of its 254 commander names here have misread or stray letters (this entry first said 61, counting Mentana, where only the second commander is missing). All 12 battles checked earlier agree with this reading. The [list of changes to v6](../artifacts/bodart-page-readings-v1-v6-changes.csv) gives every old and new value.

**Errors in the machine table.** The pages change 500 of its values. The ones that matter most are 182 troop numbers (49 misread, 133 blank) and 16 years (6 misread, 10 blank); the rest are mainly small slips in names, places and dates. It misses one battle entirely, Francavilla 1719. It never swapped winner and loser.

**Checks.** Each number was compared with the machine text and with Bodart's own sums and percentages; numbers that none of these confirmed, and all 49 corrected troop numbers, were read a second time on enlarged crops. Each number's side was confirmed separately, and names, places and dates were read again for 72 battles. Nothing changed. 24 lines of Bodart's errata apply; two matter for ratings: Melegnano 1859 loses its single commander, and the Japanese loss at Liao-jang 1904 rises from 17,500 to 24,000.

**Reserved battles.** The search for missed battles displayed the machine text of the headings and first lines of two reserved 1815 entries on p. 489 (Belfort and Hausbergen). Nothing was recorded from them and nothing was fitted.

## Bodart ratings v6 (`bodart-ratings-v6`), 2026-12-22

The current ratings ([design](bodart-ratings-v6.md), [report](../artifacts/bodart-ratings-v6.md), [table](../artifacts/bodart-ratings-v6.csv)). On 2026-12-21 the owner admitted nation and commanders to the model and approved adding the Louis XIV battles and correcting v5's errors. The design, code, tests and battle list were pushed as `5a3f061` before the single fit. No new sources or downloads. After the run only the wording of the report changed, and the list of missing battles below was added.

**Battle list.** 674 battles, 1619–1904, 540 with checked troop numbers. v5's 624, plus 50 from the wars of Louis XIV, whose checked readings also replace 13.

**Errors corrected in v5.** Every change cites a second place in Bodart's own book.

- Five years misread by the machine: Homs, Oltenitza, Gettysburg, Cedar Creek and Bentonville. The Louis XIV work had flagged three doubtful years.
- 50 commanders were split over 108 spellings, among them Murat, Sherman, Haynau, Souham and Schérer. Ranked commanders rise from 93 to 121.
- Two labels each joined two men: Charles IV with Charles V of Lorraine, and two Russian generals named Fermor.
- Bodart's errata (pp. 915–916) make Melegnano 1859 a joint command, so it leaves, and name the winner at Warburg 1760, which enters.
- Six sides had the wrong nation in the map used for the robustness test.
- The designs of v5 and of the Thirty Years' War run misstate the troop-number prior (SD 10; the code used 2), and v5's misstates one graded-model penalty (0.01; the code used 0.25). Their published numbers are what the code computed.

**Primary-verified results** (log loss, lower is better; equal odds score `0.6931`):

| Predicting | Model | Per battle | Decades weighted equally |
| --- | --- | ---: | ---: |
| Other decades | Troop numbers only | `0.6712` | `0.7008` |
| Other decades | + nation | `0.5862` | `0.6053` |
| Other decades | + nation and commander (v6) | `0.5741` | `0.6034` |
| Other years | Troop numbers only | `0.6688` | `0.6987` |
| Other years | + nation | `0.5874` | `0.6004` |
| Other years | + nation and commander (v6) | `0.5694` | `0.5911` |

On the 623 battles both rated, v6 minus v5 across decades is `-0.0477` [`-0.1015`, `-0.0144`] per battle and `-0.1100` [`-0.2065`, `-0.0029`] with decades weighted equally.

**Do the names still matter?** Both commander tests of `bodart-commander-robustness-v1` were repeated on this list without Napoleon (636 battles). Real names beat 966 of 999 shuffles when predicting other years (pass) and 826 of 999 when predicting other decades (below the 95% mark). By the rule fixed in the design, the report and explorer open by saying the ranking is supported for other years but not shown to hold across decades. Most of these battles were in the earlier test, so this is not new evidence.

**Reading it.** These points are arithmetic on the saved run.

- Nation does most of the work. Across decades it takes log loss per battle from `0.6712` to `0.5862`. Commanders then take it to `0.5741`, a change of `-0.0121` [`-0.0196`, `+0.0002`]. With decades weighted equally they add only `-0.0019` [`-0.0081`, `+0.0045`].
- Across decades that commander gain depends on Napoleon: refitted without his 38 battles it is `-0.0002`.
- Only Napoleon's interval excludes zero, so nearby ranks mean little. Adding nation lowers some commanders of successful armies (Suchet from 20th to 43rd, Masséna from 37th to 59th) and raises some of weaker ones (Cuesta from 57th to 31st, Archduke Johann from 34th to 21st).
- One estimate per nation for the whole period has odd effects. Sweden's is the highest (`+1.34`), so Gustavus Adolphus is third in his network, behind Tilly and Wallenstein. Without nation he is first.

**Checks.** The default command refits every model and repeats three shuffles per test. A second implementation, written separately, rebuilt the battle list and matched every fitted value to within `5.2e-7` and every held-out loss to six decimals; it took the 97 nation sides coded from the page text as given, and those were re-read against the text by eye. Fresh shuffles drawn and fitted with that second program gave the same verdicts: 293 of 300 beaten for other years, 79 of 100 for other decades.

**Found after the run: 66 battles missing by mistake.** Asking why Grant is unranked showed that the rule against joint commands in `bodart-ratings-v1` also rejects single commanders, and every later version kept its decisions. The design forbids changes after the run, so v6 stays as fitted and the battles go to the next version. [`left-out.json`](../data/bodart/ratings-v6/left-out.json) lists them, and a test compares it with the ledger that rejected them.

- The rule treats "M." (Marshal) and the "U." in "U. S. Grant" as prose, and a rank after a prefix such as "russ." as a second commander. It also rejects brackets and letter-spaced names. Of the 67 battles excluded by this rule alone, 12 are truly joint commands and 55 have one commander printed on each side: Eylau, Groß-Görschen, Dennewitz, Albuera, Narwa, Shiloh, Wörth and five of Osman Pasha's among them.
- 4 battles are out because a French and a Boer general are both printed "Joubert" (Salurn, Novi, Ladysmith, Spion Kop), and 7 because the machine text lost the year.
- 20 of the 55 are checked transcriptions; the other 35 are machine-read. The split into 12 and 55 was made from the table's text; of the missing battles, only Eylau, Groß-Görschen and Novi were confirmed on the page scans.
- The four compact-war lists are not affected: their field battles were read on the page, and the joint commands they exclude are genuine.

A wider gap remains. For 1716–1748, 1764–1791 and 1816–1904 the bulk table lists 268 land battles and v6 has 125; the [roadmap](roadmap.md) gives the options.

## Bodart commander robustness test (`bodart-commander-robustness-v1`), 2026-12-21

Pre-registered test ([design](bodart-commander-robustness-v1.md), [report](../artifacts/bodart-commander-robustness-v1.md)) of two gains published in `bodart-nation-confounding-v1`: whether commanders other than Napoleon improve held-out predictions, and whether nation does without the Ottoman battles. It uses the same 611 battles, with no new downloads. The design, rules, code, tests and simulation were committed and pushed as `0c5ab11` before any fit. After the run only one sentence was added to the report, about the within-year side check. Part of both answers was already known from the published predictions; the design lists which part.

**Why the rules compare shuffled names.** The first draft asked for a 95% interval below zero. That is the wrong mark: adding hundreds of names that carry no information raises held-out loss, so a real but moderate effect can still look like no gain. On invented winners with the real schedule, the first draft passed 25 of 60 draws when commanders truly differed by SD 1.0, and 7 of 60 when nations differed as published. The final rules compare real names with shuffled ones and pass 55 and 59 of 60. With no lasting difference to find, they passed 22 of 300 draws, where 15 would be expected. They still miss small effects: with commanders differing by SD 0.5 they passed 15 of 60.

**Primary-verified results** (change in held-out log loss per battle; negative means the names help):

| Test | Battles | Real names | Shuffled, average | Shuffles beaten |
| --- | ---: | ---: | ---: | ---: |
| Commanders without Napoleon, predicting other years (deciding) | 573 | `-0.0064` | `+0.0018` | 979 of 999 |
| Commanders without Napoleon, predicting other decades | 573 | `-0.0017` | `+0.0018` | 885 of 999 |
| Nation without the Ottomans, predicting other decades (deciding) | 572 | `-0.0264` | `+0.0130` | 999 of 999 |

**Verdict.** Both pass. A pass needs a lower loss and at least 95% of shuffles beaten. Commanders also had to keep at least half of their advantage when any one of the eight other major commanders was removed; they kept 75% (Wellington) to 113% (Suchet). Their result across decades is below the mark, so the recommendation for v6 is force + nation + commander with commander prior SD 0.5, saying that the ratings are supported for other years but not across decades. Admission stays with the owner.

**Reading it.** The breakdowns by winner and by decade are arithmetic on the saved predictions, made after the run.

- The commander gain without Napoleon is small: about 1% of the log loss, or 405 of 573 winners picked instead of 398.
- Napoleon still dominates the gain on all 611 battles: 87.5% of it when predicting other decades and 59.9% when predicting other years.
- Battles of the 1800s and 1810s supply 73% of the gain without Napoleon. In the 1790s, the decade with the most battles (156), commander names made predictions slightly worse.
- Shuffling names only within one year is a side check that decides nothing. There the real names beat 355 of 399 shuffles (88.9%). It can move only 391 of the 500 sides led by commanders seen in more than one year, so it is a weaker test, but it leaves open that part of the gain reflects when a commander served rather than who they were.

**Checks.** A second implementation, with a different solver and its own shuffles, gives the same two deciding changes to seven decimals. In it the real names beat 397 of 400 commander shuffles and 40 of 40 nation swaps. On 16 of the run's own shuffles the two agree to nine decimals.

**Also fixed.**

- The shared Bodart solver reported about 1 in 100 simulated fits as not converged, because rounding hid its last step (`3a03e7b`). Every published run still verifies.
- The README and roadmap quoted bootstrap averages as if they were the observed differences. They now give the observed ones (for example `-0.01935`, not `-0.01805`); the intervals are unchanged. Four earlier reports now say what their Δ columns show.

## Bodart Wars of Louis XIV compact comparison (`bodart-louis-xiv-v1`), 2026-12-21

Fourth pre-Napoleonic compact comparison ([design](bodart-louis-xiv-v1.md), [report](../artifacts/bodart-louis-xiv-v1.md)), covering Bodart's section on pp. 77–122, from Charenton 1649 to Zenta 1697. The design, code, tests and cohort were committed as `a94cb97` before the single historical fit. After the fit only the wording of the report changed.

**Coverage.** The section has 139 entries. 72 are land field engagements (46 `SCHLACHT`), and all 72 were read from page scans, 41 of them newly pinned; the OCR table has both force totals for only 31. **63 rows are admitted.** Nine are excluded: 3 with joint commanders, 5 with an unnamed commander and 1 with a missing force. 46 rows have losses printed for both sides.

**Primary-verified results** (leave one year out, 36 folds; battle / year-weighted):

| Model | Log loss | Brier |
| --- | ---: | ---: |
| Force + command | `0.586583` / `0.584952` | `0.198591` / `0.198603` |
| Force only | `0.701953` / `0.708399` | `0.253200` / `0.255891` |
| Equal odds | `0.693147` / `0.693147` | `0.250000` / `0.250000` |

Resampling whole years, force + command minus force only is `-0.1156` [`-0.1831`, `-0.0466`] by battle and `-0.1228` [`-0.1927`, `-0.0483`] by year (2,000 draws, seed `20261221`). These intervals keep the saved predictions fixed, so they understate the uncertainty. On the 49 rows where a commander also appears in another year, battle log loss is `0.557266` against `0.709638`. In the graded diagnostic, `g_comp` RMSE improves (`0.6973` vs `0.7885` for force only), while `m_loss` improves only slightly (`0.2514` vs `0.2656`, with battle MAE level at `0.1940`).

**Reading it.** Two points limit the result; both are arithmetic on the saved predictions, made after the fit.

- The gain is concentrated. Luxembourg's 6 rows and Karl V. v. Lothringen's 9, which never overlap, supply 5.07 of the total gain of 7.27 (70%). The other 48 rows still favour force + command, by 0.046 per row on average.
- Force only is a weak opponent here: it scores worse than equal odds. The smaller force won 33 of the 60 rows with unequal forces.

**With v5.** 13 rows are already in v5, all with the same year and forces, and 50 are new. The union would have 674 rows and 76 commanders in more than one calendar decade, up from 63. The work also found one v5 label joining two dukes of Lorraine, one person (William III) under two v5 labels, and three v5 rows with doubtful OCR years. v5, every earlier cohort and run, and the 52 reserved-final entries are unchanged.

## Bodart time-varying army quality (`nation × era`) & era force-slope test (`bodart-nation-era-v1`), 2026-12-07

Pre-registered Milestone 3 specification test ([design](bodart-nation-era-v1.md), [report](../artifacts/bodart-nation-era-v1.md)) on the exact `611 / 624` mapped `bodart-ratings-v5` engagements (`28` decade folds, `39` nations, `82` nation-era cells, zero new downloads) comparing `static_joint` (`force + nation + command`) against hierarchical `nation + nation×era` (`phi_sd = 0.5, 1.0`), era-varying force slope (`delta_sd = 0.5`), and their combination.

Primary-verified results (`2,000` paired decade-cluster bootstrap resamples, seed `20261207`): `static_joint` achieves the best battle log loss (`0.577792`, decade `0.569362`) versus `static_joint + era_slope` (`0.583290` / `0.569180`), `hier_nation_era_0.5` (`0.586807` / `0.565779`), `hier_nation_era_1.0` (`0.596760` / `0.559014`), and `full_combined` (`0.592302` / `0.564066`); every contrast vs `static_joint` has paired 95% CIs spanning zero. Once nation effects are included, era force slopes converge (`+0.91` to `+1.42`). Commander skill still beats era-specific army quality decisively on battle log loss (`-0.01907`, 95% CI `[-0.03210, -0.00156]`; `86.2%` RMS `theta` retention). Historically, Prussia/Germany rises monotonically (`+0.77 → +0.89 → +1.10 → +1.34`, rebounding Friedrich II from `+0.627` to `+0.756`), while Austria declines (`+0.62 → +0.21`) and France drops post-1815 (`+0.74 → +0.37`). Disposition: select parsimonious `static_joint` (`force + nation + command`) as the leading candidate for `bodart-ratings-v6`.

## Bodart nation / army confounding experiment (`bodart-nation-confounding-v1`), 2026-12-06

Pre-registered Milestone 3 diagnostic ([design](bodart-nation-confounding-v1.md), [report](../artifacts/bodart-nation-confounding-v1.md)) testing army/state confounding across `bodart-ratings-v5` with zero new downloads. Deterministic extraction from `data/napoleonic/frame-v1.json` (`VEN` verified as `france_vendee`, `ALLIES`-only retained as `allied_coalition`) and `artifacts/bodart-bulk-v1.csv` mapped **611 / 624 (`97.9%`)** engagements on both sides across 39 belligerents and 28 calendar-decade folds; 13 rows with empty, strength-only, commander-only, or severely garbled OCR side text remain explicitly excluded.

Primary-verified leave-one-decade-out CV (`2,000` paired decade-cluster bootstrap resamples, seed `20261206`): `force + nation + command` (`gamma_sd = 1.0, theta_sd = 1.0`) achieved **0.577792** battle / **0.569362** equal-decade log loss (`0.196369` / `0.191507` Brier), beating `force + command` (`0.620371` / `0.682410`; Δ `-0.04572` [`-0.09294`, `-0.00864`] battle, `-0.11258` [`-0.20667`, `-0.00602`] decade, `98.2%` improved) and `force + nation` (`0.597146` / `0.570264`; Joint − Nation battle Δ `-0.01805` [`-0.03023`, `-0.00142`]). Across 92 commanders with `>= 3` engagements, `86.9%` of RMS `theta` survived (`r = 0.9189`); Napoleon (`+2.271 → +1.999`) and Wellington (`+1.558 → +1.337`) stayed #1–#2 while Swedish (`+1.490`) and Prussian (`+1.025`) commanders shrank most (mediator caveat noted). No frozen model or reserved-final entry changed.

## Bodart expansion and diagnostic series (`v1`–`v5`, compact wars, graded outcomes, era slopes), 2026-10-20 to 2026-12-06

Consolidated log of the Bodart expansion and diagnostic passes previously tracked inline in `docs/roadmap.md` (each report retains its full primary-verified tables, hashes, and downloads):

- **Civil War comparison (`commander-comparison-v1`, 2026-10-20):** [report](../artifacts/commander-comparison-v1.md) — 301 battles in 108 groups, 91/313 saved commanders; no demonstrated ranking improvement (`0.650044` vs `0.656313` battle, `0.668521` vs `0.667838` campaign).
- **Direct Bodart bulk table (`bodart-bulk-v1`, 2026-10-21):** [report](../artifacts/bodart-bulk-v1.md) — all 552 battle pages (49–600), 1,682 candidate entries (708 checked transcriptions + 974 OCR candidates, 34 image-checked), 1,040 paired personnel readings; no model fit.
- **Broad provisional ratings `v1`–`v5`:**
  - [v1](../artifacts/bodart-ratings-v1.md) (542 rows, 669 labels, 72 orders): `0.638346` battle / `0.701488` decade.
  - [v2](../artifacts/bodart-ratings-v2.md) (same 542 rows, 8 index alias groups, 655 labels, 68 orders): `0.618308` / `0.696562`.
  - [v3](../artifacts/bodart-ratings-v3.md) (same 542 rows, 18 anomalous rows image-checked / 9 force fixes, 19 total alias groups): `0.614992` / `0.688337` (first to beat equal odds `0.693147` under both weightings).
  - [v4](../artifacts/bodart-ratings-v4.md) (589 rows, 435 checked, integrating SYW + 1701–1714): `0.620390` / `0.692401`.
  - [v5](../artifacts/bodart-ratings-v5.md) (624 binary rows, 480/624 = `76.9%` checked, 93 orders, + 409 checked graded rows, integrating TYW): **`0.621892` battle / `0.685216` equal-decade** (best equal-decade to date), `g_comp` RMSE `0.7046` vs `0.7392` force-only. Interactive static explorer updated (`bodart/explorer.html`) to serve all 93 v5 orders + 409-row `g_comp` toggle.
- **Pre-Napoleonic compact war comparisons:**
  - [Seven Years' War (`bodart-syw-v1`)](../artifacts/bodart-syw-v1.md): 40 admitted rows (32 checked), `0.513290` / `0.496896` vs `0.567333` / `0.591144` force-only.
  - [1701–1714 (`bodart-1701-1714-v1`)](../artifacts/bodart-1701-1714-v1.md): 42 admitted rows (38 checked), `0.688222` / `0.710621` vs `0.714240` / `0.730928` force-only.
  - [Thirty Years' War (`bodart-tyw-v1`)](../artifacts/bodart-tyw-v1.md): 54 admitted rows (49 checked), `0.668575` / `0.691812` vs `0.710064` / `0.712960` force-only; 45 graded rows `g_comp` `0.8221` vs `0.8681`.
- **Graded-outcome & specification diagnostics:**
  - [SYW graded pilot](../artifacts/bodart-graded-v1.md) (31 rows, `g_comp` `0.5726` vs `0.6277`), [1701–1714 graded replication](../artifacts/bodart-graded-1701-v1.md) (38 rows, `g_comp` `0.8120` vs `0.8256`), [multi-era graded comparison](../artifacts/bodart-graded-multi-v1.md) (364 rows, `g_comp` `0.6905` vs `0.7235`).
  - [Head-to-head graded vs binary (`bodart-graded-vs-binary-v1`)](../artifacts/bodart-graded-vs-binary-v1.md) (409 rows): binary `1/0` (`0.592355`, `0.7498` AUC) beats nested-calibrated `g_comp` (`0.602918`, `0.7358` AUC; Δ `+0.0104`, 95% CI `[-0.0019, +0.0243]`).
  - [Era-varying force slope (`bodart-era-slope-v1`)](../artifacts/bodart-era-slope-v1.md) (624 rows): `delta_sd = 0.5` improves point decade log loss (`0.676997` vs `0.685216`, improving 3/4 eras) with battle tied (`0.622718` vs `0.621892`) and bootstrap 95% CIs spanning zero (`[-0.0257, +0.0087]`).

## Hundred Days 1815 complete first pass, 2026-10-19

The [campaign record](research/hundred-days-1815-first-pass-v1.md) adds **15/15 drafts, 228 claims, 65 explicit unknowns and 254 citations**, covering nine dimensions and 30 side records. This completes **325/325 first-cohort drafts across 16/16 complete groups**, with 4,846 claims and 1,085 explicit unknowns. Italy, Belgium and the frontier sieges retain their full frozen intervals. Troop/population alternatives, delayed arrivals, local/superior command, Huningue’s internal mismatch and separate capitulation/departure milestones remain explicit.

Pre-reading family assignments match every final three-family set. Five entries used one bounded targeted check each; the others none. Primary verification corrected Plotho’s Chavannes estimate to his June 28 section before Belfort’s frozen opening. No fourth family, subagents, separate review or second opinion. The registry appends **226 records**, reaching **5,667**; all old 5,441 records/bytes,310 dossiers and old screen rows remain unchanged. Every adopted passage/figure was inspected on a retained image;67 narrative files bind126 exact parent contexts, and 44 manual files retain image readings.

Primary verification binds hashes, arithmetic, **29 visible digit-flag dispositions**, source/evidence checks, refreshed packet, `make reproduce`, `make check` and report inspection. Comparable coverage is complete; historical disputes, original returns, authority clocks and army identities remain unresolved. No feature admission, new historical rating/outcome fit or synthetic job; calibration remains **47 prepared/unscored**, final numerical reservation unchanged. Usage unavailable. Next recommended work: bounded strength/command ledger design using the completed evidence, before any admission or historical fit.

## Peninsula 1814 complete first pass, 2026-10-19

The [campaign record](research/peninsula-1814-first-pass-v1.md) adds **3/3 drafts, 57 claims, 4 explicit unknowns and 79 citations**, addressing nine dimensions and six side records. Orthez and Toulouse retain conflicting strength/date/population alternatives and Oman's Orthez arithmetic mismatch. Bayonne retains the whole February 23–April 18 frozen siege, separate April 14 sortie forces, Hope/Colville succession and source disagreements about the sortie result and notification date.

Pre-reading assignments stay within Bodart, Oman and Lapène. One bounded Bayonne closure cross-check; no fourth family, subagent, separate review or second opinion. The registry appends **64 records**, reaching **5,441**: 29 historical images, 20 exact-range narrative files (43 sections) and 15 manual transcriptions. Five old title/preface images were re-inspected. All old 5,377 sources and 307 dossiers remain unchanged.

Primary verification binds final hashes, assignments, arithmetic, **10 visible digit-flag dispositions**, source/evidence checks, refreshed packet, `make reproduce`, `make check` and report inspection. Coverage is **310/325 in 15/16 complete groups**, leaving **15 entries** in `hundred-days-1815 1815`. No feature admission, new rating/outcome fit, synthetic job or calibration score; calibration stays **47 prepared, unscored**, final numerical reservation unchanged. Usage unavailable. The final group was not begun here.

## Liberation 1814 complete first pass, 2026-10-19

The [campaign record](research/liberation-1814-first-pass-v1.md) adds **34/34 drafts, 504 claims, 71 explicit unknowns and 554 citations**, addressing nine dimensions and 68 side records. Complete intervals and repeated-name IDs remain frozen. Available/engaged/component/garrison/captive populations and horse counts remain separate; local/superior command changes and source disputes stay explicit. La Rothière and Paris printed arithmetic, Arcis’s date/total conflict and Reims’s 250/2,500 captive discrepancy are retained.

Pre-reading assignments stay within Bodart, Vaudoncourt and Plotho for all entries. No fourth family, separate targeted follow-up cycle, subagent, separate review or second opinion. The registry appends **384 records**, reaching **5,377**; 170 historical images (169 new, one reused) and a new tome-II title were inspected, with unchanged book parents. All old 4,993 sources and 273 dossiers remain unchanged.

Primary verification binds final hashes, assignments, arithmetic, **58 visible digit-flag dispositions**, source/evidence checks, refreshed packet, `make reproduce`, `make check` and report inspection. Coverage is **307/325 in 14/16 complete groups**, leaving **18 entries**. No feature admission, new rating/outcome fit, synthetic job or calibration score; calibration stays **47 prepared, unscored**, final numerical reservation unchanged. Usage unavailable. Next: `peninsula 1814`, three entries; no further campaign begun here.

## Peninsula 1813 complete first pass, 2026-10-19

The [campaign record](research/peninsula-1813-first-pass-v1.md) adds **12/12 drafts, 183 claims, 13 explicit unknowns and 237 citations**, covering nine dimensions and 24 side checklists. Full frozen intervals, available/engaged/component/garrison/covering populations and local/superior authority remain distinct. La Salud’s initial detachment and reinforcement, San Sebastián’s siege/covering forces, Nivelle’s internal population-label ambiguity and Pampeluna’s 23/31 October alternative are retained.

Pre-reading three-family assignments match all twelve final sets: Bodart, Oman and Suchet or Lapène. Only La Salud used a targeted follow-up, the printed Lamarque report. No fourth family, separate review, subagent or second opinion. The registry appends **190 records**, reaching **4,993**, including two new books, 74 historical page images and 13 title/preface images; the old 4,803 sources and 261 dossiers remain unchanged.

Primary verification binds all final hashes, the 22 visible digit-flag dispositions, arithmetic, refreshed packet, evidence checks, `make reproduce`, `make check` and report inspection. Coverage is **273/325 across 13/16 complete groups**, leaving **52 entries**. No historical/synthetic job or feature admission; calibration remains **47 prepared, unscored**. Usage unavailable. Next: `liberation 1814`, 34 entries; the final numerical evaluation reservation is unchanged.

## Liberation 1813 complete first pass, 2026-10-19

The [campaign record](research/liberation-1813-first-pass-v1.md) adds **52/52 drafts, 696 claims, 302 explicit unknowns and 447 citations**, with nine dimensions and 104 side completion records. Full frozen intervals include null-dated Küstrin and operations ending in May 1814. Source-specific available/engaged/terminal populations, command succession, chronology and outcome alternatives remain visible; no army continuity or replacement boundary is invented.

The three-family ceiling was fixed before reading: Bodart, Vaudoncourt and Plotho, counting all volumes/copies/embedded documents together. Final sets use two families on 26 entries and three on 26, all within assignment. No fourth family, separate follow-up cycle, subagent, separate review or second opinion. The registry adds **256 records**, reaching **4,803**, including six complete OCR parents, 95 cited historical images and 18 title/preface images. Previous 4,547 sources and 209 dossiers remain immutable. Narrative context has exact parent ranges and short exact OCR anchors; manual image transcriptions carry figures.

Primary verification binds the 90 visible digit-flag dispositions, arithmetic (including Luckau’s inconsistent summary), source/evidence checks, regenerated packet, `make reproduce`, `make check` and generated-report inspection. Coverage is **261/325 across 12/16 complete groups**, leaving **64 entries**. No historical/synthetic model job or admission; calibration remains **47 prepared, unscored**. Usage unavailable. Next: `peninsula 1813`, twelve entries.

## Peninsula 1811 Albuera table correction, 2026-10-19

The [v2 correction](research/peninsula-1811-correction-v2.md) preserves Oman's inconsistent Albuera totals: printed summary 20,358 versus 20,650 from British/Portuguese totals. The difference 292 matches the KGL artillery row; an omitted summary row is an inference, not a repaired actual muster. The unchanged image was re-inspected, v1 source/record retained, original dossier preserved in history, and a new manual source version registered.

Current campaign totals: **19 drafts, 255 claims, 63 unknowns, 199 citations**, **162 added sources**, **4,238 registered sources overall**. The additional arithmetic claim brings the campaign to 23 digit flags, all primary-disposed. Evidence checks, `make reproduce`, `make check` and the prepared packet were refreshed. Coverage remains **170/325 in 9/16 complete groups**; no frozen/model/calibration input changed. No separate review, subagent or new source family. Next: `peninsula 1812`, eight entries. Usage unavailable.

## Russia 1812 complete first pass, 2026-10-19

The [campaign record](research/russia-1812-first-pass-v1.md) adds **31/31 drafts, 416 claims, 139 explicit unknowns and 306 citations**, addressing all nine dimensions and 62 side-level completion records. Army continuity and replacement boundaries remain unresolved. The complete intervals, including Riga through 18 December and separate repeated-name encounters, are preserved. Pre-reading family assignments match every final three-family set including Bodart; no fourth family, separate targeted follow-up cycle, subagent, separate review, second opinion or model job.

The registry adds **223 records**, reaching **4,547**, from Chambray I/II (1823), Boutourlin I/II (1824), Droysen I (1851) and Hauthal (1859), with 86 cited historical images and 15 title/preface images. Earlier 4,324 source records and 178 dossiers remain unchanged. Available/engaged and component/whole-army populations remain distinct. Russian-calendar conversions are labelled; real date/place disagreements and Chambray's internal 28,700/29,700 Beresina discrepancy stay explicit. Primary verification includes arithmetic, full-interval authority, 33 digit-flag dispositions, source/evidence checks, current packet, `make reproduce`, `make check` and report inspection.

No frozen/model input changed or feature admitted; calibration remains 47 prepared/unscored. Coverage is **209/325 in 11/16 complete groups**, **116 remaining**. Next chronological group: `liberation 1813`, **52 cohort entries**, including one without an exact start date. Usage unknown; no complete meter exposed.

## Peninsula 1812 complete first pass, 2026-10-19

The [campaign record](research/peninsula-1812-first-pass-v1.md) adds **8/8 drafts, 120 claims, 24 explicit unknowns and 99 citations**, covering all nine dimensions and 16 side-level checklists. Army continuity and replacement boundaries stay unknown. Source families were fixed before substantive reading and match every final three-family set; no fourth family, follow-up cycle, separate review, subagent, second opinion or model job ran.

The registry adds 86 records, reaching 4,324, including Marmont IV (1857), Oman VI (1922), 34 cited historical page images, exact-range selections and manual numerical transcriptions. All 4,238 earlier records and 170 dossiers remain unchanged. Table arithmetic was rechecked; local garrisons, investing corps, covering armies and inferred French Salamanca strength remain distinct. Peñíscola/Badajoz/Burgos chronology alternatives, Altafulla command attribution and Salamanca's fort-name crosswalk stay explicit. The campaign record and raw notes give complete per-entry counts and deferred gaps; 12 new digit flags have primary dispositions.

Source/evidence checks, screen, packet regeneration, `make reproduce` and `make check` passed; generated reports inspected. No model/frozen input changed or feature admitted; calibration stays 47 prepared/unscored. Coverage is **178/325 in 10/16 complete groups**, **147 remaining**. Next chronological group: `russia-1812 1812`, **31 land entries**. Usage unknown; no complete meter exposed.

## Peninsula 1811 complete first pass, 2026-10-19

The [campaign record](research/peninsula-1811-first-pass-v1.md) adds **19/19 drafts, 254 claims, 63 explicit unknowns and 197 citations**. All nine dimensions and 38 side-level completion records are covered; army continuity and replacement boundaries remain unknown. Tarifa/Valencia keep their January 1812 endpoints. Work is primary-verified, without subagents, separate review, second opinions, follow-up cycles or model jobs.

Final family sets match the pre-reading assignments. The registry appends 161 records (three new books, 64 cited historical page images, exact-range selections and manual numerical transcriptions), reaching 4,237. The old 4,076 records/pinned bytes and 151 dossiers are unchanged. Figueras's distinct operations and start-date conflict, La Bañeza's army/division/date crosswalk, Arroyomolinos's date alternative and incomplete own-side local returns stay explicit. The campaign record gives per-entry counts/gaps and source dependence; all 22 new digit-screen flags have primary dispositions.

Evidence/source checks, research screen, `make reproduce` and `make check` passed; packet and reports inspected. No model/calibration/frozen input changed or feature admitted. Coverage: **170/325 in 9/16 complete groups**, **155 remaining**. Next: `peninsula 1812`, **8 land entries**. Usage unavailable; no complete meter exposed.

## Peninsula 1810 complete first pass, 2026-10-19

The [campaign record](research/peninsula-1810-first-pass-v1.md) adds **11/11 drafts, 146 claims, 27 explicit unknowns and 125 citations**. Brief-v3 dimensions and all 22 side-level completion records are covered; army continuity and replacement times remain unknown. The complete intervals retain Tortosa into January 1811 and Cádiz through August 1812. Work is primary-verified, with no separate review, subagent, second opinion, targeted follow-up cycle or model job.

Every final family set matches its pre-reading three-family assignment. The registry adds 117 records (six new books, 38 historical page images, exact-range narrative selections and manual numerical transcriptions), reaching 4,076. All old 3,959 records, 140 drafts and pinned inputs are unchanged. Garrison/field/covering forces and departing/arriving/surrendered populations stay distinct, including Oman’s absent-battery caveat. Cádiz’s incomplete appointment chain and Vich’s date alternative stay visible.

Source/evidence checks, research screen, `make reproduce` and `make check` passed; packet and reports were inspected. No feature admitted, model rerun or calibration score added. Coverage: **151/325 in 8/16 complete groups**, **174 remaining**. Next: `peninsula 1811`, **19 land entries**. Usage unavailable; no rate forecast substituted.

## Fifth Coalition 1809 complete first pass, 2026-10-19

The [campaign record](research/fifth-coalition-1809-first-pass-v1.md) adds **36/36 drafts,
493 claims, 162 explicit unknowns and 345 citations**. Nine dimensions and 72 per-side
completion records are covered; army continuity remains unknown. Work is primary-verified.
Source assignments preceded substantive reading; all three-family sets match after resolving the
Bodart shorthand alias. No subagent, separate review, second opinion, follow-up cycle or model job ran.

The 234 new source records retain nine books, their bibliography/navigation captures, 99 inspected
image/excerpt pairs and nine title images. All 104 old drafts, 3,725 old source records and pinned
inputs remain unchanged. Own-side dated local returns remain incomplete; the assigned later
Kriegsarchiv Neumarkt–Ebelsberg volume is an explicit access gap. Präwald’s anomalous numeral,
Wagram’s printed arithmetic discrepancy, Ostrowiec/Góra’s date crosswalk, garrison alternatives,
Aspern’s outcome dispute and superior/local command distinctions remain visible.

Evidence/source checks, research screen, `make reproduce` and `make check` passed; regenerated
packet and reports were inspected. No feature admitted or frozen model/calibration input changed.
Coverage: **140/325 in 7/16 complete groups**, **185 remaining**. Next: `peninsula 1810`, **11
land entries**. Usage unavailable; no historical-rate forecast substituted.

## Peninsula 1809 complete first pass, 2026-10-19

The [campaign record](research/peninsula-1809-first-pass-v1.md) adds **19/19 drafts, 273 claims,
79 explicit unknowns and 217 citations**. All nine dimensions and 38 per-side completion
records are covered; army continuity remains unknown for every side. Work is primary-verified.
No subagent, separate review, second-opinion prompt, follow-up cycle or model job ran.

Source-family assignments were fixed before substantive reading. All dossier and indexed
checked-parent family sets match the three assigned families including Bodart. The 167 new
source records include five new OCR parents and 73 inspected image/excerpt pairs. Catalogue
errors for Suchet (1834 edition) and Oman II (1903) are corrected explicitly. Earlier raw inputs,
3,558 source records and 85 drafts remain unchanged.

Corunna’s outcome dispute, the May Porto crossing-clock conflict and Alba’s 28 versus frozen
26 November date remain unresolved. Present/absent/engaged populations, superior/local authority
and overlapping LaBisbal/Gerona operations remain separate. Original Portuguese returns and many
matched own-side local musters are still missing. The 19 new digit flags have primary dispositions.
Evidence checks, research screen, `make reproduce` and `make check` passed; packet and reports
were inspected. Frozen inputs, calibration and model results are unchanged; no feature admitted.
Coverage: **104/325 in 6/16 complete groups**, 221 remaining. Next: `fifth-coalition 1809`,
**36 cohort land entries**, distinct from its broader 37-entry frame group. Usage unavailable.

## Peninsula 1808 complete first pass, 2026-10-19

The [campaign record](research/peninsula-1808-first-pass-v1.md) adds all 17 frozen entries:
**231 claims, 68 explicit unknowns, 189 citations**, with brief v3's nine dimensions and
34 per-side strength/command/continuity checklists. All are primary-verified; no separate
review, subagent, follow-up cycle, second-opinion prompt or model job ran.

Bailén battle versus surrender, local versus superior command, field versus corps numbers,
Foy/Toreno surrender alternatives and the Lannes arrival-date conflict remain explicit.
Oman's Portuguese account is mediated through Neves/Arteche, not an inspected original return.
All 34 army-continuity records remain unknown, and no historical feature is admitted.

There are 175 new source records, including 74 image/excerpt pairs and seven title images.
Two effort overruns are disclosed: extra Foy reading at Valencia and incidental Medina context.
Those extra observations/locators are retained outside the three-family dossiers; this does
not undo the overrun or establish complete compliance with the research ceiling. The gate
was not relaxed. The 12 new digit flags have primary dispositions in the retained manifest.
Source/evidence checks, research screen, `make reproduce` and `make check` validate the batch;
the packet and reports are regenerated and inspected. Earlier 68 drafts, old source entries,
frozen frame/cohort, calibration and model outputs retain their bytes. Coverage is **85/325
in 5/16 complete groups**; 240 remain, next `peninsula 1809` (19). Usage is unavailable.

## Fourth Coalition 1807 complete first pass, 2026-10-19

The [complete campaign record](research/fourth-coalition-1807-first-pass-v1.md) adds all
19 frozen entries: **261 claims, 53 explicit unknowns, 285 citations**. Every entry has
brief v3's nine dimensions and per-side completion checklist. Fifteen use three families,
four use two; no targeted follow-up, subagent or separate review ran. All are primary-verified.
The record gives each entry's counts, family denominator and deferred decision-relevant gap.

The pass distinguishes available, engaged, staged, duty and ration populations, superior/local
and temporary authority, and conditional agreement from actual possession. French and Prussian
result disputes and the Buenos Aires date/fortification alternatives remain visible. Höpfner's
Russian/French accounts, imperial bulletins, Groussac's trial dependence and Key-Åberg's mediated
military narrative are labelled. Actual Spanish/Swedish returns and army identities remain gaps.

There are 197 new source records: five OCR parents, ten metadata/maps, 91 inspected images
and 91 manual excerpt transcriptions. Source/section checks, research screen, `make check`
and `make reproduce` verify the batch; the packet and reports are regenerated and inspected.
The earlier 49 drafts, original source records, frozen frame/cohort, calibration and model
results retain their bytes. Coverage is **68/325 in 4/16 complete groups**, with 257 drafts
remaining; next is `peninsula 1808` (17 entries). Usage is unavailable because no trustworthy
complete token meter is exposed; it is not reported as zero or inferred from old rates.

## 1862–1863 pilot: campaign first passes

These summaries were moved here from the README on 2026-10-05. The 257 full-war (cohort v2) first
passes are summarized in the [roadmap](#completed-priority--full-war-first-passes-cohort-v2).

- The [bounded river-campaign pass](research/river-campaign-first-pass-v1.md) adds Fort Henry,
  Fort Donelson and Corinth, carrying forward Shiloh unchanged. The three new drafts passed separate
  Astra `xhigh` source review; no model inputs are admitted.
- The [Cockpit Point first pass](research/cockpit-point-first-pass-v1.md) now covers the
  complete frozen Potomac blockade group. Astra `xhigh` accepted all 10 new claims with no required
  corrections; one source family and three unknowns remain explicit.
- The [Hancock first pass](research/hancock-first-pass-v1.md) adds 11 claims from two source
  families, retaining chronology and casualty disputes; Astra `xhigh` accepted all 11 claims with no
  required corrections.
- The [Eastern Kentucky pass](research/eastern-kentucky-first-pass-v1.md) adds Middle Creek and
  Mill Springs with 22 claims and three explicit unknowns; Astra `xhigh` accepted all 22 claims with
  no required corrections.
- The [Burnside campaign pass](research/burnside-first-pass-v1.md) adds five drafts with 47
  claims, ten explicit unknowns and two source families per battle. Astra `xhigh` accepted all 47
  claims with no required corrections.
- The [New Madrid/Memphis pass](research/mississippi-joint-first-pass-v1.md) adds two drafts
  with 21 claims, five explicit unknowns and two families per battle. Astra `xhigh` accepted all 21
  claims with no required corrections.
- The [Peninsula pass](research/peninsula-first-pass-v1.md) adds all sixteen frozen records:
  152 claims, 39 explicit unknowns and one or two families per record. Astra `xhigh` accepted all
  152 claims with no required corrections.
- The [Valley pass](research/valley-first-pass-v1.md) adds seven dossiers, 68 claims, 17
  explicit unknowns and 91 citations. Astra `xhigh` reviewed the complete batch; its one timing-tag
  correction is fixed and verified by the primary.
- The [Heartland Offensive pass](research/heartland-first-pass-v1.md) adds five dossiers, 54
  claims, 6 explicit unknowns and 157 citations. Opus 5.5 `high` reviewed the complete batch; its
  one Perryville scope correction is fixed and verified by the primary.
- The [Northern Virginia pass](research/northern-virginia-first-pass-v1.md) adds six dossiers,
  56 claims, 7 explicit unknowns and 143 citations. Opus 5.5 `high` reviewed the batch; its two
  locator/scope corrections are fixed and verified by the primary.
- The [Maryland pass](research/maryland-first-pass-v1.md) adds three dossiers (Antietam's
  existing draft unchanged), 29 claims, 4 explicit unknowns and 86 citations. Opus 5.5 `high`
  reviewed them; its four required corrections are fixed and verified by the primary.
- The [Iuka and Corinth pass](research/iuka-corinth-first-pass-v1.md) adds three dossiers, 28
  claims, 3 explicit unknowns and 91 citations. Opus 5.5 `high` reviewed the batch; its eight
  required corrections are fixed and verified by the primary.
- The [Stones River pass](research/stones-river-first-pass-v1.md) adds two dossiers, 20 claims,
  2 explicit unknowns and 79 citations. Opus 5.5 `high` reviewed both; its five required corrections
  are fixed and verified by the primary.
- The [Fredericksburg pass](research/fredericksburg-first-pass-v1.md) adds VA028: 10 claims, 1
  explicit unknown and 44 citations. Opus 5.5 `high` reviewed it; its seven required corrections are
  fixed and verified by the primary.
- The [Goldsboro pass](research/goldsboro-first-pass-v1.md) adds three dossiers, 28 claims, 4
  explicit unknowns and 75 citations. Opus 5.5 `high` reviewed them; its five required corrections
  are fixed and verified by the primary.
- The [Forrest West Tennessee pass](research/forrest-west-tennessee-first-pass-v1.md) adds two
  dossiers, 18 claims, 2 explicit unknowns and 72 citations. Opus 5.5 `high` reviewed them; its
  three required corrections are fixed and verified by the primary.
- The [Vicksburg 1862–63 pass](research/vicksburg-1862-first-pass-v1.md) adds two dossiers, 19
  claims, 2 explicit unknowns and 69 citations. Opus 5.5 `high` reviewed them; its six required
  corrections are fixed and verified by the primary.
- The [Middle Tennessee pass](research/middle-tennessee-first-pass-v1.md) adds five dossiers,
  46 claims, 7 explicit unknowns and 149 citations. Opus 5.5 `high` reviewed them; its four required
  corrections are fixed and verified by the primary.
- The [Tidewater pass](research/tidewater-first-pass-v1.md) adds four dossiers, 39 claims, 4
  explicit unknowns and 194 citations. Opus 5.5 `high` reviewed them; its five required corrections
  are fixed and verified by the primary.
- The [Rappahannock cavalry pass](research/rappahannock-cavalry-first-pass-v1.md) adds one
  dossier, 9 claims, 1 explicit unknown and 78 citations. Opus 5.5 `high` reviewed it; its four
  required corrections are fixed and verified by the primary.
- The [Vicksburg 1863 pass](research/vicksburg-1863-first-pass-v1.md) adds ten dossiers, 92
  claims, 10 explicit unknowns and 383 citations. Opus 5.5 `high` reviewed them; its nine required
  corrections are fixed and verified by the primary.
- The [Chancellorsville pass](research/chancellorsville-first-pass-v1.md) adds three dossiers,
  27 claims, 3 explicit unknowns and 131 citations. Opus 5.5 `high` reviewed them; its ten required
  corrections are fixed and verified by the primary.
- The [Streight's Raid pass](research/streights-raid-first-pass-v1.md) adds one dossier, 9
  claims, 1 explicit unknown and 49 citations. Opus 5.5 `high` reviewed it; its three required
  corrections are fixed and verified by the primary.
- The [Gettysburg Campaign pass](research/gettysburg-first-pass-v1.md) adds ten dossiers, 90
  claims, 10 explicit unknowns and 336 citations. Opus 5.5 `high` reviewed them; its eleven required
  corrections are fixed and verified by the primary.
- The [Tullahoma pass](research/tullahoma-first-pass-v1.md) adds one dossier, 9 claims, 1
  explicit unknown and 54 citations. Opus 5.5 `high` reviewed it; its seven required corrections are
  fixed and verified by the primary.
- The [Morgan's Raid pass](research/morgans-raid-first-pass-v1.md) adds three dossiers, 28
  claims, 3 explicit unknowns and 149 citations. Opus 5.5 `high` reviewed them; its five required
  corrections are fixed and verified by the primary.
- The [Chickamauga Campaign pass](research/chickamauga-first-pass-v1.md) adds three dossiers,
  27 claims, 3 explicit unknowns and 147 citations. Opus 5.5 `high` reviewed them; its eight
  required corrections are fixed and verified by the primary.
- The [East Tennessee Campaign pass](research/east-tennessee-first-pass-v1.md) adds two
  dossiers, 19 claims, 2 explicit unknowns and 90 citations. Opus 5.5 `high` reviewed them; its four
  required corrections are fixed and verified by the primary.
- The [Bristoe Campaign pass](research/bristoe-first-pass-v1.md) adds five dossiers, 45 claims,
  5 explicit unknowns and 197 citations. Opus 5.5 `high` reviewed them; its four required
  corrections are fixed and verified by the primary.
- The [Reopening the Tennessee River pass](research/reopening-tennessee-first-pass-v1.md) adds
  one dossier, 9 claims, 1 explicit unknown and 44 citations. Opus 5.5 `high` reviewed it; its five
  required corrections are fixed and verified by the primary.
- The [Memphis & Charleston Railroad pass](research/memphis-charleston-first-pass-v1.md) adds
  one dossier, 9 claims, 1 explicit unknown and 44 citations. Opus 5.5 `high` reviewed it; its five
  required corrections are fixed and verified by the primary.
- The [Averell's Raid pass](research/averell-raid-first-pass-v1.md) adds one dossier, 9 claims,
  1 explicit unknown and 55 citations. Opus 5.5 `high` reviewed it; its four required corrections
  are fixed and verified by the primary.
- The [Knoxville Campaign pass](research/knoxville-first-pass-v1.md) adds three dossiers, 27
  claims, 3 explicit unknowns and 130 citations. Opus 5.5 `high` reviewed it; its eight required
  corrections are fixed and verified by the primary.
- The [Chattanooga-Ringgold pass](research/chattanooga-ringgold-first-pass-v1.md) adds two
  dossiers, 18 claims, 2 explicit unknowns and 84 citations. Opus 5.5 `high` reviewed it; its five
  required corrections are fixed and verified by the primary.
- The [Mine Run pass](research/mine-run-first-pass-v1.md) adds one dossier, 9 claims, 1
  explicit unknown and 79 citations. Opus 5.5 `high` reviewed it; its four required corrections are
  fixed and verified by the primary.
- The [Dandridge pass](research/dandridge-first-pass-v1.md) adds three dossiers, 27 claims, 3
  explicit unknowns and 145 citations. Opus 5.5 `high` reviewed it; its seven required corrections
  are fixed and verified by the primary.

All frozen campaign groups now have first-pass dossiers. See the [current roadmap](roadmap.md)
and [first-pass protocol](methodology.md#research-depth-and-coverage). The history below
preserves completed work and deferred questions.

## Shiloh source investigations

The first [Shiloh research pass](research/shiloh.md), [Confederate return
audit](research/shiloh-confederate-returns.md) and [Union availability
audit](research/shiloh-union-availability.md), and [Ohio reinforcement
audit](research/shiloh-ohio-reinforcements.md) are complete as drafts: 62 claims preserve
competing returns, reinforcement phases, dated orders and disputed responsibility. Nelson/Ammen and
regimental reports now separate crossing, landing, formation and participation. Conflicting clocks,
the untraced Sunday 600-person figure, mixed-date estimates and Reed's 7,553/7,552 discrepancy
remain explicit alongside earlier source disputes. No canonical opening strength or adjudicated
command attribution has been established. A fresh-context GPT-6 Astra `xhigh` [source
review](../artifacts/review-results/TN003-a42f063-astra-xhigh-v1/review.md) checked all 62 claims, 40
quantities, 26 events and 26 supplied scan selections. The [primary
assessment](../artifacts/review-results/TN003-a42f063-astra-xhigh-v1/primary-assessment.md) accepts
four findings for a versioned correction pass: estimation provenance, section-specific document
dates, same-return dependence and Crittenden arrival wording. The [versioned correction
pass](research/shiloh-review-corrections.md) implements them with dossier schema v3 and three
source-metadata revisions. The focused review and validator follow-up are accepted. Thirty-five of
65 cited source/section pairs remain text/CSV-only. The [prepared
packet](../artifacts/research/TN003.md) and [dossier](../data/evidence/TN003.json) preserve the open
questions. Expand by complete campaign, retaining ordinary engagements and failures in the frame.

The [self-contained review handoff](research/shiloh-review-handoff.md) preserves the frozen
assignment separately from the actual response and execution record. The default reviewer is a
fresh-context Claude Opus 5.5 `high` subagent in the same task, under [AGENTS.md](../AGENTS.md); it
replaced GPT-6 Astra `xhigh` on 2026-09-24, and earlier Astra reviews keep their recorded scope. No
manual chat handoff is required. This AI review fulfills the bounded separate-review step, not
historical adjudication or feature admission. The [feature-admission
design](feature-admission.md) now has a separate Astra `xhigh` design review with no required
corrections. Its [13 Shiloh examples](research/shiloh-admission-examples.md) preserve source
versions, population, time and estimand restrictions. They emit no features. The [review and primary
assessment](../artifacts/review-results/feature-admission-838189f-astra-xhigh-v1/primary-assessment.md)
record the exact scope and remaining historical limits.

The [offline admission validator](admission-validator.md) is implemented, with Astra `xhigh`
implementation review and focused follow-up accepted. The [review
record](../artifacts/review-results/admission-implementation-1264e21-followup-v1/primary-assessment.md)
preserves three findings and their verified fixes. Its complete-frame ledger checks all 40 Shiloh
troop observations: 18 blocked, 22 excluded and zero complete rows. No model inputs are promoted.
Actual feature release still requires reviewed boundary/population mappings and a separate immutable
admission manifest.

A separate [opening-boundary and population proposal](research/shiloh-opening-boundary-v1.md)
now uses 51 pinned passage anchors to revisit the 18 blocked observations. Its explicit v2 ledger
has **7 blocked / 33 excluded**, with no complete rows; the default v1 ledger is preserved. The
first-contact identification, mapped area and full populations remain unresolved. Astra `xhigh`
[accepted the bounded
proposal](../artifacts/review-results/shiloh-opening-330599b-astra-xhigh-v1/primary-assessment.md) with
one nonblocking precision clarification; no historical feature is admitted.

The [contact-and-location packet](research/shiloh-contact-location-v1.md) adds nine participant
opening accounts, 16 inspected book-page facsimiles and two maps. It preserves conflicting contact
clocks, earlier skirmishes and map phase limits. The separate Astra `xhigh` review found two literal
transcription errors, now [corrected in new source
versions](research/shiloh-contact-location-corrections-v1.md) with primary verification. The
dossier and model inputs remain unchanged.

The [April 3–5 contact-chain audit](research/shiloh-precontact-segmentation-v1.md) recommends
April 3–4 as precursor encounters under an explicit continuity rule, with weaker event-specific
closure for April 3. The Saturday Howell link remains unresolved; no complete opening boundary or
new feature is admitted. Ten assertions bind 24 passages across 19 inspected pages. Separate Astra
`xhigh` review found one finding with two literal wording errors, now [corrected in a new source
version](research/shiloh-precontact-segmentation-corrections-v1.md) and closed by primary image
verification.

The [Howell attribution trace](research/shiloh-howell-trace-v1.md) now finds Medkirk's
retrospective Saturday account and disputed testimony selections in Worthington, and verifies Reed's
clause in the 1903 printing. Seven assertions bind 14 passages across 12 inspected pages and three
HTML sources. The source chain to Reed and Saturday-to-Sunday continuity remain unknown.

Separate Astra `xhigh` [review and primary
assessment](../artifacts/review-results/shiloh-howell-67b5c30-astra-xhigh-v1/primary-assessment.md)
accepted the bounded Howell packet with no required corrections; historical provenance and
continuity questions remain open.

The [regimental and post comparison](research/shiloh-regimental-posts-v1.md) adds Reid's report
of overnight activity at an unnamed 46th Ohio picket line, Lemmon's 72d account, Worthington's post
relationships and the map cited by Medkirk. The map depicts April 6–7 phases, not Saturday's post
sequence. Seven assertions bind 21 anchors across 16 inspected pages; the registry has 151 entries /
148 raw paths at preparation. Post identity and continuity remain unresolved, with zero feature
admission.

Separate Astra `xhigh` review covered the full packet and found two literal map transcription
errors, now [corrected in a new version](research/shiloh-regimental-posts-corrections-v1.md)
and closed by primary image verification. The registry at that stage is 152 entries / 149 raw paths;
the historical conclusions and model inputs are unchanged.

The [Reid provenance trace](research/shiloh-reid-provenance-v1.md) identifies the publisher
collection process and Miller's general editorial role, but no original 46th Ohio witness. Lindsey
supplies a later wording parallel with independence unestablished. Five assertions bind 11 anchors /
10 source-locator pairs, ten retained page images and one text-only LOC catalog snapshot. All
earlier evidence is preserved; the registry at that stage has 164 entries / 161 raw paths and zero
feature admission. Separate Astra `xhigh` [review and primary
assessment](../artifacts/review-results/shiloh-reid-1c498e0-astra-xhigh-v1/primary-assessment.md)
accept all five bounded assertions with two nonblocking catalog clarifications: use the retained
Agate letters label and provider page/line locators; material format and printed pagination remain
unverified.

The [Agate comparison](research/shiloh-agate-comparison-v1.md) locates two historical reprints
with 1864 title imprints, supporting a Reid/Agate account dated April 9, 1862. Its inspected opening
reports Saturday skirmishing but does not supply the later B/K overnight narrative or identify its
witness/post. The original Gazette issue remains uninspected. Five assertions bind 16 anchors / 12
source-section pairs across 11 inspected images; the registry at that packet has 176 entries / 173
raw paths, with zero feature admission. Separate Astra `xhigh` [review and primary
assessment](../artifacts/review-results/shiloh-agate-73e26d4-astra-xhigh-v1/primary-assessment.md)
accept all five bounded historical assertions; the sole documentation inventory finding is corrected
and closed by primary verification. The original issue, overnight witness and continuity remain
unresolved.

## Next steps as last recorded in the README

Then define a campaign replacement boundary and outcomes before fitting enriched models. Battle
execution and campaign contribution are separate estimands; adding them together would double count.
Partial pooling, opponent/army context, measurement uncertainty, disputed-input scenarios, and a
source-exploration UI remain planned work, not implemented capabilities.

## Separate review of the early example drafts (2026-10-06)

Antietam (MD003) and Champion Hill (MS009), two of the three example drafts from the first commit,
had never had a separate review. On the owner's request, fresh-context Claude Opus 5.5 `high`
reviewers checked each against its already-inspected NPS/CWSAC records
([Antietam review](../artifacts/review-results/antietam-fb00e7d-opus-high-v1/review.md),
[Champion Hill review](../artifacts/review-results/champion-hill-fb00e7d-opus-high-v1/review.md)).

- Antietam: three required corrections. The result claim now cites the frozen "Inconclusive (Union
  strategic victory.)" text, and terrain and command-decision claims replace two unknowns. Five
  advisories were adopted, including a disputed casualty claim (23,100 in CWSAC against 22,700 on
  the NPS page). The dossier has 10 claims, 3 explicit unknowns and 18 citations (from 9, 5 and 5).
- Champion Hill: five required corrections. They cite the repeated Johnston order and the
  force-table statement, and replace all three unknowns with terrain, information and
  responsibility claims; one advisory was adopted. The corrected dossier (7 claims, no unknowns, 20
  citations, from 4) was first staged, because the frozen v1 and v2 strength and command ledgers
  bind MS009's v1 dossier by hash and the strength ledgers also bind their checker code. It was
  installed the same day under the accepted [replay design](ledger-replay.md), with all four frozen
  ledgers replaying and every authorized run reproducing byte for byte.

The primary verified every quote, with one wording change (the Champion Hill information claim) and
one added citation (Lee's CWSAC rank). Both v1 drafts are archived in `data/evidence/history/`.
Both records still rest on one source family, and no model input changes. Every dossier has now
had a separate AI review.

## Extraction audit and corrections (2026-10-06)

[Extraction audit v1](extraction-audit.md) drew a seeded random sample of 150 of the 3,116 cited
dossier claims and checked each against its passages.

- **Result:** 142 correct, 8 minor and 0 material. The material error rate's Wilson 95%
  interval is 0% to 2.5%.
- **Independence:** the auditor is the primary agent itself, not an independent sample, so errors
  the model makes systematically are not covered.
- **Corrections:** all eight minor findings were fixed in versioned dossier revisions (`LA003`,
  `MN002`, `TX001`, `VA036`, `VA058`, `VA084`, `VA096`, `VA107`), with each audited version
  archived as `.v2` in `data/evidence/history/`. All frozen ledgers still replay.
- **Review records:** every historical review record is now indexed in one disposition
  vocabulary (`artifacts/review-index.json`), and the build rejects unknown dispositions.

## Strength ledger v3 (2026-10-06)

[Strength ledger v3](ledgers-v3.md) fills grade D sides from force tables in the upstream package the
project already pins.

- **Sources:** the CWSAC Report Updates and CWSS counts, and Bodart and Clodfelter through Arnold's
  one-to-one concordances.
- **Coding:** mechanical, by table; the cell is cited, the value and class checked, and the side's
  inventory complete.
- **Copies:** an exact copy of an NPS or Livermore figure is recorded as its reproduction, so it keeps
  that figure's scope finding.
- **Exceptions:** two CWS2 cells that describe only part of a side are coded as lower bounds.
- **Result:** of 262 grade D sides, 99 are filled (A 54, B 41, C 4). Fit-eligible rows with both
  sides graded A–C rise from 126 to 181.
- **Weak points:** Bodart's whole-army totals and Clodfelter's possibly whole-army figures are left
  visible through their labels.
- **Livermore cross-check:** Arnold's machine-readable Livermore table matches the project's
  transcription on 81 of 83 sides. One difference is a v2 deliberate exclusion; the other comes from
  an untranscribed page (p.108).
- **Verification:** primary-verified; no separate review.

## Rating run 4 (2026-10-06)

[Run 4](research/commander-ratings-v4.md) answers the weaknesses that run 3's
[uncertainty analysis](../artifacts/commander-ratings-v3-uncertainty.md) found. Its
[design](commander-ratings-v4.md), code and authorization were committed in `570395c` before any
held-out result existed.

- **Changes:**
  - a theater and period context comparator;
  - τ estimated by Laplace evidence within each fold;
  - a pre-start strength view (18 post-start sides modelled, 2 keeping pre-start counts);
  - no commander term for rule-5 joint-command sides;
  - a campaign-bootstrap rule (95th percentile below zero under both weightings);
  - a war profile;
  - compact output (3.5 MB).
- **Verdict:** no improvement. Against the context model the battle-weighted difference was
  −0.0174, with its bound at −0.0054 (cleared). The campaign-weighted difference was −0.0086, with
  its bound at +0.0092 (not cleared). The point differences were both negative, which run 3's rule
  would have counted.
- **Descriptive results:**
  - the context model did worse than force size alone (+0.0111 and +0.0093);
  - the bridge to run 3's configuration on ledger v3 gives −0.0134 and −0.0073;
  - Forrest's rows carry 46% of the net gain;
  - in sample τ-hat is 0.6 (profile interval 0.2–1.0, calibrated p = 0.010);
  - Forrest's and Beauregard's 80% intervals exclude zero, and only Forrest's 95% interval does.
- **Infrastructure:**
  - grade E v2 reproduces imputation v1 exactly under run 3's settings, and the generalized fit
    reproduces `ratings.fit` exactly without context;
  - CI then showed that committed float outputs differ in the last bits on Linux and on Python 3.11,
    so those comparisons are now exact for structure and to 1e-9 for floats (`generalship/compare.py`).
- **Verification:** primary-verified; no separate review.

## Static explorer, CI and Pages (2026-10-06)

- **Explorer.** `python3 -m generalship site` writes a plain-HTML site with no dependencies. It has
  pages for every commander the command ledger names, every campaign group, every engagement and
  every registered source, plus the committed reports rendered from Markdown. An engagement page
  shows:
  - the frozen record;
  - both ledgers' entries, with their citations;
  - every dossier claim, with its quoted passage, source ID, locator, snapshot link and SHA-256.

  The pages present committed files only. `tests/test_site.py` builds the site and checks that every
  internal link and anchor resolves.
- **Hosting.** GitHub Actions runs `make check` on Python 3.11 and 3.14. A Pages workflow rebuilds
  the explorer from each pushed commit and publishes it at
  <https://masonpetrosky.github.io/generalship/>.

## Napoleonic scoping additions (2026-10-06)

The [scoping note](napoleonic-scoping.md) gains a seventh owner decision: which research dimensions
are researched in full.

- **What feeds a model.** Only strength and responsibility do: 34% of the Civil War claims and 36%
  of the citations.
- **Bodart.** The note records where Bodart's lexicon is digitized and how its Civil War totals
  compare with the ledger: 44 of 66 sides within 25%, and 7 beyond a factor of two.
- **CDB90.** Arnold's package links 49 CDB90 battles to CWSAC records, from an unpinned read.
- **Profiles.** Rating run 4's code reads a war profile, so a new war adds a profile rather than new
  model code.

## Napoleonic frame v1 (2026-10-06)

The frozen Napoleonic frame and the first research cohort are built ([design](napoleonic-frame.md)).
The work is primary-verified; no separate review was made.

- **Source.** Bodart's *Kriegs-Lexikon* (1908), Internet Archive `bub_gb_A0kNAAAAYAAJ`, is pinned with
  its OCR, page index, metadata and 228 page images. Pages 337–339 come from a second copy, whose scan
  shows an edge the first hides ([source additions](source-additions.md)).
- **Transcription.** Each of 227 pages was read twice, independently, by subagents (Claude Sonnet 5.5)
  under one brief, from the images alone.
  - The primary compared the readings entry by entry. It settled every disagreement and uncertain
    mark against crops of the full-resolution scan, and checked printed components against totals.
    The record is in `data/napoleonic/transcription-resolutions-v1.json`.
  - A pilot brief that allowed zooming cost about 60,000 tokens a page. The final brief, one read
    per image, cost about 8,000.
  - A seeded audit of 15 pages, 42 entries, found no frame-field error. That bounds the per-entry
    rate at 6.9% (one-sided 95%). It found one punctuation slip, corrected before the first commit.
- **Frame.** The 708 entries are classified mechanically. The rules fix:
  - the war, from the running head, checked against the belligerents;
  - membership: France's wars, 1792–1815, engagements only;
  - side A: named French troops, else a stated ally convention.

  The frame holds **663 engagements**; Bodart's winner is frozen as the outcome, and side A won 366.
  15 overrides and one running-head correction carry their reasons:
  - two misprinted years: Pojano printed 1905, Peterswalde 1809;
  - the misprinted heads of pp. 489–490;
  - five war corrections where a page head names the wrong war: Saalfeld, Amantea, Riga, Toulouse,
    Bayonne;
  - Condé;
  - three Neapolitan entries of 1815;
  - Lemnos and Copenhagen 1807, outside the frame as France was not engaged.
- **Cohort v1.** The 325 land engagements of 1805–1815 in 16 campaign groups, from
  `third-coalition 1805` (22 entries) to `hundred-days-1815 1815` (15).
- **Checks.** `make check` rebuilds the frame and cohort and fails on any difference.
  `tests/test_napoleonic.py` covers:
  - known outcomes such as Austerlitz, Waterloo and Valmy;
  - IDs and denominators;
  - the prose forms;
  - the override guards.

  Every in-frame entry's nations, side A and war, and the cohort's force and commander texts, were
  reviewed in full listings.

## Napoleonic evidence path (2026-10-06)

Recorded on 2026-10-16; the work is commit `1435766`.

- **Path.** Napoleonic drafts live in `data/napoleonic/evidence/<frame ID>.json` and are validated
  against cohort v1, with phase-record sides A and B. `python3 -m generalship
  napoleonic-evidence-check` verifies every registered source and the drafts; the build validates
  them too.
- **Brief v1.** `prompts/napoleonic-first-pass.md` applied scoping decisions 5–7:
  - each side's own public-domain sources;
  - original-language quotes with a marked English rendering;
  - figures read from registered page images;
  - strength and responsibility researched in full;
  - at most three source families per entry, Bodart included.
- **Packet.** `python3 -m generalship napoleonic-packet "<group>"` writes a campaign group's packet
  with each entry's printed Bodart text. The first was written for `third-coalition 1805`
  (22 entries).
- **Interrupted pass.** The 1805 first pass began the same evening and stopped before any dossier
  was written. It had registered 17 source records for Wertingen (B363a), uncommitted:
  - Alombert and Colin's French official history, t. III, both volumes;
  - Krauss's Austrian history of 1912;
  - selections from both;
  - six page images, each with a transcription of its figures.

## Research mode and brief v2 (2026-10-16)

- **Owner decision.** Asked what to do next, the owner set no usage cap and had the main session do
  the research itself: "Instead, let's just use no subagents. The main session should be able to
  handle everything." The [record](../data/napoleonic/owner-decision-research-mode-2026-10-16.json)
  amends scoping decision 6, which had one research agent per campaign. There is still no separate
  review; the work is primary-verified.
- **Posture and fortification.** Decision 7 named them the first candidate predictors, coded from
  the passages already read, but brief v1 and the validator never asked for them. Brief v2 adds
  both as coded dimensions, so a Napoleonic dossier covers nine.
  - `posture` codes which side took the offensive: `A_attacked`, `B_attacked` or `both_attacked`.
  - `fortification` codes which side fought from works a cited passage names: `A_fortified`,
    `B_fortified`, `both_fortified`, or `none_named` when the passages describe both positions and
    name none.
  - A known claim carries one code and an unknown claim none. The phase tags separate inherited
    works and orders from the commander's own decisions, which may be mediators.
  - `tests/test_napoleonic_evidence.py` covers the required dimensions, the code lists and codes
    on uncoded dimensions.
- **Selection check.** The source check now rebuilds every selection section from its recorded
  parent range and fails on any difference, missing or extra range, or unbound parent. All 1,586
  sections of the 431 registered selections passed when it was added. `tests/test_evidence.py`
  covers the failure cases.
- **Premise check.** Before the pass resumed, the primary counted Bodart's printed overall
  commanders in cohort v1 without reading winners. This was exploratory, with rough name matching,
  and is not committed as an artifact.
  - 82 commanders appear in two or more entries, and 30 in five or more.
  - 69 of the 82 are linked in one network of opponents.
  - 268 of the 325 entries print a figure for both sides.

## 1805 first pass, batch 1a (2026-10-17)

The first three entries of `third-coalition 1805`: Wertingen (B363a, 8 October), Günzburg (B363b,
9 October) and Haslach (B363c, 11 October). The main session researched, drafted and verified them
without subagents. The work is primary-verified; no separate review was made.

- **Sources.** Bodart and two further families: Alombert and Colin's French official history
  (t. II and t. III vol. 1) and Krauss's Austrian history of 1912
  ([source additions](source-additions.md)). Krauss draws on Alombert and Colin for French orders
  and movements, so his French figures are not independent of theirs.
  - Every figure in a strength value or a recorded loss is read from one of 34 registered page
    images. Figures seen only in the OCR are listed as deferred in each draft's open questions.
- **Drafts.** 82 claims with 524 citations: B363a has 23, B363b 26 and B363c 33. 81 are supported
  and one is disputed; none is unknown. Every draft covers the nine dimensions.
  - Phases: 28 unresolved, 27 inherited, 12 commander-created and 15 post-outcome.
  - Posture: side A attacked at Wertingen and Günzburg. At Haslach the French accounts have the
    Austrians attack and Krauss has both sides attack, so the draft carries both codes.
  - Fortification: none is named at Wertingen or Günzburg. At Haslach the French accounts name
    Austrian entrenchments and Krauss names none.
- **Disputes kept visible.**
  - Bodart's strengths against the sides' own figures. At Günzburg he gives side A 20,000,
    against the 3rd division's return of 7,069 (our sum) and Krauss's 7,000–8,000. At Haslach he
    gives side A 6,000, against 6,194 in the returns (our sum). His 25,000 for side B is the
    figure Dupont reported; Krauss estimates 18,000–20,000 infantry and 2,000–3,000 horse engaged.
  - Side A's loss at Wertingen: Bodart gives about 500 killed and wounded. Alombert and Colin give
    the cavalry reserve 19 killed and 89 wounded and Oudinot's division some thirty.
  - Haslach's result: Bodart records an Austrian victory, and Dupont's reports claim a complete
    French one; this is the batch's one disputed claim. Both histories reject or qualify Dupont.
  - Ney's report that the Austrians at Günzburg had been reinforced reads 1,500 men in Alombert
    and Colin and 15,000 in Krauss, both read from the page images.
  - Bodart's Haslach losses equal particular figures in the sources read (claim `bodart-losses`).
    But his 32% does not follow from 1,500 of 6,000, and the passages read identify 33 of his 43
    officers.
- **Gaps.** The most consequential are side B's own engaged strength and loss at Günzburg and
  Haslach, and side A's headcount nearer the day, as the returns read are of late September. The
  Austrian relations in the Kriegsarchiv files and Schönhals (1873) could close some of them.
- **Usage.** About 1.64 million tokens of the session's budget, roughly 550,000 an entry. The
  figure includes registering the three parents and learning their page structure. At that rate
  the group's 19 remaining entries would need about 10 million. Later batches reuse the
  registered sources and should keep drafts leaner, within the brief's ceiling.

## 1805 first pass, batch 1b (2026-10-17)

The Ulm phase of `third-coalition 1805`, eight entries:

| Entry | Engagement | Date (1805) | Claims |
| --- | --- | --- | --- |
| B364a | Parsdorf | 12 October | 20 |
| B364b | Elchingen | 14 October | 21 |
| B364c | Memmingen (capitulation) | 14 October | 18 |
| B364d | Herbrechtingen | 16 October | 20 |
| B365a | Ulm (capitulation) | 17 October | 19 |
| B365b | Neresheim | 17 October | 19 |
| B365d | Trochtelfingen (capitulation) | 18 October | 20 |
| B366a | Eschenau | 20 October | 19 |

The main session researched, drafted and verified them without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the same two families as batch 1a: Alombert and Colin, now with t. III
  vol. 2, which prints the reports and journals of the Ulm phase and Murat's pursuit; and Krauss
  ([source additions](source-additions.md)). Several of Krauss's figures for the pursuit match the
  French journals, so they are not treated as independent of them.
  - 100 records were registered, including 48 page images. Every figure in a strength value or a
    recorded loss is read from a registered page image; the drafts cite 52 figure transcriptions.
  - Figures seen only in the OCR are listed as deferred in each draft's open questions. Number
    words in the OCR now count as OCR figures too.
  - The four t. II page images of batch 1a were enlarged from 794 × 1123 pixels, not downscaled as
    their records say. The [erratum](source-additions.md) leaves the pinned records unchanged.
- **Drafts.** 156 claims with 712 citations. 153 are supported, two disputed and one unknown, and
  every draft covers the nine dimensions.
  - Disputed: Krauss dates the Parsdorf captures to 13 October, against Bodart's 12th; and
    Loison's squares of 4,000 men at Elchingen, which his own editors call exaggerated. Unknown:
    side A's loss at Trochtelfingen.
  - Phases: 61 unresolved, 37 inherited, 29 commander-created and 29 post-outcome.
  - Posture: side A attacked or pursued in all eight. The posture is commander-created at
    Parsdorf, Ulm, Neresheim and Eschenau, inherited at Elchingen and Trochtelfingen, and
    unresolved at Memmingen and Herbrechtingen.
  - Fortification: side B fought from named works at Memmingen and Ulm, and at Elchingen and
    Herbrechtingen in the French accounts, where Krauss names none. No works are named at
    Parsdorf, Neresheim, Trochtelfingen or Eschenau.
- **Disputes kept visible.**
  - Bodart's strengths against the sides' own figures:

    | Engagement | Bodart | Other figures |
    | --- | --- | --- |
    | Elchingen, side A | 16,000 | about 8,800 engaged (Alombert and Colin) |
    | Memmingen, garrison | 6,000 | 4,500 or 4,600 (Soult's letters, Krauss) |
    | Ulm, side B | 24,000 | 22,600, or 25,000 with the sick and wounded (an Austrian return in Krauss) |
    | Trochtelfingen, side B | 1,700 | 1500 infantry and about 100 riders (Werneck, by Krauss); 6,000 infantry and 800 cavalry (Dupont's journal) |

  - Losses:
    - Ulm's prisoners: 25,365 (Alombert and Colin's regimental list), 23,000 (Austrian figures)
      or 33,000 (the bulletin).
    - Neresheim's prisoners: 1,100 (Bodart), 1000 (Murat), 2,000 (the dragoon journal) or 2000
      (Krauss).
    - Eschenau's guns: 23 (Bodart), 33 (Krauss and the dragoon record) or 35 (the cavalry
      reserve's report).
  - Command:
    - Side B's commander at Herbrechtingen: Hohenzollern in Bodart, Werneck in Krauss.
    - Who sent Liechtenstein to Ney at Ulm.
    - Whether Werneck's cavalry left before the capitulation of Trochtelfingen (Krauss,
      Hohenzollern's letter) or escaped after it, against the treaty (the French reports).
  - Times: Herbrechtingen's night attack at 9 or 11 p.m.; Neresheim's attack at 5 or 5.30 p.m.
- **Gaps.** The most consequential gap is side B's strength in five drafts: at Elchingen,
  Herbrechtingen, Neresheim and Eschenau, and what surrendered at Trochtelfingen. It is side A's
  strength at Memmingen and around Ulm, and side B's own account of Parsdorf. Austrian returns in
  Krauss's appendices or the Kriegsarchiv files could close several; none was read in this pass.
- **Usage.** About 3.0 million tokens of the session's budget, roughly 375,000 an entry. The
  figure includes registering 100 records and learning the page structure of t. III vol. 2.
  About 10.3 million remain. At this rate the group's 11 remaining entries would need about 4.1
  million, and likely more, since they need new families (Koch, Angeli, Schönhals, the
  Correspondance).

## 1805 first pass, batch 1c (2026-10-17)

The Italian engagements of `third-coalition 1805`, four entries:

| Entry | Engagement | Date (1805) | Claims |
| --- | --- | --- | --- |
| B365c | Verona | 18 October | 20 |
| B367a | Caldiero | 29–31 October | 21 |
| B367b | Pojano | 2 November | 20 |
| B369b | Castelfranco | 24 November | 19 |

The main session researched, drafted and verified them without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and two new families ([source additions](source-additions.md)): Koch's
  *Mémoires de Masséna*, t. V (1850), the French account written from Masséna's papers, and
  Angeli's *Erzherzog Carl*, Bd. III (1897), the Austrian account written from the Kriegsarchiv
  files. Both are interested accounts. Angeli's source notes cite Koch's pages for all four
  actions, and Bodart's figures match or round Angeli's at Caldiero and Pojano, so the three are
  not fully independent here. Duhesme's report on Verona is read as Koch prints it.
  - 62 records were registered, including 29 page images. Every figure in a strength value or a
    recorded loss is read from a page image: Bodart's, through the frame transcription, or one of
    the 29. The drafts cite all 29 figure transcriptions.
  - Figures seen only in the OCR, now including ordinals, are not restated in values and are listed
    as deferred in each draft's open questions. Page numbers in Angeli's source notes are read in
    the OCR and marked so.
- **Drafts.** 80 claims with 540 citations. 79 are supported and one is disputed; none is unknown.
  Every draft covers the nine dimensions.
  - Disputed: Koch's verdict on Caldiero, an indecisive and bloody day with balanced losses,
    against the victory of side B in Bodart and Angeli.
  - Phases: 21 unresolved, 16 inherited, 27 commander-created and 16 post-outcome.
  - Posture: side A attacked at Verona and Pojano, and both sides attacked at Caldiero and
    Castelfranco; all four codes are commander-created.
  - Fortification: both sides fought from works at Verona, and side B from its entrenched position
    at Caldiero. No works are named at Pojano or Castelfranco.
- **Disputes kept visible.**
  - Bodart's strengths against the sides' own figures:

    | Engagement | Bodart | Other figures |
    | --- | --- | --- |
    | Caldiero, side A | 46,000 | 45,000 (Angeli); 41,355 in the field divisions on 18 October (Koch's order of battle) |
    | Pojano, side B | about 4,000 | 8 battalions and 4 squadrons (Koch); 7 battalions and 2 squadrons (Angeli); 7,000 in side A's patrol reports, which Koch calls exaggerated |
    | Castelfranco, side A | 14 battalions, 12 squadrons, 9,000 | 14 battalions and 8 squadrons (Angeli) |
    | Castelfranco, side B | 4,800 | about 4000 (Angeli); 6,000 infantry and 1,000 cavalry taken (Koch) |

  - Losses:
    - Verona, side B: 1,200 with 800 prisoners (Bodart), 1,800 (Koch), 1,500 prisoners (Duhesme)
      or 1622 at S. Giorgio and 76 at Veronetta (Angeli). Side A: about 900 (Bodart), or 150
      killed and 300 wounded (Koch, and Angeli as Masséna's statement).
    - Caldiero, side B: 5,700 killed and wounded and no prisoners (Bodart), 5,672 on the 30th
      including 1,800 prisoners (Koch), or 120 officers and 5552 men in all (Angeli).
    - Pojano's prisoners: 1,800 (Bodart) and 1800 (Angeli), or 5,000 (Koch), more than Bodart's
      strength for side B.
  - Castelfranco's date: Koch's page image prints 4 December for Reynier's march on Castel Franco,
    against Bodart's 24 November and Angeli's 24th. Koch's own narrative has Rohan at Bassano on
    the 23rd, and his errata list does not correct the date.
  - Others: how the 30th ended at Caldiero (Gardanne bivouacked on the ground won, Koch; side A
    driven back to Strà, Angeli); whether Verdier's demonstrations kept the Archduke from
    weakening his centre (Koch) or not (Angeli); and Angeli's footnote that the Archduke ordered
    the Verona works left unoccupied, against their occupation in both accounts.
- **Gaps.** The most consequential are side B's strength at Verona, which Bodart does not print;
  side A's strength at Caldiero on 29–31 October; and side B's strength and loss at Pojano and
  Castelfranco. Austrian returns and Hillinger's report in the Kriegsarchiv files Angeli cites, a
  French return of late October, or the Castelfranco capitulation could close them; none was read
  in this pass.
- **Verification.** The four drafts were checked as a campaign before release. The check removed
  OCR-only dates and ordinals from values; added page-image citations for dates and headings that
  values relied on, and Angeli's source notes 75 and 95; and, before registration, rewrote the
  parents' dependency notes to name each note that cites Koch.
- **Usage.** About 2.7 million tokens of the session's budget, roughly 680,000 an entry. The figure
  includes registering two new families (62 records) and learning their page structure. About 7.6
  million remain. At this rate the group's seven remaining entries would need about 4.8 million;
  they need families not yet registered, such as Schönhals and the Correspondance.

## 1805 first pass, batch 1d (2026-10-17)

The Tyrol and Vorarlberg engagements of `third-coalition 1805`, two entries:

| Entry | Engagement | Date (1805) | Claims |
| --- | --- | --- | --- |
| B368a | Scharnitz, with the Leutasch | 4 November | 23 |
| B368d | Dornbirn | 14 November | 21 |

The main session researched, drafted and verified them without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and two new families ([source additions](source-additions.md)): Moriggl's
  *Der Feldzug des Jahres 1805* (Innsbruck, 1861), the Tyrolean account written from Swinburne's
  papers, the Seefeld diary, Dipauli's notes and survivors' statements, and *Victoires et
  conquêtes*, t. XV (1819), the French compilation. Both are interested accounts. The plan's
  families were checked first and set aside: Angeli's Bd. III and Schönhals only summarise the two
  actions, Alombert and Colin's t. IV gives Scharnitz one sentence, the bulletins in the
  *Correspondance* t. XI say too little, Ney's memoirs end at Ulm, and Mathieu Dumas's volumes for
  1805 are not on the Internet Archive.
  - 52 records were registered, including 24 page images. Every figure in a strength value or a
    recorded loss is read from a page image: Bodart's, through the frame transcription, or one of
    the 24. The drafts cite all 24 figure transcriptions.
  - Moriggl is printed in Fraktur, and its OCR garbles letters and page numbers. The page of each
    quote comes from page marks mapped for pp. 298–439 and checked on the images. The parent repeats
    pp. 348–349 in a second OCR; no quote is taken from that copy.
- **Drafts.** 44 claims with 431 citations. 42 are supported and two are unknown, side A's loss and
  side A's information at Dornbirn; none is disputed. Every draft covers the nine dimensions.
  - Phases: 12 unresolved, 18 inherited, 8 commander-created and 6 post-outcome.
  - Posture: side A attacked at both. At Scharnitz the code is tagged commander-created, since Ney
    decided the attack; at Dornbirn it is tagged inherited, since no passage read shows Augereau or
    Mathieu deciding to attack there.
  - Fortification: side B fought from the fortress of Scharnitz and the Leutasch work, permanent
    works, so the code is tagged inherited. At Dornbirn, Moriggl names entrenchments in the Hohenems
    position and *Victoires et conquêtes* names no works; the two are coded separately, both with
    the phase unresolved.
- **Disputes kept visible.**
  - Scharnitz:
    - How the fort fell: three assaults beaten off on 4 November, the garrison's departure in the
      night and Ney's entry into the abandoned fortress (Moriggl), or the 69th's escalade under fire on 5 November
      (*Victoires et conquêtes*), against Bodart's 4 November.
    - The Leutasch garrison: three hundred (*Victoires et conquêtes*), or a battalion given as 600
      with militia companies of 117 and 219 (Moriggl).
    - Side B's prisoners and trophies: eighteen hundred men, a flag and sixteen guns (*Victoires et
      conquêtes*); about 1,500 men, 16 guns and 1 flag (Bodart); no total, twelve guns at Scharnitz
      and a detachment of 1000 prisoners escorted to Kufstein (Moriggl).
    - Side A's loss: about 400 (Bodart); about 36 dead and about 400 wounded, several hundred, 800
      or 1800 in the reports Moriggl quotes; 10 dead and 6 wounded at the Leutasch.
  - Dornbirn:
    - Side A's strength: 15,000 (Bodart), or about 9000 in Wolfskehl's report (Moriggl).
    - The detachment that escaped: about three thousand five hundred men under General
      Wartensleben, fifteen hundred of them cavalry (*Victoires et conquêtes*), or 12 of the 13
      squadrons and 6 guns under the colonels Kinsky and Wartensleben (Moriggl).
    - Where side B's main body stood (Feldkirch or Hohenems), the terms, and the works. Moriggl's
      own text also calls the event the capitulation of Hohenems; that is recorded as deferred,
      since no claim turns on the name.
    - Side B's strength agrees closely: 9 battalions and 4,000 men (Bodart); 3 generals, 160
      officers and 3895 men (Moriggl).
- **Gaps and the targeted follow-up.** The most consequential gap at both is side A's strength,
  which neither narrative gives as a total for the action. The follow-up for both was Moriggl's
  order of battle of the Grande Armée at its crossing of the Rhine (pp. 89, 92 and 93, transcribed
  from the page images; Moriggl names no source for it).
  - Augereau's corps had 16 battalions, 4 squadrons and 14,907 men at the crossing. Bodart's 16
    battalions, 4 squadrons and 15,000 for Dornbirn match it, though the passages read do not show
    whether he drew on Moriggl or on a common source.
  - Loison's and Malcher's divisions, whose brigades the narrative engages at Scharnitz and the
    Leutasch, had 15,615 men together at the crossing (our sum), against Bodart's about 13,000.
  - Both gaps are narrowed, not closed: the table is dated to the crossing, not the engagement, and
    in Moriggl's OCR Ney left part of his forces at Ulm. A return of either corps for November, or
    a report of Ney, Loison, Augereau or Mathieu, could close them; none was read in this pass.
- **Verification.** The two drafts were checked as a campaign before release. The check:
  - removed an OCR-only ordinal from a value;
  - added the page-image and OCR citations that values and renderings relied on, among them Sailer's
    request, the first appearance of the French, and the dates at Dornbirn;
  - corrected three overstatements: the agreement at Landeck, Moriggl's hedged judgment on the
    Hohenems position, and an outpost fight placed "before" Bregenz rather than near it.
- **Usage.** About 2.1 million tokens of the session's budget, roughly 1.05 million an entry. The
  figure includes the search beyond the planned families, registering two new families (52
  records) and mapping Moriggl's Fraktur page marks. About 5.4 million remain. The group's five
  remaining entries would need about 3.4 million at batch 1c's rate and about 5.3 million at this
  batch's; Schönhals, Alombert and Colin's t. IV and the *Correspondance* t. XI are still to be
  registered.

## 1805 first pass, batch 1e (2026-10-17)

The Danube engagements of `third-coalition 1805`, two entries:

| Entry | Engagement | Date (1805) | Claims |
| --- | --- | --- | --- |
| B368b | Mariazell | 8 November | 20 |
| B368c | Dürnstein | 11 November | 21 |

The main session researched, drafted and verified them without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and two families ([source additions](source-additions.md)):
  - Alombert and Colin's t. IV (1908), the French official history, of the family of tomes II and
    III. The drafts use its narrative and the documents it prints: Davout's report of 9 November,
    the 3rd corps' journal and two corps returns.
  - Schönhals's *Der Krieg 1805 in Deutschland* (1873), the Austrian account written in 1831.

  Both are interested accounts, and they are not fully independent. t. IV follows Schönhals on
  Merveldt's march without citing him. For the evening at Dürrenstein, Schönhals follows the
  Austrian relation that t. IV quotes. Schönhals also takes details from Kotzebue, whom t. IV
  rejects for the fighting.
  - 46 records were registered, including 21 page images. Every figure in a strength value or a
    recorded loss is read from a page image: Bodart's, through the frame transcription, or one of
    the 21. The drafts cite all 21 figure transcriptions; B368c also cites two of Moriggl's (pp. 89
    and 92).
  - t. IV's OCR misreads many figures, above all 1 as 4 (on p. 166, '488' for 155 and '4,600' for
    1,600). Regiment numbers count as ordinals. They stand in a value or rendering only where a
    page image cited in the same claim prints them.
- **Drafts.** 41 claims with 520 citations. 40 are supported and one is unknown, side A's loss at
  Mariazell; none is disputed. Every draft covers the nine dimensions.
  - Phases: 13 unresolved, 11 inherited, 10 commander-created and 7 post-outcome.
  - Posture: side A attacked at Mariazell. At Dürnstein the two accounts are coded separately. In
    Alombert and Colin both sides attacked: Mortier drove Miloradovitch back to Stein, and Dupont
    attacked Doktorow's column. In Schönhals only side B attacked. All three codes are tagged
    commander-created.
  - Fortification: at Mariazell, Schönhals has side B hold Schloss St. Sigmund (B_fortified,
    inherited), and Alombert and Colin name no works (none_named, unresolved). No works are named
    at Dürnstein (none_named, unresolved).
- **Disputes kept visible.**
  - Mariazell:
    - Side A's strength: about 15,000 (Bodart). Davout's report and Schönhals have only Heudelet's
      advanced guard engage, with no figure, and in Schönhals Merveldt admits no more than 200
      horse.
    - Side B's loss:
      - 4,000, mostly prisoners, and 16 guns (Bodart);
      - 400 dead, 600 wounded and 4,000 prisoners, 16 guns and 3 flags (Davout);
      - about 4,000 prisoners, 18 guns, 2 flags and 80 vehicles, and 150 more prisoners (Alombert
        and Colin);
      - 2500 men in all, many of whom soon returned (Schönhals).
    - St. Sigmund: a castle held by two companies (Schönhals) or a chapel (Alombert and Colin), and
      with it the fortification code.
    - Merveldt's rank: GM in Bodart, FML in Schönhals.
  - Dürnstein:
    - Side B's strength: 25,000 (Bodart); at least 16,000 assailing Gazan's division (Alombert
      and Colin); 10,000 for the turning force (Kotzebue, through Schönhals).
    - Side A's strength: 8,000 (Bodart). Alombert and Colin give 5,300 for Gazan's division and
      no figure for Dupont's.
    - Side A's loss:
      - 6,600 with 1,600 prisoners (Bodart);
      - about 1,600 to 1,700 with 1,100 to 1,200 prisoners (Alombert and Colin);
      - 980 (the Austrian report XIII-61);
      - 2000 prisoners besides many dead (Schönhals).
    - Side B's loss: 4,000 killed and wounded (Bodart), or 920 (the Austrian report).
    - Dupont's evening fight. In Alombert and Colin, Doktorow was forced to let Mortier pass and
      Dupont's division bivouacked on the field. In Kotzebue, through Schönhals, the division
      re-embarked for Rossatz.
    - Also disputed: the 4e dragons' fate, the trophies, Gazan's escape, the hours of the turning
      column and who set Loiben on fire.
- **Gaps and the targeted follow-ups.** At both engagements the most consequential gap is side
  A's strength.
  - Mariazell: Bodart gives about 15,000, but only an advanced guard of unknown strength
    engaged. The follow-up searched t. IV's appendix of situations for a return of the 3rd
    corps. There is none among the particular situations (pp. 748–770). The list of the Grande
    Armée at 6 brumaire (28 October), read from the page images of pp. 711, 723 and 724, gives
    the 13e légère and the 108e 2 battalions each but no men. The gap is narrowed to the advanced
    guard's composition, not closed.
  - Dürnstein: no strength for Dupont's division. The follow-up read the 6th corps' return of 4
    brumaire (p. 769), which records the division as detached with Murat and gives it no
    figures. Moriggl's order of battle, already registered, gives it 7 battalions and 5350 men at
    the Rhine crossing. The gap stays open.
  - Sources that could close them, none read: a return of the 3rd or 6th corps for November,
    Heudelet's detailed report, the journal of Dupont's division, or Alombert's book of 1897.
- **A lead for the group check.** t. IV's p. 770 was viewed while searching the situations and
  was not registered. It is the 7th corps' approximate return of 4 brumaire an XIV (26
  October), dated at Fribourg and signed by Donzelot.
  - As read from the image: 491 officers and 10,753 men present under arms, 11,244 in all, and a
    total force of 12,606. The column sums check (our arithmetic).
  - It bears on side A's strength at Dornbirn. B368d has Bodart's 15,000, Moriggl's 14,907 at the
    Rhine crossing and about 9000 in Wolfskehl's report.
  - It has not been added to B368d, whose first pass made its one follow-up.
- **Verification.** The two drafts were checked as a campaign before release. The check:
  - re-read in full every OCR section cited, and checked every page locator against the running
    heads;
  - removed OCR-only figures from values, among them dates and regiment numbers, and added the
    page-image citations (pp. 166 and 769) that the values relied on;
  - extended quotes that values went beyond;
  - corrected two misreadings: the corps quarters at Dürrenstein were Mortier's, not Gazan's, and
    the allies held their belief "for some time", not "long";
  - fixed a capturing-group bug in the scratch check for OCR digits, which before this batch had
    reported no digits; rerun on every committed draft of the group, it found nothing to
    correct;
  - completed the parents' inspection records from the session's commands. This corrected two
    statements of what had been read: the rest of t. IV's 10 November section was read only
    around keyword hits, and its 8 November section starts on p. 117.
- **Usage.** About 2.3 million tokens of the session's budget, roughly 1.15 million an entry. The
  figure includes registering two new families (46 records) and the two follow-ups through t.
  IV's appendix. About 3.1 million remain. The group's three remaining entries (Ober-Hollabrunn,
  Austerlitz and Steken) would need about 3.2 million at batch 1d's rate and about 3.5 million at
  this batch's, more than remains, and Austerlitz may need more than an average entry.

## 1805 first pass, batch 1f (2026-10-17)

The last three engagements of `third-coalition 1805`:

| Entry | Engagement | Date (1805) | Claims |
| --- | --- | --- | --- |
| B369a | Ober-Hollabrunn | 16 November | 21 |
| B369c | Austerlitz | 2 December | 21 |
| B370a | Steken | 5 December | 20 |

All 22 of the group's entries are now drafted. The main session researched, drafted and verified
these three without subagents. The work is primary-verified; no separate review was made.

- **Sources.** Bodart and two families for each entry ([source additions](source-additions.md)):
  - Ober-Hollabrunn and Austerlitz: *Victoires et conquêtes*, t. XV (1819), the French
    compilation registered in batch 1d, and Schönhals (1873), the Austrian account registered in
    batch 1e.
  - Steken: Schönhals and a new family, Völderndorff's *Kriegsgeschichte von Bayern* (1826). It is
    the Bavarian history, written on higher orders from the archives and the commanders' reports,
    Wrede's communications among them. Side A at Steken is Wrede's Bavarian corps. The other
    Bavarian candidate, Heilmann's *Wrede* (1881, Internet Archive `11746375bsb`), was found and
    not used: the brief allows two families besides Bodart.

  The three are interested accounts of their own sides. By its preface Schönhals draws what it
  says of the French army's operations from that army's bulletins, and *Victoires et conquêtes*
  cites the official bulletin in its Hollabrunn section, so for side A the two may share the
  bulletins. At Austerlitz Schönhals cites Dumas for the French strength and loss. No passage read
  shows dependence between Völderndorff and Schönhals.
  - 55 records were registered: the Völderndorff parent, three selections, 25 page images and 26
    figure transcriptions. One transcription is a second one of t. XV's p. 215, whose image batch
    1d registered, for the Hollabrunn passage at the top of the page.
  - Every figure in a strength value or a recorded loss is read from a page image: Bodart's,
    through the frame transcription, or one of the figure transcriptions. The drafts cite 27: the
    26 new ones and Schönhals's p. 137 from batch 1e.
  - The OCR misreads figures the images print: Schönhals's '16.000' for 15.000 on p. 169, and in
    Völderndorff '30 Kanonen' for 40 (p. 296), '50,000' for 30,000 (p. 299), and '291 Mann' for
    791 and '750 Mann' for 756 (p. 301). Schönhals's order of battle of the allied army (pp.
    177–178) is garbled in the OCR, and the drafts cite it only from the page images.
  - t. XV's leaf numbers shift by two between pp. 226 and 227 (leaves n255 and n258), so every
    image's printed page was checked on the image.
- **Drafts.** 62 claims with 561 citations, all supported; none is unknown or disputed. Every
  draft covers the nine dimensions.
  - Phases: 23 commander-created, 15 inherited, 12 unresolved and 12 post-outcome.
  - Posture: side A attacked at Ober-Hollabrunn, where Murat attacked Bagration's position behind
    Schöngrabern. Side B attacked at Steken, where Archduke Ferdinand attacked Wrede's positions at
    Stecken and Wonau. Both sides attacked at Austerlitz: the allies against the French right at
    Telnitz and Sokolnitz, the French on the Pratzen heights. All three codes are tagged
    commander-created.
  - Fortification: at Austerlitz side A fortified the santon, the height on which Lannes's left
    rested and which Napoleon regarded as the key of his offensive operations (A_fortified,
    commander-created). Neither account names works at Ober-Hollabrunn or Steken (none_named,
    unresolved).
- **Disputes kept visible.**
  - Ober-Hollabrunn:
    - Side A's strength: 30,000 (Bodart); twenty-two thousand who attacked (*Victoires*); no
      figure for the force engaged (Schönhals).
    - Side B: 7,000 Russians and Austrians (Bodart, his infantry and cavalry summed, our
      arithmetic); six thousand Russians, the Austrians having been allowed to separate before
      the fight (*Victoires*, OCR); 6000 Russians, with the Hessen-Homburg hussars of Nostitz's
      brigade in the fight (Schönhals).
    - The deceptions before the fight, side B's prisoners and side A's loss (about 2,000 in Bodart,
      considerable in Schönhals, no number in *Victoires*).
  - Austerlitz:
    - Side B's strength: 83,000 (Bodart); from more than eighty thousand to nearly a hundred
      thousand (*Victoires*); nearly 89.000 on 25 November and 82575 in the order of battle
      (Schönhals). The Austrians: 16,000 (Bodart) or about eighteen thousand (*Victoires*).
    - Side A's loss: 10,000 killed and wounded (Bodart); two thousand dead and four or five
      thousand wounded (*Victoires*); 800 dead and 6000 wounded (Dumas, through Schönhals).
    - Side B's loss: 36,000 with 20,000 prisoners (Bodart); more than forty thousand
      (*Victoires*); 5922 Austrians, about 15.000 Russian prisoners and 5000 to 6000 Russian dead
      and wounded (Schönhals).
    - Also disputed: the drowning in the retreat, Oudinot's grenadiers (Schönhals's pp. 167 and
      169) and Valhubert's death (t. XV's pp. 267 and 271).
  - Steken:
    - Side B's strength: 11,000 (Bodart); 8294 after the junction at Czaslau (Schönhals); 17
      battalions, 2,000 horse and 40 guns, and an enemy army of 30,000 (Völderndorff). Bodart's
      battalions, horse and guns are Völderndorff's.
    - Side B's loss: 800 (Bodart); 756 by the enemy's admission (Völderndorff); 205 (Schönhals's
      dead, wounded and missing, our arithmetic).
    - Side A's loss: about 1,000 (Bodart); 130 officers, 791 men and 56 horses (Völderndorff); 20
      officers and about 1000 men taken, besides dead and wounded (Schönhals).
    - Also disputed: the Austrian wing commanders, the days before the action, Wrede's rank and
      the manner of side A's retreat.
- **Gaps and the targeted follow-ups.**
  - Ober-Hollabrunn: side A's engaged strength. The follow-up read the passages around every hit
    for Hollabrunn, Schöngrabern and Guntersdorf in both parents and found no other figure. A
    return of the 4th and 5th corps and the cavalry reserve for mid-November could close it.
  - Austerlitz: side B's strength. The follow-up registered Schönhals's order of battle from its
    page images. Its recapitulation sums to 114 battalions, 10 companies, 170¾ squadrons, 82575
    men and 16565 horses. Bodart's 114 battalions and 83,000 agree with it (82575 rounded up, our
    arithmetic), but his 148 squadrons and 16,000 cavalry are not the table's. The table gives no
    guns, and its 3rd column's rows sum to 16 battalions against the recapitulation's 18. It does
    not separate the Austrians, so Bodart's 16,000 Austrians stay unchecked; the enclosure on the
    Austrian troops that Schönhals's p. 156 names could close that.
  - Steken: side A's strength on 5 December. Völderndorff gives Wrede 4,500 foot, barely 400
    serviceable horses and six guns on 29 November, and lists the units posted on the 5th without
    a total. The follow-up searched his OCR from the middle of p. 250 to the top of p. 283 for
    figures of men, horses, battalions, squadrons and guns and found none for Wrede's corps.
    Wrede's returns for early December or Schönhals's Beilage 37 could narrow both sides'
    strengths.
- **Leads for the group check.** The Steken follow-up found two brief accounts in Völderndorff
  outside that entry, read and not cited: Dürrenstein (p. 275 by the OCR page heads), with
  strengths for Gazan's division and the Russian army, and Hollabrunn (pp. 278–279), with a
  strength for Bagration's rearguard. They bear on B368c and B369a. With t. IV's p. 770 (batch
  1e's lead for B368d), they are leads, not additions to the drafts.
- **Verification.** The three drafts were checked as a campaign before release. The check:
  - read every cited passage, and checked each page locator against the OCR's running heads or
    page numbers;
  - checked every figure in a value against a page-image quote of the same claim, with a scratch
    check whose joiner was fixed first (it had merged digit groups across quotes); its one
    remaining flag, B369a's 7,000, is labelled our arithmetic;
  - replaced OCR-only figures in values and renderings with "(OCR)" markers, among them a
    distance at Ober-Hollabrunn and a column number at Steken;
  - corrected a page in the record of the Steken follow-up: Völderndorff's Hollabrunn account is
    on pp. 278–279 by the OCR page heads.
- **Usage.** About 2.8 million tokens of the session's budget, roughly 930,000 an entry,
  including a new family, 55 records and the order of battle. The group's 22 entries used about
  14.6 million, roughly 660,000 an entry. The cohort's other 15 groups hold 303 engagements: about
  200 million at the group's average rate, between about 115 million at batch 1b's rate and about
  350 million at batch 1e's. At about 15 million a session that is roughly 14 sessions, 8 to 24
  over the range. About 0.3 million remain in this session.

## 1805 group check (2026-10-17)

After batch 1f the main session checked the 22 drafts of `third-coalition 1805` together. The
check was bounded and is primary-verified; no separate review was made.

- **Scope.** Two scratch checks, run over every draft and kept outside the repository:
  - every digit in a claim's value against the page-image quotes of the same claim (Bodart's
    transcription and the figure transcriptions);
  - every English rendering marked as OCR that holds a digit or a number word.

  The passages behind each flag that bears on a strength, a loss or a date were read. Out of
  scope: re-reading the cited passages of batches 1a–1e, which each batch's own verification did,
  and the leads that batches 1e and 1f recorded.
- **Fixed.**
  - B364a (Parsdorf). Three claims said the Bavarian corps' journal dates the pursuit and the
    fight near Parsdorf to 20 vendémiaire (12 October). On the page images of t. III vol. 2 (pp.
    661–662), the paragraphs on the entry into Munich and the pursuit carry no date. They are
    headed by subject and follow the journal's 21 vendémiaire (13 October) entry. The claims now
    say so. Claim `date-of-captures` cites Bernadotte's letter dated at Munich on 20 vendémiaire
    at 11.30 in the evening, which reports the pursuit, and the 12 October date is marked as our
    reading.
  - B364a also stated two figures without quoting them: the 240 horses of Wrede's pursuit and the
    journal's 1,100 prisoners. The claims that state them now quote them from the page image.
  - B364c (Memmingen). Claim `side-b-losses` stated Bodart's 11 battalions and 6,000 men without
    citing him. The citation is added.
  - No status, phase or code changed. The group holds 465 claims, 4 of them unknown, with 3,294
    citations, 6 more than before the check.
- **No change after reading.** The 82 renderings flagged by the second check hold:
  - page numbers;
  - the pronoun 'one' and the adverb 'first';
  - batch 1c's marked OCR figures, written as '1 (OCR)' rather than '... (OCR)';
  - regiment numbers in B368c, each printed on a page image cited in the same claim.
- **Recorded, not changed: each draft keeps the standard of its batch.** The rule for figures seen
  only in the OCR tightened during the group. Batches 1a and 1b kept OCR-only dates and ordinals
  in values. Batch 1c removed dates and ordinals, and batch 1e added regiment numbers. The first
  check, run after the fixes, leaves entry IDs aside and finds two kinds of value digits:
  - 67 that occur only in an OCR quote of the same claim: 41 in batch 1a, 18 in 1b and 8 in 1c.
    They are dates, days of the month, and corps, division and regiment numbers. Batch 1c's 8 are
    days of the battle of Caldiero, which Bodart's entry prints.
  - 105 that occur in no quote of the same claim: 49, 23, 21, 9, 2 and 1 in batches 1a–1f. They
    include sums labelled as ours, a date converted from the Republican calendar, and two French
    idioms read as ranges ('de 12 à 1,500 mètres' and '3 à 400 prisonniers'). The rest are dates
    and ordinals taken from the context or from headings quoted in other claims.

  Each of the 67 was read in context, and none looks implausible against the events. None was
  checked against a page image. Bringing batches 1a–1c to the later rule would mean removing or
  re-citing these tokens. That would change no model input and is not done here.
- **Verification.** The evidence check passes on all 2,237 sources and 22 drafts. The packet was
  regenerated, `make reproduce` was run, and `make check` passes.

## 1806 first pass: Naples (2026-10-17)

The four engagements of `third-coalition 1806`, the French conquest of the kingdom of Naples:

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B370c | Campo Tenese | 9 March 1806 | 18 |
| B370d | Maida | 4 July 1806 | 21 |
| B371a | Siege of Gaëta | 4 March to 18 July 1806 | 20 |
| B379c | Siege of Amantea | 18 December 1806 to 6 February 1807 | 19 |

The frame's group also holds B370b, the naval action of 6 February 1806, which cohort v1 leaves
out because it keeps land entries only. The main session researched, drafted and verified the four
without subagents. The work is primary-verified; no separate review was made.

- **Sources.** Bodart, Koch and one further family for each entry
  ([source additions](source-additions.md)):
  - Koch's *Mémoires de Masséna*, t. V (1850), whose parent batch 1c registered, for all four. It
    is the French history from Masséna's papers and the war depot, and second-hand for side B.
  - Campo Tenese: the *Memoirs of the Comte Roger de Damas* (1913 English translation), the
    memoirs of side B's commander, with the editor's notes.
  - Maida: Bunbury's *Narratives* (1854), by the British army's Quartermaster-General in the
    Mediterranean, who rode the field. By its preface it was written many years after the events,
    and by the narrative his French figures rest on his memory of returns he held and lost.
  - Gaëta and Amantea: Colletta's *Storia del Reame di Napoli*, vol. II (1856), the history of the
    kingdom by a Neapolitan officer. The passages read give him no part in either siege and name
    no source.

  Damas, Bunbury and Colletta are new families. 127 records were registered: three OCR parents,
  four selections, and 60 page images with their figure transcriptions. Every figure in a strength
  value or a recorded loss is read from a page image: Bodart's, through the frame transcription, or
  one of the figure transcriptions. Sums are labelled as ours.
  - Bodart's 4,800 for side B at Maida is Bunbury's 4795 rank and file rounded up, and his 4,700 at
    Amantea equals Koch's three bodies (our arithmetic). His 3,000, 12,000 and 7,000 at Gaëta
    match figures in Koch, but the passages read do not show what he used.
  - No passage read shows dependence between Koch and Damas, Bunbury or Colletta.
  - Koch's OCR of his pièces justificatives and of Verdier's report on Amantea reads figures
    differently from his text, and no figure is taken from it. Koch's p. 282 is heavily inked: its
    transcription reads the first figure of '22' and of '48' by their shapes.
- **Drafts.** 78 claims with 715 citations: 76 supported and 2 unknown, side B's losses and its
  information at Amantea. Every draft covers the nine dimensions.
  - Phases: 27 inherited, 23 unresolved, 15 commander-created and 13 post-outcome.
  - Posture:
    - Campo Tenese: side A attacked (A_attacked). The posture is tagged inherited, because the
      council presided by Joseph set the attack on Damas's corps.
    - Maida: the accounts differ, so there are two claims, both commander-created. In Koch the
      French attacked a British line formed to receive them (A_attacked). In Bunbury both armies
      advanced to attack (both_attacked).
    - Gaëta and Amantea: side A besieged (A_attacked, inherited). At Gaëta the king and his council
      set the bombardment and the pace of the siege. At Amantea the siege carried out the marshal's
      orders.
  - Fortification:
    - Campo Tenese: side B fought from the redoubts Damas says he made (B_fortified,
      commander-created).
    - Maida: neither account names works that either side fought from (none_named, unresolved).
    - The two sieges: side B held permanent walls, and side A fought from its trenches and
      batteries (both_fortified). The code is tagged unresolved, because the permanent works are
      inherited and the siege works commander-created. A coding that counted only the defended
      position would give B_fortified.
- **Disputes kept visible.**
  - Campo Tenese:
    - Side B's strength: 10,000 (Bodart); about 12,000 for Damas's corps and about 18,000 for both
      corps, whose parts make about 20,000 (Koch); twelve thousand for Damas's army corps, which his
      editor thinks excludes Rosenheim's (Damas).
    - Side B's command: two corps, under Rosenheim and Damas (Koch); one army corps of two wings
      under Damas (Damas).
    - Side B's loss: 3,000, mostly prisoners, with 2 generals, 100 officers and all the guns
      (Bodart); 1,900 prisoners with two brigadier generals, 100 officers and a battalion of the
      guard, and the artillery (Koch); about 2000 prisoners, more than 100 of them officers
      (Damas's editor, who adds Marulli's 250 without saying what it counts).
    - The location: in Basilicata south of Lauria (Bodart); on the outskirts of Calabria between
      the border and Morano (Damas's editor).
  - Maida:
    - The date: 4 July (Bodart and Bunbury); the 5th (Koch).
    - Side A's strength: 4,300 (Bodart's infantry and cavalry); 4,800 (Koch); about 6300 in action
      of 7300 under command (Bunbury, from memory). The first two sums are ours.
    - Side B's strength: 4,800 English and Neapolitan infantry (Bodart); 7,000 English and 3,000
      Neapolitan or Sicilian troops embarked (Koch); 4795 rank and file marching and about 5300 in
      the field, with no Neapolitan or Sicilian unit named (Bunbury).
    - Side A's loss: 1,700 with 1 general and 55 officers (Bodart); 1,000 killed and wounded in
      the Swiss regiment (Koch); more than 500 French dead buried (Bunbury). Side B's loss: 350
      (Bodart); 326 killed and wounded (Bunbury, our arithmetic).
    - The posture, and the British position: on the beach with their backs to the sea (Koch); in
      the plain after a march along the shore (Bunbury).
  - Gaëta:
    - Side A's strength at the end: 12,000 (Bodart); about twelve thousand, beside a state of the
      siege troops totalling 12,016 (Koch); fourteen thousand (Colletta). Its artillery: 94 guns
      (Bodart); 90 pieces and a mobile battery of 6 (Koch); eighty heavy guns and mortars
      (Colletta).
    - Side B's strength: 4,000 at first and 7,000 at the end (Bodart); fewer than 6,000 before the
      siege, about 6,200 by deserters' reports in early July and 7,000 in his reflections (Koch);
      about seven thousand on 7 July and three thousand four hundred prisoners at the surrender
      (Colletta).
    - The French loss: about 1,000 with 86 officers (Bodart); 819 with 29 officers (Koch); eleven
      hundred (Colletta). The officer total and Koch's figures are our sums. The Neapolitan loss:
      about 1,000 (Bodart); about equal to the besiegers', without 152 deserters (Koch); nine
      hundred (Colletta).
    - Side A's commander: Masséna for the whole siege (Bodart); Lacour, then Gardanne from 17 May,
      with the marshal at Castellone only at the end (Koch).
    - Also disputed: the ships on 7 July, the rounds fired, the parole, the name of the governor's
      successor, why the prince defended the place, and the morning of the 18th.
  - Amantea:
    - Side A's commander: Reynier (Bodart and Koch); Verdier (Colletta, who does not name
      Reynier).
    - Side B's strength: about 1,300 (Bodart), a figure not in the passages read; regular troops,
      some hundreds of insurgents and the inhabitants (Koch); few soldiers and many Bourbon
      partisans (Colletta).
    - Side B's guns: 4 to 5 pieces (Koch); three iron cannon (Colletta).
    - The siege's length: 33 days (Koch); forty, without the first assault (Colletta).
    - Also disputed: the distance from Cosenza, the parole, the honours of war, the cause of the
      surrender, and the strength of Verdier's first attempt in December, before Bodart's dates
      (1,300 in Koch, three thousand two hundred in Colletta).
- **Gaps and the targeted follow-ups.**
  - Campo Tenese: the strengths engaged on 9 March. The follow-up read Koch's pièce justificative
    n° III (pp. 401–403) in the parent OCR, the army's composition at its reorganisation. It lists
    Reynier's corps by regiment, but its figures are garbled in the OCR and it is a state before
    the march, so it was not registered.
  - Maida: side A's strength and loss. The follow-up read the headings and tables of Koch's pièces
    II–XIV (pp. 400–428) for a return of Reynier's division in July and found none.
  - Gaëta: side B's strength. The follow-up searched the OCR of Koch's siege chapter for any other
    statement of the garrison's strength and found none. Pièce n° XI, to which Koch refers for his
    comparison of besiegers and defenders, is a note on King Joseph's guard.
  - Amantea: side B's strength. The follow-up searched all of Koch's OCR for Amantea and Mirabelli
    and found no strength for the garrison. It found only Koch's remark that Amantea and other
    places were simple coast batteries, not fortresses.

  A Neapolitan or British return could narrow the two garrisons' strengths, and a French return of
  early July the strength at Maida.
- **Verification.** The four drafts were checked as a campaign before release. The check:
  - read every cited passage, and checked each page locator against the page images or the OCR's
    page heads;
  - checked every figure in a value against a page-image quote of the same claim, and every
    English rendering of an OCR passage for digits and number words, with the 1805 group check's
    scratch checks; the remaining flags are page numbers and the pronoun 'one';
  - removed a citation that took Gaëta past the brief's ceiling. B371a cited one passage of
    Bunbury (p. 235), read for Maida, as a fourth family beside Bodart, Koch and Colletta. The
    claim that cited it, `side-b-objectives`, now rests on Koch and Colletta.
  - found every figure transcription cited. Of the selections' 41 sections, 26 are cited. The
    other 15 are 5 passages behind the source records' provenance notes and 10 OCR passages whose
    pages are cited from their images. The 5 are Bunbury's preface, a passage of the introduction
    to Damas's memoirs, the account of his manuscripts and his own note at their head, and
    Colletta's entry in his volume's index.

  The evidence check passes on all 2,364 sources and 26 drafts (543 claims, 6 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes.
- **Usage.** About 2.3 million tokens of the session's budget, roughly 580,000 an entry, including
  three new families and 127 records. The cohort's other 14 groups hold 299 engagements: about 175
  million at this group's rate and about 200 million at the 1805 group's. At about 15 million a
  session that is roughly 12 to 13 sessions. About 12.5 million remain in this session.

## 1806 first pass, batch 2a: Saalfeld, Jena and Auerstedt (2026-10-18)

The first batch of `fourth-coalition 1806` (23 entries), the war against Prussia and Saxony, from
Saalfeld to the two battles of 14 October:

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B371b | Saalfeld | 10 October 1806 | 22 |
| B372a | Jena | 14 October 1806 | 21 |
| B373a | Auerstedt | 14 October 1806 | 22 |

The group's five batches are planned in the raw directory's `NOTES.md`. The main session researched,
drafted and verified the three without subagents. The work is primary-verified; no separate review
was made.

- **Sources.** Bodart and two new families, one for each side
  ([source additions](source-additions.md)):
  - Foucart's *Campagne de Prusse (1806): Iéna* (1887), the French staff edition of documents from
    the archives de la guerre. It prints Napoleon's and the marshals' letters, the 2nd and 5th
    Bulletins and a later one, General Suchet's and Marshal Davout's reports, the 3rd corps's
    journal, Foucher's report on the 5th corps's artillery and M. de Mumpfling's Saxon report in
    French translation. Foucart adds notes quoting Colonel Blein and Lieutenant-Colonel von der
    Goltz, and his own tables.
  - Höpfner's *Der Krieg von 1806 und 1807*, Theil 1, Bd. 1 (1850), the Prussian history from the
    war archive, with reflections on each battle.

  92 records were registered: two OCR parents, two selections, and 44 page images (26 of Foucart,
  18 of Höpfner) with their figure transcriptions. Every figure in a strength value or a recorded
  loss is read from a page image. Sums are labelled as ours.
  - Bodart matches these sources in places, by our arithmetic:
    - At Saalfeld his 14 French guns equal Foucher's 2, 10 and 2, and his 33 guns Höpfner's 15
      and 18.
    - At Jena his side B officers (312, with 9 generals and 46 staff officers) and his Saxon
      officers (114) equal Höpfner's.
    - At Auerstedt his 3,000 prisoners and 115 cannon equal the 3rd corps's journal, and so do
      his 252 French officers.

    The passages read do not show what he used.
  - Mumpfling's report is a Saxon witness. It is counted in Foucart's family because it is printed
    in the same edition.
- **Drafts.** 65 claims with 1,220 citations, all supported. Every draft covers the nine
  dimensions.
  - Phases: 29 unresolved, 13 commander-created, 12 post-outcome and 11 inherited.
  - Posture:
    - Saalfeld: the accounts differ, so there are two claims, both commander-created. In Lannes's
      letter, the 2nd Bulletin and Höpfner, Lannes attacked the prince's position and the
      prince's last advance was a show of attack (A_attacked). In Suchet's report and Mumpfling's
      the prince made a main attack of his own (both_attacked).
    - Jena: both sides attacked (both_attacked, commander-created). The French attacked
      Tauentzien's detachment and later Hohenlohe's line. Hohenlohe, Holtzendorf and Rüchel made
      main attacks of their own.
    - Auerstedt: a meeting engagement in which both sides attacked (both_attacked,
      commander-created).
  - Fortification: none_named for all three, tagged unresolved.
    - Saalfeld: a coding that counted the barricaded gates would give B_fortified. One that also
      counted the garden walls covering the French skirmishers would give both_fortified.
    - Jena: counting the garden enclosures of Vierzehnheiligen as walls would give A_fortified.
    - Auerstedt: Hassenhausen was held from its houses, hollow roads, hedges and gardens, with no
      works named.
- **Disputes kept visible.**
  - Saalfeld:
    - Side A's strength: 12,000 with 14 guns (Bodart); hardly more than 4,000 of the division
      Suchet engaged (Lannes); half of that division (the 2nd Bulletin); about 14,000 (Höpfner).
    - The guns taken: 21 with 6 more expected, then 36 to 40 (Lannes); 25 guns and 2 howitzers
      (Foucher); 30 (the Bulletin); 33 (the parenthesis in Suchet's report, Höpfner and Bodart).
    - The prisoners: from about 800 (Lannes) to 1,500 or 1,800 (the parentheses in Suchet's
      report), against Bodart's 1,100.
    - The French loss: 172 for Suchet's division (Suchet); about 200 with 14 officers (Bodart).
    - The prince's last advance: a show of attack (Höpfner); a charge to carry the heights
      (Suchet); a decisive attack (Mumpfling).
    - Whether Hohenlohe's order reached the prince.
  - Jena:
    - Side A's strength: 96,000, of whom 54,000 came into action (Bodart). Foucart's tables give
      83,600 men and 12,300 horses, 95,900 in all (our arithmetic), with several divisions present
      but not engaged.
    - Side B's strength: 54,000 with 17,000 Saxons (Bodart); some 50,000 (Höpfner); 40,000 for
      Hohenlohe and 15,000 for Rüchel (Goltz); 44,000 and 28,000 (Foucart's estimates); 80,000
      for the two corps before Jena (the 5th Bulletin).
    - The French loss:
      - 1,000 or 1,100 killed and 3,000 wounded (the 5th Bulletin), read as covering both fields;
      - 2,645 with 75 officers for Suchet's division, perhaps with Saalfeld (Suchet);
      - about 6,000 with 333 officers (Bodart);
      - no credible figure (Höpfner).
    - Side B's loss:
      - 30,000 to 40,000 prisoners and more than 20,000 killed or wounded for both fields (the
        Bulletin);
      - about 12,000 killed and wounded, 15,000 prisoners and 112 cannon (Bodart, the men from
        French sources);
      - 312 officers (our arithmetic) and 24 Prussian guns without the battalion guns, the men's
        loss not to be stated (Höpfner).
    - The French centre's second attack: at Hohlstedt (the Bulletin); at Vierzehnheiligen
      (Foucart's note, from Suchet's report).
  - Auerstedt:
    - Side A's strength: 27,300 with 44 guns (Bodart); 26,000 present of 28,874 effective
      (Foucart); about 33000 (Höpfner).
    - Side B's strength: 50,000 (Bodart, Goltz, the 5th Bulletin and Höpfner); about 48—49,000
      (Höpfner's reckoning); 54,000 (Foucart's estimate); more than 60,000 (Davout).
    - The French loss: 252 officers and 6,581 men in three divisions (the 3rd corps's journal);
      7,100 with 252 officers (Bodart); 270 officers and 7000 men (a French self-report in
      Höpfner).
    - The Prussian loss: about 15,000 killed or wounded, 3,000 prisoners and 115 cannon (the
      journal); about 10,000 killed and wounded, 3,000 prisoners and 115 cannon (Bodart); 268
      officers (our arithmetic) and 57 guns without the battalion guns (Höpfner).
    - Also disputed: how far the reserve and the Guards were engaged, the fates of Schmettau and
      the Duke of Brunswick, and the hour Gudin's division crossed at Kösen.
- **Gaps and the targeted follow-ups.**
  - Saalfeld: side A's strength. The follow-up searched Foucart's OCR for 'SITUATION' and
    'Suchet', and read the documents of 11 October and the 2nd Bulletin. It found no return of
    the 5th corps. Foucher's guns, 2, 10 and 2, make Bodart's 14 (our arithmetic).
  - Jena: side A's loss. The follow-up searched Foucart's Jena documents (pp. 621–668) for
    'pertes' (12 hits) and 'tués' (24), read every hit, and selected and transcribed Suchet's
    report. The hits are mostly losses of single units. Two larger totals were read only in the
    OCR: the 4th corps's journal for the division Saint-Hilaire and the cavalry, and Ney's for
    his advanced guard. There is no return for the French army at Jena.
  - Auerstedt: how much of side B came into action. The follow-up read Höpfner's account
    (pp. 429–471), added the fight at Sulza to the selection, and transcribed four pages. In
    Höpfner the division Arnim fired no shot before the retreat was ordered, and the Guards and
    light troops at Sulza, 8 battalions (our arithmetic), fought a flank action. No source read
    counts the troops engaged.
- **Verification.** The three drafts were checked as a batch before release. The check:
  - read every claim of all three drafts against its cited passages and their context, and
    checked each page locator against the page images or the OCR's page heads;
  - checked every figure in a value against a page-image quote, and every English rendering of an
    OCR passage for digits and number words. The remaining flags are page numbers, number words,
    and figures read from page images.
  - fixed what it found:
    - Saalfeld:
      - renderings that dropped the sources' hedges ('il paraît', 'wohl', 'sans doute');
      - a footnote of Foucart's credited to Suchet's report;
      - a mistranslated 'sous le rapport de' and an overstated 'last attack';
      - the subject of Suchet's advance and the timing of the prince's march;
      - the family note, which had counted Mumpfling's report as a separate family.
    - Jena:
      - Rüchel's message to Tauentzien, whose addressee the value had left unnamed;
      - the cause of Rüchel's march: the prince's request, chosen over the King's summons;
      - the answer to Zeschwitz, which Höpfner does not attribute to the prince;
      - the prince's order to Holtzendorf, which its bearer could not deliver in time, and
        Holtzendorf's attack, now cited as made;
      - dropped hedges ('mußte', 'wohl', and Höpfner's judgment that waiting was wise);
      - 'alors' rendered as 'at last', and 'en venir aux mains' as 'the general engagement';
      - an overstated 'last favourable moment';
      - two renderings that ran beyond their quotes.

      17 citations were added, chiefly to show who spoke or acted.
    - Auerstedt:
      - the 'Laffetenkasten' rendering, Höpfner's Meile, and several referents;
      - four added citations;
      - an inspection note on p. 428 and an overstatement about chapter 10;
      - Foucart's page range (668–671).
  - found all 44 figure transcriptions cited. Of the selections' 17 sections, 16 are cited. The
    exception is Foucart's `second-bulletin`, whose text is cited from the transcriptions of its
    pp. 522 and 524.

  The evidence check passes on all 2,456 sources and 29 drafts (608 claims, 6 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 6.2 million tokens of the session's budget, roughly 2 million an entry. The
  batch held the group's three largest battles, two new families and 92 records. Its verification
  read every claim of all three drafts against its passages.
  - Of the group's other 20 entries, 14 are capitulations (one after an investment) and one is a
    siege. The other five are battles or combats: Halle, Lübeck, Czarnowo, Pultusk and Golymin.
  - The cohort's 296 remaining engagements would need about 600 million tokens at this batch's
    rate. At the finished groups' rates they would need about 170 to 200 million.
  - About 6.3 million remain in this session.

## 1806 first pass, batch 2b-i: Erfurt, Halle, Spandau and Prenzlau (2026-10-18)

The first part of batch 2b of `fourth-coalition 1806`, from the capitulation of Erfurt to Prince
Hohenlohe's at Prenzlau. Batch 2b is split in two so that each commit's verification stays
bounded; 2b-ii, from Stettin to Wolgast, follows.

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B373b | Erfurt (capitulation) | 15 October 1806 | 18 |
| B374a | Halle | 17 October 1806 | 19 |
| B374b | Spandau (capitulation) | 25 October 1806 | 18 |
| B374c | Prenzlau (capitulation) | 28 October 1806 | 18 |

The main session researched, drafted and verified the four without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the two families of batch 2a, in their next volumes
  ([source additions](source-additions.md)):
  - Foucart's *Campagne de Prusse (1806): Prenzlow–Lubeck* (1890). For Erfurt it prints Murat's,
    Colonel Préval's, the major general's and the Emperor's letters and General Rott's report on
    the artillery of the reserves. For Halle it prints Bernadotte's and Dupont's letters of 18
    October, with extracts of the 1st corps's journal in Foucart's footnotes. For Spandau it prints
    Latour-Maubourg's note, Bertrand's two reports, Lannes's letter with the capitulation and the
    commandant's reply, and the Emperor's letter to Davout. For Prenzlau it prints Milhaud's note,
    Murat's letter to the Emperor and Grouchy's report.
  - Höpfner's *Der Krieg von 1806 und 1807*, Theil 1, Bd. 2 (2nd edition, 1855), the Prussian
    history. For Prenzlau it quotes Massenbach's memoir, follows Rittmeister v. d. Marwitz's report
    and cites Hohenlohe's.

  70 records were registered: two OCR parents, two selections and 33 page images (18 of Foucart,
  15 of Höpfner) with their figure transcriptions. The selections also hold the sections for
  2b-ii. Every figure in a value is read from a page image or from Bodart. Sums are labelled as
  ours.
  - Bodart matches these sources in places:
    - At Erfurt his 65 guns equal Höpfner's armament of the Petersberg.
    - At Halle his officers, guns and flags equal Höpfner's figures, and his killed and wounded and
      French loss come close to them (our arithmetic).
    - At Prenzlau his 10,000 men and 1,800 horses are Höpfner's estimate, and his 45 flags and 64
      guns are the French reports' figures as Höpfner gives them.

    The passages read do not show what he used.
- **Drafts.** 73 claims with 692 citations: 70 supported and 3 unknown. The unknowns are side A's
  losses at Erfurt, Spandau and Prenzlau, which no passage read gives; they are not set to zero.
  Every draft covers the nine dimensions.
  - Phases: 33 unresolved, 20 inherited, 10 commander-created and 10 post-outcome.
  - Posture: side A attacked in all four (A_attacked).
    - Erfurt and Spandau are tagged unresolved. The passages read show Murat's pursuit and summons
      at Erfurt and Lannes's investment and summonses at Spandau, but no order from above to attack
      either place.
    - Halle is commander-created: Bernadotte attacked by his own decision under a general order.
    - Prenzlau is commander-created: Murat ordered the attack on the suburb on the field.
  - Fortification: B_fortified for all four, tagged inherited.
    - Erfurt: the Petersberg and the Cyriaksburg had been put in a state of defence. A coding that
      counted only the fight on the heights before the town would give none_named.
    - Halle: the town's wall, gates and bridges. Counting the French defence of the captured gates
      would give both_fortified; counting only the fight for the position beyond the town would
      give none_named.
    - Spandau: the citadel in its lake, which surrendered before a shot was fired.
    - Prenzlau: the town's wall, palisades and gates, which checked the pursuit. Counting only the
      open position where the army capitulated would give none_named.
- **Disputes kept visible.**
  - Erfurt:
    - The men taken: 10,000 (Höpfner, Bodart); 6,000 to 7,000 surrendered, or at least 6,000
      prisoners and 5,000 wounded (Murat).
    - The guns: 65 (Bodart; Höpfner's armament of the Petersberg); 60 in battery and 20 to 25
      battalion guns (Murat).
    - The hour of Ney's infantry's arrival, which Höpfner and Murat give differently (OCR).
  - Halle:
    - Side B's strength: very nearly 11,000 in action (Höpfner); 13,700 (Bodart); nearly 25,000,
      with 20,000 defending the position (Bernadotte); 20,000 to 25,000 (the journal); about 30,000
      (Dupont).
    - The prisoners: about 5,000 (Bernadotte); 4,000 to 5,000 (Dupont); 4,200 (Bodart). Höpfner
      gives about 5000 killed, wounded, captured and missing, and cites the Duke of Württemberg's
      total of 3000 and some hundred.
    - The guns: at least 30 (Bernadotte); about thirty (Dupont); 11 without the regimental guns
      (Höpfner, Bodart); 8 (the Duke).
    - Side A's loss: under 800 by the French figure in Höpfner; about 800 (Bodart); 400 to 500 in
      Dupont's division (Dupont).
    - The divisions with the cavalry: Dupont and Drouet in Höpfner, Dupont and Rivaud in the French
      documents.
  - Spandau:
    - The garrison: not over 900 (Höpfner); 1,000 (Bodart); 1,200 (Lannes, and the Emperor's
      prisoners). Bertrand's informants give 800, or 1,400 with the 600 more apparently there (our
      arithmetic), and he saw no more than 400 on the ramparts.
    - The guns: 71 in Höpfner's ammunition count; 80 (the Emperor); 50, 60 or 90 (Bertrand's
      informants); a dozen in battery (Bertrand, OCR).
    - Whether the capitulation was concluded before the French occupied the walls (Höpfner says
      not).
  - Prenzlau:
    - Side B's strength and prisoners: Höpfner's table of 300 officers, 8831 men and 1616 horses,
      with some units not counted, and his estimate of not over 10,000 men and 1800 horses; 10,000
      with 400 officers (Bodart); 16,000 infantry and 6 cavalry regiments (Murat); 18,000 and 36
      guns (Milhaud's informants); 7-8000 (Massenbach).
    - Guns and flags: 64 and 45 (Bodart); 60 and 60 (Murat), with 18 guns taken by Grouchy; 8 guns
      in the suburb (Grouchy); 30 besides the regimental guns (Höpfner).
    - The terms: prisoners of war in Murat, released on parole in Höpfner; arms laid down in Murat,
      only stacked in Höpfner.
    - Whether Lannes's corps was near: the parlementaire's and Murat's claims, Taubenheim's
      voltigeurs, and Höpfner's note on Lannes's arrival at Templin.
- **Gaps.** No targeted follow-up was run in this sub-batch. Each draft names the record that
  could close its most consequential gap:
  - Erfurt: side B's strength and composition at the surrender. A Prussian or French return of the
    prisoners could close it. Side A's strength before the town is unknown.
  - Halle: side B's strength in action, and how its loss divides between the bridges and town, the
    position and the regiment Treskow's column. A page image of Höpfner's order of battle
    (pp. 44–45), whose table the OCR garbles, could give the units and their strengths.
  - Spandau: the garrison's size. Lannes's promised return of the place or a French list of the
    prisoners could settle it.
  - Prenzlau: side B's strength and loss at the capitulation. A French return of the prisoners or
    the sources of Höpfner's table could settle it.

  While drafting, Höpfner's Prenzlau selection was extended back to p. 177, so that the Prussian
  account of the fight in the suburb is citable.
- **Verification.** The four drafts were checked as a sub-batch before release. The check:
  - read every claim of Erfurt, Halle and Spandau against its cited passages and their context.
    Prenzlau had its full recheck while it was drafted, and its Foucart citations were rechecked
    for headings.
  - checked that the subject and attribution of each statement are in the claim's own quotes,
    including letter headings, signatures and the corps journal's closing attributions;
  - checked every figure in a value against a page-image or Bodart quote, and every rendering of an
    OCR passage for digits and number words. New this sub-batch, it also checked every figure in
    the open questions against the draft's page-image quotes. The remaining flags are page numbers,
    an edition number, number words, figures read from page images, labelled sums and one hour that
    the page image leaves uncertain.
  - fixed what it found:
    - Erfurt:
      - values and renderings that ran beyond their quotes: the Langensalza order, Höpfner's
        judgment and the Emperor's terms;
      - Foucart's `erfurt-16-oct` section, extended back to the major general's letter heading on
        p. 34;
      - the selection's note, which called Préval a general (he was a colonel), and the parent
        record's Erfurt pages (pp. 33–40);
      - figures read only in the OCR that the open questions restated.
    - Halle:
      - the description of the town, given as Foucart's note, is a footnote that closes with the
        corps journal's attribution. A paragraph on p. 100 that follows the journal extract has no
        attribution of its own and is now given as Foucart's footnote, not the journal's;
      - headings and closing attributions added, and subjects brought inside the quotes;
      - overstated verbs ('carried', 'stopped the pursuit', 'match', 'no food or drink');
      - the corps number in the journal's attribution, read only in the OCR, elided.
    - Spandau:
      - Latour-Maubourg's heading, missing from the transcription of p. 315, read from the image
        and added. The record was re-registered before it was committed.
      - Bertrand's two reports now cited with their headings and signatures;
      - the attribution of Lannes's postscript, and renderings that ran beyond their quotes.
    - The family notes now give the basis for Höpfner's reliance on the post-war judicial inquiries,
      the preface of his first volume, instead of asserting it for each place.

  The evidence check passes on all 2,526 sources and 33 drafts (681 claims, 9 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 2.4 million tokens, roughly 600,000 an entry. The sub-batch held one battle,
  three capitulations, two new volumes and 70 records.
  - The cohort's 292 remaining engagements would need about 175 million tokens at this rate.
  - About 3.9 million remain in this session.

## 1806 first pass, batch 2b-ii: Stettin, Pasewalk, Boldekow, Küstrin, Anklam and Wolgast (2026-10-18)

The second part of batch 2b of `fourth-coalition 1806`: the capitulations that followed Prince
Hohenlohe's at Prenzlau, from Stettin to Wolgast. Batch 2c, from Lübeck to Nienburg, follows.

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B374d | Stettin (capitulation) | 29 October 1806 | 18 |
| B375a | Pasewalk (capitulation) | 29 October 1806 | 18 |
| B375b | Boldekow (capitulation) | 30 October 1806 | 18 |
| B375c | Küstrin (capitulation) | 1 November 1806 | 18 |
| B375d | Anklam (capitulation) | 1 November 1806 | 18 |
| B375e | Wolgast (capitulation) | 3 November 1806 | 18 |

The main session researched, drafted and verified the six without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the two families of sub-batch 2b-i, whose selections already held these
  sections ([source additions](source-additions.md)):
  - Foucart's *Campagne de Prusse (1806): Prenzlow–Lubeck* (1890), the French side's documents:
    - Stettin: Murat's letter with the capitulation, Belliard's and Lasalle's letters and the 24th
      Bulletin. Murat's further orders and Lannes's and Belliard's continuations were read only in
      the OCR.
    - Pasewalk: Murat's letters of 28 and 30 October, Milhaud's letter to Belliard with Foucart's
      note, and the 24th Bulletin.
    - Boldekow: Lannes's and Murat's letters of 31 October. Lannes's further letter was read only
      in the OCR.
    - Küstrin: the Emperor's letter to the Grand Duke of Berg and the 25th Bulletin, both of 2
      November.
    - Anklam: Lasalle's, Belliard's, Beker's and Murat's letters and the 25th Bulletin, with further
      letters read only in the OCR. Murat's letters pass on Beker's reports.
    - Wolgast: Murat's letter to the Emperor, Belliard's orders and report, Boyer's and Déry's
      letters, the capitulation, and Colonel Dommanget's report on Guérin's detachment.
  - Höpfner's *Der Krieg von 1806 und 1807*, Theil 1, Bd. 2 (2nd edition, 1855), the Prussian
    history: its account of the capitulations after Prenzlau (pp. 209–236) and of Küstrin
    (pp. 324–328). For Anklam it quotes Mathieu Dumas's account of the French side. The Stettin
    passage names no source beyond "a reliable report" on the state of the works, and the other
    passages name none.

  94 records were registered: 47 page images (24 of Foucart, 23 of Höpfner) with their figure
  transcriptions. No parent or selection was added. Every figure in a value is read from a page
  image or from Bodart. Sums are labelled as ours.
  - Bodart matches Höpfner's figures at every place (our arithmetic):
    - Stettin: his 5,300 with 100 officers is Höpfner's 100 officers and 5184 men rounded up, and
      his 281 guns are Höpfner's 187 serviceable and 94 for emergencies.
    - Pasewalk: his 185 officers, 8 guns and 1 wagon are Höpfner's, and his 2,100 horses round up
      Höpfner's 2087. His 4,200 is close to Höpfner's 4228 officers and men.
    - Boldekow: his 25 guns, 48 wagons and 800 horses are Höpfner's, and his about 600 men round
      up Höpfner's 564.
    - Küstrin: his 2,400 men and 92 guns equal Höpfner's about 2400 and his 80 and 12 guns.
    - Anklam: his 1,100 infantry and 1,100 cavalry are Höpfner's 1100 infantry and 1073 horses
      rounded up, and his 2,200 is their sum.
    - Wolgast: his 500 wagons are Höpfner's, his 2,500 men equal the lower of Höpfner's figures
      for the column's horses (2500–3000), and his Colonel Daru is Höpfner's Colonel Darü.

    The passages read do not show what he used.
- **Drafts.** 108 claims with 1,017 citations: 104 supported and 4 unknown. The unknowns are side
  A's losses at Stettin, Pasewalk, Boldekow and Küstrin, which no passage read gives; they are not
  set to zero. Every draft covers the nine dimensions.
  - Phases: 45 unresolved, 37 inherited, 12 commander-created and 14 post-outcome.
  - Posture: side A attacked in all six (A_attacked), and side B capitulated.
    - Stettin and Boldekow are tagged unresolved. At Stettin, Murat sent Belliard to summon the
      commandant, but Lasalle had begun the summons before Belliard came; the passages read do not
      settle whether it was Lasalle's own initiative or Murat's order. At Boldekow they do not show
      who set the French advance, and the contact was made by the Prussian lieutenant sent out to
      reconnoitre.
    - Pasewalk, Küstrin, Anklam and Wolgast are tagged inherited:
      - Pasewalk: Milhaud's approach was set by the pursuit before it, and the parleys were begun
        by the Prussian officers.
      - Küstrin: Davout ordered Gudin's division against the place.
      - Anklam: Murat ordered the move and the summons.
      - Wolgast: Murat ordered the pursuit over the Peene, as the order to Lasalle to which
        Foucart's note on p. 627 refers shows for the hussars.
  - Fortification:
    - Stettin and Küstrin: B_fortified, tagged inherited, for their permanent works.
    - Wolgast: B_fortified, tagged inherited, on the capitulation's words "the place" and "the
      glacis" alone. Every other passage read would give none_named.
    - Pasewalk, Boldekow and Anklam: none_named, tagged unresolved. At Anklam the passages name a
      bridge that could be drawn up and a closed town, but no works.
- **Disputes kept visible.**
  - Stettin:
    - The garrison: 100 officers and 5184 men (Höpfner); 5,300 with 100 officers (Bodart); 5,500
      taken (Lasalle); 6,000 (the Bulletin).
    - The guns: 187 serviceable and 94 for emergencies (Höpfner); 281 (Bodart); 120 (Lasalle); 160
      (the Bulletin).
    - The hour of the capitulation. It is dated 6 in the evening of the 29th and was approved by
      Belliard that night; Belliard reported it at 1 in the morning; Höpfner has it carried out in
      the night to the 30th, with Lasalle in the town at 6 in the morning before it was signed.
      Murat's report is dated 2 in the morning in its dateline and 5 in the morning in Höpfner.
    - Romberg's rank: Major General (Bodart); General-Lieutenant (Höpfner); lieutenant-général (the
      capitulation).
    - Bodart's "without a stroke of the sword" against Belliard's few cannon shots.
  - Pasewalk:
    - Side B's strength: 185 officers and 4043 men with 2087 horses, 8 guns and 1 powder wagon,
      and Hagen's 2000 infantry (Höpfner); 4,200 with 185 officers, 2,100 horses, 8 guns and 1
      ammunition wagon (Bodart); 2,000 cavalry, 3,000 infantry and 5,000 prisoners (Milhaud); 6,000
      (Murat and the Bulletin).
    - Side A: 600 horse (Milhaud); 700 (Bodart).
    - The flags: 36 (Milhaud); none counted by Höpfner or Bodart.
    - Who received the capitulation: Milhaud (Bodart and the French letters), or a negotiator with
      powers from the Grand Duke, the draft going to him at Löcknitz for ratification (Höpfner).
  - Boldekow:
    - The men: 564 from Höpfner's figures (our arithmetic); about 600 (Bodart); 1,500 and 200
      dragoons (Lannes). Murat counts 60 mounted gunners taken separately.
    - The guns: 25 (Höpfner, Bodart); 30 (Lannes). The wagons: 48 ammunition wagons (Höpfner,
      Bodart); 60 caissons and many wagons (Lannes).
    - Whether the escort capitulated (Bodart) or had gone off across the Peene (Höpfner).
    - The park's destination (Spandau, Lannes; Stettin, Murat) and its horses (starved, Höpfner;
      well horsed, Lannes).
  - Küstrin:
    - The garrison: about 2400 with 1600 fit (Höpfner); 2,400 (Bodart); 4,000 prisoners (the
      Emperor, the Bulletin).
    - The guns: 80 on the walls and 12 in reserve (Höpfner), 92 by our arithmetic; 92 (Bodart); 80
      (the Emperor); 90 (the Bulletin).
    - Side A: 1,500 under Gauthier (Bodart); the 85th regiment, left under Gauthier when Gudin's
      division was recalled (Höpfner). Who summoned the place: Gudin (Höpfner) or Davout (the
      Bulletin).
    - Bodart's "without striking a blow" against Höpfner's fight at the bridgehead on 31 October,
      in which Lieutenant Falkenhayn was shot dead.
  - Anklam:
    - Side B's strength: 1100 infantry and 1073 horses (Höpfner); 2,200 (Bodart); 1,200 and some
      mounted cavalry and more than 1,500 infantry (Beker's count); 4,000 (the Bulletin and Dumas).
      Earlier estimates: the postillon's 6,000; Beker's 2,000 and then 3,000 with 1,000 to 1,200
      cavalry; Murat's 3,000 to 4,000 with 1,400 or 1,500 horses. Murat's 400 taken in the tail and
      Beker's more than 300 cavalry and as many infantry may or may not be inside these.
    - Side B's guns: none (the postillon); guns (Murat); 4 horsed guns (Beker's count); none named
      by Höpfner.
    - The course of the action:
      - Höpfner: a bridge held until a parlementaire came, and Hiller's detachments captured outside
        the town, with no charge.
      - Murat on 31 October: only the tail taken, the rest across the Peene behind a raised
        drawbridge. On 1 November: a very vigorous charge in the town.
      - The Bulletin and Dumas: a charge on the plain and an entry into the town with the enemy,
        which Höpfner calls "so many words, so many untruths".
    - The French loss: an adjudant sous-officier and a few dragoons (Murat), in a charge that
      Höpfner's narrative does not have.
    - Side B's commander: General v. Bila (Bodart); the brothers Bila I and Bila II (Höpfner); 2
      generals (Beker).
    - Names as printed: Becker and Beker; Boussard, Boussart and Broussart.
  - Wolgast:
    - The strength. Bodart: 2,500, mostly train troops, with 500 wagons. Höpfner: 500 wagons and
      2500–3000 horses for Langwerth's column at Friedland. Déry: about 2,000 men, 84 officers and
      4,000 to 5,000 horses. The French report: 800 cavalry depot men, 1,500 infantry and 300
      vehicles. Murat: an escort of about 1,000 men for the equipages that passed Demmin. None says
      how many came under Langwerth's capitulation and how many under Prittwitz's.
    - The war chest: taken (Bodart); embarked at Anklam on the 29th (Höpfner); the King's treasure
      of 10 millions gone 6 days before, and a single regimental chest of 1,000 francs found (Déry).
    - The French commander: Colonel Daru (Bodart); Colonel Darü's raiding party (Höpfner); Déry,
      chef d'escadron in his letter's heading and the Grand Duke's aide-de-camp in the
      capitulation, which he signed.
    - One capitulation (Bodart) or two, Langwerth's at Anklam and Prittwitz's at Wolgast (Höpfner).
    - The date: 3 November (Bodart); 2 and 3 November (Höpfner); signed on 2 November to be
      carried out the next day (the capitulation).
    - The town's country: Prussia in Bodart's locator; Swedish Pomerania in the French report, in
      Murat and in Höpfner's Swedish officers.
- **Gaps.** Two targeted follow-ups were run:
  - Küstrin: an OCR search of Foucart's volume for Küstrin, Gauthier, Ingersleben and Duplin found
    no French report of the capitulation besides the Emperor's letter and the 25th Bulletin.
    Davout's own correspondence, a further family, was not read.
  - Wolgast: the order to which Foucart's note on p. 627 refers, and the French letters around it
    (pp. 618–621), were read. They settled the posture's phase as inherited and gave the dragoon
    detachment as 50 men from each of its two regiments. The hussars' strength is still unknown.

  Each draft names the record that could close its most consequential gap:
  - Stettin: side A's strength. The only figure is the 800 cavalry and 2 guns before which the
    garrison laid down its arms. A return of Lasalle's brigade or Murat's situation reports could
    settle it.
  - Pasewalk: side A's strength, 600 (Milhaud) or 700 (Bodart). A return of Milhaud's brigade could
    settle it.
  - Boldekow: who and how many side B were; side A's force is not given at all. A French return of
    the prisoners, or Lannes's outpost reports, could settle both.
  - Küstrin: side A's strength, and with it whether a garrison of about 2400 surrendered to a
    single regiment. A return of the 85th for 1 November could settle it.
  - Anklam: side B's strength, and what was taken in the fighting as against at the capitulation.
    Beker's promised return, or the return Belliard asked for, could settle it.
  - Wolgast: the size of each side. A French return of the prisoners could settle side B.
- **Verification.** The six drafts were checked as a sub-batch before release. The check:
  - read every claim of Stettin, Pasewalk, Boldekow, Küstrin and Anklam against its cited passages
    and their context. Wolgast had its full recheck while it was drafted.
  - checked that the subject and attribution of each statement are in the claim's own quotes.
    Where Höpfner refers to the subject only by a pronoun, the claim also cites the sentence that
    names it.
  - checked every figure in a value against a page-image or Bodart quote, every rendering of an
    OCR passage for digits and number words, and every figure in the open questions against the
    draft's page-image quotes.
  - read on the page images figures that the OCR misreads or loses:
    - in Höpfner: "am 26." (OCR "20.") on p. 225, "1. November" on p. 226, "1000 Pferden" on
      p. 230, "1¼ M." (OCR "14 M.") on p. 235, "könne" (OCR "konne") on p. 327, and the table on
      p. 214, which the OCR garbles;
    - in Foucart: "500" (OCR "Ô00") on p. 530, datelines whose "30" and "1806" the OCR gives as
      "80" and "1808", and Déry's "2 novembre" (OCR "8").
  - fixed what it found:
    - Stettin: the words "seen and approved the present capitulation to be carried out", printed
      above Romberg's and Lasalle's names, are no longer read as Lasalle's approval; whose approval
      they record is not shown. Also "the Emperor's hussars", a missing citation, and an open
      question's note on a heading read only in the OCR.
    - Pasewalk: wording brought into line with its quotes, among it "found there", "came back"
      and "not practicable", and subjects brought inside the quotes.
    - Boldekow: Braun II's name brought inside the quotes; "Friedland, in Mecklenburg", which no
      passage read gives, removed; "by the time of the capitulation".
    - Küstrin: renderings that ran beyond their quotes; the ground restated from the passages
      (the abatis and wolf pits, and the bridge the commandant had already set on fire); Bodart's
      "without striking a blow" now cited in the posture claim; "the Grand Duke of Berg" for Murat,
      whom no quote there names.
    - Anklam: anchor sentences cited where Höpfner names the subject only by a pronoun; renderings
      of passages the claim does not cite removed, and Beker's report rendered in parts matched to
      the claims that cite them; Beker's charge "in person"; the French loss put "in a charge that
      Höpfner's narrative does not have", not one he denies.
    - Wolgast, while it was drafted: names, units and attributions corrected against their quotes,
      Langwerth marked as named by context where the OCR line that names him is garbled, and a note
      that Bodart's locator does not say whether it describes 1806.
    - Across the sub-batch: the attribution of the remark printed after Déry's letter on p. 627;
      the cross-note on Belliard's wagons of flour, grain and baggage, which no draft assigns to
      Anklam or Wolgast; Boldekow's 564, labelled as our arithmetic.

  The evidence check passes on all 2,620 sources and 39 drafts (789 claims, 13 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 3.5 million tokens, roughly 590,000 an entry. The sub-batch held six
  capitulations and 94 records, with no new volume.
  - The cohort's 286 remaining engagements would need about 170 million tokens at this rate.
  - About 0.35 million remain in this session.

## 1806 first pass, sub-batch 2c-i: Ratkau (2026-10-18)

The first part of batch 2c of `fourth-coalition 1806`: Blücher's capitulation at Ratkau on the
morning after the fight for Lübeck. It was taken alone because the session's remaining budget
could hold one bounded capitulation but not the Lübeck battle. Lübeck (B376a), Magdeburg (B376c),
Hameln (B376d) and Nienburg (B377a) follow in 2c.

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B376b | Ratkau (capitulation) | 7 November 1806 | 18 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the two families of batch 2b, whose cited passages were all read from
  registered page images ([source additions](source-additions.md)):
  - Foucart t. II, the French side's documents:
    - the Grand Duke of Berg's letter to the Emperor and Belliard's letter to the major general,
      both of 7 November (p. 757);
    - the rest of Belliard's letter and the capitulation (p. 759);
    - Bernadotte's letter to the Emperor (p. 783) and Soult's letter (p. 785), both of 8 November;
    - the 29th Bulletin of 9 November (pp. 799 and 802).
  - Höpfner Bd. 2, pp. 297 and 300–305, the Prussian account of the night at Ratkau, the surprise
    at Schwartau, the summons, the negotiation and the capitulation. For the prisoners it cites
    C. v. W.'s *Operationsplan der preußisch-sächsischen Armee im Jahre 1806*, which was not read.

  26 records were registered: 13 page images (6 of Foucart, 7 of Höpfner) with their figure
  transcriptions. No parent or selection was added. No figure in a value is taken from the OCR.
- **Drafts.** 18 claims with 157 citations: 17 supported and 1 unknown, side A's losses, which no
  passage read gives and which is not set to zero. Phases: 7 unresolved (with the unknown),
  5 commander_created, 4 inherited and 2 post_outcome. Posture is coded `A_attacked` as
  commander_created, from the French moves of the morning of the 7th: the Grand Duke of Berg's
  encirclement and Bernadotte's preparation to attack. Fortification is `none_named` and
  unresolved. The boundary note keeps the fight for Lübeck (B376a) out of the
  entry, leaves the prisoners of the Schwartau night surprise for B376a to place, does not add the
  Bulletin's 16,000 for both days, and excludes Travemünde's surrender of 8 November and Pelet's
  capitulation of 11–12 November.
- **Disputes kept visible.**
  - Side B's strength: Höpfner's about 8000 men left, and C. v. W.'s 4050 infantry and 3760
    cavalry, 7810 in our arithmetic; Bodart's 9,000 with about 4,000 cavalry; Belliard's estimate
    of 12 or 15,000 prisoners; the Bulletin's 16,000 for the two days together.
  - The squadrons that laid down their arms: 52 for Belliard and Bernadotte, 53 for Soult.
  - Side A: Bodart's about 40,000, or the 80,000 the French generals named to Blücher.
  - Who summoned Blücher, and on whose authority the capitulation was accepted.
  - The name: Ratkau in Bodart and Höpfner, Ratzkaw in the capitulation, Schwartau in the Bulletin.
- **Gaps.** No targeted follow-up was run. The most consequential gap is side A's strength, which
  only Bodart's figure and the generals' claim give; the fold-out situation tables after Höpfner's
  p. 939 are the lead and were not read. Deferred: Belliard's promised return, the original
  capitulation, the rest of Bernadotte's and Soult's letters (pp. 784 and 786), Compans's order on
  p. 763 (read only in the OCR), the C. v. W. work, Höpfner's p. 306 and the inquiry records.
- **Verification.** The draft was checked before release. The check:
  - reread every cited passage against its page image and transcription, and read the figures
    3760, 8000, 27 and 52, and 53 and 6,000 from full-resolution crops; the OCR's 3700 for the
    cavalry is corrected to the printed 3760;
  - fixed what it found: anchor sentences that name Blücher cited where Höpfner says only "the
    General"; "the Grand Duke of Berg", since no quote names Murat; the Grand Duke's remark that
    reasons are not customary in a capitulation, now cited where the claim uses it; the date of
    Bernadotte's letter; renderings that ran beyond their quotes, among them the men and horses
    "exhausted and shaken"; the flags, whose source letter also covers the 6th; and the Bulletin's
    figures, now given for the two days and for the day at Lübeck as it gives them.

  The evidence check passes on all 2,646 sources and 40 drafts (807 claims, 14 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 0.3 million tokens for the one entry and its 26 records, with no new volume.
  - A single capitulation is not a fair rate for the battles to come, and the earlier estimate of
    165 to 190 million tokens for the cohort's other 285 engagements stands.
  - Under 0.03 million remain in this session, so Lübeck to Nienburg are left to the next one.

## 1806 first pass, sub-batch 2c-ii: Lübeck (2026-10-18)

The second part of batch 2c of `fourth-coalition 1806`: the storm of Lübeck on 6 November, the
day before the capitulation at Ratkau (B376b). Magdeburg (B376c), Hameln (B376d) and Nienburg
(B377a) complete batch 2c.

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B376a | Lübeck (engagement) | 6 November 1806 | 19 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the two families of batch 2b, whose cited passages were all read from
  registered page images ([source additions](source-additions.md)):
  - Foucart t. II, the French side's documents:
    - Bernadotte's letter to the Grand Duke of Berg from Schönberg, 4 in the morning of
      6 November (p. 732);
    - his letter to the major general of 7 November (pp. 732–735 and 738–740), with the 1st corps
      journal in the footnote of p. 735;
    - Soult's letter to the Emperor of 6 November (pp. 741–743), with the 4th corps's report and
      General Lariboisière in its footnotes;
    - the Grand Duke of Berg's letter to the Emperor of 6 November, 9 in the evening
      (pp. 744–745);
    - the 29th Bulletin of 9 November (p. 801, with pp. 799 and 802 from sub-batch 2c-i).
  - Höpfner Bd. 2, pp. 272–273, 277, 279, 282–284, 287–288, 292–295 and 299: the Prussian account
    from Gadebusch to the fall of the town, Major Ende's capitulation and Major Witzleben's
    detachment. The surprise of Schwartau is cited from pp. 300–301, registered for 2c-i.

  54 records were registered: 27 page images (13 of Foucart, 14 of Höpfner) with their figure
  transcriptions. No parent or selection was added. No figure in a value is taken from the OCR.
- **Drafts.** 19 claims with 342 citations, all supported. Phases: 7 unresolved,
  5 commander_created, 4 post_outcome and 3 inherited.
  - Posture is coded `A_attacked` as commander_created. The attack followed the marshals' decision
    of 4 November to leave Blücher no time and Bernadotte's own order on seeing the defences.
  - Fortification is coded `B_fortified` as inherited: side B held the town's permanent walls,
    ditches and gates.
  - The boundary note places the night surprise of Schwartau in this entry, as B376b left it to
    do. Its prisoners, most of the regiment Kunheim by Höpfner, are reported here and not added to
    Bodart's figures. The note also:
    - keeps the Swedish detachment taken at Schlutup apart from the Prussians where the sources
      do;
    - does not split the Bulletin's 16,000 prisoners for both days;
    - excludes Ratkau (B376b), Travemünde's surrender and Pelet's capitulation.
- **Disputes kept visible.**
  - Side B's strength:
    - Bodart: 15,000.
    - The 1st corps journal: about 20,000 on the rampart and around the town, with about 5,000
      outside.
    - Bernadotte, writing at 4 that morning: very few men at Lübeck.
    - Höpfner: 13 battalions, later reinforcements and 52 guns.
  - The prisoners of the day:
    - about 4,000 (Bodart and the Bulletin);
    - more than 5,000 including the Swedes (Bernadotte);
    - at least 6,000 (Soult);
    - 5,000 (the Grand Duke of Berg);
    - 5—6000 lodged in the churches (Höpfner).
  - The guns: from Höpfner's 22 without the regimental cannon to the Bulletin's 60.
  - The Swedes taken: more than 600 (Bernadotte), 1,000 or 1,200 (the Grand Duke), 1,600 (the
    Bulletin).
  - Side A's loss: Bodart's about 2,000, and Bernadotte's more than 1,500 killed or wounded in the
    1st corps.
  - The squadrons cut off after the town fell.
  - Who directed side A's attack: the Grand Duke of Berg principally, in Soult's letter, or the
    marshals' dispositions, in the Grand Duke's.
- **Gaps.** No targeted follow-up was run.
  - The most consequential gap is side A's strength. Bodart's 30,000 is the only count read, and
    the French letters name divisions without numbers. The fold-out situation tables in Foucart's
    annexes, after p. 939, are the lead for this entry and for Ratkau; they were not read.
  - Deferred:
    - Foucart pp. 736–737, the rest of Bernadotte's account of the storm with the 1st corps
      journal, read only in the OCR;
    - the untranscribed parts of pp. 733 and 739–741, and the Grand Duke's postscript (p. 746);
    - Höpfner's pages between those transcribed, among them the fight at the Burgthor, and his
      plan of Lübeck.
- **Verification.** The pages and the draft were checked before release. The check:
  - transcribed every figure from the page images, mostly on full-resolution crops, and corrected
    the OCR's misreadings to the print:
    - 25 pieces on the Burgthor front, not 26;
    - Legrand's 2,500 prisoners, not 600;
    - Höpfner's 4—5000, not 45000;
    - his ½4 Uhr, not 4 Uhr;
  - fixed the date note of p. 733 before registration: it had named the wrong page for the date
    line of Bernadotte's letter;
  - reread every cited passage against its transcription;
  - added three citations that were missing:
    - the ships carrying Swedish troops at Schlutup, which the strength claim names;
    - the 4th corps's attribution of the Fackenburg footnote;
    - the Hamburg-road column's surrender to Soult's light cavalry, now worded as the Grand Duke
      gives it.

  The evidence check passes on all 2,700 sources and 41 drafts (826 claims, 14 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 1.0 million tokens for the one entry and its 54 records, by the session's token
  counter.
  - That is above sub-batch 2b-ii's rate of about 590,000 an entry and about half of each large
    battle in batch 2a. Lübeck has three French reports and a long Prussian account.
  - The estimate for the cohort's other 284 engagements stands at about 165 to 190 million tokens.
- **Corrections to the 2c-i entry.**
  - Its last line, "Under 0.03 million remain in this session", described what was left of that
    session's token allowance at the time. The work went on in a new allowance, and Lübeck is
    recorded here.
  - Its gap note places the fold-out situation tables after "Höpfner's p. 939". They are in
    Foucart's annexes, after p. 939, as the B376b draft says.

## 1806 first pass, sub-batch 2c-iii: Magdeburg (2026-10-18)

The third part of batch 2c of `fourth-coalition 1806`: the investment and capitulation of
Magdeburg, from Ney's first summons on 23 October to the garrison's defile on 11 November. Hameln
(B376d) and Nienburg (B377a) complete batch 2c.

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B376c | Magdeburg (capitulation) | 8 November 1806 | 18 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the two families of batch 2b, whose cited passages were all read from
  registered page images ([source additions](source-additions.md)):
  - Foucart t. II, the French side's documents:
    - Ney's letters to the major general of 23 and 25 October and of 2, 3 and 7 November
      (pp. 276, 347–348, 642–643, 677–679 and 764–765), and his daily report on the blockade of
      2 November (pp. 644–645);
    - General Marchand's letter to Ney of 2 November (pp. 643–644);
    - the Emperor's letters to Ney of 7 and 12 November (pp. 766–767 and 827) and to Lannes of
      9 November (p. 795);
    - Ney's two letters to the Emperor of 8 November, with the armistice of 7 November and the
      capitulation's articles 1 to 4 in their footnotes (pp. 787–791), and his letter of
      11 November, with General Roguet's memoirs in a footnote (pp. 824–826);
    - the 29th, 30th and 31st Bulletins (p. 803, with p. 799 from sub-batch 2c-i; pp. 806
      and 827).
  - Höpfner Bd. 2, pp. 330–336: the Prussian account of the fortress, the governor, the
    investment, the meeting of 6 November, the armistice, the capitulation and the booty. In this
    section he cites Ney's correspondence captured at Gutstadt in 1807 and the records of the
    inquiry into the capitulation.

  66 records were registered: 33 page images (26 of Foucart, 7 of Höpfner) with their figure
  transcriptions. No parent or selection was added. No figure in a value is taken from the OCR.
- **Drafts.** 18 claims with 438 citations, all supported. Phases: 8 unresolved, 5 inherited,
  3 post_outcome and 2 commander_created.
  - Posture is coded `A_attacked` and left unresolved. Ney invested, bombarded and summoned the
    fortress, and the garrison's sorties were counterattacks within the siege. The passages read
    show no order from above to invest or attack. The Emperor's order to bombard is dated after
    Ney's trial bombardment and refers to an earlier letter that was not found.
  - Fortification is coded `both_fortified` and left unresolved: the permanent fortress against
    Ney's entrenched posts under its fire. Counting only the defended fortress would give
    `B_fortified`.
  - Side A's losses are a partial post_outcome claim. Ney's daily report gives 2 killed and
    3 wounded on 30 and 31 October and none for the other days it covers; no French loss is read
    from 3 November on.
  - The boundary note counts the remnants Prince Hohenlohe left in the garrison here, not at
    Prenzlau (B374c), and excludes Hameln and Nienburg.
- **Disputes kept visible.**
  - The garrison:
    - Höpfner's return: 24,118; Bodart: 24,000;
    - Ney: at least 8,000 (23 October), 15,000 (2 November), 20,000 with the sick and wounded
      (8 November) and 22,000 at the defile;
    - Williben: more than 16,000, which Ney thought exaggerated;
    - the Emperor and the 29th and 30th Bulletins: 16,000;
    - Roguet: 20,000 prisoners reached the Rhine.
  - The guns: 577 (Höpfner's return and Bodart), 700 (Ney on 11 November, and Höpfner from Ney's
    report), or 800 and about 800 (Ney on 8 November, the Emperor, the 30th and 31st Bulletins).
  - The generals: Bodart's 16 released on parole, the number Höpfner names (our count), against
    20 in Ney, the 31st Bulletin and Höpfner's figures from Ney's report.
  - The date and hour:
    - the 8th in Bodart, Höpfner, Ney, the capitulation's date line and the 30th Bulletin; the
      7th in the Emperor's letter of 9 November;
    - 1 o'clock in Höpfner, the evening in Ney;
    - the Ulrich gate on the 10th (article 2 and Höpfner), the gates on the 9th (the 30th
      Bulletin).
  - The armistice: signed for side B by du Troussel and Le Blanc in Foucart's text; Höpfner adds
    Renouard.
  - The night of 4 to 5 November: French attacks on the Neustadt (Höpfner) or a Prussian sortie
    repulsed (Ney).
  - The inhabitants: no hindrance to the defence (Höpfner), against the burghers' threat of
    revolt and a party for capitulation (Ney and the 29th Bulletin).
  - The regimental chests: in the fortress (the Emperor and the 29th Bulletin) or gone with
    Hohenlohe's corps (Ney, 11 November).
  - The defile: 4 columns from 9 to 3 (Ney), 4 columns with 20 cavalrymen each (Höpfner), or
    8 columns finished at 6 in the evening (Roguet).
- **Gaps.** No targeted follow-up was run.
  - The most consequential gap is side A's strength. Bodart's 16,000 is the only total read.
    Höpfner says Ney's corps hardly had the garrison's strength and had 900 cavalry; Ney's letters
    give his cavalry and detachments but no infantry count. The fold-out situation tables in
    Foucart's annexes, after p. 939, remain the lead.
  - Deferred:
    - the capitulation's articles 5 to 18 (pp. 790–791), the end of the Emperor's letter to
      Lannes (p. 795) and the rest of Roguet's footnote (p. 825);
    - seen only in the OCR: the Emperor's letter to Ney of 9 November (p. 794), his letter of
      10 November on receiving the capitulation (p. 811), the major general's orders after the
      defile (p. 820) and the administration's use of the Magdeburg magazines (pp. 863–866);
    - not found: Ney's plan of the blockade, and the earlier letter in which the Emperor told Ney
      that the bombardment should keep increasing.
- **Verification.** The pages and the draft were checked before release. The check:
  - transcribed every figure from the page images, mostly on full-resolution crops, and corrected
    the OCR's misreadings to the print, among them:
    - the date lines of Ney's letters of 23 and 25 October and 2 and 3 November (pp. 276, 347,
      642 and 677);
    - the year 1806 in the armistice's closing line, read as 1836 (p. 788);
    - Höpfner's 3 infantry regiments, read as 23 (p. 336);
  - left the damaged second figure of the hour in the capitulation's article 3 unread
    ('1[?]') and out of the values;
  - searched the volume for further French documents and added the 29th and 30th Bulletins'
    Magdeburg passages;
  - reread every cited passage against its transcription and fixed what the reread found:
    - the Emperor's sentence on the Russians now cites the sentence that names them;
    - his sentence on the letters from Stettin does not name the place; the draft now says so;
    - Ney's letter of 25 October gives Colbert's crossing as a plan for the next day;
    - Höpfner says a formal council of war was expected; the draft no longer says none was held;
    - the demolitions of 29 October and the foraging of the 31st are now the defenders' and the
      garrison's, as Höpfner gives them, not Kleist's;
    - Ney's report would burn Sudenburg and the Closterberg, not the Neustadt;
  - added passages the reread showed were needed:
    - the armistice's parties and their agreement on the capitulation's main points;
    - Marchand's judgment of Kleist;
    - Ney's request for more light cavalry and the detachments coming from Erfurt;
    - Ney's information of 11 November on the regimental chests and the Hesse treasure;
    - the Emperor's leave for a Prussian officer to confirm the fall of Küstrin and Stettin;
    - Höpfner's six days of confusion in the town.

  The evidence check passes on all 2,766 sources and 42 drafts (844 claims, 14 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 1.5 million tokens for the one entry and its 66 records, by the session's
  token counter.
  - That is above Lübeck's 1.0 million. Magdeburg has 33 pages of documents and a seven-page
    Prussian account.
  - The estimate for the cohort's other 283 engagements stays at about 165 to 190 million
    tokens.
- **Corrections to the running notes.** The notes placed Höpfner's Magdeburg section at
  pp. 308–336 and Hameln and Nienburg at pp. 340–378. The Magdeburg section is pp. 330–336; the
  pages before it cover other events, among them General Pelet's regiment after Lübeck
  (pp. 308–309). Hameln and Nienburg are chapter 19, on the Weser, pp. 339–383.

## 1806 first pass, sub-batch 2c-iv: Hameln and Nienburg (2026-10-18)

The last part of batch 2c of `fourth-coalition 1806`: the blockade and capitulation of Hameln and
the capitulation of Nienburg, the two Prussian fortresses on the Weser. Batch 2c is complete.

| Entry | Engagement | Dates (Bodart) | Claims |
| --- | --- | --- | --- |
| B376d | Hameln (capitulation) | 20 November 1806 | 18 |
| B377a | Nienburg (capitulation) | 26 November 1806 | 18, 1 unknown |

The main session researched, drafted and verified both entries without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the two families of batch 2b. Foucart's *Campagne de Pologne*, t. I, the
  same author's next volume, joins his family. Every cited passage was read from a registered page
  image ([source additions](source-additions.md)):
  - Foucart t. II, the French side's documents:
    - the Emperor's letters to the King of Holland of 22 and 31 October (pp. 222–223 and 559), to
      Mortier of 7 November (pp. 771–772) and to Ney of 9 November (p. 794);
    - Mortier's letters to the Emperor of 12 and 13 November (pp. 834–835 and 845–846);
    - the 29th and 32nd Bulletins (p. 805, with p. 799 from sub-batch 2c-i; pp. 848–849).
  - *Campagne de Pologne*, t. I (1882):
    - in a footnote on pp. 132–133, the 33rd Bulletin with the suspension of arms of 16 November,
      whose article 4 names Hameln and Nienburg, and an extract of the 35th Bulletin;
    - the Emperor's letter to the Grand Duke of Berg of 3 December, which reports the surrender of
      Glogau and Nienburg (pp. 215–216).
  - Höpfner Bd. 2, chapter 19, on the Weser: Hameln, pp. 347–378, and Nienburg, pp. 378–383. For
    Hameln he cites General Savary's report for the prisoners and an enemy officer's statement for
    the French loss of 7 November. He gives Napoleon's orders of 13 and 18 November and the French
    commanders' letters in summary, and says that as good as nothing about the enemy's movements
    in western Germany has come from the French side. For Nienburg he names no source.

  91 records were registered: the *Campagne de Pologne* OCR parent and 45 page images (13 of
  Foucart t. II, 4 of *Campagne de Pologne* and 28 of Höpfner) with their figure transcriptions.
  No figure in a value is taken from the OCR.
- **Drafts.** 36 claims with 512 citations: 35 supported and 1 unknown.
  - Hameln: 18 claims with 353 citations. Phases: 8 unresolved, 5 inherited, 3 post_outcome and
    2 commander_created.
  - Nienburg: 18 claims with 159 citations. Phases of the 17 supported claims: 8 unresolved,
    5 inherited, 2 commander_created and 2 post_outcome.
  - Both postures are coded `A_attacked` and left unresolved. At Hameln side B's small actions
    fell within the blockade; at Nienburg no passage read describes any fighting.
  - Both fortifications are coded `B_fortified` and tagged inherited. Napoleon's orders, as
    Höpfner gives them, required the troops before Hameln to entrench, but no passage read shows
    their works; counting them would give `both_fortified`.
  - Side A's losses: at Hameln a partial post_outcome claim, an enemy officer's 'some 50' for the
    action of 7 November as Höpfner gives it; at Nienburg unknown, not zero.
  - Each boundary note keeps its capitulation to its own fortress. The suspension of arms of
    16 November, never ratified, is context for both.
- **Disputes kept visible.**
  - Hameln's garrison:
    - Höpfner: over 5000 in the garrison and 4000 in Lecoq's corps, the protocol's 9000, and
      9—10,000 and almost 10,000 after the capitulation;
    - Bodart: 10,000;
    - the King of Holland, 9 November: 7,000 camped under the walls;
    - Mortier, 13 November: 10,000 at Hameln and Nienburg together.
  - Hameln's guns: Höpfner's 93, 46, 21 and 15, without the unserviceable ones, make 175 (our
    arithmetic); Bodart prints 129.
  - Hameln's prisoners: about 600 (Höpfner and Bodart), against 6000 in General Savary's report as
    Höpfner gives it.
  - Savary's charge at Hameln: already in the 32nd Bulletin of 16 November; by Napoleon's order of
    18 November and announced on the 19th (Höpfner).
  - The French divisions before Hameln: Gobert and Michaud (Höpfner), Dumonceau and Michaud
    (Mortier). Mortier's brick fort on the Hamel may be Höpfner's inundation redoubt; the passages
    read do not settle it.
  - The surrender of Glogau and Breslau: Savary asserted it on the 20th, and Höpfner calls it a lie.
  - Nienburg's date: drawn up on the 25th and made known after the parole, and the place fallen
    on the 26th (Höpfner); 26 November (Bodart).
  - Nienburg's garrison: 2689 infantry, 168 artillery and 54 hussars, together 2911, in a fortress
    reckoned for 1500 (Höpfner); 3,000 (Bodart); under 1,500 (the Emperor, 22 October).
  - Nienburg's prisoners: the garrison into captivity (Bodart), against Höpfner's releases, with
    only a small remainder taken to France.
  - Nienburg's town: a bombardment would soon turn it to ashes (the council of war); its burning
    would not hinder the defence (Höpfner's description of the works).
- **Gaps.** No targeted follow-up was run.
  - At both places the most consequential gap is side A's strength. Bodart prints 6,000 for
    Savary's force at each. At Hameln it matches Höpfner's 'only 6000' and Lecoq's estimate, and
    none is shown to be a count; at Nienburg no other total is read. A return of the troops before
    Hameln for 18 to 20 November, and of Savary's column at Nienburg, could close it.
  - Deferred:
    - Höpfner pp. 351–352, 354–356, 362, 366, 368 and 374, and the untranscribed parts of
      pp. 376–378 and 383;
    - seen only in the OCR: the Hameln passages of Foucart t. II at pp. 75, 346, 749, 795 and 831,
      and a later letter of the Emperor's to the Grand Duke of Berg that repeats Nienburg's
      surrender (*Campagne de Pologne*, pp. 241–242);
    - not found in the Foucart pages read: General Savary's reports, Napoleon's orders of 13 and
      18 November, any order for the move on Nienburg, and the text of either capitulation.
  - The passages read do not show whether anyone at Hameln or Nienburg knew of the suspension of
    arms.
- **Verification.** The pages and the drafts were checked before release. The check:
  - transcribed every figure from the page images, the small ones on full-resolution crops, and
    found the OCR's year 1306 for 1806 in the date line of the Emperor's letter to Mortier of
    7 November (p. 771);
  - searched the OCR of both Foucart volumes for Hameln and Nienburg, and of *Campagne de
    Pologne* also for Savary, and read each hit in its snippet;
  - reread every cited passage against its transcription and fixed what the reread found, among it:
    - the Hameln council's protocol held that a corps of 9000 men must be dearer to the King than
      so remote a fortress; the draft no longer says the corps was "valued" so;
    - Michaud's letter allowed an officer to be sent to Blücher but then required surrender, the
      garrison becoming prisoners of war;
    - the French, not Savary in person, rejected the 5th article of Lecoq's draft;
    - Mortier's letter has the Prussian posts driven into the place, without naming who drove
      them;
    - Fort George's garrison "had many sick", as Höpfner says;
    - at Nienburg the commandant urged free withdrawal on Savary in vain; the draft no longer says
      that Savary refused it;
    - Nienburg's bridgehead had bonnets and traverses by which cover against the heights "had been
      sought";
    - a date with no figure in its claim's citations was removed from Nienburg's side-B
      information claim;
  - added passages the reread showed were needed: the Prince of Waldeck's news of the 19th,
    Mortier's statement that he could not delay his march on Hamburg, and the 10 pieces of ordnance
    he left with Dumonceau.

  The evidence check passes on all 2,857 sources and 44 drafts (880 claims, 15 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 1.9 million tokens for the two entries and their 91 records, by the session's
  token counter.
  - Hameln took most of it: a 32-page Prussian account, of which 23 pages were read, and 16 pages
    of French documents. Nienburg added six pages of Höpfner and two of Foucart to the documents
    it shares with Hameln.
  - The estimate for the cohort's other 281 engagements stays at about 165 to 190 million tokens.

## 1806 first pass, sub-batch 2d-i: Groß-Glogau (2026-10-18)

The first part of batch 2d of `fourth-coalition 1806`: the investment and capitulation of
Groß-Glogau, the Prussian fortress on the Oder in Silesia.

| Entry | Engagement | Date (Bodart) | Claims |
| --- | --- | --- | --- |
| B377b | Groß-Glogau (investment and capitulation) | 2 December 1806 | 18 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the group's two families. Every cited passage was read from a registered
  page image ([source additions](source-additions.md)):
  - Höpfner, Theil 2, Bd. 4 (1851), a new volume of his family: the Glogau account of
    chapter 15, pp. 15–31, each page transcribed whole. The chapter opens the volume with the
    first measures for the defence of Silesia; that part was not read beyond its heading and
    first page. He gives the Confederation of the Rhine's corps in Silesia unit by unit and the
    garrison by its parts, naming no source for either. He marks the governor's answer of
    13 November as given by French statements, and prints in French footnotes the governor's
    letter of refusal and Berthier's answer to Jérôme's report on the abandoned storm.
  - Foucart's *Campagne de Pologne*, t. I:
    - Davout's letter to the Emperor of 4 November (pp. 41–42);
    - the major general's letters to Prince Jérôme of 5, 16 and 22 November (pp. 56–57, 104–105
      and 145);
    - the Emperor's letter to Jérôme of 10 November (p. 81);
    - Foucart's narrative of 7 November (p. 68);
    - reused from sub-batch 2c-iv: the 33rd Bulletin with the suspension of arms of 16 November,
      whose article 2 names Glogau, the 35th Bulletin (pp. 132–133) and the Emperor's letter of
      3 December (pp. 215–216).
  - Foucart t. II, registered earlier: the 30th and 32nd Bulletins (p. 806; pp. 848–849).

  The French documents were found by an OCR search of *Campagne de Pologne* t. I for Glogau
  (35 lines). 53 records were registered: the Höpfner Bd. 4 OCR parent and 26 page images (17 of
  Höpfner and 9 of *Campagne de Pologne*) with their figure transcriptions. No figure in a value is
  taken from the OCR.
- **Not used: Völderndorff.** The Bavarian official history, *Kriegsgeschichte von Bayern* (1826),
  registered for Steken in 1805, tells the Bavarian divisions' part at Glogau in its fourth book.
  Its pp. 56–58, 61–62 and 64–66 were read on the page images and transcribed, and the first draft
  cited them as a fourth family. The check before release removed them: the brief allows two
  families besides Bodart, and the group's two campaign families were kept, as Heilmann's *Wrede*
  was left out at Steken. The 14 page records were withdrawn before commit, so no Völderndorff
  figure or passage stands in the draft.
- **Draft.** 18 claims with 262 citations, all supported. Phases: 10 unresolved, 3 inherited,
  3 post_outcome and 2 commander_created.
  - The posture is coded `A_attacked` and left unresolved. Side A invested, bombarded and
    summoned the fortress. Side B stopped all sorties that could give occasion for desertion,
    apart from a raid on the Grundmühle and a move into the outworks against side A's pits.
  - The fortification is coded `both_fortified` and left unresolved: side B's permanent fortress,
    and side A's gun cover, trenches and pits. Höpfner also says that side A opened no siege works;
    a coding that counted only the fortress would give `B_fortified`.
  - Side A's losses are a partial post_outcome claim: the Grundmühle post of 1 officer and 23 men
    taken on 18 November, and no loss at battery No. 4 on 16 November. No total is given.
  - Bodart's commander, Deroy, left with his division on 25 November, and Vandamme, with the
    Württemberg division, took the capitulation. The draft assigns the credit to no one commander.
  - The boundary leaves the cavalry's move on Breslau from 14 November, and the siege of Breslau,
    to Bodart's Breslau entry. The suspension of arms of 16 November, never ratified, is context.
- **Disputes kept visible.**
  - The garrison: 3228 men and 124 guns (Höpfner); 3,200 men and 124 guns (Bodart), so Bodart's
    figure is not Höpfner's rounded up; 3,500, of them 1,000 cavalry (Davout's officer,
    4 November); one regiment (the 32nd Bulletin).
  - Side A at the capitulation: 9,000, of them 1,000 French, under Deroy (Bodart); the Württemberg
    division of about 8000 under Vandamme, after Deroy's division had left (Höpfner and the order
    of 22 November). No passage read names a French troop unit before Glogau.
  - Höpfner's own table: the second Bavarian division's rows make 7018, not the printed 5830, the
    Württemberg rows 8652, not 8642, and the corps' arms 21,946, not 22,946, while the printed
    division totals make 22,657 (our arithmetic).
  - The first force before Glogau: Lefebvre's brigade and a light battery (Höpfner); 3 cavalry
    regiments and 6 pieces (Foucart's narrative); 2,000 Bavarian horse (the 30th Bulletin), where
    Höpfner's table gives the three regiments 1097 men (our arithmetic).
  - Deroy's investment: the 10th (Höpfner); the 9th (the 30th Bulletin). The first bombardment:
    on the 8th by 10 howitzers (the 30th Bulletin); a cannonade on the 7th and 8th and the first
    fire from six batteries on the 13th (Höpfner).
  - The siege guns: 6 mortars and 4 howitzers ordered (the Emperor, 10 November); 6 small and
    4 heavy mortars and 4 heavy howitzers disembarked (Höpfner).
  - The governor's answer of 13 November: that he recognised the impossibility of defence, by
    French statements (Höpfner's text); a refusal (the letter in Höpfner's footnote).
  - The siege works: none opened (Höpfner's verdict); batteries, trenches and pits (his
    narrative).
  - The date: 2 December (Bodart); agreed on the 2nd and handed over on the 3rd (Höpfner). The
    prisoners: the garrison captive, its officers on parole (Bodart); the invalids released and
    the rest prisoners (Höpfner). Bodart's 15-day blockade counts back to 17 November, while
    Höpfner has the place invested on 7 November (our arithmetic).
- **Gaps.** No targeted follow-up was run.
  - The most consequential gap is side A's strength and composition at the capitulation. A return
    of the Württemberg division or Vandamme's report could close it.
  - Deferred:
    - Höpfner's Plan Nr. XVII of Glogau, and the part of his chapter 15 before p. 15;
    - *Campagne de Pologne* p. 146, the rest of the order of 22 November, kept for Breslau;
    - not found in the pages read: the capitulation's text, the royal order of 2 November,
      Berthier's letter on the storm (seen only in Höpfner's footnote) and Jérôme's and
      Lefebvre's reports;
    - the contemporary account of the siege of Breslau in the Lower Silesian Digital Library,
      kept for Breslau.
  - The passages read do not show whether the governor or Jérôme knew of the suspension of arms.
- **Verification.** The pages and the draft were checked before release. The check:
  - transcribed Höpfner's pages whole and the Foucart passages from the page images, every figure
    on full-resolution crops, and corrected the transcription notes against the images before
    registration, among them the word divided as 'Dek-' and 'kungen' across pp. 23–24, the print's
    spelling 'Desnöettes' on Foucart's p. 68, and the running head of p. 81;
  - reread every cited passage against its transcription and fixed what the reread found, among it:
    - side A's third summons of 13 November followed its withdrawal of the guns behind infantry
      pickets after the fire; the draft now cites that sentence;
    - Lefebvre's two squadrons crossed at Neusalz so that the fortress could be invested on both
      banks, not to invest the right bank alone;
    - on 30 November the wet roads held back the small mortars and the howitzers, brought up on
      sledges, until 8 in the evening; the draft no longer says that all the guns had to come on
      sledges;
    - the capitulation was agreed after Vandamme's staff officer brought proposals; the draft no
      longer says it was agreed with Vandamme in person;
    - Höpfner's printed division totals, 14,015 and 8642, make 22,657 (our arithmetic), another
      discrepancy now in the strength claim;
  - cited transcribed passages that the first draft had left out: the corps' arrival at Krossen,
    the spoiled muskets and cartridges in Tschepe's battalion, and the Lissa detachment ordered on
    16 November;
  - corrected the new parent record's inspection note: chapter 15 begins the volume's text, not
    p. 15, and turns from Glogau to Breslau on p. 31;
  - removed the fourth family, as above.

  The evidence check passes on all 2,910 sources and 45 drafts (898 claims, 15 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 2.3 million tokens by the session's token counter, including the Völderndorff
  pages read and withdrawn. The estimate for the cohort's other 280 engagements stays at about 165
  to 190 million tokens.

## 1806 first pass, sub-batch 2d-ii: Breslau (2026-10-18)

The second part of batch 2d of `fourth-coalition 1806`: the siege and capitulation of Breslau,
the capital of Prussian Silesia. Batch 2d is complete.

| Entry | Engagement | Date (Bodart) | Claims |
| --- | --- | --- | --- |
| B378b | Breslau (siege and capture) | 6 December 1806 to 6 January 1807 | 18 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the group's two families. Every cited passage was read from a registered
  page image ([source additions](source-additions.md)):
  - Höpfner, Bd. 4, chapter 16, each page transcribed whole: the King's order of 22 November to
    the commandants (p. 36); the defence's preparations, the second investment and the siege to
    the failed storm of 23 December (pp. 47–65); the summons, the armistice and its end on
    25–26 December (pp. 79–81); the governor's conduct on 30 December, while the relief was beaten
    nearby (pp. 86–87); and the end of the siege, the capitulation, the governor's reasons and
    Höpfner's judgement (pp. 109–112, 114, 116 and 118). His formation table of the Silesian corps
    (pp. 15–17, registered for Groß-Glogau) is reused. He cites General Lindener's journal,
    Colonel Blein's report to Napoleon, a statement of the French artillery officers, Du Casse and
    the *Geschichte der Belagerung von Breslau*, and names no source for the garrison's returns,
    the councils or the negotiations.
  - Foucart's *Campagne de Pologne*, t. II (1882), newly registered: the Emperor's letters to
    Prince Jérôme of 3 December (pp. 93–94) and to the major general of 17 December (p. 97) and
    7 January (p. 113); the major general's letter to Jérôme of 3 December (p. 94) and Jérôme's
    letter to Vandamme of 8 December (p. 96), both as Foucart summarises and excerpts them; and
    Foucart's narrative of the investment, the covering detachments and the capitulation
    (pp. 93, 95–97, 108 and 112). By its own footnote it leaves the operations against the place
    aside.

  The pages were found by OCR scans of Höpfner's chapter 16 and of t. II for Breslau. 81 records
  were registered: the t. II OCR parent and 40 page images (32 of Höpfner and 8 of t. II) with their
  figure transcriptions. Every registered page is cited. No figure in a value is taken from the
  OCR.
- **Not used.** Völderndorff's Bavarian history and the contemporary account of the siege in the
  Lower Silesian Digital Library, both noted for this entry, were not read: the brief allows two
  families besides Bodart. *Campagne de Pologne* t. I pp. 146 and 242 were read in the OCR and not
  used.
- **Draft.** 18 claims with 426 citations, all supported. Phases: 10 unresolved, 3 inherited,
  3 post_outcome and 2 commander_created.
  - The posture is coded `A_attacked` and left unresolved. Side A invested, bombarded, summoned
    and tried to storm the fortress. Side B burnt the suburbs that covered side A, made the
    expedition of 7 December and the sortie of 16 December, repulsed the storm and did not sortie
    on 30 December.
  - The fortification is coded `both_fortified` and left unresolved: side B's permanent fortress
    and side A's parallels, approaches and batteries. A coding that counted only the fortress would
    give `B_fortified`.
  - Side A's losses are a partial post_outcome claim: Captain Debruir captured, 10 prisoners taken
    by the sortie, losses without figures in the night to 23 December and in the storm, where two
    raft carriers were shot and a French officer and some privates captured. No total is given.
  - The command is left open from 20 December. The Emperor's order of 17 December left the
    command of the siege to Vandamme; by Höpfner, Jérôme kept the corps command through
    Hédouville, and Vandamme acted without Hédouville's knowledge. The draft assigns the credit to
    no one commander.
  - The boundary leaves the Prussian relief attempts under the Prince of Anhalt-Pless, among them
    Strehlen and the advance of 30 December, and the French operations against them outside the
    entry. Bodart has no entry for them.
- **Disputes kept visible.**
  - The garrison: 6,000 men with 272 guns (Bodart); 135 officers and 5841 men on 1 January and
    6000 at the second investment, of whom Höpfner counts 5000 as real defenders against the
    10,320 of the arming plan of 1805, with 208 guns on the walls and 46 in reserve or unusable;
    a fifth of the garrison necessary (the Emperor, from intercepted letters). Bodart's 6,000 and
    135 officers are Höpfner's figures, but his 272 guns match none: 208 and 46 make 254 (our
    arithmetic).
  - The garrison at the end: 116 officers and 5270 men marched out, 240 guns handed over
    (Höpfner); 5,500 men filed past (Foucart); 135 officers on parole (Bodart). The marchers are
    19 officers and 571 men fewer than the return of 1 January (our arithmetic).
  - Side A: 27,000 with 52 guns (Bodart); 22,000 with Deroy's division of 10,000 (the adjutant's
    assurance of 18 December); the 2nd division 4,700 (Jérôme, 8 December); more than 30,000 with
    two units arriving (the Emperor, 7 January). The armaments Höpfner names make 25 pieces on
    10 December, 32 on 15 December and 16 for Vandamme's new batteries (our arithmetic), with no
    total.
  - The dates: Vandamme at Lissa on the 6th and the right bank invested on the 8th (Höpfner);
    Montbrun investing the left bank on the 7th and Vandamme arriving on the 8th (Foucart);
    Deroy's division about the 18th (Höpfner) or the 20th (Foucart); the capitulation signed on
    3 January at 9 in the evening (Foucart) or on 5 January after 6 (Höpfner); Bodart's end date,
    6 January, the evening the gates were handed over in Höpfner; the march-out on the 7th
    (Höpfner) or the garrison filing past Jérôme on the 8th (Foucart).
  - The talks of 25–26 December: an armistice refused, granted and ended by the governor because
    of the burghers' mood and side A's works (Höpfner); talks for surrender broken off on news of
    the Prince of Pless's reassembly (Foucart).
  - The storm: two accounts in Höpfner, side A seen at 6 crossing by cask bridges at the ravelin R.
    and the first raft in the ditch at 5 near the Ohlau gate.
  - The garrison's dead: 13 by Lindener's journal, beside the sortie's 1 officer and 10 men.
- **Gaps.** No targeted follow-up was run.
  - The most consequential gap is side A's strength and guns before Breslau. A return of the
    Silesian corps for late December or early January, or the French artillery's account of the
    siege, could close it.
  - Deferred:
    - Höpfner's Plan XVIII of Breslau, not inspected;
    - Höpfner's pp. 32–35 and 37–46 (the first move against Breslau and the governor-general of
      Silesia) and his account of the relief attempts (pp. 66–78, 82–85 and 88–108), not read
      beyond the OCR;
    - pp. 108, 113, 115 and 117, read in the OCR only, among them the day the frost set in, the
      governor's reasons 3–5, the heading and first items of the list of faults, and the break-out
      disposition Höpfner proposes;
    - not seen: the capitulation's text, the summonses, the intercepted letters, Lindener's
      journal, Blein's report, Du Casse and the *Geschichte der Belagerung von Breslau*.
- **Verification.** The pages and the draft were checked before release. The check:
  - transcribed Höpfner's and Foucart's pages whole from the images, every figure on
    full-resolution crops, and settled OCR misreads on the images, among them 'le 8' on t. II
    pp. 95 and 112, '12—15′' on Höpfner's p. 64 and '1806.' on t. II p. 97; it corrected the
    transcription notes before registration, among them the paragraph breaks on pp. 58 and 62 and
    a repeated phrase in p. 49's note;
  - reread every cited passage against its transcription and fixed what the reread found, among it:
    - Höpfner's 5000 real defenders are his estimate on stated assumptions, not a count;
    - the Emperor's order of 17 December went through the major general, and Jérôme was to send
      Deroy's division on Lowicz;
    - Vandamme had ordered his four new batteries before the bombardment of 25 December; the draft
      no longer says he built them, or that Duveyrier refused the armistice of 8 days on 3 January;
    - side A's firing only at the town belongs to the 20th, and the 'feint' at Neudorf was the
      gathering of the crossing material there;
    - Lieutenant Zimmermann had silenced the right-bank fire before the 11th;
    - the storm's two times are two accounts, not one timing dispute;
  - fixed the attribution of Höpfner's judgements: items 3–6 of the list of faults are given as
    the list's, since its heading on p. 115 was read only in the OCR, and his break-out reckoning
    now carries his own statement that it is a general point and not a charge;
  - cited transcribed passages that the first draft had left out, among them:
    - the governor's reply of 26 December to the burghers' petition;
    - the reports of the engineer of the place and of Lieutenant Schorlemmer on 30 December;
    - Vandamme at Lissa on 6 December and Blein's rafts;
    - the complaints of indiscipline behind Jérôme's arrangement;
    - the burghers' mood after 30 December and the artillery's conduct, with Blein's praise;
  - checked that no number in a value lacks a cited passage, which removed the storm's date from
    the strength claim and added the passages dating the summonses of 10 and 15 December to the
    defenders' command claim.

  The evidence check passes on all 2,991 sources and 46 drafts (916 claims, 15 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 1.9 million tokens by the session's token counter. The estimate for the
  cohort's other 279 engagements stays at about 165 to 190 million tokens.

## 1806 first pass, sub-batch 2e-i: Czarnowo (2026-10-18)

The first part of batch 2e of `fourth-coalition 1806`: the night combat at Czarnowo, where the
3rd corps crossed the Wkra at its mouth under Napoleon's direction and drove General Ostermann's
Russian force back on Nasielsk.

| Entry | Engagement | Date (Bodart) | Claims |
| --- | --- | --- | --- |
| B377c | Czarnowo (combat) | 23 December 1806 | 20 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the group's two families. Every cited passage was read from a registered
  page image ([source additions](source-additions.md)):
  - Höpfner, Bd. 3 (1851), newly registered, each page transcribed whole: Bennigsen's army by the
    report of 23 October, with the 2nd Division's composition and totals (pp. 23–24); and the
    Russian dispositions from 18 December, Kaminskoi's arrival, Napoleon's aims, Davout's
    preparations at the Wkra's mouth, Ostermann's position, the disposition Napoleon dictated, the
    night action, the losses and Höpfner's judgement (pp. 82–95). He gives the Russian losses as
    the Russians give them and the French losses as the French admit them, translates the
    disposition, and names no source for the position at Czarnowo or his estimate of 5000.
  - Foucart's *Campagne de Pologne*, t. I: the major general's letter to Davout of 22 December,
    half past eleven in the morning, Davout's letter without a dateline and the editor's narrative
    of the night of 22 December (pp. 372–376); the extract of the 3rd corps's journal of marches
    and operations on the night combat, with the order the Emperor dictated to Colonel Hervo and
    the table of losses of two divisions (pp. 390–401); and the major general's letter to Lannes of
    25 December (pp. 439–440).
  - Foucart's t. II: the editor's summary return of the troops in the December operations, on the
    unnumbered page of leaf n486, found by the one targeted follow-up.

  The pages were found by searching the three volumes' OCR. 73 records were registered: Höpfner
  Bd. 3's OCR parent and 36 page images (16 of Höpfner, 19 of t. I and 1 of t. II) with their
  figure transcriptions. Every registered page is cited. No figure in a value is taken from the
  OCR.
- **Not used.** Höpfner's second edition of Bd. 3 (1855) was compared in the OCR and is not
  registered. His p. 26, with the army's totals by the report of 23 October and his comment on
  them, was transcribed from the image and is kept for the Pultusk entry, unregistered.
  *Campagne de Pologne* t. I pp. 371, 388–389 and 438 were read on the images for the headings and
  datelines of letters that run onto the registered pages, and are not registered.
- **Draft.** 20 claims with 353 citations, all supported. Phases: 10 unresolved,
  4 commander_created, 4 post_outcome and 2 inherited.
  - The posture is coded `A_attacked` and tagged commander_created: Napoleon reconnoitred the Wkra
    and dictated the attack on the field. Side B's four attacks on Petit's detachment in the
    captured works and the last Russian attacks before the retreat, the journal's renewed charge
    and Höpfner's attack by Ostermann, were counterattacks. The attack Kaminskoi ordered for the
    24th was forestalled.
  - The fortification is coded `B_fortified` and left unresolved. Side B fought from batteries,
    breastworks, entrenchments, redoubts and abatis. By Höpfner the pioneers completed the
    position's works on the 21st, but the battery at the burnt bridge of Pomiechowo was already
    there, and no passage says who made the abatis. Side A's entrenched camp and bridgehead held
    only the reserve. A coding that counted Petit's defence of the captured works, or the
    bridgehead, would give `both_fortified`.
  - Both commands are commander_created. Side A's runs from the major general's conditional
    instruction of 22 December and Davout's preparations to Napoleon's dictated disposition and
    Davout's and Morand's orders in the action. Side B's is Ostermann's position and conduct,
    within Bennigsen's dispositions and Kaminskoi's orders.
  - The boundary leaves Nasielsk on the 24th, Augereau's fight at Kolozomb, the reserve cavalry on
    the upper Wkra, and Pultusk and Golymin outside the entry.
- **Disputes kept visible.**
  - Side B's strength: 5,500 (Bodart); about 5000 for the position (Höpfner's estimate); 15,000
    with twenty pieces (the 3rd corps's journal); a division of about 15,000 on the Wkra (the major
    general, 25 December). The report of 23 October gives the whole 2nd Division 16,244 combatants
    before the campaign (our arithmetic).
  - Side B's guns at Czarnowo: 32 by Höpfner's list (our arithmetic); twenty in the journal.
  - Side A's strength: Bodart's 18,000 matches no passage read; the summary return gives the
    3rd corps 21,500 infantry and 750 cavalry in the middle of December.
  - Side A's losses: 850 with 16 officers (Bodart); 100 dead and 750 wounded with 58 officers, as
    the French admit (Höpfner, who assumes more); the journal's table for two divisions makes 807
    with 67 officers (our arithmetic).
  - Side B's losses: 1,400 with 3 generals and 38 officers, 500 prisoners and 5 cannon (Bodart);
    the Russians' own figures make 1,392 with 3 generals and 38 officers (Höpfner; our arithmetic),
    and about 500 wounded were the only prisoners (Höpfner), against a few hundred prisoners,
    500 wounded and 5 pieces (the journal).
  - The timing: the troops began to cross the bridge about 3 in the afternoon (Foucart's note); the
    signal after 4 and Morand's order to cross at 7 (Höpfner); the French fire opened at once by
    French reports and after an hour by Russian ones (Höpfner).
  - The date (23 December, Bodart; the night to 24 December, Höpfner), the river (the Bug, Bodart;
    the Narew, the journal and Höpfner), and the Wkra's bank in the letter of 25 December (the
    right bank, as printed, against the left bank in the journal and Davout's letter).
- **Gaps.** One targeted follow-up was run, for side A's strength. It found the summary return,
  which gives the 3rd corps but not the troops engaged.
  - The most consequential gap is still side A's engaged strength. A return of the 3rd corps for
    23 December, or Davout's report of the action, could close it. Side B's strength at the
    position rests on Höpfner's estimate, without a Russian return.
  - Deferred:
    - Höpfner's plan of the action at Czarnowo and his overview sheet, not inspected;
    - Höpfner's pp. 22, 81 and 96, seen only in the OCR, and p. 25, not read;
    - *Campagne de Pologne* t. I pp. 377–387 and 402–437, not read;
    - not seen: the 45th Bulletin, Davout's report, the Russian reports Höpfner draws on and the
      documents behind the summary return.
- **Verification.** The pages and the draft were checked before release. The check:
  - transcribed the pages whole from the images, the figures on full-resolution crops, and settled
    OCR misreads on the images, among them '25' toises on t. I p. 393 (OCR '26'), 'Zatowa' on
    p. 375 (OCR 'Zalowa') and the print's '(?)' after 'Kanals' on Höpfner's p. 88 (OCR '(2)');
  - reread every cited passage against its transcription and fixed what the reread found, among it:
    - Davout reinforced Petit three times; the great part of the 21st that then moved on Czarnowo
      is not said to have been sent to him;
    - the regiment whose cartridges were spent is the 17th by the sentence before, now cited;
    - the battery of 2 twelve-pounders faced the village of Pomiechowo, not Czarnowo;
    - the major general's letter of 25 December places the field marshal commanding the Russian
      army at Nasielsk without naming him;
    - Davout's account of the enemy at Ciexin is what he had told Morand;
    - Ostermann recognised the fire for what it meant; no passage says the French fires deceived
      him;
    - the attack on the Russian left and right is the journal's account of the plan, not the text
      of the dictated order;
    - Höpfner's version of the disposition gives the 17th's intervals as 60 paces, now cited;
  - checked that no number in a value lacks a cited passage, which removed a date from side A's
    command claim and a division number from the posture claim;
  - wrote out in each claim the renderings of citations grouped across claims.

  The evidence check passes on all 3,064 sources and 47 drafts (936 claims, 15 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 3.7 million tokens by the session's token counter, above any earlier batch's
  rate per entry: it registered a new volume and 36 pages. Recomputed for the cohort's other
  278 engagements, the estimate at the two finished groups' rates is about 160 to 185 million
  tokens. At the 1806 group's rate so far, about 1.2 million an entry, they would need about
  330 million.

## 1806 first pass, sub-batch 2e-ii: Pultusk (2026-10-18)

The second part of batch 2e of `fourth-coalition 1806`: the battle at Pultusk, where Lannes's 5th
corps, joined on its left during the afternoon by the 3rd division of Davout's corps, attacked
Bennigsen's Russian army in front of the Narew bridge.

| Entry | Engagement | Date (Bodart) | Claims |
| --- | --- | --- | --- |
| B377d | Pultusk (battle) | 26 December 1806 | 24 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the group's two families. Every cited passage was read from a registered
  page image ([source additions](source-additions.md)):
  - Höpfner, Bd. 3 (1851), each page transcribed whole (pp. 107–119): the march on the 25th, the
    Russian want of supply and ammunition, Bennigsen's decision to stand against Kaminskoi's order
    and Buxhöwden's return to Makow, the Russian force and order of battle, the ground, Lannes's
    reconnaissance and decision, the fighting on both wings, d'Aultanne's arrival, the night, the
    losses as each side gives them, and his judgement that the Russians won. He names no source
    for Bennigsen's motives, dispositions or strength.
  - Foucart's *Campagne de Pologne*, t. I: the end of a headquarters letter and the editor's
    narrative of the morning of the 26th (p. 462); Lannes's report to the Emperor of 27 December,
    with a footnote quoting the 5th dragoon division's journal (pp. 462–466); the editor's note that
    Lannes's report omits the 3rd division; the extract of the 3rd corps's journal of operations
    on that division's day (pp. 466–471); a loss line for the division; the editor's account of
    Davout's two orders, with Daultanne's pencil note (pp. 468–469); Daultanne's report to Davout
    (pp. 471–472); the journal's quoted entry for the morning of the 27th, the editor's comparison
    with Golymin and Davout's letter to the major general of 26 December (p. 473); and, as the one
    targeted follow-up, Lannes's letter of 28 December and General Corbineau's to the Emperor of
    the same day (pp. 514–517). The major general's letter to Lannes of 25 December (pp. 439–440)
    and the t. II summary return were reused from sub-batch 2e-i.

  The pages were found by searching the volumes' OCR. 58 records were registered: 29 page images
  (13 of Höpfner and 16 of t. I) with their figure transcriptions. Every registered page is cited.
  No figure in a value is taken from the OCR.
- **Not used.** Höpfner's p. 26, transcribed in sub-batch 2e-i, is not registered: p. 109 gives the
  Russian force at Pultusk. *Campagne de Pologne* t. I p. 461 was read on the image for the heading
  and dateline of the letter that ends on p. 462 (the major general to the grand-duc de Berg,
  Lopaczyn, 26 December, 9 in the morning). It is not registered, so the values call that letter
  a headquarters letter and name neither its writer nor its addressee.
- **Draft.** 24 claims with 428 citations: 22 supported and 2 disputed. Phases: 11 unresolved,
  6 post_outcome, 4 commander_created and 3 inherited.
  - The posture is coded `A_attacked` and tagged commander_created. Lannes decided the attack on the
    field, under Napoleon's order to take the Narew bridge. Side B's charges and counterattacks
    were made inside its own position: Koschin's, Barclay's, Baggowut's recrossing of the ravine
    and Somow's bayonet attack. Höpfner says the Russians nowhere made a counterstroke.
  - The fortification is coded `none_named` and left unresolved. The passages name no works.
    Lannes's 'artillerie formidable … à la tête du pont' places guns at the bridge without naming a
    work. The bridgehead in the order of 25 December was to be built after the crossing, and the
    one Corbineau names on the 28th was held after the battle.
  - The 3rd division joined on its own general's decision: Höpfner says without an order, and the
    journal says there was no time to concert with Lannes. It is not attributed to Lannes, and that
    claim is unresolved. Bennigsen's decision to stand against his superior's order is
    commander_created.
  - The boundary leaves Golymin (a separate entry), Czarnowo and Nasielsk before it, and the
    pursuit after the 27th outside the entry. The 14 pieces a Russian column abandoned near Moszyn
    on the 3rd division's march are reported with their place and time.
- **Disputes kept visible.**
  - The result. Bodart has a French victory, and the sources agree that the Russians left Pultusk in
    the night and morning after. But Höpfner holds the Russian victory hardly to be doubted, with
    Lannes repulsed at all points and back in his starting position. Daultanne reported the
    position taken but not held, and the 3rd corps's journal found the 5th corps back where it had
    started. Höpfner's account is kept as a disputed claim.
  - The Russian command. Bodart, Höpfner and Corbineau's hearsay give Bennigsen. Lannes reported
    the Russian general in chief commanding in person, with Bennigsen beside him. This is kept as a
    disputed claim.
  - Side B's strength:
    - 44,000 (Bodart);
    - 40,600 (Höpfner);
    - 40,000 to 50,000 infantry and 5,000 or 6,000 cavalry (Lannes);
    - 30,000 to 35,000 infantry and 4,500 to 5,000 cavalry (Corbineau, a general estimate).
  - Side B's squadrons and guns. Bodart gives 75 squadrons and 200 guns. Höpfner gives 55 squadrons
    and 7 foot and 2½ horse batteries; he could not determine the guns in action and rejects Prince
    Eugen's 150. Lannes reported about 50 pieces in battery.
  - Side A's strength. Bodart gives 24 battalions and 26,000. Höpfner gives 24 battalions and some
    20,000 for Lannes's corps, and about 30,000 once Gudin's 9 battalions arrived.
  - Side A's losses:
    - 3,300 killed and wounded and 700 prisoners (Bodart);
    - about 1,000, then more (Lannes);
    - 700 wounded and 400 killed (Corbineau);
    - 6—700 dead and 1500 wounded as the French give them, against the Russians' 7000 or, by the
      official reports, 10,000 (Höpfner);
    - 87 killed and 535 wounded for the 3rd division by its own line (our arithmetic).
  - Side B's losses and guns:
    - 3,500 and 12 cannon (Bodart);
    - 3500 by the Russian reports, against over 2000 dead, 1500 wounded and 12 guns by the French,
      and no guns lost in the battle itself (Höpfner);
    - over 3,000 left on the field and about 600 prisoners (Lannes);
    - 2,000 wounded and stragglers in the town (Corbineau);
    - 14 pieces abandoned near Moszyn and 23 pieces that Davout's order made Daultanne give up.
  - The Russian wings: on the town and the Mosino wood (Höpfner), or on two bridges (Lannes).
  - The dragoon journal's 'Le 22', as printed, for the day of the battle.
- **Gaps.** The most consequential gap is still side A's engaged strength. Bodart's 24 battalions
  and 26,000 match Lannes's corps without the 3rd division. No passage read gives that division's
  strength on the 26th beyond its 9 battalions, 170 horses and 2 guns. The one targeted
  follow-up, the letters of 28 December, added Lannes's revised losses and Corbineau's figures and
  hearsay, but no return. A 3rd corps return for late December, or the fold-out situations in t. II,
  could close the gap.
  - Deferred:
    - Höpfner's plan of the battle, not inspected;
    - his pp. 102–106 and 120–122, seen only in the OCR;
    - *Campagne de Pologne* t. I pp. 474–513, not read, left for Golymin;
    - the state of the Russian troops Lannes sent on the 28th and his position return, which the
      pages do not print;
    - not seen: the journals beyond the extracts, Daultanne's earlier report, Bennigsen's report,
      the Russian official reports and Prince Eugen's diary.
- **Verification.** The pages and the draft were checked before release. The check:
  - transcribed the pages whole from the images, the figures on full-resolution crops, and settled
    OCR misreads on the images, among them 'Garnowo' on p. 473 (OCR 'Gamowo') and the colon of
    'Tués :' on p. 471;
  - reread every cited passage against its transcription and the claims against the passages. It
    widened quotes so that each statement's subject is cited: Daultanne's opening sentence, with the
    division's efforts to second Lannes; Höpfner's sentences on the Russian cavalry in the gap,
    the broken battalions and the night fight he could not clear up; the village of Moszyn in the
    sentence on the 8-pounder; the first echelon's advance before the 14 pieces were abandoned; the
    hussar orderly's letter that turned Buxhöwden back; and the French guns on the height before
    their renewed attack;
  - cited the sentence that names the subject where Höpfner uses a pronoun or a title: Bennigsen
    before the right wing was taken back, Lannes for the reconnaissance and the order to take the
    bridge, and Baggowut as 'the Russian general' who retook his guns;
  - corrected three readings: Lannes's 'culbuté' refers to the column sent against his right, not
    to the Russian left; the ravine of Bialowizna is where the Russian line would have been thrown,
    not a feature placed behind it; and Buxhöwden's late letter to Bennigsen advised an immediate
    retreat, and did not announce his return to Makow;
  - checked that no number in a value lacks a cited passage, which removed page numbers from two
    values; kept Höpfner's '2¾ Meilen' unconverted; and wrote out in each claim the renderings of
    citations grouped across claims.

  The evidence check passes on all 3,122 sources and 48 drafts (960 claims, 15 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 1.2 million tokens by the session's token counter. The group has used about
  26 million tokens for 22 entries, about 1.2 million an entry.

## 1806 first pass, sub-batch 2e-iii: Golymin (2026-10-18)

The third and last part of batch 2e of `fourth-coalition 1806`: the engagement at Golymin. There
Augereau's 7th corps, the 1st and, from nightfall, 2nd divisions of Davout's 3rd corps and the
grand-duc de Berg's reserve cavalry attacked Prince Gallizin's Russian detachment. Gallizin had
halted before Golymin on his retreat, where troops of Dochtorow's 7th Division waited to take him
in, and Pahlen and Tschaplitz joined him in the afternoon. With it all 23 entries of the group are
drafted.

| Entry | Engagement | Date (Bodart) | Claims |
| --- | --- | --- | --- |
| B378a | Golymin (engagement) | 26 December 1806 | 23 |

The main session researched, drafted and verified the entry without subagents. The work is
primary-verified; no separate review was made.

- **Sources.** Bodart and the group's two families. Every cited passage was read from a registered
  page image ([source additions](source-additions.md)):
  - Höpfner, Bd. 3 (1851), each page transcribed whole (pp. 101–102 and 122–126):
    - Gallizin's retreat on the 25th, Pahlen's retreat by Sonsk and Kaminskoi's orders to
      Buxhöwden's divisions;
    - then the Golymin section. His footnote names his sources (Gallizin's report in Plotho's
      Tagebuch, Danielewski, and the French reports in Mathieu Dumas) and calls his account only
      an attempt, because they differ so completely.
    - It continues with Gallizin's halt and dispositions, the French attacks, the fight for the
      woods, Pahlen's and Tschaplitz's arrival, the night retreat on Makow, and the losses by
      Gallizin's report.
  - Foucart's *Campagne de Pologne*, t. I:
    - the orders of the 26th through the major general (pp. 458–461, with p. 461 now registered);
    - Davout's letter of 26 December, with Captain Scitivaux's billet in a footnote (pp. 473–476);
    - the extract of the 3rd corps's journal of operations and two small-type lines after it
      (pp. 476–478);
    - Rapp's letter and the grand-duc de Berg's report, both of 27 December (pp. 478–483);
    - General Curély's recollections and the editor's commentary (pp. 484–487);
    - the editor's account of the 7th corps (pp. 487–490). By his introduction it follows General
      Desjardins's report and the 'Journal de marche du 3e corps d'armée', as printed.
    - the report on General Durosnel's brigade (pp. 490–491);
    - General Corbineau's letter of 10 in the evening and note of three quarters past 10
      (pp. 491–493);
    - as the one targeted follow-up, the grand-duc de Berg's letter of 28 December (p. 518).

    Pp. 462 and 473, Corbineau's letter of 28 December (pp. 515 and 517) and the t. II summary
    return were reused from sub-batches 2e-i and 2e-ii.

  The pages were found by searching the volumes' OCR. 64 records were registered: 32 page images
  (7 of Höpfner and 25 of t. I) with their figure transcriptions. Every registered page is cited.
  No figure in a value is taken from the OCR.
- **Not used:**
  - Höpfner's plan of the area of Golymin, not inspected;
  - his p. 100, seen only in the OCR, and pp. 103 and 127, not read. The sentences that run onto
    those pages are cited only in their parts on the registered pages.
  - *Campagne de Pologne* t. I pp. 494 and 519, not read;
  - General Lasalle's letter of 28 December, printed whole on p. 518, not used.
- **Draft.** 23 claims with 636 citations: 20 supported and 3 disputed. Phases: 12 unresolved,
  5 post_outcome, 4 commander_created and 2 inherited.
  - The posture is coded `A_attacked` and tagged commander_created. Side A's corps attacked a
    detachment that had halted before Golymin because its troops were too exhausted to march on.
    Where the passages name who ordered an attack, it was a marshal or general on the field. Side
    B's cavalry charges and its two battalions' attack in the woods were made in the fight for its
    own position.
  - The fortification is coded `none_named` and left unresolved. The passages name no works.
    Woods, bushes, a burnt village, a battery and an impracticable marsh are not works under the
    brief.
  - Side A's command is a disputed claim. Bodart names Davoust. The editor writes that the corps
    fought without any general direction during the whole of the engagement. A small-type line
    after the 3rd corps's journal says Davout received no order from the grand-duc de Berg during
    the whole affair, and the journal says darkness made any concert impossible.

    No passage read shows Davout commanding Augereau's corps or the cavalry. Each decision is
    attributed to the commander the passages name.
  - The boundary runs from Gallizin's arrival at 8 in the morning to the retreat on Makow in the
    night. Outside it are Pultusk (a separate entry), Czarnowo, Nasielsk and Sonsk before it, and
    the pursuit from the morning of the 27th. The guns and vehicles the Russians abandoned on the
    French march, and those taken on the road to Gotskowo, are reported with their place and time.
- **Disputes kept visible:**
  - The result. Bodart has a French victory, and the grand-duc de Berg reported the field yielded.
    Höpfner has no decision on either wing until dark. His account is kept as a disputed claim.
  - Whether Buxhœvden's corps fought at Golymin. It is kept as a disputed claim:
    - the grand-duc de Berg's letter of the 28th says the whole corps that had fought at Golymin
      had passed;
    - Corbineau's letter of the same day says that corps fought neither at Pultusk nor at Golymin;
    - Höpfner has troops of its 7th Division.
  - Dochtorow's force: two regiments by Danielewski, whom Höpfner follows, or the whole division by
    Gallizin's report.
  - Side B's strength: 22,000 (Bodart), against 50,000 by the general opinion the grand-duc de Berg
    reports. Höpfner gives no total.
  - Side A's losses:
    - about 1,000 with 4 generals and 53 officers (Bodart);
    - 644 for three divisions without the cavalry, from their loss lines (our arithmetic);
    - equal to the Russians' by the French estimate, and probably considerably more (Höpfner).
  - Side B's losses: 600 killed and wounded with 19 officers and 200 prisoners (Bodart), against
    3 officers and 80 men dead, 16 officers and 473 men wounded and 203 missing (Gallizin's report
    in Höpfner).
  - The guns, not added because the counts may overlap:
    - 13 pieces (Davout);
    - 26 cannon (the 3rd corps's journal);
    - 10 pieces and one more with a caisson (the editor's account of the 7th corps);
    - 4 pieces on the Gotskowo road (the report on Durosnel's brigade).
  - The times:
    - the attack ordered about 2 in the afternoon (Curély);
    - Augereau's 2nd brigade halted about 2 (the editor's note);
    - Morand's attack about half past 3, and Augereau's corps at grips an hour after nightfall (the
      3rd corps's journal).
  - Who repulsed the Russians at Sonsk on the 25th: the grand-duc de Berg (the editor), or
    Durosnel's and Wathier's light cavalry brigades (Höpfner).
  - Curély's Russian army from Pultusk, which the editor corrects to a column from Bielice.
  - The general killed: Fénérols (Bodart), Fénérolz (the grand-duc de Berg).
- **Gaps.** The most consequential gap is both sides' engaged strength.
  - Bodart gives 27,000 French and 22,000 Russians without battalions, squadrons or guns.
  - Höpfner gives no total and names the Russian regiments only in part.
  - The French documents give impressions, and the t. II summary return gives whole corps in the
    middle of December.

  The one targeted follow-up, the grand-duc de Berg's letter of 28 December, added his statement
  that the whole of Buxhœvden's corps had fought at Golymin. Corbineau's letter of the same day
  denies it, and in Höpfner only troops of the 7th Division were there (our reading). Gallizin's
  report in Plotho's Tagebuch, Danielewski's figures or a 7th corps return for late December could
  narrow the gap.
  - Not seen: the journals beyond the extracts, Desjardins's report, Gallizin's report, Danielewski
    and Mathieu Dumas.
  - Bodart's officer-loss table for the engagement is not in the frame transcription.
- **Verification.** The pages and the draft were checked before release. The check:
  - transcribed the pages whole from the images, the figures on full-resolution crops, and settled
    OCR misreads on the images:
    - Höpfner's '1½', '7½' and '2¼' (OCR '13', '74' and '21') and 'Kalęczyn' with its ogonek;
    - Foucart's 'SCITIVAUX' (OCR 'SOITIVAUX'), 'blessure' (OCR 'Llessure') and several '1re'.

    It kept printed forms: 'Lefrauc' beside 'Lefranc', 'Gostkowo' beside 'Gotskowo', and 'ordes'.
  - reread every cited passage against its transcription and the claims against the passages. It
    corrected:
    - Milhaud's and Klein's charges, which the grand-duc de Berg reports as charges, not as
      overthrowing the enemy;
    - Curély's 'coup de canon' and the order of the cry 'Halte!' and the brigade's break;
    - Corbineau's cannon that 'fired three shots';
    - several attributions: the editor's commentary on p. 487 against his account of the 7th
      corps; the two small-type lines after the journal; and the report on Durosnel's brigade,
      printed without a heading and signed by him;
  - labelled arithmetic and comparisons as ours, among them the return's 14,450 for the 7th corps,
    and Bodart's Russian 600, which fits Gallizin's 572 killed and wounded rounded up;
  - cited the sentence that names the subject where a pronoun or title stands:
    - Höpfner's 'der Fürst' and 'Er' for Gallizin;
    - Sarrut's brigade for the 'elle' that the Russian cavalry met;
    - the 7th corps account's 'maréchal' (Augereau) and the journal's 'M. le Maréchal' (Davout);
  - cited the sentence that makes Colonel Kreuz the rear guard;
  - checked each rationale's page list against the cited pages, which corrected several lists;
  - marked with their page the sentences that run across pages;
  - checked that no number in a value or open question lacks a cited passage, which rewrote one
    page reference;
  - wrote out in each claim the renderings of citations grouped across claims.

  The evidence check passes on all 3,186 sources and 49 drafts (983 claims, 15 unknown). The packet
  was regenerated, `make reproduce` was run, and `make check` passes (239 tests).
- **Usage.** About 2.1 million tokens by the session's token counter. The group has used about
  28 million tokens for 23 entries, about 1.2 million an entry.

## 1806 group check (2026-10-18)

After sub-batch 2e-iii the main session checked the 23 drafts of `fourth-coalition 1806` together.
The check was bounded and is primary-verified; no separate review was made.

- **Scope.** Scratch checks, run over every draft of the group and kept outside the repository:
  - every digit in a claim's value against the page-image quotes of the same claim;
  - every digit in a boundary note or open question, page references aside;
  - every English rendering marked as OCR that holds a digit or a number word;
  - each citation's locator against its section, and each draft's source families against the
    ceiling of Bodart and two more;
  - figures that one source gives for two entries;
  - how the drafts read Bodart's dagger (†).

  The passages behind each flag were read. Out of scope: re-reading the cited passages of each
  sub-batch, which its own verification did, and the leads that the sub-batches recorded.
- **Fixed: Bodart's dagger.** His explanatory pages (pp. 45–48) do not define the dagger. Some
  entries list daggered names under the heading 'Gefallene Generale' ('fallen generals'), as at
  Austerlitz and Auerstädt. Others print a daggered line with no heading, as at Saalfeld, Jena and
  Golymin.
  - Saalfeld (B371b) and Jena (B372a) read such a line as 'fallen' without saying that the reading
    was ours. Auerstedt (B373a) said 'fallen' without citing the heading its entry prints.
  - The same reading stood in three drafts of `third-coalition 1805`. Caldiero (B367a) and
    Dürnstein (B368c), whose entries have no heading, rendered the dagger as '+' and called the
    general killed. Austerlitz (B369c) did not cite its heading.

  The six drafts now cite the heading where the entry prints it and report the names as listed
  under it. Elsewhere they say that Bodart prints a dagger before the name and read it as fallen,
  labelled as our reading. That reading cites the heading of the group's entry that prints it:
  Austerlitz (p. 369) for 1805 and Auerstädt (p. 373) for 1806. The dagger is rendered as printed.
  Herbrechtingen (B364d) reports the dagger without reading it and is unchanged. Golymin (B378a)
  also leaves it unread, but its open question on disputes called Bodart's Fénérols 'the general
  killed'. It now gives the name as marked with his dagger, and the death from the Grand Duke's
  report. 13 claims and one open question changed in seven drafts, with 10 citations added: 4 in
  the 1805 group, which now holds 3,298 citations, and 6 in this one. No status, phase or code
  changed.
- **No change after reading.**
  - The first check finds no value digit in the group without a page-image quote in its claim.
  - The 77 boundary and open-question digits are:
    - 18 entry IDs;
    - 7 edition years and numbers in the notes on families;
    - 34 page numbers in lists the check does not skip, 29 of them in Jena's record of an OCR
      search, its hits and the pages read;
    - 18 figures, each a sum labelled as ours or a figure quoted in a claim of the same draft. The
      exception is Erfurt's '8 or 3', the hour of a dateline that the page image leaves uncertain,
      which its open question records as such.
  - The 65 flags of OCR renderings hold three kinds of text:
    - page numbers of neighbouring renderings;
    - text between renderings that the check's quote matching takes in across apostrophes, with
      page numbers and figures compared from other claims;
    - number words and ordinals such as the pronoun 'one', 'first', 'half', 'a dozen' and 'a
      hundred thousand men', which the figure rule allows.
  - Locators match their sections. Every draft cites Bodart and at most two other families.
  - Figures that one source gives for two entries are reported as covering both and added to
    neither. These are the 5th and later Bulletins' strengths and results for Jena and Auerstedt
    together, and the 29th Bulletin's 16,000 prisoners for Lübeck and Ratkau. The boundary notes
    of entries that share a day or a force place each captured body in one entry.
- **Recorded, not changed.**
  - The registry gives Foucart's *Campagne de Prusse* and *Campagne de Pologne* separate
    independence groups. The group counts them as one family, as sub-batch 2c-iv recorded, so Hameln,
    Nienburg and Groß-Glogau, which cite both, stay within Bodart and two families. Registry
    records are not edited.
  - Batches 2a to 2c-iii give some renderings inline or by reference ('as in claim …'), where
    later sub-batches write each claim's renderings out. A sample read in B374b found every quote
    rendered.
  - The group holds 23 drafts with 440 claims (426 supported, 5 disputed and 9 unknown) and 6,489
    citations.
- **Verification.** The evidence check passes on all 3,186 sources and 49 drafts (983 claims, 15
  unknown). The packets of both groups were regenerated. The 1805 packet's list of registered
  Napoleonic sources also gains the sources registered since it was last written. `make reproduce`
  was run, and `make check` passes (239 tests).
- **Usage.** About 0.4 million tokens. With the check the group used about 28.4 million tokens,
  about 1.2 million an entry.

## Methods checkpoint preregistration and workflow preparation (2026-10-18)

The owner accepted the project-assessment improvements and discontinued second-opinion prompts.
When asked about calibration, the owner kept the no-subagents policy and requested preparation
only. The exact messages are retained in `data/napoleonic/methods-v1/owner-decision.json`.
This work is primary-verified; there is no separate review.

- **Before execution.** `docs/napoleonic-methods-v1.md`, the frozen protocol and new experiment
  code are committed before computing synthetic recovery results. The seed, five scenarios,
  100 recovery repetitions and 20 validation repetitions per scenario are fixed. Tests use
  small constructed data only, including agreement with run 4's logistic solver. No historical
  Napoleonic outcome is fitted and no rating run or feature is authorized.
- **Campaign specification.** Three observations replay five original-language passages from
  already registered Alombert/Colin selections and three bound 1805 drafts. The primary read
  those passages in context. They establish local directives and overlapping legal/effective
  or superior/direct authority, not a complete campaign objective or replacement opportunity.
  Campaign-onset dates, eligible alternatives, inherited totals, information and the campaign
  outcome vector remain null. No historical contribution or readiness score is invented.
- **Schedule.** The outcome-unused audit keeps all 325 entries and 650 sides in the denominator.
  Conservative printed keys produce 375 labels, 75 with repeated appearances and 42 in more
  than one group. 197 entries have at least one cross-group recurrent label and 41 have both.
  Missing/joint/complex labels exclude 28 entries from the synthetic schedule, leaving 297.
  These are not resolved people or credited appointments. There is no verified cross-engagement
  army registry, so actual commander-versus-army identification is not assessed.
- **Evaluation.** A frame-only rule reserves the 52 entries of 1814–1815 in three complete
  groups; development is the 273 entries through 1813 in 13 groups. It preserves the frozen
  cohort and groups. Numerical model-selection reservation is not historical blinding. The
  protocol fixes broader-war and forward-time sensitivities and comparison against context,
  force, training prior and equal odds; a weak comparator cannot lower the success bar.
- **Workflow.** Brief v3 gives new drafts a checked side-by-side completion record, army
  continuity uncertainty, one follow-up disposition and an explicit stopping reason. The
  previous 49 drafts remain under their original contracts. Compact group packets retain
  printed entries and paths/hashes; per-entry and explicit full views retain access to every
  draft. The 23-entry 1806 packet is 224,233 bytes against its prior 5,217,415 bytes (about 95.7%
  smaller). This is measured navigation size, not evidence quality or measured token savings.
- **Calibration.** Frozen stratification prepares 47 claim tasks: eight each of 231 strength,
  166 responsibility, 107 coding and 464 other known claims, plus all 15 unknowns. Eight cited
  passages form a translation subsample. First-reading material omits claim values and author
  rationales/renderings; a separate public key means blinding is procedural. Judgments and
  reviewer remain null. There is no independent review or error-rate estimate.
- **Research screen.** The retained digit/locator/family checker emits 75 same-claim image-digit
  triage flags and one family-ceiling flag across the 49 legacy drafts; no quote or locator
  mismatch is found. Dates, clocks, ages, explicitly labelled arithmetic and French elliptical
  ranges explain many flags. The primary checked the flagged non-year quantities above 100:
  the sums are labelled as ours; Verona's 300, 1,200 and 600 render the cited elliptical forms
  `3 à 400`, `12 à 1,500` and `6 à 800`; the registered Koch page images 376 and 84 were also read. This is a bounded check of flagged interpretation,
  not a new verification of every legacy claim. The flags remain visible.
  - Dürnstein (B368c) cites four recorded family roots: Bodart, Alombert/Colin, Schönhals and
    Moriggl (the latter for Dupont's division). Registry notes already describe partial
    dependence between Alombert/Colin and Schönhals. The checker does not establish independent
    witnesses or settle that lineage. It retains this historical ceiling flag and every
    source/claim rather than deleting evidence to make the count pass. New brief-v3 passes
    exceeding three recorded family roots fail the completion check.
- **Preservation.** No existing source record, raw snapshot, dossier, frame, cohort, ledger or
  bound rating-engine module is changed. Calibrated/pilot-bound draft revisions must now archive
  their old bytes before correction, so these preparation records replay.

Before committing, `make check` passed 252 tests and the pipeline checks; `make reproduce` ran
offline. The final design also requires within-training-fold candidate selection and labels
reused development scores exploratory. The eight methods contract tests were rerun after this
clarification.

The next step within this checkpoint is the explicitly invoked synthetic job, followed by
inspection of all scenario results and the final offline checks. Research on 1807 is not part
of the checkpoint.

## Methods checkpoint execution and findings (2026-10-18)

The synthetic job completed under the design and code pushed in
`18262defc140e2796df677bb6639f73a7b06ea6d`, with no code, parameter or scenario changes after
results were seen. All 17 result bindings were checked byte-for-byte against that commit.
The execution receipt and saved log retain the actual command and result SHA-256.
The work is primary-verified; calibration remains preparation only.

- **Denominators.** 325 cohort entries, 650 side slots; 297 usable synthetic entries with 357
  conservative printed-label keys. The 28 excluded entries remain in cohort coverage. These
  provisional keys are not resolved commanders. Army identity is unestablished for every
  historical side slot; no commander-versus-army identification claim is made.
- **Execution.** Five scenarios, 100 recovery repetitions and 20 validation repetitions each.
  No historical Napoleonic outcomes, forces or losses were fitted. All synthetic results,
  repetition distributions, bindings, exclusions and environment are in
  `artifacts/napoleonic-methods-v1.json`; the Markdown report regenerates from it offline.
- **Predictive gain can be misattribution.** With zero true commander effects and persistent
  hypothetical army differences, the commander-minus-force held-out log-loss difference is
  -0.0136 by battle and -0.0135 by frozen group under war-year holdouts. Identical army and
  commander columns remain confounded even when both are supplied; priors allocate the effect.
- **Weak recovery.** With planted commander SD 0.6, mean centered RMSE is 0.5711, correlation
  0.2954 and slope 0.0884. Sparse observations, title/alias splitting, shrinkage and
  prior-dependent offsets limit this provisional experiment. This does not establish that
  historical commanders lacked differences or forecast a resolved ledger's accuracy.
- **Unhelpful cases retained.** Observing hypothetical switching army identities changes
  commander RMSE only from 0.5846 to 0.5811. The source-bias case worsens war-year held-out
  loss against force only by +0.0083; no favorable result is substituted. The null's
  corresponding difference is +0.0059.
- **Validation interpretation.** Whole-war validation holds out seven wars, but equal-group
  scoring retains the 16 frozen war/year units on its 297 scored entries. Forward-time
  scores cover 107 entries in five frozen groups. These are different test populations,
  and the repetition ranges are not historical confidence intervals.
- **Campaign and calibration.** The worked campaign remains not estimable, with null boundary,
  replacement pool, inherited resources/information and outcome vector. The 47 calibration
  tasks and eight translation passages remain unscored, with no reviewer. A later judgment
  record must be separately versioned rather than changing the blank generated sample.

Final verification passed: `make check` ran all 252 tests and the pipeline checks, and
`make reproduce` regenerated the result report and preparations without a model job. The
execution/log hashes and all preparation bindings replay. A checksum comparison of 4,793
original protected paths found only the intended CLI/packet code and build-receipt changes;
all existing historical inputs, earlier results and bound rating engines remain unchanged.

See `docs/research/napoleonic-methods-checkpoint-v1.md` for the bounded handoff. The checkpoint
ends here. The next research group is `fourth-coalition 1807`, with 19 entries and brief v3's
checklist. No historical rating fit, new predictor admission or deeper campaign investigation
is automatically authorized by these results.

## Roadmap record to 2026-10-06

Moved verbatim from `docs/roadmap.md` on 2026-10-06, when the roadmap was cut to the current
priority, open decisions and milestone status. Statements such as "Next priority", "the
immediate next step" and test counts describe the state when each paragraph was written; the
current priority is in the [roadmap](roadmap.md).

### Completed priority — full-war first passes (cohort v2)

Owner decision, 2026-09-25: after the first rating run found no detectable commander signal on
the 127-engagement pilot, research the rest of the war ("Sounds good, go ahead"). The
[cohort v2 frame](cohort-v2.md) covers all 384 source-listed engagements; the 257 new ones fall
in 83 complete campaigns. First passes follow the bounded protocol, by complete campaign, main
1864–65 armies first (Overland, Bermuda Hundred, Richmond-Petersburg, Appomattox, Atlanta,
Franklin-Nashville, Savannah, Carolinas, the Valley, Red River, Camden, Price, Mobile, Fort
Fisher), then the rest chronologically. Each campaign gets a separate Opus review. The v1 cohort,
baseline, ledgers and first rating run are unchanged; extending the ledgers and rerunning the
ratings on v2 need versioned successors and a new owner authorization.

**Status, 2026-09-25: first-pass coverage is complete.** All 257 new engagements have draft
dossiers (2,324 claims, 279 explicit unknowns, 11,976 citations, 660 disputed claims), each covered
by one of 19 campaign-batch Claude Opus 5.5 `high` reviews whose required findings were checked
and reconciled. The passes add 959 source records, 26 of them metadata-only review successors.
The versioned v2 successors of the strength and command-responsibility ledgers are also done
([addendum](ledgers-v2.md), [record](research/ledgers-v2.md)): 305 in-scope engagements (91 carried
from v1, 214 new; twelve records with a Native American belligerent are out of scope under the
two-sided rule), with new Livermore transcriptions under the owner's source decision, and sixteen
reconciled Opus reviews. Fit-eligible rows with both strength sides graded A–C rise from 37 to 126,
and 40 responsible commanders have two or more such rows (9 before). The owner authorized run 2 of
the ratings and the v2 estimate evaluation on the reviewed hashes; the [run
record](research/commander-ratings-v2.md) is separately reviewed. Commander identity lowered
held-out log loss under both weightings (0.6540 against 0.6633 battle-weighted, 0.6795 against
0.6844 campaign-weighted), so the report orders commanders; every interval includes zero, every
pair's 80% rank intervals overlap, and the result is not evidence of skill (design §5). On the owner's decision that battles should not be omitted, a reviewed
[grade E design](strength-imputation.md) models missing strengths from command level, side, period and
theater, and the all-battles test became the single verdict. [Run 3](research/commander-ratings-v3.md)
(301 battles, 162 with a modelled side, 20 imputations) again found lower held-out log loss with
commanders under both weightings (0.6476 against 0.6597; 0.6586 against 0.6651); only Forrest's 80%
interval excludes zero, and ranks remain widely overlapping.

**Follow-up, 2026-10-06: the last two unreviewed drafts.** On the owner's request, Antietam
(MD003) and Champion Hill (MS009), two of the three example drafts from the first commit, received
separate Claude Opus 5.5 `high` reviews ([Antietam](../artifacts/review-results/antietam-fb00e7d-opus-high-v1/primary-assessment.md),
[Champion Hill](../artifacts/review-results/champion-hill-fb00e7d-opus-high-v1/primary-assessment.md)).
The primary verified all eight required corrections against the already-inspected NPS/CWSAC
records. Antietam's three, with five advisories, are applied and its v1 draft is archived: MD003
now has 10 claims, 3 explicit unknowns and 18 citations. Champion Hill's five, with one advisory,
were first staged, because the frozen v1 and v2 strength and command ledgers bind MS009's v1
dossier by hash and cite two of the corrected claims, and the strength ledgers also bind their
checker code. The owner then accepted a reviewed [replay design](ledger-replay.md): frozen ledgers
replay in a temporary view that presents the archived bytes they bind. The correction was
installed the same day ([record](../artifacts/review-results/champion-hill-fb00e7d-opus-high-v1/installation.json)):
MS009 now has 7 claims, none unknown, and 20 citations, with its v1 draft archived. All four frozen
ledgers replay, and every authorized run (rating runs 1 to 3, both estimate evaluations and
grade E) reproduced its committed outputs byte for byte. The frozen ledgers still cite MS009's v1
claims; that is their record, not an error. Every dossier has now had a separate AI review. Both
records still rest on one source family (`nps-cwsac`); widening them would be a bounded
first-pass upgrade and has not been done. No model input changes.

### Previous priority — reviewed best-estimate strength ledger

Owner decision, 2026-09-25: first-pass coverage is complete, and the
[reported side-strength design](feature-admission-reported-strength.md) is accepted after
separate review. Its [extraction scoping](research/reported-strength-scoping-v1.md) finds
that the design would add very few rows (about 23–25 complete engagements, with two
current baseline rows dropping out as loss-derived). Owner decision, same day: "I feel like we should make our best estimate
for each." The [best-estimate side-strength design](strength-estimates.md) is accepted after a
separate design review and a focused follow-up: graded, source-traceable estimates with
ranges for each decisive, non-aggregate engagement, beside the unchanged admission
contract. The [estimate ledger](research/strength-estimates-ledger-v1.md) covers all
91 decisive, non-aggregate engagements and replays with `estimate-check`. Four campaign-batch
reviews and an engine review (Claude Opus 5.5 `high`, 2026-09-25) are reconciled: every
required finding was checked and applied. The reviewed ledger gives 21, 29 and 37
fit-eligible rows at grades A, A–B and A–C, against 23 frozen rows, and leaves 76 of 182
sides blank for lack of a usable candidate value. The owner authorized running the locked
evaluation (design §6) for that ledger hash on 2026-09-25; the authorization record applies
option (a), the only option available without an admission profile; the
[estimate-layer evaluation](research/estimate-evaluation-v1.md) is recorded as an exploratory
diagnostic. Strength alone is a weak predictor: worse than equal odds on the 21 grade-A rows,
and on the 37 A–C rows better than equal odds but not than the training prior
(campaign-weighted). The baseline is unchanged. Rating commanders next needs decision
responsibility per side, a campaign unit without double counting, and a residual model with
partial pooling (Milestone 3). The owner delegated those choices; the
[commander residual-rating design](commander-ratings.md) is accepted for implementation after a
design review and a focused follow-up. The
[command-responsibility ledger](research/command-responsibility-v1.md) names one commander per
side for all 91 engagements (A 155, B 8, C 16, D 3); four campaign-batch Opus reviews are
reconciled. The owner authorized the rating run for those hashes; the
[first run](research/commander-ratings-v1.md) found no detectable commander signal on held-out
campaigns, so no ordered ranking is given. More coverage is necessary but may not be
sufficient: a Civil War rating needs at least the other 257 source-listed engagements and more
usable strengths, and a larger run may still find no signal. See **Next priority** below. The coverage-first direction that follows still bounds any
further research depth.

Owner direction, 2026-09-20: the repeated Shiloh source investigations exceeded
the depth appropriate for a 127-engagement pilot. Park the Agate follow-up,
including the remaining article pages and original newspaper search. Preserve
all completed evidence, reviews and unresolved historical questions. The research
history below records completed work and deferred leads, not an active sequence
of further Shiloh tasks.

There are **127 draft dossiers / 127 engagements**, with **0 without a dossier**.
Draft presence is not first-pass acceptance, independent review or model eligibility.
The [bounded campaign pass](research/river-campaign-first-pass-v1.md) now supplies
all four dossiers in **Federal Penetration up the Cumberland and Tennessee Rivers
[February-June 1862]**:

| Engagement | First-pass state |
| --- | --- |
| TN001 — Fort Henry | New draft; two source families; separate review complete |
| TN002 — Fort Donelson | New draft; two source families; separate review complete |
| TN003 — Shiloh | Existing draft and prior reviews carried forward unchanged |
| MS016 — Corinth | New draft; two source families; separate review complete |

Astra `xhigh` [review](../artifacts/review-results/river-campaign-0cc3b1b-astra-xhigh-v1/review.md)
accepted all 33 new claims with no required corrections and verified Shiloh
preservation; its old claims were not re-reviewed. All four dossiers remain drafts.
The [Cockpit Point first pass](research/cockpit-point-first-pass-v1.md) adds
**VA100**, the sole frozen member of **Blockade of the Potomac River [October
1861-January 1862]**. Its 10 claims use one retained NPS/CWSAC family, with three
explicit unknowns. Astra `xhigh` [review](../artifacts/review-results/cockpit-point-1d96e40-astra-xhigh-v1/review.md)
accepted all 10 claims with no required corrections. That pass brought coverage to two complete source groups by dossier presence.

The [Hancock pass](research/hancock-first-pass-v1.md) now supplies **MD001**, the
sole frozen member of **Jackson's Operations Against the B&O Railroad [January
1862]**. Its 11 claims use NPS/CWSAC and Allan's retrospective history, with two
explicit unknowns and unresolved chronology/casualty discrepancies. Astra `xhigh`
[review](../artifacts/review-results/hancock-86abaf3-astra-xhigh-v1/review.md)
accepted all 11 claims with no required corrections. That pass brought coverage to **3/36 complete
groups by dossier presence**, not historical
completeness or feature eligibility.

The [Eastern Kentucky pass](research/eastern-kentucky-first-pass-v1.md) adds
**KY005 — Middle Creek** and **KY006 — Mill Springs**, the complete **Offensive
in Eastern Kentucky [January 1862]** campaign. Each has 11 claims from two
retained source families; there are three explicit unknowns across the batch.
Separate Astra `xhigh` [review](../artifacts/review-results/eastern-kentucky-882aaa3-astra-xhigh-v1/review.md) accepted all 22 claims and 37 citations
with no required corrections. That pass brought coverage to **4/36 complete groups by
dossier presence**, with zero newly admitted features.

The [Burnside campaign pass](research/burnside-first-pass-v1.md) now supplies all
five frozen members: **NC002 — Roanoke Island, NC003 — New Berne, NC004 — Fort
Macon, NC005 — South Mills, and NC006 — Tranter's Creek**. Its 47 claims use
NPS/CWSAC and Woodbury's retrospective history, with ten explicit unknowns.
Separate Astra `xhigh` [review](../artifacts/review-results/burnside-0b3337f-astra-xhigh-v1/review.md) accepted all 47 claims and 73 citations
with no required corrections. That pass brought coverage to **5/36 complete source groups
by dossier presence**, with zero newly admitted features.

The [New Madrid/Memphis pass](research/mississippi-joint-first-pass-v1.md) adds
**MO012 — New Madrid/Island No. 10** and **TN004 — Memphis**, the complete frozen
**Joint Operations Against New Madrid, Island No. 10, and Memphis [February-June
1862]** group. Its 21 claims use NPS/CWSAC and Mahan's retrospective naval history,
with five explicit unknowns. Separate Astra `xhigh`
[review](../artifacts/review-results/mississippi-joint-0433daa-astra-xhigh-v1/review.md)
accepted all 21 claims and 36 citations with no required corrections. That pass brought coverage to **6/36 complete
source campaigns by dossier presence**; no features are admitted.

The [Peninsula first pass](research/peninsula-first-pass-v1.md) now supplies all
**16 frozen records, VA008–VA021 plus VA020A and VA020B**, with **152 claims, 39
explicit unknowns and 209 citations**. Fourteen land records use NPS/CWSAC and
Webb's retrospective participant history; the two naval records retain one NPS
family. Separate Astra `xhigh`
[review](../artifacts/review-results/peninsula-aa30f97-astra-xhigh-v1/review.md)
accepted all 152 claims and 209 citations with no required corrections. That pass brought coverage to **7/36 complete campaigns by
dossier presence**, with zero newly admitted features. VA020 and its two component
records remain overlapping; coverage is not three independent wins.

The [Valley first pass](research/valley-first-pass-v1.md) adds all **seven frozen
records, VA101–VA106 and WV009**, with **68 claims, 17 explicit unknowns and 91
citations**. Six use NPS/CWSAC and Allan; Princeton retains one family and four
unknowns. Separate Astra `xhigh`
[review](../artifacts/review-results/valley-0ceecd4-astra-xhigh-v1/review.md)
covered all 68 claims and 91 citations. Its one Port Republic timing-tag correction
is fixed and [verified by the primary](../artifacts/review-results/valley-0ceecd4-astra-xhigh-v1/primary-assessment.md). Coverage is **8/36 complete campaigns by
dossier presence**, with zero promoted rows.

The [Heartland Offensive first pass](research/heartland-first-pass-v1.md) adds all
**five frozen records, TN005, TN006 and KY007–KY009**, with **54 claims, 6 explicit
unknowns and 157 citations**. Each uses NPS/CWSAC and Cist's retrospective history.
Murfreesboro's live NPS result field ("Union Victory") conflicts with the frozen
Confederate victory and is retained as a dispute. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/heartland-fc79026-opus-high-v1/review.md) covered
all 54 claims; its one Perryville population-scope correction is fixed and
[verified by the primary](../artifacts/review-results/heartland-fc79026-opus-high-v1/primary-assessment.md).
Coverage is **9/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Northern Virginia first pass](research/northern-virginia-first-pass-v1.md) adds all
**six frozen records, VA022–VA027**, with **56 claims, 7 explicit unknowns and 143
citations**. Each uses NPS/CWSAC and Ropes's retrospective history. VA024 remains a
frozen aggregate operation; what Pope knew of Longstreet on August 30 is recorded
as disputed. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/northern-virginia-280d5d7-opus-high-v1/review.md)
found two locator/scope corrections, both fixed and
[verified by the primary](../artifacts/review-results/northern-virginia-280d5d7-opus-high-v1/primary-assessment.md).
Coverage is **10/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Maryland first pass](research/maryland-first-pass-v1.md) adds the three undrafted
records, **WV010, MD002 and WV016**; MD003 keeps its existing draft unchanged. The new
dossiers have **29 claims, 4 explicit unknowns and 86 citations** from NPS/CWSAC and
Palfrey's retrospective history. South Mountain's live NPS result field
("Indecisive") conflicts with the frozen Union victory and is retained as a dispute,
as is who surrendered Harpers Ferry. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/maryland-3796300-opus-high-v1/review.md) found four
attribution and citation corrections, all fixed and
[verified by the primary](../artifacts/review-results/maryland-3796300-opus-high-v1/primary-assessment.md).
Coverage is **11/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Iuka and Corinth first pass](research/iuka-corinth-first-pass-v1.md) adds all
**three frozen records, MS001, MS002 and TN007**, with **28 claims, 3 explicit
unknowns and 91 citations** from NPS/CWSAC and Greene's records-based retrospective
history. Iuka's force scopes, casualty counts and the reason the Fulton road was
left open remain disputed. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/iuka-corinth-c55776a-opus-high-v1/review.md) found
eight attribution, scope and citation corrections, all fixed and
[verified by the primary](../artifacts/review-results/iuka-corinth-c55776a-opus-high-v1/primary-assessment.md);
Iuka's structured 4,000/4,000 US bounds are recorded, not corrected.
Coverage is **12/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Stones River first pass](research/stones-river-first-pass-v1.md) adds both
**frozen records, TN008 and TN010**, with **20 claims, 2 explicit unknowns and 79
citations** from NPS/CWSAC and a new selection from the pinned Cist OCR. Which army
was larger at Stones River and whether Hartsville's pickets gave warning remain
disputed. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/stones-river-8005b6b-opus-high-v1/review.md) found
five citation, attribution and scope corrections, all fixed and
[verified by the primary](../artifacts/review-results/stones-river-8005b6b-opus-high-v1/primary-assessment.md).
Coverage is **13/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Fredericksburg first pass](research/fredericksburg-first-pass-v1.md) adds the sole
frozen record, **VA028**, with **10 claims, 1 explicit unknown and 44 citations** from
NPS/CWSAC and a new selection from the pinned Palfrey OCR. The live NPS force field
assigns 100,007 to the Confederate side and is not adopted; force and casualty
figures remain disputed. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/fredericksburg-dbcd3da-opus-high-v1/review.md) found
seven attribution, scope and citation corrections, all fixed and
[verified by the primary](../artifacts/review-results/fredericksburg-dbcd3da-opus-high-v1/primary-assessment.md).
Coverage is **14/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Goldsboro first pass](research/goldsboro-first-pass-v1.md) adds all **three frozen
records, NC007–NC009**, with **28 claims, 4 explicit unknowns and 75 citations** from
NPS/CWSAC and the opposing commanders' reports (Foster; G. W. Smith) in Official
Records XVIII. Force estimates and the White Hall result are disputed between the
reports. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/goldsboro-9de5b1d-opus-high-v1/review.md) found five
citation and framing corrections, all fixed and
[verified by the primary](../artifacts/review-results/goldsboro-9de5b1d-opus-high-v1/primary-assessment.md).
Coverage is **15/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Forrest West Tennessee first pass](research/forrest-west-tennessee-first-pass-v1.md)
adds both **frozen records, TN009 and TN011**, with **18 claims, 2 explicit unknowns
and 72 citations** from NPS/CWSAC and Jordan and Pryor's Forrest-endorsed history,
which is not independent of the listed Confederate commander. Both results are
contested in the sources. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/forrest-west-tennessee-e67e54b-opus-high-v1/review.md)
found three attribution, timing and phase corrections, all fixed and
[verified by the primary](../artifacts/review-results/forrest-west-tennessee-e67e54b-opus-high-v1/primary-assessment.md).
Coverage is **16/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Operations Against Vicksburg first pass](research/vicksburg-1862-first-pass-v1.md)
adds both **frozen records, MS003 and AR006**, with **19 claims, 2 explicit unknowns
and 69 citations** from NPS/CWSAC and a new selection from the pinned Greene OCR.
Arkansas Post's untraced white-flag order and casualty differences remain disputed.
Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/vicksburg-1862-7cbb971-opus-high-v1/review.md)
found six extraction and scope corrections, all fixed and
[verified by the primary](../artifacts/review-results/vicksburg-1862-7cbb971-opus-high-v1/primary-assessment.md).
Coverage is **17/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Middle Tennessee first pass](research/middle-tennessee-first-pass-v1.md) adds all
**five frozen records, TN012–TN016**, with **46 claims, 7 explicit unknowns and 149
citations** from NPS/CWSAC and new selections from the pinned Cist and Jordan and
Pryor OCRs. Disputes over the Dover gunboats, the Brentwood surrender sequence and
Franklin's narrative date (May 10 in both the frozen description and the live page,
against the frozen April 10 interval) are retained. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/middle-tennessee-ba8d068-opus-high-v1/review.md)
found four date, timing, sequence and attribution corrections, all fixed and
[verified by the primary](../artifacts/review-results/middle-tennessee-ba8d068-opus-high-v1/primary-assessment.md).
Coverage is **18/36 complete campaigns by dossier presence**, with zero promoted rows.

The Vicksburg review's VB-R1 also applies to earlier dossiers: the unknown-strength
template said imported estimates remained unchanged where the frozen bounds are blank.
A recorded [propagation](../artifacts/migrations/opening-strength-rationale-v1.json)
restates that rationale in 19 reviewed dossiers (each archived to history); values,
statuses and citations are unchanged, and no separate review of the propagation is
claimed. TN013 and TN016 received it with the Middle Tennessee correction.

The [Longstreet's Tidewater Operations first pass](research/tidewater-first-pass-v1.md)
adds all **four frozen records, NC010, NC011, VA031 and VA030**, with **39 claims, 4
explicit unknowns and 194 citations** from NPS/CWSAC and new Foster, D. H. Hill, Peck
and French selections from the pinned Official Records Volume XVIII OCR. VA030's
interval lies inside VA031's and their shared siege quantities are not added. The
April 24 reconnaissance result and the Hill's Point work's origin remain disputed.
Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/tidewater-885bd3f-opus-high-v1/review.md)
found five attribution, phase, citation and OCR-reading corrections, all fixed and
[verified by the primary](../artifacts/review-results/tidewater-885bd3f-opus-high-v1/primary-assessment.md).
Coverage is **19/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Cavalry Operations along the Rappahannock first pass](research/rappahannock-cavalry-first-pass-v1.md)
adds the sole **frozen record, VA029 (Kelly's Ford)**, with **9 claims, 1 explicit unknown
and 78 citations** from NPS/CWSAC and Averell's and Fitz Lee's reports in a newly pinned
Official Records Volume XXV Part 1 OCR. The withdrawal's timing and character and the
casualty figures (the live split matches the reports with sides reversed) remain
disputed. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/rappahannock-cavalry-21f4bb1-opus-high-v1/review.md)
found four citation, qualification and clock corrections, all fixed and
[verified by the primary](../artifacts/review-results/rappahannock-cavalry-21f4bb1-opus-high-v1/primary-assessment.md).
Coverage is **20/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Grant's Operations Against Vicksburg first pass](research/vicksburg-1863-first-pass-v1.md)
adds the **ten frozen records without dossiers (MS004–MS008, MS010, MS011, LA011, LA014,
AR008)**, with **92 claims, 10 explicit unknowns and 383 citations** from NPS/CWSAC, a new
Greene selection and eleven report selections from newly pinned Official Records Volumes
XXIV (Parts 1 and 2) and XXII (Part 1). MS009 is unchanged. MS011's siege interval
contains three separate engagements whose quantities are not added; the Goodrich's
Landing surrender terms and every casualty comparison remain disputed. Separate Claude
Opus 5.5 `high` [review](../artifacts/review-results/vicksburg-1863-ddf392c-opus-high-v1/review.md)
found nine extraction, attribution and metadata corrections, all fixed and
[verified by the primary](../artifacts/review-results/vicksburg-1863-ddf392c-opus-high-v1/primary-assessment.md).
Coverage is **21/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Chancellorsville Campaign first pass](research/chancellorsville-first-pass-v1.md) adds
all **three frozen records, VA032, VA034 and VA033**, with **27 claims, 3 explicit unknowns
and 131 citations** from NPS/CWSAC, a newly pinned Doubleday history, and Lee's,
Sedgwick's and Early's reports in Official Records Volume XXV Part 1. Salem Church and
Fredericksburg II lie inside Chancellorsville's interval, and campaign-wide loss totals
are not assigned or added. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/chancellorsville-c3a4911-opus-high-v1/review.md)
found ten locator, attribution and wording corrections, all fixed and
[verified by the primary](../artifacts/review-results/chancellorsville-c3a4911-opus-high-v1/primary-assessment.md).
Coverage is **22/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Streight's Raid first pass](research/streights-raid-first-pass-v1.md) adds the sole
**frozen record, AL001 (Day's Gap)**, with **9 claims, 1 explicit unknown and 49
citations** from NPS/CWSAC and new selections from the pinned Cist and Jordan and Pryor
OCRs. Later engagements and the May 3 surrender are not added, and the histories'
opposite casualty attributions remain disputed. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/streights-raid-2dfb977-opus-high-v1/review.md)
found three scope and wording corrections, all fixed and
[verified by the primary](../artifacts/review-results/streights-raid-2dfb977-opus-high-v1/primary-assessment.md).
Coverage is **23/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Gettysburg Campaign first pass](research/gettysburg-first-pass-v1.md) adds all **ten
frozen records (VA035, VA107, VA036, VA037, VA038, PA001, PA002, MD004, MD006, VA108)**,
with **90 claims, 10 explicit unknowns and 336 citations** from NPS/CWSAC, a new Doubleday
selection, a newly pinned Humphreys history, and Lee's and Stuart's reports in newly
pinned Official Records Volume XXVII Part 2. Overlapping intervals and multi-engagement
loss totals are not added. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/gettysburg-48ea563-opus-high-v1/review.md) found eleven
scope, extraction, attribution, locator and registry corrections, all fixed and
[verified by the primary](../artifacts/review-results/gettysburg-48ea563-opus-high-v1/primary-assessment.md).
Coverage is **24/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Tullahoma Campaign first pass](research/tullahoma-first-pass-v1.md) adds the sole
**frozen record, TN017 (Hoover's Gap)**, with **9 claims, 1 explicit unknown and 54
citations** from NPS/CWSAC, a new Cist selection and Bate's report in newly pinned
Official Records Volume XXIII Part 1. Liberty Gap's losses are not added. Separate Claude
Opus 5.5 `high` [review](../artifacts/review-results/tullahoma-d6824e5-opus-high-v1/review.md)
found seven scope, citation, locator and imprint corrections, all fixed and
[verified by the primary](../artifacts/review-results/tullahoma-d6824e5-opus-high-v1/primary-assessment.md).
Coverage is **25/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Morgan's Raid first pass](research/morgans-raid-first-pass-v1.md) adds all three
**frozen records, IN001, OH001 and OH002**, with **28 claims, 3 explicit unknowns and 149
citations** from NPS/CWSAC, a newly pinned Duke history and Burnside's, Hobson's and
Shackelford's reports in Official Records Volume XXIII Part 1. Raid-wide figures are not
assigned to any record. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/morgans-raid-11c96f5-opus-high-v1/review.md) found five
attribution, timing and scope corrections, all fixed and
[verified by the primary](../artifacts/review-results/morgans-raid-11c96f5-opus-high-v1/primary-assessment.md).
Coverage is **26/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Chickamauga Campaign first pass](research/chickamauga-first-pass-v1.md) adds all three
**frozen records, TN018, GA003 and GA004**, with **27 claims, 3 explicit unknowns and 147
citations** from NPS/CWSAC, a new Cist selection and Hill's, Hindman's and Bragg's
reports in newly pinned Official Records Volume XXX Part 2. Campaign-wide figures are not
assigned to any record. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/chickamauga-93a2694-opus-high-v1/review.md) found eight
attribution, scope and citation corrections, all fixed and
[verified by the primary](../artifacts/review-results/chickamauga-93a2694-opus-high-v1/primary-assessment.md).
Coverage is **27/36 complete campaigns by dossier presence**, with zero promoted rows.

The [East Tennessee Campaign first pass](research/east-tennessee-first-pass-v1.md) adds both
**frozen records, TN019 and TN020**, with **19 claims, 2 explicit unknowns and 90
citations** from NPS/CWSAC and Foster's, Samuel Jones's, Burnside's and Williams's
reports in Official Records Volume XXX Part 2. The Blountsville fire and Blue Springs
assault disputes remain visible. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/east-tennessee-49312d9-opus-high-v1/review.md) found four
attribution, timing and citation corrections, all fixed and
[verified by the primary](../artifacts/review-results/east-tennessee-49312d9-opus-high-v1/primary-assessment.md).
Coverage is **28/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Bristoe Campaign first pass](research/bristoe-first-pass-v1.md) adds all five
**frozen records, VA039–VA043**, with **45 claims, 5 explicit unknowns and 197
citations** from NPS/CWSAC, a new Humphreys selection and Stuart's, A. P. Hill's and
Lee's reports in newly pinned Official Records Volume XXIX Part 1. Multi-action loss
totals are not assigned. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/bristoe-dc77737-opus-high-v1/review.md) found four locator,
OCR-reading, attribution and computation corrections, all fixed and
[verified by the primary](../artifacts/review-results/bristoe-dc77737-opus-high-v1/primary-assessment.md).
Coverage is **29/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Reopening the Tennessee River first pass](research/reopening-tennessee-first-pass-v1.md) adds the
sole **frozen record, TN021 (Wauhatchie)**, with **9 claims, 1 explicit unknown and 44
citations** from NPS/CWSAC, a new Cist selection and Bratton's report in newly pinned
Official Records Volume XXXI Part 1. The Brown's Ferry landing's losses are not added.
Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/reopening-tennessee-a712311-opus-high-v1/review.md) found
five attribution and OCR-reading corrections, all fixed and
[verified by the primary](../artifacts/review-results/reopening-tennessee-a712311-opus-high-v1/primary-assessment.md).
Coverage is **30/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Memphis & Charleston Railroad first pass](research/memphis-charleston-first-pass-v1.md) adds the
sole **frozen record, TN022 (Collierville)**, with **9 claims, 1 explicit unknown and 44
citations** from NPS/CWSAC and Hatch's and Chalmers's reports in Official Records Volume
XXXI Part 1. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/memphis-charleston-264aa2d-opus-high-v1/review.md) found
five attribution, category and inspection-record corrections, all fixed and
[verified by the primary](../artifacts/review-results/memphis-charleston-264aa2d-opus-high-v1/primary-assessment.md).
Coverage is **31/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Averell's Raid first pass](research/averell-raid-first-pass-v1.md) adds the sole
**frozen record, WV012 (Droop Mountain)**, with **9 claims, 1 explicit unknown and 55
citations** from NPS/CWSAC and Averell's and Echols's reports in Official Records Volume
XXIX Part 1. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/averell-raid-b305791-opus-high-v1/review.md) found four
OCR-reading, entailment and scope corrections, all fixed and
[verified by the primary](../artifacts/review-results/averell-raid-b305791-opus-high-v1/primary-assessment.md).
Coverage is **32/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Knoxville Campaign first pass](research/knoxville-first-pass-v1.md) adds all three
**frozen records, TN023, TN025 and TN026**, with **27 claims, 3 explicit unknowns and 130
citations** from NPS/CWSAC and Burnside's, Longstreet's and Parke's reports in Official
Records Volume XXXI Part 1. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/knoxville-5acbded-opus-high-v1/review.md) found
eight attribution, scope and OCR-reading corrections, all fixed and
[verified by the primary](../artifacts/review-results/knoxville-5acbded-opus-high-v1/primary-assessment.md).
Coverage is **33/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Chattanooga-Ringgold Campaign first pass](research/chattanooga-ringgold-first-pass-v1.md) adds
both **frozen records, TN024 and GA005**, with **18 claims, 2 explicit unknowns and 84
citations** from NPS/CWSAC, a new Cist selection and Bragg's and Cleburne's reports in
newly pinned Official Records Volume XXXI Part 2. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/chattanooga-ringgold-450a5ba-opus-high-v1/review.md) found
five OCR-reading, scope, citation, tag-boundary and locator corrections, all fixed and
[verified by the primary](../artifacts/review-results/chattanooga-ringgold-450a5ba-opus-high-v1/primary-assessment.md).
Coverage is **34/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Mine Run Campaign first pass](research/mine-run-first-pass-v1.md) adds the sole
**frozen record, VA044**, with **9 claims, 1 explicit unknown and 79 citations** from
NPS/CWSAC, a new Humphreys Chapter III selection and Lee's Official Records Volume XXIX
Part 1 reports. Separate Claude Opus 5.5 `high`
[review](../artifacts/review-results/mine-run-aa9d89a-opus-high-v1/review.md) found
four tag-evidence, attribution and arithmetic-visibility corrections, all fixed and
[verified by the primary](../artifacts/review-results/mine-run-aa9d89a-opus-high-v1/primary-assessment.md).
Coverage is **35/36 complete campaigns by dossier presence**, with zero promoted rows.

The [Operations about Dandridge first pass](research/dandridge-first-pass-v1.md) adds all
three **frozen records, TN027, TN028 and TN029**, with **27 claims, 3 explicit unknowns and
145 citations** from NPS/CWSAC, Sturgis's reports in Official Records Volumes XXXI Part 1
and newly pinned XXXII Part 1, Martin's report and Longstreet's report and telegrams.
Separate Claude Opus 5.5 `high` [review](../artifacts/review-results/dandridge-668c58f-opus-high-v1/review.md) found
seven attribution, scope and metadata corrections, all fixed and
[verified by the primary](../artifacts/review-results/dandridge-668c58f-opus-high-v1/primary-assessment.md).
Coverage is **36/36 complete campaigns by dossier presence**, with zero promoted rows.

All 36 frozen campaign groups now have first-pass dossiers. Every group's first
pass has a recorded separate review. First-pass coverage
does not admit features or change the baseline.

**Next priority (owner decision, 2026-09-25): a second-tier reported-strength profile.**
The strict opening profile cannot yield rows at feasible depth: at least 124 dossiers record
opening personnel as unknown, and Shiloh still has zero eligible candidates. The
[reported side-strength design](feature-admission-reported-strength.md) proposes
`reported_side_strength_v1`. It is a coarser, clearly labelled reported whole-side measure
that includes the baseline's CWSAC forces-engaged class, with its outcome-leakage weakness
stated.
It leaves the opening profile unchanged. A separate design review required nine
corrections and a focused follow-up four more; all are applied, and the design is accepted
for implementation. Next come a validator extension, typed quantities and one targeted strength follow-up across
all 91 decisive non-aggregate engagements. No rows are
admitted and no model inputs change until a reviewed release exists. Keep every engagement
regardless of outcome, reputation or available strengths.

Owner decision, same day, after the [extraction scoping](research/reported-strength-scoping-v1.md):
"I feel like we should make our best estimate for each." The immediate next step is the
[best-estimate design](strength-estimates.md), which sits beside this profile and changes
none of it; its separate review required ten corrections, now applied. The reviewed
[estimate ledger](research/strength-estimates-ledger-v1.md) followed; five reviews required
37 corrections, all applied on 2026-09-25. The order of the remaining tier-2 steps relative
to it is not recorded.

Use the [first-pass protocol](methodology.md#research-depth-and-coverage). Report
dossier coverage, dimensions still unknown, actual review scope and admitted rows
separately. Additional Shiloh detail is not the completion criterion.

### Milestone 1 narrative (as recorded in the roadmap)

The first [Shiloh source-enrichment pass](research/shiloh.md) is complete **as a
draft**, with 22 claims, 12 typed troop observations and seven chronology events.
Ten source artifacts from that pass include original reports, orders, return
transcriptions, two independently authored histories, and two facsimiles.
The subsequent [Confederate return audit](research/shiloh-confederate-returns.md)
inspected reports 136/137 and added four versioned source artifacts. The
[Union availability audit](research/shiloh-union-availability.md) adds 12 artifacts
and a unit-by-phase table. The [Ohio reinforcement audit](research/shiloh-ohio-reinforcements.md)
adds 17 artifacts and separates Savannah/opposite-bank arrival, crossing, landing,
formation and participation. The current draft has **62 claims, 40 troop
observations and 26 events**. Five preceding revisions are archived. Neither
canonical opening strengths nor effective command-transfer times have been
adjudicated. A separate fresh-context Astra `xhigh` source review is now recorded;
the dossier remains a draft. The four accepted corrections are implemented in
[schema v3 and versioned metadata](research/shiloh-review-corrections.md). Focused
review accepted the evidence changes; its sole validator finding was fixed and
accepted in the follow-up.

The versioned correction pass implements the four findings accepted in the
[primary assessment](../artifacts/review-results/TN003-a42f063-astra-xhigh-v1/primary-assessment.md):
separate estimation provenance from printed precision, scope document dates to
individual report/diary/compiler sections, align dependence metadata for the same
OR p.112 return, and distinguish Crittenden's arrival from later debarkation.
The frozen evidence and review are preserved and the migration is documented.
The [focused review and follow-up](research/shiloh-review-corrections.md#validation-and-limits)
are complete under the [standing subagent policy](../AGENTS.md).
The [feature-admission design](feature-admission.md) and
[13 source-bound Shiloh cases](research/shiloh-admission-examples.md) now have a
separate Astra `xhigh` design review with no required corrections. See the
[actual review and primary assessment](../artifacts/review-results/feature-admission-838189f-astra-xhigh-v1/primary-assessment.md).
The examples reference 26/62 claims, 27/40 quantities and 8/26 events and admit
zero features. An [offline validator and coverage ledger](admission-validator.md)
now implements the non-promoting checks. Astra `xhigh` implementation review and
[focused follow-up](../artifacts/review-results/admission-implementation-1264e21-followup-v1/primary-assessment.md)
are complete: three structural findings were fixed and accepted. All 82 tests
pass; no historical feature admission is implied.

The validator checks all 40 Shiloh troop observations: 18 blocked and 22 excluded,
with zero complete rows across the retained 127-engagement / 36-campaign frame.
Synthetic fixtures exercise positive reviewed-manifest replay and rejection cases.
The current baseline remains unchanged. A separate
[opening-boundary/population proposal](research/shiloh-opening-boundary-v1.md)
now revisits all 18 blocked mappings using 51 pinned passage anchors. Its explicit
v2 ledger has 7 blocked / 33 excluded; v1 remains unchanged. Eleven direct-use
exclusions follow timing/population evidence; zero complete rows are created.
Astra `xhigh` [accepted the bounded proposal](../artifacts/review-results/shiloh-opening-330599b-astra-xhigh-v1/primary-assessment.md)
with one nonblocking precision clarification. The first-contact identification,
exact area and full memberships remain unresolved.

The [contact-and-location packet](research/shiloh-contact-location-v1.md) now
compares nine full participant reports (OCR context), 16 visually inspected
book pages and two maps cataloged to 1862. Its 14 attributed assertions and
two map-reading records preserve conflicting first-fire clocks, prior April 4
contact and map phase limits. There are 32 new source records; the draft dossier
and both admission proposals remain unchanged. Separate Astra `xhigh` review
found two literal errors; [versioned corrections and primary verification](research/shiloh-contact-location-corrections-v1.md)
close both findings without changing the historical assertions. There are now
87 source entries / 84 raw paths at that correction. The new
[April 3–5 contact-chain packet](research/shiloh-precontact-segmentation-v1.md)
adds 24 source records and recommends treating
April 3–4 as precursors based on return/reset evidence. Its explicit continuity
rule leaves the Saturday Howell link unresolved and qualifies weaker April 3
closure. Separate Astra `xhigh` review found two literal wording errors in one
Jordan passage, now [corrected in a new source version](research/shiloh-precontact-segmentation-corrections-v1.md)
and closed by primary verification. The registry at that correction was 112 entries / 109 raw paths.
The [Howell trace](research/shiloh-howell-trace-v1.md) adds Medkirk's retrospective
account, Worthington's disputed testimony selections, the earlier Reed printing,
one plaque transcription and two archival guides. Seven assertions bind 14
anchors; that packet's registry has 133 entries / 130 raw paths. No participant-to-Reed
attribution or Saturday-to-Sunday continuity is established, and no historical
feature is admitted. Original proceedings and commission correspondence remain
uninspected archival targets.
Separate Astra `xhigh` [review and primary assessment](../artifacts/review-results/shiloh-howell-67b5c30-astra-xhigh-v1/primary-assessment.md)
accepted the bounded Howell packet with no required corrections; historical
provenance and continuity questions remain open.

The [regimental and post comparison](research/shiloh-regimental-posts-v1.md)
adds an overnight lead from Reid's 46th Ohio narrative but no located post or
continuous firing chain. The inspected 72d narratives skip Saturday; their omission
is not quiet. Worthington's distances remain disputed and approximate, and the
map cited by Medkirk depicts April 6–7. Seven assertions bind 21 anchors / 19
source-section pairs across 16 inspected pages. All prior records are preserved;
the prepared registry has 151 entries / 148 raw paths. Map control, full unit locations,
ford-guard identities and the transport/afloat rule remain unresolved, followed
by population/return evidence for the seven blockers. Continue across the complete
source campaign.
Separate Astra `xhigh` review covered all 7 assertions, 21 anchors and 16 images.
Two literal map findings are [corrected in a new source version](research/shiloh-regimental-posts-corrections-v1.md)
and closed by primary verification; the registry at that stage has 152 entries / 149
raw paths. Historical interpretations and all model/admission inputs are unchanged.

The [Reid provenance trace](research/shiloh-reid-provenance-v1.md) identifies the publisher collection process and Miller's general editorial role, but no original 46th Ohio witness. Lindsey supplies a later wording parallel with independence unestablished. Five assertions bind 11 anchors / 10 source-locator pairs, ten retained page images and one text-only LOC catalog snapshot. All earlier evidence is preserved; the registry at that stage has 164 entries / 161 raw paths and zero feature admission. Separate Astra `xhigh` [review and primary assessment](../artifacts/review-results/shiloh-reid-1c498e0-astra-xhigh-v1/primary-assessment.md) accept all five bounded assertions with two nonblocking catalog clarifications: use the retained Agate letters label and provider page/line locators; material format and printed pagination remain unverified.

The [Agate comparison](research/shiloh-agate-comparison-v1.md) locates two historical reprints with 1864 title imprints, supporting a Reid/Agate account dated April 9, 1862. Its inspected opening reports Saturday skirmishing but does not supply the later B/K overnight narrative or identify its witness/post. The original Gazette issue remains uninspected. Five assertions bind 16 anchors / 12 source-section pairs across 11 inspected images; the registry at that packet has 176 entries / 173 raw paths, with zero feature admission. Separate Astra `xhigh` [review and primary assessment](../artifacts/review-results/shiloh-agate-73e26d4-astra-xhigh-v1/primary-assessment.md) accept all five bounded historical assertions; the sole documentation inventory finding is corrected and closed by primary verification. The original issue, overnight witness and continuity remain unresolved.

Historical admission still requires actual evidence-use review of a complete
proposal and an immutable release manifest; this partial proposal is no release.

The [actual AI review](../artifacts/review-results/TN003-a42f063-astra-xhigh-v1/review.md)
covers 62/62 claims, 40/40 quantities, 26/26 events and 26/26 supplied scan
selections. It found no substantive transcription mismatch in those selections;
35 of 65 cited source/section pairs remain text/CSV-only. This purposive sample
does not estimate an extraction-error rate or establish historical truth.
The [frozen handoff](research/shiloh-review-handoff.md) remains reproducible with
`make review-bundle`; actual review and dispatch records are stored separately.
The crossing clocks, handbook's 600-person basis, mixed-date reconstruction and
Reed's 7,553/7,552 discrepancy remain open. The earlier full omission mapping,
ten-man comparison residual, and Michigan narrative/table and casualty-day
conflicts also remain open.
The Confederate reports' differences from p.396, report 137's two inspected infantry
subtotal discrepancies, and the accounting of late/detached formations remain
explicit questions for historical review. The updated packet is
available with `python3 -m generalship packet TN003`. The bounded campaign pass
now adds Fort Henry, Fort Donelson and Corinth; follow the current priority above
for subsequent work.
Use Antietam to test outcome ambiguity and Champion Hill to test inherited orders
versus commander-created circumstances.


## Napoleonic strength/command ledger design v1 (2026-10-19)

Completed the owner's accepted bounded design using existing development-cohort dossiers.
The [scope](../data/napoleonic/ledger-design-v1/scope.json) selects the smallest complete
development group, then earliest year/key for ties: `third-coalition 1806`, four entries and
eight sides (Campo Tenese, Maida, Gaëta and Amantea). This is not a representative yield sample
or historical blinding. The Amantea interval remains December 1806 to February 1807.

- [Design](napoleonic-ledgers-v1.md): separate source observations, population/state mappings,
  command-role and identity mappings, discrepancies, transformations, verification and future
  release. Opening contact/area/availability are not supplied by frozen dates. No automatic
  rank-based commander selection, army continuity from names, source voting, imputation or
  historical fit is permitted by these examples.
- [Worked bundle](../data/napoleonic/ledger-design-v1/examples.json): all 31 strength/responsibility
  claims indexed, with 43 strength and 28 command-role observations. It is bounded excerpt work,
  not exhaustive atomic extraction. A frozen subset retains 53 complete existing source metadata
  entries and their parent/facsimile closure. All 46 distinct adopted passages were re-inspected
  on 26 pinned page images. No source record or raw file was added or changed.
- **Result:** 18 strength observations blocked, 25 excluded for the opening target; all 28 role
  observations blocked. All eight side-level opening mappings, army identities, responsible
  people and selected strengths remain unresolved/null. Zero complete candidate engagements;
  zero model rows emitted. These are applicability counts, not historical truth or quality grades.
- **Material distinctions:** Campo Tenese wider-corps counts versus local/compiler figures;
  Maida infantry/cavalry, rank-and-file and actual participation versus an all-arms opening target;
  Gaëta blockade/reinforcement phases, detached posts, one-sided bounds, prisoners and
  governor/acting-governor roles (Hotz/Storz correspondence unresolved); Amantea separately dated
  columns and town population versus garrison. Colletta's initial assault is month-only: the
  new mapping qualifies the old dossier's before-Bodart-dates shorthand and does not equate it
  to Koch's earlier attempt. The bound dossier remains unchanged.
- **Arithmetic:** 1,200+2,500+1,000=4,700 and 8,500+800+900=10,200 remain blocked proposals;
  4,500+300=4,800 is excluded as an incomplete all-arms population, with artillery people absent.
  No arithmetic result becomes a selected force.
- **Implementation:** a standard-library, offline, non-promoting checker and reproducible JSON/
  Markdown report; `napoleonic-ledger-design-check` is read-only and the full build/check includes
  its binding/coverage gates. Constructed positive tests are explicitly synthetic, with no invented
  historical approval. The 22 focused contract tests passed; final repository validation and
  preservation evidence are recorded in the [primary record](../data/napoleonic/ledger-design-v1/verification.json).

The work is primary-verified. No subagent, separate reviewer, second-opinion prompt, calibration
judgment, new synthetic job or Napoleonic historical outcome fit ran. All prior dossiers, raw
sources, frozen frame/cohort/evaluation partition and stored numerical results remain unchanged;
calibration stays 47 prepared/unscored tasks. The next recommended task is a bounded contact,
area, availability and ordering specification for the same four entries/eight sides, retaining
unknowns where existing passages do not establish a mapping, before expanding extraction.

## Naples opening-boundary/membership specification v1 (2026-10-19)

Completed the owner's accepted next step for the same four development entries/eight sides.
The [scope](../data/napoleonic/boundaries-v1/scope.json) binds the frozen frame, cohort,
evaluation partition, four dossiers and immutable ledger-design v1 records. No source was
fetched, added or re-registered; no dossier or prepared dossier packet changed.

- [Specification](napoleonic-boundaries-v1.md): one proposed contact/area/availability rule for
  both sides, with initial encounters, investments, formal battery openings and later states
  kept distinct. Named local areas have explicit outer-limit unknowns; no invented radius,
  march speed, synchronized clock or whole-town combatant population.
- [Source-bound records](../data/napoleonic/boundaries-v1/records.json): 40 adopted passages
  checked against 23 existing pinned page images, a frozen closure of 51 complete metadata
  records, 29 source-qualified events, 18 before/after relations, seven shared scenarios and
  30 membership cases. All 43 old strength alternatives remain indexed. These are worked cases,
  not exhaustive atomic extraction, independent review or a yield sample.
- **Result:** six conditional local component candidates, four area exclusions, one population
  exclusion, two timing exclusions and 17 unresolved cases. All eight complete joint opening
  mappings and force/person/army selections remain unresolved/null; zero complete candidate
  engagements or model rows. A component at an investment marker does not prove hostile contact.
- **Material findings:** Koch's approach contacts precede the main Campo Tenese attack; Damas's
  reported 2 pm is not a synchronized earlier-contact clock. Bunbury's Maida artillery exchange
  precedes the riverside skirmish and main clash; the 20th light company, Ross's body and tower
  guards have distinct membership questions. Gaëta's initial rifle fire, 4 March battery
  construction, July garrison fire and 7 July formal opening cannot be collapsed. Amantea's
  later departing columns fail an explicit 18 December investment scenario; the 4,700 sum
  remains unestablished for a later formal opening. Colletta's initial dawn assault is undated;
  only a subsequent night assault is explicitly placed in December. Neither is independently
  aligned to Koch's 3–8 December attempt or placed before 18 December. This refines v1's
  month-only shorthand while retaining the bound record.
- **Unknowns retained:** nonparticipation does not imply absence; prior presence does not prove
  continued availability; a later presence report does not establish an arrival clock. No edge
  is invented between Koch and Damas's clocks, Gaëta's July state epoch and the onset of garrison
  fire, or Reynier's column and an exact formal trench opening.
- **Implementation/verification:** an offline standard-library checker and deterministic
  [report](../artifacts/napoleonic-boundaries-v1.md), integrated through `make check` and
  `make reproduce` without changing v1's bound CLI/checker/tests. Twenty-three focused tests
  passed; full validation and preservation results are recorded in the
  [primary record](../data/napoleonic/boundaries-v1/verification.json).

The work is primary-verified. No subagent, separate reviewer, second-opinion prompt, calibration
judgment, new synthetic job or Napoleonic historical outcome fit ran. The 273/52 numerical
reservation and prior model results remain unchanged. Stop this boundary step here; the next
recommended task is the same four entries' person/authority and army-continuity mapping, with
remaining blockers exposed before wider extraction.

## Naples person/authority and army-continuity mapping v1 (2026-10-19)

Completed the owner's accepted bounded follow-on for the same four development entries/eight
sides. The [scope](../data/napoleonic/authority-v1/scope.json) binds both preceding designs,
records and verification chains. Existing raw sources, source registry, dossiers, prepared
packet, earlier code/reports and numerical results retain their bytes.

- [Mappings](../data/napoleonic/authority-v1/mappings.json): all 28 old command-role observations
  retained with their original labels, scopes and times; two additional examples from the already
  pinned Gaëta capitulation describe Masséna's siege-corps command and Franceschi's delegated
  powers. Thirty appearances are not thirty people or extra engagement weights. All 41 adopted
  passages were re-inspected on 24 existing pinned images. The two frozen metadata snapshots
  are reused; four additional existing records (Koch pp.187/190 transcriptions and facsimiles)
  are frozen in a supplement. No source was fetched or registered; the family ceiling is unchanged.
- **Identity result:** four source-local co-references (Damas in Koch's continuous Campo Tenese
  episode, Stuart in Bunbury's expedition, Masséna and Hotz within the capitulation) and eight
  unresolved cross-source/entry/title/role hypotheses. No global person ID is installed. Literal
  Hotz/Storz, Hesse variants, Stuart/Stewart, Mirabelli, recurring Reynier/Verdier, implicit marshal
  and the cavalry/staff Franceschi references keep their stated uncertainty.
- **Authority result:** five reconciliation cases preserve council versus local direction,
  expedition versus field orders, Gaëta troop command/superior direction/delegation and governor
  succession, and Amantea's broader command versus investment/column leadership. Gardanne's
  appointment and Masséna's visit do not establish an exclusive transfer. The capitulation's
  18 July, 11 pm label is not an appointment or succession clock. No responsible person is selected.
- **Organization/continuity result:** three source-reported organization/office contexts and
  all 12 same-side inter-engagement pairs recorded; zero persistent army links established.
  First/second corps, local divisions, siege troops, detachments and staff offices do not resolve
  the required army-entity level or continuous lineage. No claim that all pairs are different armies.
- **Admission result:** all eight complete opening force/person/army mappings remain blocked;
  zero complete candidate engagements or emitted model rows. The missing joint boundary,
  complete population, person/authority mapping and army definition/continuity stay explicit.
- **Verification:** the offline standard-library checker replays both parent contracts and checks
  exact role/identity-question/side/pair accounting, quotations, source-local link constraints and
  non-promotion. The 21 focused tests passed; final repository validation, reproduction and
  preservation results are in the [primary record](../data/napoleonic/authority-v1/verification.json).

The work is primary-verified, with no subagent, separate review, second-opinion prompt, new
synthetic job, calibration scoring or Napoleonic historical fit. Stop this measurement pilot
here. The next recommended action is a mechanical blocker inventory across the 273 development
entries by complete campaign, to choose the next bounded measurement batch without claiming
uninspected semantic reconciliation or selecting on the 52 reserved final entries.

## Development measurement blocker inventory v1 (2026-10-19)

Completed the accepted mechanical inventory across all **273 development entries/546 sides
in 13 complete campaign groups**. The [protocol](napoleonic-blocker-inventory-v1.md) fixed a
12-entry bound, excluded the stopped Naples pilot and compared the distinct existing non-Bodart
image IDs directly linked from strength/responsibility citations. No final-reservation dossier
was opened by the inventory; its 52 entries/three groups remain counted from the frozen partition.

- **Observable blockers:** all 273 dossiers retain null tactical and campaign replacement
  boundaries, and none has a typed quantity array. These are dossier-field findings: the separate
  Naples packages retain 43 strength and 28 command observations and cover eight blocked sides;
  the other 538 sides have no mapping in those indexed packages. Missing records are not proof
  of missing historical evidence or 538 proven historical impossibilities.
- **Coverage:** development dossiers hold 4,057 claims, 945 explicit unknowns and 129 disputes.
  Brief-v3 completion records appear in 224 dossiers; the earlier 49 retain their original brief.
  All entries and unknowns remain in their campaign denominators. No side attribution was inferred
  from claim prose, and no known claim or completion checklist was treated as admission-ready.
- **Next bounded batch:** `peninsula 1812`, all eight entries/16 sides, with 24 directly linked
  non-Bodart strength/command pages. Other eligible complete groups have 32 pages (`peninsula
  1810`, 11 entries) and 56 (`peninsula 1813`, 12 entries). All five non-Bodart families are shown
  across the selected campaign; this is not a five-family allowance for a single entry. The
  selected pages do not recur across entries, so this is a lower reading-volume choice, not a
  claim of superior cross-entry page reuse or evidence quality. Selection is metadata-based and
  not representative sampling or numerical model selection.
- **Inspection limits:** early campaigns retain citations without direct facsimile metadata
  links; the full comparison discloses every missing-link count rather than treating them as
  zero-cost pages. A facsimile can still exist elsewhere or in a pilot mapping. This task neither
  repaired those links nor re-inspected/adopted any historical passage.
- **Implementation:** a standard-library inventory/checker, a hash-bound scope covering 281
  existing inputs, and deterministic [JSON/Markdown output](../artifacts/napoleonic-blocker-inventory-v1.md).
  The 5,874 strength/responsibility references retain claim/citation IDs, locators, quote hashes,
  raw/metadata/image bindings and per-side completion-index presence. Tests cover final-dossier
  and outcome/name exclusion, null versus absent fields, full group accounting, source drift,
  missing links, duplicate image bytes, page reuse and deterministic bounded selection.
- **Verification:** the primary checked the generated report, comparison and denominators;
  actual focused/full test, reproduction and preservation results are retained in the
  [primary record](../data/napoleonic/blocker-inventory-v1/verification.json).

No dossier, source, prepared research packet, previous measurement record or model input changed.
No subagent, separate review, second-opinion prompt, calibration score, synthetic job or historical
fit ran. The next recommendation is one combined population/time/authority table for the complete
1812 group using these existing passages and full pinned pages, testing whether any complete
force/person pair can share an opening boundary. Stop after that campaign with unresolved sides
visible; no automatic source-fetch or follow-up series is queued.

## Peninsula 1812 combined measurement pass v1 (2026-10-19)

Completed the accepted bounded pass for all eight entries/16 sides selected by the development
inventory. The [protocol](napoleonic-peninsula-1812-measurement-v1.md) combines population, time,
local area and authority in one table and stops after the complete campaign.

- **Inspection:** all 24 existing non-Bodart strength/command images plus four Bodart images
  re-inspected, with 56 adopted passages. All original citations of the 59 strength/responsibility
  claims are retained; 12 additional context passages are exact substrings of existing registered
  OCR parents on these same inspected pages. Complete metadata and parent/facsimile closure of
  68 existing records is frozen. No source registration, raw file or dossier changed.
- **Observations:** 39 strength records (32 numerical observations, seven explicit unknowns) and
  43 authority appearances, retaining literal actor labels, populations, source-specific times
  and exact claim/citation references. Appearances are not distinct people. No normalization of
  Eróles/Eroles, Wellesley/Wellington, García/Pareia-Navarro, or Odonell/O-Donell installs an identity.
- **Local progress:** six source-local people/actor associations: Mathieu’s relief force,
  Peñíscola’s garrison/governor, Beresford’s investing bayonets, Duchemin’s three-fort garrison,
  Suchet’s Joseph O-Donell columns and Dubreton’s castle garrison. These are useful recorded
  associations, not six complete opening pairs or independent corroborations.
- **Boundary/authority findings:** Peñíscola’s approach/rejected terms and later explicit
  bombardment are distinct markers. Badajoz’s 16-March investment is explicitly unopposed;
  the 15-March table is a different state. June Salamanca separates the local investing division
  and three forts from the wider field army. Castalla separates Harispe’s Alcoy reserve,
  Mesclop’s Ibi task, Delort’s local direction, support orders and Harispe’s later approach.
  July Salamanca retains Marmont’s reported ten-am dispositions/approximate three-pm wound and
  Bonnet–Clausel succession separately from Oman’s quarter-to-four attack narrative; no shared
  clock or exact handover is manufactured. Burgos’s 18th-morning detachment under Dubreton
  precedes the frozen 19-September start without establishing first hostile contact.
- **Arithmetic:** seven checks retain printed component totals and two diagnostic subtraction
  residuals: 1,738 at Rodrigo and 4,449 at Badajoz after removing explicitly listed sick/civil
  categories. These do not resolve classification, state persistence or boundary membership and
  are not opening-strength candidates. The 51,939 Salamanca total checks by national and rank
  columns; Oman's approximate French 48,500 remains his reconstruction, not our selected muster.
- **Result:** all 16 side mappings remain blocked, selected boundary/strength/person/army null,
  zero complete opening pairs and zero model rows. Every side lists its specific population and
  authority gap, common-boundary/area uncertainty and unestablished army continuity. No source
  hierarchy, reputation check, loss-derived feature or silent army/local-force substitution.
- **Validation:** the offline checker replays citations and OCR ranges, source metadata/raw/image
  hashes, exact claim/side/campaign accounting, source-local page constraints, arithmetic and
  non-promotion. Focused/full test, reproduction and preservation evidence is retained in the
  [primary record](../data/napoleonic/peninsula-1812-measurement-v1/verification.json). The generated
  [combined report](../artifacts/napoleonic-peninsula-1812-measurement-v1.md) was inspected.

The work is primary-verified. Earlier frozen records, prepared packet, raw inputs, dossiers and
historical/synthetic results retain their bytes. No subagent, separate review, second-opinion
prompt, calibration score or historical fit ran. Stop this campaign here. The next recommended
action is a bounded feasibility checkpoint over the two completed measurement groups (12
entries/24 sides), distinguishing which evidence the strict opening target requires before
wider extraction. It does not authorize an automatic deep dive or historical model run.

## Measurement feasibility checkpoint v1 (2026-10-20)

Completed the owner's accepted assessment of the two finished measurement groups:
`third-coalition 1806` and `peninsula 1812`, **12 entries/24 sides**. The
[memo](research/napoleonic-measurement-feasibility-v1.md) checks every entry's existing
population, boundary/membership and authority blockers and records exact input hashes.
This is primary verification of a records synthesis, not a new facsimile-inspection pass.

- **Finding:** no complete joint opening mapping is established in the existing packages.
  Their deliberately null selections and fixed zero-row outputs are not an empirical
  impossibility test. The two purposively selected groups cannot estimate corpus-wide yield,
  error rates or future research cost. The 273/52 development/final reservation is unchanged.
- **Reusable evidence:** Naples' four person co-references and the Peninsular group's six
  troop-total/role co-reports are different relationships and are not pooled into a quality
  measure. The latter cover six sides in six entries, with zero entries having indexed
  co-reports on both sides. Seven of 16 Peninsular sides, in seven of eight entries, explicitly
  retain unknown matched own-side local headcounts; Bodart's numbers remain visible. Badajoz
  still has mixed-population and infantry-only alternatives. Relaxing the clock alone would
  not resolve these population gaps.
- **Method distinction:** local observation retention, boundary-level responsibility,
  global identity, operational-entity continuity, admission and causal identification have
  different requirements. Exact clocks, complete tenure histories and inspected original
  returns are not universal prerequisites for every local measurement. An unopposed
  investment, a wider army, later participation or a diagnostic subtraction still cannot
  silently replace the strict target.
- **Recommendation:** pause wider strict-opening extraction and define the operational
  command unit and authority rules in one bounded specification, worked on six existing
  cases. Preserve unknown lineages and joint authority. Stop there before another extraction
  batch; a later source task must name the mapping it could change. The campaign-contribution
  aim still needs appointment, objectives, inherited-state and identification evidence even
  if battle opening counts become complete. A broader descriptive target is not adopted here.

No new code, source, dossier, model input, prepared packet or verification record was created
or changed. No subagent, separate review, second-opinion prompt, calibration scoring, synthetic
job or historical fit ran. Calibration remains prepared/unscored. README status and the current
roadmap now link the assessment and its recommendation.

Validation: **356 tests passed** (229.793 seconds), and the complete `make check`
and `make reproduce` commands exited successfully. The assessment recount verified all
24 side slots, seven exact unknown-side IDs, six distinct co-report sides with no paired
entry, and 12 unresolved Naples continuity pairs. All eight memo input hashes and local
document/heading links passed. Reproduction left **all 7,750 protected pre-existing
data/artifact/code/test/protocol files byte-identical**, including the prior receipt;
all 1,150 receipt input hashes, 20 output hashes and 5,667 registry bindings were rechecked.
No new test framework was needed for this documentation-only change.

## Operational command-unit and authority specification v1 (2026-10-20)

Completed the accepted [specification](napoleonic-command-units-v1.md) and six worked cases
from the two completed measurement groups. This is a primary-verified design over existing
assertions, not renewed historical extraction, page-image inspection or feature admission.
The parent denominator remains 12 entries/24 sides; six design cases are not a new cohort.

- **Unit decision:** a campaign comparison concerns a person's appointment over a defined
  operational authority/force scope and window. Force identity, appointment holder and
  locally available personnel are separate. Declare organizational level and distinguish
  containment, administrative membership, task attachment and identity; a campaign label,
  corps numeral, recurring commander or troop count cannot supply a default army ID.
- **Continuity rules:** retain evidenced organizational continuity through a change of
  holder while distinguishing the authority episodes. Reorganizations, renamings, splits,
  mergers and detachments need explicit evidence and qualified relations. Missing links
  remain unresolved; separate local handles do not prove distinct historical entities.
- **Authority/use rules:** local role retention, global person linkage, entity continuity,
  point responsibility, campaign appointment and numerical use have different requirements.
  Preserve source-relative timing, overlapping scopes and unknown effective transfers.
  Delegation supplies its stated task; a visit or support order supplies neither exclusive
  local command nor personnel availability. Tenure, analytical window and event time stay
  distinct. No invented clock, fractional credit or automatic whole-entry attribution.
- **Six cases:** Campo Tenese council/local direction; Maida expedition/field scope; Gaëta
  troop command and capitulation delegation; Amantea investment/later columns; Castalla
  reserve/sector/support tasks; July Salamanca subordinate task and Bonnet–Clausel succession.
  Stable parent record and passage IDs retain source IDs, locators and hashes. Each case
  states retained local evidence and the specific unresolved authority/entity/population use.
- **Result and limit:** zero new global person IDs, persistent army links, selected opening
  mappings, admitted features or model rows. The cases do not empirically validate a complete
  split/merger policy or identify commander effects. A later registry/release still needs its
  own implementation, primary verification and immutable migration records.

The design stops after the six cases. Its next recommendation is the existing 1805
German-operations pilot's bounded appointment/mandate and prior-objective source check,
before additional troop/outcome work. No automatic extraction batch, new fetch or rating run
was started. Earlier evidence, source metadata, prepared packets and numerical results
remain unchanged; calibration stays prepared/unscored. No subagent, separate review,
second-opinion prompt or synthetic job ran.

Validation: **356 existing tests passed** (234.983 seconds); the full `make check`
and `make reproduce` commands exited successfully. The primary checked the eight rules,
six requested cases, named parent records/passages and all eight input hashes. Local
document and heading links passed. The existing suite replays provenance and earlier
contracts; it does not implement this new specification or validate historical truth.
Reproduction left **all 8,008 protected pre-existing tracked files byte-identical**,
including prior dossiers, sources, code, tests, reports, specifications and receipt.
All 1,150 receipt input hashes, 20 output hashes and 5,667 source bindings were rechecked.

## 1805 German-command appointment and objective check v1 (2026-10-20)

Completed the accepted bounded [source check](research/napoleonic-1805-appointment-check-v1.md)
of the existing French overall-command pilot in the German operations. The new
[supplement](../data/napoleonic/appointment-check-v1/record.json) binds the immutable original
pilot, methods/unit rules, partition, registry and the complete existing tome-II metadata.
The pilot itself, dossiers, raw inputs and prepared packets are not rewritten.

- **Effort:** one existing source family (`alombert-colin-1805`), nine adopted passages in
  seven contexts and one targeted follow-up for appointment/mandate wording. The earlier
  preparation narrative/orders, Murat's letter continuation and relevant lieutenant/task/
  personal-command contexts were read in the pinned OCR. This was not a complete volume
  reading, a new campaign sweep, an independent corroboration or an image-verification pass.
- **Positive findings:** reported imperial intelligence, route and supply direction precedes
  the old October local-order examples in the source's reported chronology. Murat reports
  appointment as lieutenant during the Emperor's absence and issues specific troop and
  surveillance orders. The public speech states help to allies and defence of the peoples'
  interests; the corps order announces personal command at Strasbourg. Every item retains
  its own genre, context, source ID, exact character/line locators, quotation and hashes.
- **Scope qualification:** Murat's same letter asks whether he should attend to the other
  corps' cantonments and actually take general command. Retain this alongside the positive
  task orders. Neither deny all authority nor infer unrestricted general command or an exact
  transfer. Issued preparations are not completed movements, inherited totals or achieved
  advantages; public aims are not a complete assigned objective vector.
- **Chronology:** no new normalized document date, event time, receipt time or comparison
  boundary is selected. OCR date/page digits include visible corruption and were not repaired
  from recollection. Literal headings remain available; no original appointment instrument
  or additional facsimile was inspected.
- **Result:** the original imperial-command comparison remains not estimable. Appointment
  and comparison bounds, the replacement pool under the same authority, inherited state,
  complete objectives and identification remain unresolved. A delegated lieutenant is a
  different potential unit, not an automatic replacement for the Emperor. No person/army
  identity, feature, model row, campaign outcome or contribution estimate was selected.

The recommendation is a separate, bounded mandate/window check of Murat's delegated role,
with the Emperor's superior authority retained. The new target must have its own scope;
the imperial pilot keeps its stated result. Stop this check here. No automatic fetching,
resource/outcome expansion, calibration score, synthetic job, separate review, subagent,
second-opinion prompt or historical fit ran. The work is primary-verified. No source
registration or metadata changed, so no source-additions entry is needed.

Validation: the supplement's five prior-input bindings, complete source metadata/raw hash,
all nine quote and seven context ranges/hashes, line locators, evidence IDs and explicit
date/non-promotion nulls passed the data audit. The report's record binding and local links
also passed. **356 existing tests passed** (281.752 seconds); full `make check` and
`make reproduce` exited successfully. All **8,007 of 8,008 protected prior tracked files**
remain byte-identical; the only changed protected file is the general receipt. Its diff is
exactly one added evidence-input binding, with all earlier inputs, output hashes and source
bindings unchanged. The receipt's **1,151 inputs, 20 outputs and 5,667 source bindings** were
rechecked. No new code or admission/test framework was introduced.

## Murat delegated authority source check v1, 2026-10-20

The owner accepted the roadmap recommendation to check Murat's delegated operational
mandate/window with the Emperor's superior authority retained. The
[new scope](../data/napoleonic/murat-delegation-v1/scope.json) was frozen before the new
reading. It is a separate unit from the immutable imperial overall-command pilot;
it does not establish Murat's eligibility to replace the Emperor. The
[record](../data/napoleonic/murat-delegation-v1/record.json) and
[memo](research/napoleonic-murat-delegation-v1.md) preserve the result.

- **Coverage:** 13 adopted passages in ten contexts from one existing family,
  `alombert-colin-1805`, using `alombert-colin-t2-ocr-v1`. Four clips explicitly reuse the
  prior appointment supplement. Seven authority observations and five window findings
  distinguish the uses. This is one design case, not an appointment-coverage estimate.
  The 325-entry cohort, 273/13 development partition and 52/3 reserved-final partition
  remain unchanged.
- **Positive findings:** nomination and reported receipt coexist with the general-scope
  question. Imperial instructions support Rhine security/preparations, conditional
  coordination with Lannes, a prospective attachment, and a reported crossing-delay
  power affecting named corps. The Emperor retains superior decisions. The Rastatt
  order supplies protection/guard directions, headquarters residence until the park
  passes, personal observation and reporting; the guard is under the park director
  during movement. Separate mission orders specify flank cover and intelligence.
- **Qualification:** in an undated letter, Murat reports receiving crossing orders as
  cavalry-reserve commander while other corps receive direct orders, yet claims he
  would act as lieutenant if the Emperor did not arrive and expects compliance. This
  is neither superior confirmation nor proof of actual obedience or revocation.
  Nomination, specific cross-corps powers and uncertainty about general command must
  all remain visible.
- **Time:** prescribed relative conditions are positive findings. Actual assumption,
  passage, reporting and effective general-command transfer remain unestablished.
  The undated letter is not assigned a neighboring date. Literal OCR headings remain
  inspectable; all normalized document/event/receipt dates in the adopted passages
  stay null. The arrival announcement is not an endpoint for every delegated role.
- **Effort and stopping:** initial direct-correspondence reading plus one bounded
  scope/transition follow-up in selected blocks of the same pinned parent. No new
  source registration, fetch, facsimile inspection or metadata change; no source-additions
  entry is needed. This is not a full-volume search or a claim of silence elsewhere.
- **Decision:** specific tasks are supported, but the continuous general mandate and
  effective appointment interval are unresolved. No analytical window is selected.
  The whole appointment is not ready for resource/outcome extraction and remains
  not estimable. Local authority retention does not require a global person ID or
  full tenure. Replacements, inherited state, objective/outcome vectors and contribution
  remain null; no model row or feature is emitted.

Stop this source check here. The next recommendation is one methodological go/no-go
decision about a mission-defined pilot using the existing Rastatt instruction and
its prescribed stopping condition. Declare task/force scope, retained superior authority,
earlier preparation and any analytical window convention; distinguish prescribed and
observed coverage and reject the candidate if required coverage cannot be defended.
No further tenure search, resource/outcome extraction, fetching or numerical run is
queued automatically. Calibration remains prepared/unscored. No separate reviewer,
subagent or second-opinion prompt ran; verification was by the primary.

Validation: the new supplement's eight input bindings, source snapshot and canonical
metadata/raw hashes, all 13 quote and ten context spans/hashes, line locators, four
reused clips, evidence references, counts and null/non-promotion boundaries passed
the explicit primary data replay. The new memo's bindings and local links were checked.
The existing suite checks prior repository contracts, not this supplement's historical
interpretations. **All 356 tests passed** (341.677 seconds); full `make check` and
`make reproduce` exited successfully. Generated reports were inspected; their bytes
and numerical results remain unchanged. Of **8,011 protected prior tracked files,
8,010 remain byte-identical**; only `artifacts/receipt.json` changed. Its diff is exactly
the two new scope/record input bindings. All earlier inputs and all **20 output hashes
and 5,667 source bindings** remain unchanged; the new input count is **1,153**. Original
pilots, dossiers, prepared packets, source registry, code, tests and earlier versioned
records retain their bytes. No model job or new admission/test framework ran.

## Rastatt mission window go-no-go decision v1, 2026-10-20

The owner accepted the bounded methodological decision recommended after the Murat
delegation check. The primary re-inspected existing passage `m010` and its complete
context `c07`, from `alombert-colin-t2-ocr-v1` in family `alombert-colin-1805`.
The [decision memo](research/napoleonic-rastatt-window-decision-v1.md) binds the exact
source/metadata, passage/context, parent record/scope and methods inputs. This is one
design case using one existing passage/context, with zero new passages, sources,
fetches or facsimile inspections. The parent 13-passage/ten-context record is unchanged.

**Decision: no-go for a historical replacement comparison on the current record;
close this candidate at the window gate.** The park-passage condition governs
headquarters residence at Rastatt. It does not supply an operative assignment start
or establish the full protection/observation/reporting interval. Guard authority,
instructions conveyed through Murat, personal observation near Kehl and the Emperor's
superior authority remain distinct. Park passage alone would not establish performance
of every duty or isolate Murat's contribution.

Four possible windows were assessed: document heading to passage for the whole
mission; arrival-to-passage for residence alone; operative assignment to the stated
residence-ending event; and calendar/planned-date alternatives. No window is selected.
Starting only at successful arrival would omit delay/failure to move headquarters
from an assignment comparison. Event-relative rules are permissible when properly
defined; they must address non-passage, changed orders and incomplete observation,
and must not fix the incumbent's completion time for every replacement. Earlier
preparation would be inherited for a later task boundary, not credited as total
appointment contribution. Uncollected resource/outcome values alone are not a failed
window gate. The unresolved operative anchor and duty/endpoint match drive this
bounded research-allocation decision.

The roadmap closes this branch while retaining positive task observations. No new
tenure search, alternative-window packet, resource/outcome extraction, admission or
numerical run is queued. Reopening requires a separately justified decision. This
does not establish corpus-wide infeasibility or alter the strict-opening target.
The 325-entry cohort, 273/13 development partition and 52/3 final reservation are
unchanged. Calibration remains prepared/unscored; no second-opinion prompt, separate
review or subagent ran. The decision is primary-verified.

Validation: exact source/context/quote and canonical metadata replay, the memo's
ten hash bindings, prior input bindings, local links/anchors, unchanged counts/nulls
and the receipt audit passed. **All 356 tests passed** (231.339 seconds), and full
`make check` exited successfully, including existing source and measurement checks.
No code, data input or executable contract changed, so `make reproduce` was not
needed; the offline reproducibility test passed and every prior generated artifact
retains its bytes. **All 8,014 protected prior tracked files remain byte-identical**,
including the receipt, original pilots, dossiers, packets, source registry, code,
tests and previous versioned records. The receipt remains at **1,153 inputs, 20
outputs and 5,667 source bindings**. Only the new decision memo and current public
status/roadmap/history prose change. No new admission/test framework or model job ran.

## Napoleonic evidence explorer, 2026-10-20

The owner accepted the recommendation to expose the completed Napoleonic dossiers in
the static explorer. The new read-only renderer, `generalship/napoleonic_site.py`,
uses the frozen cohort, frame and current dossiers directly. It generates **343 new
pages: two indexes, 16 complete campaign pages and 325 engagement pages**. The full
site has **1,266 HTML pages**, retaining the Civil War pages and reports.

All **4,846 claims and 13,838 citations** are presented, including **1,085 explicit
unknowns and 140 disputed claims**. Engagement pages prioritize strength and command
responsibility and retain every other dimension, rationale, phase/code, boundary
note and open question. Compiler-listed force/name strings remain distinct from
resolved identities, selected opening strengths and command credit. Newer drafts'
typed side notes link to their existing claims; older drafts retain their original
records without inferred side mappings. Missing values display as unknown rather
than zero. Research coverage, measurement applicability and model admission are
explained separately. These are rendering checks, not renewed historical research
or source adjudication.

Global navigation and the overview identify Napoleonic research and scope the
existing commander/campaign/engagement links to the Civil War. Source citation
counts now cover both cohorts. Citation links retain section/locator, commit-pinned
snapshot and full hash in the tooltip; the source registry page shows the full
SHA-256. Source independence groups remain visible. A data-URI favicon prevents an
unrelated missing-icon request. No framework, package or runtime dependency was added.

Validation:

- **Nine focused site tests passed.** Added checks cover exact cohort/group page
  membership, every Napoleonic claim/value/rationale/passage/source/hash, explicit
  evidence states, both compiler-side orientations and cross-cohort citation counts.
  The existing link checker covers every generated page and anchor.
- **All 360 tests passed** (261.349 seconds). Full `make check` and `make reproduce`
  exited successfully. The prior numerical and measurement reports were inspected;
  all 20 output hashes remain unchanged.
- Browser plugin/skill was absent. Browser verification used bundled **Playwright
  1.62.1 with installed Chrome**, with no installation. The flow was overview →
  `third-coalition 1805` → Wertingen (`B363a`) → strength passage → its source/hash,
  plus command/open-question anchors and typed notes/unknown/disputed claims at
  `B379a`. Eight screen states passed identity/content/overlay/console/layout checks
  at **1280×900 and 390×844**. The final pass had no console warnings/errors.
- A separate Chrome scan loaded **all 343 new pages at 390×844**: every page returned
  200, had meaningful content and one h1 heading, and had no document-width overflow,
  page error or console warning/error. Desktop and mobile screenshots/temporary QA
  scripts remain outside the repository. Browser verification covers Chrome.
- Of **8,013 protected prior tracked files, 8,012 remain byte-identical**. Only the
  general receipt changed: one new renderer input and the changed site-module hash.
  It now has **1,154 inputs, 20 outputs and 5,667 source bindings**. All other prior
  input bindings, output hashes and source bindings are unchanged. Raw sources,
  registry, dossiers, packets, prior methods/pilots, ledgers and model inputs retain
  their bytes. No evidence migration or source-additions entry is needed.

The software change is primary-verified. It admits no predictor, assigns no new
commander credit and starts no historical or synthetic job. The 273/13 development
and 52/3 final-reservation partition is unchanged; calibration remains prepared and
unscored. No subagent, separate reviewer or second-opinion prompt ran. The closed
Rastatt branch stays closed. Publishing uses the existing Pages workflow; final
shipping checks verify the remote commit and deployed pages.

## Napoleonic measurement-comparison view, 2026-10-20

The owner accepted the bounded recommendation to compare the existing measurement
evidence for **12 engagements / 24 sides**: the complete Naples 1806 and Peninsula
1812 pilot groups. `generalship/napoleonic_comparison.py` reads the immutable ledger,
boundary, authority and combined-measurement records directly. It adds **13 pages**
(one index and 12 comparisons), bringing the static site to **1,279 HTML pages**.
The Napoleonic overview, both pilot campaign pages and their 12 dossiers link to
the comparison view; each comparison links back to the full dossier.

All **82 strength observations** retain their population/basis, reported state or
time, precision and source role, including **nine unknown counts and one gun count**.
One-sided inequalities, approximation and the gun range are preserved. Town
inhabitants remain distinct from defenders. All **73 command-role observations**
retain their actor label, task/force scope, authority type, phase/time and unresolved
identity. The Naples view uses the later authority mapping's 30 roles, including
the two capitulation examples, alongside the 43 Peninsula roles. Appearance counts
are not counts of distinct commanders.

Recorded discrepancies, arithmetic limitations, six local co-report associations,
boundary/area/membership alternatives and identity/continuity notes remain
inspectable. A co-report is not an opening pair; a diagnostic subtraction or sum
is not a selected strength. All **24 opening mappings remain unresolved**. The
view selects no inputs, changes no identity or attribution and starts no model job.
The 12 purposive entries do not estimate feasibility for the 325-entry cohort.

Primary verification:

- **14 focused site tests passed**, including five new tests for exact scope and
  navigation, all strength/authority observations, precision/unknown/equipment
  distinctions, observation-specific passage/image/hash links, and retained
  findings. The existing all-site link/anchor check passes.
- **All 365 tests passed** (235.628 seconds); full `make check` and `make reproduce`
  exited successfully. The generated measurement and baseline reports were
  inspected. All 20 prior receipt output hashes and 5,667 source bindings are
  unchanged. The receipt has 1,155 inputs: the new renderer plus changed hashes
  for the two existing site modules; all other prior input bindings are unchanged.
- The 157 distinct citation objects rendered across the comparisons were read
  and checked against their pinned text sections and raw hashes. Their 72 text
  sources and 68 linked page images retain their registered hashes. This verifies
  faithful presentation of existing evidence; it is not a new scan transcription,
  historical adjudication or separate evidence review.
- Browser plugin/skill was absent. Existing bundled Playwright 1.62.1 with
  installed Chrome 155.0.8059.85 verified **35 screen states** at **1280×900 and
  390×844**, including all 13 new pages at both sizes and one mobile dark-mode
  state. The flow was overview → comparison index → Maida → bounded strength
  passage → source/full hash, plus Gaëta delegation/boundary expansion and
  dossier/comparison navigation. Amantea's equipment/unknown distinction was
  checked. No document overflow, blank page, console warning/error or page error
  was found; desktop/mobile screenshots were visually inspected. QA scripts,
  screenshots and logs remain outside the repository. Browser coverage is Chrome.

Raw inputs, source metadata, dossiers, packets, prior versioned records, model
inputs and numerical reports retain their bytes. No evidence migration or source
addition is needed. Calibration remains prepared and unscored; no subagent,
separate reviewer or second-opinion prompt ran. The wider measurement pause and
closed Rastatt branch remain in force. Publishing uses the existing Pages workflow;
shipping verification checks the remote commit and deployed view.

## Napoleonic compiler-strength benchmark preparation v1, 2026-10-20

The owner accepted a descriptive dataset and exact run proposal, stopping before
a historical outcome fit. The [design](napoleonic-benchmark-v1.md), versioned
`data/napoleonic/benchmark-v1/` inputs and generated
[report](../artifacts/napoleonic-benchmark-v1.md), JSON and CSV cover all **273
development engagements / 546 sides / 13 intact groups**. The **52 reserved-final
entries are absent**. No frame, cohort, dossier, prior pilot or admission contract
was changed.

**194/273 pairs (71.1%)** meet the compiler-personnel-total profile. Of 546 sides,
432 are eligible, 82 have missing frozen-frame extracts and 32 are ambiguous;
44 eligible sides lack an eligible opposing side. All 79 excluded engagements,
literal fields, recognized quantities/units, qualifiers, state-time limitations,
reasons and source bindings remain in the denominator. A missing extract is not
proof that the source supplies no headcount. Infantry/cavalry components, officer
subsets, equipment, formations, explicit phases/remnants and malformed notation
are retained without becoming whole-side inputs. The printed `10.0000` at
Präwald remains unresolved. Gesamt-Stärke table cells use column and gun-label
structure, never a largest-number rule. Explicit aggregate totals are not added
to their components again.

Primary source verification read all **244 distinct cited strength passages,
22 notes and six compiler-convention passages** against the pinned transcription.
The source snapshot binds **117 existing records**, including 115 page images,
the transcription and its OCR parent; raw and canonical metadata hashes replay.
Eleven registered facsimiles were visually re-inspected: pp. 45–47, 369, 389,
404, 434–435, 441, 458 and 461. These checks confirmed selection, strength-based
indecisive-winner conventions, available-versus-engaged strength, rounding, gun
columns, malformed notation and extraction/phase ambiguities. This does not claim
new visual inspection of every page. English renderings are labelled primary
interpretations; this remains one Bodart source family. No source was fetched,
registered or revised, so no source-additions entry is needed.

Notes just outside the parentheses at B434a and B435a are retained as entry-context
annotations. The printed 33,000 and 40,000 totals remain the descriptive values;
12,000 and 24,000 actually engaged are not substituted. Individual-side note
applicability is not newly adjudicated. Fixed sensitivities retain **194** pairs
after excluding printed indecisive entries, **193** after excluding non-combat
capitulations and **163** after screening approximate totals and numeric notes
anywhere in the cited strength passage. The first sensitivity is a no-op and
cannot establish label independence. Quotations and source columns expose
outcomes even without a separate target column; this preparation is not blind.

The exact [run proposal](../data/napoleonic/benchmark-v1/run-proposal.json) has
SHA-256 `f33cbea825c477e6a831960cd43ff4da8d91391e1b8642b701c5f4faf970981d`.
Its 16 bindings cover the inputs, design, executing code and three generated
artifacts. It fixes a two-total force feature, ridge 1 logistic model, equal-odds
and training-only Laplace-prior comparators, campaign/war/forward evaluations,
four populations, two scoring weightings, calibration and a descriptive paired
campaign bootstrap (10,000 draws, seed 20261020). The primary proposed forward
split has 157 training and 37 test entries. These are eligibility counts, not
model results. No tuning, commander effect, causal interpretation, ranking or
final-set evaluation is proposed.

Primary validation:

- All **15 focused tests** passed, covering extraction pitfalls, scope and side
  uniqueness, retained external notes, proposal tampering, exact restoration of
  missing/corrupt generated artifacts, authorization rejection before outcome
  access or fitting, training-only holdouts/priors and unequal-group scoring.
  Fits in tests use constructed records only.
- All **380 tests passed** (244.125 seconds). Full `make check` and `make reproduce`
  exited successfully. The generated coverage, exclusions and fixed proposal were
  inspected; regeneration reproduces its pinned output hashes. Changed inputs
  or changed regenerated bytes fail closed rather than rebinding the proposal.
- All **20 prior receipt output hashes**, **5,667 source bindings** and every
  prior receipt input hash remain unchanged. The receipt now has **1,163 inputs**,
  adding the two new Python modules and six new preparation JSON files. The new
  artifacts are separately bound by the proposal. The pre-task tracked-file audit
  limits changes to Makefile, README, roadmap, this log and the receipt; all prior
  raw evidence, metadata, packets, versioned records and numerical reports retain
  their bytes.

No historical Napoleonic fit, owner run authorization or historical result was
created. Checks and reproduction do not invoke the gated runner. The strict
opening profile, wider measurement pause, closed Rastatt branch and prepared,
unscored calibration remain unchanged. No second-opinion prompt, subagent or
separate review ran. This is primary-verified preparation at the agreed stopping
point; a later owner authorization must bind the exact proposal before fitting.

## Napoleonic compiler-strength benchmark run v1, 2026-10-20

The owner accepted the recommendation to authorize and execute the exact frozen
development-only proposal, replying **“Sounds good, go ahead.”** The new
`data/napoleonic/benchmark-v1/owner-run-authorization.json` records that reply,
the approved command/scope, proposal commit `88be0e7` and proposal SHA-256
`f33cbea825c477e6a831960cd43ff4da8d91391e1b8642b701c5f4faf970981d`.
The original preparation decision, proposal, protocol, dataset and executing code
retain their bytes. The explicit historical runner executed once, using CPython
3.14.7, and produced the immutable
[raw result](../artifacts/napoleonic-benchmark-run-v1.json), SHA-256
`35ed5cc7066cf40287e26afc03b16409a9012e81157b472abf212727faa5d505`.
It fits the 80 prescribed development folds across all four populations and three
evaluations. No parameter tuning, population selection or final-set evaluation ran.

The [results report](research/napoleonic-benchmark-run-v1.md) publishes every fixed
population/evaluation under both scoring weightings, the campaign bootstrap,
force calibration, campaign variation and signed error concentration. The raw
result retains all models' calibration bins, coefficients, predictions, folds,
group scores and engagement contributions.

**Grouped prediction improves, but temporal transfer is weak.** On the primary
194-pair population, campaign-held-out log loss is **0.559365** for force size,
**0.680716** for the training-only prior and **0.693147** for equal odds.
Equal-campaign log loss is 0.550669 versus 0.648723 and 0.693147. Primary Brier
scores are 0.190518 versus 0.243379 and 0.250000 by battle; 0.188712 versus
0.227805 and 0.250000 by campaign. War-held-out battle-weighted log loss is
0.560831 versus 0.683644 for the prior. These are predictions of Bodart's recorded
winners, not command effects.

The fixed 1813 forward view trains on 157 entries and scores 37. Its force log
loss **0.691122** nearly ties equal odds (0.693147), while Brier **0.251057** is
slightly worse than 0.250000. The training recorded A-win share is 107/157 and
the test share 13/37; the training-only Laplace prior is 0.679245 and transfers
poorly. The unqualified-total forward sensitivity trains on 133 and scores 30;
its force log loss 0.716775 and Brier 0.262276 are both worse than equal odds.
This is retained without changing eligibility or selecting a preferred variant.

The printed-indecisive exclusion removes no eligible rows and exactly duplicates
the primary result; it does not establish label independence. The non-combat and
unqualified-total populations retain 193 and 163 pairs. In the separate
163-entry campaign evaluation, the unqualified-total equal-campaign bootstrap
interval against the training prior includes zero: **[-0.127856, +0.013096]**.
The other planned intervals and both comparators remain in the report. All
intervals resample saved held-out campaign losses; they do not refit training
sets or model source/label uncertainty. No interval is claimed for the coarse
war or forward views, and no pass/fail skill rule was specified.

Force has lower log loss than the prior in ten campaigns and higher loss in three.
The top one/five/ten absolute engagement differences carry 2.32%/9.01%/15.73%
of the sum of absolute differences, retaining losses as well as gains rather than
dividing by a net improvement. Calibration reports the empty forward bin as
unknown and preserves the two-entry smallest primary campaign bin.

Primary verification:

- The new saved-result checker uses a second arithmetic implementation and no
  fitting. It verifies **80 fold memberships and optimizer score-equation pairs,
  1,629 saved predictions, 144 summary and 480 group metric values, 360 calibration
  bins and all 32 bootstrap endpoints**, including training-only priors and
  reserved-final separation. Its
  [verification record](../artifacts/napoleonic-benchmark-run-v1-verification.json)
  binds the result, authorization, proposal and checker code. This is primary
  verification, with no separate review.
- All **four new focused tests** passed: altered predictions/metrics, contaminated
  training membership and changed bootstrap bounds are rejected; the valid saved
  run reconciles with the optimizer mocked and uncalled. These checks perform no
  historical fit. The ordinary benchmark unit fixtures remain constructed cases.
- All **384 tests passed** (259.438 seconds). Full `make check` and `make reproduce`
  exited successfully. Both commands now verify the saved run; reproduction
  regenerates only its readable report/verification record, never the historical
  result. Every report file link resolves and the generated report was inspected.
- The pre-run audit covered **8,033 tracked files**. Only Makefile, README, roadmap,
  this log and the receipt change among those files. All prior raw evidence,
  metadata, dossiers, packets, versioned records and numerical reports retain
  their bytes. All **20 prior receipt output hashes**, **5,667 source bindings**
  and every prior input hash are unchanged. The receipt has **1,165 inputs**,
  adding only the new authorization and saved-report module to the previous
  1,163. The new run and verification retain their separate bindings.
- The six compiler-convention passages on pp. 45–47 were re-read against the
  existing source context for the report's selection, winner-coding, available
  personnel and rounding caveats. No source was fetched, registered, revised or
  newly visually inspected; no source-additions entry is needed.

All **52 final-evaluation entries remain reserved and unused numerically**.
Source dependence, selection, mixed populations, rounding and strength-dependent
winner coding limit interpretation. No enriched feature, commander ranking,
tactical effect or campaign-contribution estimate is produced. Wider opening
extraction remains paused and the appointment pilot branch stays closed. The
prepared extraction-review calibration sample remains unscored, distinct from
the statistical calibration reported here. No subagent, separate reviewer or
second-opinion prompt ran. The task ends at the completed, primary-verified
development diagnostic and its honest limitations.

## Napoleonic 1813 forward diagnostic v1, 2026-10-20

The owner accepted the bounded next recommendation, replying **“Sounds good, go
ahead.”** The new [scope](../data/napoleonic/forward-diagnostic-v1/scope.json)
binds the completed benchmark run and inputs. This is exploratory diagnosis of
saved predictions, not another model run or pre-registered confirmation. The
[memo](research/napoleonic-forward-diagnostic-v1.md) and
[machine-readable diagnostic](../artifacts/napoleonic-forward-diagnostic-v1.json)
retain all **64 development entries in 1813**, the **37 saved primary forecasts**
and **27 excluded entries**, including their reasons and recorded outcomes.
No historical refit, recalibration or new forecast is produced. All **52 final
entries remain reserved and unused numerically**.

Coverage falls from **157/209 (75.12%)** before 1813 to **37/64 (57.81%)** in
1813. The complete development frames' recorded French/allied win shares are
144/209 before 1813 and 18/64 in 1813; the eligible shares are 107/157 and 13/37.
Thus the shift persists outside the eligible sample; eligibility raises the
1813 share. The 1813 frame has 128 side records: 89 eligible side totals, 27
missing extracts and 12 ambiguous extracts. Fifteen otherwise eligible sides
lack an eligible opponent. Excluded entries are not silently discarded or
assigned zero forces. Liberation contributes 29/52 eligible entries and
Peninsula 8/12, leaving 23 and four excluded respectively.

**Ordering and average calibration differ.** The saved force probabilities
average **0.623880**, against recorded A-win share **0.351351**, an average
overprediction of **27.25 percentage points**. Pair-count AUC is **247/312 =
0.791667**, with no tied test pairs. Liberation's AUC is 0.826316 on 29 cases,
Peninsula's 0.600000 on eight. Pooled pairs share entries and include
cross-campaign comparisons; no confidence or uniform-transfer claim follows.
The training force-balance association is descriptive, not a new validation.
French/allied forces are smaller in 26/37 test entries, versus 77/157 earlier;
their recorded win share within that broad stratum falls from 38/77 to 4/26.
The strata do not hold exact force balance or historical context fixed and
identify no historical mechanism.

The exact Brier variance/covariance identity reconciles the saved **0.251056881**
with equal odds **0.250000000**. Relative squared mean bias contributes
**+0.052175701** and prediction variance minus twice covariance contributes
**−0.051118820**, totaling **+0.001056881**. This is arithmetic accounting,
not a causal decomposition, a fitted calibration curve or proof that changing
the intercept would generalize. The original five calibration bins remain
unchanged, including the empty bin as unknown and the seven-case highest bin.
Original log loss remains 0.691121738 versus equal odds 0.693147181.

The paired sensitivity comparison uses the two **already-saved** forward
models. Primary log loss is 0.713348147 on the common 30 entries and 0.595865700
on the removed seven, reconciling to 0.691121738 over all 37. The saved
unqualified-total model scores 0.716775370 on the common 30. Its worsening of
0.025653632 relative to the primary-all result splits into **+0.022226409 from
case removal** and **+0.003427223 between saved models on the same rows**.
Brier gives the same accounting. Different training populations remain a
limitation; these are not causal effects of source annotations or a preferred
variant selection.

The five largest primary forward log losses already cover both 1813 campaigns:
**B447b Möckern, B457a Vera, B459d Wartenburg, B455b Hagelberg and B448a
Castalla**. The primary re-read their complete existing transcription entries
and visually compared all five pinned pages (447, 457, 459, 455 and 448),
including applicable notes and neighboring-entry boundaries. Their literal
totals, side mapping and recorded outcomes match. No mechanical correction
was found in this purposive five-case sample; this neither verifies the other
32 test entries nor adjudicates historical truth. The new
[inspection record](../data/napoleonic/forward-diagnostic-v1/evidence-checks.json)
retains exact passages, English renderings, source IDs/locators, raw and
metadata SHA-256s, image hashes and note-applicability findings. Text source
`bodart-1908-transcription-v1` retains raw SHA-256
`bf12437b6d19226ce127ce5d81e59d20358a5b1999ffe00f5ac6a8f8c20ef986`.
No source was fetched, registered or revised; no source-additions entry or
prepared-packet update is needed.

Primary arithmetic checks also used a separate rank-sum AUC calculation and
exact rational arithmetic for both Brier identities. They agree with the new
pair-count and floating-point implementations. Eight focused tests cover ties
and undefined single-class AUC, Brier accounting, paired-score decomposition,
campaign-aware error selection, frozen-input tampering, altered passage
figures/quotations/image hashes, full saved membership and final separation.
The optimizer is mocked and verified uncalled in the saved-diagnostic test.
Derived floating-point comparisons allow absolute rounding error up to `2e-12`
across Python/platforms; structure, types, counts and SHA-256 bindings remain
exact. A constructed comparison test rejects larger numeric changes and
changed bindings or count types.

The preservation audit covers **8,039 prior tracked files**. Only Makefile,
README, roadmap, this log and the receipt change among them. All **1,165 prior
receipt input hashes**, **5,667 source bindings** and **20 output hashes** are
unchanged, including the original dataset, run, proposal, authorization and
verification records. The receipt now has **1,168 inputs**, adding only the
new scope, actual inspection record and diagnostic module. The diagnostic
binds all 14 of its inputs, including both verifier modules; its scope records
the post-implementation freeze explicitly. All 37 saved forecasts are also
compared directly with the original result and remain exactly identical.
Generated memo links resolve and its coverage, scores, arithmetic tables and
passages were inspected by the primary.

All **392 tests passed** (249.950 seconds), including all eight new focused
tests. Full `make check` and `make reproduce` exited successfully after the
final scope/code freeze. The saved diagnostic path verifies the original
80-fold/1,629-prediction run without fitting and regenerates only its own
arithmetic JSON and memo. All prior versioned records and generated reports
retain their bytes.

**Recommendation:** design one development-only rolling-forward calibration
comparison with training-only correction, fixed folds/support, comparators,
coverage and a decision rule before any further fit. The already-inspected
1813 result is exploratory. This task authorizes neither that future run nor
use of the final reservation. Compiler selection, strength-dependent winner
coding, one source family, uncertain populations and missing pairs remain
limits. No feature is admitted, no commander rating or causal effect is
estimated, wider strict-opening work remains paused and the appointment branch
stays closed. Extraction-review calibration remains prepared and unscored;
no subagent, separate review or second-opinion prompt ran.

## Napoleonic temporal probability-correction design v1, 2026-10-20

The owner accepted the recommendation to design one fixed, training-only
probability-correction test, replying **“Sounds good, go ahead.”** The new
[scope](../data/napoleonic/temporal-calibration-v1/scope.json) records that actual
preparation request and explicitly withholds authorization for historical fitting.
The [design](napoleonic-temporal-calibration-v1.md) and
[prepared plan](../artifacts/napoleonic-temporal-calibration-plan-v1.md) are
primary-verified. No historical outcome was loaded into a fit, no historical
forecast was generated, and no run-authorization record or historical result
was created.

The date audit uses all **273 development entries / 13 frozen source groups**,
including numerically excluded members. Several groups extend beyond their
source-year label: the 1810 Peninsular group ends in 1812, for example. A group
becomes available only after every member has a known end strictly before
January 1 of the target year. The latest nonempty completion-year block is
calibration; earlier complete groups are the base. The base must also finish
before every calibration member begins. Unknown dates, overlap or fewer than
ten eligible rows in either training block make a fold not estimable, without
another window or a member-level repair. The original groups are never split
or reassigned. These are retrospective event-date safeguards, not proof of
publication dates or contemporary information availability.

The single candidate fits the unchanged ridge-1 force model on base rows,
freezes both coefficients, then estimates one ridge-1 additive logit offset on
the disjoint calibration block. The base stays frozen afterward. A strictly
convex one-parameter objective and score-equation check define the correction;
it cannot improve the base's ordering within a fold. Comparators are the same
uncorrected base, expanding force, expanding and recent Laplace priors, and
equal odds. This prevents success from being defined only against an older,
smaller force fit or a weak base-rate comparator.

The main decision region is **1808–1812: 115/141 primary entries**, five annual
folds and seven complete source groups. All 26 exclusions remain. The 68-entry
1805–1807 warmup has 42 primary-eligible entries and no outer score. The reused
1813 region retains **37/64 entries** and 27 exclusions as secondary diagnostics
only. Its scores cannot enter or rescue the continuation decision. Two eligible
development operations end in 1814; their IDs remain development under the
unchanged start-cohort reservation. All **52 final entries remain unused
numerically**. The unqualified-total region has 103/141 main and 30/64 secondary
entries. All four existing populations are retained, including the indecisive
no-op and the non-combat exclusion.

The fixed exploratory rule requires lower main log loss and nonhigher Brier
against every comparator under battle and equal-campaign weighting, improvement
against expanding force in at least three of five years, and no worsening
against expanding force in the unqualified-total sensitivity under either score
or weighting. Missing required results mean not assessable. The rule is not a
significance test, feature-admission contract or commander-rating gate. The
small number of folds/groups, repeated calibration blocks, overlapping training,
one compiler family and prior exposure of development outcomes remain explicit.
No bootstrap confidence claim or best-window selection is proposed.

The exact [run proposal](../data/napoleonic/temporal-calibration-v1/run-proposal.json)
has SHA-256 **`b6b58138ba1b396160a0d9185e18a3b756f83788fb89da5f3431000a9d84b5f7`**
and binds **16 files**, including the design, protocol, source dataset, executing
code and both plan outputs. A future owner-authorized run proposes **72 parameter
fits over 24 scorable population/year folds**. The runner checks the exact later
authorization before reading outcome labels or invoking either fitter and refuses
to overwrite the new result path. Checks/reproduction use only the planner;
tests fit constructed cases only. A separate direct metadata calculation
reconciled all **36 population/year splits** with the plan.

All **13 focused tests passed**. They cover complete-group deferral caused by an
ineligible late/unknown member, strict cutoff and base/calibration separation,
duplicate/split groups, all denominators/final separation, input/proposal tampering,
exact restoration of missing/corrupt outputs, offset score equations/objective and
complement behavior, single-class/invalid inputs, held-out label and provenance
poisoning, training-only priors, continuation failures/tolerances/sensitivity veto,
exclusion of 1813 from the decision and rejection of absent/mismatched approval
before labels or fitting. Positive authorization parsing uses a constructed
temporary root with no historical inputs, never an owner approval record.

All **405 tests passed** (252.140 seconds), and full `make check` and
`make reproduce` exited successfully. The final 13 focused tests also passed
after making their protected-file assertion preserve any later legitimate
authorization/result rather than assume those files can never exist. The
prepared outputs were inspected, their links resolve, and exact restoration
reproduces both pinned hashes. The proposal remains unchanged.

The preservation audit covers **8,045 prior tracked files**. Only Makefile,
roadmap, this log and the receipt change among them; README remains unchanged.
All **1,168 prior receipt input hashes**, **5,667 source bindings** and **20
output hashes** retain their bytes. The receipt now has **1,173 inputs**, adding
only the three new preparation JSON files and two Python modules. The design
and two plan outputs have their separate proposal bindings. All prior source,
dossier, packet, protocol, authorization, numerical result and 1813 diagnostic
files are unchanged. Preparation ends at the exact executable proposal;
the next action is its separately authorized run.

Date provenance remains the unchanged `bodart-1908-transcription-v1`, raw SHA-256
`bf12437b6d19226ce127ce5d81e59d20358a5b1999ffe00f5ac6a8f8c20ef986`, and frozen
frame SHA-256 `af6016fc4d8505de0e5ebba4d3cd106178a07dd542c4c6ab7ed34770f1af75ea`.
The plan retains controlling entry/field locators and hashes. This task checks
encoded metadata and its temporal use; no new page inspection, date adjudication,
source fetch, registry change or prepared evidence-packet update occurs. No
source-additions entry is needed. All earlier evidence, model inputs, authorizations,
numerical results and the 1813 diagnostic remain unchanged. Wider opening work,
the closed appointment branch and unscored extraction-review calibration stay
parked. No second-opinion prompt, separate review or subagent ran.

## Napoleonic temporal probability-correction run v1, 2026-10-20

The owner accepted **“Execute the exact frozen temporal probability-correction
proposal”**, replying **“Sounds good, go ahead.”** The new
[actual authorization](../data/napoleonic/temporal-calibration-v1/owner-run-authorization.json)
binds proposal SHA-256
`b6b58138ba1b396160a0d9185e18a3b756f83788fb89da5f3431000a9d84b5f7`,
the exact command and development-only scope. Its own SHA-256 is
`e4b3faa644689e135aab8893114533fb83d0f9c02b5ea79eb8cb02ba66e7caae`.
The primary executed that command once, using CPython 3.14.7. The runner
checked authorization before outcome access and fitting and refuses to
overwrite an existing result path. The earlier preparation-only scope, protocol, design,
plan and proposal remain unchanged records of that earlier task.

The immutable [raw result](../artifacts/napoleonic-temporal-calibration-run-v1.json)
has SHA-256
`39213035280b48ffa6ef10031ba6631715dba58b6bdcb0d95e034e17585067a2`.
It retains all four fixed populations, six models, complete annual role
assignments, parameters/offset score equations, predictions, calibration bins,
year/group scores, paired losses, concentration and the fixed decision. The
[report](research/napoleonic-temporal-calibration-run-v1.md) is primary-verified;
there was no separate review.

**The correction fails the fixed exploratory continuation rule.** Main
1808–1812 coverage remains **115/141 entries**, five years/seven source groups,
with 26 exclusions. Battle-weighted corrected log loss is **0.663652398** versus
**0.632990740** for expanding force; Brier is **0.234834355** versus
**0.223525340**. Equal-campaign scores worsen too: log loss **0.638446083**
versus **0.623784780**, Brier **0.224998624** versus **0.220290107**. Against
the same uncorrected base, battle scores worsen; the tiny equal-campaign
log-loss improvement is accompanied by worse Brier, so that comparison also
fails. Improvements against the prior comparators and equal odds are retained,
but do not satisfy a rule requiring success against every comparator.

Only **1810 and 1811 improve against expanding force (2/5 years, required ≥3)**.
The unqualified-total sensitivity has **103/141 main entries** and worsens
against expanding force under both scores/weightings: battle log loss
**0.684243174** versus **0.653678666**, Brier **0.242120839** versus
**0.232353626**. The printed-indecisive exclusion remains a no-op; removing
one non-combat warmup row changes subsequent fits without rescuing the result.
All six failed aggregate comparisons and all six satisfied comparisons remain
in the decision record. No population or model is selected after execution.

The reused secondary **1813 region remains 37/64 entries**. Its primary
corrected log loss improves to **0.601048725** from **0.691121738** for expanding
force, and Brier to **0.207721280** from **0.251056881**. These favorable scores
cannot enter or rescue the continuation decision. The unqualified secondary
has **30/64 entries**. The 68-entry warmup has no outer score, including its
42 primary-eligible entries. Every region/exclusion remains visible. All
**52 final entries stay numerically unused**, including no calibration,
selection or scoring. The two development operations ending in 1814 keep
their frozen start-cohort IDs; no reserved entry is reclassified.

The 24 scorable population/year folds performed **72 parameter fits**:
48 force fits and 24 offsets. Deliberate repeated blocks and the indecisive
no-op remain repeated fit calls, not independent replications. There are
**589 population-entry prediction rows / 3,534 probability values**; entries
repeat across sensitivities. Within each fold the offset preserves base
ordering. The primary correction improves log loss in three of seven main
source groups and worsens in four. Against expanding force, the largest one,
five and ten absolute main paired differences carry **3.53%, 13.54%, 24.86%**
of the **15.383860** absolute-difference total. The denominator retains gains
and losses without cancellation and assigns no command credit.

The new [saved-result verifier](../generalship/napoleonic_temporal_calibration_report.py)
performs no fitting. A second arithmetic implementation checks all **36 annual
role assignments**, using every member for group completion and earliest
calibration start; all **48 force and 24 offset score equations**; every
prediction; **80 summaries / 1,632 score values / 4,800 calibration bins**;
**2,945 paired case contributions**, every concentration record and the fixed
continuation decision. Maximum absolute force score-equation residual is
`3.277378368693462e-13`; offset residual is `8.49364356625415e-10`, within the
fixed tolerances of 1e-7 and 1e-9. Saved arithmetic tolerance is 2e-12.
These observed residuals are from the CPython 3.14.7 primary check; the durable
verification record retains checked counts/tolerances rather than residual
last bits that can differ across Python versions and math libraries.
The verifier matches **141 original 1813 prediction rows** across all four
populations without refitting. The new equal-campaign secondary summary
weights the two original source groups, while the old forward report used
one held-out year; that weight difference is explicit.

All **21 focused tests passed**, including eight new saved-result tests.
They reject changed time roles/training contamination, force/offset parameters,
probabilities, both weighted scores, empty-bin zero substitution, paired losses,
concentration and a relabelled decision. They verify that neither fitter nor
the historical runner's outcome loader is called during saved verification,
and that arbitrary secondary scores cannot change the separate decision
recomputation. Historical refits during verification remain zero. Tests use
constructed fits only; the new tests inspect saved results without fitting.

The six existing convention passages were rechecked against the unchanged
transcription and three pinned images, printed pp. 45–47. Source ID remains
`bodart-1908-transcription-v1`, raw SHA-256
`bf12437b6d19226ce127ce5d81e59d20358a5b1999ffe00f5ac6a8f8c20ef986`;
the existing context retains exact locators, quotes and image hashes. The
scope/measurement/label limits remain: compiler selection, strength-dependent
winner coding, rounded or qualified totals, missing pairs, uncertain force
clock/population, retrospective date availability and familiar development
outcomes. Five main years/seven groups, repeated blocks, overlapping training
and one compiler family limit replication. No significance or confidence claim
is made. No new source, date adjudication, registry change or dossier/packet
evidence change occurs, so no source-additions entry or packet update is needed.

**Disposition:** retain the uncorrected descriptive baseline and close this
correction branch. Failure does not trigger another correction/window search,
final-set evaluation, commander rating or wider historical extraction. No
feature is admitted or tactical/campaign effect estimated. All earlier evidence,
numerical records and final reservations are preserved; the stopped appointment
branch, paused opening work and prepared/unscored extraction-review sample remain
unchanged. No second-opinion prompt, separate review or subagent ran.

All **413 tests passed** (267.576 seconds), and final full `make check` and
`make reproduce` exited successfully. The final 21 focused tests passed after
the verification-record portability fix. Reproduction uses only the frozen
metadata planner and saved-result verifier for this job; it does not fit the
historical correction again. The generated report's scores, coverage, decision,
limits and eight relative links were inspected.

The preservation audit covers **8,055 prior tracked files**. Only Makefile,
README, roadmap, this log and the receipt change among them; six new files
contain the authorization, immutable result, report, verification, verifier
and tests. All **1,173 prior receipt input hashes**, **5,667 source bindings**
and **20 output hashes** are unchanged. The receipt now has **1,175 inputs**,
adding only the actual run authorization and saved-result verifier module.
The earlier dataset, source snapshots, dossiers, prepared packets, proposals,
executing code, numerical runs and diagnostic all retain their bytes.

## 1805 loss-measurement feasibility pilot v1, 2026-10-20

The owner accepted the bounded recommendation to audit all **22 entries of
`third-coalition 1805`** using existing pinned passages, preserve loss categories,
missingness and disputes, and end with one go/no-go decision on a comparable
loss-based outcome. The verbatim reply was **“Sounds good, go ahead.”** The
new [scope](../data/napoleonic/loss-pilot-v1/scope.json) records that actual
authorization and the exact existing development IDs. The scope and
[protocol](../data/napoleonic/loss-pilot-v1/protocol.json) were written before
the complete loss extraction. No historical fit, final-set numerical use,
new source fetch or broader extraction is authorized. One controlling source
family, `bodart-kriegs-lexikon-1908`, is used for numerical extraction.

The primary inspected all **eight entry images, printed pp. 363–370**, and
**three convention images, pp. 45–47**. The new
[source record](../data/napoleonic/loss-pilot-v1/observations.json) retains
**72 entry/footnote passages**, **seven convention passages**, exact locators,
source metadata hashes, image IDs/hashes and **140 typed quantities**. This is
primary verification, not a separate historical review. Copies and page images
remain one family. All 22 entries / 44 A/B sides are retained, including the
nine sides with no numerical personnel-loss observation.

**Decision: no-go for one common loss-based grade across the complete group.**
The [report](research/napoleonic-1805-loss-feasibility-v1.md) and
[measurement JSON](../artifacts/napoleonic-1805-loss-pilot-v1.json) distinguish
source presence from comparable measurement:

| All-ranks component | Sides with a figure / 44 | Paired entries / 22 |
| --- | ---: | ---: |
| Separate killed | 0 | 0 |
| Separate wounded | 0 | 0 |
| Combined killed and wounded | 16 | 6 |
| Captured | 15 | 1 |
| Separate missing | 0 | 0 |
| Reported aggregate or unsplit personnel loss | 28 | 10 |

Some numerical personnel-loss observation exists on **35/44 sides** and on
both sides of **14/22 entries**. Missingness is asymmetric: **8/22 A sides**
and **1/22 B sides** have no numerical personnel-loss observation. A is France
and its allies, using the unchanged frozen side orientation. These are source
coverage counts, not zero historical casualties or an error-rate estimate.
Combined killed/wounded figures are never split. Detailed officer tables,
omitted from the existing raw transcription, are not all-ranks breakdowns;
their omission is explicit. Headline officer subsets are retained separately.

The six paired killed/wounded entries are `B363a`, `B363b`, `B365c`, `B367a`,
`B368c` and `B369c`. Only **Verona (`B365c`)** has numerical prisoner figures
and both printed killed/wounded-plus-prisoner aggregates with matching
source-declared composition. The ten co-reported total pairs otherwise mix
unspecified composition, blood losses, prisoner subsets and surrender/status
claims. Complete coverage with one shared definition is absent; no arbitrary
sample-size threshold substitutes for that requirement.

The images support three narrative captivity observations: Memmingen's 6,000,
Ulm's 24,000 and Trochtelfingen's 1,700 refer to explicitly named populations
entering captivity. They are source-local co-reference observations, not fills
of the old frame's loss columns. Ulm separately permits conditional officer
return and reports French blockade/bombardment losses over 12–17 October.
Dornbirn's named 4,000 may withdraw freely to Bohemia under a one-year
non-service condition; that strength is not coded as a prisoner loss or proof
of later compliance. Castelfranco retains its fighting-plus-capitulation scope.

Nested quantities stay separate. Hollabrunn's 1,800 prisoners are within its
approximately 3,000 personnel-loss total; no 4,800 total or inferred 1,200
killed/wounded count is created. The Austerlitz 6,000 Austrian losses are within
the 36,000 coalition total, with their own 16,000 Austrian strength denominator.
Officer subsets, guns, flags/eagles, ammunition wagons and horses are not
added into all-ranks losses. **Ten printed personnel sums reconcile**, but
source arithmetic does not prove historically unique people.

All **19 printed personnel-percentage observations** are retained beside
their count arithmetic. The original images confirm, among others:

- Haslach: 1,500 losses / 6,000 strength gives **25%**, while the source prints **32%**.
- Dürnstein: 6,600 / 8,000 gives **82.5%**, while the source prints **88%**.
- Caldiero: 8,000 / 46,000 gives **17.391304%**, while the source prints **18.4%**.

Both printed counts and percentages remain unchanged. Small residuals are not
automatically labelled errors; rounding and alternative unstated denominators
remain possible explanations, not established repairs. For Dürnstein's
arithmetic only, this pilot records the explicit 25,000 / 8,000 strength-table
row with its own citation. The older benchmark selected no denominator for
that entry. Its dataset, frame extracts, eligibility and results are preserved;
the new source-local denominator is not admitted as a predictor or silently
installed into any frozen input. No missing casualty count is inferred from
a percentage.

All 22 existing dossiers are linked by SHA-256, with their outcome-claim IDs
and statuses retained. The three existing disputed outcome pointers are
`B363c/side-a-victory-claim`, `B364a/date-of-captures` and `B367a/koch-indecisive`.
Their underlying non-Bodart passages were **not re-inspected in this pilot**;
they remain unreconciled prior records, not new source-verified alternatives
or silently resolved disputes. No dossier or prepared packet evidence changed.

The [companion notebook](research/napoleonic-1805-loss-audit-v1.ipynb) executes
four code cells top to bottom using only the Python standard library. It
recomputes the principal coverage, preserves unknowns/subsets and independently
rechecks the 19 percentage calculations. All saved stdout outputs match a
fresh execution. Notebook-format fields were validated directly because
optional `nbformat`, `nbclient` and `nbconvert` are absent; no dependency was
installed. A static HTML preview generated from the saved notebook was inspected
in the in-app browser: summary, source/assumption text, counts, component table
and arithmetic examples are readable. Tables are used because exact definitions
and denominators matter here; a chart would not add information to this small audit.

All **ten focused tests passed**. They cover complete membership and quantities,
refusal of changed frozen records or a reserved-final ID, literal/value and unit
checks, wrong-entry/source-side anchors, unknown versus an explicit zero fixture,
combined-category preservation, nested subsets, the distinction between
capitulation and explicit captivity, direct denominator side assignment, and
the notebook's format/saved outputs/top-to-bottom execution. Patching the model
fitters and outcome loader confirms that this audit invokes none of them.

Full `make check` passed: **423 tests in 270.019 seconds**, followed by all
repository data-contract and generated-report checks. `make reproduce` completed
successfully. A final preservation audit compared all **8,061 prior tracked
files**: only the Makefile, README, roadmap, research log and build receipt
changed, alongside eight new pilot files. All **1,175 prior input hashes**,
**5,667 source bindings** and **20 output hashes** are unchanged. The receipt
adds only the pilot scope, protocol, observations and audit module (1,179 inputs
now). All **76 local report links** resolve; `git diff --check` passed.

The raw source remains `bodart-1908-transcription-v1`, SHA-256
`bf12437b6d19226ce127ce5d81e59d20358a5b1999ffe00f5ac6a8f8c20ef986`.
The new source-local observation record has SHA-256
`6aab931bff48695c71e4d2a9ef4e52d56e5e081a97494afaadd15f2b5cc776b8`.
No source was added or fetched, so no source-additions entry is needed.
Source selection, rounded and qualified totals, uncertain clock/population,
strength-dependent winner coding and one compiler family remain limitations.
This single complete group does not establish feasibility or coverage across
all 273 development entries. Attrition alone supplies no strategic value,
readiness, objective achievement, causal command credit or campaign contribution.

**Stop here:** retain the source-local component table and the no-go result.
No common scalar grade, historical model, new admitted input, final-set use,
new source search or wider extraction follows automatically. All 52 final
entries remain reserved. The failed probability-correction branch, stopped
appointment work, paused opening research and prepared/unscored extraction-review
sample are unchanged. No second-opinion prompt, separate review or subagent ran.

## Naples objective-and-result pilot v1, 2026-10-20

Completed the owner's accepted bounded next step: an objective/result pilot on
all four engagements in frozen `third-coalition 1806` (Campo Tenese, Maida,
Gaëta and Amantea), using existing pinned sources. The complete group/eight sides
was fixed before the completed encoding. Amantea retains December 1806–February
1807; this source group is neither one appointment nor a corpus-wide yield sample.
The [scope](../data/napoleonic/objective-pilot-v1/scope.json) and
[protocol](../data/napoleonic/objective-pilot-v1/protocol.json) preserve the
accepted request, prior commit and exact input bindings.

The [source-linked table and feasibility decision](research/napoleonic-naples-objective-pilot-v1.md)
retain **19 source-qualified propositions** from **39 adopted passages**, checked
against **26 existing pinned images** and four existing author families (Koch,
Damas, Bunbury and Colletta). Every adopted quotation has a section character
range, locator, raw/metadata hashes and image hashes where applicable. Each entry
uses at most two narrative families plus its frozen Bodart frame context; no
source was fetched or registered. Six adopted passages remain OCR-only, with
that limitation visible. The source-additions log needs no new entry.

All **eight prior objective claims and 49 citation indices** remain accounted for:
22 cite an adopted excerpt or containing context; 27 remain prior-reference-only
pointers. Those pointers are not new verified propositions or resolved disputes.
No dossier, raw transcription, source metadata, existing packet or prior pilot
record was changed. Purpose-specific encoding refines how the existing claims
can be used; it does not silently revise their frozen statuses.

The table separates prescribed action, intended effect, broader goal, expected
consequence, retrospective commentary and inferred disposition. For **7/8 sides**,
a source reports intent before the relevant action; **1/8** retains only an inferred
disposition. Gaëta B also has a distinct later council intention; its early refusal,
the general royal/regency command and the late council stay separate. None of the adopted objectives has a supplied, contemporaneously
dated pre-action document (**0/8**). This is an inspected-evidence finding, not a
claim that such documents never existed; retrospective source accounts can still
support descriptive history. A reported event date does not date its recording
or prove what a commander knew. Eight of 19 success criteria remain null.

Material findings and retained limits:

- **Campo Tenese:** Koch's council directive supports an ordered attack, not by
  itself destruction of the entire corps or conquest of Calabria. His next-day
  pursuit aim remains later than the battle's prior purpose. Damas's plan to
  hold while joining the wings is separate from measured delay. His p. 396
  account reports some joining and an advanced guard not joining; no complete
  junction or no-junction replacement is made. Two quotations from the existing
  full OCR selection were checked against the existing image because the old
  figure transcription omits that paragraph. His later inch-by-inch judgment
  remains commentary, not a documented prior mandate.
- **Maida:** the reported advance, intended camp/flank maneuver, expectation of
  retreat to Catanzaro, general insurrection and relief of Gaëta remain distinct.
  The reported retreat is a qualified directional match, with no verified arrival
  time or attributed causal effect. Movement from the camp prevents a battlefield
  victory from proving the exact intended geometry. The later Gaëta agreement
  and occupation do not show the anticipated relief through abandonment. This
  cross-entry reference is not another battle weight or campaign credit.
- **Gaëta:** a purpose to take the place can be linked to reported surrender on
  18 July and entry on 19 July, with distinct source-qualified events. The printed
  translated capitulation's dateline is an outcome document, not a prior objective
  or appointment date. Its embarkation/non-service terms do not establish later
  compliance or permanent destruction. Speed and redeployment remain unestablished
  as mission achievements. The late council's OCR duration `dix4iait jours*` has no
  allowed pinned p. 243 facsimile; the literal is retained and its numeric duration
  stays null. No deadline or automatic failure is invented. Colletta's early
  higher-command refusal and Koch's speculative origin explanation stay separate;
  Hotz/Storz and exclusive whole-siege command are not reconciled.
- **Amantea:** the renewed attack dispositions and reported capitulation support
  a local capture component. Earlier attempts, the 18 December investment and
  later siege clocks stay distinct. Koch's 33 days and Colletta's 40 excluding
  the first assault are not averaged or made an efficiency denominator. Capture
  does not prove regional pacification: a necessary-condition rationale is not
  sufficiency. The defenders' fidelity language and resistance supply no adopted
  prior operational mandate, deadline or relief criterion; that side remains in
  the denominator with an inferred disposition.

**Decision:** retain the descriptive objective/result components and explicit
gaps. These sources do not defend a common numerical outcome grade, value scale
or aggregation across these different tasks and windows. The relation labels
are not ordinal scores or a tally of successes; unknown is not failure. Local
results do not identify campaign contribution or a commander's causal share.

The [companion audit notebook](research/napoleonic-naples-objective-audit-v1.ipynb)
executes four code cells top to bottom using the standard library. It independently
recounts the eight side keys, provenance/criterion coverage and relation categories,
and checks the material partial/unknown cases. Saved stdout outputs match fresh
execution. Notebook-format fields were validated directly: optional `nbformat`,
`nbclient` and `nbconvert` are absent, and no package was installed. A static HTML
preview generated from the saved notebook was inspected in the in-app browser;
summary, data/scope notes, coverage, criterion table, partial-result checks and
takeaways are readable. Exact tables suit this qualitative, explicitly table-scoped
pilot; no meaningful numeric trend or ordered outcome chart is supplied.

Primary verification corrected the initial timing summary: Colletta's existing
context reports early defensive preparation/refusal and a general royal instruction
to the regency. These now remain separate from the late council purpose. No new
source or historical appointment decision was required.

The ten focused tests check complete scope/side denominators; changed frozen bytes;
source range/metadata/image bindings; prevention of fabricated pre-action documents,
scores, normalized durations and criteria; commentary/resistance distinctions; all
prior-citation dispositions; duplicate/cross-final references; the material partial
cases; and notebook format, input hashes, saved outputs and fresh execution. Model
fitters and outcome-loading functions are patched to confirm they are not invoked.

Full `make check` passed: **433 tests in 248.448 seconds**, followed by all
repository source/data-contract and generated-report checks. `make reproduce`
completed successfully. A preservation audit compared all **8,069 prior tracked
files**: only the Makefile, README, roadmap, research log and build receipt
changed, alongside eight new pilot files. All **1,179 prior input hashes**,
**5,667 source bindings** and **20 output hashes** are unchanged. The receipt
adds only the pilot scope, protocol, observations and audit module (1,183 inputs
now). All **37 local file links** and **64 internal passage links** in the report
resolve. `git diff --check` passed.

The final observation SHA-256 is
`eed95ce2214a9aaca05c01a3817980da38bcfa6b4a15ae6d3b2e70d7faf8ce72`.

**Stop here.** No source search, broader extraction, common scalar/ordinal grade,
feature admission, historical fit or final-set evaluation follows automatically.
All 52 final entries remain reserved. The earlier loss, strict-opening, identity,
appointment/window and failed probability-correction records keep their dispositions.
The work is primary-verified; no subagent, separate review, second-opinion prompt
or calibration scoring ran.

## Napoleonic outcome evidence views, 2026-10-20

The owner accepted adding both completed outcome pilots to the explorer, bounded
to the existing records and ending with browser verification and publication.
`generalship/napoleonic_outcomes.py` adds **29 pages**, bringing the static site
to **1,308 HTML pages**: an outcome index, separate loss and objective indexes,
22 loss-entry views and four Naples objective/result views. The Napoleonic
overview, both covered campaign pages and all 26 covered dossiers link to the
views. Each entry links back to its dossier; the Naples entries also link to
their existing measurement comparison. Other dossiers do not acquire pilot coverage.

The 1805 view retains **22 entries / 44 sides and 140 quantities**. Some numerical
personnel-loss evidence covers **35/44 sides and 14/22 pairs**; combined
killed/wounded figures cover **6/22 pairs**, prisoners **1/22**, with matching
source-declared killed/wounded-plus-prisoner totals on both sides in **1/22**.
The all-ranks category table keeps all denominators, including the zero coverage
of separate killed, wounded and missing counts. Officer/national subsets,
equipment, approximate qualifiers, printed source columns, time/population notes,
surrender/release terms and printed-percentage discrepancies remain distinct.
Missing loss figures are unknown, not zero. Printed sums keep their observation
links and limits; the three prior disputed outcome claims remain dossier pointers,
not re-adjudicated evidence.

The Naples view retains **four entries / eight sides and 19 propositions**.
Intention, recording provenance, statement kind, scope, criterion, reported
result, result window and limits are displayed separately. **Eight criteria
remain unknown**, and **six of 39 adopted passages remain OCR-only**. Gaëta's
early refusal and later council intention stay separate, including the garbled
duration with no normalized deadline. Amantea B retains an inferred disposition.
The eight prior objective claims and 49 citation dispositions remain inspectable;
prior-reference-only pointers are not new verified propositions. Cross-entry
result references do not add battle weights. The 1805 and Naples groups do not
overlap and their different components are not merged into one outcome measure.

Primary verification:

- **20 focused site tests passed**, including six new tests for exact pilot
  membership/navigation, all quantities and propositions, category denominators,
  unknowns/subsets/conditions, arithmetic/dispute pointers, evidence roles,
  passage/image/hash links and prior-citation dispositions. The all-site internal
  link and fragment check passes.
- Full `make check` passed, including **439 tests in 265.451 seconds** and all
  source/data-contract and generated-report checks. `make reproduce` succeeded.
  All 77 distinct commit-bound repository targets in the outcome pages exist locally.
  The receipt retains **5,667 source bindings and all 20 prior output hashes**;
  1,182 of 1,183 prior input hashes are unchanged. Only the existing Napoleonic
  site module changes, with the outcome renderer added (1,184 inputs now).
  The generated pilot decisions and earlier failed temporal-correction report
  were inspected and retain their results. Only the renderer/navigation, six
  site tests, README, roadmap, this log and build receipt change. `git diff --check` passed.
- All **118 distinct stored passages** (72 loss entry/footnotes, seven source
  conventions and 39 objective passages) were read and checked for exact presence
  in their pinned text sections. Their **30 text sources and 37 linked image
  bindings** retain their registered raw hashes. This checks faithful presentation
  of existing evidence, not new image transcription or historical adjudication.
- Browser plugin/skill was unavailable. Existing bundled Playwright with installed
  **Chrome 155.0.8059.85** verified **72 screen states** at **1280×900 and 390×844**,
  including all 29 new pages at both sizes and one mobile dark-mode state. The
  interaction flow was overview → pilot → entry → exact passage → expanded hashes
  → source registry; campaign/dossier returns, the Haslach percentage discrepancy,
  conditional free withdrawal, Gaëta's OCR-only criterion, Amantea's inferred
  disposition and cross-entry references were also exercised. No blank page,
  framework overlay, document overflow, console warning/error or page error was
  found. Eight screenshots were visually inspected. QA scripts, screenshots and
  logs remain outside the repository; browser coverage is Chrome.

Both pilots keep their stopping decisions. These source-qualified descriptions
support no common numerical grade, new model input, historical fit or commander
credit. No raw input, source metadata, dossier, prepared packet or prior pilot/run
record is revised; no source addition or evidence migration is needed. All 52
reserved-final entries remain unused numerically. Calibration stays prepared and
unscored. No subagent, separate reviewer or second-opinion prompt ran.

## Napoleonic 1805 context-code admission audit, 2026-10-20

The owner accepted a bounded audit of attacker posture and fortification across
all 22 frozen `third-coalition 1805` engagements, using existing pinned sources,
with exact proposed-use counts and a go/no-go decision before preparing an
experiment. The scope, original claim/source snapshot and protocol were fixed
before semantic assessment at base commit `e8612ffbefa123d18a22d924fcbeeae8bab81f40`.
The [report](research/napoleonic-1805-context-admission-v1.md),
[artifact](../artifacts/napoleonic-1805-context-admission-v1.json) and
[executed notebook](research/napoleonic-1805-context-admission-audit-v1.ipynb)
retain the complete group and all alternatives.

The proposed profile is retrospective prediction immediately before first hostile
contact belonging to the frozen entry, including outposts. Source-relative ordering
can suffice without an exact clock; neither an old null replacement timestamp nor
a later publication date is itself a reason to exclude. Works beyond the first
outpost hit can qualify if they were already held within the reported engagement
positions. A charge may be hostile contact without shots; Parsdorf remains blocked
because the preceding pursuit may belong to the same action, not because its
battalion reportedly surrendered without a blow.

| Unit | Eligible candidate | Blocked | Excluded | Total |
| --- | ---: | ---: | ---: | ---: |
| Posture fields | 0 | 0 | 22 | 22 |
| Fortification fields | 6 | 16 | 0 | 22 |
| Original source claims | 6 | 20 | 25 | 51 |

**No-go for preparing the unchanged joint experiment: zero complete two-field
rows.** All 24 realized-posture claims describe action during the engagement,
not unchanged pre-contact intent. This is a variable/use mismatch, not a claim
that prior intentions cannot be researched. The other excluded claim is
Schönhals's later occupation of Schloss St Sigmund at Mariazell; another unknown
alternative keeps the whole fortification field blocked. Alternatives and
repeated citations are not extra rows, votes or scenario weights.

The six fortification candidates are Neresheim (`none_named`), Verona
(`both_fortified`), Caldiero (`B_fortified`), Scharnitz (`B_fortified`), Austerlitz
(`A_fortified`) and Steken (`none_named`). These are source-qualified named-work
categories. `none_named` means no works named in inspected descriptions of both
initial positions; it never supplies physical absence or two zero indicators.
Positive categories likewise do not establish the other side's absence or the
proportion of the force protected. Caldiero's already-held line and Austerlitz's
Santon qualify before initial contact elsewhere. Scharnitz's 4/5 November and
Verona's 17/18 October alternatives are retained. Hohenems construction before
contact is not mislabelled late: Dornbirn remains blocked for position/operation
scope and the alternative main-body location. Sources and coding can remain
historically wrong despite exact quotations.

The primary agent inspected **405 prior citation occurrences / 374 distinct
citation objects**, plus **five existing-source context excerpts**. All **91 text
sources and 77 associated image records** retain exact raw and complete metadata
hashes. **Ten images were visually re-inspected** here; other facsimiles are
byte-bound earlier records, not new visual checks. The 379 passage records retain
source IDs, section/locator, exact quote/range, raw/metadata SHA-256, document-date
nulls and image bindings. Nine author/family groups across this campaign are not
nine independent witnesses per entry. Dependency notes, including the
Alombert/Krauss and Dürnstein source ancestry, remain explicit. No source vote,
reputation judgment or invented receipt time resolves a dispute.

The offline verifier checks the frozen records, complete group and claim keys,
source/metadata/image bytes, every prior citation index, passage ranges, document
dates, semantic use, missingness, alternatives and non-promotion. Fourteen new
focused tests pass, including material late-position, reporting-category,
source-dependence, reserved-final and no-fit cases. The notebook's four code cells
execute top to bottom using only the standard library, with saved outputs checked
by tests. A rendered HTML preview was checked in installed Chrome at 1280×900 and
390×844; four output blocks and code expansion work with no document overflow or
page errors. Desktop and mobile screenshots were visually inspected. All 144
local links in the source-linked report resolve.

Full `make check` passed: **453 tests in 262.315 seconds**, followed by all source,
data-contract and generated-report checks. `make reproduce` succeeded. All
**1,184 prior input hashes, 5,667 source bindings and 20 prior output hashes**
are unchanged; the receipt adds only the audit module and four records, for
1,189 inputs. The earlier failed temporal-correction result and stopped loss
and objective/result decisions were inspected and retained. A final focused
14-test run also passed after recording the notebook's actual Python 3.14.7
execution environment (minimum supported version remains 3.11).

This complete-group audit stops with its table and decision. It is not an
implemented production admission profile, adequate model sample or commander
effect. Any fortification-only design would need explicit reporting/missingness,
source/coding sensitivities, coextensive force/target rows and grouped evaluation
before a separately authorized fit. A planned-role variable needs its own
definition and evidence audit. Existing compiler strengths are not promoted to
opening forces. All physical-absence indicators, receipt/knowledge times and
commander credit remain null. No raw source, source metadata, original dossier,
prepared packet, prior pilot/run or frozen model input changes. No wider
extraction, source fetch, historical fit, feature admission or final-set use
follows. The work is primary-verified; calibration remains prepared and unscored,
and no subagent, separate reviewer or second-opinion prompt ran.

## Napoleonic surprise explorer, 2026-10-20

The owner clarified that Generalship is a project for fun and accepted building
an exploratory “which battles most defied troop numbers?” page instead of another
fortification coverage audit. The new page at `napoleonic/surprises.html` uses
only the saved primary campaign-held-out compiler-strength forecasts: **194
engagements in 13 groups**, from 273 development entries. The 79 exclusions remain
in the linked extract; all 52 final entries remain unscored.

Two views answer different questions. “Model surprises” orders by one minus the
saved estimate for the recorded winner, complementing the A-side probability when
B won. “Outnumbered victories” retains **54** winners with fewer compiler-reported
personnel and orders by opposing-to-winning total. Preßburg leads the first view;
Graz leads the second at 22,000 against 5,000 reported personnel (4.4:1). These are
faithful presentations of the existing records, not new historical adjudications
or commander scores.

The page adds battle/name search, campaign filters, pagination, a random battle
picker, copyable URL state, and source disclosures. Cards retain winner orientation,
reported headcounts, original strength labels and approximation flags, printed
commander names as context, saved model estimates and direct dossier strength/outcome
links. The Napoleonic overview, 13 covered campaign groups and 194 scored dossiers
link into the page. Percentages are rounded for display; ordering uses the saved
precision. The model's source-coding/selection limits and weak 1813 forward check
remain visible in the methods disclosure. No fitting, source fetch, new evidence,
feature admission or attribution runs.

The implementation uses standard-library Python to generate one HTML page and
small CSS/JavaScript assets. Ranked cards and proportional troop bars retain direct
text labels; the full 194-card list and native source disclosures work with
JavaScript disabled. Mobile search/filter fields collapse while the browse modes
and random picker stay visible. Dark mode, keyboard paths, reduced-motion scrolling,
URL reload/back/forward and selected-battle deep links are supported.

Primary verification includes four new data/orientation/integrity tests and two
site tests for exact membership, source labels and navigation; the all-site link
check now understands query strings. The browser flow is overview → surprise
view → filter/search → numbers/source → battle dossier → surprise view. Browser
plugin was not available; bundled Playwright with installed Chrome 155.0.8059.85
checked desktop 1280×1000 and mobile 390×844, dark mode and no-JavaScript behavior.
Screenshots and temporary QA scripts remain outside the repository. Source and
saved-run records are unchanged. The lighter exploratory approach is recorded in
the roadmap; the superseded fortification inventory is not queued.

All **459 tests passed in 280.159 seconds**, followed by the source/contract and
generated-report checks; `make reproduce` succeeded. The final site tests passed
22/22. Browser QA passed **19 states** with no document overflow, page errors or
console warnings/errors; desktop and mobile screenshots, including dark mode,
were visually inspected. The site now has **1,309 HTML pages**. All 5,667 source
bindings and 20 prior output hashes remain unchanged; only the two existing site
modules change in the old input receipt, with the surprise renderer added. No
research dossier, prepared packet, source record or saved prediction changes.


## 2026-10-20 — Civil War scoring comparison and faster project direction

The owner clarified that the aim is to test whether AI can improve on WAR-style ratings
of generals, and accepted a compact comparison using existing Civil War inputs rather
than more archival research or interface features. AGENTS.md, the methodology and current
roadmap now prioritize provisional comparisons, bulk source-linked tables and selective
research on consequential exceptions. The public README is reduced from 16,827 to 5,549 bytes.
Existing dossier and frozen-input contracts remain in place when applicable.

`make commander-comparison` writes `artifacts/commander-comparison-v1.{json,md}` from the
saved run-4 forecasts and responsibility ledger, offline, with no new fit. It compares
Arsht-style cumulative and per-battle residual scores with the saved shrunk commander
estimates. The same attribution rules apply to both: joint-command sides receive no
individual credit and the four nested records remain excluded. The comparison retains
all 384 cohort engagements in its coverage accounting, 301 scored battles in 108 groups,
120 battles with a modelled strength, all 313 saved commander records, and 91 provisional
within-side orders (49 Union, 42 Confederate). The 211 single-battle and 11 zero-battle
commanders receive no order; zero-battle estimates remain null. Battle-level residuals,
input hashes, raw means, model intervals and the original unsuccessful verdict are retained.

The result does not demonstrate a better ranking. Full-model held-out log loss is
0.650044 per battle versus 0.656313 for strength only, but 0.668521 versus 0.667838 with
equal campaign weighting. The saved simpler commander variant gives 0.644558 and 0.662931;
its campaign-bootstrap interval still spans no improvement. Both point orders put Grant
and Forrest first within their respective sides. Lee moves 7 to 19 and Rosecrans 8 to 20;
these are model-dependent descriptive changes, not verified skill differences. The original
Arsht notebook was re-inspected at its pinned commit (cells 159–167 and 196–198), with its
SHA-256 retained in the comparison and source audit. This adapts the scoring idea, not the
published scores. Both columns already use our AI-researched data, so the comparison does
not isolate the benefit of AI over Arsht's dataset. No new historical source is registered
or redistributed, no predictor is admitted, and no research packet or old model record changes.

Primary verification: five calculation/coverage/corruption tests and one site test were
added; all **465 tests passed in 250.372 seconds**, followed by the full `make check`
source/contract/generated-report checks. `make reproduce` succeeded. The 23 site tests
passed, including all internal links and anchors. With no Browser plugin exposed, bundled
Playwright and installed Chrome checked entry navigation, metric and order tables, all
91 commander links, a commander/evidence route, anchors, desktop/mobile overflow,
horizontal table scrolling, dark mode and no-JavaScript rendering. No console or page
errors occurred; screenshots were inspected and temporary QA files stay outside the repo.
The site has 1,310 pages. All 5,667 existing source bindings and all 20 prior output hashes
remain unchanged. The comparison is linked from the overview, commander index and results.


Final presentation correction: the saved `not_connected` flag was present in the
comparison JSON but initially absent from the rendered table. The 19 flagged commanders
now carry a visible dagger, with the exact same-side-peer meaning explained. The report
also states that orders across disconnected opponent-network components depend on shared
model priors. This changes the display only; the comparison JSON, all estimates, forecasts,
attribution, coverage and order positions are unchanged. The five comparison and 23 site
tests were rerun with assertions for the visible flags.


## 2026-10-20 — Direct whole-volume Bodart table (2026-10-21 UTC)

The owner chose independence from Arsht's work and accepted a direct expansion from
Bodart, instead of importing another project's dataset or code. README, AGENTS,
methodology and roadmap now record this direction. The older scoring comparison is
retained as historical work; exact reproduction of Arsht's project is no longer queued.

`make bodart-bulk` produces one source-linked CSV, metadata/check JSON and a report,
without model jobs or network access. The parser processes all 552 chronological
battle-description pages (49–600), stopping before recapitulations and appendices.
There are **1,682 detected entries**: 708 reuse the checked pp. 268–490 transcription,
and 974 are new OCR candidates. The table has 1,040 paired personnel readings, 1,381
paired printed commander strings, 121 naval entries and 70 unresolved year readings.
Names are source strings, not identities or automatic allocations of command credit.
These counts are detected-source coverage, not all historical battles or model eligibility.

The 12 new sources use a companion registry, `data/bodart/sources-v1.json`. Appending
to the main registry made the first reproduction attempt fail because older studies
pin that entire file. The main registry was restored byte-for-byte; the bulk checker
verifies its own additions, and the public Sources page combines them. Frozen scopes,
source records and study code are not rewritten to accommodate this new dataset.

The new losslessly compressed XML layout matches the original file's SHA-1 in our
previously pinned Internet Archive metadata. Physical word positions reconstruct table
columns even where XML lists an entire column before its labels. Only explicit personnel
totals are selected; equipment, components, losses, later-state survivors and different
engaged/available populations are not mechanically combined. The selected-force fields
remain source-description readings, not a new strict-opening measurement ledger.

The detector matches all 708 existing entry starts and counts per page. The vocabulary
was developed on these pages, so this is a development replay. Against 1,416 checked
personnel fields, the replay retains 831 agreements, 74 disagreements, 266 missing OCR
readings and 245 fields without a comparable checked value. The final table always uses
the existing checked transcription there. Austerlitz's OCR 66,000 versus checked 65,000
remains an explicit disagreement; it is not silently reconciled.

The primary inspected all 34 entry headers and selected personnel fields on 11 fixed
pages outside that transcription (49, 85, 124, 187, 200, 262, 516, 535, 570, 595, 600).
The sample combines endpoints with one seeded page in each of nine bands. It was also
used to refine extraction, not held out for a blind accuracy claim. Before image
corrections, the current parser has 43 matching personnel fields, two wrong values,
15 missing readings and eight non-comparable fields. Lagoulin's scan reads 20,000 /
24,000, while OCR reads 90,000 / 84,000. Corrections name only the checked fields, bind
new image IDs/hashes and retain initial/raw readings. Commander strings and historical
accuracy remain unverified; 940 new rows have no image-field check.

Bodart's pp. 45–47 conventions remain material: selected consequential/high-loss
engagements, rounded available forces, winner-left tables and winners assigned even
to some indecisive results. Overseas engagements occur within the named European wars.
The table is provisional; no new predictor, commander rating, cohort migration or
historical fit is authorized or performed. Existing frozen inputs, reserved-final
entries, research packets and saved model records remain intact. The report is
published as one site page with exact CSV/JSON downloads; no per-entry dossiers are added.


Primary verification: seven extraction/provenance tests and one site test were added.
All **473 tests passed in 254.418 seconds**, followed by every offline `make check`
source/contract/generated-report check. `make reproduce` succeeded after isolating the
new source registry. The existing development table still yields 194 paired rows out
of 273; all 5,667 main source records, frozen cohorts, dossier/packet bytes and saved
model outputs remain unchanged. Only the new module and site code change the old receipt.

With no Browser plugin exposed, bundled Playwright and installed Chrome verified home
and Results navigation, exact CSV/JSON/check-record download bytes, new source links,
desktop and mobile rendering, horizontal table scrolling, dark mode and no-JavaScript
use. No console/page errors or document overflow occurred. Screenshots were inspected;
QA scripts and images remain outside the repository. The site now has 1,311 HTML pages.

## 2026-10-21 — First broader provisional command-label ratings

The owner accepted the broader provisional ranking from our direct Bodart table.
This authorizes the separately defined descriptive experiment, not the earlier
opening/causal specification. The [design/admission](bodart-ratings-v1.md), complete
inclusion ledger, implementation and eight toy tests were pushed at
`ea022c1517aeea317f39a548fe1355d8b3201581` before the first fit. No Arsht input/code,
new source fetch, dossier predictor, subagent, separate review or second-opinion prompt
was used. The primary retained the old frozen records and all 52 reserved-final IDs.

The [saved run/report](../artifacts/bodart-ratings-v1.md) has **542/1,682 engagements**
from 1619–1904, **669 normalized printed labels**, **204 opponent components** and
**72 orders** for labels with at least three appearances. Component 1 has 178 labels
and 51 orders. The other 597 labels have no assigned order. The 1,140 excluded entries
retain explicit reasons; reasons overlap. The primary's pre-fit source check found
joint names without “und”; embedded ranks are now excluded conservatively, which
also omits some valid single names with nationality prefixes. Four entries sharing
the normalized `joubert` label were excluded for spanning more than 60 years.

The symmetric model adjusts for log personnel ratio and opposing label, with no
intercept and fixed Gaussian prior SDs 2 for force and 1 for labels. All fits converged;
the largest full/fold penalized gradient is below 1.84e-11. Its 28 decade-held-out folds
score the same 542 rows under every comparator:

| Model | Battle log loss | Equal-decade log loss | Battle Brier | Equal-decade Brier |
| --- | ---: | ---: | ---: | ---: |
| Equal odds | 0.693147 | 0.693147 | 0.250000 | 0.250000 |
| Force only | 0.663196 | 0.719430 | 0.234880 | 0.261950 |
| Force + command labels | 0.638346 | 0.701488 | 0.223695 | 0.253022 |

Command labels improve the force-only point scores under both weightings, while the
equal-decade score still loses to equal odds. This is a development diagnostic, not a
forward test, complete-campaign holdout, proof of personal skill or isolated AI benefit.
Only 39 forecasts have both labels seen in training, 183 have one, and 320 have neither.

Napoleon I leads the largest component, with Bonaparte still a separate source label;
both orders are unchanged under prior SD 0.5 and 2. Most intervals overlap broadly.
Suchet's order changes from 28 to 13/42 under those fixed priors, illustrating sensitivity
rather than a settled personal ranking. Approximate marginal 95% intervals use inverse
Hessian solves checked against dense Cholesky on toy data; they omit source, identity,
army, campaign and model uncertainty. There is no cross-component ranking or causal WAR.

Included source status is **346 existing image-checked entries, eight OCR candidates
with scoped field checks and 188 unchecked OCR candidates**. Both personnel fields are
checked in **354/542** engagements. The fixed checked-personnel sensitivity has 351
labels and 61 orders, on a different cohort; it is not an equal-coverage accuracy test.
OCR years can change decade assignments. Nobility/geographic variants, aliases, spelling
fragmentation and homonyms remain explicit limits rather than invented identities.

The next useful bounded task is a source-backed alias map for repeated labels in the
largest component, measuring exposure/connectivity changes before a versioned rerun.
No new general audit or per-entry dossier series is queued.

Primary verification: **486 tests passed in 259.437 seconds**, followed by every
offline `make check` source/contract/report check. `make reproduce` passed; the new
historical job was not rerun. A separate Python 3.12 saved-result check also passed.
All 5,667 original source hashes and all 20 original receipt output hashes remain
unchanged. The saved-run tests reject training/holdout overlap, prediction changes and
bound-input changes; the ordinary path is explicitly tested with fitting/network blocked.

With the Browser plugin absent, bundled Playwright and installed Chrome checked the
1,313-page site: result/design navigation, exact bytes of four downloads, all 19 report
tables, desktop 1280×1000 and mobile 390×844, mobile table scrolling, dark mode and
JavaScript-disabled access. No document overflow, console warning/error or page error
occurred. Desktop/mobile screenshots were inspected and kept outside the repository.
The CI workflow runs the fast saved-result verifier before the full Python 3.11/3.14
suite so platform-specific failures are visible promptly.

## 2026-10-21 — Eight source-backed alias groups and a paired rerun

The owner accepted the small name cleanup followed by the same model. The
[v2 contract](bodart-ratings-v2.md) fixes the eight groups and exact 542-row/fold
comparison before fitting. No new dossier, secondary review, subagent, second-opinion
prompt or imported ranking/data was used. This batch admits scoped compiler co-reference
only; it does not resolve command responsibility or the opening/causal specification.

The primary inspected eight retained Bodart index images (pp.920,929,933–935,939,947,954)
and transcribed nine selected passages. The companion registry adds 16 source records;
the main and bulk registries remain byte-identical. The public site combines 5,695
records from those registries. Index evidence explicitly redirects Bonaparte/Napoleon
to Napoleon I and groups the Wellesley/Wellington battle pages. It also supports Karl,
Melas, Koburg, Gouvion Saint-Cyr, Bennigsen and Kray variants. Karl's p.312 and Melas's
p.355 index omissions remain recorded, and Marquis-Wellesley titles remain uncorrected.
The map follows same scoped literals where those page references are omitted, rather
than claiming a complete or historically infallible index.

The eight groups contain 22 old labels and **111 side appearances**, of which **46**
receive a different canonical key. Twelve rows reverse A/B orientation; forces swap,
the log force ratio changes sign and the binary outcome is complemented. All original
raw strings, forces, years, outcomes, source locators and row IDs remain intact in the
parent. All 52 final IDs remain excluded; no previously excluded entry is rescued.

The [rerun](../artifacts/bodart-ratings-v2.md) has **655 labels / 68 orders / 201 opponent
components**, versus 669 / 72 / 204. The largest component has 176 labels and 48 orders,
versus 178 and 51. Counts fall as duplicates merge, while three old components connect.
Napoleon I now has 38 included engagements, Wellington 10 and Gouvion Saint-Cyr 10;
they occupy the first three orders in the largest component. These are model associations,
not validation by familiar reputations. Most conditional intervals overlap broadly.

| Model | Battle log loss | Equal-decade log loss | Battle Brier | Equal-decade Brier |
| --- | ---: | ---: | ---: | ---: |
| Equal odds | 0.693147 | 0.693147 | 0.250000 | 0.250000 |
| Force only | 0.663196 | 0.719430 | 0.234880 | 0.261950 |
| Original labels | 0.638346 | 0.701488 | 0.223695 | 0.253022 |
| Consolidated labels | 0.618308 | 0.696562 | 0.215952 | 0.251044 |

The same 28 decade folds and 542 predictions improve point scores, but equal-decade
loss still exceeds equal odds. Grouping changes both exposure and partial pooling;
these differences do not prove correct personal ranks or isolate AI's contribution.
Held-out label availability changes from 39/183/320 with both/one/neither label seen
to 54/181/307. No setting, prior, alias or selection rule was tuned after this result.

The frozen v1 solver/code is reused unchanged. Full/fold maximum penalized gradient
is below 1.84e-11. The fixed personnel-checked sensitivity still has **354 rows**, now
337 labels and 57 orders. Napoleon/Wellington remain first/second under both fixed
prior sensitivities. Other sparse orders remain sensitive. Original v1 files, all
5,667 original source hashes and all 20 old receipt output hashes remain unchanged.

The batch stops here. The next proposed extension uses the existing bulk table for a
compact Seven Years' War comparison; 19 current rows fall in 1756–1763, without claiming
complete war coverage. Additional identity candidates and deeper adjudication are deferred.

Primary verification: **494 tests passed in 276.857 seconds**, followed by every
offline `make check` source/contract/report check. `make reproduce` and an additional
Python 3.12 saved-result verification passed. Seven focused alias tests cover exact
occurrences, retained omissions, source-byte changes, same-person opponent collisions,
orientation, comparator invariance and saved-run checks with fitting blocked. No
historical job is rerun by tests or reproduction. Existing packets/evidence are unchanged.

Bundled Playwright and installed Chrome (Browser plugin absent) verified the 1,315-page
site: home/Results/design/original-report navigation, leading ranked rows, four exact
downloads, source-registry entries, desktop 1280×1000/mobile 390×844, horizontal table
scrolling, dark mode and JavaScript-disabled access. No document overflow, console
warning/error or page error occurred. Screenshots were inspected and retained outside
the repository. The report preserves broad intervals, all source qualifiers and the
unsuccessful equal-decade comparison against equal odds.

## Seven Years' War compact comparison (`bodart-syw-v1`), 2026-12-06

Completed and primary-verified the standalone [Seven Years' War compact comparison](../artifacts/bodart-syw-v1.md)
on Bodart's *Siebenjähriger Krieg* section (printed pp. 214–249, 112 candidate entries, 59
single-field engagements). Fixed design (`docs/bodart-syw-v1.md`), companion source registry
(`data/bodart/syw-v1/sources.json`, 28 records), primary image checks (`image-checks.json`,
36 field engagements across all 20 `SCHLACHT` pages plus p. 238), five Bodart alphabetic-index
alias groups (`aliases.json`, pp. 921, 928, 933, 950; zero index omissions), prepared cohort
(`cohort.json`), implementation (`generalship/bodart_syw.py`) and offline unit tests
(`tests/test_bodart_syw.py`) were committed before running the single historical fit.

Admitted engagements increase from **19 unverified `bodart-ratings-v2` rows to 40** (32 primary
image-checked, 8 unchanged OCR candidates; 57 canonical labels in 20 connected opponent
components; 11 ordered labels with `≥ 2` appearances, 6 with `≥ 3`). Primary image inspection
fixed major OCR force-size reversals at Breslau (`90,000 → 30,000`), Krefeld (`81,000 → 31,000`),
Landeshut (`88,700 → 38,700`), Zorndorf (`88,000 → 33,000`), and Torgau (`68,000 → 66,000`),
lifting the fitted force slope `beta` from `1.104845` (unverified 19-row baseline) to `2.182361`
(`2.338597` on the 32 image-checked-only rows). Genuine joint commands (`BL220-016` Rossbach,
`BL232-001` Kunersdorf, `BL244-014` Vellinghausen) and Warburg's genuine missing winner commander
(`BL240-002`) remain transparently excluded, along with 16 unchecked OCR field entries on the other
13 pages.

On leave-one-year-out evaluation (7 folds, 1756–1762), force + command achieves **0.513290**
battle log loss (**0.171677** Brier) and **0.496896** year-weighted log loss (**0.163413** Brier),
improving on force-only (**0.567333** / **0.591144** log loss) and equal odds (**0.693147**).
Cold-label coverage is 4 rows with both labels seen, 17 with one seen, and 19 with neither seen.
Friedrich II (`6–2`, `8/8` checked, `theta = +1.112`, 95% CI `[-0.229, +2.452]`) leads Component 1
across all sensitivities (`prior_sd_0.5`, `prior_sd_2`, `image_checked_only`). All conditional
intervals span zero. Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final entries
remain unchanged. Primary-verified with `make reproduce` and `make check`.

## Bodart ratings v3 paired rerun (`bodart-ratings-v3`), 2026-12-06

Completed and primary-verified [Bodart ratings v3](../artifacts/bodart-ratings-v3.md) on the exact
same 542 engagements and 28 calendar-decade folds as v1 and v2. Fixed design (`docs/bodart-ratings-v3.md`),
companion source registry (`data/bodart/ratings-v3/sources.json`, 27 records), anomalous-force checks
(`force-checks.json`, 18 rows inspected, 9 corrected), 11 additional Bodart index alias groups
(`aliases.json`, 19 total with v2; three index omissions recorded in `index_unlisted_battle_ids`),
prepared cohort (`cohort.json`), implementation (`generalship/bodart_ratings_v3.py`) and offline unit
tests (`tests/test_bodart_ratings_v3.py`) were committed before running the single historical fit.

Checked force pairs rose from 354 to 372/542, estimated labels consolidated from 655 to 637,
provisional orders (`≥ 3` appearances) increased from 68 to 73, and opponent components tightened
from 201 to 189 (largest component 176→186). On the unchanged solver, paired held-out log loss
improved monotonically across v1 → v2 → v3 and **beat equal odds (`0.693147`) under both weightings
for the first time**: **0.614992** per battle (`0.214283` Brier) and **0.688337** equal-decade
(`0.247158` Brier), versus `0.662347` / `0.718457` for v3 force-only and `0.618308` / `0.696562`
for v2. Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final entries remain unchanged.
Primary-verified with `make reproduce` and `make check`.

## 1701–1714 Spanish Succession & Great Northern War compact comparison (`bodart-1701-1714-v1`), 2026-12-06

Completed and primary-verified [bodart-1701-1714-v1](../artifacts/bodart-1701-1714-v1.md) on
Bodart's contiguous *Nordischer Krieg — Spanischer Erbfolgekrieg* section (pp. 124–171, 140
candidate entries, 55 single-field engagements). Fixed design (`docs/bodart-1701-1714-v1.md`),
companion source registry (`data/bodart/1701-1714-v1/sources.json`, 31 records), primary image
checks (`image-checks.json`, 41 field entries across all 24 `SCHLACHT` pages), six Bodart
alphabetic-index alias groups (`aliases.json`, pp. 933, 944, 946, 949, 950, 953; zero omissions),
prepared cohort (`cohort.json`), implementation (`generalship/bodart_1701_1714.py`) and offline
tests (`tests/test_bodart_1701_1714.py`) were committed before running the single historical fit.

Admitted engagements rose from **16 v3 rows to 42** (38 primary image-checked, 4 unchanged OCR
candidates; 54 labels across 15 components; 18 ordered labels `≥ 2`, 7 `≥ 3`). Image inspection
fixed OCR force errors at Ramillies (`80,000 → 60,000`), Turin (`48,000 → 42,000`), Propoisk
(`18,000 → 13,000`), and Schellenberg (`26,000 → 25,000`), while keeping genuine joint commands
(Blenheim `BL137-012`, Oudenarde `BL154-002`) and printed-indecisive Luzzara (`BL127-012`)
excluded. Because outnumbered armies won frequently in 1701–1714, fitted force slope is near
zero (`0.019381`, vs `2.182361` in 1756–1762), and force-only loses to equal odds on 12-fold
leave-one-year-out log loss (`0.714240` per battle / `0.730928` year-weighted vs `0.693147`).
Force + command improves on force-only under both weightings (`0.688222` per battle, beating
equal odds; `0.710621` year-weighted, still behind equal odds), with all conditional 95%
intervals spanning zero. Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final
entries remain unchanged. Primary-verified with `make reproduce` and `make check`.

## Graded-outcome exploratory pilot (`bodart-graded-v1`), 2026-12-06

Completed and primary-verified [bodart-graded-v1](../artifacts/bodart-graded-v1.md) on the 32
primary image-checked Seven Years' War engagements from `bodart-syw-v1` (31 with paired printed
losses; `BL246-013` Hilbersdorf excluded for missing winner loss; 18 full `Gesamt-Verlust` pairs,
13 mixed). Fixed design (`docs/bodart-graded-v1.md`), verbatim loss table (`losses.json`),
prepared cohort (`cohort.json`), symmetric ridge paired-comparison implementation
(`generalship/bodart_graded.py`), and offline tests (`tests/test_bodart_graded.py`) were committed
before running the single historical fit.

On 7-fold leave-one-year-out CV (1756–1762, 31 rows), pure net loss-share margin (`m_loss`) is
too outlier-driven for out-of-sample command prediction (`0.1918` battle RMSE / `0.1796`
year-weighted for force+command vs `0.1850` / `0.1612` for force-only; Laudon's `+77.4 pp`
encirclement at Landeshut lifts him from `#5` binary to `#1` `m_loss`), whereas the bounded
composite grade (`g_comp`, combining tactical win/loss `±1` with clipped loss-share margin) beats
both force-only and zero baseline under both weightings (**0.5726** vs **0.6277** battle RMSE;
**0.4878** vs **0.5966** year-weighted RMSE) while discounting pyrrhic wins (Lobositz, Prag,
Torgau 1760). Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final entries remain
unchanged. Primary-verified with `make reproduce` and `make check`.

## Bodart v3 interactive static explorer, 2026-12-06

Added a read-only interactive static explorer (`generalship/bodart_explorer.py`, published at
`bodart/explorer.html` by `python3 -m generalship site`) for `bodart-ratings-v3`. Displays all 73
provisional within-component orders (`≥ 3` appearances) with search, component/century/minimum-battle
filters, sensitivity toggles (`Main SD 1.0`, `Prior SD 0.5`, `Prior SD 2.0`, `Checked-only 372 rows`),
visual 95% interval bars, and expandable engagement tables linked to Bodart scans. Progressive
enhancement preserves all 73 cards and battle tables without JavaScript. Verified via
`tests/test_site.py`, `make reproduce`, and `make check`. No model is refitted.

## Bodart ratings v4 expanded multi-century rerun (`bodart-ratings-v4`), 2026-12-06

Completed and primary-verified [Bodart ratings v4](../artifacts/bodart-ratings-v4.md), integrating
the verified Seven Years' War (`bodart-syw-v1`, 40 rows) and 1701–1714 (`bodart-1701-1714-v1`, 42
rows) cohorts into `bodart-ratings-v3` with two index-backed cross-section canonical bridges
(`prinz karl v lothringen → fm prinz karl v lothringen`, `erbprinz v braunschweig → hz v braunschweig`).
Fixed design (`docs/bodart-ratings-v4.md`), prepared cohort (`data/bodart/ratings-v4/cohort.json`),
implementation (`generalship/bodart_ratings_v4.py`), and offline tests (`tests/test_bodart_ratings_v4.py`)
were committed before running the single historical fit.

Coverage expanded from **542 → 589 engagements** (+47 rescued primary-checked rows), checked force
pairs rose from **372 → 435** (73.9%), and provisional orders (`≥ 3` appearances) grew from **73 → 82**.
Across all 589 rows and 28 decade folds, v4 beats force-only and equal odds (`0.693147`) under both
weightings (**0.619021** battle / **0.692401** equal-decade vs `0.662247` / `0.715116` force-only),
while on the paired 542-row test subset v3 remains slightly tighter (`0.614992` / `0.688337` vs v4's
`0.616504` / `0.697089`). Updated `generalship/bodart_explorer.py` to browse all 82 v4 orders.
Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final entries remain unchanged.
Primary-verified with `make reproduce` and `make check`.

## Graded-outcome cross-era replication (`bodart-graded-1701-v1`), 2026-12-06

Completed and primary-verified [bodart-graded-1701-v1](../artifacts/bodart-graded-1701-v1.md),
replicating `bodart-graded-v1` with the exact same fixed `m_loss`, `g_comp`, and symmetric ridge
paired-comparison solver on all **38/38** primary image-checked 1701–1714 engagements from
`bodart-1701-1714-v1` (reusing the 24 already-pinned scans; 10 full `Gesamt-Verlust` pairs,
28 mixed; 3 pyrrhic wins: Golowtschin `-18.3 pp`, Riga `-1.0 pp`, Kasaritsch `-0.8 pp`).
Fixed design (`docs/bodart-graded-1701-v1.md`), verbatim loss table (`losses.json`), prepared
cohort (`cohort.json`), implementation (`generalship/bodart_graded_1701.py`), and offline tests
(`tests/test_bodart_graded_1701.py`) were committed (`ade1257`) before running the single
historical fit.

Across 12 leave-one-year-out folds (1701–1712, 38 rows), force + command beats force-only on
**both** targets under both weightings: `m_loss` (**0.3006** vs **0.3081** battle RMSE, **0.2657**
vs **0.2877** year-weighted; beating zero baseline `0.3029` / `0.2838` as well) and `g_comp`
(**0.8120** vs **0.8256** battle RMSE, **0.8022** vs **0.8180** year-weighted; battle RMSE
essentially tied with zero baseline `0.8111`, while MAE improves `0.7220` vs `0.7810`). In
Component 2, Peter I (`1–1`, Poltava) moves from `#2` (binary) to `#1` on both `m_loss` and
`g_comp`, overtaking Karl XII (`4–2`, two pyrrhic wins); in Component 1, Starhemberg (`2–1`,
Saragossa `+42.7 pp`) moves from `#4` to `#2` on `m_loss`. Conditional 95% intervals overlap
widely. Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final entries remain
unchanged. Primary-verified with `make reproduce` and `make check`.

## Multi-era graded-outcome comparison (`bodart-graded-multi-v1`), 2026-12-06

Completed and primary-verified [bodart-graded-multi-v1](../artifacts/bodart-graded-multi-v1.md),
scaling `bodart-graded-v1` with zero new downloads across **364** checked Bodart engagements
(295 double-transcribed Napoleonic/1791–1815 rows from `data/napoleonic/frame-v1.json`, 31 Seven
Years' War rows from `graded-v1`, and 38 1701–1714 rows from `graded-1701-v1`; 100 full
`Gesamt-Verlust` pairs, 264 mixed; 52 checked candidates excluded for missing/unquantified
losses; zero overlap with the 52 reserved-final 1814–1815 French-war entries). Fixed design
(`docs/bodart-graded-multi-v1.md`), deterministic loss parser (`generalship/bodart_graded_multi.py`),
prepared cohort (`data/bodart/graded-multi-v1/cohort.json`), and offline tests
(`tests/test_bodart_graded_multi.py`) were committed (`4f2be6c`) before running the single
historical fit.

Across 41 leave-one-year-out folds (364 rows), bounded `g_comp` decisively beats both force-only
and zero baseline under all four metrics (**0.6905** vs **0.7235** battle RMSE, **0.5868** vs
**0.6721** battle MAE; **0.6703** vs **0.7221** year-weighted RMSE, **0.6095** vs **0.6919**
year-weighted MAE), whereas unclipped `m_loss` remains outlier-driven per battle (`0.2256` vs
`0.2246` force-only; `0.2227` vs `0.2257` year-weighted). Fourteen commanders have conditional
95% CIs strictly above zero on `g_comp` (led in Component 1 by Suworow `+0.765`, Napoleon
`+0.662`, Davoust `+0.643`, Wittgenstein `+0.609`, and Wellington `+0.543`), while pairwise
intervals among top commanders still overlap. Earlier frozen cohorts, runs, raw inputs and the
52 reserved-final entries remain unchanged. Primary-verified with `make reproduce` and `make check`.

## Graded `g_comp` mode in interactive Bodart explorer, 2026-12-06

Upgraded `generalship/bodart_explorer.py` (`bodart/explorer.html`) with a **`Graded g_comp (364 rows)`**
mode toggle powered by `artifacts/bodart-graded-multi-v1.json` and `data/bodart/graded-multi-v1/cohort.json`.
Commander cards now display `g_comp` rank/estimate tags and switch smoothly between binary `v4` and
graded `g_comp` ranks, estimates, and 95% CIs; expandable engagement tables now include a `Loss margin`
column (`m_loss` in percentage points) and `Pyrrhic` badges for victories where the winner suffered a
higher loss rate. Read-only presentation; no model is refitted. Verified via `tests/test_site.py` and
`make check`.

## Thirty Years' War compact comparison (`bodart-tyw-v1`), 2026-12-06

Completed and primary-verified [bodart-tyw-v1](../artifacts/bodart-tyw-v1.md) on Bodart's
contiguous *Periode des dreißigjährigen Krieges* section (pp. 49–77, 92 entries, 70 land field
candidates). Fixed design (`docs/bodart-tyw-v1.md`), companion source registry (`sources.json`,
26 newly pinned scans), primary image checks (`image-checks.json`, 53 field entries across all
22 `SCHLACHT` pages), ten Bodart alphabetic-index alias groups (`aliases.json`, zero omissions),
prepared cohort (`cohort.json`), implementation (`generalship/bodart_tyw.py`, with cross-platform
`approx_equal` verification), and offline tests (`tests/test_bodart_tyw.py`) were committed
(`f6a1a42`) before running the single historical fit.

Admitted rows expanded from **19 unverified v4 rows to 54** (49 primary image-checked, 5 OCR
candidates; 64 labels across 16 components, 21 ordered `≥ 2`, 12 `≥ 3`), fixing major OCR force
errors at Breitenfeld 1631 (`84k → 34k`, Gustavus restored), Tuttlingen 1643 (`82k → 22k`),
Nördlingen 1634 (`36k → 35k`), Allersheim 1645 (`1646 → 1645`, `18k → 16k`, Condé restored),
Rocroi, Lützen (`1633 → 1632`), and Lens (`1048 → 1648`), while keeping Marston-Moor, Naseby,
Zusmarshausen, and Wolfenbüttel excluded. Across 23 leave-one-year-out folds, binary `1/0` force
+ command beats both force-only and equal odds under both weightings (**0.668575** battle /
**0.691812** year-weighted vs `0.710064` / `0.712960` force-only), and on the 45 checked
paired-loss rows bounded `g_comp` beats both force-only and zero baseline (**0.8221** vs
**0.8681** battle RMSE; **0.8032** vs **0.8638** year-weighted) while `m_loss` loses (`0.3342` vs
`0.3206`). Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final entries remain
unchanged. Primary-verified with `make reproduce` and `make check`.

## Bodart ratings v5 (624 binary + 409 graded rows) and explorer upgrade, 2026-12-06

Completed and primary-verified [Bodart ratings v5](../artifacts/bodart-ratings-v5.md), integrating
`bodart-tyw-v1` (+35 rescued 17th-century rows, 10 index alias groups, and the pinned `p924.jpg`
Condé bridge `a k fürst conde → a k prinz conde`) into `bodart-ratings-v4`. Fixed design
(`docs/bodart-ratings-v5.md`), prepared cohort (`data/bodart/ratings-v5/cohort.json`),
implementation (`generalship/bodart_ratings_v5.py`, with cross-platform `approx_equal`
verification), and offline tests (`tests/test_bodart_ratings_v5.py`) were committed (`de2fc9a`)
before running the single historical fit.

Coverage expanded to **624 binary engagements** (**480/624 checked = 76.9%**, 721 labels, **93
provisional orders** across 201 components) and **409 checked graded-outcome engagements**
(1619–1815: 45 TYW, 38 1701–1714, 31 SYW, 295 Napoleonic/1791–1815). Across 28 decade folds, v5
achieves our best equal-decade log loss to date (**0.685216** vs v3's `0.688337`, v4's `0.692401`,
force-only `0.709647`, equal odds `0.693147`) alongside **0.621892** battle log loss; across all
409 graded rows (63 leave-one-year-out folds), bounded `g_comp` beats force-only and zero
baseline on all four metrics (**0.7046** vs **0.7392** battle RMSE; **0.7120** vs **0.7635**
year-weighted). Upgraded `generalship/bodart_explorer.py` to serve all 93 v5 orders and the
409-row `g_comp` toggle. Earlier frozen cohorts, runs, raw inputs and the 52 reserved-final
entries remain unchanged. Primary-verified with `make reproduce` and `make check`.

## Head-to-head graded `g_comp` vs binary `1/0` win-prediction test (`bodart-graded-vs-binary-v1`), 2026-12-06

Completed and primary-verified [bodart-graded-vs-binary-v1](../artifacts/bodart-graded-vs-binary-v1.md)
across all **409** checked paired-loss Bodart engagements (`1619–1815`, zero new downloads). Fixed
design (`docs/bodart-graded-vs-binary-v1.md`), cohort (`data/bodart/graded-vs-binary-v1/cohort.json`),
implementation (`generalship/bodart_graded_vs_binary.py`), and offline tests
(`tests/test_bodart_graded_vs_binary.py`) were committed (`c16f5ba`) before running the single
historical fit.

Across 63 leave-one-year-out folds (and 11 leave-one-decade-out folds), **graded `g_comp` training
does not beat binary `1/0` logistic training at predicting held-out binary win/loss**: binary `1/0`
achieves **0.592355** battle log loss (`0.202875` Brier, `0.7498` AUC, `0.636421` year-weighted) vs
**0.602918** (`0.206713` Brier, `0.7358` AUC, `0.645135` year-weighted) for nested-calibrated
`g_comp` (paired bootstrap Δ `+0.010432`, 95% CI `[-0.001889, +0.024339]`). Naive in-fold
calibration severely overfits (`0.992475` log loss), while pure `m_loss_nested` (`0.638127`, `0.6942`
AUC) beats `force_only` (`0.659032`, `0.6683` AUC) but trails both `binary` and `g_comp_nested`.
Disposition: keep binary `1/0` as the primary win/loss probability model and `g_comp` as a
complementary quality-of-victory diagnostic. Primary-verified with `make reproduce` and `make check`.

## Era-varying force-slope experiment (`bodart-era-slope-v1`), 2026-12-06

Completed and primary-verified [bodart-era-slope-v1](../artifacts/bodart-era-slope-v1.md) across
all **624** `bodart-ratings-v5` engagements (28 calendar-decade folds, zero new downloads). Fixed
design (`docs/bodart-era-slope-v1.md`), cohort (`data/bodart/era-slope-v1/cohort.json`),
implementation (`generalship/bodart_era_slope.py`), and offline tests
(`tests/test_bodart_era_slope.py`) were committed (`735dbee`) before running the single historical
fit.

Full-cohort effective slopes at `delta_sd = 0.5` vary sharply across eras (`+0.3746` in 17th c.,
`+0.8208` in 18th c., `+1.1505` Napoleonic, `+0.5394` post-1815 vs pooled `+0.8795`). Across 28
leave-one-decade-out folds, `era_sd = 0.5` improves point equal-decade log loss from **0.685216**
to **0.676997** (improving 3 of 4 eras: 17th c. `0.7133 → 0.6935`, Napoleonic `0.5782 → 0.5766`,
post-1815 `0.6746 → 0.6650`, while 18th c. worsens `0.6556 → 0.6892`), with battle-weighted log
loss essentially tied (`0.622718` vs `0.621892`) and paired decade-cluster bootstrap 95% CIs
spanning zero (`[-0.0257, +0.0087]` decade, `[-0.0081, +0.0138]` battle). Disposition: retain as
diagnostic; keep pooled `v5` as the simpler default baseline. Primary-verified with `make reproduce`
and `make check`.
