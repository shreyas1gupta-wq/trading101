import json,re,subprocess
from scipy.optimize import brentq
from scipy.stats import norm
M={c['id']:c for c in json.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/data/model.json'))['cities']}
def growth(cid,y,k):
    import math; f=M[cid]['f']; hs=[1,3,5,10,30]; k={'lo':'dlo','hi':'dhi'}.get(k,k); g=lambda h:f[str(h)][k]
    if y<=1: return g(1)
    for a,b in zip(hs,hs[1:]):
        if y<=b: w=(math.log(y)-math.log(a))/(math.log(b)-math.log(a)); return g(a)*(1-w)+g(b)*w
def irr(price,rent,buy,yrs,real,age=.7,infl=4,tax=.312,lost=.35,rg=.04,uc=False,disc=0,loan=0,rate=.085):
    cost=price*(1+buy/100+(.05 if uc else 0)+.0118); mkt=price/(1-disc); sale=mkt*((1+(real-age)/100)*(1+infl/100))**yrs*(1-.0118); L=price*loan
    flows=[-(cost-L)]; r=rate/12; emi=L*r/(1-(1+r)**-240) if L else 0; bal=L
    for t in range(1,yrs+1):
        R=rent*12*(1+rg)**(t-1); x=R*(1-lost); paid=0
        for m in range(12):
            if bal>1e-6: i=bal*r; p=min(bal,emi-i); bal-=p; x-=i+p; paid+=i
        x-=max(0,R*.95*.7-paid)*tax
        flows.append(x)
    flows[-1]+=sale-.13*max(0,sale-cost)-bal
    return brentq(lambda c:sum(f/(1+c)**t for t,f in enumerate(flows)),-.6,1.5)*100
def full(cid,price,rent,buy,yrs,h=7,**k):
    m,l,u=[growth(cid,yrs,z) for z in('mid','lo','hi')]; need=brentq(lambda g:irr(price,rent,buy,yrs,g,**k)-h,-6,14); sd=(u-m)/1.2816 if need>m else (m-l)/1.2816
    return dict(mid=round(irr(price,rent,buy,yrs,m,**k),1),lo=round(irr(price,rent,buy,yrs,l,**k),1),hi=round(irr(price,rent,buy,yrs,u,**k),1),odds=round(100*(1-norm.cdf((need-m)/sd))),need=round(((1+need/100)*1.04-1)*100,1))
print('A Bengaluru 1cr 33k 7.6% 10y',full(10,1e7,33000,7.6,10)); print('B Bengaluru 30y',full(10,1e7,33000,7.6,30)); print('C Bengaluru 10y under construction, 50% loan',full(10,1e7,33000,7.6,10,uc=True,loan=.5)); print('D 5y 10% cheaper',full(10,1e7,33000,7.6,5,disc=.10))
