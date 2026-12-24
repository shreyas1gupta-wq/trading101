"""Turn finished research into atlas screens: routes, patterns, early signals, fair value. Applies each skeptic's corrections. Safe to rerun."""
import json, os, sys, re, csv
S = '/tmp/claude-0/s/368265425706/scratchpad/'; O = S + 'atlas/data/'
sys.path.insert(0, S)
from res import results

def safe(w):
    try: return results(w)
    except Exception: return {}

def fix(obj, corrections, a='wrong', b='right'):
    """Replace exact wrong words with the corrected ones; return the object and the ones that did not match."""
    text = json.dumps(obj, ensure_ascii=False); done, missed = 0, []
    for c in corrections or []:
        if not isinstance(c, dict): missed.append(c); continue
        x, y = c.get(a), c.get(b)
        if not isinstance(x, str) or not isinstance(y, str) or len(x) < 4: missed.append(c); continue
        x1, y1 = json.dumps(x, ensure_ascii=False)[1:-1], json.dumps(y, ensure_ascii=False)[1:-1]
        if x1 in text: text = text.replace(x1, y1); done += 1
        else: missed.append(c)
    return json.loads(text), done, missed

def put(name, obj): json.dump(obj, open(O + name, 'w'), ensure_ascii=False, separators=(',', ':'))

LF=json.load(open(S+'model/loan_facts.json')); Q7=LF['0.75']
LOAN=[("because a 75% loan needs prices to rise more than 5% a year",f"because with a 75% loan city prices must rise more than {int(Q7['own_back'])}% a year just to return your own money"),
 ("Keep the loan to about 40% of the price for a 10-year hold, and nearer 30% if you will pay tax on the gain. A 75% loan needs 5.4% a year before tax and 6.0% after the 12.5% tax on the gain. Only 17 and 12 of 50 cities managed that in the ten years to March 2026.",f"Keep the loan to about 40% of the price, or have none. With a 75% loan at {LF['rate']}%, city prices must rise about {Q7['own_back']}% a year just to return your own money, {Q7['match_inflation']}% to match inflation, and {Q7['beats_none']}% before borrowing beats not borrowing. The middle city managed 4.9% a year in the ten years to March 2026.")]
def one_loan_basis(x):
    """The library and the calculators used different loan rates. State the hurdles once, at today's rate, after rent, costs, tax and ageing."""
    t=json.dumps(x,ensure_ascii=False)
    for a,b in LOAN:
        assert t.count(a)==1,('loan text moved',a[:50],t.count(a)); t=t.replace(a,b)
    return json.loads(t)
report = []

# routes
r = safe('wf_a4ba9513-082'); m = r.get('routes:model'); k = r.get('routes:skeptic') or {}
if isinstance(m, dict) and m.get('routes'):
    sys.path.insert(0, S + 'atlas'); import routes_fix
    m, miss = routes_fix.apply(m); n = 17; print('routes text that did not match', miss)
    report.append(f"routes: {len(m['routes'])}, corrections applied {n}, to do by hand {len(miss)}")
    json.dump(miss, open(S + 'atlas/missed_routes.json', 'w'), ensure_ascii=False, indent=1)
    src = []
    for key, x in r.items():
        if isinstance(x, dict) and x.get('sources'): src += x['sources']
    seen = set(); src = [s for s in src if re.match('https?://', s.get('url', '')) and not (s['url'] in seen or seen.add(s['url']))]
    lev = [dict(l=('No loan' if not q['loan_pct'] else f"{q['loan_pct']:.0f}% borrowed"), lo=q['irr_low'], mid=q['irr_mid'], hi=q['irr_high'], loss=round(q['chance_loss']), n=q.get('note', '')) for q in m['leverage']]
    put('routes.json', dict(title='Every way to invest, on the same footing', lede=m['headline'], power=m['buying_power'], routes=m['routes'],
        leverage=dict(title='What a loan does to a flat', note='Same flat, held 10 years, after tax, with home loans at 8.5%. The line runs from the 1-in-10 bad case to the 1-in-10 good case; marks at 0 and at the 5% a bond pays.', rows=lev),
        sections=[dict(h='Working with a developer or landowner', p=m['partnership_maths']),
                  dict(h='Three sensible mixes', p=[f"{q['name']}: {q['mix']} Middle case {q['irr_mid']}% a year after tax, with {q['o7']} in 100 odds of 7% or more, {q['lo']}% in the bad case and {q['w']}% in the worst 1 in 100." for q in m['portfolio_ideas']]),
                  dict(h='Building it yourself: worked examples', p=m['building_calculator']['worked_examples']),
                  dict(h='What this table leaves out', p=m['left_out']), dict(h='Where this could be wrong', p=m['weak_points'], warn=True), dict(h='Every assumption, with its evidence', p=m['assumptions'], fold=True)],
        build=m['building_calculator'], sources=src[:120]))

