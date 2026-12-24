"""10-year after-tax outcome per place: bear, base, bull and odds, with and without a loan. Inputs plug in as the research teams deliver them."""
import json, os, csv, numpy as np, pandas as pd
S='/tmp/claude-0/s/368265425706/scratchpad/'; A=json.load(open(S+'atlas/data/atlas.json')); C={c['id']:c for c in A['cities']}; ST={s['name']:s for s in A['states']}
idx=sorted(C); g5=pd.Series({i:C[i]['g5'] for i in idx},dtype=float); grad=pd.Series({i:C[i]['grad'] for i in idx},dtype=float)
P=dict(age=0.7,infl=4.0,real_mid=1.0,sd_lo=3.05,sd_hi=3.6,sd_flat=1.9,infl_sd=1.28,rent_growth=4.0,lost=.35,tax=.312,cgt=.13,broker=.0118,loan_rate=8.5,years=10,runup=.50,stock=.25,land=.5,value_per10=.20,value_cap=.6)
r01=lambda s:(2*s.rank(pct=True)-1-1/s.notna().sum())
T=pd.DataFrame(index=idx); cy=pd.read_csv(S+'model/cycle_tilt.csv').set_index('id')['tilt'].astype(float).reindex(idx); T['cycle']=cy; pass  # graduates carry no weight at 10 years: the link in India reverses between periods and registered prices do not confirm it
land=pd.read_csv(S+'forces/land_supply_city_scores.csv').set_index('id')['scarcity_effect_judg'].astype(float).reindex(idx)
if os.path.exists(S+'forces/next25_effects.csv'): land=land.fillna(pd.read_csv(S+'forces/next25_effects.csv').set_index('id')['land'].astype(float).reindex(idx))
T['land']=P['land']*(land-land.mean())
f=S+'model/stock_signal.csv'      # id, z : unsold stock against the market's own past, + = more than usual
T['stock']=-P['stock']*pd.read_csv(f).set_index('id')['z'].clip(-1.5,1.5).reindex(idx) if os.path.exists(f) else np.nan
# Value and cycle stage both notice a city that has run ahead of its own past (they correlate about 0.7), so where both exist their sum is cut by 1/(1+correlation).
f=S+'value/model/city_values_final.csv'
if os.path.exists(f):
    _v=pd.read_csv(f).set_index('id')['tilt'].astype(float).reindex(idx); _b=_v.notna()&T['cycle'].notna(); _r=T.loc[_b,'cycle'].corr(_v[_b]); _k=1/(1+max(0,_r)); T['value']=_v.where(~_b,_v*_k); T['cycle']=T['cycle'].where(~_b,T['cycle']*_k); print('overlap of cycle and value',round(_r,2),'kept',round(_k,2),'of each in',int(_b.sum()),'places')
else: T['value']=np.nan
tilt=T.fillna(0).sum(axis=1).clip(-1.2,1.2)
yf=S+'value/inputs/rents.csv'; Y=pd.read_csv(f).set_index('id')['y'].astype(float).reindex(idx) if os.path.exists(f) else pd.read_csv(yf).set_index('id')['gross_yield_mid'].astype(float).reindex(idx)
_yq=pd.read_csv(f).set_index('id')['yq'].reindex(idx) if os.path.exists(f) else pd.Series(index=idx,dtype=object); measured=_yq.isin(['A','B','C']); own=pd.Series({i:(C[i].get('y_mb') or C[i].get('y_gpg')) for i in idx},dtype=float); y=Y.fillna(own); ymed=float(y.median()) if y.notna().any() else 3.6; y_used=y.fillna(ymed)
def irr(fl):      # fl: draws x (n+1)
    lo=np.full(len(fl),-.95); hi=np.full(len(fl),1.); t=np.arange(fl.shape[1])
    for _ in range(26):
        m=(lo+hi)/2; v=(fl/(1+m[:,None])**t).sum(1); lo=np.where(v>0,m,lo); hi=np.where(v>0,hi,m)
    return (lo+hi)/2*100
