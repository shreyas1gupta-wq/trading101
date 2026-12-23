"""Works tracker: every road, metro, airport, factory and plan named on the city and state pages, with our own chance of it opening on time."""
import json, re
from collections import Counter
S = '/tmp/claude-0/s/368265425706/scratchpad/'; O = S + 'atlas/data/'
P = json.load(open(O + 'city-pages.json')); T = json.load(open(O + 'state-pages.json')); A = json.load(open(O + 'atlas.json')); C = {c['id']: c for c in A['cities']}
KIND = [('Metro and rapid rail', r'metro|rrts|rapid rail|monorail|namo bharat|light rail|\btram|ropeway|(?:yellow|purple|orange|green|blue|pink|aqua|red) line'), ('Airport', r'airport|aerotropolis|air terminal|runway|\bflights?\b|new terminal'), ('Railway', r'bullet|high.speed|railway|rail\b|train|freight corridor|station redevelop|suburban (?:line|quad)|\brail line'), ('Port and water transport', r'\bport\b|waterway|harbour|jetty|ferry|vadh|transshipment'), ('Road, bridge and tunnel', r'expressway|highway|ring road|flyover|bridge|tunnel|corridor|bypass|link road|coastal road|\broads?\b|elevated|\borr\b|\brrr\b|sea link|setu|\bnh-?\d|widening|lane\b|underpass|spiral'), ('Factories and industry', r'factory|\bplants?\b|semiconductor|\bfab\b|chip|industrial|manufactur|battery|electronics|textile|pharma|refinery|steel|\bnode\b|\bsez\b|economic.zone|logistics|warehouse|solar|defence|ammonia|complex|cluster|foxconn|tata|micron|vinfast|space (?:city|port|park)|rocket|unit\b'), ('Offices, IT and finance', r'data.cent|office|\bit\b|gcc|gift city|finance|tech|tidel|infopark|cyber|\bai\b|knowledge|kwin'), ('Shops, hotels and leisure', r'mall|hotel|film city|sports|stadium|convention|tourism|temple|corridor|riverfront|enclave'), ('Water, drains and power', r'water|sewer|drain|flood|dam\b|river|lake|power|sewage|hydro'), ('Hospitals and education', r'aiims|hospital|university|college|medical|\biit\b|\biim\b'), ('City plans and housing', r'master plan|town|township|housing|redevelop|slum|plan\b|capital|smart city|land.pool|layout|fsi|rules|policy|new \w+ city|new city|amaravati|phase|scheme|\bcity\b|land\b')]
def kind(t):
    t = t.lower()
    for k, r in KIND:
        if re.search(r, t): return k
    return 'Other'
def year(t):
    """The year a work is due or opened, not the year somebody last checked on it."""
    t = re.sub(r'\((?:was|from|originally|earlier|first)[^)]*\)', '', t or '')
    t = re.sub(r'(?:not confirmed|no licence|status|progress|reported|signed|done|built|complete|found|checked|as of|approved|cleared|sanctioned|awarded|laid|started|began|dropped|announced|notified|tender\w*|since)[^.;,]{0,40}?(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)?\w*\s*20\d\d', ' ', t, flags=re.I) if re.search(r'due|target|by |expected|open|official', t, re.I) and len(re.findall(r'20\d\d', t)) > 1 else re.sub(r'(?:not confirmed|status|progress|reported|signed|done|built|found|checked|as of|approved|cleared|sanctioned|awarded|laid|started|began|since)[^.;,]{0,30}?20\d\d', ' ', t, flags=re.I)
    y = [int(x) for x in re.findall(r'\b(20[2-6]\d)\b', t)]; return max(y) if y else None
