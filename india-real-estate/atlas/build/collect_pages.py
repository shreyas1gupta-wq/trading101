"""Gather written pages from disk and workflow journals, check them, apply corrections, write the page files."""
import json, glob, os, re
S='/tmp/claude-0/s/368265425706/scratchpad/'; W='/root/.claude/projects/-home-user-trading101/61c780d6-5559-562f-b43e-07bbfe66a623/subagents/workflows/'
def journal(w):
    lab={};o=[]
    try:
        for l in open(W+w+'/journal.jsonl'):
            d=json.loads(l)
            if d['type']=='started': lab[d['key']]=d.get('label') or ''
            elif d['type']=='result':
                x=d.get('result') or d.get('value')
                try: x=json.loads(x) if isinstance(x,str) else x
                except Exception: continue
                if x: o.append((lab.get(d['key'],''),x))
    except FileNotFoundError: pass
    return o
V={'strong','above average','average','below average','weak','too thin to call'}
need=['id','name','one_line','jobs','where_to_look','where_to_be_careful','works','prices_now','rent_now','land_and_rules','bull_case_30y','bear_case_30y','risks','watch','suits','view_5y','view_30y','confidence','sources']
P={};bad=[]
for f in glob.glob(S+'cities/[0-9]*.json'):
    try: p=json.load(open(f))
    except Exception as e: bad.append((os.path.basename(f),str(e)[:60])); continue
    if isinstance(p,dict) and 'places' in p: p=p['places'][0]
    P[int(p['id'])]=p
for w in ('wf_3f5dea1a-626','wf_6af9f91c-c00'):
    for l,x in journal(w):
        if isinstance(x,dict) and 'places' in x:
            for p in x['places']: P[int(p['id'])]=p     # the returned answer is the final version
fix=0;missed=[]
for w in ('wf_3f5dea1a-626','wf_6af9f91c-c00'):
    for l,x in journal(w):
        for c in (x.get('corrections') or []) if isinstance(x,dict) else []:
            p=P.get(int(c.get('id',0)))
            if not p or 'wrong' not in c: continue
            t=json.dumps(p,ensure_ascii=False); a=json.dumps(c['wrong'],ensure_ascii=False)[1:-1]; b=json.dumps(c['right'],ensure_ascii=False)[1:-1]
            if a and t.count(a)>=1: P[int(c['id'])]=json.loads(t.replace(a,b)); fix+=1
            else: missed.append((c['id'],c.get('field'),c['wrong'][:70]))
        for c in (x.get('changed_calls') or []) if isinstance(x,dict) else []:
            p=P.get(int(c.get('id',0))) if 'id' in c else None
            if p and c['to'] in V: p['view_5y' if '5' in str(c['horizon']) and '30' not in str(c['horizon']) else 'view_30y']=c['to']; fix+=1
import sys; sys.path.insert(0,S+'atlas'); import hand_fixes
hn,hb=hand_fixes.apply(P); print('by hand',hn,'did not match',hb)
for i,p in P.items():
    m=[k for k in need if not p.get(k) and k not in('where_to_be_careful',)]
    if m: bad.append((i,p.get('name'),m))
    for k in ('view_5y','view_30y'):
        if p.get(k) not in V: bad.append((i,k,p.get(k)))
    for k in ('jobs','prices_now','rent_now','land_and_rules','risks','watch','gaps'):
        if isinstance(p.get(k),str): p[k]=[p[k]]
        p[k]=[x for x in (p.get(k) or []) if x]
    p['sources']=[s for s in p.get('sources',[]) if re.match(r'https?://',s.get('url',''))]
from labels_fix import LABEL
for i,(v,note) in LABEL.items():
    if v: P[i][v[0]]=v[1]
    P[i]['note']=note
