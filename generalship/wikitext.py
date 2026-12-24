"""Reads the battle table ("infobox") at the top of a Wikipedia article: sides, commanders in order, army sizes, date, result.

Everything here works on saved wiki text and only turns it into plain fields. Which battles count, who gets the credit
and what was decided by hand is up to world_battles.py.
"""

import html
import re
import unicodedata

NOTE_TAGS = re.compile(r'<ref[^>/]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->|<gallery.*?</gallery>', re.S | re.I)
PICTURE = re.compile(r'\[\[(?:file|image):[^\[\]]*(?:\[\[[^\[\]]*\]\][^\[\]]*)*\]\]', re.I)
LINK = re.compile(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]')
BOX = re.compile(r'\{\{\s*infobox (?:military conflict|battle|civilian attack|military operation|operational plan|war)\b', re.I)

# Templates by what they mean here. Notes disappear, lists become lines, flags become ⟦country⟧ and fates ⟨killed⟩.
NOTES = set('''efn sfn refn cn citation r note notetag sfnp harvnb rp fact who dubious clarify when disputed efn-ua efn-lr refend refbegin main sfnm snf harv harvtxt specify nbsp zwsp
    ref reflist vague explain why which which? isbn webarchive pn sup sub nb frac'''.split()) | {
    'citation needed', 'cite book', 'cite web', 'cite journal', 'better source needed', 'page needed', 'by whom', 'according to whom', 'failed verification',
    'unreliable source?', 'disputed inline', 'see also', 'cite news', 'full citation needed', 'verify source', 'synthesis inline', 'verification needed', 'update after', 'as of',
    'year needed', 'original research inline', 'contradictory inline', 'additional citation needed', 'reference needed', 'undue weight inline', 'definition needed',
    'excessive citations inline', 'primary source inline', 'non-primary source needed', 'dead link', 'time needed', 'native name'}
LAST_PART = set('''nowrap small smaller big nobold nobr center noitalic lang-la larger resize abbr tooltip font color colour align raise sc smallcaps transl transliteration lang zh script
    noflag nobreak angbr normal pad strong em anchor nw longitem bold fontcolor nihongo3'''.split()) | {'no wrap', 'nowrap begin', 'no bold', 'visible anchor'}
FLAGS = set('''flagicon flagdeco flagcountry flag flagu army navy flagicon- flagathlete flagcountry2 flag+link flagdecocountry flagcu marines flagb flag+ flagioc flagicon2 flaglist flagg
    flagdeco+link flagright flagc flagcountry3 flagpole'''.split()) | {
    'flagicon image', 'air force', 'flag icon', 'flag deco', 'coast guard', 'armed forces', 'flagicon team', 'coat of arms', 'royal navy', 'flag country', 'flag country2', 'flag dec',
    'air force country', 'army country'}
NAMED_FLAGS = {'flag', 'flagu', 'flagcountry', 'army', 'navy', 'air force', 'flagcu', 'flag+link', 'flagb', 'flagg', 'marines', 'flagcountry2', 'flag country', 'flag country2', 'coat of arms'}
COUNTRY_CODES = {'usa': 'United States', 'us': 'United States', 'uk': 'United Kingdom', 'gbr': 'United Kingdom', 'pak': 'Pakistan', 'ind': 'India', 'aus': 'Australia', 'nz': 'New Zealand', 'jor': 'Jordan',
                 'isr': 'Israel', 'chn-roc': 'Republic of China', 'dprk': 'North Korea', 'prk': 'North Korea', 'rok': 'South Korea', 'mar': 'Morocco', 'mor': 'Morocco', 'alg': 'Algeria', 'irq': 'Iraq', 'fin': 'Finland',
                 'swe': 'Sweden', 'phi': 'Philippines', 'arm': 'Armenia', 'fra': 'France', 'ita': 'Italy', 'rus': 'Russia', 'cha': 'Chad', 'egy': 'Egypt', 'sau': 'Saudi Arabia', 'yem': 'Yemen', 'uae': 'United Arab Emirates'}
FATES = {'kia': 'killed', 'dow': 'killed', 'killed in action': 'killed', 'skull and crossbones': 'killed', 'dagger': 'killed', '†': 'killed', 'assassinated': 'killed', 'suicide': 'killed',
         'wia': 'wounded', 'wounded in action': 'wounded', 'pow': 'captured', 'surrendered': 'captured', 'surrender': 'captured', 'prisoner of war': 'captured',
         'executed': 'executed', 'executed by firing squad': 'executed', 'mia': 'missing', 'natural causes': 'died', 'died of natural causes': 'died'}
LISTS = set('plainlist ubl ublist flatlist hlist blist treelist clist hidden collapse startplainlist endplainlist ubli'.split()) | {
    'plain list', 'unbulleted list', 'flat list', 'bulleted list', 'collapsible list', 'tree list', 'indented plainlist', 'collapsed infobox section begin', 'columns-list', 'div col',
    'unordered list', 'ordered list', 'multi-column list', 'collapsed list', 'hidden begin', 'hidden end', 'plainlist end', 'start plainlist'}
DATES = {'start date', 'start date and age', 'start-date', 'startdate', 'start and end dates', 'end date', 'end-date', 'date', 'dts', 'birth date'}
CIRCA = {'circa', 'c.', 'c', 'ca', 'ca.', 'floruit'}
OTHER_LANGUAGE = {'ill', 'interlanguage link', 'illm', 'interlanguage link multi'}
SHIPS = {'ship', 'hms', 'uss', 'ss', 'sms', 'ijn', 'hmcs', 'hmas', 'mv'}
BREAKS = {'break', 'br', 'pb', 'clear', 'paragraph break'}
DASHES = {'ndash', 'mdash', 'snd', 'spnd', 'spaced ndash', 'en dash', 'dash', '-', 'endash', 'emdash', 'nbnd', 'en-dash'}
BLANKS = {'·', '•', 'dot', 'line-height', 'spaces', 'space', 'increase', 'decrease', 'steady', 'tick', 'cross', 'yes', 'no', 'dunno', 'unknown', 'n/a', 'na', 'color box', 'legend'}


# ---------- wiki text to plain fields ----------

def closing(text, i):
    """The end of the {{template}} that starts at i."""
    depth = 0
    while i < len(text):
        if text.startswith('{{', i):
            depth += 1
            i += 2
        elif text.startswith('}}', i):
            depth -= 1
            i += 2
            if depth == 0:
                return i
        else:
            i += 1
    return len(text)


def split(text, mark='|'):
    """Splits at marks that stand outside of {{ }} and [[ ]]."""
    out, last, curly, square, i = [], 0, 0, 0, 0
    while i < len(text):
        two = text[i:i + 2]
        if two in ('{{', '}}', '[[', ']]'):
            if two[0] in '{}':
                curly = max(0, curly + (1 if two == '{{' else -1))
            else:
                square = max(0, square + (1 if two == '[[' else -1))
            i += 2
            continue
        if text[i] == mark and not curly and not square:
            out.append(text[last:i])
            last = i + 1
        i += 1
    return [*out, text[last:]]


def cut_box(text):
    """The wiki text of the battle table alone, or None."""
    m = BOX.search(text)
    return text[m.start():closing(text, m.start())] if m else None


def read_box(box):
    """The fields of the table, with names in lower case and without blanks: combatant1, commander1, strength1, result, date ..."""
    out = {}
    for part in split(NOTE_TAGS.sub(' ', box)[2:-2])[1:]:
        name, equals, value = part.partition('=')
        if equals:
            out[re.sub(r'[\s_]+', '', name.lower())] = value.strip()
    return out


def expand(text, depth=0):
    """Replaces templates by plain text."""
    out, i = [], 0
    while (j := text.find('{{', i)) >= 0:
        out.append(text[i:j])
        i = closing(text, j)
        out.append(template(split(text[j + 2:i - 2]), depth))
    return ''.join(out) + text[i:]


