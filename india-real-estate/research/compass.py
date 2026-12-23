import json, numpy as np, csv
S='/tmp/claude-0/s/368265425706/scratchpad/'; g=json.load(open(S+'india/raw/cities_growth_grids.json'))['cities']
N={x['id']:x['name'] for x in csv.DictReader(open(S+'india/cities75.csv'))}
ii,jj=np.mgrid[0:100,0:100]; dy=(49.5-ii)*.5; dx=(jj-49.5)*.5; R=np.hypot(dx,dy); A=(np.degrees(np.arctan2(dx,dy))+360)%360; D=((A+22.5)//45).astype(int)%8; nm=['N','NE','E','SE','S','SW','W','NW']
out={}
for i,v in g.items():
    G=np.array([list(r.ljust(100)[:100]) for r in v['rows']]); inn=G!=' '; old=np.isin(G,list('abc')); new=np.isin(G,list('de')); free=G=='.'; blocked=np.isin(G,list('ws'))
    sec=[]
    for d in range(8):
        m=(D==d)&inn; sec.append(dict(d=nm[d],new=int(new[m].sum()),old=int(old[m].sum()),free=int(free[m].sum()),blocked=round(float(blocked[m].mean()*100))))
    T=max(1,new.sum()); 
    for s in sec: s['share']=round(100*s['new']/T)
    ring=[(0,5),(5,10),(10,15),(15,25)]; rg=[dict(r=f'{a}-{b} km',new=round(100*new[(R>=a)&(R<b)].sum()/T),filled=round(100*(old|new)[(R>=a)&(R<b)&inn&~blocked].mean()) if ((R>=a)&(R<b)&inn&~blocked).any() else None) for a,b in ring]
    top=sorted(sec,key=lambda s:-s['share'])[:2]; med=round(float(np.median(R[new])),1) if new.any() else None
    out[i]=dict(sectors=sec,rings=rg,new_km2=round(new.sum()*.25),top=[t['d'] for t in top],top_share=sum(t['share'] for t in top),median_new_km=med,median_old_km=round(float(np.median(R[old])),1) if old.any() else None)
json.dump(out,open(S+'inside/compass.json','w'))
for i in ('10','11','9','6','2','53','12','14','18','17','29','21'): o=out[i]; print(N[i],'| new 2000-20 cells km2',o['new_km2'],'| heads',o['top'],f"{o['top_share']}% of new",'| rings',[(r['r'],r['new'],r['filled']) for r in o['rings']],'| typical distance old',o['median_old_km'],'new',o['median_new_km'])
