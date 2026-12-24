# Source additions

Per-pass record of the sources registered in `data/sources.json`, moved verbatim from
`docs/sources.md` on 2026-10-06. Entries are kept as originally written. The rules for using
sources are in [sources and provenance](sources.md); the registry is the authority for exact
bytes, rights and dependence metadata.

## Famous rivals, 2026-12-23

From the English Wikipedia, read on 2026-12-23, in `data/raw/wikipedia-2026-12-23/`, under the same licence as below:

- `rival-story-passages.jsonl.gz` (14,456 bytes): 327 passages from 61 articles, on which the 14 stories in [`data/world/rivals-v1.json`](../data/world/rivals-v1.json) rest. Its hash is in `data/world/sources.json`.

## Battles and stories of 25 famous generals further down, 2026-12-23

From the English Wikipedia, read on 2026-12-23, in `data/raw/wikipedia-2026-12-23/`, under the same licence as below:

- `famous-battle-introductions.jsonl.gz` (111,795 bytes): the introductions of 266 articles about battles of these people and of a few who came into the first 200 through the corrections, each with its revision number. Where a decision rests on something further
  down or on the article about a person, those sentences are there too (68 texts).
- `famous-story-passages.jsonl.gz` (49,958 bytes): 644 passages of one to a few sentences from 61 articles about these people and their battles. [`data/world/surprises-v1.json`](../data/world/surprises-v1.json)
  says which of them each paragraph of a story rests on.
- `more-story-passages.jsonl.gz` (2,550 bytes): 32 passages from 4 articles for the story of Murad II, who came into the first 25.
- `margin-introductions.jsonl.gz` (73,589 bytes): introductions of 314 articles about battles, read to say how clear the victory was where the table does not give both sides' losses. The verdicts are in `data/world/margins-v1.json`.
- `newcomer-battle-introductions.jsonl.gz` (26,745 bytes): introductions of 96 battles of people who came near place 200 afterwards, some with the sentences behind a correction.
- `later-story-passages.jsonl.gz` (12,803 bytes): 145 passages from 14 articles for the stories of Selim I, Cyrus the Great, Marlborough and Scipio Africanus.
- `hannibal-story-passages.jsonl.gz` (307 bytes): 3 passages from 2 articles for the new last paragraph of the story of Hannibal.
- `genghis-story-passages.jsonl.gz` (2,709 bytes): 31 sentences from 2 articles for the story of Genghis Khan, who came into the first 25 when the battles were corrected.

The table of the siege of Savannah in 1864 was already saved but names no sides, so its sides, leaders and winner were set by hand from the text. Hashes are in `data/world/sources.json`.

## The battles of places 101 to 200 of the greatest generals, 2026-12-23

From the English Wikipedia, read on 2026-12-23, in `data/raw/wikipedia-2026-12-23/`, under the same licence as below:

- `places-101-200-battle-introductions.jsonl.gz` (303,049 bytes): the introductions of 910 articles, or sections of articles, about battles of these people, each with
  its revision number. Where a decision rests on something further down or on the article about a person, those sentences are there too (37 texts).
- `more-introductions.jsonl.gz` (25,182 bytes): the introductions of the articles about 28 people who got a short story and two who came into the ranking, with sentences from further down for each of them.
  Where the file of 2026-12-22 has the same article, its introduction is repeated here.

`data/world/added-battles-v1.json` has nine more battles that the saved tables lack. For all nine we wrote the small table from the text. Hashes are in `data/world/sources.json`.

## Passages behind the longer stories, 2026-12-23

From the English Wikipedia, read on 2026-12-23, in `data/raw/wikipedia-2026-12-23/`, under the same licence as below:

- `story-passages.jsonl.gz` (97,549 bytes): 1,581 sentences from 65 articles about the first 25 of the greatest generals and their battles, each article with its revision
  number. References and headings were left out. [`data/world/stories-v1.json`](../data/world/stories-v1.json) says which sentences each paragraph rests on. The hash is in `data/world/sources.json`.

## The battles of the first 100 of the greatest generals, 2026-12-23

From the English Wikipedia, read on 2026-12-23, in `data/raw/wikipedia-2026-12-23/`, under the same licence as below:

- `top-100-battle-introductions.jsonl.gz` (384,405 bytes): the introductions of 1,294 articles, or sections of articles, about battles of these 100 people, each with
  its revision number. Where a decision rests on something further down or on the article about a person, those sentences are there too (32 texts).
- `introductions.jsonl.gz` (1,727 bytes): the introductions of the articles about five people who came into the ranking because of this work.

`data/world/added-battles-v1.json` has 16 battles that the saved tables lack. Eight have Wikipedia's own table. For the other eight the article has none, so we wrote a
small one from its text, and the file says so for each. Hashes are in `data/world/sources.json`.

## Sentences about army sizes, and the article on Selma, 2026-12-23

From the English Wikipedia, read on 2026-12-23, in `data/raw/wikipedia-2026-12-23/`, under the same licence as below:

- `size-passages.jsonl.gz` (36,036 bytes): for the 428 battles whose army sizes we estimated by hand, up to twelve sentences of the article that name a number of
  men, with its revision number. A program found them. Most say nothing about the missing army, so the estimates in `data/world/sizes-v1.json` remain our own guesses.
- `battle-introductions.jsonl.gz` (725 bytes): the introduction of one article, the Battle of Selma, and the sentences saying that Forrest led the defence.

Hashes are in `data/world/sources.json`.

## Introductions of the articles on sieges, 2026-12-23

`data/raw/wikipedia-2026-12-23/siege-introductions.jsonl.gz` (787,191 bytes): the introductions of 2,590 articles about sieges from the
English Wikipedia, read on 2026-12-23, each with the revision number of its article. For 99 of them the introduction was missing or did not say
who was besieging, so the text of the article is there too, without tables and notes. Same licence as below. The hash is in `data/world/sources.json`.

## Introductions behind the decisions made by hand, 2026-12-23

Two more sets of texts from the English Wikipedia, read on 2026-12-22 and 2026-12-23, in the same folder and under the same licence as below:

- `battle-introductions.jsonl.gz` (562,315 bytes): the introductions of 1,580 articles about battles whose commander or winner was decided
  by hand, each with the revision number of its article. Where the introduction does not name the commander, there are sentences from further down or
  from the article about this person.
- `introductions.jsonl.gz` grew to 2,621 articles (1,106,336 bytes), because more descriptions were written here.

Hashes are in `data/world/sources.json`.

## Wikipedia's articles on battles and generals, 2026-12-22