rng=np.random.default_rng(20261223); Z=np.sort(rng.standard_normal(6000)); E=rng.standard_normal(6000); N=P['years']; NOISE=np.where(Z<0,Z*P['sd_lo'],Z*P['sd_hi'])+E*P['sd_flat']; NOISE-=np.median(NOISE)      # a single flat's own luck lifts the middle of a lopsided range by 0.25 points: taken out, so the middle flat gets the middle price path and the calculators agree
INF=P['infl']+P['infl_sd']*np.random.default_rng(77).standard_normal(len(Z)); INF-=np.median(INF)-P['infl']; NOISE-=np.median(NOISE+INF-P['infl'])      # ten-year average inflation is not known either; rents move with it
def run(i,loan=0.,real=None):
    b=C[i].get('buy') or 7.0; cost=1+b/100+P['broker']; g=(P['real_mid']-P['age']+tilt[i] if real is None else real)+NOISE; nom=(1+g/100)*(1+INF/100); sale=nom**N*(1-P['broker']); R=y_used[i]/100*(1+(P['rent_growth']+INF[:,None]-P['infl'])/100)**np.arange(N); kept=R*(1-P['lost']); after=np.zeros((N,len(Z)))
    r=P['loan_rate']/1200; emi=loan*r/(1-(1+r)**-240) if loan else 0; bal=loan; F=np.zeros((len(Z),N+1)); F[:,0]=-(cost-loan)
    for t in range(1,N+1):
        pay=0; inte=0
        if loan:
            for _ in range(12): it=bal*r; p=emi-it; bal-=p; pay+=emi; inte+=it
        after[t-1]=kept[:,t-1]-np.maximum(0,R[:,t-1]*.95*.7-inte)*P['tax']
        F[:,t]=after[t-1]-pay
    F[:,N]+=sale-P['cgt']*np.maximum(0,sale-cost)-bal; x=irr(F); inn=cost-loan+(0 if loan else 0); back=F[:,1:].clip(0).sum(1); q=np.percentile(x,[25,75]); 
    return dict(bear=x[x<=q[0]].mean(),base=np.median(x),bull=x[x>=q[1]].mean(),p10=np.percentile(x,10),p90=np.percentile(x,90),loss=(x<0).mean()*100,infl=(x<INF).mean()*100,bond=(x>5).mean()*100,seven=(x>=7).mean()*100,ten=(x>=10).mean()*100)
RG=json.load(open(S+'value/inputs/rents_final.json')) if os.path.exists(S+'value/inputs/rents_final.json') else {}
out=[]
for i in idx:
    u=run(i); l=run(i,.5); out.append(dict(id=i,name=C[i]['name'],tilt=round(float(tilt[i]),2),y=round(float(y_used[i]),1),y_known=bool(measured[i]),yg=(RG.get(str(i)) or [0]*5)[3] or 'assumed',parts={k:(None if pd.isna(T.loc[i,k]) else round(float(T.loc[i,k]),2)) for k in T.columns},**{k:round(float(v),1) for k,v in u.items()},loan={k:round(float(v),1) for k,v in l.items()}))
# how sure is the order? shake every input by its own error and count how often each place lands in the best 25
base=pd.Series({o['id']:o['base'] for o in out},dtype=float); _y,_t=y_used.copy(),tilt.copy(); q=10; b0=run(q)['base']; y_used[q]=_y[q]+.5; dy=(run(q)['base']-b0)/.5; y_used[q]=_y[q]; tilt[q]=_t[q]+.5; dt=(run(q)['base']-b0)/.5; tilt[q]=_t[q]
_v2=pd.read_csv(f).set_index('id') if os.path.exists(f) else pd.DataFrame()
def yr(i):
    a,b=(_v2.loc[i,'y_low'],_v2.loc[i,'y_high']) if i in _v2.index else (np.nan,np.nan); return np.log(b/a)/2.563 if a==a and b==b and a>0 else np.log(5.1/2.6)/2.563
sy=np.array([yr(i) for i in idx]); r2=np.random.default_rng(7); K=4000; Yv=y_used.to_numpy(dtype=float); part=T.fillna(0).to_numpy(); B0=base.reindex(idx).to_numpy(); hits=np.zeros(len(idx)); low=np.zeros(len(idx))
for _ in range(K):
    ys=Yv*np.exp(r2.standard_normal(len(idx))*sy); w=np.clip(r2.normal(1,.6,part.shape[1]),0,None); ts=np.clip(part@w,-1.2,1.2)+r2.normal(0,.25,len(idx)); e=B0+dy*(ys-Yv)+dt*(ts-tilt.to_numpy()); o=np.argsort(-e); hits[o[:25]]+=1; low[o[-25:]]+=1
for j,o in enumerate(out): o['p25']=round(100*hits[j]/K); o['b25']=round(100*low[j]/K)
print('one point of rent moves the return by',round(dy,2),'and one point of growth by',round(dt,2),'| places at 60% or more to belong in the best 25:',[o['name'] for o in out if o['p25']>=60],'| in the worst 25:',[o['name'] for o in out if o['b25']>=60])
json.dump(dict(params=P,cities=out),open(S+'atlas/data/ten.json','w'),ensure_ascii=False,separators=(',',':'))
d=pd.DataFrame(out).sort_values('base',ascending=False); pd.set_option('display.width',230)
if __name__=='__main__': d=d.merge(pd.DataFrame(out)[['id','p25','b25']],on='id') if 'p25' not in d else d; print(d[['id','name','tilt','y','y_known','bear','base','bull','seven','p25','b25']].sort_values('p25',ascending=False).head(34).to_string(index=False)); print('...'); print(d[['id','name','tilt','y','y_known','bear','base','bull','loss','infl','bond','seven','ten']].tail(8).to_string(index=False)); print('levered 50% example Bengaluru',[o['loan'] for o in out if o['id']==10])
