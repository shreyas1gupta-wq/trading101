"""City prices after inflation, June 2013 to March 2026. The housing bank's index is a four-quarter average, so inflation is averaged over the same four quarters."""
import numpy as np, pandas as pd
S='/tmp/claude-0/s/368265425706/scratchpad/'
def load():
    h=pd.read_csv(S+'india/raw/nhb_city_index_history.csv'); L=h[h.series=='assessment prices, linked'].copy(); L['q']=pd.PeriodIndex(L.quarter_end,freq='M').asfreq('Q'); w=L.pivot_table(index='q',columns='nhb_city',values='value',aggfunc='first')
    w=w.reindex(pd.period_range(w.index.min(),w.index.max(),freq='Q')).interpolate(limit=3,limit_area='inside')
    c=pd.read_csv(S+'data/mospi_cpi_india_monthly.csv'); c['d']=pd.PeriodIndex(c.month,freq='M'); s=c.set_index('d').general_combined_2024base; o=c.set_index('d').general_combined_2012base
    r=(s/o)['2013-01':'2013-12'].mean(); s=s.fillna(o*r); q=s.dropna().groupby(s.dropna().index.asfreq('Q')).mean(); cq=q.rolling(4).mean()
    N=np.log(w); return N, N.sub(np.log(cq.reindex(w.index)),axis=0)
def stage(g5,g1,pk):
    if g5>=.35: return 'boom'
    if g5<=-.20: return 'deep fall'
    if g5<=.05 and g1>=.03: return 'turning up'
    if g1<=-.03 and pk<=-.05 and g5>=.10: return 'first fall after rise'
    if g5>.05 and g1>0: return 'steady rise'
    if g5>.05: return 'rise stalling'
    return 'flat or falling'
# 10-year tilt by stage, points a year. Sizes are the India-adjusted ones that survived the pattern library's skeptic.
TILT={'turning up':.30,'deep fall':.30,'flat or falling':.10,'steady rise':-.10,'rise stalling':-.15,'first fall after rise':-.50}
def tilt(st,above):
    """A boom is judged by how far it stands above the old high: winning back lost ground is no danger, new ground is."""
    if st=='boom': return float(np.interp(above,[0,.15,.30,.40],[-.10,-.45,-.60,-.75]))
    return TILT.get(st,np.nan)
# National Housing Bank press release, July-September 2026: change over a year for the eight largest cities, the fastest and the slowest
SEP26={'Ahmedabad':9.1,'Bengaluru':23.4,'Chennai':13.4,'Delhi':1.7,'Hyderabad':6.4,'Kolkata':12.7,'Mumbai':9.1,'Pune':7.8,'Faridabad':34.3,'Kalyan Dombivali':-0.6}
PR='https://www.nhb.org.in/wp-content/uploads/2026/12/National-Press-Release-RESIDEX-Sep26.pdf'
def price():
    c=pd.read_csv(S+'data/mospi_cpi_india_monthly.csv'); c['d']=pd.PeriodIndex(c.month,freq='M'); s=c.set_index('d').general_combined_2024base; o=c.set_index('d').general_combined_2012base
    r=(s/o)['2013-01':'2013-12'].mean(); s=s.fillna(o*r); return np.log(s.dropna().groupby(s.dropna().index.asfreq('Q')).mean().rolling(4).mean())
if __name__=='__main__':
    N,R=load(); cp=price(); e=R.index[-1]; q3=pd.Period('2026Q3'); rows=[]
    for k in R:
        n=N[k].copy(); t=e
        if k in SEP26: n[q3]=n[pd.Period('2025Q3')]+np.log1p(SEP26[k]/100); t=q3
        r=n-cp.reindex(n.index); g=lambda y:np.expm1(r[t]-r[t-4*y]) if (t-4*y) in r.index and pd.notna(r[t-4*y]) else np.nan
        old=r[:t-20].max(); rows.append(dict(city=k,as_of=str(t),real_1y=g(1),real_3y=g(3),real_5y=g(5),nom_1y=np.expm1(n[t]-n[t-4]),nom_5y=np.expm1(n[t]-n[t-20]),from_real_peak=np.expm1(r[t]-r.max()),above_old_high=np.expm1(r[t]-old),real_since_2013=np.expm1(r[t]-r.iloc[0])))
    T=pd.DataFrame(rows).set_index('city'); T['phase']=[stage(a,b,c) for a,b,c in zip(T.real_5y,T.real_1y,T.from_real_peak)]; T.to_csv(S+'patterns/cycles/out/india_cities_now_matched.csv'); print(T.phase.value_counts().to_dict())
    print((T.loc[list(SEP26),['as_of','phase']].join((100*T.loc[list(SEP26),['nom_1y','real_1y','real_5y','above_old_high']]).round(0))).to_string())
