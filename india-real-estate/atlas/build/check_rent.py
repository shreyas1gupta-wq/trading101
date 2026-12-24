"""Rent-or-buy and pay-off-a-loan, worked a second way. The page steps month by month with two pots. Here one formula gives the gap:
sale money left, less the future value of everything the buyer paid beyond the renter. The loan uses the closed annuity formula."""
import json, random, subprocess, os
import numpy as np
from scipy.optimize import brentq
random.seed(7); H=os.path.dirname(os.path.abspath(__file__))
def gap(x,g):
    P=x['price']*1e5; F=x['buy']/100+.0118; L=P*x['loan']/100; N=x['yrs']*12; r=x['rate']/1200; i=(1+x['inv']/100)**(1/12)-1; E=L*r/(1-(1+r)**-240) if L else 0
    m=np.arange(1,N+1); up=(1+x['rg']/100)**((m-1)//12); pay=np.where(m<=240,E,0); net=pay+(P*x['own']/1200-x['rent']*(1+x['move']/100))*up
    left=L*(1+r)**min(N,240)-E*((1+r)**min(N,240)-1)/r if L else 0; left=0 if N>=240 else left
    sale=P*(((1+(g-x['age'])/100)*(1+x['infl']/100))**x['yrs'])*(1-.0118); tax=0 if x['again'] else .13*max(0,sale-P*(1+F))
    return sale-tax-left-(P*(1+F)-L)*(1+i)**N-float((net*(1+i)**(N-m)).sum()), pay[0]+P*x['own']/1200
def pp(p):
    B=p['bal']*1e5; S=min(p['spare']*1e5,B); r=p['rate']/1200; n=p['yrs']*12; E=B*r/(1-(1+r)**-n); b=B-S; paid=0; k=0
    while b>1e-6:                                                                      # pay it down month by month
        it=b*r; q=min(E,b+it); b=b+it-q; paid+=q; k+=q/E
    full=E*n-B; now=paid-(B-S); e=((1+r)**12-1)*100; return dict(emi=E,saved=full-now,earn=e*(1-p['tax']/100) if p['relief']=='full' else e,months=n-k)
C=[]
for _ in range(300):
    pr=random.choice([30,60,100,250,800]); C.append(dict(x=dict(price=pr,rent=round(pr*1e5*random.uniform(.015,.07)/12),yrs=random.choice([1,3,7,10,15,20,25,30]),loan=random.choice([0,20,50,75,80]),rate=random.uniform(7,12),buy=random.uniform(3,12),inv=random.uniform(2,11),own=random.uniform(.2,1.5),rg=random.uniform(0,8),infl=random.uniform(2,7),age=random.uniform(0,1.5),again=random.random()<.5,move=3),g=random.uniform(-4,6)))
for _ in range(60): b=random.uniform(5,300); C.append(dict(pp=dict(bal=b,rate=random.uniform(7,13),yrs=random.randint(2,29),spare=b*random.uniform(.02,1.1),relief=random.choice(['none','full']),tax=31.2)))
J=json.loads(subprocess.run(['node',H+'/read_rent.js'],input=json.dumps(C),capture_output=True,text=True,check=True,cwd=H).stdout); worst=0; tie=0; loan=0
for c,j in zip(C,J):
    if 'pp' in c:
        q=pp(c['pp']); loan=max(loan,abs(q['saved']-j['saved'])/(c['pp']['bal']*1e5),abs(q['earn']-j['earn'])/100); assert abs(q['months']-j['months'])<1.001,(c,q,j); continue
    x=c['x']; g,f=gap(x,c['g']); P=x['price']*1e5; worst=max(worst,abs(g-j['gap'])/P,abs(f-j['first'])/P)
    n=brentq(lambda z: gap(x,z)[0],-25,40) if gap(x,-25)[0]*gap(x,40)[0]<0 else None
    if n is not None: tie=max(tie,abs(n-j['need']))
    if x['price']*.021<j['price']<x['price']*5.9: tie=max(tie,abs(gap({**x,'price':j['price']},c['g'])[0])/P)
    if 1<j['rent']<P*.0299: tie=max(tie,abs(gap({**x,'rent':j['rent']},c['g'])[0])/P)
print(f'300 homes and 60 loans: largest gap {worst:.1e} of the price, at the tie points {tie:.1e}, on loans {loan:.1e}')
assert worst<1e-9 and tie<1e-5 and loan<2e-2
print('rent or buy agrees')