w=[k for k,x in enumerate(P[10]['watch']) if 'above 8 turns the 5-year view below average' in x]; assert len(w)==1; P[10]['watch'][w[0]]='Knight Frank quarters-to-sell (5.5 in Q3 2026): above 8 would confirm the weak 5-year view; below 4 would argue against it.'
keep=need+['gaps','note']; json.dump([{k:P[i].get(k) for k in keep} for i in sorted(P)],open(S+'atlas/data/city-pages.json','w'),ensure_ascii=False,separators=(',',':'))
T={}
for s in json.load(open(S+'out/state_pages_partial.json')): T[s['state']]=s
for f in glob.glob(S+'states/*.json'):
    try: x=json.load(open(f)); x=x['states'][0] if 'states' in x else x; T.setdefault(x['state'],x)
    except Exception as e: bad.append((os.path.basename(f),str(e)[:60]))
sfix=0
for l,x in journal('wf_e40a332f-ace'):
    for s in (x.get('states') or []) if isinstance(x,dict) else []: T[s['state']]=s
for l,x in journal('wf_e40a332f-ace'):
    for c in (x.get('corrections') or []) if isinstance(x,dict) else []:
        s=T.get(c.get('state')); 
        if s:
            t=json.dumps(s,ensure_ascii=False); a=json.dumps(c['wrong'],ensure_ascii=False)[1:-1]
            if a in t: T[c['state']]=json.loads(t.replace(a,json.dumps(c['right'],ensure_ascii=False)[1:-1])); sfix+=1
            else: missed.append((c['state'],'',c['wrong'][:70]))
    for c in (x.get('changed_calls') or []) if isinstance(x,dict) else []:
        s=T.get(c.get('state'))
        if s and c['to'] in V: s['view_5y' if '30' not in str(c['horizon']) else 'view_30y']=c['to']; sfix+=1
for l,x in journal('wf_e40a332f-ace'):
    for key,r,wy in (('ranking_5y','r5','w5'),('ranking_30y','r30','w30')):
        for q in (x.get(key) or []) if isinstance(x,dict) else []:
            m=re.match(r'(\d+)\. ([^:]+): (above average|below average|average)[^.]*\. (.*)',q); assert m and m[2] in T,q[:60]
            T[m[2]][r]=int(m[1]); T[m[2]][wy]=m[4]; assert T[m[2]]['view_5y' if r=='r5' else 'view_30y']==m[3],(m[2],r,m[3])
def reword(st,a,b):
    t=json.dumps(T[st],ensure_ascii=False); assert t.count(a)==1,(st,a,t.count(a)); T[st]=json.loads(t.replace(a,b))
reword('Uttar Pradesh','state growth has not persisted in India (rank correlation 0.09 between 1993-2008 and 2009-2024, project test)','state growth has carried over only weakly in India, and has not lined up with home prices')
reword('Uttarakhand','because state growth has not persisted in India','because state growth has carried over only weakly in India, and has not lined up with home prices')
reword('Dadra and Nagar Haveli and Daman and Diu','and only 11% are graduates, the lowest','and only 11% of town workers are graduates, the lowest')
reword('Assam','the lowest of 36 (India 14.1%)','the lowest of 36 on that count (India 14.1%)')
for s0 in T.values():
    for q in s0['sources']:
        if 'mhrera.com' in q['url']: q['title']='RERA counts by state (a third-party table, not an official site)'
hn,hb=hand_fixes.states(T); print('states by hand',hn,'did not match',hb)
json.dump([T[k] for k in sorted(T)],open(S+'atlas/data/state-pages.json','w'),ensure_ascii=False,separators=(',',':'))
print('city pages',len(P),'fixes',fix,'| state pages',len(T),'fixes',sfix,'| problems',bad[:12],'| corrections not matched',len(missed)); json.dump(missed,open(S+'atlas/missed.json','w'),ensure_ascii=False,indent=1)
print('KB',os.path.getsize(S+'atlas/data/city-pages.json')//1024,os.path.getsize(S+'atlas/data/state-pages.json')//1024)
