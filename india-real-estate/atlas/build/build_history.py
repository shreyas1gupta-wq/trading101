"""Indian homes and land since 1990: only what survived the skeptic, plus our own 37-area Mumbai calculation."""
import csv, json, re, sys
S='/tmp/claude-0/s/368265425706/scratchpad/'; sys.path.insert(0,S)
from res import results
r=results('wf_7a1bc053-dd8'); an=r['analyst']; sk=r['skeptic']
M=[dict(n=q['place'],p=round(float(q['mid_1997_09'])),r=round(float(q['real']),1),a=round(float(q['real_adj']),1),d=round(float(q['cbd']),1)) for q in csv.DictReader(open(S+'model/mumbai30.csv')) if q['type']=='res']; assert len(M)==37
# points a year above inflation, for every start from 1990-91 to 1997-98 (the skeptic's re-run), and the bank deposit before and after 30% tax
B=[dict(n='Shares with dividends',lo=4.9,hi=7.3),dict(n='Gold',lo=3.2,hi=5.7),dict(n='Homes, before rent',lo=1.6,hi=3.3,h=1),dict(n='Bank deposit, before tax',lo=1.2,hi=1.2),dict(n='Bank deposit, after 30% tax',lo=-1.1,hi=-1.1)]
safe=[s for s in sk['safe_to_print'] if not s.startswith('For a 30-year plan')]+['For a 30-year plan we use 1.4 points a year above inflation for the country, a little below this record, because India will age and homes start dear. One city could land anywhere from about -1.1 to +4.0.']
fails=[x for x in sk['does_not_hold']]
drop=('Nariman Point prime offices','Jaipur (lowest'); T=[]
for x in an['table']:
    if x['place'].startswith(drop): continue
    n,b,rr=x['nominal_pct'],x['end_price'],x['real_pct']; k=x['kind']
    if x['place'].startswith('All India homes, NHB'): b,rr=7127,1.47; n=round((7127/412)**(1/35.9)*100-100,2)
    if 'consultant 1997' in k: k='home price range: consultant 1997 to portal asking 2026. End price is worked out from range middles; other quotes for some areas are 26 to 43% lower'
    if 'official L&DO' in k: k='official land rate, set by administrators and partly applied backwards in 2017'
    if 'circle rate' in k: k='official circle rate; 2014 rate still in force. A 10 to 20% rise was approved on 15 December 2026 but not yet notified'
    if 'average of two valuers' in k: k='house plot: two valuers\' recollections, gathered in one later study'
    T.append(dict(p=x['place'],c=x['city'],k=k,f=x['from'],t=x['to'],a=x['start_price'],b=b,u=x['unit'],n=n,r=rr,s=x['url']))
i=next(i for i,x in enumerate(T) if x['p']=='Lajpat Nagar'); q=T[i]
T.insert(i,dict(p='Malviya Nagar',c='Bathinda',k=q['k'],f='2001',t='2024',a=4784,b=41860,u=q['u'],n=9.9,r=3.4,s=q['s']))
K=[dict(f=x['fact'].replace('Home price per sq ft 2007-10','Starting home price per sq ft'),c=x['rank_corr'],n=x['places'],t=x['reading']) for x in an['what_was_known_at_the_start']]
for k in K:
    if k['f'].startswith('Share of graduates 2011'): k['t']='Looks useful, but it fails in the longer window, and 2 of our 14 tests would pass by luck about one time in seven.'
model=['We lowered the 30-year middle for the country from 1.7 to 1.4 points a year above inflation. This record alone would support 1.7, but it does not carry the drag from ageing or from today\'s high prices.','We widened the range for one city to between -1.1 and +4.0.','We kept the gap between the best and worst fifth of cities at 0.45 points a year. In hindsight winners beat losers by about 5 points, and almost none of it was visible at the start.','We never use official land rates as growth. They only rank places on one date.','We treat a flat and a plot separately. A flat earns rent and ages. Land earns nothing and does not age.']
json.dump(dict(headline='Homes beat inflation by about 1.5 to 2.5 points a year from 1990 to 2026. Gold did better, and shares with dividends did much better. Nothing we could measure at the start reliably picked the winning cities.',bars=B,mumbai=M,known=K,table=T,safe=safe,fails=fails,model=model,weak=[re.sub(r'\s*\(?/tmp/\S+\)?','',w) for w in an['weak_points']]),open(S+'atlas/data/history.json','w'),ensure_ascii=False,separators=(',',':'))
print('areas',len(M),'places',len(T),'safe',len(safe))
