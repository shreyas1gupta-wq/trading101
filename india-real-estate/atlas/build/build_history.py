"""Indian homes and land since 1990: the analyst's record with the skeptic's corrections, plus our own 35-area Mumbai calculation."""
import csv, json, math, re, sys
S='/tmp/claude-0/s/368265425706/scratchpad/'; sys.path.insert(0,S)
from res import results
r=results('wf_7a1bc053-dd8'); an=r.get('analyst'); sk=r.get('skeptic') or {}
if not an: sys.exit('not ready')
t=json.dumps(an,ensure_ascii=False); hit=0; miss=[]
try: HAND=json.load(open(S+'india30/hand.json'))        # corrections I matched by hand after reading the skeptic
except FileNotFoundError: HAND=[]
for c in (sk.get('corrections') or [])+HAND:
    a,b=(json.dumps(str(c[k]),ensure_ascii=False)[1:-1] for k in('wrong','right'))
    if len(a)>5 and 1<=t.count(a)<=4: t=t.replace(a,b); hit+=1
    else: miss.append(c)
an=json.loads(t); clean=lambda x:re.sub(r'\s*\(?/tmp/\S+\)?','',x)
yrs=lambda a,b:(int(b[:4])+(int(b[5:7]) if len(b)>4 else 6)/12)-(int(a[:4])+(int(a[5:7]) if len(a)>4 else 6)/12)
A=[dict(a=x['asset'],f=x['from'],t=x['to'],n=x['nominal_pct'],r=x['real_pct'],m=round((1+x['real_pct']/100)**yrs(x['from'],x['to']),2),u=x['source_url']) for x in an['against_other_assets']]
M=[dict(n=q['place'],p=round(float(q['mid_1997_09'])),r=round(float(q['real']),1),a=round(float(q['real_adj']),1),d=round(float(q['cbd']),1)) for q in csv.DictReader(open(S+'model/mumbai30.csv')) if q['type']=='res']
K=[dict(f=x['fact'].replace('Home price per sq ft 2007-10','Starting home price per sq ft'),c=x['rank_corr'],n=x['places'],t=x['reading']) for x in an['what_was_known_at_the_start']]
T=[dict(p=x['place'],c=x['city'],k=x['kind'],f=x['from'],t=x['to'],a=x['start_price'],b=x['end_price'],u=x['unit'],n=x['nominal_pct'],r=x['real_pct'],s=x['url']) for x in an['table']]
F=[dict(f=clean(x['finding']),z=clean(x['size']),e=clean(x['evidence']),s=x['strength']) for x in an['findings']]
json.dump(dict(headline=clean(an['headline']),assets=A,mumbai=M,known=K,table=T,findings=F,model=an['for_the_30_year_model'],weak=[clean(w) for w in an['weak_points']],verdict=sk.get('verdict',''),safe=sk.get('safe_to_print',[]),fails=sk.get('does_not_hold',[])),open(S+'atlas/data/history.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(miss,open(S+'atlas/missed_history.json','w'),ensure_ascii=False,indent=1); print('assets',len(A),'areas',len(M),'places',len(T),'findings',len(F),'| corrections in',hit,'by hand',len(miss))
