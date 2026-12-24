"""Change the workbook's inputs, recalculate, and compare every answer with the separate Python and the page's own code."""
import json, os, subprocess, sys, importlib.util, io, contextlib, shutil
from openpyxl import load_workbook
S='/tmp/claude-0/s/368265425706/scratchpad/'; W=S+'chk_excel/'; os.makedirs(W,exist_ok=True); X=S+'atlas/India property atlas.xlsx'
RC='/root/.claude/skills/synced/61e7f928-a97e-4742-9f5c-dbb41a92e173_f7a3ceb6-9592-406b-b023-aec03a8763bf/xlsx/scripts/recalc.py'
with contextlib.redirect_stdout(io.StringIO()):
    sp=importlib.util.spec_from_file_location('cd',S+'atlas/check_deal.py'); cd=importlib.util.module_from_spec(sp); os.chdir(S+'atlas'); sp.loader.exec_module(cd)
from scipy.stats import norm; from scipy.optimize import brentq
ids={c['name']:c['id'] for c in json.load(open('data/atlas.json'))['cities']}
deal=[dict(),dict(place='Greater Noida-Yamuna Expressway',price=65,rent=14000,disc=.1,yrs=4,buy=.07,uc='Yes',loan=.75,rate=.105),dict(place='Mumbai',price=240,rent=60000,yrs=22,age=0,buy=.07,loan=.5,h=.09,infl=.05,rg=.06),dict(place='Kota',price=40,rent=11000,disc=-.05,yrs=1,loan=.25)]
base=dict(place='Bengaluru',price=100,rent=33000,disc=0,yrs=10,buy=.076,uc='No',loan=0,rate=.0925,ly=20,tax=.312,h=.07,infl=.04,rg=.04,lost=.35,brk=.0118,cg=.13,age=.007)
rent=[dict(),dict(own='Yes',ltc=.6),dict(plot=2153,land=5000,built=6600,cost=2000,appr=3,build=18,delay=9,over=.25,ltc=.6,rate=.105,rent=96000,vac=.2,fill=8,opex=.1,landg=.01,rentg=.03)]
sell=[dict(),dict(ltc=0,units=7,months=30,price=7100),dict(own='Yes',units=3,months=8,over=.3,delay=11,appr=6,price=4900,rate=.15)]
live=[dict(),dict(place='Mumbai',price=240,rent=60000,yrs=22,loan=.5,inv=.051,buy=.063,again='No'),dict(place='Kolkata',price=60,rent=30000,yrs=4,loan=0,inv=.1,rg=.07,infl=.05)]
n=max(len(deal),len(rent),len(sell)); files=[]
for k in range(n):
    wb=load_workbook(X); d=wb['Deal check']; v={**base,**(deal[k] if k<len(deal) else {})}
    for i,q in enumerate(('place','price','rent','disc','yrs','buy','uc','loan','rate','ly','tax','h','infl','rg','lost','brk','cg','age'),4): d.cell(i,2).value=v[q]
    for name,L,keys in (('Build to rent',rent,('own','plot','land','duty','built','cost','over','soft','fixed','appr','build','delay','ltc','rate','rent','vac','fill','opex','muni','landg','rentg')),('Build to sell',sell,('own','plot','land','duty','built','cost','over','soft','fixed','appr','build','delay','ltc','rate','area','price','units','months'))):
        w=wb[name]; o=L[k] if k<len(L) else {}
        for i,q in enumerate(keys,4):
            if q in o: w.cell(i,2).value=o[q]
    if k<len(live):
        w=wb['Rent or buy']; o={'place':4,'price':5,'rent':6,'yrs':7,'loan':8,'rate':9,'inv':10,'buy':11,'own':12,'rg':13,'infl':14,'age':15,'again':16}
        for q,x in live[k].items(): w.cell(o[q],2).value=x
    f=W+f'c{k}.xlsx'; wb.save(f); files.append(f)
P=[subprocess.Popen(['python3',RC,f,'60'],stdout=subprocess.PIPE,text=True) for f in files[:2]]; out=[p.communicate()[0] for p in P]; P=[subprocess.Popen(['python3',RC,f,'60'],stdout=subprocess.PIPE,text=True) for f in files[2:]]; out+=[p.communicate()[0] for p in P]
bad=0; worst=0
def cmp(tag,a,b,tol):
    global bad,worst
    gap=abs(a-b); worst=max(worst,gap/tol); 
    if gap>tol: bad+=1; print('DIFF',tag,a,b)
