import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.stats import spearmanr
W=pd.read_pickle('/tmp/claude-0/s/368265425706/scratchpad/proxylab/nhb_q.pkl'); L=np.log(W)
print('India, 50 cities: past growth against later growth, skipping the first year (clean)')
for k in (3,5):
    for H in (3,5,7):
        P=(L-L.shift(4*k))/k; F=(L.shift(-(4+4*H))-L.shift(-4))/H; r=[];g=[]
        for t in L.index:
            m=P.loc[t].notna()&F.loc[t].notna()
            if m.sum()>30: a,b=P.loc[t][m],F.loc[t][m]*100; r.append(spearmanr(a,b)[0]); o=a.sort_values().index; n=10; g.append(b[o[-n:]].mean()-b[o[:n]].mean())
        if r: print(f'past {k}y -> years 2 to {H+1}: starts {len(r)} rho {np.mean(r):+.2f} ({min(r):+.2f} to {max(r):+.2f}) top-minus-bottom fifth {np.mean(g):+.2f} pp a year')
f=pd.read_pickle('/tmp/claude-0/s/368265425706/scratchpad/model/nhb_facts.pkl'); x=pd.to_numeric(f['nhb_growth_2007_2015_pct'],errors='coerce')
for a,b in (('2015Q1','2025Q1'),('2015Q1','2026Q1'),('2016Q1','2026Q1')):
    y=(L.loc[pd.Period(b,'Q')]-L.loc[pd.Period(a,'Q')]).reindex(f.index); y=y/((pd.Period(b,'Q')-pd.Period(a,'Q')).n/4)*100; m=x.notna()&y.notna(); o=x[m].sort_values().index; n=5; print(f'2007-15 growth -> {a} to {b}: n={m.sum()} rho {spearmanr(x[m],y[m])[0]:+.2f} top5-bottom5 {y[o[-n:]].mean()-y[o[:n]].mean():+.2f} pp a year')
