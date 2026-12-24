"""How well can the next official releases be called? Simple rules, scored on every past quarter, first half fitted and second half tested."""
import sys,numpy as np,pandas as pd
S='/tmp/claude-0/s/368265425706/scratchpad/'; sys.path.insert(0,S+'model')
from realcity import load
def score(x,y,name):
    d=pd.DataFrame({'x':x,'y':y}).dropna(); h=len(d)//2; b=np.polyfit(d.x[:h],d.y[:h],1); e=d.y[h:]-(b[0]*d.x[h:]+b[1]); n=d.y[h:]-d.x[h:]; b2=np.polyfit(d.x,d.y,1); r=d.y-(b2[0]*d.x+b2[1])
    print(f"{name}: next = {b2[0]:.2f} x last + {b2[1]:.2f} | tested miss {abs(e).mean():.2f}, same-again rule {abs(n).mean():.2f} | 8 in 10 within {np.quantile(abs(r),.8):.2f} | cases {len(d)}"); return b2,float(np.quantile(abs(r),.8))
N,R=load(); g=(N-N.shift(4))*100
b,w=score(g.shift(1).stack().rename('x'),g.stack().rename('y'),'one city, one quarter on'); score(g.shift(4).stack(),g.stack(),'one city, four quarters on')
a=g.mean(axis=1); score(a.shift(1),a,'average of 50 cities, one quarter on'); print(a.round(1).tail(6).to_dict())
d=pd.read_csv(S+'data/rbi_hpi_first_prints.csv'); f=d.yoy_pct_first_print.astype(float); q=d.qoq_pct_first_print.astype(float); score(f.shift(1),f,'RBI all-India, first print, one quarter on'); new=f[d.base_of_first_print=='2022-23']; print('new base first prints',new.tolist(),'steps',new.diff().round(1).tolist(), 'q/q',q[d.base_of_first_print=='2022-23'].tolist())
