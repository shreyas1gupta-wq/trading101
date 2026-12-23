import pandas as pd, numpy as np, json, csv, re, os
S='/tmp/claude-0/s/368265425706/scratchpad/'
c=['gid','name','ascii','alt','lat','lon','fc','code','cc','cc2','a1','a2','a3','a4','pop','elev','dem','tz','mod']
g=pd.read_csv('gn/IN.txt',sep='\t',names=c,quoting=3,low_memory=False); air=g[g.code=='AIRP']; g=g[g.fc=='P'].copy(); g['na']=g.alt.fillna('').str.count(',')+1
P=list(csv.DictReader(open(S+'india/cities75.csv')))+list(csv.DictReader(open(S+'india/next25.csv'))); comp=json.load(open('compass.json')) if os.path.exists('compass.json') else {}
KNOWN={'10':['Whitefield','Koramangala','Yelahanka','Electronic City Phase I','Kengeri','Hebbal','Sarjapur'],'6':['Andheri','Borivli','Dharavi','Powai','Navi Mumbai','Thane','Kharghar','Colaba'],'11':['Gachibowli','Kukatpally','Secunderabad','Uppal Kalan','Shamshabad','Madhapur','Lal Bahadur Nagar'],'12':['Tambaram','Ambattur','Avadi','Porur','Velachery','Sholinganallur','Madhavaram']}
out={}
for p in P:
    la,lo=float(p['lat']),float(p['lon']); d=g[(abs(g.lat-la)<.235)&(abs(g.lon-lo)<.30)].copy(); d['x']=np.radians(d.lon-lo)*np.cos(np.radians(la))*6371; d['y']=np.radians(d.lat-la)*6371; d=d[np.hypot(d.x,d.y)<24]
    kn=KNOWN.get(p['id'],[]); d['score']=np.log10(d['pop']+200)+np.log2(d.na+1)*.55+d.ascii.isin(kn)*9; d=d.sort_values('score',ascending=False); pick=[]
    city=re.split(r'[-( ]',p['name'])[0].lower()
    for _,r in d.iterrows():
        n=r['ascii'].replace(' Phase I','').replace(' Kalan',''); 
        if len(n)>19 or (n.lower().startswith(city) and np.hypot(r.x,r.y)<6): continue
        if r.score<4.4 and len(pick)>=3: break
        if all(np.hypot(r.x-q[1],r.y-q[2])>5.2 and n!=q[0] for q in pick): pick.append((n,r.x,r.y))
        if len(pick)>=9: break
    a=air[(abs(air.lat-la)<.235)&(abs(air.lon-lo)<.30)&air.alt.fillna('').str.contains(r'\b[A-Z]{3}\b')]; A=[(round(50+np.radians(r.lon-lo)*np.cos(np.radians(la))*6371*2,1),round(50-np.radians(r.lat-la)*6371*2,1)) for _,r in a.iterrows()][:2]
    o=dict(l=[[n,round(50+x*2,1),round(50-y*2,1)] for n,x,y in pick],air=A)
    if p['id'] in comp: k=comp[p['id']]; o.update(top=k['top'],ts=k['top_share'],rings=[[r['r'],r['new'],r['filled']] for r in k['rings']],new=k['new_km2'],mo=k['median_old_km'],mn=k['median_new_km'],sec=[s['share'] for s in k['sectors']])
    out[p['id']]=o
json.dump(out,open(S+'atlas/data/inside.json','w'),ensure_ascii=False,separators=(',',':')); print(os.path.getsize(S+'atlas/data/inside.json')//1024,'KB')
for i in ('10','11','2','14','17','27','66','52'): print(i,[z[0] for z in out[i]['l']],'air',out[i]['air'])
