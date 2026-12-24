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
B=json.loads(box)
for x in B['Q']['reits']:                              # two number changes the checker gave in words
    if x['name'].startswith('Bagmane'): x.update(after_tax_yield_pct=5.4,growth_needed_for_7_after_tax_pct=1.8,base=7.0,chance_7=49)
# the sentences that quote our own flat figures follow the current 10-year engine
import statistics as st
TN={c['id']:c for c in json.load(open(S+'atlas/data/ten.json'))['cities']}; md=lambda k:st.median(c[k] for c in TN.values()); bs=[c['base'] for c in TN.values()]
def live(t):
    for a,b in ((r'against about [\d.]+% for the typical flat in our tables',f"against about {md('base'):.1f}% for the typical flat in our tables"),(r'The typical flat in our tables has a middle case of [\d.]+%, a bad case of about [\d.]+% and a good case of [\d.]+%\. The range of middle cases across 100 places is [\d.]+% to [\d.]+%',f"The typical flat in our tables has a middle case of {md('base'):.1f}%, a bad case of about {md('bear'):.1f}% and a good case of {md('bull'):.1f}%. The range of middle cases across 100 places is {min(bs):.1f}% to {max(bs):.1f}%"),(r'It is about \d+% for the typical flat, \d+% in Bengaluru and \d+% in Gurugram',f"It is about {md('seven'):.0f}% for the typical flat, {TN[10]['seven']:.0f}% in Bengaluru and {TN[2]['seven']:.0f}% in Gurugram")):
        t=re.sub(a,b,t)
    return t
B=json.loads(live(json.dumps(B,ensure_ascii=False))); R,D,Q=B['R'],B['D'],B['Q']; key=lambda n:re.sub(r'[^a-z]','',n.lower().replace('reit','').replace('trust','').replace('realty',''))[:8]
Y={key(x['name']):x for x in Q['reits']}
facts=[dict(x,yield_now=(Y.get(key(x['name'])) or {}).get('yield_now_pct'),after_tax=(Y.get(key(x['name'])) or {}).get('after_tax_yield_pct'),need=(Y.get(key(x['name'])) or {}).get('growth_needed_for_7_after_tax_pct')) for x in R['reits']]
lst=lambda v:v if isinstance(v,list) else [z for z in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9₹])',v or '') if z]
sec=[dict(h=h,p=lst(Q.get(k)),warn=w) for h,k,w in (('What today\'s prices assume','what_prices_assume',0),('A REIT or a flat?','reit_against_flat',0),('What the developers\' numbers say','developers_reading',0),('What this tells a home buyer','signals_for_city_buyers',0),('Where this could be wrong','weak_points',1)) if Q.get(k)]
hist={}
for h in R.get('history',[]): hist.setdefault(h['name'],[]).append([h['year'],h['occupancy_pct'],h['payout_per_unit']])
HEAD=['Rents grow a year','Space let','New space that gets built','Cost of debt','Yield when you sell']
def split(x):
    """The three cases come as one long sentence; turn them into a small table."""
    t=x['one_line']; i=t.find('Bear:'); 
    if i<0: return t,None
    c=[re.findall(r'\d+(?:\.\d+)?%',seg) for seg in re.split(r'Bear:|Base:|Bull:',t[i:])[1:]]; n=len(c[0]); tail=re.split(r'(?<=%)\.\s',t[i:])[-1] if not re.search(r'%\.?$',t.strip()) else ''
    if len(c)!=3 or not all(len(q)==n for q in c) or n not in(4,5): return t,None
    h=HEAD if n==5 else [q for q in HEAD if not q.startswith('New space')]; return (t[:i].strip()+(' '+tail if tail else '')).strip(),[[h[j],c[0][j],c[1][j],c[2][j]] for j in range(n)]
RE=[]
for x in Q['reits']: o,g=split(x); RE.append({**{k:x[k] for k in('name','bear','base','bull','chance_7','chance_loss','main_risk')},'one_line':o,'as':g})
def day(t): return '18 December 2026 close, from a secondary site' if 'sectoralpha' in t else '23 December 2026, delayed quote' if '23 Dec' in t else t
for f in facts: f['price_date']=day(f['price_date'])
OUT=dict(title=Q['title'],lede=Q['lede'],reits=RE,facts=facts,small=R.get('small_reits',[]),trusts=R.get('trusts',[]),history=hist,sections=sec,developers=D['developers'],watch=Q.get('watch',[]))
import sys as _s; _s.path.insert(0,S+'atlas'); import listed_fix; OUT,odd=listed_fix.apply(OUT); print('REIT text that did not match',odd)
json.dump(OUT,open(S+'atlas/data/listed.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(miss,open(S+'atlas/missed_listed.json','w'),ensure_ascii=False,indent=1)
print('cases split',sum(x['as'] is not None for x in RE)); print(len(facts),'REITs',len(R.get('small_reits',[])),'small',len(R.get('trusts',[])),'trusts',len(D['developers']),'developers | corrections in',hit,'by hand',len(miss),'| unmatched facts',[x['name'] for x in facts if x['yield_now'] is None])
