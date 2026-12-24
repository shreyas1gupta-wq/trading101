"""One flat in one city, or the same money over several? Same engine as the 10-year page, with the risk split into national, city and single-flat parts."""
import json, numpy as np
S='/tmp/claude-0/s/368265425706/scratchpad/'; T=json.load(open(S+'atlas/data/ten.json')); P=T['params']; ty=float(np.median([c['y'] for c in T['cities']])); buy=7.0
n=40000; rng=np.random.default_rng(4); CITY=2.45; lo=np.sqrt(P['sd_lo']**2-CITY**2); hi=np.sqrt(P['sd_hi']**2-CITY**2); N=P['years']
z=rng.standard_normal(n); nat=np.where(z<0,z*lo,z*hi); nat-=np.median(nat+rng.standard_normal(n)*CITY+rng.standard_normal(n)*P['sd_flat'])      # one flat in one city gets the middle price path, as in the engine
INF=P['infl']+P['infl_sd']*rng.standard_normal(n)
def flows(g,loan=0.):
    cost=1+buy/100+P['broker']; nom=(1+g/100)*(1+INF/100); sale=nom**N*(1-P['broker']); R=ty/100*(1+(P['rent_growth']+INF[:,None]-P['infl'])/100)**np.arange(N); F=np.zeros((len(g),N+1)); r=P['loan_rate']/1200; emi=loan*r/(1-(1+r)**-240) if loan else 0; bal=loan; F[:,0]=-(cost-loan)
    for t in range(1,N+1):
        pay=i0=0
        if loan:
            for _ in range(12): it=bal*r; bal-=emi-it; pay+=emi; i0+=it
        F[:,t]=R[:,t-1]*(1-P['lost'])-np.maximum(0,R[:,t-1]*.95*.7-i0)*P['tax']-pay
    F[:,N]+=sale-P['cgt']*np.maximum(0,sale-cost)-bal; return F
def irr(F):
    a=np.full(len(F),-.95); b=np.full(len(F),1.); t=np.arange(F.shape[1])
    for _ in range(26): m=(a+b)/2; v=(F/(1+m[:,None])**t).sum(1); a=np.where(v>0,m,a); b=np.where(v>0,b,m)
    return (a+b)/2*100
out=[]
for k in (1,2,3,5,10):
    for loan in (0,.5):
        F=sum(flows(P['real_mid']-P['age']+nat+rng.standard_normal(n)*CITY+rng.standard_normal(n)*P['sd_flat'],loan) for _ in range(k))/k; x=irr(F); q=np.percentile(x,[25,75])
        out.append(dict(k=k,loan=loan,bear=round(x[x<=q[0]].mean(),1),base=round(float(np.median(x)),1),bull=round(x[x>=q[1]].mean(),1),infl=round((x<INF).mean()*100),loss=round((x<0).mean()*100,1),seven=round((x>=7).mean()*100)))
        print(out[-1])
json.dump(out,open(S+'atlas/data/spread.json','w'))