def template(parts, depth):
    name = re.sub(r'\s+', ' ', parts[0].replace('_', ' ').strip().lower())
    named, free = {}, []
    for a in parts[1:]:
        key, equals, value = a.partition('=')
        if equals and re.fullmatch(r'\s*[a-z_ \-]{1,24}', key, re.I):
            named[key.strip().lower()] = value
        else:
            free.append(value if equals and key.strip().isdigit() else a)
    inner = [expand(a, depth + 1) for a in free] if depth < 12 else []
    if depth > 12 or name in NOTES or name.startswith(('cite ', '#')):
        return ''
    if name in FATES:
        return f' ⟨{FATES[name]}⟩ '
    if name in FLAGS or name.startswith('flagicon'):
        label = re.sub(r'\s+', ' ', free[0]).strip() if free else ''
        shown = named.get('name') or named.get('text') or label
        return f' ⟦{label}⟧ ' + (expand('' if shown.strip().lower() == 'none' else shown, depth + 1) if name in NAMED_FLAGS else '')
    if name in COUNTRY_CODES and not free:
        return f' ⟦{COUNTRY_CODES[name]}⟧ {COUNTRY_CODES[name]} '
    if name in LISTS or 'list' in name:
        return '\n' + '\n'.join(a if a.strip().startswith('*') else '* ' + a.strip() for a in inner) + '\n'
    if name in OTHER_LANGUAGE:
        name = free[0].strip() if free else ''
        if named.get('lt') and any(ord(c) > 0x24F and c.isalpha() for c in name):
            name = named['lt'].strip()  # the article exists only in another alphabet
        return f'[[{name}]]' if name else ''
    if name in DATES:
        return ' '.join(x.strip() for x in free)
    if name == 'osd' or name.startswith(('oldstyledate', 'old style date')):
        return ' ' + ' '.join(x.strip() for x in free[:2]) + ' '
    if name in CIRCA:
        return ' c. ' + '–'.join(x for x in inner if x.strip())
    if name in SHIPS:
        return ' ' + ' '.join(x.strip() for x in (free[:2] if name == 'ship' else free[:1])) + ' '  # without the year or number that tells ships of one name apart
    if name in BREAKS:
        return '\n'
    if name in DASHES:
        return ' – '
    if name in BLANKS or not inner:
        return ' '
    if name in ('nihongo', 'nihongo2'):
        return inner[0]
    return f' {inner[-1] if name in LAST_PART else max(inner, key=len)} '


def lines(text):
    text = PICTURE.sub(' ', expand(text or ''))
    text = re.sub(r'\[\[[^\[\]]*\]\]', lambda m: re.sub(r'\s*(?:<\s*br[^>]*>|\n)\s*', ' ', m.group(), flags=re.I), text)
    text = re.sub(r'<\s*(?:br|hr|/?p|/?div|/?li|/?ul|/?center)\b[^>]*>', '\n', text, flags=re.I)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', text)).replace('\xa0', ' ')
    return [line.rstrip() for line in text.split('\n') if line.strip(" \t*:;'-–—|")]


def bare(line):
    """A line without marks, links and bold type."""
    return re.sub(r'\s+', ' ', re.sub(r"'''?", '', LINK.sub(r'\1', re.sub(r'⟦[^⟧]*⟧|⟨\w+⟩|†', ' ', line)))).strip()


def plain(text):
    return ' / '.join(bare(line).strip(' *:') for line in lines(text)).strip()


def entries(text):
    """One entry per line: flags, links as (target, label), bold type, fates and the plain text."""
    out, flags = [], []
    for raw in lines(text):
        line = raw.lstrip('*:# ')
        found = [x.strip() for x in re.findall(r'⟦([^⟧]*)⟧', line)]
        links = [(a.split('#')[0].strip().replace('_', ' '), (b or a).strip(" '")) for a, b in re.findall(r'\[\[([^\]\[|]+)(?:\|([^\]\[]*))?\]\]', line)
                 if a.split('#')[0].strip() and not re.match(r'(?:file|image|category|wikt|:)', a, re.I)]
        words = bare(line).strip(' *:;,–—-|')
        if not links and not words and found:
            flags = found  # a flag on a line of its own belongs to the next line
            continue
        if links or len(words) > 1:
            out.append({'flags': found or flags, 'links': links, 'bold': "'''" in line, 'fates': re.findall(r'⟨(\w+)⟩', line) + (['killed'] if '†' in line else []), 'text': words})
            flags = []
    return out


def unfolded(text):
    """The text with the titles of its folded lists written out. Among the nations the title is the main one, and the list below it names the vassals and allies."""
    out, i = [], 0
    while (j := text.find('{{', i)) >= 0:
        end = closing(text, j)
        name, *parts = split(text[j + 2:end - 2])
        title = next((value for key, _, value in (a.partition('=') for a in parts) if key.strip().lower() == 'title'), '') if 'list' in name.lower() else ''
        out.append(text[i:j] + (f"\n{re.sub(r'<br ?/?>', ' ', title)}\n" if title.strip() else '') + text[j:end])
        i = end
    return ''.join(out) + text[i:]


def fold(text):
    """Lower case without accents."""
    text = text.lower()
    for a, b in (('ø', 'o'), ('ł', 'l'), ('đ', 'd'), ('ß', 'ss'), ('æ', 'ae'), ('œ', 'oe'), ('ı', 'i'), ('ð', 'd'), ('þ', 'th'), ('ʻ', "'"), ('’', "'")):
        text = text.replace(a, b)
    return ''.join(c for c in unicodedata.normalize('NFKD', text) if not unicodedata.combining(c))


# ---------- the date ----------

MONTHS = 'january february march april may june july august september october november december'.split()
SEASONS = {'winter': 1, 'spring': 4, 'summer': 7, 'autumn': 10, 'fall': 10}


def read_year(date, title=''):
    """The year of a battle (negative before Christ), from the date field, else from the title; None if there is none."""
    for text in (date, title):
        text = re.sub(r'[–—]', '-', text)
        bc, ad = re.search(r'(?<![A-Za-z])B\.?\s?C', text), re.search(r'\b(?:AD|CE|A\.D\.)\s*(\d{1,4})\b|\b(\d{1,4})\s*(?:AD|CE|A\.D\.)', text)
        if ad and not bc:
            return int(ad.group(1) or ad.group(2))
        if bc:
            m = re.search(r'(\d{1,4})(?:\s*(?:/|-|or|to)\s*\d{1,4})?\s*B\.?\s?C', text)
            if m:
                return -int(m.group(1))
        m = re.search(r'(?<![\d.])(?<!\d,)([12]\d{3})(?!\d|,\d)', text) or re.search(r'(?:^|[^\d,.])([3-9]\d{2})(?![\d,])', text)
        m = m or re.search(rf'(?:{"|".join(MONTHS)}|{"|".join(SEASONS)})\D{{0,8}}(\d{{2,3}})\b(?!\s*(?:-|,|{"|".join(MONTHS)}))', text, re.I)
        m = m or re.fullmatch(r'\D*?(\d{2,3})(?:\s*(?:-|or(?: early)?)\s*\d{2,3})?\D*', text) or re.search(r'\((?:AD )?(\d{2,3})(?:-\d{2,3})?\)', text)
        if m and int(m.group(1)) > 31:
            return -int(m.group(1)) if bc else int(m.group(1))
    return None


