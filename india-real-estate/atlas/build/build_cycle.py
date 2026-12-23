"""Cycle stage of each indexed place, with what followed that stage around the world. Also writes the 10-year tilt used by the models."""
import csv, json, os
S = '/tmp/claude-0/s/368265425706/scratchpad/'; Q = S + 'patterns/cycles/out/'
num = lambda x: float(x) if x not in ('', None, 'nan') else None
ids = {}
for r in csv.DictReader(open(S + 'proxylab/nhb_cities.csv')):
    if r['place_id']: ids[r['nhb_city']] = int(float(r['place_id']))
ids.update({'Meerut': 76, 'Pimpri Chinchwad': 77, 'Kalyan Dombivali': 78, 'New Town Kolkata': 79, 'Vizag': 24, 'Visakhapatnam': 24, 'Chandigarh (Tricity)': 25})
odds = {}
for r in csv.DictReader(open(Q + 'state_odds_pooled.csv')):
    odds.setdefault(r['state'], {})[int(r['h'])] = dict(med=round(100 * num(r['med'])), p25=round(100 * num(r['p25'])), p75=round(100 * num(r['p75'])), down=round(100 * num(r['down'])), lo=round(100 * num(r['down_min'])), hi=round(100 * num(r['down_max'])), sets=int(float(r['datasets'])))
import sys; sys.path.insert(0, S + 'model')
from realcity import tilt
WORDS = {'turning up': 'Flat for years, now starting to rise', 'deep fall': 'Well below its old high after a deep fall', 'flat or falling': 'Flat or falling after inflation', 'steady rise': 'Rising steadily', 'rise stalling': 'The rise has stalled', 'first fall after rise': 'First real fall after a rise', 'boom': 'Boom'}
out, rows = {}, []
for r in csv.DictReader(open(Q + 'india_cities_now_matched.csv')):
    i = ids.get(r['city'])
    if not i: print('no place for', r['city']); continue
    p = r['phase']; hi = num(r['above_old_high']); t = round(tilt(p, hi), 2); note = ''
    if p == 'boom':
        if hi > .30: note = 'It is on new ground: more than 30% above its old high after inflation. Abroad, booms like that were followed by lower prices five years on in 53% of country cases and 89% of US cities, against 8% and 13% for booms that only won back lost ground.'
        elif hi > .05: note = 'It is above its old high, but by less than 30%, so the warning is milder than for Greater Noida or Bhubaneswar.'
        else: note = 'It has only won back ground lost since its old high. Abroad, booms like that were followed by lower prices five years on in only 8% of country cases and 13% of US cities.'
    out[i] = dict(to='September 2026' if r.get('as_of')=='2026Q3' else 'March 2026', stage=p, words=WORDS[p], y1=round(100 * num(r['real_1y'])), y5=round(100 * num(r['real_5y'])), peak=round(100 * num(r['from_real_peak'])), high=round(100 * hi), tilt=t, note=note)
    rows.append([i, r['city'], p, t])
json.dump(dict(cities=out, odds=odds), open(S + 'atlas/data/cycle.json', 'w'), ensure_ascii=False, separators=(',', ':'))
with open(S + 'model/cycle_tilt.csv', 'w') as f:
    w = csv.writer(f); w.writerow(['id', 'city', 'stage', 'tilt']); w.writerows(sorted(rows))
print(len(out), 'places with a cycle stage')
