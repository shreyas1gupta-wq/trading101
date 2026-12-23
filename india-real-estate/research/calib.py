import pandas as pd, numpy as np
W=pd.read_pickle('../proxylab/nhb_q.pkl'); L=np.log(W)
print('Spread of yearly growth across cities (NHB, 50 cities), by length of window')
for H in (1,2,3,5,8,10,12):
    g=(L.shift(-4*H)-L)/H*100; g=g[g.notna().sum(axis=1)>35]; e=g.sub(g.mean(axis=1),axis=0)
    a=e.to_numpy()[np.isfinite(e.to_numpy())]
    print(f'{H:>2}y starts {len(g):>2} | mean of cities {g.mean(axis=1).mean():.2f} (range over starts {g.mean(axis=1).min():.1f} to {g.mean(axis=1).max():.1f}) | sd between cities {np.sqrt((e**2).mean(axis=1)).mean():.2f} | middle 80% of misses {np.percentile(a,10):.1f} to {np.percentile(a,90):.1f} | mean abs {np.abs(a).mean():.2f}')
# de-averaged persistence: is city deviation a random walk or does it revert?
e1=(L.shift(-4)-L)*100; e1=e1.sub(e1.mean(axis=1),axis=0)
for k in range(1,9):
    x=e1; y=e1.shift(-4*k); m=x.notna()&y.notna(); xx=x.to_numpy()[m.to_numpy()]; yy=y.to_numpy()[m.to_numpy()]
    print(f'yearly excess growth, year t vs t+{k}: corr {np.corrcoef(xx,yy)[0,1]:.2f} n={len(xx)}',end=' | ')
print(); vr=[]
for H in (1,2,3,5,8,10,12):
    g=(L.shift(-4*H)-L); g=g[g.notna().sum(axis=1)>35]; e=g.sub(g.mean(axis=1),axis=0); vr.append((H,round(float((e**2).mean().mean()/H*1e4),1)))
print('variance of cumulative excess / years (flat = random walk, falling = reversion):',vr)