def read_day(date):
    """A number that puts the battles of one year in order: month times 100 plus day, 0 if unknown."""
    text = date.lower()
    found = re.search(rf'(\d{{1,2}})?(?:\s*[-–—/]\s*\d{{1,2}})?(?:st|nd|rd|th)?\s*(?:of )?\b({"|".join(MONTHS)})\b\s*(\d{{1,2}})?(?!\d)', text)
    if found:
        day = next((int(x) for x in (found.group(1), found.group(3)) if x and 0 < int(x) < 32), 0)
        return (MONTHS.index(found.group(2)) + 1) * 100 + day
    if (found := re.search(r'(?<!\d)\d{3,4} (\d{1,2}) (\d{1,2})\b', text)) and 0 < int(found.group(1)) < 13 and int(found.group(2)) < 32:  # {{start date|1862|9|17}}
        return int(found.group(1)) * 100 + int(found.group(2))
    return next((100 * month for season, month in SEASONS.items() if season in text), 0)


# ---------- which war ----------

A_WAR = re.compile(r'\bwars?\b|crusades?\b|rebellion|revolt|revolution|uprising|insurrection|reconquista|risorgimento|jacobite rising|conquest|conflicts?\b', re.I)
A_CAMPAIGN = re.compile(r'\b(?:invasions?|insurgency|jihad|rising|expeditions?|campaigns?|offensives?|front|theat(?:er|re)|operation|raids?|anarchy|troubles|fitna|incursions?|mutiny|period)\b', re.I)
SINGLE_FIGHT = re.compile(r'\b(?:battles?|sieges?|combat|capture|fall|storming|skirmish|action) of\b', re.I)
NO_WAR = re.compile(r'^(?:list|history|chronology|timeline|outline)\b|^wars involving', re.I)
WORLD_WARS = ((1914, 1918, 'World War I', re.compile(r'world war i\b|first world war|\b(?:front|theat(?:er|re)|campaign|offensives?|operation)\b', re.I)),
              (1939, 1945, 'World War II', re.compile(r'world war ii\b|second world war|pacific war|\b(?:front|theat(?:er|re)|campaign|offensives?|operation|invasion of (?:poland|france|germany|sicily|italy))\b', re.I)))


def read_war(box, year=None):
    """The war a battle belonged to, from the field 'partof'; an empty text if none is named."""
    every = [t for e in entries(box.get('partof', '')) for t, _ in e['links']]
    links = [(t, re.sub(r'\s*\([^)]*\)', '', t).strip()) for t in every if not NO_WAR.search(t)]
    short = [name for _, name in links if A_WAR.search(name) or not SINGLE_FIGHT.search(name)]
    text = next((s for pattern in (A_WAR, A_CAMPAIGN, re.compile('')) for s in reversed(short) if pattern.search(s)), '')
    if not every:
        text = re.sub(r'^(?:part of )?(?:the )?', '', plain(box.get('partof', '')).split(' / ')[0], flags=re.I)
        text = text if len(text) < 60 and not SINGLE_FIGHT.search(text) else ''
    text = re.sub(r'^.*?\b(?:theat(?:er|re)|front|phase|parts?|battles|campaigns?|operations?) (?:of|in|during) (?:the )?(?=.*\bwars?\b)', '', text, flags=re.I)
    for first, last, name, pattern in WORLD_WARS:
        if year is not None and first <= year <= last and (pattern.search(text) or any(f'({name}' in t for t, _ in links)):
            return name
    return text[:1].upper() + text[1:]


# ---------- who won ----------

