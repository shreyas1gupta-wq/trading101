"""Merge every collected table into the atlas data files. Safe to rerun whenever a team delivers more."""
import csv, json, os, re, math
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/368265425706/scratchpad'); import places
S='/tmp/claude-0/s/368265425706/scratchpad/'; R=S+'india/raw/'; O=S+'atlas/data/'
def rows(f): return list(csv.DictReader(open(f,encoding='utf-8-sig'))) if os.path.exists(f) else []
def num(x):
    try: v=float(str(x).replace(',','')); return None if math.isnan(v) or math.isinf(v) else v
    except: return None
def cdef(*fs):
    d={}
    for f in fs:
        for r in rows(f): d[r['column']]=r
    return d
CD=cdef(*[R+f for f in ('cities_people_columns.csv','cities_satellite_columns.csv','cities_prices_columns.csv','cities_economy_columns.csv','cities_works_risk_columns.csv','cities_risk_columns.csv','cities_works_columns.csv')])
SD=cdef(*[R+f for f in ('states_economy_columns.csv','states_people_columns.csv','states_property_columns.csv','states_rents_columns.csv','states_satellite_columns.csv')])
def by(f,k='id'): return {r[k]:r for r in rows(f)}
city={}
for f in ('cities_people.csv','cities_satellite.csv','cities_prices.csv','cities_economy.csv','cities_works_risk.csv','cities_risk.csv'):
    for i,r in {**by(R+f),**(by(R+f.replace('cities_','next25_')) if places.READY else {})}.items():
        if i: city.setdefault(int(float(i)),{}).update({k:v for k,v in r.items() if v not in('',None)})
aff={int(k):v for k,v in by(S+'aff_work/out/city_table_full.csv').items()}; haz={int(k):v for k,v in {**by(S+'forces/climate_water_hazards75.csv'),**(by(R+'next25_climate.csv') if places.READY else {})}.items()}
base=rows(places.LIST)
# key, column, label, unit, decimals, group, short note
CM=[('white','jobs_white_collar_pct','White-collar workers, towns','%',0,'People and jobs'),('blue','jobs_blue_collar_pct','Blue-collar workers, towns','%',0,'People and jobs'),('it','jobs_it_pct','Software and IT workers','%',1,'People and jobs'),('mfg','jobs_manufacturing_pct','Factory workers','%',0,'People and jobs'),('grad25','graduates_25plus_pct_2025','Graduates among adults in 2025','%',0,'People and jobs'),('grad','grad_pct_25plus_best_2011','Graduates among adults in 2011 (used in the model)','%',0,'People and jobs'),('popg','cagr_dist_2001_2011','Population growth 2001-11','% a year',1,'People and jobs'),('rented','hh_rented_pct_distu_2011','Homes that are rented','%',0,'People and jobs'),
('inc','city_income_index_india100','Income per head, all India = 100','index',0,'Money'),('pay','pay_salaried_average_inr_month','Average salary','₹ a month',0,'Money'),('spend','household_spend_per_head_inr_month','Household spending per person','₹ a month',0,'Money'),('upi','upi_value_per_head_month_inr','UPI payments per person','₹ a month',0,'Money'),('dep','deposits_growth_10y_pa_pct','Growth of bank deposits 2012-22','% a year',1,'Money'),('hl','home_loans_per_head_2023_inr','Bank home loans per person','₹',0,'Money'),('cars','cars_per_1000_people_2025','New cars per 1,000 people in 2025','cars',0,'Money'),('cos','new_companies_growth_pa_pct','Growth of new companies 2017-22','% a year',1,'Money'),('air','airport_growth_10y_pa_pct','Growth of airport passengers, 10 years','% a year',1,'Money'),
('built','builtup_growth_25km_2000_2020_pct_pa','Growth of built-up land 2000-20','% a year',1,'Seen from space'),('lights','viirs_growth_25km_2012_2025_pct_pa','Growth of night light 2012-25','% a year',1,'Seen from space'),('unbuild','undevelopable_share_25km_pct','Land that cannot be built on','% within 25 km',0,'Seen from space'),
('carpet','flat_carpet_2023q3_psf','Flat price, same source for all (2023)','₹ per sq ft carpet',0,'Prices'),('g1','nhb_growth_1y_pct','Price growth, last year','%',1,'Prices'),('g5','nhb_growth_5y_pct','Price growth, 5 years','% a year',1,'Prices'),('g10','nhb_growth_10y_pct','Price growth, 10 years','% a year',1,'Prices'),('g13','nhb_growth_since_2013_pct','Price growth since 2013','% a year',1,'Prices'),('fall','nhb_worst_fall_pct','Worst fall since 2013','%',0,'Prices')]
def meta(d,key,col,label,unit,dec,grp):
    c=d.get(col,{}); return dict(k=key,label=label,unit=unit,dec=dec,grp=grp,as_of=c.get('as_of',''),src=c.get('source_title',''),url=(c.get('source_url') or '').split(' ')[0].rstrip(';'),lic=c.get('licence',''),meaning=c.get('meaning',''))
