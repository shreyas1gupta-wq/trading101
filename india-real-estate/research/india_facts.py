"""Indian facts for the pattern library, all from the National Housing Bank's published reports (to March 2026) and MoSPI prices."""
import numpy as np, pandas as pd
from scipy.stats import spearmanr
S='/tmp/claude-0/s/368265425706/scratchpad/'
import sys; sys.path.insert(0,S+'model')
from realcity import load
N,R=load(); e=R.index[-1]
print('last quarter',e,'cities',R.shape[1])
g=lambda M,n:(np.exp((M.iloc[-1]-M.iloc[-1-4*n])/n)-1)*100
for n in(5,10): x=g(N,n).dropna(); print(f'{n}y money growth a year: median {x.median():.1f}, beat 5.4: {(x>5.4).sum()} of {len(x)}, beat 6.9: {(x>6.9).sum()}, beat 6.8: {(x>6.8).sum()}')
five=[]; i=len(N)-1
while i-20>=0: five+=list(((np.exp((N.iloc[i]-N.iloc[i-20])/5)-1)*100).dropna()); i-=20
five=np.array(five); print('5y non-overlapping cases',len(five),'beat 6.8:',(five>6.8).sum(),'median',np.median(five).round(1))
y=((R.iloc[-1]-R.iloc[0])/12.75); print('since June 2013 real a year, average of cities',round(100*np.expm1(y.dropna()).mean(),2),'cities below',int((y<0).sum()),'of',y.notna().sum())
nat=np.exp(N.mean(axis=1)); print('average of cities, money, last year %.1f, real %.1f'%(100*np.expm1(N.mean(axis=1).iloc[-1]-N.mean(axis=1).iloc[-5]),100*np.expm1(R.mean(axis=1).iloc[-1]-R.mean(axis=1).iloc[-5])))
wn=100*np.expm1((N-N.cummax()).min()); wr=100*np.expm1((R-R.cummax()).min()); print('worst falls: real>=10%',(wr<=-10).sum(),'money>=10%',(wn<=-10).sum(),'money>=20%',(wn<=-20).sum(),'median real %.0f money %.0f'%(wr.median(),wn.median()))
d=pd.read_csv(S+'patterns/cycles/out/india_cities_now_matched.csv').set_index('city'); print(d.phase.value_counts().to_dict()); 
for p in d.phase.unique(): print(p,[f"{k} {100*v:.0f}" for k,v in d[d.phase==p].real_5y.sort_values(ascending=False).items()])
print('above old high >30%',[(k,round(100*v)) for k,v in d.above_old_high[d.above_old_high>.3].items()],'boom others',[(k,round(100*v)) for k,v in d[d.phase=='boom'].above_old_high.items()])
g4=100*np.expm1(R.iloc[-1]-R.iloc[-17]); print('up 20%+ real in 4 years',g4[g4>=20].round(0).sort_values(ascending=False).to_dict())
F=[]; 
for i in range(20,len(R)-12):
    for k in R:
        a=R[k]; 
        if np.isnan(a.iloc[i-20]) or np.isnan(a.iloc[i+12]): continue
        F.append((R.index[i],k,np.expm1(a.iloc[i]-a.iloc[i-20]),np.expm1(a.iloc[i]-a.iloc[i-4]),100*np.expm1(a.iloc[i+12]-a.iloc[i])))
F=pd.DataFrame(F,columns=['q','c','g5','g1','f3']); F1=F[F.q.apply(lambda q:q.quarter==1)]; t=F1[(F1.g5<=.05)&(F1.g1>=.03)]; print('turning up: cases',len(t),'median 3y %.1f lower %.0f%% | all: cases'%(t.f3.median(),100*(t.f3<0).mean()),len(F1),'median %.1f lower %.0f%%'%(F1.f3.median(),100*(F1.f3<0).mean()))
for a in(4,12,20):
    out=[]; i=len(R)-1-a
    while i-a>=0: p=R.iloc[i]-R.iloc[i-a]; f=R.iloc[i+a]-R.iloc[i]; m=p.notna()&f.notna(); out.append((str(R.index[i]),round(spearmanr(p[m],f[m])[0],2))); i-=a
    print('rank repeat',a//4,'y',out)
gap=100*np.expm1(R.iloc[-1]-R.max()); print('10% or more below own real high',(gap<=-10).sum(),'below at all',(gap<-.5).sum())
