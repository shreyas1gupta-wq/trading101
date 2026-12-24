"""What the signals that passed say today, city by city, for the next one to three years. Equal weights, signs fixed in advance."""
import csv, json, statistics as st
S='/tmp/claude-0/s/368265425706/scratchpad/'; O=S+'atlas/data/'; num=lambda x: None if x in ('',None,'nan') else float(x)
A={c['id']:c for c in json.load(open(O+'atlas.json'))['cities']}; CY=json.load(open(O+'cycle.json'))['cities']
MK={'NCR':[1,2,3,4,5,53],'Mumbai':[6,7,8,54,78],'Pune':[9,77],'Bengaluru':[10],'Hyderabad':[11],'Chennai':[12],'Kolkata':[13,79],'Ahmedabad':[14]}
import sys, math; sys.path.insert(0,S+'model')
from realcity import load
N,R=load(); NM={int(float(r['place_id'])):r['nhb_city'] for r in csv.DictReader(open(S+'proxylab/nhb_cities.csv')) if r['place_id']}; NM.update({76:'Meerut',77:'Pimpri Chinchwad',78:'Kalyan Dombivali',79:'New Town Kolkata'})
MOM={i:round(100*(math.exp(R[k].iloc[-1]-R[k].iloc[-5])-1)) for i,k in NM.items() if k in R and R[k].iloc[-5]==R[k].iloc[-5]}      # every city to March 2026, so none gets a head start
stock={}; info={}
for r in csv.DictReader(open(S+'proxylab/panels_supply/supply_inventory_current_2026Q3.csv')):
    info[r['market']]=dict(now=num(r['quarters_to_sell']),own=num(r['qts_own_avg']),gap=num(r['qts_minus_own_avg']),ch2=num(r['qts_change_2y']),ls=num(r['launches_over_sales_2y']))
    for i in MK[r['market']]: stock[i]=(r['market'],num(r['qts_minus_own_avg']))
cars={int(r['id']):(num(r['growth_1y_pct']),num(r['growth_3y_pa_pct']),r['flag']) for r in csv.DictReader(open(S+'proxylab/movement_jobs/panels/cars75_now.csv'))}
rows=[]
for i,c in A.items():
    m=CY.get(str(i)); k=stock.get(i); v=cars.get(i); ok=v and not v[2]
    rows.append(dict(id=i,mom=MOM.get(i),stock=k[1] if k else None,mk=k[0] if k else '',car=v[0] if ok else None,car3=v[1] if ok else None))
def z(key,sign):
    x=[r[key] for r in rows if r[key] is not None]; a,s=st.mean(x),st.pstdev(x); 
    for r in rows: r['z_'+key]=None if r[key] is None else max(-2,min(2,sign*(r[key]-a)/s))
z('mom',1); z('stock',-1); z('car',1)
for r in rows:
    q=[r[k] for k in ('z_mom','z_stock','z_car') if r[k] is not None]; r['n']=len(q); r['lean']=round(sum(q)/len(q),2) if len(q)>=2 else None
L=sorted([r for r in rows if r['lean'] is not None],key=lambda r:-r['lean'])
for r in L: r['word']='Up' if r['lean']>=.45 else 'Down' if r['lean']<=-.45 else 'Neither'
for r in L: 
    for k in ('z_mom','z_stock','z_car'): r.pop(k)
json.dump(dict(rows=L,markets=info),open(O+'signals.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(L),'places read'); print('up',[A[r['id']]['name'] for r in L if r['word']=='Up']); print('down',[A[r['id']]['name'] for r in L if r['word']=='Down'])
