import json, re, csv, pandas as pd, numpy as np
S='/tmp/claude-0/s/368265425706/scratchpad/'
# 1. inflation
c=pd.read_csv(S+'data/mospi_cpi_india_monthly.csv').set_index('month')['general_combined_2024base'].dropna(); print('CPI 2024 base months',c.index[0],c.index[-1]); a=c['2026-11']/c['2023-11'] if '2023-11' in c.index else None; print('trailing 3y to Nov 2026:',round(((a)**(1/3)-1)*100,2) if a else None,'| 5y',round(((c['2026-11']/c['2021-11'])**(1/5)-1)*100,2) if '2021-11' in c.index else None,'| 10y',round(((c['2026-11']/c['2016-11'])**(1/10)-1)*100,2) if '2016-11' in c.index else None)
# 2. growth grids run-length
g=json.load(open(S+'india/raw/cities_growth_grids.json')); out={}
import os
if os.path.exists(S+'india/raw/next25_growth_grids.json'): g['cities'].update(json.load(open(S+'india/raw/next25_growth_grids.json'))['cities'])
def rle(rows):
    s=''.join(r.ljust(100)[:100] for r in rows); r=[]; 
    for m in re.finditer(r'(.)\1*',s): n=len(m.group()); ch=m.group(1); ch='_' if ch==' ' else ch; r.append((str(n) if n>1 else '')+ch)
    return ''.join(r)
def un(s): 
    o=[]
    for n,ch in re.findall(r'(\d*)(\D)',s): o.append((' ' if ch=='_' else ch)*(int(n) if n else 1))
    return ''.join(o)
for k,v in g['cities'].items(): out[k]=rle(v['rows']); assert un(out[k])==''.join(r.ljust(100)[:100] for r in v['rows'])
json.dump(out,open('data/growth-maps.json','w'),separators=(',',':')); import os; print('growth maps',len(out),os.path.getsize('data/growth-maps.json')//1024,'KB', 'ids',list(out)[:3])
# 3. price histories (NHB published reports), quarterly, 42 places + average of 50
h=pd.read_csv(S+'india/raw/nhb_city_index_history.csv'); L=h[h.series=='assessment prices, linked']; w=L.pivot_table(index='quarter_end',columns='nhb_city',values='value',aggfunc='first').sort_index(); pid=L.dropna(subset=['place_id']).drop_duplicates('nhb_city').set_index('nhb_city').place_id.astype(int)
for _n,_i in {'Meerut':76,'Pimpri Chinchwad':77,'Kalyan Dombivali':78,'New Town Kolkata':79}.items(): pid[_n]=_i
_full=[str(q.asfreq('M','E')) for q in pd.period_range(pd.Period(w.index[0],'M').asfreq('Q'),pd.Period(w.index[-1],'M').asfreq('Q'),freq='Q')]; _gap=[q for q in _full if q not in w.index]; w=np.exp(np.log(w.reindex(_full)).interpolate(limit=3,limit_area='inside')); print('quarters',len(_full),'filled by a straight line',_gap)
H={'quarters':list(w.index),'gap':_gap,'cities':{}}
for c0 in w.columns:
    if c0 in pid.index: H['cities'][int(pid[c0])]=[None if pd.isna(x) else round(float(x),1) for x in w[c0]]
gm=np.exp(np.log(w).mean(axis=1)); H['average50']=[round(float(x),1) for x in gm];
_c=pd.read_csv(S+'data/mospi_cpi_india_monthly.csv').set_index('month'); _n=_c['general_combined_2024base']; _o=_c['general_combined_2012base']; _s=_n.fillna(_o*(_n/_o)['2013-01':'2013-12'].mean()); H['cpi']=[round(float(_s.rolling(3).mean()[q]),2) for q in H['quarters']]
json.dump(H,open('data/price-history.json','w'),separators=(',',':')); print('history',len(H['cities']),os.path.getsize('data/price-history.json')//1024,'KB',H['quarters'][0],H['quarters'][-1],'avg50',H['average50'][0],H['average50'][-1])
