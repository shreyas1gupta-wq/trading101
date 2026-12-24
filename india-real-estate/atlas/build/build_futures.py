"""Six futures to 2056: scenarios, ten types of city, robust and fragile calls, signposts, and the effect on every place."""
import csv, json, os, re, sys
S = '/tmp/claude-0/s/368265425706/scratchpad/'; O = S + 'atlas/data/'; sys.path.insert(0, S)
from res import results
r = results('wf_ae4eb0c1-d32'); X = [v for k, v in r.items() if 'integrat' in k][0]; red = next((v for k, v in r.items() if 'red team' in k), None) or {}
text = json.dumps(X, ensure_ascii=False); hit, miss = 0, []
for c in (red.get('corrections') or []) + (red.get('numbers_to_change') or []):
    if not isinstance(c, dict): miss.append(c); continue
    if 'from' in c: miss.append(c); continue
    a, b = c.get('wrong'), c.get('right')
    if not (isinstance(a, str) and isinstance(b, str)): miss.append(c); continue
    a1, b1 = json.dumps(a, ensure_ascii=False)[1:-1], json.dumps(b, ensure_ascii=False)[1:-1]
    if len(a1) > 3 and a1 in text: text = text.replace(a1, b1); hit += 1
    else: miss.append(c)
X = json.loads(text); json.dump(miss, open(S + 'atlas/missed_futures.json', 'w'), ensure_ascii=False, indent=1)
SC = [s['name'] for s in X['scenarios']]; clean = lambda t: re.sub(r'\s*\(?/tmp/\S+\)?', '', t or '').replace('*', '').strip()
E = [dict(n=s['name'], p=s['probability_pct'], g=s['real_gdp_per_head_growth'], lo=s['national_real_price_growth_low'], mid=s['national_real_price_growth_mid'], hi=s['national_real_price_growth_high'], story=clean(s['story']), win=s['winners'], lose=s['losers'], early=s['early_signs']) for s in X['scenarios']]
w = sum(s['p'] for s in E); mean = sum(s['p'] * s['mid'] for s in E) / w
odds = {}
f = S + 'forces/integrator_work/out/type_odds.csv'
if os.path.exists(f):
    for q in csv.DictReader(open(f)): odds[q['type'][2:].split(' (')[0].strip().lower()] = q
T = []
for t in X['city_types']:
    e = {k['scenario']: k['pp'] for k in t['effect_by_scenario_pp']}; q = odds.get(t['type'].split(' (')[0].strip().lower()) or {}
    T.append(dict(t=t['type'], d=clean(t['definition']), ids=t['member_ids'], e=[e.get(s) for s in SC], x=round(sum(s['p'] * (e.get(s['n']) or 0) for s in E) / w, 2), beat=round(float(q['one place beats average %'])) if q.get('one place beats average %') else None))
T.sort(key=lambda t: -t['x']); P = {}
def load(f, m):
    if os.path.exists(f):
        for q in csv.DictReader(open(f)): P[int(float(q['id']))] = dict(e=[float(q[c]) for c in ('mid', 'office', 'factory', 'aishock', 'stall', 'glut')], x=float(q['expected']), t=re.sub(r'^[A-J] ', '', q['type']))
load(S + 'forces/integrator_place_effects.csv', 0)
out = dict(title='Six futures to 2056: the country matters six times more than the type of city', lede=f'Eight specialists studied offices and AI, factories, people, land rules, transport, state finances, climate and affordability. We merged them into six futures. The odds are judgement; the sizes are held to what long records abroad support. Weighted together, home prices rise about {mean:.1f}% a year faster than inflation, and could plausibly do anything from -0.5% to 3.6%.',
    scenarios=E, mean=dict(mid=round(mean, 1), lo=-.5, hi=3.6), types=T, robust=[clean(z) for z in X['most_robust_calls']], fragile=[clean(z) for z in X['most_fragile_calls']], signposts=[clean(z) for z in X['signposts']], notes=[clean(z) for z in X['double_counting_notes']], places=P, verdict=clean(red.get('verdict', '')) if isinstance(red.get('verdict'), str) else '')
json.dump(out, open(O + 'futures.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(E), 'futures, odds sum', w, 'mean', round(mean, 2), '| types', len(T), '| places', len(P), '| red team corrections', hit, 'by hand', len(miss), '| red team in', bool(red))
