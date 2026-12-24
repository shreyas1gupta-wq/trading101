"""Localities inside the big cities: gather files, apply the checkers' corrections, place them on the growth map, attach the analyst's price gaps."""
import json, glob, math, os, sys, csv, re
S = '/tmp/claude-0/s/368265425706/scratchpad/'; sys.path.insert(0, S)
from res import results
try: R = results('wf_f71be70c-d81')
except Exception: R = {}
try: R2 = results(open(S + 'inside/second_run.txt').read().strip())
except Exception: R2 = {}
P = {int(r['id']): r for f in ('india/cities75.csv', 'india/next25.csv') for r in csv.DictReader(open(S + f))}
C = {}
for f in glob.glob(S + 'inside/city_*.json'):
    try: d = json.load(open(f)); C[int(d['id'])] = d
    except Exception as e: print('skipped', os.path.basename(f), str(e)[:60])
for res in (R, R2):
    for k, x in res.items():
        if re.match(r'inside\d?:\d+$', k) and isinstance(x, dict) and x.get('localities'): C[int(x['id'])] = x
num = lambda v: v if isinstance(v, (int, float)) else None
def clean(t):
    """Plain words instead of field names; drop file paths and working notes."""
    if isinstance(t, list): return [clean(x) for x in t]
    if not isinstance(t, str): return t
    t = re.sub(r"(?:Saved copy|Saved as|File|Saved at|Saved to|Working notes|Notes)[^.]*?/tmp/\S+", "", t); t = re.sub(r"\(?/tmp/\S+\)?", "", t)
    for x, y in (("price_low/high", "Prices"), ("price_low and price_high", "the two ends of the price range"), ("price_low", "low price"), ("price_high", "high price"), ("change_1y_pct", "1-year change"), ("change_1y", "1-year change"), ("change_5y_pct", "5-year change"), ("rent_2bhk_low/high", "Rents"), ("rent_2bhk", "2-bedroom rent"), ("yield_pct", "yield"), ("metro_km", "metro distance"), ("hub_km", "distance to jobs"), ("price_when", "date"), ("null", "blank")): t = t.replace(x, y)
    return re.sub(r"\s{2,}", " ", t).strip()
fixed = missed = 0; MISS = []
def apart(t):
    """'6700 (25th percentile …)' -> ('6700', '25th percentile …'); a value that is only a number or null, with the reason in brackets."""
    t = str(t).strip(); m = re.match(r'^(null|none|blank|-?[\d,]+(?:\.\d+)?)\s*(?:\((.*)\)\s*\.?)?$', t, re.I | re.S)
    if m: return m.group(1), (m.group(2) or '').strip()
    m = re.match(r'^(worth a look|fair, for living in|wait|avoid|early, high risk)\s*(?:\((.*)\)\s*\.?)?$', t, re.I | re.S)
    return (m.group(1).lower(), (m.group(2) or '').strip()) if m else (t, '')
for res in (R, R2):
    for k, x in res.items():
        if not (isinstance(x, dict) and x.get('corrections') and 'fact' in k): continue
        for c in x['corrections']:
            d = C.get(int(c.get('city_id', 0))); hit = False
            for l in (d or {}).get('localities', []):
                if l['name'].lower() == str(c.get('locality', '')).lower():
                    f = c['field']
                    if f in l:
                        v = c['right']
                        if f in ('price_low', 'price_high', 'rent_2bhk_low', 'rent_2bhk_high', 'yield_pct', 'metro_km', 'hub_km', 'change_1y_pct', 'change_5y_pct', 'second_price', 'lat', 'lon'):
                            v, why = apart(v)
                            if re.fullmatch(r'null|none|blank', v, re.I): v = None
                            else: m = re.search(r'-?\d+(?:,\d+)*(?:\.\d+)?', v); v = float(m.group().replace(',', '')) if m else None
                        elif f == 'call':
                            v, why = apart(v)
                            if why: why = why[0].upper() + why[1:]; l['_why'] = l.get('_why', '') + 'The checker lowered this from worth a look: ' + why.rstrip('.') + '. ' if l[f] == 'worth a look' else why.rstrip('.') + '. '
                        l[f] = v; hit = True
            fixed += hit; missed += not hit
            if not hit: MISS.append(c)
