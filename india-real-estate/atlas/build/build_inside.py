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
fixed = missed = 0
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
                        if isinstance(l[f], (int, float)) or l[f] is None:
                            m = re.search(r'-?\d+(?:,\d+)*(?:\.\d+)?', str(v)); v = float(m.group().replace(',', '')) if m else None
                        l[f] = v; hit = True
            fixed += hit; missed += not hit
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
out = {}; n = 0
for i, d in C.items():
    la, lo = float(P[i]['lat']), float(P[i]['lon']); L = []
    for l in d['localities']:
        x = (l['lon'] - lo) * math.cos(math.radians(la)) * 111.32; y = (l['lat'] - la) * 110.57; r = math.hypot(x, y)
        if r > 70: print('far away', d['city'], l['name'], round(r)); continue
        lo_p, hi_p = num(l['price_low']), num(l['price_high']); mid = (lo_p + hi_p) / 2 if lo_p and hi_p else (lo_p or hi_p)
        r1, r2 = num(l['rent_2bhk_low']), num(l['rent_2bhk_high'])
        g = gap.get((i, l['name'].lower()))
        L.append(dict(n=l['name'], z=l['zone'], s=l['stage'], p=[lo_p, hi_p], m=round(mid) if mid else None, w=clean(l['price_when']), c1=num(l['change_1y_pct']), c5=num(l['change_5y_pct']), r=[r1, r2], y=num(l['yield_pct']), mt=l['metro'], mk=num(l['metro_km']), mw=clean(l['metro_when']), hub=l['job_hub'], hk=num(l['hub_km']), up=clean(l['coming']), hz=clean(l['hazard']), call=l['call'], why=clean(l['why']), u=l['source_url'], k=round(r, 1), x=round(50 + x * 2, 1), y0=round(50 - y * 2, 1), g=g))
    n += len(L); out[i] = dict(basis=clean(d['price_basis']), L=L, how=clean(d['how_the_city_works']), value=clean(d['best_value']), traps=clean(d['traps']), next=clean(d['next_five_years']), sources=d['sources'])
A = {}
for res in (R, R2):
    for k, x in res.items():
        if isinstance(x, dict) and x.get('rules') and x.get('findings'): A = dict(headline=re.sub(r'\s*Full results:.*$', '', x['headline'], flags=re.S), findings=[dict(finding=re.sub(r'^(No|Yes)\. ', '', f.get('plain_words') or f['pattern']), title=f['pattern'], size=f['size'], evidence=f.get('cities_agree') or f.get('evidence') or '', strength=f['strength']) for f in x['findings']], rules=x['rules'], weak=x['weak_points'])
    for k, x in res.items():
        if isinstance(x, dict) and x.get('corrected_rules') and A: A['rules'] = x['corrected_rules']; A['verdict'] = x['verdict']; A['fails'] = x['does_not_hold']
json.dump(dict(cities=out, analysis=A), open(S + 'atlas/data/localities.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'cities,', n, 'localities, corrections', fixed, 'missed', missed, '| analysis', bool(A), '|', os.path.getsize(S + 'atlas/data/localities.json') // 1024, 'KB')
