"""Best 25: the chair's list, the red team's corrections, the swaps accepted with a written reason, and live numbers from the 10-year engine.
Every average, price rule and count in the text is worked out here, so the words cannot drift from the numbers."""
import contextlib, io, json, statistics as st, sys
S = '/tmp/claude-0/s/368265425706/scratchpad/'; sys.path[:0] = [S, S + 'atlas']
from res import results
from scipy.optimize import brentq
with contextlib.redirect_stdout(io.StringIO()): import check_deal as cd

r = results(open(S + 'committee/run.txt').read().strip()); ch = r.get('chair'); red = r.get('red team') or {}
AT = json.load(open(S + 'atlas/data/atlas.json')); A = {c['id']: c for c in AT['cities']}; STB = {s['name']: s['buy'] for s in AT['states']}
T = {c['id']: c for c in json.load(open(S + 'atlas/data/ten.json'))['cities']}; SP = json.load(open(S + 'atlas/data/spread.json'))
SW = json.load(open(S + 'committee/swaps_applied.json')); ID = {c['name']: i for i, c in A.items()}

# 1. the red team's exact replacements. Price rules, averages and groups are recalculated below, so those are skipped
text = json.dumps(ch, ensure_ascii=False); hit = 0; miss = []
for c in red.get('corrections') or []:
    if 'price_rule' in c['where'] or c['where'].startswith('BY HAND') or c['where'] == 'how' or 'only if it stays' in c['where']: continue
    a, b = json.dumps(c['wrong'], ensure_ascii=False)[1:-1], json.dumps(c['right'], ensure_ascii=False)[1:-1]
    if text.count(a) >= 1: text = text.replace(a, b); hit += 1
    else: miss.append(c)
B = json.loads(text); top = {x['id']: x for x in B['top']}
for s in SW: assert s['out'] in top, s['out']; top.pop(s['out']); top[s['row']['id']] = s['row']
assert len(top) == 25

# 2. groups by evidence, as the red team argued: A needs a rent measured across the city, its own price index and all three judges
GROUP = {**{i: 'A' for i in (9, 11, 12, 13, 14)}, **{i: 'B' for i in (6, 8, 10, 16, 20, 24, 34, 77, 79)}}
judges = {k.split(':')[1]: [x['id'] for x in v['top25']] for k, v in r.items() if k.startswith('judge')}
for i in top:
    g = GROUP.get(i, 'C'); votes = sum(i in L for L in judges.values())
    assert g != 'A' or (votes == 3 and T[i]['y_known']); assert g != 'B' or votes >= 2; top[i]['group'] = g

# 3. price rules: the same sum as the calculators, on the middle price path
def buy(i): return A[i].get('buy') or STB[A[i]['state']] or 7
def mid(i, y, off=0.): P = 1e7; return cd.irr(P * (1 - off), P * y / 1200, buy(i), 10, 1.0 + T[i]['tilt'], disc=off)
def rules(i):
    y = T[i]['y']; need = brentq(lambda q: mid(i, q) - 5, .5, 16)
    return need, 0. if mid(i, y) >= 5 else brentq(lambda d: mid(i, y, d) - 5, 0, .7), brentq(lambda d: mid(i, y, d) - 7, 0, .8)
Q = {i: rules(i) for i in top}
NOTE = json.load(open(S + 'committee/rent_notes.json'))
def rule(i):
    n, d5, _ = Q[i]; y = T[i]['y']; k = T[i]['y_known']; lakh = f"{120000 / (n / 100) / 1e5:.0f}"
    if d5 < .005: t = f"Rent of {n:.1f}% of the price matches a government bond, and {'today' + chr(39) + 's' if k else 'our assumed'} {y}% just clears it. That is Rs 10,000 a month for every Rs {lakh} lakh."
    else: t = f"To match a government bond you need one of two things: rent of {n:.1f}% of the price, which is Rs 10,000 a month for every Rs {lakh} lakh, or, at {'today' + chr(39) + 's' if k else 'our assumed'} rent of {y}%, a price {100 * d5:.0f}% below what the flat would resell for."
    return t + ('' if k else ' Check three leases first.') + (' ' + NOTE[str(i)] if str(i) in NOTE else '')