for d in C.values():
    for l in d['localities']:
        if l.get('_why'): l['why'] = l.pop('_why') + l['why']
json.dump(MISS, open(S + 'atlas/missed_inside.json', 'w'), ensure_ascii=False, indent=1)
sys.path.insert(0, S + 'atlas'); import area_fixes; print('area text that did not match', area_fixes.apply(C))
import area_fixes2
if R2: b2, l2 = area_fixes2.apply(C); print('second set: text that did not match', b2, '| committee words left', len(l2)); [print('   ', x) for x in l2[:30]]
gap = {}
for res in (R, R2):
    for k, x in res.items():
        if isinstance(x, dict) and x.get('value_list'):
            for v in x['value_list']: gap[(int(v['city_id']), v['locality'].lower())] = dict(g=round(v['gap_pct']), r=v['reading'], w=v['likely_reason'])
            for v in x['dear_list']: gap[(int(v['city_id']), v['locality'].lower())] = dict(g=round(v['gap_pct']), r='dear', w=v['likely_reason'])
# the analyst's file holds the gap for every area, not only the extremes
AN = {}
for f in ('inside/analysis.json', 'inside/analysis2.json'):
    try:
        for l in json.load(open(S + f))['localities']: AN[(int(l['city_id']), l['locality'].lower())] = l
    except FileNotFoundError: pass
for k, l in AN.items():
    if l.get('gap_pct') is None: continue
    if k in gap: gap[k]['g'] = round(l['gap_pct'])
    else: gap[k] = dict(g=round(l['gap_pct']), r='fair' if abs(l['gap_pct']) < 20 else 'unclear', w='')
    gap[k]['rg'] = None if l.get('rent_gap_pct') is None else round(l['rent_gap_pct']); gap[k]['kc'] = round(l['km_centre'], 1); gap[k]['kh'] = round(l['km_nearest_hub'], 1); gap[k]['pm'] = round(l['price_mid_psf'])
sys.path.insert(0, S + 'value/matched'); import by_area; BA = by_area.load(); counted = 0
out = {}; n = 0
for i, d in C.items():
    la, lo = float(P[i]['lat']), float(P[i]['lon']); L = []
    for l in d['localities']:
        x = (l['lon'] - lo) * math.cos(math.radians(la)) * 111.32; y = (l['lat'] - la) * 110.57; r = math.hypot(x, y)
        if r > 70: print('far away', d['city'], l['name'], round(r)); continue
        lo_p, hi_p = num(l['price_low']), num(l['price_high']); mid = (lo_p + hi_p) / 2 if lo_p and hi_p else (lo_p or hi_p)
        r1, r2 = num(l['rent_2bhk_low']), num(l['rent_2bhk_high'])
        g = gap.get((i, l['name'].lower())); ct = by_area.find(BA, i, l['name']); counted += bool(ct)
        L.append(dict(n=l['name'], z=l['zone'], s=l['stage'], p=[lo_p, hi_p], m=round(mid) if mid else None, w=clean(l['price_when']), c1=num(l['change_1y_pct']), c5=num(l['change_5y_pct']), r=[r1, r2], y=round(ct['y'], 1) if ct else num(l['yield_pct']), yn=ct['n'] if ct else None, mt=l['metro'], mk=num(l['metro_km']), mw=clean(l['metro_when']), hub=l['job_hub'], hk=num(l['hub_km']), up=clean(l['coming']), hz=clean(l['hazard']), call=l['call'], why=clean(l['why']), u=l['source_url'], k=round(r, 1), x=round(50 + x * 2, 1), y0=round(50 - y * 2, 1), g=g))
    n += len(L); out[i] = dict(basis=clean(d['price_basis']), L=L, how=clean(d['how_the_city_works']), value=clean(d['best_value']), traps=clean(d['traps']), next=clean(d['next_five_years']), sources=d['sources'])
