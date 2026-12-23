import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np
from scipy.stats import rankdata, spearmanr
w=pd.read_pickle('nhb_linked.pkl'); w.index=pd.PeriodIndex([q[:4]+'Q'+str(int(q[5:])//3) for q in w.index],freq='Q')
w=w.reindex(pd.period_range(w.index[0],w.index[-1],freq='Q'))
d=pd.read_pickle('cities_merged.pkl')
R='/tmp/claude-0/s/368265425706/scratchpad/india/raw/'
h=pd.read_csv(R+'nhb_city_index_history.csv'); pid=h.dropna(subset=['place_id']).drop_duplicates('nhb_city').set_index('nhb_city').place_id.astype(int)
f=d.set_index('id').loc[pid.values]; f.index=pid.index
X={'graduates 2011':'grad_pct_25plus_best_2011','graduates 2001':'grad_pct_25plus_best_2001','white-collar jobs 2013':'ec13_whitecollar_business_pct','manufacturing jobs 2013':'ec13_manufacturing_pct','population growth 2001-11':'cagr_dist_2001_2011','night lights 1992-2013':'district_dmsp_growth_1992_2013_pct_pa','unbuildable land 50km':'undevelopable_share_50km_pct','city size 2011':'pop_dist_2011'}
NCR=['Delhi','Gurugram','Noida','Greater Noida','Ghaziabad','Faridabad','Bhiwadi']
def rho(a,b):
    m=np.isfinite(a)&np.isfinite(b); return spearmanr(a[m],b[m])[0] if m.sum()>9 else np.nan
def gap(a,b):
    m=np.isfinite(a)&np.isfinite(b); a,b=a[m],b[m]; k=max(3,round(len(a)/5)); o=np.argsort(a); return b[o[-k:]].mean()-b[o[:k]].mean()
W=w[f.index]
out=[]
for H in (1,3,5,8,10,12):
    g=((W.shift(-4*H)/W)**(1/H)-1)*100; g=g.dropna(how='all')
    for xn,xc in X.items():
        x=f[xc].to_numpy(float)
        r=[(t,rho(x,g.loc[t].to_numpy(float)),gap(x,g.loc[t].to_numpy(float))) for t in g.index if g.loc[t].notna().sum()>30]
        keep=[c for c in g.columns if c not in NCR]; r2=[rho(f.loc[keep,xc].to_numpy(float),g.loc[t,keep].to_numpy(float)) for t in g.index if g.loc[t].notna().sum()>30]
        a=np.array([z[1] for z in r]); b=np.array([z[2] for z in r])
        out.append([H,xn,len(r),str(r[0][0]),str(r[-1][0]),np.nanmean(a),np.nanmin(a),np.nanmax(a),(a>0).mean()*100,np.nanmean(b),np.nanmean(r2)])
o=pd.DataFrame(out,columns=['years','fact','starts','first','last','rho_mean','rho_min','rho_max','pct_starts_positive','gap_pp','rho_without_NCR']); o.round(2).to_csv('india_rolling.csv',index=False)
pd.set_option('display.width',200); print(o.round(2).to_string(index=False))
# by start year for graduates
for H in (1,3,5,8): 
    g=((W.shift(-4*H)/W)**(1/H)-1)*100; x=f['grad_pct_25plus_best_2011'].to_numpy(float)
    print(H,'y graduates rho by start:',{str(t):round(rho(x,g.loc[t].to_numpy(float)),2) for t in g.index if g.loc[t].notna().sum()>30 and t.quarter in(2,)})
f.to_pickle('nhb_facts.pkl')