cm=[meta(CD,*x) for x in CM]
hm=[('heat','hot_now','Hot, humid days a year, 1995-2014','days',0),('heat50','hot_2050','Hot, humid days a year, 2040-59','days',0),('pm','pm25_2022_24','Fine dust in the air','µg/m³',0),('flood','river100_pct','Built-up land in a 1-in-100-year river flood','%',0),('coast','coast100_pct','Built-up land in a 1-in-100-year sea flood','%',0),('gw','gw_over_or_critical_pct','Groundwater units over-used or critical','%',0)]
for k,c,l,u,dc in hm: cm.append(dict(k=k,label=l,unit=u,dec=dc,grp='Heat, air and water',as_of='',src={'heat':'World Bank Climate Knowledge Portal','heat50':'World Bank Climate Knowledge Portal, middle emissions','pm':'Satellite PM2.5 (SatPM), 2022-24 average','flood':'WRI Aqueduct Floods, 1 km model, no defences assumed','coast':'WRI Aqueduct floods','gw':'Central Ground Water Board'}[k],url={'heat':'https://climateknowledgeportal.worldbank.org/','heat50':'https://climateknowledgeportal.worldbank.org/','pm':'https://www.satpm.org/','flood':'https://aqueduct.wridata.org/AqueductFloods20/index.html','coast':'https://aqueduct.wridata.org/AqueductFloods20/index.html','gw':'https://cgwb.gov.in/'}[k],lic='',meaning=l+(' (heat index of 35C or more)' if k.startswith('heat') else '')))
cm.append(dict(k='stretch',label='How stretched: price against pay',unit='times the average',dec=2,grp='Prices',as_of='2019-2026',src='Average of up to four affordability measures',url='',lic='',meaning='Average of up to four published price-to-income or payment-to-income measures, each against its own average'))
C=[]
for b in base:
    i=int(b['id']); r=city.get(i,{}); o=dict(id=i,name=b['name'],group={'metro':'Metro','developing':'Developing','next':'Next'}.get(b['group'].lower(),'Metro' if b['group'].lower().startswith('metro') else 'Developing' if b['group'].lower().startswith('dev') else 'Pick'),state=b['state'],lat=num(b['lat']),lon=num(b['lon']))
    for x in CM: o[x[0]]=num(r.get(x[1]))
    for k,c,l,u,dc in hm: o[k]=num(haz.get(i,{}).get(c))
    o['stretch']=num(aff.get(i,{}).get('ratio_vs_avg')); o['pop']=num(r.get('pop_ua_2011')) or num(r.get('pop_city_2011'))
    if r.get('flat_price_psf'): o['psf']=dict(v=num(r['flat_price_psf']),kind=r.get('flat_price_kind',''),when=r.get('flat_price_period',''),src=r.get('flat_price_source',''),url=r.get('flat_price_url',''),q=r.get('flat_price_quality',''),place=r.get('flat_price_place',''))
    y=num(r.get('gross_yield_mb_pct')); y2=num(r.get('gross_yield_gpg_pct')); o['y_mb'],o['y_gpg']=y,y2
    o['jobs']=[num(r.get(k)) for k in ('jobs_white_collar_pct','jobs_sales_service_pct','jobs_small_owner_pct','jobs_blue_collar_pct','jobs_farm_pct')]; o['tag']=r.get('collar_tag',''); o['wce']=num(r.get('jobs_white_collar_error_pts')); o['ind']=r.get('dominant_industries',''); o['office']=num(r.get('office_stock_million_sqft')); o['vac']=num(r.get('office_vacancy_pct')); o['grad_note']=r.get('best_geo_note',''); o['weak']=bool(r.get('small_place_flag')); C.append(o)
for m in cm: m['n']=sum(1 for c in C if c.get(m['k']) is not None)
st={}
for f in ('states_economy.csv','states_people.csv','states_property.csv','states_rents.csv','states_satellite.csv'):
    for i,r in by(R+f,'state').items(): st.setdefault(i,{}).update({k:v for k,v in r.items() if v not in('',None)})