# second wave: the same distance model (its shared slopes), worked out here because the analyst only saw the first ten cities
for i, c in out.items():
    if any(k[0] == i for k in AN): continue
    X = [(l, math.log(l['m']) + .459 * math.log(1 + l['k']) + .147 * math.log(1 + (l['hk'] or 5)) - (.073 if l['mt'] == 'open' and (l['mk'] or 9) <= 1.5 else 0)) for l in c['L'] if l['m']]
    if len(X) < 6: continue
    for l, v in X:
        rest = [w for m, w in X if m is not l]; g = round((math.exp(v - sum(rest) / len(rest)) - 1) * 100)      # each area is judged against the others, not itself
        l['g'] = dict(g=g, r='unclear', w='', kc=l['k'], kh=l['hk'], pm=l['m'], rg=None, big=int(abs(g) >= 35))
A = {}
for res in (R, R2):
    for k, x in res.items():
        if isinstance(x, dict) and x.get('rules') and x.get('findings'): A = dict(headline=re.sub(r'\s*Full results:.*$', '', x['headline'], flags=re.S), findings=[dict(finding=re.sub(r'^(No|Yes)\. ', '', f.get('plain_words') or f['pattern']), title=f['pattern'], size=f['size'], evidence=f.get('cities_agree') or f.get('evidence') or '', strength=f['strength']) for f in x['findings']], rules=x['rules'], weak=x['weak_points'])
    for k, x in res.items():
        if isinstance(x, dict) and x.get('corrected_rules') and A: A['rules'] = x['corrected_rules']; A['verdict'] = x['verdict']; A['fails'] = x['does_not_hold']