# The winner is named by an adjective ("Swedish victory"), the sides by nations. For every adjective: parts of the names it fits.
ADJECTIVES = {
    'french': 'franc|french|frank|armagnac|valois|vichy', 'franco': 'franc|french', 'dutch': 'dutch|netherland|united prov|states army|states gen|holland|batav|union of utrecht',
    'spanish': 'spain|spanish|castil|aragon|nationalist', 'english': 'engl|british|britain|parliament|anglo', 'british': 'brit|united kingdom|engl|east india|loyalist|anglo|scot',
    'anglo': 'engl|brit|anglo|united kingdom', 'scottish': 'scot|alba\\b', 'scots': 'scot|alba\\b', 'welsh': 'wales|welsh|gwynedd|deheubarth|powys',
    'irish': 'ireland|irish|gael|ulster|leinster|munster|connacht', 'anglo-irish': 'lordship of ireland|engl', 'gaelic irish': 'gael|connacht|leinster|thomond|tyrone|ulster',
    'danish': 'denmark|danish|dane|kalmar', 'dano': 'denmark|danish', 'swedish': 'swed', 'norwegian': 'norw', 'finnish': 'finland|finn|white guard',
    'polish': 'pol(?:and|ish|e)|commonwealth|krakow|sandomierz|masov|silesia|schinesghe', 'german': 'german|reich|prussia|wehrmacht|nazi',
    'greek': 'greece|greek|athen|spart|hellen|syracus|maced|corinth|theb|ionia|byzant|taras|epir|phoca|plataea|delian|cyrus|aetol|achaea|naxos', 'greco': 'greece|greek|hellen',
    'swiss': 'switz|swiss|confedera|canton|bern|zurich', 'turkish': 'turk|ottoman|seljuk|seljuq|kemal|karaman|danishm|aydin', 'turkic': 'turk|khagan|karluk|turges|gokturk',
    'ottoman': 'ottoman|turk|algeria|tunis|tripoli', 'persian': 'persia|achaemen|sasan|sassan|safavid|iran|afsharid|qajar|zand', 'iranian': 'iran|persia|safavid|qajar',
    'sassanid': 'sasan|sassan|persia', 'sasanian': 'sasan|sassan|persia', 'byzantine': 'byzant|eastern rom|roman emp|nicaea|trebiz', 'roman': 'rome|roman|severan', 'carthaginian': 'carth|punic',
    'american': 'united states|americ|u\\.s|continental|patriot|thirteen|texas|texian|virginia|militia|massachus|new york|new england|carolina|connecticut|kentuck',
    'patriot': 'patriot|united states|continental|militia|carolina|thirteen|new york|cauca|gran colomb|guayaquil|venez|united provinces|peruvian rep|chachapoya|chile', 'union': 'union|united states|u\\.s|federal', 'confederate': 'confederate', 'federal': 'union|united states|federal',
    'japanese': 'japan|shogunate|hideyoshi', 'chinese': 'china|chinese|qing|ming|kuomintang|tang|song|han|republic of china', 'nationalist': 'nationalist|kuomintang|republic of china|franco',
    'communist': "communist|people|new fourth army|eighth route's|soviet|viet|red army|pla\\b", 'vietnamese': 'viet|dai viet|annam|trinh|nguyen|tay son|cham', 'korean': 'korea|joseon|goryeo|goguryeo|silla|baekje|balhae',
    'indian': 'india|sikh|maratha|mughal|native|sioux|lakota|cheyenne|apache|shawnee|confederacy', 'native american': 'sioux|lakota|cheyenne|apache|shawnee|confederacy|native|creek|iroquois|comanche|nez perce',
    'arab': 'arab|caliph|rashidun|umayyad|muslim|abbasid|aghlabid|lakhm|ghassan|egypt|syria',
    'muslim': 'muslim|islam|caliph|rashidun|umayyad|abbasid|ayyubid|seljuk|zengid|fatimid|mamluk|almoravid|almohad|granada|taifa|sultan|emirate|medina|ghaznavid|delhi|artuqid|damascus|mosul|ottoman|adal|cordoba',
    'crusader': 'crusad|jerusalem|antioch|templar|hospitaller|teuton|edessa|tripoli|livonian|kingdom of|venice|angevin|holy roman', 'crusaders': 'crusad|livonian|teuton|jerusalem',
    'christian': 'christian|castil|leon|aragon|navarre|portug|jerusalem|kingdom of|crusad|asturi|barcelona|venice|spain|holy league|hungar|malta|pisa|genoa|de vivar|papal',
    'mongol': 'mongol|yuan|ilkhan|golden horde|chagatai|jochi', 'mamluk': 'mamluk|egypt', 'russian': 'russia|rus\\b|muscov|tsar|moscow|novgorod|kiev|vladimir|cossack|russ', "rus'": "rus\\b|rus'|kiev|novgorod|chernig",
    'muscovite': 'musc|moscow|tsardom', 'soviet': 'soviet|ussr|red army|russian sfsr|bolshev', 'bolshevik': 'bolshev|soviet|red army|russian sfsr', 'red army': 'soviet|red army|russian sfsr|bolshev', 'white': 'white|south russia|volunteer army|don army',
    'allied': 'allied|allies|alliance|coalition|united kingdom|british emp|united states|united nations|entente|canad|soviet|austral', 'allies': 'allied|allies|coalition|united kingdom|british emp|united states',
    'alliance': 'alliance|allied|allies|league', 'entente': 'entente|allied|france|british|russia|serbia', 'axis': 'axis|german|italy|japan|romania', 'imperial': 'holy roman|imperial|austria|habsburg|emperor|catholic league',
    'imperialist': 'holy roman|imperial|austria|habsburg', 'austrian': 'austri|habsburg|holy roman|imperial', 'austro': 'austri|habsburg', 'habsburg': 'habsburg|austri|holy roman|spain|imperial',
    'hungarian': 'hungar|magyar', 'magyar': 'hungar|magyar', 'bulgarian': 'bulgar', 'bulgar': 'bulgar', 'serbian': 'serb', 'serb': 'serb|duklja', 'croatian': 'croat', 'romanian': 'romania|wallach|moldav',
    'wallachian': 'wallach', 'moldavian': 'moldav|moldov', 'ukrainian': 'ukrain|cossack|zaporozh', 'cossack': 'cossack|zaporozh|hetman', 'ruthenian': 'galicia|volhyn|rus|novgorod', 'lithuanian': 'lithuan',
    'latvian': 'latvia', 'estonian': 'esto|oesel|ugand|laane', 'prussian': 'pruss', 'bavarian': 'bavar', 'saxon': 'saxon|wessex|mercia|angle', 'west saxon': 'wessex', 'mercian': 'mercia',
    'anglo-saxon': 'saxon|wessex|mercia|engl|angle|northumb', 'parliamentarian': 'parliament|roundhead|new model|covenanter', 'parliamentary': 'parliament|roundhead', 'royalist': 'royal|cavalier|spain|spanish|loyal|crown|king',
    'royal': 'royal|king|crown|france', 'crown': 'crown|kingdom', 'covenanter': 'covenant', 'jacobite': 'jacobi', 'williamite': 'william|dutch|england', 'government': 'government|great britain|kingdom|republic|royal',
    'yorkist': 'york', 'lancastrian': 'lancast', 'burgundian': 'burgund', 'norman': 'norman|apulia|hauteville|roger i\\b|county of sicily', 'italo-norman': 'apulia|norman', 'angevin': 'anjou|angevin', 'breton': 'britt|breton|montfort',
    'viking': 'viking|dane|danish|denmark|norse|norw|heathen|sweden|varang|dublin', 'norse': 'norse|viking|norw|dane|orkney|dublin', 'pictish': 'pict', 'brittonic': 'brit', 'brythonic': 'brit|rheged|strathclyde|gododdin',
    'egyptian': 'egypt|ptolem|fatimid|mamluk|ayyubid|new kingdom', 'ptolemaic': 'ptolem|egypt', 'hittite': 'hitt|hatti', 'athenian': 'athen|delian', 'spartan': 'spart|lacedaem|peloponn', 'theban': 'theb|boeot',
    'argive': 'argos', 'corinthian': 'corinth|syracus', 'naxiot': 'naxos', 'peloponnesian': 'spart|peloponn|corinth', 'syracusan': 'syracus', 'siceliot': 'syracus|sicil', 'italic': 'lucan|brutt|samn',
    'macedonian': 'maced|argead|antigon', 'seleucid': 'seleuc', 'veientian': 'veii', 'caesarian': 'caesar|popular', 'pompeian': 'pompe|optimat', 'barbarian': 'vandal|goth|alamann|frank|marcom|hun',
    'israeli': 'israel', 'israelite': 'israel|judah|judea|hebrew', 'jewish': 'jew|judea|judah|israel|maccab|hasmon', 'judean': 'jud|maccab|hasmon', 'hasmonean': 'jew|judea|hasmon|maccab', 'maccabean': 'jew|judea|hasmon|maccab',
    'argentine': 'argent|united prov|buenos', 'argentinian': 'argent|united prov|buenos', 'brazilian': 'brazil', 'chilean': 'chile|patriot', 'peruvian': 'peru', 'bolivian': 'boliv', 'paraguayan': 'paragu', 'uruguayan': 'urugu|oriental',
    'ecuadorian': 'ecuador', 'mexican': 'mexic', 'colombian': 'colomb|new granada', 'venezuelan': 'venez', 'cuban': 'cuba', 'texan': 'texas|texian', 'texian': 'texas|texian', 'haitian': 'haiti|saint-dom', 'dominican': 'dominic',
    'philippine': 'philipp|filip', 'filipino': 'philipp|filip', 'thai': 'thai|siam|ayutt|sukhot', 'siamese': 'siam|thai|ayutt|thonburi', 'burmese': 'burm|toungoo|taungoo|konbaung|ava\\b|pagan|myanmar|hanthaw',
    'khmer': 'khmer|cambod', 'malayan': 'johor|bintan|pahang|malacca|malay', 'acehnese': 'aceh', 'indonesian': 'indones', 'mughal': 'mughal|mogul|timurid', 'maratha': 'marath', 'sikh': 'sikh|khalsa|misl', 'afghan': 'afghan|durrani|ghilji|hotak|taliban|kabul',
    'mysorean': 'mysore', 'nepalese': 'nepal|gorkha', 'tibetan': 'tibet', 'zulu': 'zulu', 'boer': 'boer|south african rep|orange free|transvaal', 'ethiopian': 'ethiop|abyss|shewa|begemder', 'adalite': 'adal', 'somali': 'somal|ajuran', 'mahdist': 'mahd|sudan',
    'ashanti': 'ashanti|asante', 'italian': 'ital|sardin|savoy|piedmont|rome', 'sardinian': 'sardin|piedmont|savoy', 'piedmontese': 'sardin|piedmont|savoy', 'savoyard': 'savoy', 'venetian': 'venice|venet', 'genoese': 'genoa|geno', 'florentine': 'floren',
    'milanese': 'milan|ambrosian|sforza', 'sicilian': 'sicil', 'neapolitan': 'naples|neapol|sicil', 'papal': 'papal|pope', 'guelph': 'guelph|florence|lombard|parma', 'ghibelline': 'ghibell|siena|holy roman|arezzo|forli|asti',
    'huguenot': 'huguen|protest', 'protestant': 'protest|swed|saxon|huguen|bohem', 'catholic': 'cathol|league|france|holy roman|spain', 'hussite': 'huss|tabor|orebit|prague', 'bohemian': 'bohem|czech', 'czech': 'czech|bohem',
    'flemish': 'fland|flem|ghent|bruges|county of', 'belgian': 'belg', 'portuguese': 'portug', 'castilian': 'castil', 'leonese': 'leon', 'aragonese': 'aragon|catal|sicily', 'catalan': 'catal|aragon|barcelona', 'navarrese': 'navarr|pamplona',
    'granadan': 'granad', 'almohad': 'almohad', 'almoravid': 'almorav', 'moorish': 'moor|granad|umayy|cordob|almor', 'berber': 'berber|moor|altava|aures|zenata|mauro|dorsale|kutama', 'umayyad': 'umayy|cordoba', 'abbasid': 'abbas',
    'rashidun': 'rashid|caliph|muslim', 'fatimid': 'fatim', 'ayyubid': 'ayyub', 'zengid': 'zeng', 'zayyanid': 'tlemcen|zayyan', 'hafsid': 'hafsid', 'marinid': 'marin', 'seljuk': 'selju|\\brum\\b|danishm', 'seljuq': 'selju|\\brum\\b', 'timurid': 'timur',
    'khwarazmian': 'khwar|khorezm', 'safavid': 'safav|persia|iran', 'uzbek': 'uzbek|shaybanid|bukhara', 'kazakh': 'kazakh', 'tatar': 'tatar|tartar|crimean|golden horde|kazan', 'crimean tatar': 'crimea|tatar', 'hun': 'hun', 'hunnic': 'hun',
    'visigothic': 'visigoth|goth', 'ostrogothic': 'ostrogoth|goth', 'gothic': 'goth', 'vandal': 'vandal', 'lombard': 'lombard', 'slavic': 'slav|samo|sclav|wend', 'frankish': 'franc|frank|austras|neustr|carol', 'merovingian': 'frank',
    'gallic': 'gaul|gall|arvern|helv|aedui|senon|boii|celt|insubr', 'gaulish': 'gaul|gall', 'germanic': 'german|cherusc|marcom|suebi|alemann|teuton|cimbr|goth', 'celtic': 'celt|gaul|briton|galat', 'briton': 'brit', 'parthian': 'parth',
    'pontic': 'pont', 'armenian': 'armen', 'georgian': 'georgia|iberia|kartli|kakhet|imereti|guria|mingrel', 'azerbaijani': 'azerb', 'trapezuntine': 'trebiz', 'cypriot': 'cyprus', 'albanian': 'albania|lezh|muzaka|kastrioti|kruj', 'numidian': 'numid', 'samnite': 'samnit',
    'etruscan': 'etrusc|veii', 'latin': 'latin', 'assyrian': 'assyr', 'babylonian': 'babyl|chald', 'median': 'mede|media', 'lydian': 'lydia', 'epirote': 'epir', 'aetolian': 'aetol', 'achaean': 'achae', 'rhodian': 'rhod', 'pergamene': 'pergam',
    'occitan': 'toulouse|foix|occit', 'guanche': 'mencey|guanche', 'republican': 'republic|loyalist|spain', 'rebel': 'rebel|insurg|revolt|peasant|army of|huguen|baron', 'insurgent': 'insurg|rebel', 'revolutionary': 'revolution|republic|patriot',
    'independentist': 'independ|patriot|venez|colomb|new granada|chile|argent', 'loyalist': 'loyal|royal|british', 'liberal': 'liberal', 'conservative': 'conservative', 'carlist': 'carlis', 'coalition': 'coalition|allies|united states|austria|russia|united kingdom',
    'kurdish': 'kurd|ypg|sdf|peshmerga', 'syrian': 'syria', 'iraqi': 'iraq', 'pakistani': 'pakistan', 'bangladeshi': 'banglad|mukti', 'libyan': 'liby', 'algerian': 'alger|algier|mascara|abdelkader|zwawa|rahmaniyya|constantine|titteri', 'tunisian': 'tunis', 'moroccan': 'morocc|marin|saadi|alaouit|sultanate|wattasid|alawi|republic of sale|\\brif\\b', 'saudi': 'saud|nejd',
    'nigerian': 'niger', 'angolan': 'angol', 'australian': 'austral', 'canadian': 'canad', 'new zealand': 'new zealand', 'south korean': 'south korea|united nations', 'north korean': 'north korea',
    'north vietnamese': 'north viet|viet cong|democratic republic of viet', 'south vietnamese': 'south viet|republic of viet', 'viet minh': 'viet minh|viet|democratic republic', 'us': 'united states|u\\.s', 'u.s.': 'united states|u\\.s', 'un': 'united nations|united states',
    'nato': 'nato|coalition|united states', 'azerbaijan': 'azerb', 'swabian': 'swab', 'novgorodian': 'novgorod', 'tlaxcalan': 'tlaxcal', 'aztec': 'aztec|mexica', 'inca': 'inca', 'mapuche': 'mapuche',
    'central powers': 'german|austria|ottoman|bulgaria', 'hessian': 'hess', 'riffian': 'riffian|\\brif\\b', 'rifian': 'riffian|\\brif\\b', 'ira': 'irish republic|irish volunteers|provisional ira|\\bira\\b', 'vendean': 'royal|vende', 'red': 'red army|russian sfsr|rsfsr|soviet|\\breds\\b|red guard',
    'chechen': 'chechen|mansur|ichker|jamaat|islamic international', 'partisan': 'partisan|yugoslavia', 'chadian': 'chad', 'ltte': 'tamil', 'pavn': 'north viet', 'vrs': 'republika srpska', 'arbih': 'republic of bosnia|bosnia and herzegovina',
    'hvo': 'herzeg-bosnia|croatian def', 'senussi': 'sanusi|senussi', 'south african': 'south africa', 'nicaraguan': 'nicarag', 'samogitian': 'lithuan|samogit', 'commonwealth': 'united kingdom|australia|poland|polish', 'iberian': 'iberia|kartli'}
