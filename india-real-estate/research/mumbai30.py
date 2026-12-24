"""My own reading of 37 Mumbai areas, September 1997 to December 2026: growth after inflation, and what lined up with it."""
import numpy as np, pandas as pd
from scipy.stats import spearmanr
S='/tmp/claude-0/s/368265425706/scratchpad/'
p=pd.read_csv(S+'india30/mumbai_maharashtra_pairs_1997_2026.csv'); a=pd.read_csv(S+'data/worldbank_india_cpi_annual.csv').set_index('year')
ix=a['cpi_index_2010_100'] if 'cpi_index_2010_100' in a else (1+a.cpi_inflation_pct/100).cumprod()*100
m=pd.read_csv(S+'data/mospi_cpi_india_monthly.csv').set_index('month')['general_combined_2024base'].dropna(); yr=29.25
# annual index: Sep 1997 sits about 0.2 of a year after mid-1997; carry 2025 forward with the monthly series
c97=np.interp(1997.7,ix.index+.5,ix.values); m25=m['2025-01':'2025-12'].mean(); c26=ix.loc[2025]*m['2026-09':'2026-11'].mean()/m25; infl=(c26/c97)**(1/yr)-1; print('prices rose x%.2f, %.1f%% a year'%(c26/c97,100*infl))
# two areas were in the 1997 table but missing from the first list; a second analyst found them. Both rose less than most.
p=pd.concat([p,pd.DataFrame([dict(place='Fort (Flora Fountain)',type='res',mid_1997_09=6000,mid_2026_12=45000,lat=18.933,lon=72.834,multiple_geometric_mid=(25000*65000)**.5/(5000*7000)**.5),dict(place='New Panvel',type='res',mid_1997_09=1450,mid_2026_12=12500,lat=18.99,lon=73.117,multiple_geometric_mid=(10000*15000)**.5/(1100*1800)**.5)])],ignore_index=True)
p['m']=p.multiple_geometric_mid; HUB=dict(nariman=(18.926,72.823),bkc=(19.066,72.868),andheri=(19.115,72.872)); km=lambda la,lo,h:np.hypot((lo-h[1])*np.cos(np.radians(19))*111.3,(la-h[0])*110.6)
for t in ('res','com'):
    d=p[p.type==t].copy(); d['nom']=100*(d.m**(1/yr)-1); d['real']=100*((d.m**(1/yr))/(1+infl)-1); d['real_adj']=100*(((d.m/1.4)**(1/yr))/(1+infl)-1); d['cbd']=[km(x,y,HUB['nariman']) for x,y in zip(d.lat,d.lon)]; d['bkc']=[km(x,y,HUB['bkc']) for x,y in zip(d.lat,d.lon)]
    print(t,len(d),'multiple median %.1f (%.1f to %.1f)'%(d.m.median(),d.m.min(),d.m.max()),'| after inflation a year: median %.1f, middle half %.1f to %.1f, lost %d'%(d.real.median(),d.real.quantile(.25),d.real.quantile(.75),(d.real<0).sum()),'| if the area basis changed 1.4x: median %.1f, lost %d'%(d.real_adj.median(),(d.real_adj<0).sum()))
    for k in ('mid_1997_09','cbd','bkc'): print('   growth against',k,'rank corr %.2f'%spearmanr(d[k],d.real)[0])
    print('   order of areas then and now: rank corr %.2f'%spearmanr(d.mid_1997_09,d.mid_2026_12)[0]); g=pd.cut(d.cbd,[0,8,18,30,70],labels=['South, under 8 km','8 to 18 km','18 to 30 km','over 30 km']); print(d.groupby(g,observed=True).real.agg(['count','median','min','max']).round(1).to_string())
    if t=='res': print(d.sort_values('real',ascending=False)[['place','mid_1997_09','mid_2026_12','m','real','cbd']].round(1).to_string(index=False)); d.to_csv(S+'model/mumbai30.csv',index=False)
