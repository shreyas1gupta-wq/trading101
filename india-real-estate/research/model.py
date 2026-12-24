"""30-year city model. Tested effects and judged effects are kept apart; the total is shrunk to the gap the evidence supports."""
import json, os, numpy as np, pandas as pd
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/368265425706/scratchpad'); import places
from math import erf, sqrt, log, exp
S='/tmp/claude-0/s/368265425706/scratchpad/'; F=S+'forces/'
Phi=lambda x:.5*(1+erf(x/sqrt(2)))
P=dict(gap_target=0.45,      # top fifth minus bottom fifth, points of real price growth a year (US 0.6, UK cities 0.4, Asia 0.4, research 0.5)
       grad_half=0.20,       # tested: +-0.20 at the extremes, gap between fifths 0.32
       sd_city={1:5.6,3:3.6,5:2.9,10:2.06,30:1.0},  # how far one city strays from the average, NHB 50 cities 2013-26; 30y from India trend plus US, UK, Japan, Korea
       real_mid={1:0.0,3:0.0,5:0.0,10:1.0,30:1.4}, real_lo={1:-9.2,3:-6.8,5:-5.6,10:-3.0,30:-0.9}, real_hi={1:10.2,3:7.4,5:6.0,10:5.2,30:3.8},      # one city, 8 futures in 10, tested on unseen countries and years
       flat_lo={1:-20.,3:-9.5,5:-7.4,10:-4.0,30:-1.9}, flat_hi={1:20.,3:10.,5:7.7,10:6.2,30:4.9},      # one flat in it, with uncertain inflation: used by the calculators
       infl_short=4.03, infl_long=4.0, runup_half=0.50)
c=pd.read_csv(places.LIST).set_index('id'); NX=pd.read_csv(F+'next25_effects.csv').set_index('id') if places.READY else pd.DataFrame(); A=json.load(open(S+'atlas/data/atlas.json')); a={x['id']:x for x in A['cities']}
def rd(f,col,nx):
    s=pd.read_csv(F+f).set_index('id')[col].astype(float).reindex(c.index)
    if nx in NX.columns: s=s.fillna(NX[nx].astype(float))
    return s.fillna(0.0)
grad=pd.Series({i:a[i]['grad'] for i in c.index}); g5=pd.Series({i:a[i]['g5'] for i in c.index},dtype=float)
T=pd.DataFrame(index=c.index); T['graduates']=P['grad_half']*(2*grad.rank(pct=True)-1-1/len(c)).fillna(0)
J=pd.DataFrame(index=c.index); land=rd('land_supply_city_scores.csv','flat_mid','land'); fac=rd('manufacturing_city_effects.csv','mid_pp','factories')
J['land']=land; J['factories']=fac
# planned greenfield nodes: land glut and factory-promise risk are one story, count the larger once
for i in c.index:
    if land[i]<-0.25 and fac[i]<0: 
        if abs(land[i])>=abs(fac[i]): J.loc[i,'factories']=0
        else: J.loc[i,'land']=0
J['people']=rd('people_cities75.csv','mid','people')*0.5     # population growth barely moved prices abroad, so half weight
J['state']=rd('governance_city_effects.csv','mid','state'); J['ai']=rd('ai_white_collar_city_effects.csv','median','ai'); J['climate']=rd('climate_water_effect75.csv','p50','climate')
af=pd.read_csv(S+'aff_work/out/city_table_full.csv').set_index('id')['aff_mid'].astype(float).reindex(c.index); J['stretch']=af.fillna(NX['stretch'].astype(float) if 'stretch' in NX.columns else 0).fillna(0)
J['transport']=rd('transport_shape_city_effects.csv','mid_pp','transport')
J=(J-J.mean()); T=T-T.mean()
def gap(s,k=15): o=s.sort_values(); return o.iloc[-k:].mean()-o.iloc[:k].mean()
lo,hi=0,1.5
for _ in range(40):
    m=(lo+hi)/2; 
    if gap(T.sum(axis=1)+m*J.sum(axis=1))>P['gap_target']: hi=m
    else: lo=m