NO_NATION = set('''decisive tactical strategic operational major minor pyrrhic narrow clear crushing overwhelming significant marginal partial limited phyrric total complete great final eventual initial
    costly local moral indecisive possible probable likely disputed claimed alleged naval military the and with for but some contested definitive partially ultimately short long term temporary outright conclusive
    bloody hard fought substantial important small large result see below section aftermath army forces force troops defensive offensive combined joint united led supported backed kingdom republic empire of de facto
    stunning convincing resounding heavy slight both sides claim successful'''.split())
UNDECIDED = re.compile(r'inconclusive|indecisive|\bdraw\b|stalemate|no clear|both sides|status quo|unclear|unknown|mutual|undecided|disputed|no victor|ceasefire|cease-fire|negotiated|truce|\bnone\b|compromise|not decisive|debated|uncertain|ongoing|no result|standoff', re.I)
AXIS = re.compile(r'\bnazi\b|german (?:empire|reich)|\bgermany\b|(?:empire of|imperial) japan|wehrmacht')
PHASE = re.compile(r'\b(?:first|second|third|1st|2nd|3rd|initial(?:ly)?|eventual(?:ly)?)\b(?! (?:republic|empire|bulgarian|french|spanish|polish|turkic|mexican|brazilian|triumvirate|coalition))', re.I)
VICTORY = r'victor(?:y|ious)|victories|wins?|won|success(?:ful)?|triumph'


def side_words(box):
    """For both sides the text that names the nations, the first nation and the commanders, and the number of nations."""
    out = []
    for k in '12':
        nations, people = (entries(unfolded(' '.join(box.get(f'{field}{k}{x}', '') for x in ('', 'a', 'b', 'c')))) for field in ('combatant', 'commander'))
        texts = [fold(' | '.join(' '.join([*e['flags'], *(t for link in e['links'] for t in link), e['text']]) for e in es)) for es in (nations, nations[:1], people)]
        texts = [re.sub(r'\b(?:ukgbn?i|uk)\b', 'united kingdom', re.sub(r'\busa?\b|\bunited colonies\b', 'united states', re.sub(r'\bcsa\b', 'confederate states', re.sub(r'\bger\b', 'germany', t)))) for t in texts]
        out.append(dict(zip(('nations', 'first', 'people'), texts)) | {'allies': len({e['links'][0][0] if e['links'] else e['text'] for e in nations})})
    return out


def adjectives(text, pairs=True):
    """The words that may name a side, two-word names such as "North Korean" first."""
    text, found = fold(text), []
    for name in sorted((k for k in ADJECTIVES if ' ' in k), key=len, reverse=True):
        if pairs and name in text:
            found.append(name)
            text = text.replace(name, ' ')
    text = text.replace('anglo-irish', ' anglo-irish ')
    words = re.findall(r"anglo-irish|anglo-saxon|italo-norman|[a-z][a-z'.]+", text)
    return found + [w for w in words if w not in NO_NATION and len(w) > 1]


