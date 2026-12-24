"""REITs, small REITs, property trusts and developers: figures read from filings, a 10-year reading, and the checker's corrections."""
import json, re, sys
S='/tmp/claude-0/s/368265425706/scratchpad/'; sys.path.insert(0,S)
from res import results
r=results('wf_5b60acc8-525'); R=r.get('listed:reits'); D=r.get('listed:developers') or json.load(open(S+'listed/developers.json')); Q=r.get('listed:reading'); K=r.get('listed:checker') or {}
if not (R and Q): sys.exit('not ready: '+str([k for k in r]))
box=json.dumps(dict(R=R,D=D,Q=Q),ensure_ascii=False); hit=0; miss=[]
for c in K.get('corrections') or []:
    a,b=(json.dumps(str(c[k]),ensure_ascii=False)[1:-1] for k in('wrong','right'))
    if len(a)>4 and box.count(a)>=1 and box.count(a)<=6: box=box.replace(a,b); hit+=1
    else: miss.append(c)
B=json.loads(box); R,D,Q=B['R'],B['D'],B['Q']; key=lambda n:re.sub(r'[^a-z]','',n.lower().replace('reit','').replace('trust','').replace('realty',''))[:8]
Y={key(x['name']):x for x in Q['reits']}
facts=[dict(x,yield_now=(Y.get(key(x['name'])) or {}).get('yield_now_pct'),after_tax=(Y.get(key(x['name'])) or {}).get('after_tax_yield_pct'),need=(Y.get(key(x['name'])) or {}).get('growth_needed_for_7_after_tax_pct')) for x in R['reits']]
lst=lambda v:v if isinstance(v,list) else [z for z in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9₹])',v or '') if z]
sec=[dict(h=h,p=lst(Q.get(k)),warn=w) for h,k,w in (('What today\'s prices assume','what_prices_assume',0),('A REIT or a flat?','reit_against_flat',0),('What the developers\' numbers say','developers_reading',0),('What this tells a home buyer','signals_for_city_buyers',0),('Where this could be wrong','weak_points',1)) if Q.get(k)]
hist={}
for h in R.get('history',[]): hist.setdefault(h['name'],[]).append([h['year'],h['occupancy_pct'],h['payout_per_unit']])
json.dump(dict(title=Q['title'],lede=Q['lede'],reits=[{k:x[k] for k in('name','bear','base','bull','chance_7','chance_loss','one_line','main_risk')} for x in Q['reits']],facts=facts,small=R.get('small_reits',[]),trusts=R.get('trusts',[]),history=hist,sections=sec,developers=D['developers'],watch=Q.get('watch',[])),open(S+'atlas/data/listed.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(miss,open(S+'atlas/missed_listed.json','w'),ensure_ascii=False,indent=1)
print(len(facts),'REITs',len(R.get('small_reits',[])),'small',len(R.get('trusts',[])),'trusts',len(D['developers']),'developers | corrections in',hit,'by hand',len(miss),'| unmatched facts',[x['name'] for x in facts if x['yield_now'] is None])
