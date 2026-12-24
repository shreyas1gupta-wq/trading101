"""Best 25: the chair's list, the red team's changes, and live numbers from the 10-year engine."""
import json, sys
S='/tmp/claude-0/s/368265425706/scratchpad/'; sys.path.insert(0,S)
from res import results
RUN=open(S+'committee/run.txt').read().strip(); r=results(RUN); ch=r.get('chair'); red=r.get('red team') or {}
T={c['id']:c for c in json.load(open(S+'atlas/data/ten.json'))['cities']}; A={c['id']:c for c in json.load(open(S+'atlas/data/atlas.json'))['cities']}
text=json.dumps(ch,ensure_ascii=False); hit=0; miss=[]
for c in red.get('corrections') or []:
    a,b=json.dumps(c['wrong'],ensure_ascii=False)[1:-1],json.dumps(c['right'],ensure_ascii=False)[1:-1]
    if len(a)>3 and a in text: text=text.replace(a,b); hit+=1
    else: miss.append(c)
B=json.loads(text); top=B['top']
try: SW=json.load(open(S+'committee/swaps_applied.json'))      # the swaps I accept after reading the red team, with a written reason for each
except FileNotFoundError: SW=[]
for s in SW:
    k=[i for i,x in enumerate(top) if x['id']==s['out']]
    if k: top[k[0]:k[0]+1]=[]; top.append(s['row'])
sure=set(red.get('survive_all') or []); out=[]
for x in top:
    t=T[x['id']]; out.append(dict(id=x['id'],tag=x['tag'],why=x['why'],risk=x['risk'],judges=x.get('judges',''),score=x.get('score'),sure=x['id'] in sure,**{k:t[k] for k in('bear','base','bull','seven','infl','loss','y')},loan={k:t['loan'][k] for k in('bear','base','bull','seven','infl','loss')}))
json.dump(dict(title=B['title'],lede=B['lede'],how=B['how'],top=out,steady=B['steady'],near=B['near'],avoid=B['avoid'],disagree=B['disagree'],wrong=B['wrong'],stress=red.get('stress',[]),verdict=red.get('verdict',''),deep=B.get('top10_for_deep_dive',[])),open(S+'atlas/data/best.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(miss,open(S+'atlas/missed_best.json','w'),ensure_ascii=False,indent=1); print(len(out),'places | corrections',hit,'by hand',len(miss),'| survive every test',len(sure),'| swaps suggested',[(q['out'],q['in']) for q in red.get('swaps',[])],'applied',len(SW)); print([A[x['id']]['name'] for x in out])
