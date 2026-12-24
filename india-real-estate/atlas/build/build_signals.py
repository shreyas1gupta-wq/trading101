"""What the two signals that earned a small lean say today, city by city. Rule fixed by the signals judge on 24 December 2026:
half new motor cars (average of 1- and 3-year growth), half unsold homes against the market's own past normal (neutral where no broker counts them),
0.3 points a year per standard deviation, capped at 0.5, for years 1 and 2 only. Places the rule was never tested on stay blank."""
import csv, json, math
S='/tmp/claude-0/s/368265425706/scratchpad/'; O=S+'atlas/data/'; num=lambda x: None if x in ('',None,'nan') else float(x)
A={c['id']:c for c in json.load(open(O+'atlas.json'))['cities']}
rows=[]; blank=[]; markets={}
for r in csv.DictReader(open(S+'proxylab/judge/current_tilt_75_places_2026Q3.csv')):
    i=int(r['id']); g=num(r['quarters_to_sell_minus_own_norm']); t=num(r['tilt_points_a_year_1_and_2y'])
    if r['broker_market'] and g is not None: markets[r['broker_market']]=dict(gap=round(g,1),flag=r['slow_growth_flag'])
    if t is None: blank.append(i); continue
    car=num(r['car_growth_1y']); c3=num(r['car_growth_3y_pa']); pct=lambda x: None if x is None else round(100*(math.exp(x/100)-1),1)      # the judge's file holds log growth
    rows.append(dict(id=i,tilt=round(t,2),car=pct(car),car3=pct(c3),stock=None if g is None else round(g,1),mk=r['broker_market'],flag=r['slow_growth_flag'],note=(r['note'] or '').strip(' ;'),word='Up' if t>=.2 else 'Down' if t<=-.2 else 'Neither'))
rows.sort(key=lambda r:-r['tilt']); assert max(abs(r['tilt']) for r in rows)<=.5 and len(rows)>=40
json.dump(dict(rows=rows,markets=markets,blank=len(A)-len(rows)),open(O+'signals.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(rows),'places read'); [print(w,[A[r['id']]['name'] for r in rows if r['word']==w]) for w in('Up','Down')]; print(markets)
