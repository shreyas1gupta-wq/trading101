"""Independent check of the time machine: pandas re-computation of picks, returns, edges and after-tax results, compared with machine.js run in node."""
import json, subprocess, numpy as np, pandas as pd
from scipy.optimize import brentq
S='/tmp/claude-0/s/368265425706/scratchpad/atlas/'; H=json.load(open(S+'data/price-history.json')); A={str(c['id']):c for c in json.load(open(S+'data/atlas.json'))['cities']}
q=pd.PeriodIndex(H['quarters'],freq='M').asfreq('Q'); assert list(q)==list(pd.period_range(q[0],q[-1],freq='Q')),'the quarters have a gap'; assert all(len(v)==len(q) for v in [*H['cities'].values(),H['cpi4'],*H['funds'].values()])
P=pd.DataFrame(H['cities'],dtype=float); C=pd.Series(H['cpi4']); n=len(P); grad=pd.Series({k:A[k]['grad'] for k in P}); pop=pd.Series({k:A[k]['pop'] or 0 for k in P})
def picks(rule,d,N):
    k=d-1
    if rule=='all': return list(P.columns[P.iloc[k].notna()&(P.iloc[k]>0)])
    if rule in('win1','win3','lose3'):
        q=4 if rule=='win1' else 12; g=(P.iloc[k]/P.iloc[k-q]-1).dropna(); asc=rule=='lose3'
    elif rule=='grad': g=grad.dropna().astype(float); asc=False
    elif rule=='peak':
        r=P.div(C,axis=0); g=(r.iloc[k]/r.iloc[:max(1,k-7)].max()-1).dropna(); asc=False
    elif rule=='turn':
        r=P.div(C,axis=0); a=r.iloc[k]/r.iloc[k-20]-1; b=r.iloc[k]/r.iloc[k-4]-1; g=b[(a>-.2)&(a<=.05)&(b>=.03)]; asc=False
    elif rule=='deep':
        r=P.div(C,axis=0); a=(r.iloc[k]/r.iloc[k-20]-1).dropna(); g=a[a<=-.2]; asc=True
    f=pd.DataFrame({'g':g,'p':pop.reindex(g.index)}).sort_values(['g','p'],ascending=[asc,False],kind='stable'); return list(f.index[:N])
def ret(ids,b,h): return (((P.iloc[b+4*h]/P.iloc[b])**(1/h)-1)*100).reindex(ids).dropna()
def home(p0,p1,h,y):
    cf=[-1.07]+[y/100*1.04**t*(1-.35)-y/100*1.04**t*.95*.7*.312 for t in range(h)]; s=p1/p0*(1-.0118)*(1-.007)**h; cf[h]+=s-max(0,s-1.07)*.13
    return brentq(lambda r:sum(x/(1+r)**t for t,x in enumerate(cf)),-.9,1.5)*100
need=dict(all=1,win1=5,win3=13,lose3=13,turn=21,deep=21,peak=9,grad=1); jobs=[(r,h,N) for r in need for h in(1,3,5,7,10) for N in(5,10)]
js="""const fs=require('fs');const src=fs.readFileSync(process.argv[1]+'site/machine.js','utf8');const H=JSON.parse(fs.readFileSync(process.argv[1]+'data/price-history.json'));const A=JSON.parse(fs.readFileSync(process.argv[1]+'data/atlas.json')).cities;const meta=Object.fromEntries(A.map(c=>[c.id,{name:c.name,pop:c.pop||0,grad:c.grad??null}]));
const f=new Function(src+';return{tmCore,tmHome,tmPaper}')();const K=f.tmCore(H,meta);const jobs=JSON.parse(process.argv[2]);console.log(JSON.stringify(jobs.map(([r,h,N])=>K.sweep(r,h,N,9).map(s=>{const x=K.one(r,s.d,h,N,9);return[s.d,s.e,s.r,s.a,x.P.map(p=>p[0]).sort(),x.P.length?f.tmHome(H.cities[x.P[0][0]][x.b],H.cities[x.P[0][0]][x.b+4*h],h,3):null,x.P.length?x.P[0][0]:null]}))))"""
out=json.loads(subprocess.run(['node','-e',js,S,json.dumps(jobs)],capture_output=True,text=True,check=True).stdout); worst=0; cnt=0; pickdiff=0; netw=0
for (r,h,N),L in zip(jobs,out):
    exp=[d for d in range(need[r],n-1-4-4*h+1)]; got=[x[0] for x in L]
    if r not in('turn','deep'): assert exp==got,(r,h,exp[:3],got[:3],len(exp),len(got))
    for d,e,rr,aa,ids,net,top in L:
        me=picks(r,d,N); b=d+4; x=ret(me,b,h); al=ret(list(P.columns),b,h); worst=max(worst,abs(x.mean()-rr),abs(al.mean()-aa)); cnt+=1
        if sorted(x.index)!=ids: pickdiff+=1
        if net is not None: netw=max(netw,abs(home(P[top].iloc[b],P[top].iloc[b+4*h],h,3)-net))
print('cases',cnt,'| largest gap in return',f'{worst:.2e}','| picks that differ',pickdiff,'| largest gap after tax',f'{netw:.2e}')
for (r,h,N),L in zip(jobs,out):
    if N==10 and h in(1,3,5,7) and L: print(f"{r:6} {h}y  edge {np.mean([x[1] for x in L]):+.2f}  won {sum(x[1]>0 for x in L)}/{len(L)}")
# the "how often did a home win" table, worked again from the raw series
js2="const fs=require('fs');const f=new Function(fs.readFileSync(process.argv[1]+'site/machine.js','utf8')+';return{tmWins}')();console.log(JSON.stringify(f.tmWins(JSON.parse(fs.readFileSync(process.argv[1]+'data/price-history.json')),3)))"
T=json.loads(subprocess.run(['node','-e',js2,S],capture_output=True,text=True,check=True).stdout); F={k:pd.Series(v,dtype=float) for k,v in H['funds'].items()}; tax=dict(gilt=.312,gold=.13,shares=.13); gap=0
for t in T:
    h=t['h']
    if h<7: continue
    r=[];c=dict(gilt=0,gold=0,shares=0,inf=0,seven=0)
    for b in range(3,n-4*h):
        fr={k:(((lambda g:g-tax[k]*max(0,g-1))(F[k][b+4*h]/F[k][b]))**(1/h)-1)*100 for k in F}; p=((C[b+4*h]/C[b])**(1/h)-1)*100
        for i in P:
            x,z=P[i][b],P[i][b+4*h]
            if not(x>0 and z>0): continue
            v=home(x,z,h,3); r.append(v); c['inf']+=v>p; c['seven']+=v>=7
            for k in F: c[k]+=v>fr[k]
    m=sorted(r)[len(r)//2]; gap=max(gap,abs(m-t['mid']),*[abs(c[k]/len(r)*100-t[k]) for k in c]); print('held',h,'homes',len(r),'middle',round(m,2),{k:round(v/len(r)*100) for k,v in c.items()})
print('largest gap in the table',f'{gap:.1e}')