def side_of(words, sides):
    """1 or 2 for the side the words fit best, None if they fit both or neither."""
    score = [0.0, 0.0]
    for w in words:
        pattern = ADJECTIVES.get(w) or r'\b' + re.escape(w[:5] if len(w) > 6 else w[:4] if len(w) > 4 else w)
        for i, side in enumerate(sides):
            score[i] += 2 * bool(re.search(pattern, side['nations'])) + 1.6 * bool(re.search(pattern, side['first']))  # "English rebels" at the end of the other side's list count less
            score[i] += bool(len(w) > 3 and re.search(r'\b' + re.escape(w[:5]), side['nations']))
            score[i] += bool(len(w) > 3 and w not in ADJECTIVES and re.search(pattern, side['people']))
    return None if abs(score[0] - score[1]) < 0.4 else 1 if score[0] > score[1] else 2


def named_side(text, sides):
    words = adjectives(text)
    if faction := re.search(r'\b(anti|pro)-([a-z]+)', fold(text)):
        named = [faction.group() in side['nations'] for side in sides]
        if named.count(True) == 1:  # the side is called "Anti-Gaddafi forces"
            return 1 if named[0] else 2
        if faction.group(1) == 'anti':
            return {1: 2, 2: 1, None: None}[side_of([faction.group(2)], sides)]
    if {'allied', 'allies'} & set(words) and (axis := [bool(AXIS.search(side['nations'])) for side in sides]).count(True) == 1:
        return 2 if axis[0] else 1  # in both world wars the Allies are the side without Germany and Japan
    side = side_of(words, sides) or side_of(adjectives(text, pairs=False), sides)
    if not side and {'allied', 'allies', 'alliance', 'coalition'} & set(words) and sides[0]['allies'] != sides[1]['allies']:
        return 1 if sides[0]['allies'] > sides[1]['allies'] else 2  # "Allied victory" where no side is called the allies: the one with more nations
    return side


def read_winner(box):
    """1 or 2 for the side that won, 0 if the battle was undecided, None if the table does not say it clearly."""
    sides, phases = side_words(box), []
    for raw in lines(box.get('result', ''))[:4]:
        line = bare(raw).strip(' *:•')
        short = re.sub(r'\([^()]*\)', ' ', line)
        winner = winner_in(short if re.search(rf'{VICTORY}|defeat', short, re.I) else line, sides)
        if PHASE.search(line):
            phases.append(winner)
        elif winner is not None:
            return winner
    found = set(phases) - {None}
    return found.pop() if len(found) == 1 else 0 if found else None  # one side won the first part and the other the second


def winner_in(line, sides):
    m = re.search(rf'(?:{VICTORY})\s+(?:for|of|by|to)\s+(?:the\s+)?([^.;,:(]+)', line, re.I) or re.search(rf'^(.*?)\b(?:{VICTORY})\b', line, re.I)
    if m and re.search(r'both sides|each side', line, re.I):
        return 0
    if m and (side := named_side(m.group(1), sides)):
        return side
    lost = re.search(r'^(.*?)\bdefeat(?:ed)?\b', line, re.I) or re.search(r'defeat of (?:the )?(.+)', line, re.I)
    if lost and 'victory' not in line.lower() and (side := named_side(lost.group(1), sides)):
        return 3 - side
    return 0 if UNDECIDED.search(line) else None


# ---------- how many ----------

MEN = r"""men|man|troops?|soldiers?|infantry(?:men)?|foot(?:men|soldiers)?|cavalry(?:men)?|horse(?:men)?|hoplites?|warriors?|legionar(?:y|ies)|samurai|archers?|bowmen|longbowmen|crossbowmen|knights?|marines?
    |militia(?:men)?|regulars?|strong|total|personnel|fighters?|combatants?|effectives?|sabres?|sabers?|bayonets?|rifles?|swords|lances|riders?|dragoons?|hussars?|cossacks?|janissar(?:y|ies)|spearmen|pikemen
    |musketeers?|arquebusiers?|peltasts?|skirmishers?|mercenar(?:y|ies)|volunteers?|conscripts?|guards?|guardsmen|sepoys?|auxiliar(?:y|ies)|allies|rebels?|insurgents?|guerrillas?|irregulars?|tribesmen|peasants?
    |sailors?|seamen|crew|gunners?|artillerymen|garrison|defenders?|attackers?|civilians|natives?|indians?|braves|men-at-arms|heavy|light|elite|army|force|veterans?|reinforcements?|paratroopers?|partisans?
    |engineers?|levies|levy|retainers?|warband|swordsmen|axemen|slingers?|housecarls?|soldats?|hommes|combat|ground|active|regular|strength|members|recruits|reservists?|mounted|ashigaru|noblemen|nobles|crusaders
    |turcopoles|sergeants|squires|companions|hypaspists|phalangites|phalanx|cataphracts|clibanarii|croats|cuirassiers|carabiniers|grenadiers|jägers?|chasseurs|lancers|uhlans|mamluks?|militants?|police|policemen
    |commandos|airborne|ansars?|kurds|tatars|mongols|turks|greeks|romans|persians|gauls|germans|spaniards|french|british|english|scots|russians|swedes|danes|poles|austrians|prussians|saxons|bavarians|americans|union
    |confederates?|japanese|chinese|koreans|arabs|berbers|numidians|thessalians|macedonians|athenians|spartans|thebans|carthaginians|iberians|celts|normans|vikings|huns|goths|vandals|franks|lombards|bulgarians|serbs
    |hungarians|moldavians|wallachians|albanians|venetians|genoese|dutch|portuguese|castilians|zulus|boers|sikhs|marathas|afghans|muslims|christians|soviets?|poorly|well|armed|able|available|engaged|present|at least"""
SHIP = r"""(?:war)?ships?(?: of the line)?|aircraft carriers?|triremes?|quinqueremes?|quadriremes?|galleys?|galleasses?|galleons?|vessels?|frigates?|battleships?|carriers?(?! (?:based |borne )?(?:aircraft|air|planes?|fighters|bombers))|cruisers?|destroyers?|boats?|gunboats?|junks?|longships?|sloops?|corvettes?|brigs?
    |schooners?|ironclads?|steamers?|steamships?|submarines?|u-boats?|torpedo boats?|cogs?|carracks?|caravels?|men-of-war|men of war|sails?|of the line|monitors?|penteconters?|pentekonters?|biremes?|dromons?|fustas?
    |galiots?|galliots?|xebecs?|cutters?|bomb (?:ketch(?:e?s)?|vessels)|fire ?ships?|atakebune|sekibune|panokseon|turtle ships?|hulks?|naves|nefs?|naus?|foists?|brigantines?|flyboats?|barges?|launches|prams?|birays?|praus?
    |pinnaces?|lorchas?|steamboats?|battlecruisers?|(?:pre )?dreadnoughts?|minelayers?|minesweepers?|trawlers?|caiques?|craft|yachts?|fluyts?|barques?|gigs?|avisos?|icebreakers?"""
UNITS = {'legion': 5000, 'cohort': 480, 'century': 80, 'army group': 400000, 'arm(?:y|ies)': 70000, 'corps': 28000, 'panzer division': 13000, 'division': 12000, 'brigade': 3000, 'regiment': 1200, 'battalion': 700,
         'squadron': 150, 'compan(?:y|ies)': 110, 'platoon': 35, 'horsetroop': 60, 'tercio': 1500, 'mingghan': 1000, 'tumens?': 10000, 'ala': 480, 'detachment': 100, 'batter(?:y|ies)': 100}
