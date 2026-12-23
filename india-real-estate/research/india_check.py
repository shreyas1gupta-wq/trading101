import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np
from scipy.stats import spearmanr, rankdata
R='/tmp/claude-0/s/368265425706/scratchpad/india/raw/'
p=pd.read_csv(R+'cities_people.csv'); s=pd.read_csv(R+'cities_satellite.csv'); q=pd.read_csv(R+'cities_prices.csv'); n=pd.read_csv(R+'cities_people_noncommercial.csv')
d=p.merge(s.drop(columns=['name','group','state','lat','lon']),on='id').merge(q.drop(columns=['name','group','state']),on='id').merge(n.drop(columns=['name','state']),on='id')
st=pd.read_csv(R+'states_economy.csv')
d.to_pickle('cities_merged.pkl')
sat={'Gurugram','Noida','Ghaziabad','Faridabad','Thane','Navi Mumbai','Panvel-NAINA','Palghar-Vadhvan','Greater Noida-Yamuna Expressway','Bhiwadi-Neemrana','Gandhinagar-GIFT City'}
d['satellite']=d.name.isin(sat).astype(int)
cap={'Delhi','Mumbai','Bengaluru','Hyderabad','Chennai','Kolkata','Jaipur','Lucknow','Chandigarh Tricity','Bhopal','Patna','Thiruvananthapuram','Bhubaneswar-Cuttack','Raipur','Ranchi','Guwahati','Dehradun','Gandhinagar-GIFT City','Vijayawada-Amaravati'}
d['capital']=d.name.isin(cap).astype(int)
Y={'2013-24 (NHB/IITK)':'iitk_growth_2013_2024_pct','2013-26 (NHB)':'nhb_growth_since_2013_pct','2007-26 spliced (25)':'nhb_spliced_growth_2007_2026_pct','2018-26':'nhb_growth_2018_2026_pct'}
X=[('H1 graduates 25+ 2011','grad_pct_25plus_best_2011',1),('H1b graduates 25+ 2001','grad_pct_25plus_best_2001',1),
('H2a white-collar business jobs 2013','ec13_whitecollar_business_pct',1),('H2a graduates among workers 2011','mw_grad_pct_city_2011',1),
('H2b manufacturing jobs 2013','ec13_manufacturing_pct',-1),('H2b blue-collar jobs 2013','ec13_bluecollar_pct',-1),
('H3 district population growth 2001-11','cagr_dist_2001_2011',1),('H5 night-light growth 1992-2013','district_dmsp_growth_1992_2013_pct_pa',1),
('H6 undevelopable land 50 km','undevelopable_share_50km_pct',1),('H6b undevelopable land 25 km','undevelopable_share_25km_pct',1),
('H8 price growth 2007-2015','nhb_growth_2007_2015_pct',-1),
('E1 state capital','capital',1),('E2 satellite town','satellite',-1),('E3 city size 2011 (UA)','pop_ua_2011',1),('E4 built-up growth 2000-2020 25km','builtup_growth_25km_2000_2020_pct_pa',0),('E5 60+ share','pop_60plus_pct_dist_2023_24',0)]
rng=np.random.default_rng(1)
def boot(x,y,k=3000):
    n=len(x); i=rng.integers(0,n,(k,n))
    a=rankdata(x[i],axis=1); b=rankdata(y[i],axis=1); a=a-a.mean(1,keepdims=True); b=b-b.mean(1,keepdims=True)
    with np.errstate(invalid='ignore',divide='ignore'): r=(a*b).sum(1)/np.sqrt((a**2).sum(1)*(b**2).sum(1))
    return np.nanpercentile(r,[5,95])
def fifth(x,y):
    k=max(3,round(len(x)/5)); o=np.argsort(x); return y[o[-k:]].mean()-y[o[:k]].mean()
rows=[]
for yn,yc in Y.items():
    for xn,xc,sg in X:
        m=pd.DataFrame({'x':d[xc],'y':d[yc],'satellite':d['satellite'],'state':d['state']}).dropna()
        if len(m)<12: continue
        x=m.x.to_numpy(float); y=m.y.to_numpy(float); r,pv=spearmanr(x,y); lo,hi=boot(x,y)
        ms=m[m.satellite==0]; r2=spearmanr(ms.x,ms.y)[0] if ms.x.nunique()>1 and len(ms)>10 else np.nan
        loo=[spearmanr(m[m.state!=s0].x,m[m.state!=s0].y)[0] for s0 in m.state.unique()]
        rows.append([yn,xn,sg,len(m),r,lo,hi,pv,r2,len(ms),min(loo),max(loo),fifth(x,y)])
o=pd.DataFrame(rows,columns=['window','predictor','expected','n','rho','lo90','hi90','p','rho_no_satellites','n2','loo_min','loo_max','top_minus_bottom_fifth_pp'])
o.round(2).to_csv('india_check_results.csv',index=False)
pd.set_option('display.width',230); pd.set_option('display.max_rows',200)
print(o.round(2).to_string(index=False))
# noise level
print('critical |rho| 5% at n=42:',round(1.96/np.sqrt(41),2))