for k,f in enumerate(files):
    assert json.loads(out[k])['total_errors']==0,out[k]
    wb=load_workbook(f,data_only=True); d=wb['Deal check']
    if k<len(deal):
        v={**base,**deal[k]}; cid=ids[v['place']]; kw=dict(age=v['age']*100,infl=v['infl']*100,tax=v['tax'],lost=v['lost'],rg=v['rg'],uc=v['uc']=='Yes',disc=v['disc'],loan=v['loan'],rate=v['rate']); go=lambda r:cd.irr(v['price']*1e5,v['rent'],v['buy']*100,v['yrs'],r,**kw); m,l,u=[cd.growth(cid,v['yrs'],z) for z in('mid','lo','hi')]
        for row,r in ((8,l),(9,m),(10,u)): cmp(f'deal {k} row {row}',d.cell(row,8).value*100,go(r),.002)
        lo_=next(z for z in (0,1,2,3,4,5,6,8) if go(z)>-55) if go(l)<v['h']*100 else l; need=brentq(lambda g:go(g)-v['h']*100,lo_,30); sd=(u-m)/1.2816 if need>m else (m-l)/1.2816; cmp(f'deal {k} needed',d['F14'].value*100,need,.002); cmp(f'deal {k} odds',d['F15'].value,round(100*(1-norm.cdf((need-m)/sd))),.6)
        for i,L in enumerate((0,.25,.5,.75)):
            for j,g in enumerate((0,.03,.05,.07,.1)):
                x=d.cell(21+i,6+j).value*100
                if x>-55: cmp(f'grid {k} {L} {g}',x,cd.irr(v['price']*1e5,v['rent'],v['buy']*100,v['yrs'],((1+g)/(1+v['infl'])-1)*100,**{**kw,'loan':L}),.003)
    # rent or buy, against the page's own code (itself checked against a second formula)
    v={**dict(place='Pune',price=100,rent=34000,yrs=10,loan=.75,rate=.0925,inv=.079,buy=.073,own=.0075,rg=.04,infl=.04,age=.007,again='Yes'),**(live[k] if k<len(live) else {})}; cid=ids[v['place']]; x={**{q:v[q] for q in('price','rent','yrs')},**{q:v[q]*100 for q in('loan','rate','inv','buy','own','rg','infl','age')},'again':v['again']=='Yes','move':3}; G=[cd.growth(cid,v['yrs'],z) for z in('lo','mid','hi')]
    j=json.loads(subprocess.run(['node','-e',f"const b=require('{S}atlas/site/live.js'),x={json.dumps(x)};console.log(JSON.stringify([...{json.dumps(G)}.map(g=>b.rbRun(x,g).now),b.rbNeed(x),b.rbRun(x,0).first,Object.values(b.ppRun({{bal:50,rate:9.25,yrs:15,spare:5,relief:'none',tax:31.2}}))]))"],capture_output=True,text=True,check=True).stdout)
    t=wb['Rent or buy']; P_=v['price']*1e5
    for row,q in zip((4,5,6),j[:3]): cmp(f'rent or buy {k} row {row}',t.cell(row,8).value/P_,q/P_,1e-6)
    cmp(f'rent or buy {k} needed',t['F9'].value*100,j[3],.002); cmp(f'rent or buy {k} first month',t['F12'].value,j[4],1); u_=j[5]; cmp('loan earns',t['F23'].value*100,u_[3],.001); cmp('loan months',t['F25'].value,u_[1],.01); cmp('loan saved',t['F26'].value,u_[2],50)
    print(k,'rent or buy',[round(t.cell(i,8).value/1e5,1) for i in(4,5,6)],'odds',t['F11'].value)
    cases=[]
    B0=dict(own=False,plot=1200,landRate=6000,duty=.076,built=3500,cost=2750,soft=.09,fixed=5e5,approval=4,build=15,delay=3,overrun=.10,ltc=0,rate=.10,rent=68000,vac=.08,letup=4,opex=.08,muni=.05,landG=.05,rentG=.05,tax=.312,bizTax=.3432); MAP=dict(land='landRate',over='overrun',appr='approval',fill='letup',landg='landG',rentg='rentG',area='saleable',months='saleM')
    S0=dict(own=False,plot=3600,landRate=4444.444444,duty=.075,built=11500,cost=2600,soft=.08,fixed=1.2e6,approval=2,build=18,delay=3,overrun=.10,ltc=.5,rate=.12,saleable=9200,price=5500,units=4,saleM=12,tax=.312,bizTax=.3432)
    for L,z in ((rent,B0),(sell,S0)): o=L[k] if k<len(L) else {}; cases.append({**z,**{MAP.get(a,a):(b=='Yes' if a=='own' else b) for a,b in o.items()}})
    r=json.loads(subprocess.run(['node','-e',f"const b=require('{S}atlas/site/builder.js'),c={json.dumps(cases)};const x=b.bcRent(c[0]),y=b.bcSell(c[1]);console.log(JSON.stringify([x.irr,x.peak,y.irr,y.peak,y.after,y.even]))"],capture_output=True,text=True,check=True).stdout)
    a,s=wb['Build to rent'],wb['Build to sell']; cmp(f'rent {k}',a['F4'].value*100,r[0],.003); cmp(f'rent peak {k}',a['F5'].value,r[1],50); cmp(f'sell {k}',s['F4'].value*100,r[2],.003); cmp(f'sell peak {k}',s['F5'].value,r[3],50); cmp(f'sell profit {k}',s['F6'].value,r[4],50); cmp(f'sell even {k}',s['F7'].value,r[5],.05)
    print(k,'deal',[round(d.cell(i,8).value*100,2) for i in(8,9,10)],'odds',d['F15'].value,'| rent',round(a['F4'].value*100,2),'| sell',round(s['F4'].value*100,2))
print('all answers match' if not bad else f'{bad} differences','| closest call',round(worst,2),'of the allowed gap')
