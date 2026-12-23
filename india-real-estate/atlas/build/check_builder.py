"""Compare the page's building calculator with the routes team's Python on their three examples and 300 random projects."""
import json, random, subprocess, sys, io, contextlib, importlib.util, shutil, os
S = '/tmp/claude-0/s/368265425706/scratchpad/'
os.makedirs(S + 'chk_builder', exist_ok=True); shutil.copy(S + 'routes/small_building_model.py', S + 'chk_builder/sbm.py')
sys.path.insert(0, S + 'chk_builder')
with contextlib.redirect_stdout(io.StringIO()): import sbm
rnd = random.Random(7); T = []
def js(c, **o): return dict(own=False, plot=c['land_area'], landRate=c['land_rate'], duty=c['duty'], built=c['built_up'], cost=c['cost_sqft'], soft=c['soft_pct'], fixed=c['fixed_fees'], approval=c['approval_m'], build=c['build_m'], ltc=c['ltc'], rate=c['loan_rate'], tax=.312, bizTax=.3432, **o)
for base in ('BLR', 'LKO'):
    for n in range(75):
        c = dict(getattr(sbm, base))
        if n:
            for k in ('land_rate', 'built_up', 'cost_sqft', 'rent_month', 'fixed_fees'): c[k] *= rnd.uniform(.5, 1.8)
            c['ltc'] = rnd.choice([0, .3, .6, .8]); c['loan_rate'] = rnd.uniform(.08, .14); c['approval_m'] = rnd.randint(1, 12); c['build_m'] = rnd.randint(9, 30); c['leaseup_m'] = rnd.randint(1, 12)
        kw = dict(land_g=.06, rent_g=.05, overrun=.10, delay=3, vac=c['vacancy']) if not n else dict(land_g=rnd.uniform(-.02, .12), rent_g=rnd.uniform(.01, .08), overrun=rnd.uniform(0, .4), delay=rnd.randint(0, 14), vac=rnd.uniform(.02, .3))
        r = sbm.rental(c, **kw)
        T.append(dict(m='rent', c=js(c, rent=c['rent_month'], vac=kw['vac'], letup=c['leaseup_m'], opex=c['opex_pct'], muni=c['prop_tax_pct'], landG=kw['land_g'], rentG=kw['rent_g'], overrun=kw['overrun'], delay=kw['delay']), want=[None if r['irr_after_tax'] is None else r['irr_after_tax'] * 100, r['peak_equity'], r['exit_price']]))
for n in range(150):
    c = dict(sbm.HYD)
    if n:
        for k in ('land_rate', 'built_up', 'cost_sqft', 'sale_price', 'saleable'): c[k] *= rnd.uniform(.6, 1.6)
        c['ltc'] = rnd.choice([0, .3, .5, .7]); c['loan_rate'] = rnd.uniform(.09, .16); c['n_units'] = rnd.randint(1, 9)
    kw = dict(overrun=.10, delay=3, sale_m=12) if not n else dict(overrun=rnd.uniform(0, .4), delay=rnd.randint(0, 14), sale_m=rnd.randint(1, 36))
    r = sbm.sell(c, **kw)
    T.append(dict(m='sell', c=js(c, saleable=c['saleable'], price=c['sale_price'], units=c['n_units'], saleM=kw['sale_m'], overrun=kw['overrun'], delay=kw['delay']), want=[None if r['irr_after_tax'] is None else r['irr_after_tax'] * 100, r['peak_equity'], r['breakeven_price_sqft']]))
json.dump(T, open(S + 'chk_builder/cases.json', 'w'))
open(S + 'chk_builder/run.js', 'w').write("const b=require('" + S + "atlas/site/builder.js'),T=require('./cases.json');console.log(JSON.stringify(T.map(t=>{const r=t.m==='rent'?b.bcRent(t.c):b.bcSell(t.c);return[r.irr,r.peak,t.m==='rent'?r.worth:r.even]})))")
got = json.loads(subprocess.run(['node', S + 'chk_builder/run.js'], capture_output=True, text=True, check=True).stdout)
bad = 0; worst = 0
for t, g in zip(T, got):
    w = t['want']
    if (w[0] is None) != (g[0] is None): bad += 1; print('none mismatch', t['m'], w, g); continue
    if w[0] is not None: worst = max(worst, abs(w[0] - g[0]))
    if w[0] is not None and abs(w[0] - g[0]) > .005 or any(abs(a - b) > 1e-6 * abs(a) + .01 for a, b in zip(w[1:], g[1:])): bad += 1; print('diff', t['m'], w, g) if bad < 6 else None
print(len(T), 'projects compared, mismatches', bad, ', largest return gap', round(worst, 5), 'points')
print('first examples (Bengaluru, Lucknow, Hyderabad):', [round(got[i][0], 2) for i in (0, 75, 150)])