k=m; tilt=T.sum(axis=1)+k*J.sum(axis=1); print('judged effects keep',round(k*100),'% of their size; gap',round(gap(tilt),2),'sd',round(tilt.std(),3))
# half the weight goes to the kind of place it is (the six futures, after their red team), because type numbers lined up with 2013-26 growth and place numbers did not
KIND=pd.Series({int(i):v['x'] for i,v in json.load(open(S+'atlas/data/futures.json'))['places'].items()}).reindex(c.index).astype(float); KIND=KIND-KIND.mean(); lo,hi=0,3.
for _ in range(40):
    m=(lo+hi)/2
    if gap(.5*tilt+m*KIND)>P['gap_target']: hi=m
    else: lo=m
ks=m; print('own score against kind of place: correlation',round(tilt.corr(KIND),2),'| kind counts at',round(ks,2),'of its size'); own=tilt.copy(); tilt=.5*own+ks*KIND; T=T*.5; k=k*.5
tilt=tilt.clip(-0.45,0.45)
rng=np.random.default_rng(11); n=2000; R=np.zeros((n,len(c))); full=pd.concat([T,J],axis=1); Z=full.to_numpy()
for r in range(n):
    w=np.r_[rng.uniform(0,1.6), rng.uniform(0,2*k,J.shape[1])*(rng.random(J.shape[1])>.2)]; s=Z@w+rng.uniform(0,2*ks)*KIND.to_numpy(); R[r]=pd.Series(s).rank(pct=True)
top=(R>2/3).mean(0); bot=(R<1/3).mean(0)
import csv as _csv
TEN={c['id']:c['tilt'] for c in json.load(open(S+'atlas/data/ten.json'))['cities']}      # price cycle, land limits and price against fair value, from the 10-year engine, which runs first
LEAN={int(r['id']):float(r['tilt_points_a_year_1_and_2y']) for r in _csv.DictReader(open(S+'proxylab/judge/current_tilt_75_places_2026Q3.csv')) if r['tilt_points_a_year_1_and_2y'] not in ('','nan')}      # the two signals that earned a small lean, year 1 and 2 only
run=pd.read_csv(S+'model/cycle_tilt.csv').set_index('id')['tilt'].astype(float).reindex(c.index); out=[]
for j,i in enumerate(c.index):
    f={}
    for h in (1,3,5,10,30):
        pi=P['infl_short'] if h<=5 else P['infl_long']; t10=TEN.get(int(i),0) if h==10 else 0; sh=float(tilt[i]) if h==30 else (t10 if h==10 else (LEAN.get(int(i),0) if h==1 else 0))
        f[h]=dict(lo=round(P['real_lo'][h]+sh,2),mid=round(P['real_mid'][h]+sh,2),hi=round(P['real_hi'][h]+sh,2),tilt=round(sh,2),odds=round(100*Phi(sh/P['sd_city'][h])),dlo=round(P['flat_lo'][h]+sh,2),dhi=round(P['flat_hi'][h]+sh,2))
    parts=[dict(k='graduates',v=round(float(T.loc[i,'graduates']),3),tested=True)]+[dict(k=x,v=round(float(k*J.loc[i,x]),3),tested=False) for x in J.columns]+[dict(k='kind',v=round(float(ks*KIND[i]),3),tested=False)]
    out.append(dict(id=int(i),name=c.name[i],tilt=round(float(tilt[i]),3),odds30=f[30]['odds'],odds10=f[10]['odds'],parts=parts,f=f,top=round(float(top[j]),2),bot=round(float(bot[j]),2),runup=None if pd.isna(run[i]) else round(float(run[i]),2)))
json.dump(dict(params={**P,'judged_keep':round(k,3)},cities=out),open(S+'atlas/data/model.json','w'),ensure_ascii=False,separators=(',',':'))
d=pd.DataFrame([{**{x:o[x] for x in('id','name','tilt','odds30','odds10','top','bot','runup')}} for o in out]).sort_values('tilt',ascending=False)
if __name__=='__main__': pd.set_option('display.width',200); print(d.head(18).to_string(index=False)); print('...'); print(d.tail(16).to_string(index=False)); print('odds30 range',d.odds30.min(),d.odds30.max())