def built(t):
    m = re.search(r'(\d{1,3}(?:\.\d+)?)\s?(?:%|per cent|percent)\s*(?:done|complete|built|finished|physical|progress|ready)', t or '', re.I) or re.search(r'(?:progress|about|physical)[^.;]{0,24}?(\d{1,3}(?:\.\d+)?)\s?%', t or '', re.I)
    if not m: m = re.match(r'\s*(?:about\s)?(?:\d{1,3}-)?(\d{1,3}(?:\.\d+)?)\s?%(?!\s*(?:of\s|land|acquired|cost|share|equity))', t or '')
    v = float(m.group(1)) if m else None; return v if v is not None and v <= 100 else None
def status(t):
    l = (t or '').lower()
    if 'not started' in l or 'no work' in l: return 'approved' if 'approv' in l or 'due to begin' in l or 'sanction' in l else 'proposed'
    for k, r in (('dropped', r'dropped|cancel|scrapped|withdrawn'), ('stalled', r'stall|stuck|halt|stayed by|struck down|on hold'), ('proposed', r'proposed|not yet approved|awaiting|dpr|study|seeking|not cleared|no work|announced'), ('being built', r'% done|under construction|being built|being laid|progress|work on|work under|started|partly open'), ('open', r'^open|opened|running|in service|in force|completed|inaugurated|operational|flights began'), ('tendered', r'tender|bid|contract awarded|awarded'), ('approved', r'approved|sanction|cleared|cabinet|notified')):
        if re.search(r, l): return k
    return 'being built' if built(t) else 'approved'
ONTIME = lambda s, b: None if s in ('open', 'dropped') else (3 if s in ('proposed', 'stalled') else 8 if s in ('approved', 'tendered') else 54 if b is not None and b >= 95 else 19 if b is not None and b >= 80 else 10 if b is not None else 25)
W = []; seen = set()
def add(w, cid, st):
    key = (re.sub(r'[^a-z]', '', w['n'].lower())[:26], cid or st)
    if key in seen: return
    seen.add(key); W.append(w)
for p in P:
    for w in p['works']:
        e = w.get('expected') or ''; b = built(e) or built(w['name'])
        add(dict(c=p['id'], st=C[p['id']]['state'] if p['id'] in C else '', n=w['name'], s=w['status'], e=e, y=year(e), b=b, k=kind(w['name'] + ' ' + (w.get('who_gains') or '') if kind(w['name']) == 'Other' else w['name']), a=w.get('as_of') or '', g=w.get('who_gains') or '', u=w.get('url') or '', o=ONTIME(w['status'], b)), p['id'], None)
urls = {(w['st'], w['u'], w['k']) for w in W}
for t in T:
    for w in t.get('works') or []:
        s = status(w.get('status')); e = w.get('status') or ''; k = kind(w['name']); b = built(e)
        if (t['state'], w.get('url'), k) in urls and any(x['st'] == t['state'] and x['u'] == w.get('url') and x['k'] == k and set(re.findall(r'[a-z]{4,}', x['n'].lower())) & set(re.findall(r'[a-z]{4,}', w['name'].lower())) - {'line', 'metro', 'phase', 'road', 'airport', 'expressway'} for x in W): continue
        add(dict(c=None, st=t['state'], n=w['name'], s=s, e=e, y=year(e), b=b, k=k, a=w.get('date') or '', g='', u=w.get('url') or '', o=ONTIME(s, b)), None, t['state'])
hz = dict(title='How often an official date is met', note='Central projects of ₹150 crore or more. We took each project whose own latest date fell in the next six months and looked again six months later, for ten monthly captures from July 2025 to April 2026. Self-reported progress; the same project can appear in more than one capture.', rows=[dict(l='Less than 50% built', v=10, n=246), dict(l='50 to 80% built', v=9, n=821), dict(l='80 to 95% built', v=19, n=1266), dict(l='95% or more built', v=54, n=989)],
          p=['Of 1,862 central projects running in October 2026, 64% are past their first date or have moved it. The typical slip among late ones is 22 months.', 'City metro projects that slipped did so by 35 months in the middle case, water works by 84.', 'Of 24 projects finished in October 2026, 22 finished late.', 'A practical rule: add two years to any date unless the work is 95% built, and pay for it only once you can see it.'],
          src=dict(title='MoSPI flash report, October 2026, and monthly captures of its project list', url='https://mospi.gov.in/uploads/publications_reports/publications_reports1795599340535_d31dd174-d306-4bed-af38-0f3cfb1750aa_FlashReport_October_2026_(1)_.pdf'))
