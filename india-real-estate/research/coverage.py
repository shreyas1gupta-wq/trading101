"""How often did the ranges we show hold on Indian cities? And does a lean from past prices, stock and cars beat one shared middle?"""
import numpy as np, pandas as pd, sys
sys.path.insert(0,'/tmp/claude-0/s/368265425706/scratchpad/model')
from realcity import load
N,R=load(); R=R.loc[:,R.notna().sum()>=20]
RG={1:(-8,12),3:(-6,10),5:(-5,8),10:(-2.1,5.9)}
rows=[]
for h,(lo,hi) in RG.items():
    f=(R.shift(-4*h)-R)/h*100; x=np.expm1(f/100)*100; v=x.stack().dropna()
    if not len(v): continue
    q=v.quantile([.1,.25,.5,.75,.9]).round(1).tolist(); inside=((v>=lo)&(v<=hi)).mean()*100
    st=x.index[x.notna().any(axis=1)]; by=[(str(t),round(((x.loc[t].dropna()>=lo)&(x.loc[t].dropna()<=hi)).mean()*100),round(x.loc[t].median(),1)) for t in st[::max(1,len(st)//6)]]
    rows.append((h,len(v),x.notna().any(axis=0).sum(),q,round(inside),round((v<lo).mean()*100),round((v>hi).mean()*100))); print(rows[-1]); print('   by start date (date, % inside, median):',by)
    m=x.median(axis=1); print('   spread of cities within one date, 10-90:',np.round((x.sub(m,axis=0)).stack().quantile([.1,.9]).tolist(),1))