SM=[('inc','pc_nsdp_cur_latest_rs','Income per head','₹ a year',0,'Economy'),('ig10','pc_real_growth_10y_pct','Income growth, 10 years, after inflation','% a year',1,'Economy'),('ig30','pc_real_growth_since_1993_94_pct','Income growth since 1993-94, after inflation','% a year',1,'Economy'),('mfg','share_manufacturing_pct','Factories in the economy','%',0,'Economy'),('fin','share_finance_plus_professional_pct','Finance, property and professional services','%',0,'Economy'),('debt','debt_pct_gsdp_mar2025','State debt','% of state output',0,'Economy'),('capex','capital_outlay_pct_gsdp_avg10y','State spending on works, 10-year average','% of state output',1,'Economy'),('cpi','cpi_inflation_nov2026_pct','Inflation, November 2026','%',1,'Economy'),
('pop','pop_2026_thousand','People, 2026','thousand',0,'People'),('urb','urban_share_2026_pct','Living in towns, 2026','%',0,'People'),('urbg','urban_pop_growth_2026_2036_pct_yr','Town population growth to 2036','% a year',1,'People'),('buyers','pop_25_44_change_2026_2036_pct','Change in people aged 25-44 by 2036','%',0,'People'),('old','share_60plus_2036_pct','Aged 60 or more in 2036','%',0,'People'),('grad','graduates_15plus_pct','Graduates among people over 15','%',0,'People'),('white','white_collar_share_all_est_pct','White-collar workers (estimate)','%',0,'People'),('clerk','clerks_sales_share_all_est_pct','Clerks, shop and service workers (estimate)','%',0,'People'),('blue','blue_collar_share_all_est_pct','Skilled blue-collar workers (estimate)','%',0,'People'),('labour','elementary_share_all_est_pct','Labourers (estimate)','%',0,'People'),('farm','farm_share_all_est_pct','Farmers (estimate)','%',0,'People'),('wage','avg_regular_wage_urban_rs_month','Average town salary','₹ a month',0,'People'),('spend','urban_spend_per_head_rs_month','Town spending per head','₹ a month',0,'People'),
('buy','buying_cost_pct_1_crore','Duty and fees on a ₹1 crore home','%',1,'Property'),('duty','stamp_duty_pct','Stamp duty, man buying','%',1,'Property'),('rera','rera_projects_latest','Registered projects','count',0,'Property'),('loans','home_loans_pct_of_state_output_sep2025','Home loans','% of state output',0,'Property'),('rent10','urban_rent_growth_10y_pct','Growth of rents paid, 10 years','% a year',1,'Property'),('land','land_record_score','Land records completeness','out of 100',0,'Property'),('reform','reform_score','Rules moving in favour of building','out of 100',0,'Property'),('metro','metro_km_open','Metro lines open','km',0,'Property'),('metrob','metro_km_under_construction','Metro lines being built','km',0,'Property'),
('built','builtup_growth_2000_2020_pct_pa','Growth of built-up land 2000-20','% a year',1,'Seen from space'),('lights','viirs_growth_2012_2025_pct_pa','Growth of night light 2012-25','% a year',1,'Seen from space')]
sm=[meta(SD,*x) for x in SM]; T=[]
for n,r in st.items():
    o=dict(name=n,kind=r.get('kind','')); 
    for x in SM: o[x[0]]=num(r.get(x[1]))
    o['cities']=[c['id'] for c in C if c['state']==n or n in c['state'].split('/')]; T.append(o)
for m in sm: m['n']=sum(1 for c in T if c.get(m['k']) is not None)
# climate definitions
import csv as _c
import sys; sys.path.insert(0,'/tmp/claude-0/s/368265425706/scratchpad/atlas'); import buy_fix; buy_fix.apply(dict(cities=C,states=T))      # duty differs inside a state
LOAN=json.load(open('/tmp/claude-0/s/368265425706/scratchpad/model/loan_facts.json'))
json.dump(dict(loan=LOAN,built='2026-12-23',cityMetrics=cm,stateMetrics=sm,cities=C,states=sorted(T,key=lambda x:x['name'])),open(O+'atlas.json','w'),ensure_ascii=False,separators=(',',':'))
import sys
if '-q' not in sys.argv: print('cities',len(C),'states',len(T),os.path.getsize(O+'atlas.json')//1024,'KB'); print({m['k']:m['n'] for m in cm}); print({m['k']:m['n'] for m in sm}); print([c['name'] for c in C if c['group']=='Pick'][:4], sorted({b['group'] for b in base}), 'unmapped states:',{c['state'] for c in C}-{t['name'] for t in T})