OTHER = r"""officers?(?!\s+and\s+[a-z])|ncos?|guns?|cannons?|artillery|pieces|tanks?|aircraft|planes?|airplanes?|aeroplanes|fighter(?:s| aircraft| planes)|bombers?|helicopters?|elephants?|chariots?|wagons?|carts?|horses\b|camels?|mortars?|howitzers?
    |machine[- ]guns?|vehicles?|afvs?|apcs?|armou?red|assault guns|self-propelled|rockets?|rocket launchers|killed|wounded|dead|casualties|captured|prisoners|losses|days?|hours|km|miles|years?|months|villages|forts?|towers
    |catapults|trebuchets|siege|bombards|field|st\b|nd\b|rd\b|th\b|%|percent|generals|commanders|transports?|merchant(?:men| ships)?|supply|landing craft|drones|mules|cities|tribes|clans|kings|princes|lords|families|sorties
    |tons|tonnes|flags|banners|standards|-?pounders?|pdr|mm\b|cm\b|inch|in reserve"""
MEN, SHIP, OTHER = (re.sub(r'\n\s*', '', p) for p in (MEN, SHIP, OTHER))
ARMS = re.compile(r'infantry|foot|cavalry|horse|archer|bowmen|knight|hoplite|peltast|spear|pike|musket|dragoon|hussar|cossack|artillerymen|gunner|militia|regular|indians?|natives|sepoy|auxiliar|men.at.arms|sergeant|samurai'
                  r'|ashigaru|janissar|sailor|marine|mercenar|light|heavy|mounted|cuirass|lancer|skirmish|slinger|legionar')
FIGURE = r'(\d{1,3}(?:[, ]\d{3})+|\d+(?:\.\d+)?)(?:\s*(million|mil\b|thousand|k\b))?'
FIGURES = re.compile(r'(?<![\w.,/])(?:~|≈|(?:c|ca|approx)\.?\s*|(?:about|around|approximately|some|over|under|more than|less than|nearly|almost|up to|at least|circa) )?' + FIGURE
                     + r'(?:\s*(?:\+|or more)?\s*(?:[–—‒−-]|to|or|and|~|/)\s*(?:c\.\s*|~|about |around |over )?' + FIGURE + r')?\+?', re.I)
# Adjectives before the thing that is counted: "4 light field pieces", "8 armoured cruisers", "6 British divisions".
ADJECTIVE = re.compile(r'(?:(?:(?:un)?armed|armou?red|protected|unprotected|heavy|light|elite|veteran|active|regular|auxiliary|combat|ground|mounted|field|cargo|coastal|composite|third rate|large|larger|small|smaller|big|great|old|modern'
                       r'|reserve|reinforced|full|understrength|depleted|dutch|british|french|english|german|austrian|russian|spanish|portuguese|italian|greek|roman|turkish|ottoman|american|union|confederate|japanese|chinese|swedish'
                       r'|danish|polish|prussian|saxon|bavarian|belgian|canadian|australian|indian|egyptian|venetian|genoese|imperial|royal|allied|soviet|infantry|cavalry|rifle|army|naval|steam|wooden|screw|paddle|sailing|torpedo|patrol)\s+)+')
THING = rf"(?:({'|'.join(UNITS)})s?\b|({SHIP})\b|({OTHER})\b|({MEN})\b)"
DIRECT, AFTER = re.compile(THING), re.compile(rf"(?:[a-z][\w']*\s+){{0,3}}?{THING}")
ARMS_OF_UNITS = re.compile(rf"((?:(?:light|heavy|mounted|armou?red|infantry|cavalry|horse|foot|rifle|marine|guards?|grenadiers?|dragoons?|hussars?|cuirassiers?|cossacks?|artillery|super|militia|airborne|parachute|tank|mountain"
                           rf"|regular|volunteer|line|reserve|landwehr|field|and|motori[sz]ed|mechani[sz]ed|augmented|divisional|reinforced)\s+){{1,6}})({'|'.join(UNITS)})s?\b")
MOUNTED = re.compile(r'cavalry|horse|mounted|dragoon|hussar|cuirassier|cossack')
WORDS = dict(zip('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen'.split(), range(1, 17))) | {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50}
WRITTEN = re.compile(rf"\b({'|'.join(WORDS)})\b(?=\s+(?:\w+\s+){{0,2}}(?:{SHIP}|{'|'.join(UNITS)})s?\b)", re.I)
OLD_CLAIM = re.compile(r'ancient sources|according to|herodotus|livy|plutarch|arrian|diodorus|appian|polybius|claimed|chronicle|traditional|contemporary sources|primary sources|historical(?:ly)? |exaggerat')
NOT_A_NATION = re.compile(r'modern|ancient|estimate|source|initial|later|begin|end|start|reinforce|peak|early|first|second|day|phase|june|july|august|september|october|november|december|january|february|march|april|may\b|\d')
DAY = re.compile(rf'\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:{"|".join(MONTHS)})\b|\b(?:{"|".join(MONTHS)})\s+\d{{1,2}}\b(?![,\d])', re.I)
WHOLE_FLEET = re.compile(r'(?:(?!small|large|big|light|heavy|armed|merchant|auxiliary)\w+\s+)?(?:war)?ships?|vessels?|galleys?|triremes?|sails?')


REALLY_MEN = re.compile(r'\b(?:men|soldiers|warriors|troops|horsemen|samurai|knights|marines|sailors|militia|regulars|dragoons)$')
ARM = re.compile(r'\b(?:cavalry|infantry|foot|horse)$')
CLEARLY_MEN = re.compile(REALLY_MEN.pattern[:-2] + r'|engaged|fighters|militants|commandos|personnel|guerrillas|police|volunteers|effectives|strong|garrison|defenders|total)$')
PEOPLE_OF_A_UNIT = re.compile(r'\s+(?:men|soldiers|troops|fighters|members|militants|personnel|volunteers|riflemen)\b')
MODERN_UNITS = ('corps', 'panzer division', 'division', 'brigade', 'regiment', 'battalion')


def figure(digits, scale):
    return float(re.sub(r'[, ]', '', re.sub(r'(?<=\d)\.(?=\d{3}$)', '', digits) if not scale else digits)) * (1e6 if scale and scale.lower().startswith('mil') else 1e3 if scale else 1)


