"""One fair test for every candidate proxy of Indian city house prices.
Usage: python rig.py my_panel.csv --name "UPI payments" [--kind level|growth|static] [--lag 1] [--by city|state]
my_panel.csv columns: key,period,value   key = NHB city name (see nhb_cities.csv) or state name with --by state; period = YYYY (year ends Dec), FYYYYY (year ends March, e.g. FY2024) or YYYYQn
kind=level: value is a level, the rig turns it into yearly growth over the past 1 and 3 years. kind=growth: used as is. kind=static: one value per key, period = when it was known.
lag = quarters between the end of the period and the day the figure was public. It is added so nothing is used before it was known.
Target = city growth minus the average of all cities (nominal, NHB linked assessment index, 50 cities, 2013Q2-2026Q1). The index is a four-quarter average, so the honest target skips the first 4 quarters after the forecast date ("clean"); the raw one is shown too.
Output: rank correlation by horizon, the same after removing the city's own past 3-year growth, placebo p-value (smooth random maps and whole-history swaps between cities), and out-of-sample gain over "every city the same" and over "momentum only".
"""
import argparse,warnings,json; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from scipy.stats import rankdata
B='/tmp/claude-0/s/368265425706/scratchpad/proxylab/'
def q(p):
    p=str(p)
    if p.startswith('FY'): return pd.Period(f'{int(p[2:])}Q1',freq='Q')
    if 'Q' in p: return pd.Period(p,freq='Q')
    return pd.Period(f'{int(float(p))}Q4',freq='Q')
def corr(a,b):
    m=np.isfinite(a)&np.isfinite(b)
    if m.sum()<12: return np.nan
    x=rankdata(a[m]);y=rankdata(b[m]); 
    if x.std()==0 or y.std()==0: return np.nan
    return np.corrcoef(x,y)[0,1]
def resid(y,x):
    m=np.isfinite(y)&np.isfinite(x); o=np.full_like(y,np.nan)
    if m.sum()>8: c=np.polyfit(x[m],y[m],1); o[m]=y[m]-np.polyval(c,x[m])
    return o
def load():
    W=pd.read_pickle(B+'nhb_q.pkl'); I=pd.read_csv(B+'nhb_cities.csv').set_index('nhb_city'); return W,I