Texts from the English [Wikipedia](https://en.wikipedia.org/), read on 2026-12-22 one request at a time, in
`data/raw/wikipedia-2026-12-22/`:

- `battle-tables.jsonl.gz` (10,091,441 bytes): the summary tables of 18,789 articles about battles, unchanged, each with the
  revision number of its article;
- `introductions.jsonl.gz` (1,037,477 bytes): texts from 2,553 articles about generals. Where a description was written here it is the
  introduction and, if needed, single passages from further down. For the others it is the start of the first sentence, which
  gives the years of life.

Hashes, contents and limits are in `data/world/sources.json`, not in `data/sources.json`. The texts are under the licence
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and so is what was made from them ([notice](../NOTICE.md)).
Anyone can edit these articles, and many cite few sources. They may draw on Bodart or on the same older books, so agreement with
him is not independent proof. The owner agreed to use Wikipedia on 2026-12-22. What was made from it is in
[the method of the ranking](world-ranking-v1.md).

## Harbottle's *Dictionary of Battles*, 2026-12-22

T. B. Harbottle, *Dictionary of Battles, from the Earliest Date to the Present Time* (London: Swan
Sonnenschein, 1904), as the complete text of
[Project Gutenberg eBook 60156](https://www.gutenberg.org/ebooks/60156) in
`data/raw/harbottle-1904-v1/pg60156.txt` (912,828 bytes, unchanged). Volunteers produced it from
Internet Archive page images and corrected errors they put down to the printer; it was not compared with the
pages here. The preface says that the author died before the proofs were corrected. With few exceptions the
entries name no sources. Bodart's complete OCR text does not contain Harbottle's name, but both may go back to
the same older works, so their agreement is not independent proof. Hash, link and limits are in
`data/harbottle/v1/sources.json`, not in `data/sources.json`. The owner approved the download on 2026-12-22.
What the book could add is in [its check](../artifacts/harbottle-check-v1.md).

## Bodart page scans for ratings v8, 2026-12-22

30 page images of Bodart (1908) in `data/raw/bodart-ratings-v8/`, the last battle pages that had no scan:
pp. 53, 54, 57, 60, 62, 63, 64, 132, 135, 139, 142, 146, 150, 157, 158, 160, 166, 167, 214, 225, 226, 229,
235, 236, 237, 239, 241, 242, 247 and 248. They come from the same Internet Archive copy as the earlier
scans (`bub_gb_A0kNAAAAYAAJ`) and are not an independent witness. Hashes and links are in
`data/bodart/ratings-v8/sources.json`, not in `data/sources.json`. The owner approved the downloads on
2026-12-22.

## Bodart page scans for ratings v7, 2026-12-22

14 page images of Bodart (1908) in `data/raw/bodart-ratings-v7/`: battle pages 123, 125, 131 and 245,
index pages 917, 925, 926, 931, 938, 942, 952 and 956, and two lists of victories, pp. 735 and 757.
They come from the same Internet Archive copy as the earlier scans (`bub_gb_A0kNAAAAYAAJ`) and are not
an independent witness. Hashes and links are in `data/bodart/ratings-v7/sources.json`, not in
`data/sources.json`. The owner approved the downloads on 2026-12-22. The scans for the other Bodart
lists are described in those lists' own documents.

## Hundred Days 1815 first pass, 2026-10-19

The [campaign record](research/hundred-days-1815-first-pass-v1.md) appends **226 records**, reaching **5,667**: five complete OCR parents, six metadata snapshots, five scan maps, **86 historical and 13 bibliographic images**,67 exact-range narrative files (126 sections) and 44 manual-transcription files. Colletta’s existing full OCR is reused unchanged. All old 5,441 registry records and pinned bytes remain unchanged.

Inspected printed titles identify Colletta 1856 third-editionII; Plotho’s 1815 continuation printed 1818; Vaudoncourt 1826III part2 and IV narrative; Siborne 1844 second-editionI/II. Plotho remains the existing author family, and volumes/embedded reports are not independent witnesses. National retrospectives mediate other contingents; originals remain uninspected. VaudoncourtIII scan-map fetching timed out; no map was manufactured and printed-image locators control. Full OCR snapshots are navigation, not full-book reading claims.

Every adopted passage/quantity was inspected on the retained image. Narrative sections reconstruct exact half-open parent ranges with whitespace collapsed only, preserving OCR errors. Manual excerpts retain original-language image readings and marked English renderings. All selected original-document dates are null for these retrospectives/compiled tables. [Raw notes](../data/raw/napoleonic-hundred-days-1815-v1/NOTES.md), [alignment audit](../data/raw/napoleonic-hundred-days-1815-v1/selection-audit-v1.json) and [primary record](../data/raw/napoleonic-hundred-days-1815-v1/primary-verification-v1.json) retain locators, source dependence, timing corrections, hashes and 29 flag dispositions. Draft evidence only; no feature admission or frozen-input change.

## Peninsula 1814 first pass, 2026-10-19

The [campaign record](research/peninsula-1814-first-pass-v1.md) appends **64 records**, reaching **5,441**: 29 new historical page images, 20 exact-range narrative files (43 anchor/context sections) and 15 manual-transcription files. Five previously registered title/preface images were re-inspected. Existing Oman VII and Lapène complete OCR parents, metadata, scan maps and bibliography remain pinned; all old 5,377 registry records and bytes are unchanged.

Oman VII is Oxford/Clarendon **1930**, confirmed on title and dated preface, rather than the catalogue's 1902 series date. Lapène is Paris/Toulouse **1823**, French despite the metadata language field, and declares participation in Taupin's artillery and praise for the French army. Both national narratives mediate other contingents and original documents; embedded reports are not new independent families. No new full book was fetched or asserted read in full.

Every adopted passage/number was inspected on the retained image. Narrative sections rebuild from exact page-bounded parent ranges with whitespace collapsed only; manual sections carry original-language image readings and marked English renderings. Printed population/date alternatives remain explicit, including the April 1 French Toulouse states and Bayonne's disputed closure. [Raw notes](../data/raw/napoleonic-peninsula-1814-v1/NOTES.md), [alignment audit](../data/raw/napoleonic-peninsula-1814-v1/selection-audit-v1.json) and the [primary record](../data/raw/napoleonic-peninsula-1814-v1/primary-verification-v1.json) retain page inventory, scope, hashes and ten visible flag dispositions. Draft evidence only; no feature admission.

## Liberation 1814 first pass, 2026-10-19

The [campaign record](research/liberation-1814-first-pass-v1.md) appends **384 records**, reaching **5,377**: 169 new historical page images, one tome-II title image, 151 exact-range narrative files (341 anchor/context sections) and 63 manual-transcription files. One further historical image is reused unchanged, giving 170 historical pages supporting adopted excerpts. Existing complete Vaudoncourt France/Italy and Plotho III parents, metadata, scan maps and bibliographic records remain pinned; all old 4,993 registry records and bytes are unchanged.

The new title confirms France tome II, Paris 1826. Italy remains London 1817, printed F. Guillaume [Vaudoncourt]; Plotho III is Berlin 1817. These interested retrospectives mediate other contingents; originals and embedded documents are not independently authenticated families. Plotho’s bounded Italian search yielded no detailed matching Mincio/Parma passage. Its February appendix remains a monthly compilation, not an original local muster.

Every adopted passage/number was inspected on the retained full-page image. Narrative sections rebuild from exact page-bounded parent ranges with whitespace collapsed only; manual sections preserve image readings and explicit printed arithmetic/disputes. [Raw notes](../data/raw/napoleonic-liberation-1814-v1/NOTES.md), [alignment audit](../data/raw/napoleonic-liberation-1814-v1/selection-audit-v1.json) and the [primary record](../data/raw/napoleonic-liberation-1814-v1/primary-verification-v1.json) retain page inventory, scope, hashes and 58 visible flag dispositions. Full books are navigation snapshots, not asserted read in full. Draft evidence only; no feature admission.

## Peninsula 1813 first pass, 2026-10-19

The [campaign record](research/peninsula-1813-first-pass-v1.md) appends **190 records**, reaching **4,993**: two complete unmodified OCR parents, two metadata responses, two scan maps, 74 historical page images, 13 title/preface images, 69 exact-range narrative files (140 anchor/context sections) and 28 manual-transcription files. Unchanged Oman VI and Suchet II parents are reused; the old 4,803 registry records and bytes remain pinned.

Printed titles identify Oman VII (Oxford, 1930; the catalogue’s 1902 is a series date) and Lapène (Paris/Toulouse, 1823, French despite a German catalogue label). Oman VII uses the brief’s author-dead-more-than-70-years alternative, with pinned library life dates 1860–1946. Lapène’s preface claims Taupin artillery command and eyewitness/documentary access while explicitly praising the French army. Retrospective national interests, mediated other contingents and uninspected original returns/orders remain visible; volumes and embedded reports do not add families.

All adopted passages and figures were inspected on retained images. Narrative context rebuilds from exact parent ranges; manual image transcriptions retain original-language quantities and image corrections, including the Urugne 1793/OCR 1795 distinction and Pampeluna’s printed 23 October. [Raw notes](../data/raw/napoleonic-peninsula-1813-v1/NOTES.md) and the [primary record](../data/raw/napoleonic-peninsula-1813-v1/primary-verification-v1.json) retain the page inventory, reading scope, hashes, arithmetic and 22 visible digit-flag dispositions. Draft evidence only; no feature admission.

## Liberation 1813 first pass, 2026-10-19

The [campaign record](research/liberation-1813-first-pass-v1.md) appends **256 records**, reaching **4,803**: six complete unmodified OCR parents, six item-metadata responses, six scan maps, 95 cited historical page images, 18 title/preface images, 77 exact-range narrative-context files (143 anchor/context sections) and 48 manual-transcription files. Previous 4,547 registry records and bytes remain unchanged.

Printed titles identify Vaudoncourt’s Germany 1813 (Paris, 1819), Italy 1813–1814 (London, 1817, printed F. Guillaume) and combined France 1814–1815 I/II/III première partie (Paris, 1826), plus Plotho I–III (Berlin, 1817). Later fortress pages 135–143 belong to Vaudoncourt III première partie; section IDs preserve that volume distinction. Interested national interpretation, mediated allied contingents, preface claims and uninspected original returns/orders remain explicit; no duplicate volume/report becomes another witness. Historical publications predate 1930; no modern archive licence asserted.

Every adopted passage and number was inspected on its registered image. Narrative context rebuilds from exact half-open parent ranges, whitespace collapsed only; final short quotations retain OCR defects. Initial navigation paraphrases were replaced before sealing, with the alignment audit retaining their diagnostic status rather than treating them as transcriptions. Manual image transcriptions carry numerical figures. Full books are navigation snapshots, not asserted read in full; unused images are outside the repository. [Raw notes](../data/raw/napoleonic-liberation-1813-v1/NOTES.md) and the [primary record](../data/raw/napoleonic-liberation-1813-v1/primary-verification-v1.json) retain reading scope, source/image hashes, arithmetic, limits and digit-flag dispositions. Draft evidence only; no feature admission.

## Albuera table transcription v2, 2026-10-19

One new manual source record, `oman-1911-t4-1811-p632-figures-v2`, binds the existing unchanged Oman IV p632 image and parent. It preserves the 20,358 printed summary alongside the officer/men and Portuguese totals summing to 20,650. Difference 292 matches the KGL artillery row, explicitly an arithmetic/table inference rather than an actual muster correction. All v1 records and bytes remain unchanged. Registry: **4,238 sources**, with **162 additions** across the Peninsula 1811 pass and correction. See the [v2 record](research/peninsula-1811-correction-v2.md).

## Russia 1812 first pass, 2026-10-19

The [campaign record](research/russia-1812-first-pass-v1.md) appends **223 records**, reaching **4,547**: six complete unmodified OCR parents, six metadata responses, six scan maps, 86 cited historical page images, 15 title/preface images, 64 exact-range narrative-selection files (111 passages) and 40 manual numerical-transcription files. Earlier 4,324 records and pinned bytes remain immutable.

Printed titles identify Chambray I/II (Paris, 1823; anonymous M*** with archive/library attribution), Boutourlin I/II (Paris/St Petersburg, 1824), Droysen I (Berlin, second unchanged edition, 1851), and Hauthal (Leipzig, second edition, 1859). Preface dates are distinct from edition dates. Historical publications predate 1930; no modern archive licence asserted. Boutourlin's Russian views and explicit Russian-calendar convention, Droysen's fragmentary/copied papers, Hauthal's patriotic framing/Cerrini dependence and allied-contingent mediation are retained. No original returns/orders were separately inspected, and embedded documents/copies are not independent families.

All adopted passages/numbers were checked on retained registered images. Narrative selections preserve exact page-bounded half-open parent ranges, whitespace collapsed only; manual numerical transcriptions retain population/time distinctions and discrepancies. A duplicate Chambray tome-II scan and unused images supply no claim and remain outside the repository. The [raw notes](../data/raw/napoleonic-russia-1812-v1/NOTES.md) and [primary record](../data/raw/napoleonic-russia-1812-v1/primary-verification-v1.json) retain reading scope, image/parent hashes, arithmetic and digit-flag dispositions. Full books are navigation snapshots, not full-book reading claims. Use is draft evidence only; no feature admission.

## Peninsula 1812 first pass, 2026-10-19

The [campaign record](research/peninsula-1812-first-pass-v1.md) appends **86 records**, reaching **4,324**: two unmodified full OCR parents, two metadata responses, two scan maps, 34 cited historical page images, two title images, 25 exact-range narrative-selection files (40 passages) and 19 manual numerical-transcription files. All 4,238 earlier records and pinned bytes remain unchanged; existing Belmas I, Suchet II, Toreno IV/V and Oman V parents are reused.

New parents are Marmont IV (Paris Perrotin, third edition 1857) and Oman VI (Oxford Clarendon 1922). Printed titles control edition/date, overriding Oman's aggregate catalogue 1902 label. Historical public-domain publications; no modern archive licence asserted. Interested memoirs/national syntheses and uninspected original returns remain explicit. Oman's French siege tables are derivative Belmas material, not extra independent witnesses. Detailed Belmas IV was not located within the bounded bibliography; no replacement family was used to erase that access gap.

All adopted passages/numbers are image-inspected. Narrative selections retain exact parent character ranges and OCR spelling, with whitespace collapsed only; manual numerical transcriptions retain source-specific dates/populations and image/parent hashes. One Altafulla endpoint was extended to complete its OCR word before final validation. The [raw notes](../data/raw/napoleonic-peninsula-1812-v1/NOTES.md) document reading and limits. Full books are retained, not asserted read. Use is draft evidence for all eight frozen `peninsula 1812` land entries, with no model input admission.

## Peninsula 1811 first pass, 2026-10-19

The [campaign record](research/peninsula-1811-first-pass-v1.md) appends **161 records**, reaching **4,237**: three unmodified full OCR parents, three metadata responses, three scan maps, 64 historical page images, three title images, 51 exact-range narrative selections and 34 manual numerical transcriptions. Existing Belmas I/III and Toreno IV parents are reused. All 4,076 prior records and pinned bytes remain unchanged.

New parents: Suchet II (Paris Anselin, second edition 1834), Oman IV (Oxford Clarendon 1911) and V (1914). Inspected titles override catalogue 1829/1902. Historical public-domain originals; no modern archive license asserted. Interested participant/national accounts, embedded reports and uninspected originals remain explicit. Augoyat's 1839 *Précis* was a bibliographic exclusion after title inspection, not evidence within Belmas or an added family.

All adopted passages and numbers are image-inspected. Narrative ranges are bound to the actual OCR page and preserve every parent character except whitespace; numerical transcriptions bind image/parent hashes and keep people/horse/formation populations distinct. The [raw notes](../data/raw/napoleonic-peninsula-1811-v1/NOTES.md) record navigation, scope and missing own-side returns. Full books are retained, not asserted read. Use: all 19 frozen `peninsula 1811` land entries through their full endpoints; draft evidence only, with no model input admission.

## Peninsula 1810 first pass, 2026-10-19

The [campaign record](research/peninsula-1810-first-pass-v1.md) appends **117 records**, bringing the registry to **4,076**: six unmodified full OCR parents, six metadata responses, six scan maps, 38 inspected historical page images, six title images and Marbot’s deposit verso, 36 exact-range narrative selections and 18 manual numerical/supplemental transcriptions. Existing Suchet I (1834 second edition) and Toreno III (1835) parents are reused. All 3,959 old records and pinned bytes remain unchanged.

New parents: Belmas I (1836) and III (1837), Oman III (1908), Marbot II (undated fifty-third edition, original-work deposit October 1891), Toreno IV (1835) and V (1837). Printed titles override catalogue date mismatches; Marbot’s printing is not falsely dated by its original deposit. Public-domain historical originals; interested national, institutional and participant narratives and uninspected underlying originals remain explicit.

All adopted numbers and passages are image-inspected. Narrative selections retain exact parent characters with whitespace collapsed only and recorded half-open ranges; manual figure transcriptions bind both parent and image hashes. OCR errors, incomplete local returns and the masked portion of Belmas I p.184 remain visible. The [raw notes](../data/raw/napoleonic-peninsula-1810-v1/NOTES.md) document uncited navigation, exclusions and the source-family limit. Full books are retained, not asserted read.

Use: all 11 frozen land entries of `peninsula 1810`, including the full Tortosa and Cádiz intervals. Draft evidence only; no model inputs admitted.

## Fifth Coalition 1809 first pass, 2026-10-19

The [campaign record](research/fifth-coalition-1809-first-pass-v1.md) appends **234 records**,
bringing the registry to **3,959**: nine complete OCR parents, nine metadata responses, nine
scan maps, **99 inspected image/manual-excerpt pairs** and nine title images. All prior 3,725
records and pinned files remain unchanged. Full OCR books are retained, not asserted read.

Parents: Pelet’s *Mémoires sur la guerre de 1809*, I–IV (1824, 1824, 1825, 1826); the Austrian
Kriegsarchiv’s *Krieg 1809*, I, *Regensburg* (1907); Welden’s *Der Krieg von 1809* (1872 reprint,
original preface 1819); anonymously printed *Das Heer von Inneröstreich* (1817, catalogue-attributed
to Hormayr); Sołtyk’s Polish campaign relation (1841); Hargrove’s Walcheren account (1812).
Printed title dates override catalogue mismatches. Public-domain originals; no assumed modern
license. Interested national/participant accounts and mediated underlying documents remain explicit.

All adopted digits and passages are image-inspected. Selected manual excerpts normalize typography,
line division, ordinal markers and table layout, retain locators and SHA-256 parent/image bindings,
and support marked English renderings. Scan labels and OCR are navigation only. The later
Kriegsarchiv Neumarkt–Ebelsberg volume was not located; volume I does not establish those later
actions. Checked uncited parent readings and excluded navigation material are documented in
[NOTES.md](../data/raw/napoleonic-fifth-coalition-1809-v1/NOTES.md). Three assigned families including
Bodart per entry; copies, volumes and embedded reports do not create independent witnesses.

Use: all 36 frozen land entries of `fifth-coalition 1809`. Drafts only; no model input admission.

## Peninsula 1809 first pass, 2026-10-19

The [campaign pass](research/peninsula-1809-first-pass-v1.md) appends **167 source records**,
bringing the registry to **3,725**: five complete unmodified OCR parents, five metadata captures,
five scan maps, **73 image/manual-excerpt pairs** and five title images, plus one order-heading image. The old 3,558 records
and pinned inputs remain unchanged; existing Toreno II, Saint-Cyr and Oman I parents are reused.

New parents: Jourdan’s memoirs (undated title, catalogue1899), Le Noble’s anonymous-title
1821 operations memoir (catalogue author attribution), Suchet I (second edition1834),
Toreno III (1835) and Oman II (1903). Suchet’s archive date1829 and Oman’s1902 do not describe
the scanned title pages. These are interested historical public-domain works; source-family
dependence is explicit. Toreno’s Portuguese accounts are mediation, not inspected originals.

All adopted passages/numbers were read on retained registered images; manual excerpts normalize
typography and line division explicitly, preserve original language and bind parent/image hashes.
Archive scan labels and OCR are navigation; printed pages control locators, including Toreno II’s
Valls misprint373 at leaf342. Pre-reading assignments, uncited navigation limits and the page
inventory are retained in the raw folder. No fourth family was added to resolve a gap.

## Peninsula 1808 first pass, 2026-10-19

The [campaign pass](research/peninsula-1808-first-pass-v1.md) appends **175 source records**:
seven complete unmodified OCR parents, seven metadata captures, six scan-data maps,
74 inspected image/manual-excerpt pairs and seven title images. The registry now contains
3,558 records. Existing source entries and raw inputs are unchanged.

New parents: Foy IV (1827), Toreno I/II (1835), Oman I (1902), Saint-Cyr's Catalonia journal
(1821), and Napoleon's Correspondance XVII/XVIII (both 1865, read on their title images).
All are historical public-domain publications. The two Toreno volumes are one family;
the two Napoleon volumes share the earlier official imperial family. Oman transmits
Neves through Arteche and uses Foy; embedded reports are not independent witnesses.

Every cited figure and passage was read on retained images. Manual excerpt records have
parent/image SHA bindings, explicit typography normalization and section-specific document
dates or nulls. IA page labels were unreliable; printed pagination controls locators.
Toreno I's scan-map retrieval failed; Toreno II XML is the unchanged archive ZIP member.
No modern text or invented replacement map was added. The full inventory and bibliographic
limits are in the retained NOTES.md and source registry.

The Valencia Foy p42 image/excerpt is retained for the explicit research-overrun appendix,
not used to evade the dossier's three-family gate. Incidental Foy Medina context is also
recorded. These are effort deviations, not additional independent corroboration. Own-side
returns, source disputes and missing army identities remain visible.

## Fourth Coalition 1807 first pass, 2026-10-19

The [campaign pass](research/fourth-coalition-1807-first-pass-v1.md) appends **197 records**:
91 inspected page images, 91 manual selected-excerpt transcriptions, five complete OCR parents
and ten Internet Archive metadata/scan-data captures. Existing Bodart and Höpfner III/IV parents
are reused without revision. Full paths, SHA-256, rights, parent/facsimile bindings, document
dates and inspection limits are in `data/sources.json`; retained input notes list the pages.

New parent families: Napoleon's *Correspondance*, XIV (1863) and XV (1864), one interested
imperial family; Whitelocke's 1808 trial publication (commercial shorthand, not claimed certified);
Groussac's *Santiago de Liniers* (1907), a retrospective Argentine history using trial material;
and Key-Åberg's Swedish diplomatic history (1890), with mediated military accounts. All were
published before 1930. Höpfner is Prussian war-archive history with mediated Russian and allied
figures. Embedded documents, volumes and translated orders are not extra independent families.

All quoted passages and numeric strength observations were read on retained images. Selected
narrative was also manually transcribed from images; it is explicitly not an OCR-range selection.
Initial provisional wrong-leaf/unused downloads were corrected or removed before registration;
no pre-existing snapshot or registry entry changed. New excerpt files have editorial notes and
section-date maps; source hashes and quote checks pass. Missing actual Spanish and Swedish
returns remain visible rather than treating treaty or reconstructed totals as observed strength.

## Trans-Mississippi 1862 first passes (cohort v2), 2026-09-25

The first passes for Sibley's New Mexico campaign, Pea Ridge, the White River, Cache River and the
operations north of the Boston Mountains add **46 records**:

- eleven NPS HTML/text pairs;
- Official Records Series I, Volumes IX and XIII: catalog metadata and full OCR;
- nineteen report selections, including compiled casualty returns labelled as the compiler's work;
- a Britton volume I selection.

This pass's Volume VIII and Britton volume I parents were deduplicated to the 1861 West
registrations (`or8-illinois-ocr-v1`, `britton-border-1-ocr-v1`), whose OCR is byte-identical. No
model inputs are changed.

**Review correction (TM-R2, TM-R3).** Two metadata-only successors correct dependency notes and
groups: `or13-cooper-newtonia-old-fort-wayne-selections-v2` (group `cooper-indian-territory-report`)
and `or13-hindman-cache-river-selections-v2` (Hindman names no author for "the detailed report").
Citations moved to them. The Trans-Mississippi 1863 Cooper record stays in
`cooper-indian-territory-1862-reports`, the same author family. The Britton volume I selection stays
in `britton-civil-war-on-border-1899` (TM-R1; see the W61-R14 note).

## Gulf and Louisiana 1862–63 first passes (cohort v2), 2026-09-25

The first passes for six campaigns add **50 records**: New Orleans, Baton Rouge, La Fourche (1862),
West Louisiana, Port Hudson and Taylor's 1863 operations. The records are:

- fourteen NPS HTML/text pairs;
- Official Records Series I, Volumes XV and XXVI Part 1, and Navies Volume 19: catalog metadata and
  full OCR;
- ten report selections;
- six selections from the registered Mahan and Irwin OCR.

This pass's Volume VI parent was deduplicated to the 1861 West registration, whose OCR is
byte-identical. No model inputs are changed.

## 1861 Eastern first passes (cohort v2), 2026-09-25

The first passes for six 1861 campaigns add **78 records**: Charleston Harbor, the Chesapeake,
Western Virginia, Manassas, the Carolina coast and McClellan's Northern Virginia operations (memos
`docs/research/{charleston,chesapeake,western-virginia,manassas,carolina-coast,northern-virginia}-1861-first-pass-v1.md`).
The records are:

- seventeen NPS HTML/text pairs;
- Nicolay, *The Outbreak of Rebellion* (1881): catalog metadata, full OCR and selections;
- Official Records Series I, Volumes I and II (University of California scans; the Illinois
  identifiers are Series II and III volumes) and Volume V: catalog metadata and full OCR;
- Official Records of the Navies, Series I, Volumes 4–6: catalog metadata and full OCR;
- twenty-seven report selections (thirty selections in all, with Nicolay's three).

No model inputs are changed.

## Plymouth and Fort Fisher first passes (cohort v2), 2026-09-25

The first passes for Plymouth (1864), the December 1864 Fort Fisher expedition and Fort Fisher and
Wilmington (1865) add **23 records**:

- five NPS HTML/text pairs;
- Official Records Series I, Volume XXXIII: catalog metadata and full OCR;
- Official Records of the Union and Confederate Navies, Series I, Volume 9: catalog metadata and
  full OCR;
- nine report selections, four of them from the registered Volumes XLII and XLVI Part 1.

Navies Volume 11 was found not to cover Plymouth; Volume 9 does. This pass's Volume XLVII Part 1
parent was deduplicated to the Carolinas registration, whose OCR is byte-identical. No model inputs
are changed.

## Appomattox and Waynesboro first passes (cohort v2), 2026-09-25

The first passes for the [Appomattox Campaign](research/appomattox-first-pass-v1.md) and
[Sheridan's Expedition to Petersburg](research/sheridan-petersburg-1865-first-pass-v1.md) add
**40 records**:

- fifteen NPS HTML/text pairs;
- new selections from the registered Humphreys and Pond OCR;
- eight report selections from the registered Volume XLVI Part 1 OCR.

No new volume or catalog record was registered, and no model inputs are changed.

## 1861 Western and Trans-Mississippi first passes (cohort v2), 2026-09-25

The first passes for six 1861 campaigns add **78 records**: Missouri, Eastern Kentucky, the Gulf
Blockading Squadron, Belmont, the Indian Territory and Northeast Missouri (memos
`docs/research/*-1861-first-pass-v1.md`). The records are:

- eighteen NPS HTML/text pairs and one empty template;
- Snead, *The Fight for Missouri* (1886), and Britton, *The Civil War on the Border*, volume I
  (1891 second edition): catalog metadata, full OCR and selections;
- Official Records Series I, Volumes III, IV, VI and VIII: catalog metadata and full OCR;
- twenty-five report selections, two of them from the registered Volume VII Cornell OCR.

The Illinois scans labelled Volumes III and IV are Series II and III volumes. The University of
California scans `warofrebellion03secrrich` and `warofrebellion04secrrich` were used instead,
confirmed from their title pages. No model inputs are changed.

**Author groups (review W61-R14).** Britton volume I (`britton-civil-war-border`) and volume II
(`britton-civil-war-border-1899`) are one witness family. Price's Lexington report
(`price-lexington-report`) is the same family as `price-camden-1864-report` and
`price-missouri-1864-reports`. The volume I and Price dependency notes that ask for reconciliation
at merge predate the merge; the records are left unchanged. The Trans-Mississippi 1862 pass
registered a third Britton volume I group name, `britton-civil-war-on-border-1899`; it is the same
family.

## Atlantic coast 1862–65 first passes (cohort v2), 2026-09-25

The first passes for nine Atlantic coast campaigns add **65 records**: Fort Pulaski, Charleston
1862, Tampa 1862, St. John's Bluff, Fort McAllister 1863, Charleston 1863, Hillsboro 1863,
Florida 1864 and St. Marks 1865 (memos `docs/research/<slug>-first-pass-v1.md`). The records are:

- fifteen NPS HTML/text pairs;
- Official Records Series I, Volumes XIV, XXVIII Part 1 and XXXV Part 1 (Illinois scans): catalog
  metadata and full OCR;
- Official Records of the Navies, Volumes 13, 14 and 17 (Trent University scans): catalog metadata
  and full OCR;
- Samuel Jones, *The Siege of Charleston*: catalog metadata, full OCR and three selections;
- eighteen report selections.

Each volume's number and part was checked against the catalog metadata and the OCR title page.

**Merge deduplication.** This pass fetched its own copies of Volumes VI and XLIX Part 1. The OCR
files were byte-identical to the registered parents (`or6-illinois-ocr-v1`,
`or49-1-illinois-ocr-v1`), so they were not registered again, and the duplicate catalog records
were dropped.

**Author groups.** Gillmore reuses `gillmore-petersburg-june-9-report` and Beauregard reuses
`beauregard-drewrys-bluff-report` (the older `or-beauregard` and `beauregard-bull-run-1861-reports` groups are the same family). Jones's book
reuses `samuel-jones-east-tennessee-reports`, the same person. No model inputs are changed.

## Trans-Mississippi 1863 first passes (cohort v2), 2026-09-25

The first passes for eight Trans-Mississippi campaigns of 1862–64 add **50 records**: Prairie
Grove, Marmaduke's first and second 1863 expeditions, the Indian Territory 1863, Quantrill's 1863
raid, Little Rock 1863, the northern Indian Territory 1863 and the Indian Territory 1864 (memos
`docs/research/<slug>-first-pass-v1.md`). The records are:

- fourteen NPS HTML/text pairs (the Middle Boggy Depot live page has an empty description and the
  wrong campaign and dates);
- six new selections from the registered Britton volumes I and II;
- fifteen selections from the registered Official Records Volume XXII Part 1 and one from Volume
  XXXIV Part 1.

**Merge deduplication.** This pass registered Britton volume I from a copy of the Trans-Mississippi
1862 drafting files, as `ia-britton-civil-war-border-1-metadata-v1` and
`britton-civil-war-border-1-ocr-v1`. The OCR was byte-identical to the registered parent
`britton-border-1-ocr-v1`, so it was not registered again; its selections point to that parent and
the duplicate catalog record was dropped. The Prairie Grove memo still names the drafting IDs.

**Author groups.** McNeil and Cooper reuse the Trans-Mississippi 1862 pass's groups; the older
`cooper-indian-territory-report` group is the same author. Hindman reuses
`hindman-mclemores-cove-reports`, Price reuses `price-missouri-1864-reports` (see the W61-R14 note)
and Marmaduke has one new group, `marmaduke-1863-reports`. `williams-cabin-creek-1863-report`
(James M. Williams) and `williams-east-tennessee-reports` (John S. Williams) are different authors. No model
inputs are changed.

## 1864 Eastern small operations first passes (cohort v2), 2026-09-25

The first passes for four 1864 Virginia campaigns add **30 records**: the Rapidan (Morton's Ford),
the Kilpatrick–Dahlgren raid (Walkerton), Crook and Averell's raid (Cloyd's Mountain, Cove
Mountain) and Lynchburg (New Market, Piedmont, Lynchburg) (memos
`docs/research/<slug>-first-pass-v1.md`). The records are:

- seven NPS HTML/text pairs;
- four selections from Official Records Series I, Volume XXXIII, and eight from the registered
  Volume XXXVII Part 1;
- four selections from the registered Humphreys (*From Gettysburg to the Rapidan*, `humphreys-ocr-v2`)
  and Pond texts.

**Merge deduplication.** This pass fetched its own copy of Volume XXXIII. The OCR was
byte-identical to the registered parent `or33-illinois-ocr-v1`, so it was not registered again, and
the duplicate catalog record was dropped.

**Author groups.** Sigel's 1864 dispatches reuse `sigel-carthage-report` and Breckinridge's reuse
`breckinridge-baton-rouge-1862-report`; Crook, Averell, Early, Kilpatrick, Lee, Humphreys and Pond
reuse their existing groups. Walkerton is scoped to the March 2 ambush; the raid is context. No
model inputs are changed.

## Frontier and Texas coast first passes (cohort v2), 2026-09-25

The first passes for nine campaigns add **66 records**: the Sioux uprising of 1862, the Texas
coast 1862, Galveston 1863, Cache Valley 1863, the Sioux (Dakota) 1863 expeditions, the Texas
coast 1863, Sully's 1864 expedition, Sand Creek 1864 and Brazos Santiago 1865 (memos
`docs/research/<slug>-first-pass-v1.md`). The records are:

- fourteen NPS HTML/text pairs;
- Official Records Series I, Volumes XLVIII Part 1 and L Part 1: catalog metadata and full OCR;
- Bancroft, *History of Utah* (1889), and the Joint Committee's *Massacre of Cheyenne Indians*
  (1865): catalog metadata and full OCR;
- thirty selections, some from the registered Volumes XXII Part 1 and XLI Part 1.

**Merge deduplication.** This pass fetched its own copies of Volumes XIII, XV and XXVI Part 1 and
Navies Volume 19. The OCR files were byte-identical to the registered parents
(`or13-illinois-ocr-v1`, `or15-illinois-ocr-v1`, `or26-1-illinois-ocr-v1`, `orn19-trent-ocr-v1`), so
they were not registered again, and the duplicate catalog records were dropped.

**Author groups.** Magruder reuses `magruder-big-bethel-reports`. Sibley, Sully and Crocker each
have one group across campaigns. `sibley-sioux-reports` and `sibley-new-mexico-1862-reports` both
carry the author string "Henry H. Sibley" but are separate groups: the reports come from opposite
sides of different campaigns. Neither the author strings nor the frozen commander table separates
the two: the table gives the identical full name "Henry Hastings Sibley" to the Confederate NM001
commander and to the Union MN002 and ND001–ND003 commander. The groups are kept apart on the
reports' content; whether the NM001 name is a frozen-table error is not resolved. The committee
report and Smith's testimony, printed in one volume, are treated as separate families. No Dakota,
Shoshone, Cheyenne or Arapaho account was obtained; no Confederate account of Palmito Ranch was
found in the inspected report list. No model inputs are changed.

**Review correction (frontier review), 2026-09-25.** Six metadata-only successors supersede
`or15-davis-galveston-selections-v1` and `or15-magruder-galveston-selections-v1` (FRC-01, stale
parent-registration note); `ia-bancroft-utah-metadata-v1`, `bancroft-utah-ocr-v1` and
`bancroft-utah-bear-river-selections-v1` (FRC-07, unsupported "First edition"; the selection is
reparented to `bancroft-utah-ocr-v2`); and `joint-committee-sand-creek-report-selections-v1`
(FRC-14, the report's dependence on Smith's testimony). Each successor is the `-v2` of its record.
Raw files, hashes and ranges are unchanged.

## 1864 Western small operations first passes (cohort v2), 2026-09-25

The first passes for ten 1864 campaigns add **58 records**: North Alabama (Athens), Meridian,
Dalton, Forrest's West Tennessee and Mississippi operations, Morgan's Kentucky raid, Burbridge's
and Stoneman's raids into Southwest Virginia, Breckinridge in East Tennessee and the Lake Village
expedition (memos `docs/research/<slug>-first-pass-v1.md`). The records are:

- fifteen NPS HTML/text pairs;
- twenty-seven report selections from the registered Official Records Volumes XXXII Part 1,
  XXXIV Part 1, XXXIX Part 1 and XLV Part 1;
- one selection from the registered Jordan and Pryor OCR (`jordan-memphis-selections-v1`).

No new parent volumes were needed. **Author groups.** Forrest, Sturgis, Sherman, Thomas, Johnston,
Jordan and Pryor, and Breckinridge reuse existing groups; Johnston's October 20, 1864 report is the
same document as the registered Atlanta selection. Seventeen authors have new groups, Burbridge
with one group for both his selections. The Fort Pillow and Saltville killings are recorded as each
source's statement; no characterization or count is adopted. No model inputs are changed.

## Livermore v2 transcription (v2 strength ledger), 2026-09-25

Under the owner's v2 source decision
([record](../data/estimates/owner-decision-v2-sources-2026-09-25.json)), **33 records** add
Livermore's *Numbers and Losses* entries that match cohort-v2 decisive engagements:

- 32 page images, `livermore-p{N}-image-v1` for printed pp. 77, 101, 104, 109, 110 and 113–139
  (Internet Archive page index n(N+11), checked against the item's page-number map and each image
  header; downscaled with `sips -Z 1600`, as in v1);
- `livermore-transcription-v2`, which reproduces every section of `livermore-transcription-v1`
  byte for byte and adds one section per new page. Wilson's Creek, Pea Ridge and Prairie Grove
  are printed on pages that already had v1 sections without those entries, so they are added as
  `p78-supplement`, `p79-supplement` and `p95-supplement`.

34 entries match 44 engagements; the match table is recorded with the v2 strength ledger. Figures
are transcribed as printed, including fractions whose arithmetic does not agree with the totals
(Deep Bottom, Fort Wagner). Summary Tables A and B (pp.140–142) are not registered, as in v1. The
v1 transcription and ledger are unchanged.

## Carolinas Campaign first pass (cohort v2), 2026-09-25

The [first pass](research/carolinas-first-pass-v1.md) adds **23 records**:

- five NPS HTML/text pairs;
- Official Records Series I, Volume XLVII Part 1 (`warofrebellion471unit`): catalog metadata and
  full OCR; the imprint year is illegible in OCR and left null;
- ten report and return selections, including the compiled Union casualty return, used as the
  single targeted follow-up for three records;
- one new Cox selection, reusing the registered *March to the Sea* OCR.

No model inputs are changed.

## Price's Missouri Expedition, Mobile Bay, Mobile and Wilson's Raid first passes (cohort v2), 2026-09-25

The first passes for [Price's Missouri Expedition](research/price-missouri-first-pass-v1.md),
[Mobile Bay](research/mobile-bay-first-pass-v1.md), [Mobile](research/mobile-first-pass-v1.md) and
[Wilson's Raid](research/wilson-raid-first-pass-v1.md) add **44 records**:

- fifteen NPS records (Glasgow's page is an empty template);
- Andrews, *History of the Campaign of Mobile* (1867): catalog metadata, full OCR and one
  selection;
- new selections from the registered Britton volume II, Mahan and Jordan and Pryor texts;
- Official Records Series I, Volumes XLI Part 1 and XLIX Part 1: catalog metadata and full OCR;
- five report selections.

**Merge deduplication.** This pass was drafted in parallel with the Camden and Franklin-Nashville
passes. It had fetched its own copies of Britton volume II and OR XXXIX Part 1. The OCR files were
byte-identical to the registered parents (`britton-civil-war-border-2-ocr-v1`,
`or39-1-illinois-ocr-v1`), so they were not registered again. This pass's selections point to
those parents, and its duplicate catalog-metadata records were dropped. The memos still name the
IDs used during drafting. No model inputs are changed.

## Bermuda Hundred and Richmond-Petersburg first passes (cohort v2), 2026-09-25

The first passes for [Bermuda Hundred](research/bermuda-hundred-first-pass-v1.md) and
[Richmond-Petersburg](research/petersburg-first-pass-v1.md) add **70 records**:

- twenty-four NPS HTML/text pairs;
- two Humphreys selections, reusing the registered *Virginia Campaign* OCR;
- Official Records Series I, Volumes XL, XLII and XLVI, Part 1 of each: catalog metadata and full
  OCR;
- fourteen report selections from Volumes XXXVI (Part 2), XL, XLII and XLVI.

Meade's November 1, 1864 report stays in its Overland group. Lee's dispatches across three
volumes share one group. No model inputs are changed.

## Red River and Camden first passes (cohort v2), 2026-09-25

The first passes for the [Red River Campaign](research/red-river-first-pass-v1.md) and the
[Camden Expedition](research/camden-first-pass-v1.md) add **34 records**:

- twelve NPS HTML/text pairs;
- Irwin, *History of the Nineteenth Army Corps* (1892), and Britton, *The Civil War on the Border*,
  volume II (1899): catalog metadata, full OCR and one selection each;
- Official Records Series I, Volume XXXIV Part 1: catalog metadata, full OCR, and Taylor's and
  Price's report selections.

No Scribner volume covers either campaign. No model inputs are changed.

## Franklin-Nashville and Savannah first passes (cohort v2), 2026-09-25

The first passes for [Franklin-Nashville](research/franklin-nashville-first-pass-v1.md) and
[Savannah](research/savannah-first-pass-v1.md) add **51 records**:

- thirteen NPS HTML/text pairs;
- Cox, *The March to the Sea; Franklin and Nashville* (1882): catalog metadata, full OCR and two
  selections;
- Official Records Series I, Volumes XXXIX Part 1, XLIV and XLV Part 1: catalog metadata and full
  OCR for each;
- fifteen report selections.

No model inputs are changed.

## Atlanta Campaign first pass (cohort v2), 2026-09-25

The [first pass](research/atlanta-first-pass-v1.md) adds **47 records**:

- sixteen NPS HTML/text pairs;
- Cox, *Atlanta* (1882): catalog metadata, full OCR and one selection;
- Official Records Series I, Volume XXXVIII, Parts 2 and 3: catalog metadata and full OCR for
  each;
- eight report selections: Johnston, Hood, Cleburne, Logan, Hardee, Schofield, Steedman and
  Kilpatrick.

The registry is now **736 entries / 715 raw paths**, preserving the previous **689/668**. No model
inputs are changed.

## Early's Raid and Sheridan's Valley first passes (cohort v2), 2026-09-25

The first passes for [Early's Raid](research/early-raid-first-pass-v1.md) and
[Sheridan's Valley Campaign](research/sheridan-valley-first-pass-v1.md) add **46 records**:

- fifteen NPS HTML/text pairs;
- Pond, *The Shenandoah Valley in 1864* (1883): catalog metadata, full OCR and two selections;
- Official Records Series I, Volume XXXVII Part 1 and Volume XLIII Part 1: catalog metadata and
  full OCR for each;
- eight report selections.

The Volume XLIII scan used is `warofrebellion431unit_0`; the identifier without the suffix is
Volume XLVII Part 2. The registry is now **689 entries / 668 raw paths**, preserving the previous
**643/622**. No model inputs are changed.

## Overland Campaign first pass (cohort v2), 2026-09-25

The [first pass](research/overland-first-pass-v1.md) adds **34 records**:

- eleven NPS HTML/text pairs;
- Humphreys, *The Virginia Campaign of '64 and '65* (1883): catalog metadata, full OCR and one
  selection;
- Official Records Series I, Volume XXXVI, Parts 1 and 2: catalog metadata and full OCR for each;
- five report selections: Meade, Sheridan and Hampton from Part 1, and Butler and Wild from Part 2.

The registry is now **643 entries / 622 raw paths**, preserving the previous **609/588**. No model
inputs are changed.

## Best-estimate ledger, 2026-09-25

One record is added: `livermore-transcription-v1`, a manual transcription of the Livermore
entry lines and derivation notes, made from the 25 registered page images, one section per
printed page. It is the text cited for Livermore figures, because the OCR merges note markers
into numbers. The registry is now **609 entries / 588 raw paths**, preserving the previous
**608/587**. No model inputs are changed.

## Reported-strength scoping, 2026-09-25

The [scoping memo](research/reported-strength-scoping-v1.md) adds **27 records**: Livermore's
*Numbers and Losses* (1901) catalog metadata, full OCR and 25 downscaled page images of
printed pp.78–107 (Internet Archive `numberslosses00liverich`). Figures were read from the
images because the OCR merges note markers into numbers. The registry is now **608 entries /
587 raw paths**, preserving the previous **581/560**. No model inputs are changed.

## Operations about Dandridge review correction, 2026-09-25

One `metadata_only` revision (DAN-R4) supersedes `or32-1-longstreet-dandridge-selections-v1`
with `-v2`, removing Lawton's indorsement from its author and dependency note because the
selected range ends before it. Raw files, hashes and ranges are unchanged; the registry
is now **581 entries / 560 raw paths**.

## Operations about Dandridge first pass, 2026-09-25

The [three-record memo](research/dandridge-first-pass-v1.md) adds **12 records**, bringing
the registry to **580 entries / 560 raw paths**, preserving the previous **568/548**. Three
NPS battle HTML/text pairs remain in the NPS/CWSAC family. Official Records Series I
Volume XXXII Part 1 (Internet Archive `warofrebellion321unit`) is pinned with catalog
metadata, full OCR and Sturgis and Longstreet selections; new Sturgis and Martin
selections reuse `or31-1-illinois-ocr-v1`. Character ranges and whitespace-only
normalization reproduce all sections. No model inputs are changed.

## Mine Run Campaign first pass, 2026-09-25

The [one-record memo](research/mine-run-first-pass-v1.md) adds **4 records**, bringing the
registry to **568 entries / 548 raw paths**, preserving the previous **564/544**. One NPS
battle HTML/text pair remains in the NPS/CWSAC family. A new Humphreys Chapter III
selection reuses `humphreys-ocr-v2`, and a new Lee selection reuses
`or29-1-illinois-ocr-v1`. Character ranges and whitespace-only normalization reproduce
all sections. No model inputs are changed.

## Chattanooga-Ringgold Campaign first pass, 2026-09-25

The [two-record memo](research/chattanooga-ringgold-first-pass-v1.md) adds **9 records**,
bringing the registry to **564 entries / 544 raw paths**, preserving the previous
**555/535**. Two NPS battle HTML/text pairs remain in the NPS/CWSAC family. Official
Records Series I Volume XXXI Part 2 (Internet Archive `warofrebellion312unit`) is pinned
with catalog metadata, full OCR and Bragg and Cleburne selections; a new Cist selection
reuses `cist-cumberland-ocr-v1`. Character ranges and whitespace-only normalization
reproduce all sections. No model inputs are changed.

## Knoxville Campaign first pass, 2026-09-25

The [three-record memo](research/knoxville-first-pass-v1.md) adds **9 records**, bringing
the registry to **555 entries / 535 raw paths**, preserving the previous **546/526**. Three
NPS battle HTML/text pairs remain in the NPS/CWSAC family. Burnside, Longstreet and Parke
selections reuse `or31-1-illinois-ocr-v1`. Character ranges and whitespace-only
normalization reproduce all sections. No model inputs are changed.

## Memphis & Charleston Railroad review correction, 2026-09-25

One `metadata_only` revision (MC-04) supersedes `or31-1-chalmers-collierville-selections-v1`
with `-v2`, correcting its inspection note about McCulloch's and Slemons's reports. Raw
files, hashes and ranges are unchanged; the registry is now **546 entries / 526 raw
paths**.

## Averell's Raid first pass, 2026-09-25

The [one-record memo](research/averell-raid-first-pass-v1.md) adds **4 records**, bringing
the registry to **545 entries / 526 raw paths**, preserving the previous **541/522**. One
NPS battle HTML/text pair remains in the NPS/CWSAC family. Averell and Echols selections
reuse `or29-1-illinois-ocr-v1`. Character ranges and whitespace-only normalization
reproduce all sections. No model inputs are changed.

## Memphis & Charleston Railroad first pass, 2026-09-25

The [one-record memo](research/memphis-charleston-first-pass-v1.md) adds **4 records**,
bringing the registry to **541 entries / 522 raw paths**, preserving the previous
**537/518**. One NPS battle HTML/text pair remains in the NPS/CWSAC family. Hatch and
Chalmers selections reuse `or31-1-illinois-ocr-v1`. Character ranges and whitespace-only
normalization reproduce all sections. No model inputs are changed.

## Reopening the Tennessee River first pass, 2026-09-25

The [one-record memo](research/reopening-tennessee-first-pass-v1.md) adds **6 records**,
bringing the registry to **537 entries / 518 raw paths**, preserving the previous
**531/512**. One NPS battle HTML/text pair remains in the NPS/CWSAC family. Official
Records Series I Volume XXXI Part 1 (Internet Archive `warofrebellion311unit`) is pinned
with catalog metadata, full OCR and a Bratton selection; a new Cist selection reuses
`cist-cumberland-ocr-v1`. Character ranges and whitespace-only normalization reproduce
all sections. No model inputs are changed.

## Bristoe Campaign first pass, 2026-09-25

The [five-record memo](research/bristoe-first-pass-v1.md) adds **16 records**, bringing
the registry to **531 entries / 512 raw paths**, preserving the previous **515/496**. Five
NPS battle HTML/text pairs remain in the NPS/CWSAC family. Official Records Series I
Volume XXIX Part 1 (Internet Archive `warofrebellion291unit`) is pinned with catalog
metadata, full OCR and Stuart, Hill and Lee selections; a new Humphreys selection reuses
`humphreys-ocr-v2`. Character ranges and whitespace-only normalization reproduce all
sections. No model inputs are changed.

## Morgan's Raid review correction, 2026-09-25

Three `metadata_only` revisions supersede `or23-1-burnside-morgan-raid-selections-v1`,
`or23-1-hobson-morgan-raid-selections-v1` and `or23-1-shackelford-morgan-raid-selections-v1`
with `-v2`, carrying the TL-R7 imprint correction and reparenting them to
`or23-1-illinois-ocr-v2`. Raw files, hashes and ranges are unchanged; the registry is now
**515 entries / 496 raw paths**.

## East Tennessee Campaign first pass, 2026-09-25

The [two-record memo](research/east-tennessee-first-pass-v1.md) adds **8 records**, bringing
the registry to **512 entries / 496 raw paths**, preserving the previous **504/488**. Two
NPS battle HTML/text pairs remain in the NPS/CWSAC family. Foster, Samuel Jones, Burnside
and Williams selections reuse `or30-2-illinois-ocr-v1`. Character ranges and
whitespace-only normalization reproduce all sections. No model inputs are changed.

## Chickamauga Campaign first pass, 2026-09-25

The [three-record memo](research/chickamauga-first-pass-v1.md) adds **12 records**, bringing
the registry to **504 entries / 488 raw paths**, preserving the previous **492/476**. Three
NPS battle HTML/text pairs remain in the NPS/CWSAC family. Official Records Series I
Volume XXX Part 2 (Internet Archive `warofrebellion302unit`) is pinned with catalog
metadata, full OCR and Hill, Hindman and Bragg selections; a new Cist selection reuses
`cist-cumberland-ocr-v1`. Character ranges and whitespace-only normalization reproduce
all sections. No model inputs are changed.

## Gettysburg review correction, 2026-09-25

Three `metadata_only` revisions (GB-R11) supersede `ia-humphreys-metadata-v1`,
`humphreys-ocr-v1` and `humphreys-gettysburg-rapidan-selections-v1` with `-v2`,
replacing an unsupported chief-of-staff start date and an anachronistic dependence on the
printed Official Records. Raw files, hashes and ranges are unchanged; the registry is now
**492 entries / 476 raw paths**.

## Tullahoma review correction, 2026-09-25

Three `metadata_only` revisions (TL-R7) supersede `ia-or23-1-illinois-metadata-v1`,
`or23-1-illinois-ocr-v1` and `or23-1-bate-hoovers-gap-selections-v1` with `-v2`,
recording the OCR imprint year 1889. Raw files, hashes and ranges are unchanged; the
registry is now **489 entries / 476 raw paths**. The three Morgan's Raid OR selections
still carry the v1 edition text pending that campaign's review.

## Morgan's Raid first pass, 2026-09-25

The [three-record memo](research/morgans-raid-first-pass-v1.md) adds **12 records**, bringing
the registry to **486 entries / 476 raw paths**, preserving the previous **474/464**. Three
NPS battle HTML/text pairs remain in the NPS/CWSAC family. Duke's *History of Morgan's
Cavalry* (Internet Archive `historyofmorgans00duke`) is pinned with catalog metadata, full
OCR and a selection; Burnside, Hobson and Shackelford selections reuse
`or23-1-illinois-ocr-v1`. Character ranges and whitespace-only normalization reproduce
all sections. No model inputs are changed.

## Tullahoma Campaign first pass, 2026-09-25

The [one-record memo](research/tullahoma-first-pass-v1.md) adds **6 records**, bringing
the registry to **474 entries / 464 raw paths**, preserving the previous **468/458**. One
NPS battle HTML/text pair remains in the NPS/CWSAC family. Official Records Series I
Volume XXIII Part 1 (Internet Archive `warofrebellion231unit`) is pinned with catalog
metadata, full OCR and a Bate selection; a new Cist selection reuses
`cist-cumberland-ocr-v1`. Character ranges and whitespace-only normalization reproduce
all sections. No model inputs are changed.

## Gettysburg Campaign first pass, 2026-09-25

The [ten-record memo](research/gettysburg-first-pass-v1.md) adds **28 records**,
bringing the registry to **468 entries / 458 raw paths**, preserving the previous
**440/430**. Ten NPS battle HTML/text pairs remain in the NPS/CWSAC family. Official
Records Series I Volume XXVII Part 2 (Internet Archive `warofrebellion272unit`) is pinned
with catalog metadata, full OCR, and Lee and Stuart selections, each its own independence
group. Humphreys' *From Gettysburg to the Rapidan* (`cu31924030917177`) is pinned with
metadata, OCR and one selection, and a new Doubleday selection reuses `doubleday-ocr-v1`.
Character ranges and whitespace-only normalization reproduce all sections. No model
inputs are changed.

## Chancellorsville review correction, 2026-09-25

One `metadata_only` revision (CV-R1/R2) supersedes `doubleday-chancellorsville-selections-v1`
with `-v2`, correcting its inspection note's page statements. Raw files, hashes and
ranges are unchanged; the registry is now **440 entries / 430 raw paths**.

## Grant's Operations Against Vicksburg review correction, 2026-09-25

Six `metadata_only` revisions (VB63-R9) supersede `ia-or24-2-illinois-metadata-v1`,
`or24-2-illinois-ocr-v1` and the Dennis, McCulloch, Reid and Walker selections with
`-v2` records whose edition quotes the garbled imprint in full ("1 SS  9.", outside
the selected title ranges). Raw files, hashes and ranges are unchanged; the registry
is now **439 entries / 430 raw paths**.

## Streight's Raid first pass, 2026-09-25

The [one-record memo](research/streights-raid-first-pass-v1.md) adds **4 records**,
bringing the registry to **433 entries / 430 raw paths**, preserving the previous
**429/426**. One NPS battle HTML/text pair remains in the NPS/CWSAC family. Two new
selections reuse pinned parents: Cist (`cist-cumberland-ocr-v1`) and Jordan and Pryor
Chapter IX (`jordan-pryor-forrest-ocr-v1`). Character ranges and whitespace-only
normalization reproduce all sections. No model inputs are changed.

## Chancellorsville Campaign first pass, 2026-09-25

The [three-record memo](research/chancellorsville-first-pass-v1.md) adds **12 records**,
bringing the registry to **429 entries / 426 raw paths**, preserving the previous
**417/414**. Three NPS battle HTML/text pairs remain in the NPS/CWSAC family. Doubleday's
*Chancellorsville and Gettysburg* (Internet Archive `chancellorsville00doubuoft`) is
pinned with catalog metadata, full OCR and one selection. Three report selections (Lee,
Sedgwick, Early) reuse the pinned `or25-1-illinois-ocr-v1`, each its own independence
group. Character ranges and whitespace-only normalization reproduce all sections. No
model inputs are changed.

## Grant's Operations Against Vicksburg (1863) first pass, 2026-09-25

The [ten-record memo](research/vicksburg-1863-first-pass-v1.md) adds **38 records**,
bringing the registry to **417 entries / 414 raw paths**, preserving the previous
**379/376**. Ten NPS battle HTML/text pairs remain in the NPS/CWSAC family. Catalog
metadata and full OCR are pinned for Official Records Series I Volume XXIV Parts 1 and 2
and Volume XXII Part 1 (Internet Archive `warofrebellion241unit`, `242unit`, `221unit`);
the Part 2 imprint year is garbled in OCR and not substituted. Eleven report selections
(Bowen, Sherman, Forney/Hébert, Gregg, Johnston, Pemberton, Dennis, McCulloch, Reid,
Walker, Holmes), each its own independence group, and one Greene selection reusing
`greene-mississippi-ocr-v1` complete the additions. Character ranges and
whitespace-only normalization reproduce all sections. No model inputs are changed.

## Cavalry Operations along the Rappahannock first pass, 2026-09-25

The [one-record memo](research/rappahannock-cavalry-first-pass-v1.md) adds **6 records**,
bringing the registry to **379 entries / 376 raw paths**, preserving the previous
**373/370**. One NPS battle HTML/text pair remains in the NPS/CWSAC family. The Official
Records Series I Volume XXV Part 1 catalog metadata and full OCR
(`or25-1-illinois-ocr-v1`, Internet Archive `warofrebellion251unit`) are pinned as a
shared container, with two selections: Averell's report and Fitz Lee's report, letter
and orders, each its own independence group. Character ranges and whitespace-only
normalization reproduce all sections. No model inputs are changed.

## Longstreet's Tidewater Operations first pass, 2026-09-25

The [four-record memo](research/tidewater-first-pass-v1.md) adds **12 records**,
bringing the registry to **373 entries / 370 raw paths**, preserving the previous
**361/358**. Four NPS battle HTML/text pairs remain in the NPS/CWSAC family. Four new
selections reuse the pinned `or18-illinois-ocr-v1` parent, one per reporting commander
(Foster, D. H. Hill, Peck and French with Longstreet's indorsement), each its own
independence group. Character ranges and whitespace-only normalization reproduce all
sections. No model inputs are changed.

## Middle Tennessee first pass, 2026-09-25

The [five-record memo](research/middle-tennessee-first-pass-v1.md) adds **12 records**,
bringing the registry to **361 entries / 358 raw paths**, preserving the previous
**349/346**. Five NPS battle HTML/text pairs remain in the NPS/CWSAC family. Two new
selections reuse pinned parents: Cist Chapter IX (`cist-cumberland-ocr-v1`) and Jordan
and Pryor Chapter VIII (`jordan-pryor-forrest-ocr-v1`). Character ranges and
whitespace-only normalization reproduce all sections. No model inputs are changed.

## Operations Against Vicksburg (1862–63) first pass, 2026-09-24

The [two-record memo](research/vicksburg-1862-first-pass-v1.md) adds **5 records**,
bringing the registry to **349 entries / 346 raw paths**, preserving the previous
**344/341**. Two NPS battle HTML/text pairs remain in the NPS/CWSAC family. One new
Greene selection reuses the pinned `greene-mississippi-ocr-v1` parent and holds the
title/preface and two Chapter III passages. Character ranges and whitespace-only
normalization reproduce all sections. No model inputs are changed.

## Forrest West Tennessee first pass, 2026-09-24

The [two-record memo](research/forrest-west-tennessee-first-pass-v1.md) adds **7 records**,
bringing the registry to **344 entries / 341 raw paths**, preserving the previous
**337/334**. Two NPS battle HTML/text pairs remain in the NPS/CWSAC family. Jordan and
Pryor's 1868 *Campaigns of Lieut.-Gen. N. B. Forrest* adds a `jordan-pryor-forrest-1868`
family: public catalog metadata, full OCR (Google-digitized Harvard copy) and one
selection holding the title/preface and three Chapter VII passages. Forrest's prefatory
note accepts responsibility for most of the narrative, so the family is not
independent of him. Character ranges and whitespace-only normalization reproduce all
sections. No model inputs are changed.

## Goldsboro first pass, 2026-09-24

The [three-record memo](research/goldsboro-first-pass-v1.md) adds **10 records**,
bringing the registry to **337 entries / 334 raw paths**, preserving the previous
**327/324**. Three NPS battle HTML/text pairs remain in the NPS/CWSAC family. Official
Records Series I, Volume XVIII (Illinois scan) adds catalog metadata and full OCR in
an `or-series-i-volume-xviii` container, and two sectioned report selections:
Foster's three reports (`foster-goldsborough-reports`) and G. W. Smith's five
(`gw-smith-goldsborough-reports`), with section-specific document dates. OCR errors
are retained exactly; the garbled compiler casualty return was not used. No model
inputs are changed.

## Fredericksburg first pass, 2026-09-24

The [one-record memo](research/fredericksburg-first-pass-v1.md) adds **3 records**, bringing
the registry to **327 entries / 324 raw paths**, preserving the previous **324/321**.
One NPS battle HTML/text pair remains in the NPS/CWSAC family. One new Palfrey
selection derivative reuses the pinned `palfrey-antietam-ocr-v1` parent and holds the
title/preface and seven bounded Chapter IV passages; its dependency note omits the
unsupported claim that Palfrey served in the campaign. Character ranges and
whitespace-only normalization reproduce all sections. No model inputs are changed.

## Stones River first pass, 2026-09-24

The [two-record memo](research/stones-river-first-pass-v1.md) adds **5 records**, bringing
the registry to **324 entries / 321 raw paths**, preserving the previous **319/316**.
Two NPS battle HTML/text pairs remain in the NPS/CWSAC family. One new Cist selection
derivative reuses the pinned `cist-cumberland-ocr-v1` parent; its metadata and OCR
are unchanged, and it holds the title/preface and five bounded passages. Character
ranges and whitespace-only normalization reproduce all sections. Cist is an
interested retrospective history by Rosecrans's staff officer; quoted reports are
not separately inspected originals. No model inputs are changed.

## Iuka and Corinth first pass, 2026-09-24

The [three-record memo](research/iuka-corinth-first-pass-v1.md) adds **9 records**,
bringing the registry to **319 entries / 316 raw paths**, preserving the previous
**310/307**. Three NPS battle HTML/text pairs remain in the NPS/CWSAC family. Francis
Vinton Greene's 1882 *The Mississippi* adds a `greene-mississippi-1882` family: public
catalog metadata, full OCR and one selection derivative holding the title/preface
and two bounded Chapter II passages. Character ranges and whitespace-only
normalization reproduce all sections. Greene was not a participant and founded the
book on the Official Records; quoted reports are not separately inspected
originals. No model inputs are changed.

## Maryland first pass, 2026-09-24

The [campaign memo](research/maryland-first-pass-v1.md) adds **9 records**, bringing
the registry to **310 entries / 307 raw paths**, preserving the previous **301/298**.
Three NPS battle HTML/text pairs remain in the NPS/CWSAC family. Francis Winthrop
Palfrey's 1882 *The Antietam and Fredericksburg* adds a
`palfrey-antietam-fredericksburg-1882` family: public catalog metadata, full OCR and
one selection derivative holding the title/preface and four bounded passages.
Character ranges and whitespace-only normalization reproduce all sections; OCR
errors, misread page markers and footnotes are retained. All selections were read,
without print, map, roster or whole-book verification. Palfrey was a Union
participant who used advance sheets of the Official Records; quoted reports are not
separately inspected originals. The dependency note's claim that Palfrey served in this campaign
is not shown in the inspected text (review advisory A3); the record itself is unchanged. MD003's
existing sources are unchanged. No model
inputs are changed.

## Northern Virginia first pass, 2026-09-24

The [six-record memo](research/northern-virginia-first-pass-v1.md) adds **15 records**,
bringing the registry to **301 entries / 298 raw paths**, preserving the previous
**286/283**. Six NPS battle HTML/text pairs remain in the NPS/CWSAC family. John
Codman Ropes's 1881 *The Army under Pope* adds a `ropes-army-under-pope-1881` family:
public catalog metadata, full OCR and one selection derivative holding the
title/preface, ten bounded battle passages and Appendix D. Character ranges and
whitespace-only normalization reproduce all sections; OCR errors, running headers,
one garbled page and map-label text are retained. All selections were read, without
print, map, roster or whole-book verification. Ropes is a retrospective history
written from the Federal standpoint; quoted reports are not separately inspected
originals. Casualty, result-label and knowledge disputes remain visible. No model
inputs are changed.

## Heartland Offensive first pass, 2026-09-24

The [five-record memo](research/heartland-first-pass-v1.md) adds **13 records**, bringing
the registry to **286 entries / 283 raw paths**, preserving the previous **273/270**.
Five NPS battle HTML/text pairs remain in the NPS/CWSAC family. Henry M. Cist's
1882 *The Army of the Cumberland* adds a new `cist-cumberland-1882` family: public
catalog metadata, full OCR and one selection derivative. That derivative holds the
title/preface and five bounded battle passages. Character ranges and whitespace-only
normalization reproduce all sections; OCR errors, running headers and map-label text
are retained. All selections were read, without claiming print, map, roster or
whole-book verification. Cist is an interested retrospective Union history; quoted
reports and participant accounts are not separately inspected originals. Result-field,
casualty, chronology and rank conflicts remain visible. No model inputs are changed.

## Valley first pass, 2026-09-20

The [seven-record memo](research/valley-first-pass-v1.md) adds **14 records**, bringing
the registry to **273 entries / 270 raw paths**, preserving the previous **259/256**.
Six NPS battle HTML/text pairs and the empty Princeton HTML diagnostic remain in
the NPS/CWSAC family. One new selection derivative reuses the pinned Allan 1880
OCR for six battles: title/preface plus six bounded passages. Previous metadata,
OCR and Hancock selections stay unchanged. Character ranges and whitespace-only
normalization reproduce all sections; OCR errors and footnotes are retained.
All selections were read, without claiming print, map or whole-book verification.
Allan's interested retrospective history and embedded reports are one family,
not separately inspected originals. Princeton retains only frozen NPS/CWSAC
evidence; the empty page and unsuccessful shared-book keyword lookup establish
no historical facts. Source disputes, incomplete casualties, reported beliefs
and changing populations remain visible. No model inputs are changed.

## Peninsula first pass, 2026-09-20

The [16-record memo](research/peninsula-first-pass-v1.md) adds **36 source records**,
bringing the registry to **259 entries / 256 raw paths**, preserving all previous
**223/220**. Fifteen NPS battle HTML/text pairs, the empty VA020 HTML diagnostic,
and one Drewry's Bluff park-history HTML/text pair stay in the NPS/CWSAC family.
VA020A has no live narrative. Webb's 1881 *The Peninsula* contributes catalog, full
OCR and thirteen sectioned selections (title/preface and twelve battle/context
passages), serving fourteen land records. His participant recollections and
collation of reports are retrospective; original documents and maps were not
inspected. The November 1881 preface does not date individual passages.

All retained selections were read; exact character ranges and whitespace-only
normalization preserve the OCR without claiming print fidelity. No new maps or
images were inspected. Hampton Roads' naval follow-up could not be downloaded
(NHHC certificate/404 and NOAA 403); search snippets supply no evidence. Both
naval records retain one family, the land records two, with independence
unestablished. Source conflicts, hospital/vessel populations and June 30 overlap
remain explicit. No frozen cohort, source, model or admission input is replaced.

## New Madrid/Memphis first pass, 2026-09-20

The [two-battle memo](research/mississippi-joint-first-pass-v1.md) adds seven
records, bringing the registry to **223 entries / 220 raw paths**, preserving all
previous **216/213**. The live MO012 HTML is an empty-template retrieval diagnostic;
it supplies no battle evidence. Memphis has a complete NPS HTML/text pair.
Mahan's *The Gulf and Inland Waters* adds a Gutenberg catalog, full HTML and
normalized text, and selected text with exact parent offsets. Read title/preface,
two Island No. 10 passages and the Memphis passage including its letter reference.
Each battle uses two families and one targeted shared-history follow-up.

The edition is **1898**, with 1883 copyright and a June 1883 preface, not a
contemporary battle document. Gutenberg provides a corrected digital transcription;
our transforms preserve its characters apart from whitespace normalization.
Original reports/letters, maps and print were not inspected. Section dates stay
null; later NPS dependence is unestablished. The memo preserves surrender-date
differences, missing personnel/casualty definitions, separate command roles and
vessels versus crews. All earlier source records remain unchanged; no feature
is admitted.

## Burnside campaign first pass, 2026-09-20

The [five-battle memo](research/burnside-first-pass-v1.md) records all frozen
members of Burnside's North Carolina Expedition. Thirteen new artifacts bring
the registry to **216 entries / 213 raw paths**, preserving all previous
**203/200**: five NPS HTML/text pairs, Woodbury catalog metadata and full OCR,
and one sectioned text selection. Read every summary, the catalog/title/preface,
and six selected battle-context passages. Each battle uses two retained families;
Woodbury is one interested, non-eyewitness author across the campaign, and NPS
summaries/table copies share a family. His source documents were not inspected.
No facsimile or map was checked. Character ranges replay whitespace-only
selection; OCR errors and source disagreements remain visible. Reported dates,
strength populations, outcomes and casualty differences are not silently resolved.
The shared history served the one targeted follow-up per battle; additional
original orders, returns and historical adjudication remain deferred. No source
is overwritten and no model feature is admitted.

## Eastern Kentucky first pass, 2026-09-20

The [campaign memo](research/eastern-kentucky-first-pass-v1.md) records Middle
Creek and Mill Springs together. Ten new source records bring the registry to
**203 entries / 200 raw paths**, preserving all previous **193/190**: NPS
HTML/text pairs for both battles and the Crittenden article, Cornell/Internet
Archive catalog and full Official Records VII OCR, and Garfield/Thomas selections.
Each battle uses NPS/CWSAC plus its Union commander's report family; reprints and
the shared compilation are not additional witnesses. Read all retained selections;
no print facsimile, casualty-table layout, original manuscript or cited modern
book was inspected. Report dates are section-specific. Exact character ranges
replay whitespace-only extraction; OCR errors remain. The OCR imprint is 1882,
while the catalog's 1880 is a collection date. Original Confederate evidence,
matched strengths, source disputes and exact clocks remain deferred after one
targeted report-recovery follow-up per battle. Drafts admit no model features.

## Hancock first pass, 2026-09-20

The [bounded pass](research/hancock-first-pass-v1.md) adds five records: NPS
MD001 HTML/text, Internet Archive catalog metadata for Allan's 1880 history, its
complete OCR parent and two selected sections in one text file. The registry is
**193 entries / 190 raw paths**, preserving all previous **188/185**. NPS remains
in `nps-cwsac`; Allan's three artifacts form one `allan-valley-1880` family.
Independence between the two families is unestablished. Both selected book sections
and the full NPS summary were read, but no original report, map or facsimile was
inspected. OCR errors are preserved; selection ranges and hashes reproduce the
text without claiming print fidelity. The original-report follow-up was inaccessible.
The draft retains the January 4/5 approach discrepancy, 25-versus-zero casualties,
and unknown opening personnel/information. No existing source or model input changes.
Separate Astra `xhigh` [review](../artifacts/review-results/hancock-86abaf3-astra-xhigh-v1/review.md)
accepted all 11 claims with no required corrections; this is digital text/OCR review,
not print verification or historical adjudication.

## Cockpit Point first pass, 2026-09-20

The [bounded pass](research/cockpit-point-first-pass-v1.md) adds two NPS HTML
snapshots and two extracted text selections: the VA100 battle detail and the
Potomac Heritage Cockpit Point narrative. All share `nps-cwsac` with the pinned
tables; this pass retains **one source family**, with no independent confirmation.
The registry is **188 entries / 185 raw paths**, preserving all earlier records.
Both selected texts were fully inspected and replayed from their HTML parents;
no image, map, original report or facsimile was inspected. The attempted Navy
follow-up was not retained as evidence. Unknown opening personnel, combat supply
and information stay explicit, and January's nondecisive outcome is separate
from the later March evacuation. No raw evidence or model input is replaced.
Separate Astra `xhigh` [review](../artifacts/review-results/cockpit-point-1d96e40-astra-xhigh-v1/review.md)
accepted all 10 claims with no required corrections; it remains digital-text review
of one source family, not historical adjudication.

## Bounded river-campaign first pass, 2026-09-20

The [campaign memo](research/river-campaign-first-pass-v1.md) adds eight source
records: a complete Grant memoir HTML download with its license, one selected
paragraph transcript, and HTML/text pairs for NPS Fort Henry, Fort Donelson and
Corinth I. The registry now contains **184 entries / 181 raw paths**. All previous
records and raw inputs remain unchanged. Grant's selections and the three NPS
summaries were inspected as digital text; no print facsimile was checked.

Each new dossier uses **two source families**: NPS/CWSAC and Grant. The NPS
snapshots share `nps-cwsac` with the pinned table. The memoir shares `or-grant`
with Grant's existing report to avoid treating one author's later narrative as
an independent witness. Chapters and formats add no families. Independence
between the two families is not established by this bookkeeping. The memoir is
an interested retrospective account; original reports cited inside it were not
thereby inspected. Document dates remain null; the preface date does not date
the chapters. Full paragraphs preserve context, not endorsement of every claim.

The three new schema-v1 dossiers add prose observations, not typed/admitted
strengths. Proposed expeditions, late forces, prisoners and retrospective enemy
estimates remain separate. Live zeros, campaign-like date fields, casualty
mismatches and the unexplained Corinth raid wording remain unresolved; the
frozen tables and cohort are not migrated or overwritten. Separate Astra `xhigh`
[review](../artifacts/review-results/river-campaign-0cc3b1b-astra-xhigh-v1/review.md) accepted all 33 new
claims with no required corrections; its extraction replay remains digital-only.


## Shiloh contact and location packet, 2026-09-20

The [versioned packet](research/shiloh-contact-location-v1.md) adds 32 source
entries: nine selected participant-report transcriptions, one Reed excerpt file,
16 full-page facsimiles, two LOC map JPEGs, two verbatim catalog JSON responses
and two selected map-label transcriptions. The preparation registry has 85 entries and
82 distinct raw paths. Earlier 53 entries and their raw inputs are unchanged.
Full participant reports were read as OCR context across 16 OR pages; the visual
check covers selected opening passages on 12 of those pages and four Reed pages.
The contextual OCR is retained separately from the manually checked excerpts.
See the packet for exact inspection coverage, dated/undated report distinctions,
parent hashes, map locators, dependence limits and the offline reference audit.

The maps are attributed to the US Army Department of the Tennessee and to
Frémaux with Beauregard's endorsement. Catalog year 1862 does not establish
pre-contact creation or knowledge. One map distinguishes morning/night and the
other covers April 6–7 without a clock-specific legend; neither proves a B0
perimeter or full population. Map/catalog/transcription records remain in the
associated army reporting dependence group. No source is counted as independent
because it has a second image, catalog record or transcription.

The [separate review and literal correction addendum](research/shiloh-contact-location-corrections-v1.md)
add `or-prentiss-opening-v2` and `loc-85690890-readings-v2`, preserving their v1
records and images. Only `commander` → `commandant` and `Hornets` → `Hornet`
change. The registry at that correction has **87 entries / 84 raw paths**; the two versions
do not add witnesses, change dates or alter any historical assertion.

The [precontact-segmentation packet](research/shiloh-precontact-segmentation-v1.md)
adds nine selected text records and 15 page images, preserving all prior entries.
The prepared registry had **111 entries / 108 raw paths**. Ten attributed assertions
have 24 exact passage anchors; selected passages/context were visually inspected
on 19 pages, reusing four scans. Hardee’s retrospective report is dated February 7,
1863; Ricker’s uncertain printed date remains null. Contemporary orders, report
claims and later editorial headings remain distinct. The working precursor rule
is a research recommendation; the Saturday Howell link is unresolved.
The [literal correction addendum](research/shiloh-precontact-segmentation-corrections-v1.md)
adds `or-april4-march-orders-v2` for two image-confirmed Jordan wording corrections.
All 111 prior entries are preserved; the registry at that correction has **112 entries /
109 raw paths**. One PS05 quote has an explicit correction overlay; all 24 anchors
replay with unchanged document dates and historical interpretation.

The [Howell trace](research/shiloh-howell-trace-v1.md) adds seven selected text
sources, 11 page images and three exact HTML snapshots, preserving all 112 prior
entries. That packet's registry has **133 entries / 130 raw paths**. Four new book
transcriptions cover Medkirk's 1886 letter, Worthington's disputed testimony
selections and undated Abstract, and Reed's GPO 1903 printing. Three modern web
sources preserve one NPS plaque transcription and two NARA archival guides.
Seven assertions have 14 anchors; 12 retained pages were visually inspected.
No direct participant-to-Reed link or Saturday-to-Sunday continuity is established.

The [regimental and post comparison](research/shiloh-regimental-posts-v1.md) adds
five selected text sources (17 historical sections) and 13 whole-page facsimiles,
preserving all 133 prior entries. Its prepared registry has **151 entries / 148 raw
paths**. Seven assertions bind 21 anchors / 19 source-section pairs; 16 retained
pages were visually inspected including three reused pages. Reid's 1868 compilation,
Lemmon's speech delivered in 1875, Worthington's undated appended trial allegations
and additional 1872 excerpts, and Buell's retrospective map remain distinct source
families with explicit dependencies. New excerpts from the same publication are
not new witnesses. The overnight lead has no established Howell post match; no
historical feature is admitted.
The [review correction](research/shiloh-regimental-posts-corrections-v1.md) adds one
map text version restoring three literal occurrences in two sections. All 151
prepared entries remain intact. The registry at that stage has **152 entries / 149 raw
paths**; two explicit quote overlays replay the 21 anchors without changing dates
or interpretations. A corrected version is not another historical witness.

The [Reid provenance trace](research/shiloh-reid-provenance-v1.md) identifies the publisher collection process and Miller's general editorial role, but no original 46th Ohio witness. Lindsey supplies a later wording parallel with independence unestablished. Five assertions bind 11 anchors / 10 source-locator pairs, ten retained page images and one text-only LOC catalog snapshot. All earlier evidence is preserved; the registry at that stage has 164 entries / 161 raw paths and zero feature admission. Separate Astra `xhigh` [review and primary assessment](../artifacts/review-results/shiloh-reid-1c498e0-astra-xhigh-v1/primary-assessment.md) accept all five bounded assertions with two nonblocking catalog clarifications: use the retained Agate letters label and provider page/line locators; material format and printed pagination remain unverified.

The twelve records added by the Reid provenance trace comprise two selected book transcriptions (six sections),
nine whole-page images and one LOC extraction JSON. The catalog PDF was not
downloaded; its parent hash is null. Its raw hash binds only retained text.

The [Agate comparison](research/shiloh-agate-comparison-v1.md) locates two historical reprints with 1864 title imprints, supporting a Reid/Agate account dated April 9, 1862. Its inspected opening reports Saturday skirmishing but does not supply the later B/K overnight narrative or identify its witness/post. The original Gazette issue remains uninspected. Five assertions bind 16 anchors / 12 source-section pairs across 11 inspected images; the registry now has 176 entries / 173 raw paths, with zero feature admission. Separate Astra `xhigh` [review and primary assessment](../artifacts/review-results/shiloh-agate-73e26d4-astra-xhigh-v1/primary-assessment.md) accept all five bounded historical assertions; the sole documentation inventory finding is corrected and closed by primary verification. The original issue, overnight witness and continuity remain unresolved.

The Agate comparison adds twelve records: two selected book transcriptions
containing eleven historical sections and ten whole-page images. One reused Reid
page brings the inspected-image total to eleven.

Prioritize original reports, contemporary orders and correspondence, then
independently authored scholarship. Record competing estimates and account
dependencies. Do not treat search snippets, model recollection, or an unsourced
online ranking as a historical source. The [research prompt](../prompts/research-dossier.md)
sets the extraction rules; the [evidence contract](evidence-contract.md) defines review.

## Shiloh enrichment, 2026-09-20

Eight sectioned text sources and two facsimiles were added without changing any
earlier raw input. See the [research memo](research/shiloh.md) for findings and open
questions, and the registry for exact URLs, parent hashes and transformations.

| Source family | Inspected material retained | Use and dependency |
|---|---|---|
| [Official Records I.X.1](https://archive.org/details/1warofrebellion10secrrich) | Grant, Buell and Beauregard report excerpts; Union p.112 and Confederate p.396 return transcriptions and scans | Contemporary reports compiled/published in 1884; commanders' reports are interested participant accounts |
| [Official Records I.X.2](https://archive.org/details/2warofrebellion10secrrich) | Halleck to Grant, March 20 (pp.50–51) and April 5 (p.94) | Issued orders; receipt and later modifications require separate evidence |
| [M. F. Force, *From Fort Henry to Corinth*](https://www.gutenberg.org/ebooks/24438) | Preface and pp.178–180 including correction in footnote 3 | Original 1881 history; author explicitly relies on official reports and other accounts |
| [Gudmens and Staff Ride Team, *Staff Ride Handbook for the Battle of Shiloh*](https://archive.org/details/DTIC_ADA445681) | Selected government narrative pp.84–85, 100, 113 and appendix heading p.137 | Army teaching history drawing on Official Records and later histories; overlapping evidence |

The Army report documentation gives 2004, while its library catalog data uses
2005. Both labels are retained in metadata rather than silently harmonized.
Force's original work dates to 1881; the accessible ebook derives from a later
facsimile. No modern facsimile foreword was copied. Accounts quoted by Force or
the handbook are secondhand unless separately registered and inspected.

The two large Official Records volumes and the Army PDF were downloaded for local
inspection but are not vendored. Parent-file hashes identify the exact downloads
used. Report excerpts use pypdf-extracted OCR with whitespace collapsed, preserving
OCR misspellings. Tables and Halleck's orders were transcribed from rendered pages;
their transformations are explicit. The two full table-page PNGs allow review of
headings and omissions, and have their own source hashes. They are not additional
independent testimony. Snapshots can be restored from Git; `fetch` does not silently
regenerate them from mutable book downloads.

The p.112 abstract, p.396 return, and Halleck orders are not clean numeric rows by
themselves. Dates, column meanings, omissions and disagreement notes are retained
with the extracted quantities. Source IDs and section IDs are validated together:
a quote on another page in the same file cannot satisfy a declared citation.
Manual transcription and exact passage matching still require an independent
entailment/error audit. This pass has not completed that review.

## Confederate return follow-up, 2026-09-20

Reports Nos.136 and 137 in Official Records I.X.1, printed pp.398–399 (PDF
pp.422–423), were visually inspected in the same checksum-verified parent volume.
Two versioned selected-column transcriptions and two entire-page facsimiles were
added. All previous raw inputs, IDs and hashes remain unchanged. See the
[comparison and migration record](research/shiloh-confederate-returns.md).

Both returns are signed by Bragg with a bracketed June 30 submission/forwarding
date; their headings respectively describe the April 3 march and an April 10
after-battle return. These dates and population columns remain distinct. Report
136 notes Hill's Monday arrival, and report 137 describes losses and arrivals of
Carroll's brigade and previously detached cavalry. Neither supplies a numerical
reconciliation with p.396. Report 137's infantry effective and enlisted-for-duty
subtotals also disagree with the printed corps rows; both readings are retained.

The new sources keep `or-beauregard` as their independence group because they
belong to the same army reporting chain. Bragg's signature and the additional
scans do not establish independent corroboration. The scans were rendered with
pypdfium2 and rotated for reading; that optional local research tool is not a
runtime or test dependency. The NPS 44,968 total remains untraced, and no
independent historical review is claimed.

## Union availability follow-up, 2026-09-20

Eight new sectioned text snapshots and four Reed table facsimiles preserve the
inspected evidence without replacing any of the earlier 21 source records or
files. The [unit-by-phase audit](research/shiloh-union-availability.md) gives exact
locators, parent hashes, findings and migration. The new return-detail snapshot
adds Sixth Division component rows from the already pinned OR p.112 scan.

New participant excerpts cover Wallace (April 12), Prentiss (November 17 after
captivity), Chambers (April 24), Reid (date unstated in inspected heading), and
Rousseau (April 12). Dates of reports are separate from dates of events. Shared
reporting environments remain visible in independence groups; a different author
does not establish independent evidence. Selected prose is manually transcribed
from rendered pages, with whitespace normalized and line-wrap hyphens removed.

Reed's *The Battle of Shiloh and the Organizations Engaged*, revised 1909, is a
later government compilation explicitly based on Official Records. Its table
asterisks, mixed dates and stated present-for-duty-as-engaged convention remain
visible. A detachment note bridges 7,564 to 5,837, but does not explain Force's
6,500 or prove the Army handbook's 5,800 derivation. Reed's Fifteenth Michigan
narrative conflicts with his April 6 recapitulation; this is not adjudicated away.
The table scans preserve pp.93 and 96-98, rendered with pypdfium2 and rotated for
reading. The rendering library is only a research tool, not a runtime dependency.

Michigan's report **for 1862**, dated December 24, was published in **1863**.
Its p.41 supports a reported April 5 arrival of the Fifteenth Infantry and losses
over the two-day battle. It does not validate Force's Sunday-only casualty
allocation. The inspected scan, rather than a modern AI transcription or a search
snippet, is the evidence. Its underlying regimental returns have not been traced.
No new independent review record or canonical opening-strength estimate is claimed.

## Army of the Ohio reinforcement follow-up, 2026-09-20

Twelve sectioned text snapshots and five full-page facsimiles extend the registry
from 33 to 50 sources. All earlier records and raw files remain unchanged. The
[crossing and strength audit](research/shiloh-ohio-reinforcements.md) records exact
locators, parent hashes, phase distinctions and the archived dossier migration.
Participant reports cover Nelson, Ammen, Grose, Anderson, Jones, both Edward and
Alexander McCook, Crittenden, Wood, Garfield and a supplement to Buell. Ammen's
separately printed diary has event dates but no established composition date in
the inspected passages; the April 10 report dateline is not assigned to the diary.

Manual transcriptions retain the conflicting crossing clocks and preserve each
author's distinction between landing, formation and action. Nelson's action
table and the compiler's March return have different periods and populations.
Their full OR pp.326-327 facsimiles retain headings, component rows and exclusions.
Reports within Nelson's command share `or-nelson`; other Ohio army reports retain
`or-buell`. These dependence flags do not certify independent corroboration
between groups or between authors.

Reed's pp.100-102 facsimiles preserve mixed return dates, missing brigade reports,
approximation marks and Wagner's estimated late-arrival strength. McCook is
7,553 in the detail table but 7,552 in the recap; the latter produces the printed
17,918 army total. Neither reading is silently corrected or treated as a dawn
census. Reed's note j quotes an undated Buell letter that has not been separately
inspected; that secondhand lead has no new typed troop observation. The existing
Force estimate and the handbook's untraced 600-person Sunday contingent remain
visible. No independent historical review or enriched model input is claimed.

## Reviewed metadata corrections, 2026-09-20

The [bounded correction pass](research/shiloh-review-corrections.md) implements
four findings from the recorded separate AI review. All 50 earlier source entries
and raw files are preserved. Three metadata-only revisions reuse existing files:
`or-ammen-crossing-v2`, `or-nelson-reinforcements-v2` and
`or-union-return-detail-v3`. The registry therefore has 53 records and 50 distinct
raw paths; these versions add no witnesses or independent corroboration.

The first two replace an overly broad report date with section-specific dates,
retaining null diary/compiler dates. The third links the shared OR p.112 image
and aligns the same-return dependence group. Each new entry binds its predecessor's
full metadata hash. Current citations select the corrected IDs; archived dossiers
and the frozen review bundle keep the old records. Dossier schema v3 separately
records source estimation qualifiers while preserving every numerical observation.

## Upstream force tables for strength ledger v3, 2026-10-06

Eleven files from Arnold's *American Civil War Battle Data* at the already-pinned commit `3a6020d`
were fetched explicitly and pinned unmodified in `data/raw/arnold-tables-v1/`, with SHA-256 in
`data/sources.json` (license CC-BY-4.0 per the pinned package metadata):

- force tables:
  - `arnold-cws2-forces` and `arnold-cwss-forces`, in the `nps-cwsac` group;
  - `arnold-bodart1908-forces` and `-battles`, in `bodart-kriegs-lexikon-1908`;
  - `arnold-clodfelter-forces` and `-battles`, in `clodfelter-warfare-armed-conflicts-2008`;
  - `arnold-livermore-forces` and `-battles`, in `livermore-numbers-losses`, used only to cross-check
    the project's Livermore transcription;
- Arnold's concordances, registered as JSON: `arnold-bodart1908-to-cwsac`,
  `arnold-clodfelter-to-cwsac` and `arnold-livermore-to-cwsac`.

Each registry entry records the upstream schema's population definition and the dependence caveat
(CWS2 is NPS's own update of the CWSAC report; Clodfelter likely draws on Livermore and NPS). Use is
limited to the v3 ledger's grade D fill ([addendum](ledgers-v3.md)).

## Bodart's Kriegs-Lexikon for the Napoleonic frame, 2026-10-06

237 records pinned in `data/raw/bodart-1908-v1/`, all in the `bodart-kriegs-lexikon-1908` group:

- from Internet Archive item `bub_gb_A0kNAAAAYAAJ`:
  - the ABBYY OCR text (`bodart-1908-ocr-v1`) and item metadata (`bodart-1908-ia-metadata-v1`);
  - the page-number map (`bodart-1908-page-numbers-v1`);
  - IA's OCR page index and search text, gzip-compressed (`bodart-1908-ocr-pageindex-v1`,
    `bodart-1908-ocr-searchtext-v1`);
  - 228 page images, `bodart-1908-p{NNN}-image-v1`, for pp. 45–48 and 267–490, downscaled to 1600 px;
- three page images of the second copy `bub_gb_Eo4DAAAAYAAJ`, pp. 337–339
  (`bodart-1908-eo4d-p{337,338,339}-image-v1`), where the first scan hides an edge;
- the sectioned manual transcription `bodart-1908-transcription-v1`. It has one section per printed
  page and an editorial `transcription-note` section. Its sections have no document dates, as the work
  is a 1908 compilation.

Rights: the Internet Archive marks both items with the Public Domain Mark 1.0. Use: the frozen
[Napoleonic frame](napoleonic-frame.md). Arnold's machine-readable Bodart table, registered for
ledger v3, is a separate derived file and is not used for the frame. No model inputs are changed.


## Alombert and Colin and Krauss for the 1805 first pass, 2026-10-17

73 records pinned in `data/raw/napoleonic-third-coalition-1805-v1/` for batch 1a of the
`third-coalition 1805` first pass (Wertingen, Günzburg and Haslach):

- **Alombert and Colin**, *La campagne de 1805 en Allemagne* (Section historique de l'État-major
  de l'armée, 1902–1908), group `alombert-colin-1805`. The French official history, which prints
  French returns, orders, reports and journals.
  - The Internet Archive OCR of t. II (`alombert-colin-t2-ocr-v1`, item
    `alombert-la-campagne-de-1805-en-allemagne-v-2`) and of t. III vol. 1
    (`alombert-colin-t3a-ocr-v1`, item `alombert-la-campagne-de-1805-en-allemagne-v-3-pt-1`).
  - The sectioned selection `alombert-colin-t3a-selections-v1`, with ten sections:
    `wertingen-intro`, `gunzburg-intro`, `haslach-intro`, `austrian-command`, `orders-8-oct`,
    `murat-report-8-oct`, `belliard-and-klein-8-oct`, `orders-9-oct`, `malher-report-10-oct` and
    `haslach-documents`.
  - 22 page images, each with a transcription of its figures: t. II pp. 162, 163, 165 and 166 (the
    corps returns at the crossing of the Rhine), and t. III vol. 1 pp. 29, 33–35, 47, 49, 50, 52–54,
    313, 318, 329, 507, 510, 511, 515 and 516.
- **Krauss**, *1805. Der Feldzug von Ulm* (Vienna, 1912), group `krauss-feldzug-ulm-1912`. An
  Austrian general's history from the Kriegsarchiv files, which draws on Alombert and Colin for
  French orders and movements.
  - The OCR (`krauss-1912-ocr-v1`, item `1805ieachtzehnhu00krau`).
  - The selection `krauss-1912-selections-v1`, with seven sections: `austrian-command`,
    `wertingen-combat`, `wertingen-strength-and-mission`, `gunzburg-austrians-9-oct`,
    `gunzburg-combat`, `austrians-10-11-oct` and `haslach-combat`.
  - 12 page images with figure transcriptions: pp. 341, 342, 366, 368, 369, 371, 377, 387, 402,
    404, 405 and 409.

The page images are single pages downscaled to 1600 px. Each transcription holds only the
sentences that carry figures, read from the image rather than the OCR. Each selection records its
parent's character ranges, and the source check rebuilds it from them. The OCR of t. III vol. 2
was fetched but is not registered, as it has not yet been read.

Rights: the Internet Archive marks the Alombert and Colin items with the Public Domain Mark 1.0.
Krauss was published in 1912; the catalogue gives the author's dates as 1862–1938. Use: the drafts
for B363a–c. No model inputs are changed.


## Alombert and Colin t. III vol. 2 and Krauss for the Ulm phase of 1805, 2026-10-17

100 records pinned in `data/raw/napoleonic-third-coalition-1805-v1/` for batch 1b of the
`third-coalition 1805` first pass (the Ulm phase, Parsdorf to Eschenau):

- **Alombert and Colin**, group `alombert-colin-1805` (see the entry above).
  - The Internet Archive OCR of t. III vol. 2 (`alombert-colin-t3b-ocr-v1`, item
    `alombert-la-campagne-de-1805-en-allemagne-v-3-pt-2`), fetched in batch 1a and held back until
    read. It prints the reports and journals of the Ulm phase and of Murat's pursuit.
  - The sectioned selection `alombert-colin-t3b-selections-v1`, with nine sections:
    `parsdorf-12-oct`, `elchingen-loison-report`, `elchingen-hermann-note`, `memmingen-soult`,
    `ulm-capitulation`, `herbrechtingen-16-oct`, `neresheim-17-oct`, `trochtelfingen-18-oct` and
    `eschenau-20-oct`.
  - The selection `alombert-colin-t3a-ulm-selections-v1` from the t. III vol. 1 OCR, with seven
    sections: `parsdorf-intro`, `elchingen-intro`, `memmingen-intro`, `ulm-investment-intro`,
    `pursuit-intro`, `ulm-council-intro` and `ulm-prisoners-intro`.
  - 30 page images, each with a transcription of its figures: t. II p. 161 (the 4th corps'
    return at the crossing of the Rhine); t. III vol. 1 pp. 67, 68, 75, 80, 83, 89, 95, 97, 102,
    103, 217 and 229; t. III vol. 2 pp. 661–663, 730, 750, 771, 773, 774, 1199, 1201, 1214, 1217,
    1218, 1222, 1224, 1253 and 1255.
- **Krauss**, group `krauss-feldzug-ulm-1912` (see the entry above).
  - The selection `krauss-1912-ulm-selections-v1` from the registered OCR, with seven sections:
    `kienmayer-12-oct`, `munich-12-oct`, `parsdorf-memmingen-13-oct`, `memmingen-elchingen`,
    `ulm-capitulation`, `werneck-pursuit` and `ulm-surrender`.
  - 18 page images with figure transcriptions: pp. 449, 454–457, 461, 470, 473, 475, 483, 484,
    486–488, 492, 495, 498 and 499.

The Internet Archive serves the t. II and t. III vol. 2 page images at 794 × 1123 pixels, so
resizing them to 1600 px on the longest side enlarged them; this adds no detail. The t. III vol. 1
and Krauss images were served larger and downscaled. Each image record's `snapshot_transform` says
which, and the `rights` text of the t. III vol. 2 records and of the t. II p. 161 pair says the
same. As in batch 1a, each transcription holds the passages that carry figures (and, where its
note says so, a few sentences without them), read from the image rather than the OCR; p. 161's
holds the whole return. Each selection records its parent's character ranges.

**Erratum to the batch 1a entry.** The four t. II page images registered in batch 1a
(`alombert-colin-t2-p162-image-v1`, `-p163-`, `-p165-` and `-p166-`) were also served at
794 × 1123 pixels and enlarged, not downscaled. Their `snapshot_transform`, the `rights` text they
share with `alombert-colin-t2-ocr-v1` and the entry's sentence "The page images are single pages
downscaled to 1600 px" are wrong on this point. The committed records stay as pinned; the files,
hashes and transcriptions are unaffected.

Rights: as in the entry above. Use: the drafts for B364a–d, B365a, B365b, B365d and B366a. No
model inputs are changed.


## Koch and Angeli for the Italian engagements of 1805, 2026-10-17

62 records pinned in `data/raw/napoleonic-third-coalition-1805-v1/` for batch 1c of the
`third-coalition 1805` first pass (Verona, Caldiero, Pojano and Castelfranco):

- **Koch**, *Mémoires de Masséna*, t. V (Paris, 1850), group `koch-memoires-massena`. A French
  history of Masséna's campaigns, written by its title page from the papers he left and from the
  Dépôt de la guerre and the Dépôt des fortifications. It prints French documents as pièces
  justificatives.
  - The Internet Archive OCR (`koch-massena-t5-ocr-v1`, item `mmoiresdemassen00massgoog`), of a New
    York Public Library copy digitised by Google.
  - The sectioned selection `koch-massena-t5-selections-v1`, with six sections: `verona-18-oct`,
    `caldiero-prelude`, `caldiero-29-oct`, `caldiero-30-oct-to-2-nov`, `castelfranco` and `errata`.
  - 18 page images, each with a transcription: pp. 80, 83, 84, 89, 94, 97, 103–105, 108, 109, 129
    and 130 of the narrative; pp. 368–370, pièce justificative VI, the army's order of battle of
    18 October 1805; and pp. 375 and 376, pièce justificative VII, General Duhesme's report.
- **Angeli**, *Erzherzog Carl von Österreich als Feldherr und Heeresorganisator*, Bd. III (Vienna and
  Leipzig, 1897), group `angeli-erzherzog-carl-1897`. An Austrian history written from the
  Kriegsarchiv files on commission from the Archduke's sons and grandsons; its numbered source notes
  cite the files.
  - The OCR (`angeli-1897-bd3-ocr-v1`, item `erzherzogcarlvo02angegoog`), of a University of Michigan
    copy digitised by Google.
  - The selection `angeli-1897-bd3-selections-v1`, with nine sections: `verona-18-oct`,
    `caldiero-position`, `caldiero-29-oct`, `caldiero-30-oct`, `caldiero-31-oct`,
    `retreat-and-pojano`, `rohan-march`, `source-notes-52-76` and `source-note-95`.
  - 11 page images with transcriptions: pp. 73, 74 (the first part of the table of the Austrian
    army's positions on 13 October), 88, 92, 93, 115, 134, 135, 149, 150 and 183.

**Dependence.** Angeli's source notes for all four actions cite pages of Koch's t. V (notes 52, 62,
63, 65, 66, 68, 76 and 95; page numbers read in the OCR), and for Castelfranco Koch is the only
source he cites in the passages read. Angeli is therefore not independent of Koch for these actions,
and each parent's `dependency_note` says so. Bodart's figures match or round Angeli's at Caldiero and
Pojano and are not treated as independent of them there; the Angeli record lists the figures of
Bodart's that are not Angeli's.

The page images are single pages, served larger than 1600 px and downscaled. Unlike batches 1a and
1b, each transcription holds the whole page or a continuous passage of it, less any sentences its
note names, read from the image rather than the OCR; tables are transcribed row by row. Each
selection records its parent's character ranges. Both OCRs keep Google's front-matter notice, which
asks for non-commercial use and for the attribution watermark to be kept; each record's `rights`
text says so. The Internet Archive holds another copy of Angeli's Bd. III
(`erzherzogcarlvo03carlgoog`, the item named in the pass's plan), which was not used.

Rights: Koch was published in 1850, and Angeli in 1897 (the catalogue gives his dates as
1829–1904); the Internet Archive marks both items NOT_IN_COPYRIGHT. Use: the drafts for B365c,
B367a, B367b and B369b. No model inputs are changed. The registry now holds 2,084 records.


## Moriggl and Victoires et conquêtes for the Tyrol and Vorarlberg, 2026-10-17

52 records pinned in `data/raw/napoleonic-third-coalition-1805-v1/` for batch 1d of the
`third-coalition 1805` first pass (Scharnitz and Dornbirn):

- **Moriggl**, *Der Feldzug des Jahres 1805 und seine Folgen für Oesterreich überhaupt und für
  Tirol insbesonders* (Innsbruck, 1861), group `moriggl-feldzug-1805-tirol`. The Tyrolean account
  by Alois Moriggl, early-mass priest at Zirl, begun as a monograph on the French invasion at the
  Leutasch and Scharnitz. His preface lists unprinted sources, among them Swinburne's papers, the
  Seefeld diary, Dipauli's notes and statements of surviving defenders, and printed ones, among
  them the *Oesterreichische militärische Zeitschrift* and the *Sammler*.
  - The Internet Archive OCR (`moriggl-1861-ocr-v1`, item `bub_gb_mz5BAAAAYAAJ`), of a Harvard
    College Library copy digitised by Google that binds Bände I–III with continuous pagination.
    The Fraktur OCR garbles many letters and page numbers.
  - The sectioned selection `moriggl-1861-selections-v1`, with nine sections: `source-list`,
    `scharnitz-orders-3-nov`, `archduke-orders-4-nov`, `scharnitz-2-3-nov`,
    `scharnitz-reinforcement-3-nov`, `scharnitz-assault-4-nov`, `leutasch-4-nov`, `seefeld-5-nov`
    and `vorarlberg-capitulation`. Within `leutasch-4-nov` the parent repeats pp. 348–349 once in
    a second, more garbled OCR; both copies are kept, and no quote is taken from the second.
  - 21 page images, each with a transcription: pp. 89, 92 and 93, from his order of battle of the
    Grande Armée at its crossing of the Rhine; pp. 300, 330, 331, 334–336, 339, 340, 347, 348 and
    363–365, for Scharnitz, the Leutasch and Seefeld; and pp. 434–438, for the Vorarlberg.
- ***Victoires, conquêtes, désastres, revers et guerres civiles des Français***, t. XV (Paris,
  1819), group `victoires-conquetes-1817`. The French compilation "by a society of soldiers and men
  of letters"; it names no sources in the passages read.
  - The OCR (`victoires-conquetes-t15-ocr-v1`, item `bub_gb_UNgLhuBKzUAC`), of a National Library
    of Naples copy digitised by Google.
  - The selection `victoires-conquetes-t15-selections-v1`, with two sections, `tyrol` and
    `vorarlberg`.
  - 3 page images with transcriptions: pp. 215, 216 and 219.

**Dependence.** The two are the sides' own accounts and share no source named in the passages
read. Moriggl quotes unnamed French reports for French losses, and *Victoires et conquêtes* may
draw on the bulletins of the Grande Armée, which was not checked. Bodart's 16 battalions, 4
squadrons and 15,000 men for Augereau's corps at Dornbirn match the total of Moriggl's order of
battle at the Rhine crossing, 16 battalions, 4 squadrons and 14,907 men; the passages read do not
show whether Bodart drew on Moriggl or on a common source.

The page images are single pages, served larger than 1600 px and downscaled. As in batch 1c, each
transcription holds the whole page or the passages its note names, read from the image; the order
of battle is transcribed one table row to a line. Each selection records its parent's character
ranges. Neither OCR keeps Google's front-matter notice, only the scanner's stamps. Before these
two were chosen, the planned families were checked: Angeli's Bd. III and Schönhals only summarise
the two actions, Alombert and Colin's t. IV gives Scharnitz one sentence, and the bulletins in the
*Correspondance* t. XI say too little; Ney's memoirs end at Ulm, and Mathieu Dumas's volumes for
1805 are not on the Internet Archive. Another Moriggl item (`bub_gb_8HpBAAAAcAAJ`), whose OCR has
none of the engagement names, was not used.

Rights: Moriggl was published in 1860–1861 and *Victoires et conquêtes* t. XV in 1819; the
Internet Archive marks both items with the Public Domain Mark 1.0. Use: the drafts for B368a and
B368d. No model inputs are changed. The registry now holds 2,136 records.


## Alombert and Colin t. IV and Schönhals for the Danube, 2026-10-17

46 records pinned in `data/raw/napoleonic-third-coalition-1805-v1/` for batch 1e of the
`third-coalition 1805` first pass (Mariazell and Dürnstein):

- **Alombert and Colin**, *La campagne de 1805 en Allemagne*, t. IV, "Saint-Pœlten et Krems"
  (Paris, 1908), group `alombert-colin-1805`, the family of tomes II and III already registered.
  The French General Staff's history of 25 October to 11 November 1805: an introduction that
  narrates each day, the documents of each day, and an appendix of situations.
  - The Internet Archive OCR (`alombert-colin-t4-ocr-v1`, item
    `alombert-la-campagne-de-1805-en-allemagne-v-4`), made with Tesseract 5.0.0 from a Princeton
    University copy digitised by Google.
  - The sectioned selection `alombert-colin-t4-selections-v1`, with six sections:
    `mariazell-7-nov`, `mariazell-8-nov`, `durnstein-10-nov`, `durnstein-11-nov`,
    `mariazell-3rd-corps-journal` and `mariazell-davout-report`.
  - 12 page images, each with a transcription: pp. 125, 142, 143, 154, 162 and 166 of the
    introduction; pp. 650 and 651, Davout's report of 9 November; pp. 711, 723 and 724, the list
    of the Grande Armée at 6 brumaire an XIV (28 October); and p. 769, the 6th corps' return of
    4 brumaire (26 October).
- **Schönhals**, *Der Krieg 1805 in Deutschland, nach österreichischen Originalquellen* (Vienna,
  1873), group `schoenhals-krieg-1805`. The Austrian account by Carl von Schönhals, written for an
  archive in 1831 by the editors' note (the OCR of the preface's signature reads 1821) and
  published from his manuscript by the editors of the *Österreichische militärische Zeitschrift*.
  - The OCR (`schoenhals-1873-ocr-v1`, item `derkriegindeuts00schgoog`), of a University of
    California copy digitised by Google.
  - The selection `schoenhals-1873-danube-selections-v1`, with two sections, `mariazell` and
    `durnstein`.
  - 9 page images with transcriptions: pp. 127–132, for Merveldt's march and Mariazell, and
    pp. 135–137, for Dürrenstein.

**Dependence.**

- t. IV cites Schönhals once, in a footnote on Austrian movements at the end of October. Its
  account of Merveldt's march to Neuhaus follows Schönhals's closely without citing him, so for
  Austrian-side statements at Mariazell the two may not be independent.
- For Dürrenstein, t. IV names its sources. On the French side they are a regimental colonel's
  letter, General Graindorge's report, the journal of Dupont's division and the officers' service
  notes, three of them cited to pages of Alombert's book on the combat (1897, not registered). On
  the allied side they are two partial Austrian eyewitness relations in the Vienna war archives
  and Danilewski's Russian relation. It also uses, with precautions, Colonel Talandier's narrative
  and the accounts derived from it, and Rozat's fragment. It identifies the account in *Victoires
  et conquêtes*, t. XV, registered in batch 1d, as Talandier's or written from his notes, so that
  account is not independent of t. IV's Talandier material here. It sets Kotzebue's account of
  1807 aside for the fighting.
- By its own footnote, Schönhals takes some details of Dürrenstein from Kotzebue. Its evening
  narrative follows, nearly sentence for sentence, the Austrian relation that t. IV quotes in
  translation on pp. 161–162, so the two are not independent for the evening. Its preface says
  that everything it has on the French army's operations comes from that army's bulletins.
- At Dürnstein, Bodart's 25,000 for side B equals Schönhals's 32,000 less the sixth column's 7000
  (our arithmetic). The passages read do not show that he reckoned so.

The page images are single pages, enlarged to 1600 pixels on the longest side. The Internet
Archive serves them at 794 x 1123 pixels (t. IV) and 804 x 1292 pixels (Schönhals). As in batches
1c and 1d, each transcription holds the whole page or the passages its note names, read from the
image, and tables are transcribed one row to a line. t. IV's OCR misreads many figures (on p. 166,
'488' for 155 and '4,600' for 1,600), so no figure is taken from it. Each selection records its
parent's character ranges. Schönhals's OCR keeps Google's front-matter notice; t. IV's keeps only
the scanner's stamps.

Rights: t. IV was published in 1908, and the Internet Archive marks it with the Public Domain
Mark 1.0. Schönhals was published in 1873; he died in 1857. The Internet Archive marks his book
NOT_IN_COPYRIGHT. Use: the drafts for B368b and B368c. No model inputs are changed. The registry
now holds 2,182 records.

## Völderndorff, and *Victoires et conquêtes* and Schönhals for Moravia, 2026-10-17

55 records pinned in `data/raw/napoleonic-third-coalition-1805-v1/` for batch 1f of the
`third-coalition 1805` first pass (Ober-Hollabrunn, Austerlitz and Steken):

- **Völderndorff**, *Kriegsgeschichte von Bayern unter König Maximilian Joseph I.*, erster Band
  (Munich, 1826), group `voelderndorff-kriegsgeschichte-bayern`, a new family. The history of the
  Bavarian army's wars by Eduard von Völderndorff und Waradein, a major of the Bavarian
  General-Quartiermeisterstab, who by his preface took up the work on higher orders. The preface
  names its sources: the archives; the commanders' official reports and their written and oral
  accounts, above all the Bavarian commanders', first among them the communications of Prince
  Eugène and of Field Marshal Prince Wrede; the published works of all the nations of Europe; and
  the author's own experience of the campaigns.
  - The OCR (`voelderndorff-1826-ocr-v1`, item `11748199bsb`), made with Tesseract 5.3.0 and
    German and Fraktur models from a Staatsbibliothek Bamberg copy digitised by the Bayerische
    Staatsbibliothek (`bsb11748199`). The title page was read on the page image n4, which is not
    registered.
  - The selection `voelderndorff-1826-selections-v1`, with two sections, `preface-sources` and
    `stecken`.
  - 6 page images with transcriptions: pp. 287, 292, 296, 297, 299 and 301, for the Bavarian corps
    from 27 November to the action of 5 December and its losses.
  - Other copies were found and not used: `bub_gb_r-hBAAAAcAAJ`, a Google scan whose OCR has no
    hit for Stecken or Iglau, and three other digitisations by the Bayerische Staatsbibliothek, of
    which only the metadata were read.
- ***Victoires et conquêtes***, t. XV (1819), group `victoires-conquetes-1817`, registered in
  batch 1d.
  - The selection `victoires-conquetes-t15-moravia-selections-v1`, with two sections,
    `hollabrunn` and `austerlitz`.
  - 10 page images with transcriptions: pp. 213 and 214, for Hollabrunn, and pp. 226, 227, 238,
    239, 266, 267, 268 and 271, for Austerlitz. A second transcription of p. 215, whose image batch
    1d registered, covers the end of the Hollabrunn pursuit at the top of the page.
- **Schönhals**, *Der Krieg 1805 in Deutschland* (1873), group `schoenhals-krieg-1805`, registered
  in batch 1e.
  - The selection `schoenhals-1873-moravia-selections-v1`, with four sections: `hollabrunn`,
    `archduke-ferdinand`, `austerlitz` and `stoecken`.
  - 9 page images with transcriptions: p. 138, for Hollabrunn; pp. 148, 156 and 169, for
    Austerlitz; pp. 177 and 178, the order of battle of the allied army at Austerlitz, which the
    table of contents lists as an appendix; and pp. 145, 174 and 175, for Archduke Ferdinand's
    corps and Stöcken. The two order-of-battle transcriptions hold the table's title, the 3rd
    column's rows and the recapitulation with its note, one row to a line.

**Dependence.**

- Völderndorff's preface names Wrede's communications among its sources, and the passages read on
  Stecken name no source. It is side A's own account at Steken, an official and interested one.
  Austrian strengths and losses in it are second-hand: it gives the Austrian loss by the enemy's
  admission. Bodart's 17 battalions, 2,000 horse and 40 guns for side B are its figures. No
  passage read shows dependence between it and Schönhals.
- *Victoires et conquêtes* cites the official bulletin by name in its Hollabrunn section (in a
  footnote, OCR) and Savary's report once in its Austerlitz account. It says that the French loss
  at Austerlitz was estimated at the time from the corps' reports, and it quotes Napoleon's
  proclamations. How far its narrative depends on the bulletins was not checked.
- By its preface Schönhals draws what it says of the French army's operations from that army's
  bulletins, so for side A it and *Victoires et conquêtes* may share them. For the French strength
  and loss at Austerlitz it cites Dumas's *Précis*. For Archduke Ferdinand's corps it cites the
  Archduke's report and two enclosures (Beilagen 35 and 37), and on p. 156 an enclosure for the
  strength of the Austrian troops. None of these was inspected.

The page images are single pages. *Victoires et conquêtes* and Völderndorff were downscaled to
1600 pixels on the longest side. The Internet Archive serves Schönhals at 804 x 1292 pixels, and
those pages were enlarged to 1600 pixels. t. XV's leaf numbers shift by two between pp. 226 and
227 (leaves n255 and n258), so each image's printed page was checked on the image. As before, each
transcription holds the whole page or the passages its note names, read from the image. The OCR
misreads figures that the images print: Schönhals's '16.000' for 15.000 on p. 169, and in
Völderndorff '30 Kanonen' for 40 (p. 296), '50,000' for 30,000 (p. 299), and '291 Mann' for 791
and '750 Mann' for 756 (p. 301). Schönhals's order of battle is garbled in the OCR. No figure is
taken from the OCR. Each selection records its parent's character ranges.

Rights: Völderndorff was published in 1826. Its Internet Archive item has no licence or
copyright-status field, and the library's own rights statement was not checked. The volume is
retained as the full OCR text with six downscaled page images. *Victoires et conquêtes* and
Schönhals are as recorded for batches 1d and 1e. Use: the drafts for B369a, B369c and B370a. No
model inputs are changed. The registry now holds 2,237 records.

## Koch, Damas, Bunbury and Colletta for Naples in 1806, 2026-10-17

127 records pinned in `data/raw/napoleonic-third-coalition-1806-v1/` for the
`third-coalition 1806` first pass (Campo Tenese, Maida, Gaëta and Amantea):

- **Koch**, *Mémoires de Masséna*, t. V (1850), group `koch-memoires-massena`, whose OCR parent
  was registered for 1805 batch 1c.
  - The selection `koch-massena-t5-naples-selections-v1`, with 24 sections from chapters I to III
    of the campaign of 1806 and the pièces justificatives: `army-reorganisation`,
    `gaeta-blockade-orders`, `calabria-expedition`, `palermo-plan`, `capri-and-garrisons`, `maida`,
    fifteen sections on Gaëta from `gaeta-blockade` to `gaeta-capitulation`, `amantea`, and
    `pj-ix-siege-troops` and `pj-x-capitulation`, the state of the troops employed at the blockade
    and siege of Gaëta and the articles of its capitulation.
  - 30 page images with transcriptions: pp. 169 and 173–176, for Campo Tenese; pp. 188–190, for
    Maida; pp. 187, 196, 202, 203, 205, 211, 212, 218, 223, 229, 231, 233, 236 and 248–250, and
    pièces IX and X on pp. 419, 420 and 422, for Gaëta; and pp. 280–282, for Amantea.
- **Damas**, *Memoirs of the Comte Roger de Damas (1787–1806)* (London, 1913), edited by Jacques
  Rambaud and translated by Mrs. Rodolph Stawell, group `damas-memoirs`, a new family. The memoirs
  of the commander of the Neapolitan corps beaten at Campo Tenese, written by the edition's account
  of the manuscripts in Sicily before he left for Vienna, with the editor's notes.
  - The OCR (`damas-memoirs-1913-ocr-v1`, item `memoirsofcomtero00damauoft`), of a University of
    Toronto copy.
  - The selection `damas-memoirs-1913-selections-v1`, with six sections: `intro-campo-tenese`,
    `intro-compiling`, `manuscripts`, `author-note`, `calabria-1806` and `notes-chapter-19`.
  - 9 page images with transcriptions: pp. 390, 391, 393, 395–397 and 399 of the narrative, and pp.
    484 and 485, the editor's notes to chapter XIX.
- **Bunbury**, *Narratives of some passages in the great war with France, from 1799 to 1810*
  (London, 1854), group `bunbury-narratives`, a new family. The narrative of the British army's
  Quartermaster-General in the Mediterranean, who rode the field at Maida. By its preface it was
  written many years after the events and privately printed in 1849 and 1851.
  - The OCR (`bunbury-1854-ocr-v1`, item `cu31924024332912`), of a Cornell University Library copy.
  - The selection `bunbury-1854-selections-v1`, with five sections: `preface`, `expedition-plan`,
    `landing`, `battle` and `aftermath`.
  - 15 page images with transcriptions: pp. 233, 235–246, 253 and 254, for the expedition, the
    landing, the battle and the losses.
- **Colletta**, *Storia del Reame di Napoli dal 1734 sino al 1825*, vol. II (Florence, 1856, third
  edition), group `colletta-storia-napoli`, a new family. The history of the kingdom by a Neapolitan
  officer, whose own entry in the volume's index lists his service.
  - The OCR (`colletta-1856-v2-ocr-v1`, item `storiadelreamedi02colluoft`), of a University of
    Toronto copy.
  - The selection `colletta-1856-v2-selections-v1`, with six sections: `fortresses-1806`,
    `gaeta-reinforced`, `gaeta-siege-slow`, `gaeta-siege`, `amantea` and `index-author`.
  - 6 page images with transcriptions: pp. 28–33, for the council's decision on Gaëta, its siege,
    surrender and losses, and the siege of Amantea.

**Dependence.**

- Koch is second-hand for side B throughout.
- Bodart's 4,800 for side B at Maida is Bunbury's 4795 rank and file rounded up. His 4,700 at
  Amantea equals Koch's three columns (our arithmetic), and his 3,000, 12,000 and 7,000 at Gaëta
  match figures in Koch, but the passages read do not show what he used.
- Damas's editor cites Duhesme, P. L. Courier, Marulli and Duthilt in his notes, none of them
  inspected.
- Colletta names no source in the passages read and gives himself no part at Gaëta or Amantea.
- No passage read shows dependence between Koch and Damas, Bunbury or Colletta.

The page images are single pages, served larger than 1600 px and downscaled. Bunbury's leaf numbers
shift at two plates (n = printed + 35, + 37 and + 39), so each image's printed page was checked on
the image. Each transcription holds the whole page or the passages its note names, read from the
image. Koch's p. 282 is heavily inked, and its transcription reads the first figure of '22' and of
'48' by their shapes. No figure is taken from the OCR. Each selection records its parent's character
ranges. The Koch selection's transcription note was corrected before registration was committed: it
had dated Maida 4 July and counted fourteen passages on Gaëta, where the selection holds fifteen.

Rights: Damas (1913) and Colletta (1856) are marked NOT_IN_COPYRIGHT by the Internet Archive.
Bunbury (1854) has no copyright-status field; its OCR front matter carries Cornell University
Library's notice that there are no known copyright restrictions on the text in the United States.
Koch is as recorded for batch 1c. Use: the drafts for B370c, B370d, B371a and B379c. No model
inputs are changed. The registry now holds 2,364 records.

## Foucart and Höpfner for Saalfeld, Jena and Auerstedt, 2026-10-17

92 records pinned in `data/raw/napoleonic-fourth-coalition-1806-v1/` for batch 2a of the
`fourth-coalition 1806` first pass (Saalfeld, Jena and Auerstedt):

- **Foucart**, *Campagne de Prusse (1806): Iéna* (Paris, 1887), group `foucart-campagne-de-prusse`,
  a new family. The documentary history of the campaign by Captain P. Foucart of the French army,
  which prints the campaign's orders and reports; the Internet Archive's title adds "d'après les
  archives de la guerre". By its preface, publishing the orders and the reports is the only way to a
  true and exact account, and the author wished to know of the Prussian army only what the Emperor
  knew of it day by day.
  - The OCR (`foucart-prusse-1887-t1-ocr-v1`, item `campagnedepruss01foucgoog`), made with ABBYY
    FineReader 8.0 from a University of California copy digitised by Google (Google Books
    `l1pBAAAAIAAJ`).
  - The selection `foucart-prusse-1887-t1-selections-v1`, with eight sections:
    - `saalfeld-10-oct` (pp. 456–476) and `saalfeld-11-oct` (pp. 494–497), the documents of 10 and
      11 October on Saalfeld;
    - `second-bulletin` (pp. 522–525);
    - `prussian-army` (pp. 611–613), the situation of the Prussian army from the 32nd Bulletin,
      with Foucart's estimates and his extract of Lieutenant-Colonel von der Goltz;
    - `fifth-bulletin` (pp. 614–620), with Foucart's notes;
    - `suchet-jena` (pp. 632–635), General Suchet's report to Marshal Lannes;
    - `jena-forces` (pp. 668–671), Foucart's discussion of the orders to Marshal Davout and of the
      forces at Jena, with his tables;
    - `auerstedt` (pp. 672–684), Davout's report and the 3rd corps's journal of operations, with
      Foucart's notes.
  - 26 page images with transcriptions:
    - pp. 456, 457, 464, 465 and 474, for Saalfeld on the 10th, and pp. 494 and 497, for the 11th;
    - pp. 522 and 524, the 2nd Bulletin;
    - pp. 612–615, 617, 619 and 620, the Prussian army and the 5th Bulletin;
    - pp. 632 and 635, Suchet's report, and pp. 670 and 671, the forces at Jena;
    - pp. 672, 673, 678 and 682–684, for Auerstedt.
- **Höpfner**, *Der Krieg von 1806 und 1807*, erster Theil, erster Band (Berlin, 1850), group
  `hoepfner-krieg-1806-1807`, a new family. The history of the war by Colonel Eduard von Höpfner of
  the Prussian general staff, worked up by its title page from the sources of the war archive. By
  its preface (December 1849) it rests, besides the printed works, above all on the records of the
  judicial inquiries held after the war, much of it on depositions established in court. It used
  General Clausewitz's posthumous manuscript extensively.
  - The OCR (`hoepfner-1850-bd1-ocr-v1`, item `derkriegvonundi00hpgoog`), made with Tesseract
    5.0.0-rc2 from a library copy digitised by Google (Google Books `ZAcKAAAAIAAJ`). The text is set
    in Fraktur.
  - The selection `hoepfner-1850-bd1-selections-v1`, with nine sections:
    - `errata`, the volume's list of misprints;
    - `hohenlohe-9-oct` (pp. 240–241) and `saalfeld` (pp. 260–286);
    - `jena-eve` (pp. 354–357) and `auerstedt-eve` (pp. 359–366), the eve of each battle;
    - `jena` (pp. 369–411);
    - `auerstedt` (pp. 429–471), with the fight at Sulza;
    - `reflections` (pp. 473–475) and `reflections-auerstedt` (pp. 481–487), from chapter 10.
  - 18 page images with transcriptions:
    - pp. 255, 260, 262, 268, 275, 284 and 286, for Saalfeld;
    - pp. 355 and 364–366, for the eve of the two battles;
    - pp. 426 and 427, the losses at Jena;
    - pp. 462, 471, 472, 481 and 485, for Auerstedt.

**Dependence.**

- Foucart prints the French documents, so it is not independent of them. They include the Emperor's
  and the major general's letters and orders, the marshals' and generals' reports, extracts of the
  corps journals and the Bulletins. The reports are interested accounts by their authors.
- Foucart also prints, in a French translation held by its heading in the archives de la guerre, the
  report on Saalfeld of M. de Mumpfling, an engineer in the King of Saxony's service. The report is a
  Saxon witness, but it is counted in Foucart's family because the edition prints it.
- Foucart's figures for the Prussian army are second-hand: the 32nd Bulletin, his own estimates from
  it, and von der Goltz, whom he quotes. Goltz's sources were not checked. Foucart's notes also
  quote Colonel Blein, whose account was not read beyond them.
- Höpfner's figures for the French are second-hand, and the passages read do not name their source.
  He quotes French documents in places, among them Napoleon's repeated order to Lannes for the 10th
  and, at Auerstedt, a French report of its own loss. Whether these are the texts Foucart prints was
  not checked.
- No passage read shows that either work used the other.
- Bodart matches figures in both families in places (see the research log), but the passages read do
  not show what he used.

The page images are single pages, served larger than 1600 px and downscaled. Foucart's leaf numbers
are n = printed + 20 throughout the pages read. Höpfner's are + 20 to p. 315 and + 21 from p. 316;
the scan carries the OCR of p. 317 on leaf 336, before pp. 316 and 317. Each image's printed page
was checked on the image. Each transcription holds the whole page or the passages its note names,
read from the image, and 18 of the 44 record a check of the figures on the Internet Archive's
full-size page image. The OCR misreads figures that the images print: Foucart's '75' on p. 635 (OCR
'(5') and the '26' of note 2 on p. 678 (OCR '86'). It also misreads page heads, such as '4G2' for
Foucart's p. 462 and '459' for Höpfner's p. 455, so each quote's page is taken from the djvu.xml page
boundaries and checked against the heads. No figure is taken from the OCR. Each selection records
its parent's character ranges. The inspection note of Foucart's OCR record was corrected before
registration was committed: it had not listed the pages and keyword hits read in the targeted
follow-ups.

Candidates for the later batches were downloaded but not registered, and were read only on their
title pages and contents: Foucart's *Prenzlow-Lubeck* (1890) and *Campagne de Pologne* (1882), and
volumes of Höpfner's later parts. The raw directory's `NOTES.md` lists them.

Rights: Foucart (1887) and Höpfner (1850) are marked NOT_IN_COPYRIGHT by the Internet Archive. Both
are Google scans whose OCR keeps Google's front-matter notice, which asks for non-commercial use and
for the attribution watermark to be kept. Each is retained as the full OCR text with downscaled page
images. Use: the drafts for B371b, B372a and B373a. No model inputs are changed. The registry now
holds 2,456 records.

## Foucart t. II and Höpfner Bd. 2 for Erfurt to Prenzlau, 2026-10-18

70 records pinned in `data/raw/napoleonic-fourth-coalition-1806-v1/` for sub-batch 2b-i of the
`fourth-coalition 1806` first pass (Erfurt, Halle, Spandau and Prenzlau). Both works are the next
volumes of families registered for batch 2a.

- **Foucart**, *Campagne de Prusse (1806): Prenzlow–Lubeck* (Paris, 1890), group
  `foucart-campagne-de-prusse`, the second volume of the work whose first is
  `foucart-prusse-1887-t1-ocr-v1`. By its preface (July 1890) it ends the staff journal of the
  campaign of Prussia. Its documents come from the Emperor's cabinet and the major general's, and
  many from the registers of Marshal Soult, of General Compans (chief of staff of the 4th corps)
  and of General Belliard (chief of staff of the cavalry reserve). Its aim is a book of military
  instruction, not an account of the campaign.
  - The OCR (`foucart-prusse-1890-t2-ocr-v1`, item `campagnedepruss00foucgoog`), made with ABBYY
    FineReader 8.0 from a University of California copy digitised by Google (Google Books
    `h0ZBAAAAIAAJ`). The Internet Archive's date field reads 1887 and its year field 1890.
  - The selection `foucart-prusse-1890-t2-selections-v1`, with 13 sections:
    - `erfurt-15-oct` (pp. 19–22), `erfurt-16-oct` (pp. 34–40) and `erfurt-murat-16-oct`
      (pp. 47–48), for Erfurt;
    - `halle` (pp. 99–106), `spandau` (pp. 315–319) and `prenzlau` (pp. 455–459);
    - for 2b-ii: `stettin-pasewalk-30-oct` (pp. 524–531), `bulletin-24` (pp. 553–557),
      `anklam-park-31-oct` (pp. 562–569), `anklam-park-1-nov` (pp. 593–598), `kuestrin-2-nov`
      (p. 617), `anklam-wolgast-2-nov` (pp. 625–627) and `bulletin-25` (pp. 648–649).
  - 18 page images with transcriptions: pp. 47 and 48, Murat's letter of 16 October from Erfurt;
    pp. 99–104 and 106, for Halle; pp. 315 and 317–319, for Spandau; pp. 455–459, for Prenzlau.
- **Höpfner**, *Der Krieg von 1806 und 1807*, erster Theil, zweiter Band (Berlin, 1855, second
  edition), group `hoepfner-krieg-1806-1807`. It is the second volume of the work whose first volume
  is registered in its first edition (`hoepfner-1850-bd1-ocr-v1`). The second edition's own
  preface, if any, was not found in this volume.
  - The OCR (`hoepfner-1855-bd2-ocr-v1`, item `10595282bsb`), made with Tesseract 5.3.0 for German
    and Fraktur from the Bayerische Staatsbibliothek's copy, shelfmark Mil.g. 351 o-2, from the
    library's digital collections (`bsb10595282`). The text is set in Fraktur.
  - The selection `hoepfner-1855-bd2-selections-v1`, with six sections: `erfurt` (pp. 15–20),
    `halle` (pp. 41–61), `spandau` (pp. 128–131) and `prenzlau` (pp. 177–198), and for 2b-ii
    `capitulations-after-prenzlau` (pp. 209–236) and `kuestrin` (pp. 324–328).
  - 15 page images with transcriptions: pp. 15, 16 and 19, for Erfurt; pp. 50, 59 and 60, for
    Halle; p. 129, for Spandau; pp. 181, 185, 186, 189, 192, 194, 196 and 197, for Prenzlau.

**Dependence.**

- Foucart prints the French documents, so it is not independent of them: the Emperor's and the
  major general's letters, the marshals' and generals' letters and reports, capitulations, extracts
  of the 1st corps's journal in his footnotes, and Bulletins. The reports are interested accounts
  by their authors. Its figures for the Prussian forces are second-hand, from the French reports.
  It also prints, after the 24th Bulletin, a French translation of Prince Hohenlohe's report to the
  King of Prussia, which its introduction says was intercepted; no draft cites it.
- Höpfner is the Prussian side's account. By the preface of his first volume (December 1849), the
  work rests above all on the records of the judicial inquiries held after the war into those who
  fell into captivity by capitulation or otherwise. The passages read on these four places name few
  of their sources. For Halle he cites the Duke of Württemberg's report for a loss figure. For
  Prenzlau he quotes Massenbach's memoir, follows Rittmeister v. d. Marwitz's report and cites
  Hohenlohe's.
- Höpfner's figures for the French are second-hand. In the passages read he names "die Berichte der
  Franzosen" for Prenzlau and Mathieu Dumas's account for Anklam, and otherwise does not name their
  source.
- Höpfner's edition (1855) is older than Foucart's volume (1890). No passage read shows that Foucart
  used Höpfner.
- Bodart matches figures in both families in places (see the research log), but the passages read
  do not show what he used.

The page images are single pages, downscaled to 1600 pixels on the longest side. Foucart's leaf
numbers are n = printed + 33 to p. 304, + 35 for pp. 305–480 (after a plate) and + 37 from p. 481.
Höpfner's are n = printed + 7 throughout. Each image's printed page was checked on the image. Each
transcription holds the passages its note names, read from the image. 7 of the 33 record a check
of figures on a full-resolution crop, and the note to p. 47 records an hour the image leaves
uncertain (8 or 3). Each quote's page is taken from the djvu.xml page boundaries, and each
selection records its parent's character ranges. No figure is taken from the OCR.

Corrections made before the records were committed:
- The transcription of p. 315 was widened to Latour-Maubourg's heading and dateline, read from the
  image, and re-registered.
- The Foucart selection's note called Préval a general; he was a colonel. The Foucart parent's
  inspection note gave the Erfurt pages as pp. 35–40; they are pp. 33–40. Both were corrected.
- The 32 Höpfner Bd. 2 records had said the library's rights statement was not checked, and that
  the library digitised the copy. Neither the Internet Archive's metadata nor the library's
  manifest says who digitised it, so the identifier now names the library only as the holding
  institution, and the rights field gives the manifest's statement.

Rights:
- Foucart (1890) is marked NOT_IN_COPYRIGHT by the Internet Archive. It is a Google scan whose OCR
  keeps Google's front-matter notice, which asks for non-commercial use and for the attribution
  watermark to be kept.
- Höpfner's Internet Archive item has no copyright-status or rights field. The Bayerische
  Staatsbibliothek's IIIF manifest for `bsb10595282`, read on 2026-10-18, gives the licence
  `https://rightsstatements.org/vocab/NoC-NC/1.0/` (No Copyright - Non-Commercial Use Only), with
  the attribution "München, Bayerische Staatsbibliothek". The library's record gives the author's
  dates as 1797–1858.

Each work is retained as the full OCR text with downscaled page images. Use: the drafts for B373b,
B374a, B374b and B374c. No model inputs are changed. The registry now holds 2,526 records.

## Foucart t. II and Höpfner Bd. 2 page images for Stettin to Wolgast, 2026-10-18

94 records pinned in `data/raw/napoleonic-fourth-coalition-1806-v1/` for sub-batch 2b-ii of the
`fourth-coalition 1806` first pass (Stettin, Pasewalk, Boldekow, Küstrin, Anklam and Wolgast):
47 page images, each with its figure transcription. No parent or selection was added. Most of the
pages fall in sections of the selections registered for sub-batch 2b-i. Foucart's pp. 618–621 and
628, read for Wolgast, fall outside them and are cited from their transcriptions.

- **Foucart**, *Campagne de Prusse (1806): Prenzlow–Lubeck* (1890): 24 page images with
  transcriptions. A page that serves several places is listed under each:
  - Stettin: pp. 524–527, 529, 530, 553 and 568;
  - Pasewalk: pp. 524, 529 and 553;
  - Boldekow: pp. 563, 565 and 568;
  - Küstrin: pp. 617 and 648;
  - Anklam: pp. 529, 530, 562–564, 593, 594, 625, 626 and 648;
  - Wolgast: pp. 618–621 and 626–628.
- **Höpfner**, *Der Krieg von 1806 und 1807*, Theil 1, Bd. 2 (1855, second edition): 23 page
  images with transcriptions:
  - Stettin: pp. 216–219;
  - Pasewalk: pp. 209 and 214–216;
  - Boldekow: pp. 233–236;
  - Küstrin: pp. 324–328;
  - Anklam: pp. 217, 222, 225–227 and 230;
  - Wolgast: pp. 225, 227, 228, 230 and 232.

The page images are single pages, downscaled to 1600 pixels on the longest side. Foucart's leaf
numbers are n = printed + 37 for these pages, and Höpfner's n = printed + 7. Each image's printed
page was checked on the image. Each transcription holds the passages its note names, read from the
image. 2 of the 47 record a check of figures on a full-resolution crop:
- Foucart p. 524: the day and the hour in the dateline of Murat's letter to the Emperor.
- Höpfner p. 214: the table, whose total row equals the sum of the two rows above it (our
  arithmetic: 75 + 110 = 185 officers; 1957 + 2086 = 4043 men).

No figure is taken from the OCR.

A fix forward: the committed selection `foucart-prusse-1890-t2-selections-v1` gives the dates of
its `kuestrin-2-nov` and `bulletin-25` sections as read on the registered page images of pp. 617
and 648. Those images were not registered when it was committed. They are registered now, and
both read "Berlin, 2 novembre 1806", the date the selection gives. The committed record is
unchanged.

Rights and dependence are as recorded for sub-batch 2b-i. In the passages read for these places,
Höpfner names Mathieu Dumas's account for Anklam and "a reliable report" on the state of the works
at Stettin, and no other source.

Use: the drafts for B374d, B375a, B375b, B375c, B375d and B375e. No model inputs are changed. The
registry now holds 2,620 records.

## Foucart t. II and Höpfner Bd. 2 page images for Ratkau, 2026-10-18

26 records for sub-batch 2c-i: 13 page images with their figure transcriptions, 6 of Foucart's
t. II (pp. 757, 759, 783, 785, 799 and 802) and 7 of Höpfner's Bd. 2 (pp. 297 and 300–305). No
parent or selection is added. Each Foucart transcription gives its passages with the document's
date; the Höpfner pages are transcribed whole, except p. 303's footnote, which concerns Lübeck. No
figure is taken from the OCR.

Rights and dependence are as recorded for sub-batch 2b-i. In the passages read for Ratkau, Höpfner
names C. v. W.'s *Operationsplan der preußisch-sächsischen Armee im Jahre 1806* for the prisoners,
and no other source.

Use: the draft for B376b. No model inputs are changed. The registry now holds 2,646 records.

## Foucart t. II and Höpfner Bd. 2 page images for Lübeck, 2026-10-18

54 records for sub-batch 2c-ii: 27 page images with their figure transcriptions, 13 of Foucart's
t. II (pp. 732–735, 738–745 and 801) and 14 of Höpfner's Bd. 2 (pp. 272, 273, 277, 279, 282–284,
287, 288, 292–295 and 299). No parent or selection is added.

- **Foucart.** Bernadotte's letter to the Grand Duke of Berg of 6 November, 4 in the morning, and
  his letter to the major general of 7 November, with the 1st corps journal in a footnote
  (pp. 732–735 and 738–740); Soult's letter to the Emperor of 6 November with its footnotes, among
  them the 4th corps's report and General Lariboisière's account (pp. 741–743); the Grand Duke of
  Berg's letter to the Emperor of
  6 November, 9 in the evening (pp. 744–745); and the 29th Bulletin's account of the day (p. 801).
  Each transcription gives the passages its note names. A page that continues a letter takes the
  letter's date as read on the page image where the letter begins; p. 801 takes the Bulletin's
  date from the image of p. 799, registered for sub-batch 2c-i.
- **Höpfner.** The Prussian account from Gadebusch to the fall of Lübeck, Major Ende's
  capitulation and Major Witzleben's detachment, transcribed whole or in the passages each note
  names.

The OCR misreads several figures, among them 25 pieces as 26 (Foucart p. 735), Legrand's 2,500
prisoners as 600 (p. 743), Höpfner's 4—5000 as 45000 (p. 272) and ½4 Uhr as 4 Uhr (p. 294). Every
figure is transcribed from the image, most on full-resolution crops as the notes record, and no
figure is taken from the OCR.

Rights and dependence are as recorded for sub-batch 2b-i. In the passages read for Lübeck, Höpfner
names no source. Foucart's footnotes quote the 1st corps journal, the 4th corps's report and
General Lariboisière.

Use: the draft for B376a. No model inputs are changed. The registry now holds 2,700 records.

## Foucart t. II and Höpfner Bd. 2 page images for Magdeburg, 2026-10-18

66 records for sub-batch 2c-iii: 33 page images with their figure transcriptions, 26 of Foucart's
t. II (pp. 276, 347, 348, 642–645, 677–679, 764–767, 787–791, 795, 803, 806 and 824–827) and 7 of
Höpfner's Bd. 2 (pp. 330–336). No parent or selection is added.

- **Foucart.**
  - Ney's letters to the major general of 23 and 25 October and of 2, 3 and 7 November, and his
    daily report on the blockade of 2 November;
  - General Marchand's letter to Ney of 2 November;
  - the Emperor's letters to Ney of 7 and 12 November and to Lannes of 9 November;
  - Ney's letters to the Emperor of 8 and 11 November, with the armistice of 7 November, the
    capitulation's preamble, articles 1 to 4 and date line, and General Roguet's memoirs in their
    footnotes;
  - the Magdeburg passages of the 29th, 30th and 31st Bulletins.

  Each transcription gives the passages its note names, with the document's date. A page that
  continues a letter takes the letter's date as read on the page image where the letter begins;
  p. 803 takes the 29th Bulletin's date from the image of p. 799, registered for sub-batch 2c-i.
  The transcription of p. 806 also holds the 30th Bulletin's paragraph on Glogau.
- **Höpfner.** The section on the capitulation of Magdeburg, from its heading on p. 330 to its end
  on p. 336.

The OCR misreads the date lines of Ney's letters of 23 and 25 October and 2 and 3 November
(pp. 276, 347, 642 and 677), the year in the armistice's closing line as 1836 (p. 788) and
Höpfner's 3 infantry regiments as 23 (p. 336). Every figure is transcribed from the image, most on
full-resolution crops as the notes record, and no figure is taken from the OCR. The second figure
of the hour in the capitulation's article 3 is damaged in print and is transcribed '1[?]'.

Rights and dependence are as recorded for sub-batch 2b-i. In the passages read for Magdeburg,
Höpfner names Marshal Ney's correspondence captured at Gutstadt in 1807 and the records of the
inquiry into the capitulation. Foucart's footnote quotes General Roguet's memoirs.

Use: the draft for B376c. No model inputs are changed. The registry now holds 2,766 records.

## Foucart, *Campagne de Pologne* t. I, and Foucart t. II and Höpfner Bd. 2 page images for Hameln and Nienburg, 2026-10-18

91 records for sub-batch 2c-iv: one OCR parent and 45 page images with their figure
transcriptions. No selection is added.

- **Foucart, *Campagne de Pologne, novembre-décembre 1806 – janvier 1807 (Pultusk et Golymin)*,
  t. I** (1882; Internet Archive `campagnedepolog02foucgoog`): the OCR parent
  `foucart-pologne-1882-t1-ocr-v1`, retained complete, and 4 page images with transcriptions:
  - pp. 132–133: the footnote that prints the 33rd Bulletin of 17 November with the suspension of
    arms signed at Charlottenburg on 16 November, whose article 4 names Hameln and Nienburg,
    Foucart's note on its ratification and an extract of the 35th Bulletin of 28 November;
  - pp. 215–216: the Emperor's letter to the Grand Duke of Berg of 3 December, which reports the
    surrender of Glogau and Nienburg. P. 215 carries no printed page number. Its page is fixed by
    the chapter heading at its head and by the running head of p. 216 on the next leaf.

  It is the volume that follows Foucart's *Campagne de Prusse*, by the same author from the same
  archives, so the two are one witness family and never count as independent of each other. Its
  leaf numbers, from the djvu.xml page boundaries, are n = printed + 23 to p. 305, + 25 for
  pp. 306–512, + 27 for pp. 513–528 and + 29 from p. 529; the four registered images, all at
  + 23, were checked.
- **Foucart t. II**: 13 page images with transcriptions:
  - the Emperor's letters to the King of Holland of 22 and 31 October (pp. 222, 223 and 559), to
    Mortier of 7 November (pp. 771–772) and to Ney of 9 November (p. 794);
  - Mortier's letters to the Emperor of 12 and 13 November (pp. 834–835 and 845–846);
  - the end of the 29th Bulletin (p. 805), which takes its date from the image of p. 799,
    registered for sub-batch 2c-i, and the 32nd Bulletin from its heading to the end of p. 849
    (pp. 848–849).
- **Höpfner Bd. 2**: 28 page images with transcriptions from chapter 19, on the Weser: Hameln,
  pp. 347–350, 353, 357–361, 363–365, 367, 369–373 and 375–378, and Nienburg, pp. 378–383, each
  whole or in the passages its note names.

The OCR reads the year in the date line of the Emperor's letter to Mortier of 7 November as 1306
(p. 771). Every figure is transcribed from the image, the small ones on full-resolution crops as
the notes record, and no figure is taken from the OCR.

Rights and dependence are as recorded for sub-batch 2b-i. *Campagne de Pologne* records its own:
published 1882, marked NOT_IN_COPYRIGHT by the Internet Archive, and a Google scan whose notice asks
for non-commercial use. In the passages read for Hameln, Höpfner cites General Savary's report for
the prisoners and an enemy officer's statement for the French loss of 7 November; for Nienburg he
names no source.

Use: the drafts for B376d and B377a. No model inputs are changed. The registry now holds 2,857
records.

## Höpfner Bd. 4 and *Campagne de Pologne* t. I page images for Groß-Glogau, 2026-10-18

53 records for sub-batch 2d-i: one OCR parent and 26 page images with their figure
transcriptions. No selection is added.

- **Höpfner, *Der Krieg von 1806 und 1807*, Zweiter Theil, Vierter Band** (Berlin, 1851; Internet
  Archive `bub_gb_9PVKAAAAcAAJ`, an Austrian National Library copy digitised by Google): the OCR
  parent `hoepfner-1851-bd4-ocr-v1`, retained complete, and 17 page images with transcriptions,
  pp. 15–31, each whole. They are the Glogau account of chapter 15, which opens the volume with the
  first measures for the defence of Silesia and ends with the first move against Breslau on
  pp. 31–32. It is the same work and family as Höpfner's Bd. 1 and Bd. 2. Its leaf numbers are
  n = printed + 12 for the pages registered, checked on the images. The title page was read on
  image n7, which is not registered.
- **Foucart, *Campagne de Pologne* t. I**: 9 page images with transcriptions:
  - Davout's letter to the Emperor of 4 November (pp. 41–42);
  - the major general's letters to Prince Jérôme of 5 November (pp. 56–57), 16 November
    (pp. 104–105) and 22 November (p. 145);
  - the Emperor's letter to Jérôme of 10 November (p. 81);
  - Foucart's narrative of 7 November (p. 68).

  All nine are at n = printed + 23, checked. P. 146, which continues the letter of 22 November,
  was read on its image and is kept for Breslau.

Every figure is transcribed from the image, on full-resolution crops as the notes record, and no
figure is taken from the OCR.

Rights and dependence: Höpfner's Bd. 4 records the Public Domain Mark that the Internet Archive
item gives, and the author's dates from the Bayerische Staatsbibliothek's record of Bd. 2. In the
passages read he gives the strength of the Confederation of the Rhine's corps unit by unit without
naming a source, and marks the governor's answer of 13 November as given by French statements. On
p. 31 a footnote sets a French statement against a Bavarian report. *Campagne de Pologne* is as
recorded for sub-batch 2c-iv.

Völderndorff's fourth book (the Bamberg copy registered in 1805) was read and transcribed for
Glogau, pp. 56–66 without pp. 59–60 and 63, and withdrawn before commit under the three-family
ceiling; no record of it was added ([research log](research-log.md)).

Use: the draft for B377b. No model inputs are changed. The registry now holds 2,910 records.

## *Campagne de Pologne* t. II and Höpfner Bd. 4 page images for Breslau, 2026-10-18

81 records for sub-batch 2d-ii: one OCR parent and 40 page images with their figure
transcriptions. No selection is added.

- **Foucart, *Campagne de Pologne*, t. II** (Paris, 1882; Internet Archive
  `campagnedepolog01foucgoog`, a University of California copy digitised by Google): the OCR parent
  `foucart-pologne-1882-t2-ocr-v1`, retained complete, and 8 page images with transcriptions:
  - pp. 93–97: the operations on the upper Oder, with the Emperor's and the major general's
    letters to Prince Jérôme of 3 December, Jérôme's letter to Vandamme of 8 December, the
    Emperor's letter to the major general of 17 December, and Foucart's narrative of the
    investment and the covering detachments;
  - p. 108: the talks of 25–26 December and the move on Ohlau;
  - pp. 112–113: the capitulation and the Emperor's letter of 7 January.

  It continues t. I and is in Foucart's family. Its leaf numbers are n = printed + 11 for the pages
  registered, checked on the images. The title page was read on image n12, which is not
  registered.
- **Höpfner, Bd. 4**: 32 page images with transcriptions, each whole, from chapter 16 on the
  governor-general of Silesia and the siege and capitulation of Breslau: p. 36, pp. 47–65,
  pp. 79–81, pp. 86–87, pp. 109–112, p. 114, p. 116 and p. 118. The leaf numbers are
  n = printed + 12, as for pp. 15–31, checked on the images.

Every figure is transcribed from the image, on full-resolution crops as the notes record, and no
figure is taken from the OCR.

Rights and dependence: t. II's parent records the Internet Archive's NOT_IN_COPYRIGHT mark and the
title page's reservation of the rights of reproduction and translation. In the passages read it
prints the French side's letters, several in summary or excerpt, and by its own footnote its
narrative leaves the operations against the place aside. In the passages read Höpfner cites General
Lindener's journal, Colonel Blein's report to Napoleon, a statement of the French artillery
officers, Du Casse and the *Geschichte der Belagerung von Breslau*. He names no source for the
garrison's returns, the councils or the negotiations.

Use: the draft for B378b. No model inputs are changed. The registry now holds 2,991 records.

## Höpfner Bd. 3 and *Campagne de Pologne* t. I and t. II page images for Czarnowo, 2026-10-18

73 records for sub-batch 2e-i: one OCR parent and 36 page images with their figure
transcriptions. No selection is added.

- **Höpfner, *Der Krieg von 1806 und 1807*, Theil 2, Bd. 3** (Berlin, 1851; Internet Archive
  `10594714bsb`, the Bayerische Staatsbibliothek's copy, shelfmark Mil.g. 105 m-3): the OCR parent
  `hoepfner-1851-bd3-ocr-v1`, retained complete, and 16 page images with transcriptions, each
  whole:
  - pp. 23–24: Bennigsen's army by the report of 23 October 1806, with the 2nd Division's
    composition and totals;
  - pp. 82–95: the Russian dispositions from 18 December, Kaminskoi's arrival, Napoleon's aims,
    Davout's preparations at the Wkra's mouth, Ostermann's position at Czarnowo, the disposition
    Napoleon dictated, the night action, the losses and Höpfner's judgement.

  It is the third volume, and the first of the second part (the campaign of 1807), of the work
  whose first, second and fourth volumes are registered, so it is in Höpfner's family. Its leaf
  numbers are n = printed + 10 for the pages registered, checked on the images. The title page (n5)
  and the preface to the second part (n7 and n8) were read on the images and are not registered.
  The second edition (Berlin, 1855; `bub_gb_l74TAAAAYAAJ`) was compared in the OCR and is not
  registered. The image of p. 26 was downloaded and transcribed for the Pultusk entry and is not
  registered.
- **Foucart, *Campagne de Pologne*, t. I**: 19 page images with transcriptions:
  - pp. 372–376: the major general's letter to Davout of 22 December, half past eleven in the
    morning, Davout's letter without a dateline, and the editor's narrative of the night of
    22 December;
  - pp. 390–401: the end of the major general's letter to Lannes of 23 December and the extract of
    the 3rd corps's journal of marches and operations on the night combat at Czarnowo, with the
    order the Emperor dictated and the table of losses, and the editor's paragraph after it;
  - pp. 439–440: the end of the major general's letter to Davout and the beginning of his letter
    to Lannes, both of 25 December, with the editor's paragraphs between.

  Leaf numbers are n = printed + 25, as recorded for pp. 306–512, checked on the images. The
  headings and datelines on pp. 371, 388 and 438 and the text of p. 389 were read on the images and
  are not registered.
- **Foucart, *Campagne de Pologne*, t. II**: 1 page image with transcription, the unnumbered page
  on leaf n486, the first text page after the half-title 'SITUATIONS' on n484: the editor's summary
  return of the troops that took part in the operations of December 1806, a quotation of the
  Emperor's letter to the grand-duc de Berg of 14 December, and the editor's comment.

Every figure is transcribed from the image, on full-resolution crops as the notes record, and no
figure is taken from the OCR.

Rights and dependence: Bd. 3's parent records the Bayerische Staatsbibliothek's statement from its
IIIF manifest, No Copyright – Non-Commercial Use Only, with its attribution, 'München, Bayerische
Staatsbibliothek'; the
Internet Archive item has no rights field. By the preface to the second part, Höpfner's sources for
the Russian army's operations include extracts from Bennigsen's memoirs, the reports of the
Prussian officers attached to the Russian troops and surveys of the battlefields made after the
peace. In the passages read he gives the Russian losses as the Russians give them and the French
losses as the French admit them, translates Napoleon's disposition, sets French against Russian
reports on the opening of the fire, and names the report of 23 October handed in by General
Chlebowski; he names no source for the position at Czarnowo. Foucart's t. I prints the French
side's letters and the 3rd corps's journal in extract, and t. II's summary return rests, by the
editor's comment, on authentic documents that he does not name.

Use: the draft for B377c. No model inputs are changed. The registry now holds 3,064 records.

## Höpfner Bd. 3 and *Campagne de Pologne* t. I page images for Pultusk, 2026-10-18

58 records for sub-batch 2e-ii: 29 page images with their figure transcriptions. No OCR parent or
selection is added.

- **Höpfner, *Der Krieg von 1806 und 1807*, Theil 2, Bd. 3** (`hoepfner-1851-bd3-ocr-v1`,
  registered in sub-batch 2e-i): 13 page images with transcriptions, each whole:
  - pp. 107–119: the end of the march on Pultusk on the 25th, the Russian want of supply and
    ammunition, Bennigsen's decision to stand against Kaminskoi's order, Buxhöwden's return to
    Makow, the Russian force, order of battle and ground, Lannes's reconnaissance and decision,
    the fighting on both wings, d'Aultanne's arrival with Gudin's division, the night, the losses
    as each side gives them, and the start of Höpfner's judgement.

  Leaf numbers are n = printed + 10, as recorded, checked on the images (n117–n129). The image of
  p. 26, downloaded and transcribed in sub-batch 2e-i, stays unregistered: p. 109 gives the
  Russian force at Pultusk.
- **Foucart, *Campagne de Pologne*, t. I** (`foucart-pologne-1882-t1-ocr-v1`): 16 page images
  with transcriptions, each whole:
  - pp. 462–473: the end of the major general's letter to the grand-duc de Berg of 26 December;
    the editor's narrative of the morning of the 26th; Lannes's report to the Emperor of
    27 December, with the editor's footnote quoting the 5th dragoon division's journal of march;
    the editor's note on the 3rd division of the 3rd corps; the extract of the 3rd corps's journal
    of operations on that division's day; Daultanne's pencil note to Davout, in a footnote; a loss
    line for the division; the editor's account of Davout's two orders; Daultanne's report to
    Davout dated 26 December; the editor's quotation of the journal for the morning of the 27th;
    his paragraph comparing Golymin; and the beginning of Davout's letter to the major general of
    26 December;
  - pp. 514–517: Lannes's letter to the Emperor of 28 December and General Corbineau's to the
    Emperor of the same day, with the editor's footnote on the Narew's width and the editor's
    lines after the letter.

  Leaf numbers are n = printed + 25 for pp. 462–473 (n487–n498) and + 27 for pp. 514–517
  (n541–n544), as recorded, checked on the images. P. 461 was read on the image for the heading
  and dateline of the letter that ends on p. 462 (the major general to the grand-duc de Berg,
  Lopaczyn, 26 December 1806, 9 in the morning) and is not registered.

Every figure is transcribed from the image, on full-resolution crops as the notes record, and no
figure is taken from the OCR.

Rights and dependence: as recorded for the two parents. In the passages read Höpfner sets the
Russian against the French reports on the fighting, gives each side's losses as that side gives
them, rejects the 150 guns of Prince Eugen of Württemberg's diary and judges the battle a Russian
victory. He names no source for Bennigsen's motives, dispositions or strength. Foucart's t. I
prints Lannes's two letters, Davout's, Daultanne's pencil note and report, and Corbineau's letter,
which gives the Russian commander and generals by hearsay ('On m'a assuré'). It quotes the 3rd
corps's journal and the 5th dragoon division's journal in extract, and gives the 3rd division's
loss line without a source.

Use: the draft for B377d. No model inputs are changed. The registry now holds 3,122 records.

## Höpfner Bd. 3 and *Campagne de Pologne* t. I page images for Golymin, 2026-10-18

64 records for sub-batch 2e-iii: 32 page images with their figure transcriptions. No OCR parent or
selection is added.

- **Höpfner, *Der Krieg von 1806 und 1807*, Theil 2, Bd. 3** (`hoepfner-1851-bd3-ocr-v1`,
  registered in sub-batch 2e-i): 7 page images with transcriptions, each whole:
  - pp. 101–102: Prince Gallizin's retreat on the 25th and the detachment he kept, General
    Pahlen's retreat by Sonsk and his junction with General Tschaplitz, and Field Marshal
    Kaminskoi's orders to Buxhöwden's divisions;
  - pp. 122–126: the end of Höpfner's judgement on Pultusk; the section 'Gefecht bei Golymin am
    26. Dezember', whose footnote refers to his plan of the area and names his sources; Gallizin's
    halt and dispositions, the French attacks, Pahlen's and Tschaplitz's arrival, the retreat on
    Makow, the losses by Gallizin's report and the French estimate, and the start of the
    5th Division's march of the 27th.

  Leaf numbers are n = printed + 10, as recorded, checked on the images (n111–n112 and
  n132–n136). Pp. 100, 103 and 127, on which sentences of these pages begin or end, are not
  registered; p. 100 was seen only in the OCR.
- **Foucart, *Campagne de Pologne*, t. I** (`foucart-pologne-1882-t1-ocr-v1`): 25 page images
  with transcriptions, each whole:
  - pp. 458–461: the major general's orders of 26 December:
    - to Soult (3 a.m.), to Augereau and to the grand-duc de Berg (6 a.m.);
    - a dispatch to Lannes that the editor summarises (7½ a.m.);
    - to Davout (7½ a.m.);
    - the beginning of the letter to the grand-duc de Berg of 9 a.m., which ends on p. 462
      (registered in 2e-ii).

    P. 461, read on the image in 2e-ii, is now registered.
  - pp. 474–493:
    - the rest of Davout's letter to the major general of 26 December, with Captain Scitivaux's
      billet to the Emperor in the editor's footnote;
    - the extract of the 3rd corps's journal of operations, and two small-type lines after it;
    - General Rapp's letter to the Emperor of 27 December;
    - the grand-duc de Berg's report of 27 December, with its postscript;
    - General Curély's recollections, quoted, and the editor's commentary;
    - the editor's account of the 7th corps's movements. By his introduction it follows General
      Desjardins's report and the 'Journal de marche du 3e corps d'armée'.
    - the report on General Durosnel's brigade (Pomorze, 26 December, 2 p.m.), printed without a
      heading and signed by him;
    - General Corbineau's letter to the Emperor of 26 December, 10 p.m., and his note of three
      quarters past 10, with the editor's line dating it.
  - p. 518, the one targeted follow-up:
    - General Lasalle's letter to the grand-duc de Berg of 28 December;
    - the beginning of the grand-duc de Berg's letter to the Emperor of the same day (Makow, half
      past noon), which continues on p. 519 (not registered).

  Leaf numbers are n = printed + 25 for pp. 458–461 and 474–493 (n483–n486 and n499–n518) and
  + 27 for p. 518 (n545), as recorded, checked on the images.

Every figure is transcribed from the image, on full-resolution crops as the notes record, and no
figure is taken from the OCR.

Rights and dependence: as recorded for the two parents.

- **Höpfner.** In the passages read he names his sources for the combat: Gallizin's report in
  Plotho's Tagebuch, Danielewski's work and the French reports in Mathieu Dumas. He says they
  differ so completely that his account is only an attempt. He follows Danielewski against
  Gallizin's report for Dochtorow's force, and gives the Russian losses by Gallizin's report.
- **Foucart's t. I.**
  - It prints the major general's orders; Davout's, Rapp's, the grand-duc de Berg's and
    Corbineau's letters; Scitivaux's billet; and the report on Durosnel's brigade.
  - It quotes the 3rd corps's journal in extract and General Curély's recollections.
  - The editor's account of the 7th corps follows a report and a journal he names. The 1st
    division's loss line after the journal names no source.

Use: the draft for B378a. No model inputs are changed. The registry now holds 3,186 records.


## 2026-10-20 — Bodart whole-volume OCR layout and scoped image sample (UTC 2026-10-21)

Added 12 records in the companion `data/bodart/sources-v1.json`, for 5,679 combined
records on the public Sources page. `data/sources.json` and its 5,667 records remain
byte-identical: older frozen studies bind that complete file. All additions belong
to `bodart-kriegs-lexikon-1908`, not independent witnesses. The bulk checker verifies
their metadata, parents and raw hashes offline as part of `make check`.

- `bodart-1908-layout-xml-v1`: original Internet Archive DjVu XML for
  `bub_gb_A0kNAAAAYAAJ`, 23,090,024 uncompressed bytes. SHA-1
  `296c67df9bae96ca58e2bf736dbaccc28ce54115` matches the previously pinned item metadata.
  Lossless gzip level 9 with mtime=0 retains every WORD text, coordinate and recognition
  confidence. Pinned gzip SHA-256:
  `16c2f754940bfd1e423904e74a31753241c73576b20553e7c5aeef7e5d991424`.
  It supplies provisional extraction, not image verification.
- `bodart-1908-bulk-pNNN-image-v1`, for printed pp. 49, 85, 124, 187, 200, 262, 516,
  535, 570, 595 and 600: complete original `page/n{printed+1}.jpg` responses, unedited
  and without resizing. Every page was inspected for the 34 entries' year/place headers
  and selected personnel fields. The registered hashes and `data/bodart/image-checks-v1.json`
  retain the exact readings, locators, initial OCR, null reasons and correction scope.

Rights: Bodart, Wien/Leipzig, C. W. Stern, 1908; the pinned item metadata marks the work
with Public Domain Mark 1.0. The new records share the existing source family, limitations
and compilation date. Source conventions are in the already registered pp. 45–47 images.
This adds a versioned source representation and explicit field-level migration only for
the new bulk table; it does not replace old OCR, transcription, frame or model inputs.

## 2026-10-21 — Bodart index evidence for eight scoped alias groups

`data/bodart/aliases-v1/sources.json` adds 16 records without changing the main or
bulk registries: complete, unedited Internet Archive images of printed pp. 920,
929, 933, 934, 935, 939, 947 and 954, plus one primary manual selection per image.
Each selection binds its facsimile, the existing Bodart OCR parent and exact hashes.
There are nine selected index passages because p.920 supplies both Bonaparte and
Bennigsen. All selected passages and page-reference lists were inspected on images.

IDs are `bodart-1908-alias-pNNN-image-v1` and `bodart-1908-alias-pNNN-manual-v1`.
Raw snapshots are under `data/raw/bodart-aliases-v1/`. The alias manifest preserves
exact source IDs, locators, quotations, hashes and scoped row/side occurrences.
The Bonaparte cross-reference separates Napoleon from Jérôme/Joseph; the Wellington
entry links the pages printing Wellesley and Wellington. Other entries support
Archduke Karl, Melas, Koburg, Gouvion Saint-Cyr, Bennigsen and Kray variants.
The index omits p.312 under Karl and p.355 under Melas; neither omission is repaired.
Printed Marquis-Wellesley titles remain unchanged and are not endorsed as accurate.

Rights, publication and source-family dependence are the same as the other Bodart
snapshots above. These are additional representations of one compilation, not new
independent witnesses. Primary verification supports the bounded compiler-identity
mapping, not universal person resolution or command-role adjudication. V2 applies
the map only to the original 542 admitted rows; v1, raw inputs, old registries and
the 52 reserved-final entries remain unchanged.

## Seven Years' War compact comparison companion sources (`bodart-syw-v1`), 2026-12-06

Companion registry `data/bodart/syw-v1/sources.json` adds **28 records** without modifying
`data/sources.json`, `data/bodart/sources-v1.json`, or `data/bodart/aliases-v1/sources.json`:
21 unmodified Internet Archive page images covering all 20 `SCHLACHT` pages in Bodart's
*Siebenjähriger Krieg* section plus p. 238 (`p215`, `p216`, `p217`, `p218`, `p219`, `p220`,
`p221`, `p222`, `p224`, `p227`, `p228`, `p230`, `p231`, `p232`, `p234`, `p238`, `p240`, `p243`,
`p244`, `p246`, `p249`), 3 new alphabetic-index page images (`p921`, `p928`, `p950`), and 4
primary manual index selections (`p921.txt`, `p928.txt`, `p933.txt` reusing the pinned
`bodart-1908-alias-p933-image-v1` facsimile, and `p950.txt`).

IDs are `bodart-1908-syw-pNNN-image-v1` and `bodart-1908-syw-pNNN-manual-v1`, stored under
`data/raw/bodart-syw-v1/`. Every record binds its exact SHA-256 and `bodart-1908-ocr-v1` parent.
These are additional page-image representations of the same 1908 Bodart compilation, not
independent historical witnesses.

## Bodart ratings v3 companion sources (`bodart-ratings-v3`), 2026-12-06

Companion registry `data/bodart/ratings-v3/sources.json` adds **27 records** without modifying
earlier registries: 14 unmodified Internet Archive page images covering the flagged anomalous-force
v2 rows outside the Seven Years' War (`p094`, `p095`, `p115`, `p122`, `p130`, `p165`, `p175`,
`p251`, `p493`, `p521`, `p552`, `p576`, `p585`, `p597`), 5 new alphabetic-index page images
(`p919`, `p924`, `p927`, `p932`, `p945`), and 8 primary manual index selections (`p919.txt`,
`p924.txt`, `p927.txt`, `p928.txt`, `p932.txt`, `p933.txt`, `p935.txt`, `p945.txt`, reusing
already-pinned facsimiles on pp. 928, 933, and 935). Four Seven Years' War battle images
(`p221`, `p224`, `p238`, `p243`) and `p921`/`p933` manual index readings are reused from
`bodart-syw-v1` and `bodart-aliases-v1`. All snapshots remain one Bodart source family.

## 1701–1714 compact comparison companion sources (`bodart-1701-1714-v1`), 2026-12-06

Companion registry `data/bodart/1701-1714-v1/sources.json` adds **31 records** without modifying
earlier registries: 22 unmodified Internet Archive page images covering the newly inspected
`SCHLACHT` pages in pp. 124–171 (`p126`, `p127`, `p128`, `p133`, `p134`, `p136`, `p137`, `p140`,
`p143`, `p144`, `p145`, `p147`, `p149`, `p151`, `p154`, `p155`, `p156`, `p159`, `p161`, `p162`,
`p164`, `p169`, reusing `p124` from `bodart-bulk-v1` and `p165` from `bodart-ratings-v3`), 4 new
alphabetic-index page images (`p944`, `p946`, `p949`, `p953`), and 5 primary manual index
selections (`p944.txt`, `p946.txt`, `p949.txt`, `p950.txt` reusing `bodart-1908-syw-p950-image-v1`,
and `p953.txt`). All snapshots remain one Bodart source family.

## Wars of Louis XIV compact comparison companion sources (`bodart-louis-xiv-v1`), 2026-12-21

Companion registry `data/bodart/louis-xiv-v1/sources.json` adds **41 records** without modifying
earlier registries. All are unmodified Internet Archive page images (21,903,711 bytes) under
`data/raw/bodart-louis-xiv-v1/`:

- 32 battle pages: `p078`, `p079`, `p082`–`p084`, `p086`–`p091`, `p096`, `p097`, `p100`–`p108`,
  `p110`–`p114` and `p117`–`p121`;
- one errata page, `p914`, which corrects the Swedish total at Fehrbellin 1675;
- 8 alphabetic-index pages: `p918`, `p923`, `p940`, `p941`, `p943`, `p948`, `p951` and `p955`.

Six battle pages (`p077`, `p085`, `p094`, `p095`, `p115`, `p122`) and 15 index pages are reused from
earlier registries. IDs are `bodart-1908-louis-xiv-pNNN-image-v1`, and every record binds its exact
SHA-256. The readings are in `image-checks.json` and the index quotations in `aliases.json`, in the
same folder. All snapshots remain one Bodart source family.

## Page readings for 1716–1905 companion sources (`bodart-page-readings-v1`), 2026-12-22

Companion registry `data/bodart/page-readings-v1/sources.json` adds **137 records** without modifying
earlier registries. All are unmodified Internet Archive page images (70,105,348 bytes) under
`data/raw/bodart-page-readings-v1/`:

- 32 battle pages for 1716–1748, between p. 172 and p. 212;
- 11 battle pages for 1764–1791, between p. 250 and p. 266;
- 92 battle pages for 1816–1905, between p. 491 and p. 599;
- two errata pages, `p915` and `p916`.

Fifteen battle pages (`p175`, `p187`, `p251`, `p262`, `p268`, `p493`, `p516`, `p521`, `p535`, `p552`,
`p570`, `p576`, `p585`, `p595`, `p597`) are reused from earlier registries. IDs are
`bodart-1908-readings-pNNN-image-v1`, and every record binds its exact SHA-256. The readings are in
`image-checks.json` in the same folder. All snapshots remain one Bodart source family.