def numbers(line, year):
    """All numbers in one line, with what they count: men, ships, units, something else, or nothing said ('bare')."""
    out, line = [], WRITTEN.sub(lambda m: str(WORDS[m.group(1).lower()]), DAY.sub(' ', re.sub(r'\btroops? (?:of )?(?=horse|cavalry)', 'horsetroops ', re.sub(r'\barmed merchant(?:men|man| (?:ships?|vessels?|galleons?|frigates?|cruisers?))', 'armed boats', line, flags=re.I), flags=re.I)))
    for m in FIGURES.finditer(line):
        low, low_scale, high, high_scale = m.groups()
        a = figure(low, low_scale or (high_scale if high and re.search(r'mil|thou|k\b', high_scale or '', re.I) else None))
        b = figure(high, high_scale) if high else None
        if b and a < 1000 <= b and b / 12 <= 1000 * a <= b:
            a *= 1000  # "37–40,000"
        after = re.sub(r'\bcorps (?=division|brigade|troops)', '', line[m.end():m.end() + 60].lower().replace('-', ' ').replace('&', 'and').strip(' \'"').lstrip('+)('))
        before = line[max(0, m.start() - 40):m.start()].lower()
        value = (a + b) / 2 if b and a <= b <= 12 * a else a
        arms, word = ARMS_OF_UNITS.match(after), AFTER.match(after)
        words = word.group(0) if word else ''
        if not arms and (adjective := ADJECTIVE.match(after)) and (noun := DIRECT.match(after, adjective.end())) and not noun.group(4):
            word, words = noun, after[:noun.end()]
        named = arms.group(2) if arms else word.group(1) if word else None
        kind = 'unit' if named else 'bare' if not word else 'ship' if word.group(2) else 'other' if word.group(3) else 'men'
        unit = next((k for k in UNITS if named and re.fullmatch(k, named)), None)
        end = arms.end() if arms else word.end() if word else 0
        if named and (a > 1 and not re.search(r'(?:s|cavalry|group)$', after[:end]) or named == 'corps' and not arms and word.start(1) > 0):
            named, kind, unit, arms, word, words = None, 'men' if a >= 1000 or a >= 15 and re.match(r'army \w', after) else 'other', None, None, None, ''  # "36 Battalion" and "20 Army Rangers" are not 36 battalions and 20 armies
        if unit and unit != 'batter(?:y|ies)' and (a >= (40 if UNITS[unit] >= 28000 else 400) or a >= 15 and PEOPLE_OF_A_UNIT.match(after, end) or unit == 'legion' and a >= 15 and year and year > 600):
            kind, unit, word, words = 'men', None, None, ''  # "42,000 (VIII Army Corps)" and "120 Farouq Brigade fighters" are men, not corps or brigades
        if unit in MODERN_UNITS and year and year < 1600:
            kind, unit = 'other', None  # nobody knows how many men a "division" of the Middle Ages had
        mounted = unit in ('squadron', 'horsetroop') or bool(unit and arms and MOUNTED.search(arms.group(1)))
        if mounted and unit not in ('squadron', 'horsetroop'):
            value *= 0.4  # units of cavalry are smaller
        if kind == 'bare' and re.fullmatch(r'1[0-9]{3}|20[0-2]\d', low) and (year and abs(a - abs(year)) < 40 or re.search(r'\b(?:in|of|since|by|until|from|\()\s*$', before)):
            continue  # a year
        if kind == 'bare' and re.match(r'(?:st|nd|rd|th)\b', line[m.end():]):
            continue
        out.append({'value': value * UNITS[unit] if unit else value, 'kind': kind, 'unit': unit, 'mounted': mounted, 'words': words, 'part': bool(kind == 'men' and word and ARMS.search(word.group(0))),
                    'total': 'total' in before[-14:] or 'overall' in before[-12:] or bool(re.match(r'(?:\w+\s+){0,2}(?:in )?total', after)), 'modern': 'modern' in line.lower(), 'old': bool(OLD_CLAIM.search(line.lower()))})
    return out


def read_size(text, year=None, naval=False):
    """(number, 'men' or 'ships', guessed) for one side, or None. Units such as divisions are turned into men by rough guesses."""
    size, units = men_or_ships(text, year, naval)
    if size and size[1] == 'men' and not size[2] and size[0] < 1000 and units and in_units(units) > 20 * size[0]:
        return in_units(units), 'men', True  # "18 regiments (9 at half strength)" are more than 9 men
    return size


def in_units(units):
    """Men in all units, foot and horse."""
    return sum(largest(group) for group in ([n for n in units if n['mounted'] is m] for m in (False, True)) if group)


def fleet(rows):
    """Ships of one side: a number given for the whole fleet, or else the sum of all kinds of ships, nation by nation."""
    groups = [[]]
    for line, found in rows:
        if '⟦' in line and any(n['kind'] == 'ship' for n in found):
            groups.append([])
        groups[-1] += [n for n in found if n['kind'] == 'ship']
    total = 0
    for ships in groups:
        for i, n in enumerate(ships):
            before, later = (sum(m['value'] for m in part) for part in (ships[:i], ships[i + 1:]))
            generic = WHOLE_FLEET.fullmatch(n['words']) and n['value'] >= 0.9 * before and (not re.search('galley|trireme', n['words']) or later == 0)
            if n['total'] or generic or n['value'] >= 5 and n['words'].endswith('of the line'):  # frigates and smaller ships did not fight in the line
                if n['total'] and len(groups) > 2 and ships is groups[0]:
                    return n['value']
                total += n['value']
                break
        else:
            total += sum(n['value'] for n in ships)
    return total


def men_or_ships(text, year, naval):
    """(size as in read_size, all units that are named)"""
    rows = [(line, numbers(line, year)) for line in (re.sub(r'(\d),\s(?=\d{3}\b)', r'\1,', re.sub(r"'''?", '', LINK.sub(r'\1', re.sub(r'⟨\w+⟩', ' ', x)))) for x in lines(text)) if line.strip()]
    every = [n for _, found in rows for n in found]
    ships = [n for n in every if n['kind'] == 'ship']
    if naval and ships:
        return (fleet(rows), 'ships', False), []
    units = [n for n in every if n['kind'] == 'unit' and not (ships and n['unit'] == 'batter(?:y|ies)')]
    use = [(line, [n for n in found if n['kind'] == 'men' and (n['value'] >= 15 or REALLY_MEN.search(n['words']) or not units and ARM.search(n['words'])) or n['kind'] == 'bare' and n['value'] >= 20]) for line, found in rows]
    use = [(line, found) for line, found in use if found]
    if any(CLEARLY_MEN.search(n['words']) for _, found in use for n in found):
        units = [n for n in units if n['unit'] in ('legion', 'division', 'brigade', 'corps')]
    if not use:
        return ((in_units(units), 'men', True) if units else (sum(n['value'] for n in ships), 'ships', False) if ships else None), units
    flat = [n for _, found in use for n in found]
    first = next((n for n in flat if n['total']), None) or next((n for n in flat if n['modern'] and not n['part']), None)
    if first:
        return (first['value'], 'men', False), units
    if (several := by_nation(use)) is not None:
        return (several, 'men', False), units
    trusted = [n for n in flat if not n['old']] or flat
    whole = next((n for n in trusted if not n['part']), None)
    if whole and whole['value'] >= 0.9 * sum(n['value'] for n in trusted[:trusted.index(whole)]):
        return (whole['value'], 'men', False), units
    parts, seen = [], set()
    for n in trusted:
        arm = re.sub(r's$', '', n['words'].split()[-1]) if n['words'] else ''
        if arm in seen or not n['part']:
            break
        seen.add(arm)
        parts.append(n['value'])
    large = [n for n in units if n['unit'] in ('legion', 'division', 'brigade', 'corps')]
    if parts and len(large) == 1:
        return (sum(parts) + large[0]['value'], 'men', True), units
    return (sum(parts) if parts else trusted[0]['value'], 'men', False), units


def counts_ships(text):
    """Whether the strength of a side starts with its ships."""
    return next((n['kind'] == 'ship' for line in lines(text) for n in numbers(re.sub(r"'''?", '', LINK.sub(r'\1', line)), None) if n['kind'] in ('men', 'ship', 'unit')), False)


def largest(units):
    """Men in the largest kind of unit; the smaller ones are usually parts of it."""
    top = max(units, key=lambda n: UNITS[n['unit']])['unit']
    same = [n['value'] for n in units if n['unit'] == top]
    return sum(same if len(same) < 4 else same[:1])


def by_nation(rows):
    """The sum over the nations of one side, where each has a line of its own; None if the lines mean something else."""
    def main(found):
        return next((n for n in found if not n['part']), found[0])['value']
    flags = [(tuple(re.findall(r'⟦([^⟧]*)⟧', line)), found) for line, found in rows]
    if len({f for f, _ in flags if f}) >= 2:
        return sum(main(found) for f, found in flags if f)
    names = [re.match(r"\W*(?:⟦[^⟧]*⟧\s*)*([A-Z][\w'’. ]{2,40}?)\s*[:–—-]\s*", line) for line, _ in rows]
    labels = [m.group(1).lower() for m in names if m]
    if len(rows) > 1 and len(labels) == len(rows) == len(set(labels)) and not any(NOT_A_NATION.search(name) for name in labels):
        return sum(main(found) for _, found in rows)
    return None