# patterns
r = safe('wf_fa103cac-319'); m = r.get('patterns:editor'); k = r.get('patterns:skeptic') or {}
if isinstance(m, dict) and m.get('library'):
    m, n, miss = fix(m, k.get('corrections')); down = {d['id']: d for d in k.get('downgrades', [])}; dropped = list(m.get('dropped', []))
    lib = []
    for x in m['library']:
        d = down.get(x['id'])
        if d:
            to = d['to'].lower()
            if to in ('strong', 'moderate', 'weak'): x['strength'] = to
            elif 'drop' in to or 'remove' in to: dropped.append(f"{x['title']}: {d['why']}"); continue
        lib.append(x)
    # The editor used an index file whose terms bar storing it. These lines are redone from the housing bank's published reports, to March 2026.
    FACT = {('M1', 'odds'): '17 of 50 cities beat 5.4% a year over the ten years to March 2026, and 9 beat 6.9%. The middle city managed 4.9%. Every ten-year period ending since 2023 gives 15 to 17.',
        ('M1', 'india_adjusted_size'): 'Already Indian. Over 5 years the bar is higher: 6.8% a year to match inflation, met in 23 of 100 city cases. The middle city managed about 4% a year over five years.',
        ('C4', 'india_adjusted_size'): 'Since 2013, 44 of 50 cities had a real fall of 10% or more, but only 12 had one in money. The median worst fall was 18% real and 6% in money.',
        ('C5', 'india_adjusted_size'): 'Plan for a 25 to 30% real fall with the money price about flat. The national index fell 13% from 2019 to 2023 and is still about 9% below its peak. 21 of 50 cities have lost 20% or more at some time since 2013.',
        ('G4', 'india_adjusted_size'): '-0.4 a year for a stand-alone factory town, and +0.2 for a big mixed city. Bhiwadi is 45% below its old high after inflation. Indian factory pay has barely beaten inflation.',
        ('G1', 'india_adjusted_size'): "0.5 to 2% a year after inflation, centre 1% for the next 10 years. From 2013 to 2026 lenders' valuations only kept pace with inflation and the RBI's registered-price index beat it by 1.3% a year. Income per head grew over 4%.",
        ('T3', 'india_adjusted_size'): '+0.1 to +0.2 a year. Eight big Indian cities gained 0.3 a year from 2013 to early 2026 against -0.1 for the rest, too small to rely on.',
        ('M9', 'india_adjusted_size'): "Take 0 to 0.7 points a year off registered-price growth, a judgement. From 2014 to 2025 registered prices rose 0.9% a year after inflation and lenders' valuations fell 0.2%. Over the ten years to March 2026 the two agree at about 0.2%, so cash is not the whole story."}
    for x in lib:
        for (i, f), v in FACT.items():
            if x['id'] == i: x[f] = v
    m['headline'] = 'Time and price matter more than city choice in the next 10 years. Between two similar cities, lean to the one that was flat and has started to turn up, and stand back when a boom shows its first real fall. Keep the loan near 40% of the price, because a 75% loan needs prices to rise more than 5% a year. India as a whole is flat after inflation. But six cities are now in a boom, two of them far above their old highs, and loan rates are rising.'
    def sub(L, start, new):
        k = [i for i, z in enumerate(L) if z.startswith(start)]; assert len(k) == 1, (start, len(k)); L[k[0]] = new
    B, W = m['buyers_rules'], m['where_india_is_now']
    sub(B, 'Keep the loan to about 40%', 'Keep the loan to about 40% of the price for a 10-year hold, and nearer 30% if you will pay tax on the gain. A 75% loan needs 5.4% a year before tax and 6.0% after the 12.5% tax on the gain. Only 17 and 12 of 50 cities managed that in the ten years to March 2026.')
    sub(B, 'If rates rise 1 point', 'If rates rise 1 point within a year and the city is up 35% or more after inflation in 5 years, plan on zero real growth for 4 years. Today that means Gurugram, Greater Noida, Bhubaneswar, Faridabad, Noida and Bengaluru.')
    sub(W, 'The two official indices disagree', "The other official index, from lenders' valuations, has sped up: +9.6% in the year to September 2026, about 6% after inflation, with 48 of 50 cities up. Faridabad led with +34.3%, then came Bengaluru +23.4%, Chennai +13.4%, Kolkata +12.7%, Mumbai and Ahmedabad +9.1%, Pune +7.8%, Hyderabad +6.4% and Delhi +1.7% (National Housing Bank press release). It changed its base year recently, so treat the jump with care.")
    sub(W, 'Stage of 50 cities', 'Stage of 50 cities after inflation (ten to September 2026, the rest to March): 6 in a boom, 13 rising steadily, 8 turning up, 4 stalling, 18 flat or falling, and Howrah deep below its old high.')
    sub(W, 'Booms, five-year real rise', 'Booms, five-year rise after inflation: Gurugram 85%, Greater Noida 70%, Bhubaneswar 51%, Faridabad 50%, Noida 41%, Bengaluru 39%. Next in line: Chandigarh 28%, Ghaziabad 26%, Gandhinagar 25%.')
    sub(W, 'Danger zone', 'Danger zone, over 30% above the old high: Greater Noida (+50%) and Bhubaneswar (+39%). In between: Bengaluru (+26%), Gurugram (+17%) and Noida (+9%). Only back near the old high, which is far less of a warning: Faridabad (-3%).')
    sub(W, 'Turning up from flat', 'Turning up from flat, on this one index: Mumbai, New Town Kolkata, Ranchi, Kanpur, Nagpur, Pimpri-Chinchwad, Ludhiana and Mira Bhayander. Each still needs a second source. Still weak: Delhi, 49% below its 2013 high.')
    sub(W, 'No city yet meets', 'No city meets the first-fall rule yet. Gurugram is the one to watch: Knight Frank puts its yearly growth at 4% in the third quarter of 2026, down from 32% a year earlier.')
    sub(W, 'Cities up 35% or more', 'Cities up 35% or more after inflation in five years, so most exposed to rising rates: Gurugram, Greater Noida, Bhubaneswar, Faridabad, Noida and Bengaluru.')
    dropped = [z for z in dropped if '/tmp/' not in z and 'stage table' not in z]
    order = {'strong': 0, 'moderate': 1, 'weak': 2}; lib.sort(key=lambda x: order.get(x['strength'], 3))
    sys.path.insert(0, S + 'atlas'); import kind_words
    if kind_words.rule() and not any(x.startswith('See at least three alike flats') for x in m['buyers_rules']): m['buyers_rules'].insert(0, kind_words.rule())
    DEBT = (("Household debt is not a warning. It is 47.8% of GDP, up 3.5 points in five years, against 8 or more in past booms.", "Household debt is an early warning, not a confirmed one. It reached 49.2% of GDP in June 2026, up 8.5 points in five years, against 8 or more in past booms. But June 2021 was a low start: on year-end figures the rise to December 2025 was only 3.5 points."),
            ("About zero today. India's household debt rose 3.5 points of GDP in 5 years, and booms were 8 or more.", "About zero so far. India's household debt rose 3.5 points of GDP in the five years to December 2025, and booms were 8 or more. June 2026 shows 8.5 points from a low start, so check the December 2026 figure, due about June 2027."))
    t = json.dumps(m, ensure_ascii=False)
    for a, b in DEBT: assert t.count(a) == 1, (t.count(a), a[:60]); t = t.replace(a, b)
    m.clear(); m.update(json.loads(t))
    if kind_words.words() and not any(x.startswith('For rent, buy small') for x in m['buyers_rules']): m['buyers_rules'].append(kind_words.words())
    put('patterns.json', one_loan_basis(dict(title='Patterns that repeat, and what they mean in India', lede=m['headline'], rules=dict(h="A buyer's rules, each with a number", p=m['buyers_rules']), library=lib, now=m['where_india_is_now'], dropped=dropped)))
    json.dump(miss, open(S + 'atlas/missed_patterns.json', 'w'), ensure_ascii=False, indent=1)
    report.append(f"patterns: {len(lib)}, corrections applied {n}, to do by hand {len(miss)}, downgrades {len(down)}")

