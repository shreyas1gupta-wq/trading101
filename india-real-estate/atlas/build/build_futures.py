"""Six futures to 2056: scenarios, ten types of city, robust and fragile calls, signposts, and the effect on every place."""
import csv, json, os, re, sys
S = '/tmp/claude-0/s/368265425706/scratchpad/'; O = S + 'atlas/data/'; sys.path.insert(0, S)
from res import results
r = results('wf_ae4eb0c1-d32'); X = [v for k, v in r.items() if 'integrat' in k][0]; red = next((v for k, v in r.items() if 'red team' in k), None) or {}
import futures_fix; X, bad = futures_fix.apply(X); print('changes that did not match', bad)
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
    T.append(dict(t=t['type'], d=clean(t['definition']), ids=t['member_ids'], e=[e.get(s) for s in SC], x=round(sum(s['p'] * (e.get(s['n']) or 0) for s in E) / w, 2), beat=t['beat']))
T.sort(key=lambda t: -t['x']); P = {}
def load(f, m):
    if os.path.exists(f):
        for q in csv.DictReader(open(f)): P[int(float(q['id']))] = dict(e=[float(q[c]) for c in ('mid', 'office', 'factory', 'aishock', 'stall', 'glut')], x=float(q['expected']), t=re.sub(r'^[A-J] ', '', q['type']))
load(S + 'forces/integrator_place_effects.csv', 0); RAW = P; P = {}
for t in T:                                   # place numbers added nothing in the backward test, so every place carries its type's number, except four with a named local fact
    for i in t['ids']: P[i] = dict(e=t['e'], x=t['x'], t=t['t'])
od = [s['p'] / 100 for s in E]; ex = lambda v: round(sum(a * b for a, b in zip(od, v)), 2)
def own(i, v): P[i] = dict(e=[round(z, 2) for z in v], x=ex(v), t=P[i]['t'])
r42 = RAW[42]['e']; k = -.25 - ex(r42); own(42, [z + k for z in r42]); own(52, RAW[52]['e']); own(53, [z / 1.25 if n == 3 else (z * .8 if n == 4 else z) for n, z in enumerate(RAW[53]['e'])])
for i in (65, 85, 89): own(i, RAW[65]['e'])
out = dict(title='Six futures to 2056: which India we get matters more than which city you pick', lede=f'Eight specialists studied offices and AI, factories, people, land rules, transport, state finances, climate and affordability. We merged them into six futures. The odds are judgement; the sizes are held to what long records abroad support. A red team then attacked the result and we took its corrections. Weighted together, home prices rise about {mean:.1f}% a year faster than inflation, with 8 chances in 10 of landing between -0.8% and 3.7%, and 21 in 100 of ending below today after inflation.',
    scenarios=E, mean=dict(mid=round(mean, 1), lo=-.8, hi=3.7, below=21), path=futures_fix.PATH, types=T, robust=[clean(z) for z in X['most_robust_calls']], fragile=[clean(z) for z in X['most_fragile_calls']], signposts=[clean(z) for z in X['signposts']], notes=[clean(z) for z in X['double_counting_notes']], places=P, verdict='')
json.dump(out, open(O + 'futures.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(E), 'futures, odds sum', w, 'mean', round(mean, 2), '| types', len(T), '| places', len(P), '| red team in', bool(red))