# what the skeptic changed: strengths, labels and the reading of a gap
SK = R.get('inside:skeptic') or {}
if A and SK:
    A['headline'] = 'Inside a city, prices fall about 30% from 5 to 10 km out, and a low price nearly always comes with a low rent. Of 193 areas in ten cities, none passes all our tests for a real bargain today. Two are worth a visit: Noida Sectors 137 and 76.'
    DOWN = {'An open metro station': ('weak', 'An open station may add 6 to 8%, but that rests on outside studies. Our own data cannot confirm it.'),
            'A metro station still being built': ('cannot tell', 'We cannot tell whether a promised station adds anything: with 22 such areas, the test would miss any premium under about 24%.'),
            'What happened when stations opened': ('weak', None), 'Last five years: core against the rest': ('weak', 'The centre rose slowest in Bengaluru. Elsewhere there was no difference.'),
            'Dearer places yield less': ('weak', 'Rents climb a little more slowly than prices. Clear in Chennai, not in Delhi, Gurugram or Hyderabad.'),
            'Locality matters as much as city': ('weak', 'Areas inside a city do differ, but two research firms rarely agree on which ones rose. We cannot tell which will win.'),
            'Cheap for its location': ('weak', 'A place that is cheap for its location did not reliably catch up later.')}
    for f in A['findings']:
        for k, (st, tx) in DOWN.items():
            if f['title'].startswith(k): f['strength'] = st; f['finding'] = tx or f['finding']
    A['traps'] = [clean(x) for x in SK['value_traps']]; A['holds'] = [clean(x) for x in SK['holds']]; A['fails'] = [clean(x) for x in SK['does_not_hold']]
    # no area passed every test for a bargain, so "good value" becomes "worth a look", and areas the second check contradicted lose it
    out = json.loads(json.dumps(out, ensure_ascii=False).replace('marked good value', 'marked worth a look')); out = {int(k): v for k, v in out.items()}
    NOT = {(1, 'lajpat nagar'): 'Second check: the low price came from one weak page; other portals ask far more.', (1, 'rohini (around sector 9)'): 'Second check: rent is about a third low as well, so this is a cheap area, not a bargain.', (1, 'dwarka (around sector 10)'): 'Second check: rent is about a quarter low as well, so this is a cheap area, not a bargain.', (1, 'mayur vihar phase 1'): 'Second check: rent is about a third low as well, so this is a cheap area, not a bargain.', (13, 'tollygunge'): 'Second check: priced well above what its location predicts, though the range is very wide.', (14, 'navrangpura'): 'Second check: our price source runs low in this city; another portal asks about 50% more.', (14, 'prahlad nagar (with satellite next door)'): 'Second check: our price source runs low in this city; another portal asks about 50% more.'}
    for i, c in out.items():
        for x in c['L']:
            if x['call'] == 'good value': x['call'] = 'worth a look'
            if (i, x['n'].lower()) in NOT: x['call'] = 'fair, for living in'; x['why'] = NOT.pop((i, x['n'].lower())) + ' ' + x['why']
    if NOT: print('not found:', list(NOT))
    V = {1: [('Dwarka (around Sector 10)', 'Dwarka (around Sector 10): planned and easier to check, but rent is low too'), ('Rohini (around Sector 9)', 'Rohini (around Sector 9): cheap to buy and cheap to rent'), ('Mayur Vihar Phase 1', 'Mayur Vihar Phase 1: society flats with a metro, low price and low rent'), ('Lajpat Nagar', 'Lajpat Nagar: only if registered prices near Rs 18,000 a sq ft turn up')], 10: [('Electronic City', 'Electronic City: an income idea at 4.1% gross, not a bargain')], 6: [('about 40% under Borivali', 'roughly 15 to 30% under Borivali, depending on the source,')], 13: [('Tollygunge near a Blue Line station:', 'Tollygunge near a Blue Line station, though it is priced above what its location predicts:')], 14: [('Navrangpura', 'Navrangpura: central with two metro lines; get a second price, because our source runs low here')]}
    for i, L in V.items():
        t = json.dumps(out[i]['value'], ensure_ascii=False)
        for x, y in L:
            if t.count(x) < 1: print('value text not found', i, x)
            t = t.replace(x, y)
        out[i]['value'] = json.loads(t)
    LEAD = {(3, 'sector 137'): ('lead', 'Four outside asking prices agree and the yield is 3.4 to 3.9%. But the gap shrinks to 7% on distance alone, some societies have open disputes, and waterlogging is reported nearby.'),
            (3, 'sector 76'): ('lead', 'Metro at the door and a normal rent. The gap is 9 to 21% depending on the method, at the edge of noise. Check registration tower by tower.'),
            (10, 'electronic city'): ('income', 'An income idea, not a bargain: the 4.1% yield is the city norm. Water comes by tanker, jobs lean on IT services, and open land limits gains.'),
            (1, 'lajpat nagar'): ('unclear', 'Our price came from one weak page. Other portals ask 20,000 to 31,000, which removes the discount.')}
    for k, l in [((i, x['n'].lower()), x) for i, c in out.items() for x in c['L']]:
        g = l['g']
        if not g: continue
        if k in LEAD: g['r'], g['w'] = LEAD[k]
        thr = 50 if k[0] in (1, 6) else 35
        g['big'] = int(abs(g['g']) >= thr and k[0] != 6)
        if k[0] == 6: g['r'] = 'unclear'; g['w'] = ('One research firm\'s Mumbai levels are not comparable between areas, so read no bargain or excess into this gap. ' + g['w']).strip()
        elif not g['big'] and g['r'] in ('dear', 'value'): g['r'] = 'unclear'
sys.path.insert(0, S + 'inside'); import pattern2; NM = {int(r['id']): r['name'] for f in ('india/cities75.csv', 'india/next25.csv') for r in csv.DictReader(open(S + f))}
two = pattern2.facts({str(i): c for i, c in out.items()}, NM) if R2 else None
json.dump(dict(cities=out, analysis=A, two=two), open(S + 'atlas/data/localities.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('areas with a counted rent', counted, '|', len(out), 'cities,', n, 'localities, corrections', fixed, 'missed', missed, '| analysis', bool(A), '|', os.path.getsize(S + 'atlas/data/localities.json') // 1024, 'KB')
