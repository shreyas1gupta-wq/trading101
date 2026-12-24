"""Add fund values (four-quarter averages, like the city index) and four-quarter consumer prices to the price history, for the time machine."""
import json, os, datetime as dt, statistics as st, csv
S='/tmp/claude-0/s/368265425706/scratchpad/'; H=json.load(open(S+'atlas/data/price-history.json')); CODE={'120716':'shares','105463':'gold','120792':'gilt'}
raw={k:{} for k in CODE.values()}
if os.path.isdir(S+'machine/dl'):
    for f in sorted(os.listdir(S+'machine/dl')):
        if not f.startswith('q_'): continue
        e=f[2:12]; best={}
        for l in open(S+'machine/dl/'+f,errors='ignore'):
            p=l.strip().split(';')
            if p[0] in CODE and len(p)>=8:
                try: d=dt.datetime.strptime(p[-1],'%d-%b-%Y').date(); v=float(p[-2])
                except ValueError: continue
                k=CODE[p[0]]
                if k not in best or d>best[k][0]: best[k]=(d,v)
        for k,(d,v) in best.items(): raw[k][e]=v
    csv.writer(open(S+'machine/funds.csv','w',newline='')).writerows([['date',*raw]]+[[e,*[raw[k].get(e,'') for k in raw]] for e in sorted(raw['gold'])])
else:                                                   # the pack carries only the quarter-end values
    for q in csv.DictReader(open(S+'machine/funds.csv')):
        for k in raw:
            if q[k]: raw[k][q['date']]=float(q[k])
last=None                       # the gold fund split its units 100 to 1 at some point: rejoin the series
for e in sorted(raw['gold']):
    v=raw['gold'][e]; f=1
    if last and v<last*.2: print('gold units split between',prev,'and',e,'factor',round(last/v)); 
    last=v; prev=e
out={}; ks=sorted(raw['gold']); fac=1; prev=None; g={}
for e in ks:
    v=raw['gold'][e]
    if prev and v*fac<prev*.2: fac*=100 if prev/(v*fac)>50 else 10
    g[e]=v*fac; prev=v*fac
raw['gold']=g; ends=[f"{q}-{30 if q[-2:] in('06','09') else 31}" for q in H['quarters']]
for k,d in raw.items():
    s=[d.get(e) for e in ends]; out[k]=[None if i<3 or any(x is None for x in s[i-3:i+1]) else round(sum(s[i-3:i+1])/4,3) for i in range(len(s))]; print(k,'missing',[e for e in ends if e not in d],'first',out[k][3],'last',out[k][-1],'a year',round(((out[k][-1]/out[k][3])**(4/(len(s)-4))-1)*100,1))
c={r['month']:r for r in csv.DictReader(open(S+'data/mospi_cpi_india_monthly.csv'))}; new={m:float(r['general_combined_2024base']) for m,r in c.items() if r['general_combined_2024base']}; old={m:float(r['general_combined_2012base']) for m,r in c.items() if r['general_combined_2012base']}
b=[m for m in new if m in old and m.startswith('2013')]; ratio=st.mean(new[m]/old[m] for m in b); full={**{m:old[m]*ratio for m in old if m not in new},**new}; ms=sorted(full)
def avg(q,n):
    i=ms.index(q); return round(st.mean(full[m] for m in ms[max(0,i-n+1):i+1]),3)
H['funds']=out; H['cpi4']=[avg(q,12) for q in H['quarters']]
json.dump(H,open(S+'atlas/data/price-history.json','w'),separators=(',',':')); print('cpi4',H['cpi4'][0],H['cpi4'][-1])
