"""Does each cycle stage pay in India? Stage by the matched real index, then growth against the average city, skipping the four quarters after the decision."""
import numpy as np, pandas as pd, sys
sys.path.insert(0,'/tmp/claude-0/s/368265425706/scratchpad/model')
from realcity import load, stage
N,R=load(); rows=[]
for hist in (12,20):
    for t in range(hist,len(R)):
        for k in R:
            r=R[k]; a=r.iloc[t]-r.iloc[t-hist]; b=r.iloc[t]-r.iloc[t-4]; pk=r.iloc[t]-r.iloc[:t+1].max()
            if not (np.isfinite(a) and np.isfinite(b)): continue
            s=stage(np.expm1(a)*(20/hist)**.5,np.expm1(b),np.expm1(pk)); d=dict(hist=hist//4,t=t,k=k,s=s)
            for h in (1,3,5,7):
                e=t+4+4*h
                if e<len(R): d[h]=(r.iloc[e]-r.iloc[t+4])/h*100
            rows.append(d)
D=pd.DataFrame(rows)
for h in (1,3,5,7): D[h]=D[h]-D.groupby(['hist','t'])[h].transform('mean')
for H,g in D.groupby('hist'):
    x=g.groupby('s')[[1,3,5,7]].agg(['mean','count']); print('history used to judge the stage:',H,'years'); print(x.round(2).to_string())
    # one vote per date, so many cities on one date count once
    y=g.pivot_table(index='t',columns='s',values=[1,3,5],aggfunc='mean'); print('   share of dates above average:',{(h,s):f"{(y[h][s].dropna()>0).sum()}/{y[h][s].notna().sum()}" for h in (3,5) if h in y for s in y[h] if y[h][s].notna().sum()})
import json
g=D[D['hist']==5]; L=[]
for s in ('turning up','deep fall','steady rise','flat or falling','rise stalling','first fall after rise','boom'):
    q=g[g.s==s]; rec=dict(s=s)
    for h in (1,3,5):
        v=q[h].dropna(); byd=q.dropna(subset=[h]).groupby('t')[h].mean(); rec[f'e{h}']=round(float(v.mean()),1) if len(v) else None; rec[f'd{h}']=[int((byd>0).sum()),int(len(byd))]; rec[f'n{h}']=int(q.dropna(subset=[h]).k.nunique())
    L.append(rec); print(rec)
json.dump(L,open('/tmp/claude-0/s/368265425706/scratchpad/atlas/data/stage-india.json','w'))
