# Attribution and third-party material

## American Civil War Battle Data

Jeffrey B. Arnold, **American Civil War Battle Data**, version 11.0.0 metadata,
snapshot commit `3a6020dbfcbcfc650a268b10a9f155588472432b`.

- [Original repository](https://github.com/jrnold/acw_battle_data)
- [Pinned license metadata](https://github.com/jrnold/acw_battle_data/blob/3a6020dbfcbcfc650a268b10a9f155588472432b/rawdata/metadata/datapackage.yaml)
- [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)

The four `data/raw/cwsac_*.csv` files are unmodified copies, as are the eleven files in
`data/raw/arnold-tables-v1/` from the same commit (CWSAC Report Updates and CWSS force tables, and
Arnold's tabulations and concordances of Bodart 1908, Clodfelter 2008 and Livermore 1900), pinned on
2026-10-06 for the v3 strength ledger. Clodfelter's *Warfare and Armed Conflicts* (3rd ed., McFarland,
2008) is a copyrighted reference work; only Arnold's CC-BY tabulation of its figures is redistributed. Their historical
source is the U.S. National Park Service / Civil War Sites Advisory Commission
battle summaries, digitized and organized by Arnold. The cohort, normalized records,
research claims, audit results, and model outputs are Generalship's transformations
and interpretations. They have not been endorsed by Arnold, NPS, or CWSAC.

The older hosted version 8.0.0 documentation displays ODC-BY; this repository follows
the CC-BY-4.0 metadata of the exact version used and retains that metadata locally.
MIT licensing of Generalship code does not relicense third-party material.

## National Park Service text

`data/raw/nps-*` and the `nps-*` files in each `data/raw/<campaign>-v1/` directory contain
government-authored NPS battle-summary pages for all 384 cohort-v2 engagements (765 registry
entries: normalized text plus the retained HTML), retrieved between 2026-09-20 and 2026-09-25.
Source links and normalization details are in `data/sources.json`. No NPS images, marks, or
logos are included. Dossiers quote and interpret the identified accounts; these are not
independent corroboration of NPS-derived CSVs.

## Historical works retained for the full-war first passes

The campaign directories under `data/raw/` hold OCR text, selected transcriptions and
downscaled page images from public-domain works. Most were retrieved through Internet Archive
scans of library copies, which `data/sources.json` identifies per file, together with its
rights statement, parent hash, page mapping and transformation. They include:

- U.S. War Department, *The War of the Rebellion: A Compilation of the Official Records of the
  Union and Confederate Armies*, Series I. The registry cites 46 volumes or parts, from I to L
  Part 1 (Government Printing Office, 1880–1897). Each volume's reports are registered as
  separate sources.
- Thomas L. Livermore, *Numbers and Losses in the Civil War in America, 1861–65* (1901): OCR text,
  page images and Generalship's transcriptions of the pages used.
- Retrospective histories, 1867–1911:
  - Woodbury, *Burnside and the Ninth Army Corps*;
  - Duke, *History of Morgan's Cavalry*;
  - Andrews, *Campaign of Mobile*;
  - Jordan and Pryor, *Campaigns of … Forrest*;
  - Allan, *Jackson in the Shenandoah Valley*;
  - campaign histories by Nicolay, Webb, Ropes, Palfrey, Greene, Cist, Doubleday, Cox (two
    volumes), Humphreys (two volumes) and Pond;
  - Snead, *The Fight for Missouri*;
  - Bancroft, *History of Utah*;
  - Britton, *The Civil War on the Border* (two volumes);
  - Irwin, *History of the Nineteenth Army Corps*;
  - Mahan, *The Gulf and Inland Waters*;
  - Samuel Jones, *The Siege of Charleston*.
- U.S. Congress, Joint Committee on the Conduct of the War, *Massacre of Cheyenne Indians*
  (1865).

These works are historical government publications or were published before 1929. Their
inclusion here does not imply that their accounts are accurate or independent of one another;
dependence is recorded through each source's `independence_group`.

## Harbottle's *Dictionary of Battles*

`data/raw/harbottle-1904-v1/pg60156.txt` is the unmodified text file of
[Project Gutenberg eBook 60156](https://www.gutenberg.org/ebooks/60156): Thomas Benfield Harbottle,
*Dictionary of Battles* (London: Swan Sonnenschein & Co., 1904), produced by KD Weeks, deaurider and the
Online Distributed Proofreading Team from Internet Archive images. The book is in the public domain in the
United States. The file keeps its Project Gutenberg License, under which it is passed on here. The readings in
`data/harbottle/v1/` and the check built on them are Generalship's work and are not endorsed by Project Gutenberg.

## Wikipedia

`data/raw/wikipedia-2026-12-22/` holds text from the English [Wikipedia](https://en.wikipedia.org/), read on
2026-12-22 and used under the
[Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) licence.
The authors are the contributors to each article. Every record names its article, so the authors are in the
article's history (`https://en.wikipedia.org/w/index.php?title=TITLE&action=history`).

- `battle-tables.jsonl.gz`: the summary table, the short description and the revision number of 18,789 articles on
  battles, sieges and wars. The rest of each article was left out.
- `introductions.jsonl.gz`: the introductions of 1,960 articles on generals and battles, and single sentences from
  some of them. The descriptions of the generals were checked against these. Of 661 other articles on generals it
  has only the start of the first sentence or the short description, for the years of life.
- `battle-introductions.jsonl.gz`: the introductions of the 1,580 articles on battles whose commander or winner was
  decided by hand, with single sentences from the articles about their commanders.

`data/raw/wikipedia-2026-12-23/siege-introductions.jsonl.gz`, read on 2026-12-23 and under the same licence, holds the introductions of 2,590
articles on sieges. For 99 of them it also has the text of the article. Two smaller files in the same folder hold sentences about army sizes from 428
articles and the introduction of one more article on a battle. Two more hold the introductions of 1,294 articles, or sections of articles, on battles of the
first 100 of the greatest generals (`top-100-battle-introductions.jsonl.gz`) and of five more on generals (`introductions.jsonl.gz`).
`places-101-200-battle-introductions.jsonl.gz` has 910 more on battles of the generals in places 101 to 200, and `more-introductions.jsonl.gz` has 30 on generals.
`story-passages.jsonl.gz` in the same folder holds 1,581 sentences from 65 articles. The longer stories in `data/world/stories-v1.json` were written for this project and checked against them.
`famous-battle-introductions.jsonl.gz` has the introductions of 266 articles on battles of 25 famous generals further down the list, and `famous-story-passages.jsonl.gz` 644 passages from 61 articles for their stories in
`data/world/surprises-v1.json`. `more-story-passages.jsonl.gz` has 32 more from 4 articles for the story of Murad II. `margin-introductions.jsonl.gz` has the introductions of 314 articles, on which part of `data/world/margins-v1.json` rests. `newcomer-battle-introductions.jsonl.gz` has 96 more, and `later-story-passages.jsonl.gz` has 145 sentences from 14 articles for four more stories. `hannibal-story-passages.jsonl.gz` has 3 from 2 articles for the end of the story of Hannibal. `genghis-story-passages.jsonl.gz` has 31 sentences from 2 articles for the story of Genghis Khan. `rival-story-passages.jsonl.gz` has 327 passages from 61 articles for the stories of famous rivals in `data/world/rivals-v1.json`.

`data/world/battles-v1.csv` was made from these tables and from Bodart's lexicon: Generalship picked the commander in
charge on each side, read the winner and the army sizes, estimated the sizes that were missing, merged spellings and corrected what it found to be wrong. In
`data/world/people-v1.json` the descriptions of 1,993 people were written for this project. The others are Wikipedia's
short descriptions, slightly shortened. These two files, the longer stories, the ranking made from them (`artifacts/world-ranking-v1.json`,
`artifacts/ranking.md` and `artifacts/ranking.csv`) and the public pages of the website may be used under the same
licence, CC BY-SA 4.0. Neither Wikipedia's authors nor the Wikimedia Foundation endorse them.

## Fonts

The public pages use [Alegreya](https://github.com/huertatipografica/Alegreya) (copyright 2011 The Alegreya Project
Authors) and [Alegreya Sans](https://github.com/huertatipografica/Alegreya-Sans) (copyright 2013 The Alegreya Sans
Project Authors), under the SIL Open Font License 1.1. The licences are next to the fonts in `generalship/fonts/` and on
the website. The files came from [Google Fonts](https://github.com/google/fonts/tree/main/ofl) on 2026-12-23 and were
changed: fontTools cut them down to the Latin letters, marks and numerals the site needs, kept only the bold weights
of Alegreya, and saved them as WOFF2. The MIT licence of the code does not cover them.

## Inspiration

Ethan Arsht's [military_rankings](https://github.com/ethanarsht/military_rankings)
inspired the battle residual approach. His notebook was inspected for methodology;
no code, notebook, or dataset from that repository is distributed here. Generalship
does not reproduce his published rankings or imply his endorsement. For the ranking of 2026-12-22 the
names of the 708 people with at least three battles in his data were used once, to see who was still missing
here (`asked_for` in `data/world/people-v1.json`). His scores, battles and code were not used.

## Historical Shiloh sources

`data/raw/shiloh/` contains selected historical text, rendered pages, maps and
catalog snapshots. These retain their source attribution and are not relicensed as code.

- U.S. War Department, *The War of the Rebellion: A Compilation of the Official
  Records of the Union and Confederate Armies*, Series I, Volume X, Parts I and II
  (Washington: Government Printing Office, 1884). Public-domain government
  compilation and nineteenth-century reports. Internet Archive scans identify
  the edition used. OCR excerpts, selected manual transcriptions, and page renders
  are identified in the source registry; editorial labels are not original prose.
- Manning Ferguson Force, *From Fort Henry to Corinth* (1881), public-domain
  historical text obtained from [Project Gutenberg ebook 24438](https://www.gutenberg.org/ebooks/24438).
  Only preface and strength-discussion excerpts are included; no modern foreword,
  illustrations or full ebook are redistributed.
- LTC Jeffrey J. Gudmens and the Staff Ride Team, *Staff Ride Handbook for the
  Battle of Shiloh, 6–7 April 1862*, Combat Studies Institute Press, Fort Leavenworth,
  DTIC ADA445681. Report date 2004; library catalog data uses 2005. Selected U.S.
  Army government-authored narrative and one table heading are included. Photos,
  maps, logos and modern third-party vignettes are omitted.
- D. W. Reed, *The Battle of Shiloh and the Organizations Engaged*, revised 1909,
  Shiloh National Military Park Commission, Government Printing Office.
  Public-domain historical compilation; selected transcriptions and facsimiles
  retain their report dependencies and reconstruction limits.
- Library of Congress, Geography and Map Division: *Map of the field of Shiloh.
  April 6 [1862]*, attributed to the US Army Department of the Tennessee,
  [item 2006636339](https://www.loc.gov/item/2006636339/); and Léon Joseph Frémaux,
  *Map of the battle field of Shiloh, April 6 & 7, 1862*, endorsed by G. T.
  Beauregard, [item 85690890](https://www.loc.gov/item/85690890/).
  Public-domain nineteenth-century maps. The full-resolution JPEG responses and
  catalog JSON responses are preserved verbatim; separately identified selected
  label transcriptions and interpretations are Generalship's work. Catalog dates
  do not establish when maps were available to historical commanders.

- Robert W. Medkirk, letter dated March 22, 1886, printed in Robert Underwood
  Johnson and Clarence Clough Buel, eds., *Battles and Leaders of the Civil War*,
  volume I (The Century Co., copyright 1887), p.537. Public-domain selected text
  and page facsimiles; editorial framing is distinguished from the letter.
- Thomas Worthington, *Shiloh; or, the Tennessee Campaign of 1862* (1872), and
  *Abstract of Evidence* (printing date not established). Public-domain selected
  pages/text; quotations from testimony are presented as his published selections,
  not an authenticated official trial record.
- D. W. Reed, commission edition marked 1902, GPO imprint 1903, selected pages.
  Same compiler lineage as the already retained revised 1909 edition.
- NPS, Hardee Third Corps plaque O webpage, and NARA, RG79/RG92 archival guides,
  HTML snapshots retrieved September 20, 2026. Selected government-authored text
  retained separately from template markup; linked media are not downloaded.

- Whitelaw Reid, *Ohio in the War*, volume II (Moore, Wilstach & Baldwin, 1868),
  selected 46th/72d Ohio passages and whole-page facsimiles. Public-domain history;
  the contributors behind the particular narratives remain unestablished.
- John M. Lemmon, speech delivered at the 72d Ohio reunion, June 17, 1875,
  selected pp.5–7 and printed heading. Public-domain speech; printing date not
  independently established from the retained pages.
- Thomas Worthington, composite volume headed *Brief History of the 46th Ohio
  Volunteers*, with appended *Facts Developed* allegations (printing date unknown)
  and a separate *Flank March* title bearing 1880. Selected public-domain pages;
  bound works and event/publication dates are not conflated.
- D. C. Buell, revised map and caption in *Battles and Leaders* I, pp.502–503,
  caption dated June 1885 with a later edition note. Public-domain facsimiles and
  selected labels/caption; explicit map/report dependencies are retained.

- Whitelaw Reid, *Ohio in the War* I (1868), preface; additional volume II narrative pages. Public-domain selected text and facsimiles.
- T. J. Lindsey, *Ohio at Shiloh*, title, copyright 1903 verso and selected p.18. Public-domain text and facsimiles; exact publication day unknown.
- Library of Congress, Reid Family Papers finding aid, selected government-authored web PDF extraction lines. No manuscript or full PDF bytes retained.

Original download links, parent hashes, page mappings, transformations and account
dependencies are preserved in `data/sources.json`. None of these authors,
institutions, or archive hosts endorses Generalship's interpretations.

- Frank Moore, editor, *The Rebellion Record*, fourth volume (G. P. Putnam, 1864 inspected imprint), selected Cincinnati Gazette/Agate account text and whole-page facsimiles.
- Ledyard Bill, compiler, *Pen-pictures of the War* (1864 inspected imprint), selected Reid-attributed text and whole-page facsimiles. Both historical publications are public domain; the original Gazette issue is not retained or verified.