ef = dict(title='What a new work does to prices nearby', rows=[
    dict(l='Metro, Mumbai Line 1', d='+6 to 8% within 1 km', w='Most of it (5 to 6%) was there up to two years before opening', u='https://www.nber.org/papers/w34650'),
    dict(l='Metro, Gurugram plots', d='-12% for each km away from a station', w='300 plots, 2007 to 2024. Gone by 1.5 to 2 km. Not proof of cause', u='https://ijcua.com/ijcua/article/view/544'),
    dict(l='Metro and rail, UK', d='A clear lift in 2 of 6 openings', w='East London line +5.6% before opening, +14% at opening, +8% later. Three openings showed nothing', u=''),
    dict(l='Metro, many countries', d='About +4% for homes on average', w='Pooled studies. Results vary widely between cities', u=''),
    dict(l='Airport, Jewar corridor', d='Flats 2.6 to 3 times, plots 2.7 to 6.4 times, 2020 to 2025', w='All before the first flight. Brokers disagree by 3.5 times on the same corridor, so treat with care', u='https://www.businesstoday.in/personal-finance/real-estate/story/yamuna-expressway-property-prices-is-it-a-good-time-to-buy-ahead-of-jewar-airport-inauguration-502399-2025-11-17')],
    note='The gain usually comes before opening day, so buying at the ribbon-cutting is late. Buying at the announcement is early: most dates slip.')
GEN = {'line', 'metro', 'phase', 'road', 'airport', 'expressway', 'crore', 'lane', 'from', 'with', 'international', 'corridor', 'highway', 'through', 'national', 'ring', 'terminal', 'project', 'section', 'railway', 'city', 'industrial', 'park', 'plant', 'first', 'second', 'four', 'about'}
tok = lambda n: set(re.findall(r'[a-z]{4,}', n.lower())) - GEN
M = []
for w in W:
    w['cs'] = [w['c']] if w['c'] else []; hit = None
    for x in M:
        if x['st'] == w['st'] and (x['k'] == w['k'] or x['u'] == w['u']):
            a, b = tok(x['n']), tok(w['n']); same = len(a & b) / max(1, min(len(a), len(b)))
            if (a and b and same >= .6) or (x['u'] and x['u'] == w['u'] and same >= .34 and x['s'] == w['s']): hit = x; break
    if hit: hit['cs'] += [c for c in w['cs'] if c not in hit['cs']]; hit['b'] = hit['b'] if hit['b'] is not None else w['b']; hit['y'] = hit['y'] or w['y']; hit['o'] = ONTIME(hit['s'], hit['b'])
    else: M.append(w)
print('merged', len(W) - len(M), 'repeats'); W = M
for w in W:
    w.pop('c')
    if w['s'] in ('stalled', 'dropped'): w['y'] = None
    if w['s'] in ('being built', 'tendered', 'approved') and w['y'] and w['y'] < 2026: w['y'] = None
order = {'being built': 0, 'tendered': 1, 'approved': 2, 'proposed': 3, 'stalled': 4, 'open': 5, 'dropped': 6}
W.sort(key=lambda w: (order[w['s']], w['y'] or 9999, w['n']))
json.dump(dict(works=W, hazard=hz, effect=ef), open(O + 'works.json', 'w'), ensure_ascii=False, separators=(',', ':'))
if __name__ == '__main__':
    print(len(W), 'works', Counter(w['s'] for w in W)); print(Counter(w['k'] for w in W)); print('with year', sum(w['y'] is not None for w in W), 'with % built', sum(w['b'] is not None for w in W)); print([w['n'] for w in W if w['k'] == 'Other'][:24])