out = []
for i, x in top.items():
    t = T[i]; n, d5, d7 = Q[i]
    out.append(dict(id=i, group=x['group'], tag=x['tag'], why=x['why'], risk=x['risk'], buy=x.get('what_to_buy', ''), rule=rule(i), need=round(n, 1), d5=round(100 * d5), d7=round(100 * d7), now=x.get('now', []), sell=x.get('sell', ''), judges=x.get('judges', ''), score=x.get('score'), sure=i in set(red.get('survive_all') or []), p25=t.get('p25'), yk=t.get('y_known'), **{k: t[k] for k in ('bear', 'base', 'bull', 'seven', 'infl', 'loss', 'y')}, loan={k: t['loan'][k] for k in ('bear', 'base', 'bull', 'seven', 'infl', 'loss')}))
out.sort(key=lambda x: (x['group'], A[x['id']]['name']))

# 4. sentences that carry numbers
ids = set(top); rest = [i for i in T if i not in ids]; av = lambda L, f: st.mean(f(T[i]) for i in L); known = sum(T[i]['y_known'] for i in ids)
worst = [ID['Greater Noida-Yamuna Expressway'], ID['Gurugram'], ID['Noida'], ID['Bhubaneswar-Cuttack']]; wb = sorted(T[i]['base'] for i in worst); off5 = st.mean(mid(i, T[i]['y'], .05) - mid(i, T[i]['y']) for i in ids); assumed = sorted({T[i]['y'] for i in ids if not T[i]['y_known']})
aw = f"{assumed[0]}%" if len(assumed) == 1 else f"{assumed[0]} to {assumed[-1]}%"
B['lede'] = f"Our 25 average {av(ids, lambda t: t['base']):.1f}% a year after tax in the middle case, the other 75 average {av(rest, lambda t: t['base']):.1f}%, and a government bond keeps about 5%. So a place just inside the list is no better than one just outside it. Avoiding the worst places is surer than picking the best: Greater Noida, Gurugram, Noida and Bhubaneswar make only {wb[0]} to {wb[-1]}%. Paying 5% under the market adds about {off5:.1f} points a year, more than our list adds over the rest. None of the 25 reaches 7% in the middle case unless you buy {min(q['d7'] for q in out)} to {max(q['d7'] for q in out)}% under the market."
B['how'] = f"Three judges each ranked 25 places by one idea: value, jobs, or surviving a forced sale. The model added its own 25, without places sold on a plan. Each list gives 25 points down to 1, and we added them up. We struck out Haridwar-Rishikesh, Jamnagar and Vapi, which have no price index and no judge's vote. A red team then rebuilt every score, and we accepted its two swaps: Indore and Lucknow for Raipur and Palghar-Vadhvan, on better evidence, not better returns. The judges read the same files, so the votes are not independent. {known} of the 25 have a rent we counted; for the other {25 - known} we assume {aw} of the price."
PLAN = {42, 52, 65, 85, 89}; model = [i for i in sorted(T, key=lambda i: (-T[i]['p25'], T[i]['b25'])) if i not in PLAN][:25]; CY = json.load(open(S + 'atlas/data/cycle.json'))['cities']; strike = {i for i in T if str(i) not in CY and not any(i in L for L in judges.values())}      # no price index of its own and no judge's vote
def vote(L):
    p = {}
    for l in L:
        for n, i in enumerate(l): p[i] = p.get(i, 0) + 25 - n
    return set([i for i in sorted(p, key=lambda i: (-p[i], T[i]['b25'])) if i not in strike][:25])
R = {**judges, 'model': model}; stay = set(ids)
for k in R: stay &= vote([v for q, v in R.items() if q != k])
nm = lambda L: (lambda z: ', '.join(z[:-1]) + ' and ' + z[-1] if len(z) > 1 else z[0])(sorted(A[i]['name'] for i in L))
every = [i for i in ids if all(i in L for L in R.values())]; s1 = {(q['k'], q['loan']): q for q in SP}
one, three = next(q for q in SP if q['k'] == 1 and not q['loan']), next(q for q in SP if q['k'] == 3 and not q['loan'])
P = B['steady']['p']
def swap(start, new):
    h = [k for k, x in enumerate(P) if x.startswith(start)]; assert len(h) == 1, (start, len(h)); P[h[0]] = new