# early signals
r = safe('wf_b33e4a12-f90'); m = r.get('judge proxies')
if isinstance(m, dict) and m.get('final_list'):
    sys.path.insert(0, S + 'atlas'); import signals_fix
    put('proxies.json', signals_fix.page(m)); report.append(f"signals: {len(m['final_list'])}, tests {m['tests_counted']}")

# fair value: the model's own table, its tags, and the skeptic's changes
r = safe('wf_0f64de1b-12c'); m = r.get('value:model'); k = r.get('value:skeptic') or {}
if isinstance(m, dict) and m.get('cities'):
    num = lambda x: None if x in ('', None, 'nan') else float(x)
    F = {int(q['id']): q for q in csv.DictReader(open(S + 'value/model/city_values.csv'))}
    no = set(k.get('cannot_say') or []); tags = {t['id']: t['to'] for t in k.get('tag_changes') or []}; out = {}; m, n, miss = fix(m, k.get('corrections')); json.dump(miss, open(S + 'atlas/missed_value.json', 'w'), ensure_ascii=False, indent=1)
    for c in m['cities']:
        q = F[c['id']]; t = tags.get(c['id'], c['tag']); t = 'cannot say' if c['id'] in no else t
        out[c['id']] = dict(p=num(q['price_psf']), lo=num(q['fair_low']), mid=num(q['fair_mid']), hi=num(q['fair_high']), gap=c['gap_pct'], tag=t, conf=c['confidence'], why=c['why'], typ=num(q['gap_vs_typical_pct']), vs=q['tag_against_typical_place'], rt=[num(q[z]) for z in ('v_rent', 'v_income', 'v_cost', 'v_peers')], w=[num(q[z]) for z in ('w_rent', 'w_income', 'w_cost', 'w_peers')], y=num(q['gross_yield']), yq=q['yield_quality'][:1], reach=num(q['reach_pct']), own=num(q['own_past_gap_pct']), tilt=num(q['value_tilt_10y_pts_a_year']), live=num(q['fair_mid_if_you_live_in_it']))
    sys.path.insert(0, S + 'atlas'); import value_fix
    out = value_fix.apply(out)
    put('value.json', dict(cities=out, method=m['method'], national=m['national_view'], predicts=m['what_it_predicts'], gold=m['gold_and_equity_view'], cash=m['cash_adjustment'], weak=m['weak_points'], verdict=k.get('verdict', ''), safe=value_fix.SAFE))
    with open(S + 'value/model/city_values_final.csv', 'w') as f:
        w = csv.writer(f); w.writerow(['id', 'gap_pct', 'tag', 'confidence', 'tilt', 'y', 'yq', 'y_low', 'y_high'])
        for i, c in out.items(): w.writerow([i, '' if c['tag'] == 'cannot say' else c['gap'], c['tag'], c['conf'], '' if c['tilt'] is None else c['tilt'], '' if c['y'] is None else c['y'], c['yq'], *[('' if z is None else z) for z in (c.get('yr') or ['', ''])]])
        for i, (a, b, d, q) in value_fix.EXTRA.items(): w.writerow([i, '', 'cannot say', '', '', a, q, b, d])
    report.append(f"values: {len(out)}, cannot say {sum(c['tag'] == 'cannot say' for c in out.values())}, tag changes {len(tags)}, corrections {n}, by hand {len(miss)}")

print('\n'.join(report) or 'nothing finished yet')
