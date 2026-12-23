import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.stats import rankdata, spearmanr
f=pd.read_pickle('nhb_facts.pkl'); w=pd.read_pickle('../proxylab/nhb_q.pkl')[f.index]; rng=np.random.default_rng(3)
la,lo=np.radians(f.lat.to_numpy(float)),np.radians(f.lon.to_numpy(float)); D=6371*2*np.arcsin(np.sqrt(np.sin((la[:,None]-la)/2)**2+np.cos(la[:,None])*np.cos(la)*np.sin((lo[:,None]-lo)/2)**2))
P=lambda q:pd.Period(q,'Q')
for a,b in (('2013Q3','2026Q1'),('2013Q3','2024Q1'),('2018Q1','2026Q1'),('2013Q3','2020Q2')):
    y=np.log(w.loc[P(b)]/w.loc[P(a)]).to_numpy(float); x=f['grad_pct_25plus_best_2011'].to_numpy(float); r=spearmanr(x,y)[0]; o=[]
    for L in (1,150,400,800):
        Z=(np.linalg.cholesky(np.exp(-D/L)+1e-6*np.eye(len(y)))@rng.standard_normal((len(y),20000))).T; B=rankdata(Z,axis=1); B-=B.mean(1,keepdims=True); c=rankdata(y); c=c-c.mean(); q=(B@c)/np.sqrt((c**2).sum()*(B**2).sum(1)); o.append(round(float((abs(q)>=abs(r)).mean())*100,1))
    print(a,b,'n',len(y),'rho',round(r,2),'share of random maps as good, %: none/150/400/800 km',o)