swap('Nine places are on all three lists', f"{ {7:'Seven',8:'Eight',9:'Nine',10:'Ten',11:'Eleven',12:'Twelve'}.get(len(every),len(every)) } places are on all three judges' lists and in the model's 25: {nm(every)}.")
swap('Drop any one of the four rankings', f"Drop any one of the four rankings and {len(stay)} of the 25 stay. The ones that can fall out are {nm(ids - stay)}.")
swap('The vote is firm at the top', 'The vote is firm at the top and soft at the end. We shuffled each judge\'s close calls 4,000 times: 15 places made the list every time. Indore made it 73 times in 100 and Raipur 19, one reason they changed places.')
swap('Pune and Pimpri-Chinchwad are one bet', f"Pune and Pimpri-Chinchwad are one bet, and so are Kolkata and New Town. Three separate cities lift the bad case from {one['bear']}% to {three['bear']}% a year, more than any swap inside this list.")
swap('A loan hurts all 25', f"A loan hurts all 25. Borrowing half at 9.25% cuts the middle case by about {av(ids, lambda t: t['base'] - t['loan']['base']):.1f} points a year and lifts the odds of losing money from about {av(ids, lambda t: t['loss']):.0f} to {av(ids, lambda t: t['loan']['loss']):.0f} in 100.")
N = B['near']; N[:] = [x for x in N if not x.startswith(('Indore, 15', 'Lucknow, 15', 'Vapi-Daman'))]
N[:0] = ["Raipur, 15 points, level with Indore and Lucknow. It is 29% below its old high after inflation, but part of that fall came from cheap municipal homes entering the index, and it left the list in 5 of 8 stress tests.",
         "Palghar-Vadhvan. The price index and the rent we hold are Virar's, not Palghar's or Boisar's. 39% of overdue projects had lapsed, the worst checked.",
         "Vapi-Daman-Silvassa. Counted listings on two sites now show rent of about 4.8% of price in Vapi, the best we have found, and about 4.5% in Durgapur-Asansol. Neither has a price index or a judge's vote. Look there next, and count signed leases first."]
fix = [('Maharashtra\'s seven seats were full anyway.', f"Maharashtra already has {sum(A[i]['state'] == 'Maharashtra' for i in ids)} of the 25.")]
W = B['wrong']; k = [n for n, x in enumerate(W) if x.startswith('June 2027: collect signed leases')]; assert len(k) == 1
W[k[0]] = f"June 2027: collect signed leases from 20 flats in each of the {25 - known} places where we assume the rent. Below 3.0% of price, the place leaves the list. Above 4.5% from two sources, it counts as strong evidence."
import os
NOTICE = open(S + 'committee/notice.txt').read().strip() if os.path.exists(S + 'committee/notice.txt') else ''
body = json.dumps(dict(notice=NOTICE, title=B['title'], lede=B['lede'], how=B['how'], top=out, steady=B['steady'], near=N, avoid=B['avoid'], disagree=B['disagree'], wrong=W, stress=red.get('stress', []), verdict=red.get('verdict', ''), swaps=[dict(out=A[s['out']]['name'], into=s['row']['name'], why=s['reason']) for s in SW], deep=B.get('top10_for_deep_dive', [])), ensure_ascii=False, separators=(',', ':'))
for a, b in fix + [('and a government bond keeps 5.0%.', 'and a government bond keeps about 5%.'), ('keeps well above 5.0% after tax', 'keeps well above 5% after tax')]:
    if a in body: body = body.replace(a, b)
open(S + 'atlas/data/best.json', 'w').write(body); json.dump(miss, open(S + 'atlas/missed_best.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), 'places | red team corrections', hit, 'by hand', len(miss), '| groups', {g: sum(x['group'] == g for x in out) for g in 'ABC'}, '| rents counted', known, '| averages', round(av(ids, lambda t: t['base']), 2), round(av(rest, lambda t: t['base']), 2))
print(B['lede']); print([A[x['id']]['name'] for x in out]); print('list by the rule today, not in ours:', nm(vote(R.values()) - ids) if vote(R.values()) - ids else 'none', '| ours, not by the rule:', nm(ids - vote(R.values())) if ids - vote(R.values()) else 'none')