def run(panel,name,kind='level',lag=1,by='city',seed=3,nplac=400):
    W,I=load(); L=np.log(W); cities=list(W.columns); T=W.index
    p=panel.copy(); p['q']=[q(z) for z in p.period]; p['value']=pd.to_numeric(p.value,errors='coerce'); p=p.dropna(subset=['value'])
    if by=='state': 
        m=I.reset_index()[['nhb_city','state']]; p=m.merge(p,left_on='state',right_on='key').drop(columns='key').rename(columns={'nhb_city':'key'})
    p=p[p.key.isin(cities)]; V=p.pivot_table(index='q',columns='key',values='value',aggfunc='last').reindex(columns=cities)
    full=pd.period_range(min(V.index.min(),T[0])-24,T[-1],freq='Q')
    def known(M): # value known at each quarter = last published
        M=M.copy(); M.index=M.index+lag; return M.reindex(full.union(M.index)).ffill(limit=6 if kind!='static' else None).reindex(T)
    sig={}
    if kind=='level':
        lv=np.log(V.where(V>0)); per=lv.reindex(pd.period_range(V.index.min(),V.index.max(),freq='Q'))
        for k in (1,3): g=(per-per.shift(4*k)).dropna(how='all')/k*100; sig[f'past {k}y growth']=known(g) if len(g) else None
    else: sig['value']=known(V)
    sig={k:v for k,v in sig.items() if v is not None and v.notna().sum().sum()>0}
    LP=np.log(pd.read_pickle(B+'nhb_q_past.pkl')[cities])  # gaps filled only with older values, so momentum never sees the future
    mom=((LP-LP.shift(12))/3*100); mom=mom.where(mom.notna(),(LP-LP.shift(4))*100)
    rng=np.random.default_rng(seed); la,lo=np.radians(I.loc[cities,'lat'].to_numpy(float)),np.radians(I.loc[cities,'lon'].to_numpy(float))
    D=6371*2*np.arcsin(np.sqrt(np.clip(np.sin((la[:,None]-la)/2)**2+np.cos(la[:,None])*np.cos(la)*np.sin((lo[:,None]-lo)/2)**2,0,1))); C=np.linalg.cholesky(np.exp(-D/300)+1e-5*np.eye(len(cities)))
    out=[]
    for sn,S in sig.items():
        for H in (1,2,3,5):
            for tgt,skip in (('raw',0),('clean',4)):
                F=(L.shift(-(skip+4*H))-L.shift(-skip))/H*100; F=F.sub(F.mean(axis=1),axis=0)
                days=[t for t in T if F.loc[t].notna().sum()>=20 and (S.loc[t].notna()&F.loc[t].notna()).sum()>=12]
                if len(days)<3: continue
                X=S.loc[days].to_numpy(float); Y=F.loc[days].to_numpy(float); M=mom.loc[days].to_numpy(float)
                r=np.array([corr(x,y) for x,y in zip(X,Y)]); rp=np.array([corr(x,resid(y,m)) for x,y,m in zip(X,Y,M)]); obs=np.nanmean(r)
                # placebo A: give each city another city's whole proxy history; B: smooth random map held fixed over time
                pa=[];pb=[]
                for _ in range(nplac//2):
                    j=rng.permutation(len(cities)); pa.append(np.nanmean([corr(x[j],y) for x,y in zip(X[::4],Y[::4])]))
                    z=C@rng.standard_normal(len(cities)); pb.append(np.nanmean([corr(np.where(np.isfinite(x),z,np.nan),y) for x,y in zip(X[::4],Y[::4])]))
                ob4=np.nanmean([corr(x,y) for x,y in zip(X[::4],Y[::4])])
                # out of sample: slopes learned only from windows already finished
                e0=[];e1=[];e2=[]
                for i,t in enumerate(days):
                    past=[k for k,u in enumerate(days) if u+(skip+4*H)<=t]
                    if len(past)<4: continue
                    def z(a): s=np.nanstd(a,axis=1,keepdims=True); return (a-np.nanmean(a,axis=1,keepdims=True))/np.where(s>0,s,np.nan)
                    zx,zm=z(X),z(M); yy=Y[past].ravel(); a=zx[past].ravel(); b=zm[past].ravel(); ok=np.isfinite(yy)&np.isfinite(a)&np.isfinite(b)
                    if ok.sum()<60: continue
                    lam=0.5*ok.sum(); A2=np.c_[a[ok],b[ok]]; w2=np.linalg.solve(A2.T@A2+lam*np.eye(2),A2.T@yy[ok]); w1=(b[ok]@yy[ok])/((b[ok]**2).sum()+lam)
                    o=np.isfinite(Y[i])&np.isfinite(zx[i])&np.isfinite(zm[i]); e0.append(np.abs(Y[i][o]).mean()); e1.append(np.abs(Y[i][o]-w1*zm[i][o]).mean()); e2.append(np.abs(Y[i][o]-np.c_[zx[i][o],zm[i][o]]@w2).mean())
                out.append(dict(proxy=name,signal=sn,horizon=H,target=tgt,starts=len(days),first=str(days[0]),last=str(days[-1]),cities=int(np.median((np.isfinite(X)&np.isfinite(Y)).sum(1))),rho=obs,rho_min=np.nanmin(r),rho_max=np.nanmax(r),share_pos=np.nanmean(r>0),rho_beyond_momentum=np.nanmean(rp),p_swap=(np.abs(pa)>=abs(ob4)).mean(),p_smooth=(np.abs(pb)>=abs(ob4)).mean(),oos_n=len(e0),mae_same=np.mean(e0) if e0 else np.nan,gain_momentum_pct=(1-np.mean(e1)/np.mean(e0))*100 if e0 else np.nan,gain_with_proxy_pct=(1-np.mean(e2)/np.mean(e0))*100 if e0 else np.nan))
    return pd.DataFrame(out)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('csv'); a.add_argument('--name',required=True); a.add_argument('--kind',default='level'); a.add_argument('--lag',type=int,default=1); a.add_argument('--by',default='city'); a.add_argument('--out',default=None); z=a.parse_args()
    r=run(pd.read_csv(z.csv,dtype={'period':str}),z.name,z.kind,z.lag,z.by); pd.set_option('display.width',250); pd.set_option('display.max_columns',40); print(r.round(2).to_string(index=False))
    if z.out: r.round(4).to_csv(z.out,index=False)
