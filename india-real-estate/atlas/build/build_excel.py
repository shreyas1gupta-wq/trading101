"""Excel copy of the atlas: every table, plus a deal calculator and two building calculators with live formulas."""
import json, os, re, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import ColorScaleRule
S = '/tmp/claude-0/s/368265425706/scratchpad/'; D = S + 'atlas/data/'
OUT = sys.argv[1] if len(sys.argv) > 1 else S + 'atlas/India property atlas.xlsx'
def J(f):
    try: return json.load(open(D + f))
    except FileNotFoundError: return None
A, M, T, CY, W, P, LO, V, B, R, SP, FU = (J(f) for f in ('atlas.json', 'model.json', 'ten.json', 'cycle.json', 'works.json', 'patterns.json', 'localities.json', 'value.json', 'best.json', 'routes.json', 'state-pages.json', 'futures.json'))
CPG = {p['id']: p for p in J('city-pages.json')}; SPG = {p['state']: p for p in SP}; C = {c['id']: c for c in A['cities']}; MM = {c['id']: c for c in M['cities']}; TT = {c['id']: c for c in T['cities']}
IDS = sorted(C, key=lambda i: C[i]['name']); N = len(IDS)
F = 'Arial'; f = lambda **k: Font(name=F, size=k.pop('size', 10), **k)
INK, HEAD, YEL, PALE = '0B1C26', PatternFill('solid', fgColor='0B1C26'), PatternFill('solid', fgColor='FFFF00'), PatternFill('solid', fgColor='E8F4FA')
BLUE, BLACK, GREEN = '0000FF', '000000', '008000'; line = Border(bottom=Side(style='thin', color='CDDEE6'))
INR = '[>=10000000]##\\,##\\,##\\,##0;[>=100000]##\\,##\\,##0;##,##0'; FLOW = '#,##0;(#,##0);-'; PCT = '0.0%'; X1 = '0.0;-0.0;0.0'
wb = Workbook(); wb.remove(wb.active)
def IR(r, g=0.05, b=-0.3): return f'IFERROR(IF(IRR({r},{g})>-0.95,IRR({r},{g}),IRR({r},{b})),IFERROR(IRR({r},{b}),-0.99))'   # two starting points: near a wipe-out one can jump to a false root
def rs(t): return re.sub(r'\bRs\.?\s?', '₹', t) if isinstance(t, str) else t
def sheet(name, widths):
    w = wb.create_sheet(name); w.sheet_view.showGridLines = False
    for i, x in enumerate(widths, 1): w.column_dimensions[L(i)].width = x
    return w
def head(w, r, cells, c0=1):
    for i, t in enumerate(cells):
        c = w.cell(r, c0 + i, t); c.font = f(bold=True, color='FFFFFF'); c.fill = HEAD; c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='left' if i == 0 else 'center')
def title(w, t, sub=''):
    w['A1'] = t; w['A1'].font = f(bold=True, size=16); w['A2'] = sub; w['A2'].font = f(color='555555'); w.row_dimensions[1].height = 24
def table(name, ttl, sub, cols, rows, freeze='B5', scale=()):
    """cols: (heading, width, number format or None)"""
    w = sheet(name, [c[1] for c in cols]); title(w, ttl, sub); head(w, 4, [c[0] for c in cols]); w.row_dimensions[4].height = 46
    for i, row in enumerate(rows, 5):
        for j, v in enumerate(row, 1):
            if isinstance(v, str) and v.startswith('http'): c = w.cell(i, j, 'Source'); c.hyperlink = v[:2000]; c.font = f(color='0563C1', underline='single')
            else: c = w.cell(i, j, rs(v)); c.font = f(bold=(j == 1))
            if cols[j - 1][2]: c.number_format = cols[j - 1][2]
            c.alignment = Alignment(wrap_text=cols[j - 1][1] >= 34, vertical='top'); c.border = line
    w.freeze_panes = freeze; w.auto_filter.ref = f'A4:{L(len(cols))}{4 + max(1, len(rows))}'
    for k, up in scale:
        a = f'{L(k)}5:{L(k)}{4 + len(rows)}'; w.conditional_formatting.add(a, ColorScaleRule(start_type='percentile', start_value=5, start_color='F4B8AE' if up else '9CC7E3', mid_type='percentile', mid_value=50, mid_color='FFFFFF', end_type='percentile', end_value=95, end_color='9CC7E3' if up else 'F4B8AE'))
    return w

# read me
w = sheet('Read me', [30, 110]); title(w, 'India property atlas: Excel copy', f'Built {A["built"]} from public data and research. Estimates are odds and ranges, not advice.')
rows = [('How to use it', 'Yellow cells with blue text on the four calculator sheets are yours to change. Black cells are formulas. Green cells pull from another sheet. Nothing needs macros.'),
        ('Example already filled in', 'Deal check starts with a ₹1 crore flat in Bengaluru let at ₹33,000 a month. Build to rent starts with a 30 by 40 ft Bengaluru site. Build to sell starts with a 400 sq yd Hyderabad plot.'),
        ('Deal check', 'What a flat returns after rent, costs and tax, in a bad, middle and good case, with your odds of reaching the return you want and a table of what a loan does.'),
        ('Rent or buy', 'Who ends up richer after the years you stay, the odds, and what paying off a home loan early earns.'),
        ('Build to rent, Build to sell', 'Month-by-month cash flows for buying a plot, building, and then letting for ten years or selling the floors.'),
        ('Places', f'{N} cities and corridors: estimates, price cycle, jobs, money, prices, land, heat, air and water. Blank means no trustworthy figure.'),
        ('10-year cases', 'Bear, base and bull after-tax returns for a flat in each place, with and without a loan. Bear and bull are the average of the worst and best quarter of 6,000 simulated outcomes.'),
        ('Growth', 'The price-growth ranges behind the deal calculator, after inflation, at 1, 3, 5, 10 and 30 years.'),
        ('States, Works, Localities, Patterns', 'All 36 states and territories; every dated project with our chance of it opening on time; areas inside the big cities; the pattern library with its Indian adjustment.'),
        ('Stress tests', 'The best 25 worked out again ten ways.'),
        ('Odds, Model contest, Area clues', 'The curve of outcomes for 100 places over 5, 10 and 30 years; which of 11 models worked; and 25 clues about areas inside a city.'),
        ('Triggers, Trigger board, Failed ideas', 'What has moved prices, how sure we are, what has fired in each place today, and what failed the tests.'),
        ('Street and flat', 'What floor, facing, furniture, roads, metro, parks and distance from the centre add to price and to rent.'),
        ('Before you pay, Tax rules, State checks', 'The steps from first visit to sale, the tax at each one, and what to check in each state.'),
        ('Rent for the price, Rent by area, Market now', 'What a flat earns against what it costs in every place and in several hundred areas, and the national readings against their own history.'),
        ('Fair value, REITs, Developers', 'What a new flat asks against what it is worth to hold; the six REITs with what their price assumes; 20 listed developers and what they plan to launch.'),
        ('Calendar, Signals', '75 dates to March 2028 that could move prices, and what the two early signals say for the next one or two years.'),
        ('Since 1990, Price index', 'The longest price pairs we found, and the quarterly city index with share, gold and bond funds beside it.'),
        ('Where numbers come from', 'The Sources sheet lists what each column means, its date, its source and its licence. Vendor prices are for your own use: do not pass this file on without checking the licence column.'),
        ('What to distrust', "Official city indices are lenders' valuations averaged over four quarters, so turns show late. The last census was 2011. Flat prices from different firms use different areas. Rent is counted in about half of the places and thin or assumed in the rest: see the sheet Rent for the price.")]
for i, (a, b) in enumerate(rows, 4):
    w.cell(i, 1, a).font = f(bold=True); c = w.cell(i, 2, b); c.font = f(); c.alignment = Alignment(wrap_text=True, vertical='top'); w.cell(i, 1).alignment = Alignment(vertical='top', wrap_text=True); w.row_dimensions[i].height = 15 * (1 + len(b) // 115)

# deal check
d = sheet('Deal check', [38, 18, 42, 3, 46, 16, 16, 16, 16, 16]); title(d, 'Test a deal', 'Change the yellow cells. Everything else is worked out.')
head(d, 3, ['Your deal', '', 'Note']); IN = [('Place', 'Bengaluru', None, 'Pick from the list'), ('Price, ₹ lakh', 100, '#,##0', ''), ('Rent, ₹ a month', 33000, '#,##0', 'What it would let for today'), ('Cheaper than the going rate by', 0, PCT, 'Minus if you are paying over the odds'), ('Years held', 10, '0', 'Whole years, 1 to 30'), ('Duty and fees on buying', .076, PCT, 'STATE'), ('Under construction?', 'No', None, 'Yes adds 5% GST'), ('Loan, share of price', 0, '0%', ''), ('Loan rate', .085, '0.00%', 'Home-loan rate, December 2026'), ('Loan years', 20, '0', ''), ('Income tax rate', .312, PCT, 'Top slab with cess, no surcharge'), ('Return you want', .07, PCT, 'A year, after tax'), ('Inflation', .04, PCT, 'Average of the last three years'), ('Rent growth', .04, PCT, 'A year'), ('Rent lost to upkeep and empty months', .35, '0%', 'Includes property tax'), ('Brokerage each way', .0118, '0.00%', '1% plus GST'), ('Tax on the gain', .13, PCT, '12.5% plus cess'), ('Ageing: behind the city, a year', .007, PCT, 'Our estimate. Use 0 for land')]
K = {}
for i, (a, v, nf, note) in enumerate(IN, 4):
    d.cell(i, 1, a).font = f(); c = d.cell(i, 2, v); c.font = f(color=BLUE, bold=True); c.fill = YEL; c.alignment = Alignment(horizontal='right');
    if nf: c.number_format = nf
    n = d.cell(i, 3, note); n.font = f(color='555555'); n.alignment = Alignment(indent=1, vertical='center'); d.cell(i, 1).alignment = Alignment(vertical='center'); K[a] = f"'Deal check'!$B${i}";
    if note == 'STATE': n.value = f'="Usual here: "&IFERROR(TEXT(INDEX(Growth!$Q$5:$Q${4+N},MATCH($B$4,Growth!$A$5:$A${4+N},0)),"0.0%"),"not found")'; n.font = f(color=GREEN)
dv = DataValidation(type='list', formula1=f'=Places!$A$5:$A${4+N}', allow_blank=False); d.add_data_validation(dv); dv.add('B4'); dv = DataValidation(type='list', formula1='"Yes,No"'); d.add_data_validation(dv); dv.add('B10')
pr, rent, disc, yrs, buy, uc, ln, lr, ly, tax, hur, infl, rg, lost, brk, cg, age = (K[x[0]] for x in IN[1:]); place = K['Place']
# growth sheet: place, then lo/mid/hi at each horizon
H = [1, 3, 5, 10, 30]; g = sheet('Growth', [30] + [10] * 15); title(g, 'Price growth after inflation, a year', 'Middle and the range that should hold about 8 times in 10. The deal calculator reads this sheet and slides between horizons.')
head(g, 4, ['Place'] + [f'{h} y {k}' for h in H for k in ('low', 'middle', 'high')] + ['Duty and fees']); g.freeze_panes = 'B5'; g.column_dimensions['Q'].width = 12
for i, c in enumerate(IDS, 5):
    g.cell(i, 1, C[c]['name']).font = f(bold=True)
    for j, (h, k) in enumerate([(h, k) for h in H for k in ('lo', 'mid', 'hi')], 2): z = g.cell(i, j, MM[c]['f'][str(h)][{'lo': 'dlo', 'hi': 'dhi'}.get(k, k)] / 100); z.number_format = '0.0%;-0.0%;0.0%'; z.font = f(color=BLUE)
    z = g.cell(i, 17, (C[c].get('buy') or 7) / 100); z.number_format = '0.0%'; z.font = f(color=BLUE)
# flows
q = sheet('Deal flows', [8] + [15] * 14); title(q, 'Year by year', 'Feeds Deal check. Loan columns are per ₹1 borrowed, paid monthly.')
q['A4'] = 'Horizon step'; q['B4'] = f'=MATCH({yrs},{{1,3,5,10,30}},1)'; q['C4'] = 'From, years'; q['D4'] = '=INDEX({1,3,5,10,30},B4)'; q['E4'] = 'To, years'; q['F4'] = '=INDEX({1,3,5,10,30},MIN(5,B4+1))'; q['G4'] = 'Weight'; q['H4'] = f'=IF(F4=D4,0,(LN({yrs})-LN(D4))/(LN(F4)-LN(D4)))'; q['I4'] = 'Row in Growth'; q['J4'] = f'=MATCH({place},Growth!$A$5:$A${4+N},0)'
q['A5'] = 'Monthly rate'; q['B5'] = f'={lr}/12'; q['C5'] = 'Payment per ₹1'; q['D5'] = f'=IF(B5=0,1/({ly}*12),B5/(1-(1+B5)^(-{ly}*12)))'; q['E5'] = 'Total cost, ₹'; q['F5'] = f'={pr}*100000*(1+{buy}+IF({uc}="Yes",0.05,0)+{brk})'; q['G5'] = 'Loan, ₹'; q['H5'] = f'={pr}*100000*{ln}'; q['I5'] = 'Going rate, ₹'; q['J5'] = f'={pr}*100000/(1-{disc})'
for r_ in (4, 5):
    for c_ in range(1, 11): q.cell(r_, c_).font = f(color='555555') if c_ % 2 else f()
q['H4'].number_format = '0.00'; q['D5'].number_format = '0.000000'; q['B5'].number_format = '0.0000%'
for c_ in ('F5', 'H5', 'J5'): q[c_].number_format = INR
head(q, 7, ['Year', 'Rent, ₹', 'Rent kept, ₹', 'Balance per ₹1', 'Paid per ₹1', 'Interest per ₹1', 'Tax on rent, ₹', 'Before sale, ₹', 'Sale, bad', 'Sale, middle', 'Sale, good', 'Total, bad', 'Total, middle', 'Total, good']); q.row_dimensions[7].height = 30
for t in range(31):
    r = 8 + t; q.cell(r, 1, t); on = f'AND(A{r}>=1,A{r}<={yrs})'
    q[f'B{r}'] = f'=IF({on},{rent}*12*(1+{rg})^(A{r}-1),0)'; q[f'C{r}'] = f'=B{r}*(1-{lost})'
    q[f'D{r}'] = 1 if not t else f'=IF(A{r}<={yrs},MAX(0,(1+$B$5)^(12*A{r})-$D$5*IF($B$5=0,12*A{r},((1+$B$5)^(12*A{r})-1)/$B$5)),0)'
    q[f'E{r}'] = 0 if not t else f'=IF(AND({on},A{r}<={ly}),12*$D$5,0)'; q[f'F{r}'] = 0 if not t else f'=IF({on},E{r}-(D{r-1}-D{r}),0)'
    q[f'G{r}'] = f'=MAX(0,B{r}*0.95*0.7-$H$5*F{r})*{tax}'; q[f'H{r}'] = '=-(F5-H5)' if not t else f'=C{r}-G{r}-$H$5*E{r}'
    for a_, k in (('I', 8), ('J', 9), ('K', 10)):
        b_ = chr(ord(a_) + 3); real = f"'Deal check'!$F${k}"; gross = f'$J$5*((1+{real}-{age})*(1+{infl}))^{yrs}*(1-{brk})'
        q[f'{a_}{r}'] = f'=IF(A{r}={yrs},{gross}-{cg}*MAX(0,{gross}-$F$5)-$H$5*D{r},0)'; q[f'{b_}{r}'] = f'=H{r}+{a_}{r}'
    for c_ in range(1, 15): q.cell(r, c_).font = f(); q.cell(r, c_).number_format = '0' if c_ == 1 else ('0.0000' if c_ in (4, 5, 6) else FLOW)
q.freeze_panes = 'B8'
gl = lambda k: f'INDEX(Growth!$B$5:$P${4+N},\'Deal flows\'!$J$4,3*(\'Deal flows\'!$B$4-1)+{k})*(1-\'Deal flows\'!$H$4)+INDEX(Growth!$B$5:$P${4+N},\'Deal flows\'!$J$4,3*(MIN(5,\'Deal flows\'!$B$4+1)-1)+{k})*\'Deal flows\'!$H$4'
head(d, 3, ['Answer', 'Result'], 5)
ans = [("Cash needed on day one, ₹", "='Deal flows'!F5-'Deal flows'!H5", INR), ('Rent yield before costs', f'={rent}*12/({pr}*100000)', PCT)]
for i, (a, v, nf) in enumerate(ans, 4): d.cell(i, 5, a).font = f(); c = d.cell(i, 6, v); c.number_format = nf; c.font = f(bold=True)
head(d, 7, ['Case', 'City prices after inflation', 'City prices in money', 'Return a year after tax'], 5); d.row_dimensions[7].height = 30
for i, (a, k, col) in enumerate((('Bad (1 in 10 worse)', 1, 'L'), ('Middle', 2, 'M'), ('Good (1 in 10 better)', 3, 'N')), 8):
    d.cell(i, 5, a).font = f(bold=(k == 2)); c = d.cell(i, 6, '=' + gl(k)); c.number_format = '0.0%;-0.0%;0.0%'; c.font = f(color=GREEN); c = d.cell(i, 7, f'=(1+F{i})*(1+{infl})-1'); c.number_format = '0.0%;-0.0%;0.0%'; c.font = f(); c = d.cell(i, 8, '=' + IR(f"'Deal flows'!{col}8:{col}38")); c.number_format = '0.0%;-0.0%;0.0%'; c.font = f(bold=True); c.fill = PALE
d['E12'] = 'Sale proceeds needed for your return, ₹'; d['F12'] = f"=-NPV({hur},'Deal flows'!H9:H38)*(1+{hur})^{yrs}-'Deal flows'!H8*(1+{hur})^{yrs}+'Deal flows'!H5*INDEX('Deal flows'!D8:D38,{yrs}+1)"
d['E13'] = 'City price growth a year needed, in money'; d['F13'] = f"=((1+((IF(F12<='Deal flows'!F5,F12,(F12-{cg}*'Deal flows'!F5)/(1-{cg}))/(1-{brk}))/'Deal flows'!J5)^(1/{yrs})-1)/(1+{infl})+{age})*(1+{infl})-1"
d['E14'] = 'Same, after inflation'; d['F14'] = f'=(1+F13)/(1+{infl})-1'
d['E15'] = 'Your odds of that return, in 100'; d['F15'] = '=ROUND(100*(1-NORMSDIST((F14-F9)/(IF(F14>F9,F10-F9,F9-F8)/1.2816))),0)'
d['E16'] = 'Against a government bond (about 5% after tax)'; d['F16'] = '=H9-0.05'
for r_, nf in ((12, INR), (13, PCT), (14, '0.0%;-0.0%;0.0%'), (15, '0'), (16, '+0.0%;-0.0%;0.0%')): d.cell(r_, 5).font = f(); d.cell(r_, 6).number_format = nf; d.cell(r_, 6).font = f(bold=True)
d['F15'].fill = PALE
# loan grid
G = [0, .03, .05, .07, .10]; Ls = [0, .25, .5, .75]; k = sheet('Loan grid', [8] + [13] * 20); title(k, 'Yearly flows for each loan size and price growth', 'Feeds the borrowing table on Deal check.')
k['A4'] = 'Loan'; k['A5'] = 'Growth'; k['A6'] = 'Year'
for j in range(20):
    c = L(2 + j); l, gr = Ls[j // 5], G[j % 5]; k[f'{c}4'] = f"='Deal check'!$E${21 + j // 5}"; k[f'{c}5'] = f"='Deal check'!${L(6 + j % 5)}$20"; k[f'{c}4'].number_format = '0%'; k[f'{c}5'].number_format = '0%'
    lo = f"({pr}*100000*{c}$4)"; sale = f"'Deal flows'!$J$5*(((1+{c}$5)/(1+{infl})-{age})*(1+{infl}))^{yrs}*(1-{brk})"
    for t in range(31):
        r = 7 + t; y = 8 + t; x = f"-('Deal flows'!$F$5-{lo})" if not t else f"'Deal flows'!C{y}-MAX(0,'Deal flows'!B{y}*0.95*0.7-{lo}*'Deal flows'!F{y})*{tax}-{lo}*'Deal flows'!E{y}+IF($A{r}={yrs},{sale}-{cg}*MAX(0,{sale}-'Deal flows'!$F$5)-{lo}*'Deal flows'!D{y},0)"
        k[f'{c}{r}'] = '=' + x; k[f'{c}{r}'].number_format = FLOW; k[f'{c}{r}'].font = f()
for t in range(31): k.cell(7 + t, 1, t).font = f()
d['E18'] = 'Should you borrow? Return a year after tax'; d['E18'].font = f(bold=True, size=12); head(d, 19, ['Loan, share of price', 'City price growth a year, in money', '', '', '', ''], 5)
d.merge_cells('F19:J19')
for j, v in enumerate(G): c = d.cell(20, 6 + j, v); c.number_format = '0%'; c.font = f(color=BLUE, bold=True); c.alignment = Alignment(horizontal='center')
for i, l in enumerate(Ls):
    c = d.cell(21 + i, 5, l); c.number_format = '0%'; c.font = f(color=BLUE, bold=True); c.alignment = Alignment(horizontal='left')
    for j in range(5): z = L(2 + i * 5 + j); c = d.cell(21 + i, 6 + j, '=' + IR(f"'Loan grid'!{z}7:{z}37")); c.number_format = '0.0%;-0.0%;0.0%'; c.font = f(); c.alignment = Alignment(horizontal='center')
d.conditional_formatting.add('F21:J24', ColorScaleRule(start_type='num', start_value=-.05, start_color='F4B8AE', mid_type='num', mid_value=.045, mid_color='FFFFFF', end_type='num', end_value=.11, end_color='9CC7E3'))
d['E26'] = 'Assumes rent taxed after the 30% allowance and loan interest, with any leftover loss dropped, as under the new tax regime. No surcharge. A flat falls behind its city by the ageing rate, which is our estimate.'; d['E26'].font = f(color='555555', size=9); d.freeze_panes = 'A4'

# rent or buy: one row a year is exact, because every month inside a year is the same
b_ = sheet('Rent or buy', [44, 18, 40, 3, 50, 18, 18, 18]); title(b_, 'Rent or buy the home you live in?', 'Same home, same monthly spending. One person buys, the other rents and invests what is left. Change the yellow cells.')
head(b_, 3, ['Your case', '', 'Note'])
RI = [('place', 'Place', 'Pune', None, 'Pick from the list'), ('price', 'Price of the home, ₹ lakh', 100, '#,##0', ''), ('rent', 'Rent for the same home, ₹ a month', 34000, '#,##0', 'Ask three tenants nearby'), ('yrs', 'Years you will stay', 10, '0', 'Whole years, 1 to 30'), ('loan', 'Loan, share of price', .75, '0%', 'Paid over 20 years'), ('rate', 'Loan rate', .085, '0.00%', ''), ('inv', 'What the money would earn elsewhere, a year after tax', .079, PCT, 'Bond about 5.1%, six REITs about 7.9%, share fund about 8.5%'), ('buy', 'Duty and fees on buying', .073, PCT, 'DUTY'), ('own', 'Costs only an owner pays, share of price a year', .0075, '0.00%', 'Property tax, repairs, insurance'), ('rg', 'Rent growth', .04, PCT, ''), ('infl', 'Inflation', .04, PCT, ''), ('age', 'Ageing: flat falls behind its city, a year', .007, PCT, 'Use 0 for land'), ('again', 'Will you buy another home when you sell?', 'Yes', None, 'Yes means no tax on the gain'), ('move', 'Moving costs, share of rent', .03, '0%', ''), ('brk', 'Brokerage each way', .0118, '0.00%', '1% plus GST'), ('cg', 'Tax on the gain', .13, PCT, '12.5% plus cess')]
Z = {}
for i, (key, a, v, nf, note) in enumerate(RI, 4):
    b_.cell(i, 1, a).font = f(); c = b_.cell(i, 2, v); c.font = f(color=BLUE, bold=True); c.fill = YEL; c.alignment = Alignment(horizontal='right'); n = b_.cell(i, 3, note); n.font = f(color='555555'); n.alignment = Alignment(indent=1)
    if nf: c.number_format = nf
    Z[key] = f"'Rent or buy'!$B${i}"
    if note == 'DUTY': n.value = f'="Usual here: "&IFERROR(TEXT(INDEX(Growth!$Q$5:$Q${4+N},MATCH({"$B$4"},Growth!$A$5:$A${4+N},0)),"0.0%"),"not found")'; n.font = f(color=GREEN)
dv = DataValidation(type='list', formula1=f'=Places!$A$5:$A${4+N}', allow_blank=False); b_.add_data_validation(dv); dv.add('B4'); dv = DataValidation(type='list', formula1='"Yes,No"'); b_.add_data_validation(dv); dv.add('B16')
y_ = sheet('Rent flows', [8] + [18] * 8); title(y_, 'Year by year', 'Feeds Rent or buy. Whoever spends less in a month invests the difference.')
y_['A4'] = 'Horizon step'; y_['B4'] = f'=MATCH({Z["yrs"]},{{1,3,5,10,30}},1)'; y_['C4'] = 'Weight'; y_['D4'] = f'=IF(INDEX({{1,3,5,10,30}},MIN(5,B4+1))=INDEX({{1,3,5,10,30}},B4),0,(LN({Z["yrs"]})-LN(INDEX({{1,3,5,10,30}},B4)))/(LN(INDEX({{1,3,5,10,30}},MIN(5,B4+1)))-LN(INDEX({{1,3,5,10,30}},B4))))'; y_['E4'] = 'Row in Growth'; y_['F4'] = f'=MATCH({Z["place"]},Growth!$A$5:$A${4+N},0)'
y_['A5'] = 'Price, ₹'; y_['B5'] = f'={Z["price"]}*100000'; y_['C5'] = 'Loan, ₹'; y_['D5'] = f'=B5*{Z["loan"]}'; y_['E5'] = 'Instalment, ₹ a month'; y_['F5'] = f'=IF(D5=0,0,D5*({Z["rate"]}/12)/(1-(1+{Z["rate"]}/12)^-240))'; y_['G5'] = 'Monthly return elsewhere'; y_['H5'] = f'=(1+{Z["inv"]})^(1/12)-1'
head(y_, 7, ['Year', 'Owner costs, ₹ a month', 'Rent and moving, ₹ a month', 'Buyer spends more by, ₹ a month', "Buyer's savings, ₹", "Renter's savings, ₹", 'Loan left, ₹']); y_.row_dimensions[7].height = 30
y_['A8'] = 0; y_['E8'] = 0; y_['F8'] = f'=B5*(1+{Z["buy"]}+{Z["brk"]})-D5'; y_['G8'] = '=D5'
for t in range(1, 31):
    r = 8 + t; y_.cell(r, 1, t); y_[f'B{r}'] = f'=$B$5*{Z["own"]}/12*(1+{Z["rg"]})^(A{r}-1)'; y_[f'C{r}'] = f'={Z["rent"]}*(1+{Z["move"]})*(1+{Z["rg"]})^(A{r}-1)'; y_[f'D{r}'] = f'=IF(A{r}<=20,$F$5,0)+B{r}-C{r}'
    for a, sg in (('E', '-'), ('F', '')): y_[f'{a}{r}'] = f'={a}{r-1}*(1+$H$5)^12+MAX(0,{sg}D{r})*IF($H$5=0,12,((1+$H$5)^12-1)/$H$5)'
    y_[f'G{r}'] = f'=IF(A{r}<20,MAX(0,$D$5*(1+{Z["rate"]}/12)^(12*A{r})-$F$5*((1+{Z["rate"]}/12)^(12*A{r})-1)/({Z["rate"]}/12)),0)'
for r in range(4, 39):
    for c_ in range(1, 9):
        if r not in (6, 7): y_.cell(r, c_).font = f(color='555555') if r < 6 and c_ % 2 else f(); y_.cell(r, c_).number_format = FLOW if r > 5 and c_ > 1 or r == 5 else '0.00' if r == 4 and c_ == 4 else '0'
y_['H5'].number_format = '0.0000%'; y_.freeze_panes = 'B8'
at = lambda col: f"INDEX('Rent flows'!${col}$8:${col}$38,{Z['yrs']}+1)"
gr = lambda k: f"INDEX(Growth!$B$5:$P${4+N},'Rent flows'!$F$4,3*('Rent flows'!$B$4-1)+{k})*(1-'Rent flows'!$D$4)+INDEX(Growth!$B$5:$P${4+N},'Rent flows'!$F$4,3*(MIN(5,'Rent flows'!$B$4+1)-1)+{k})*'Rent flows'!$D$4"
head(b_, 3, ['Case', 'City prices after inflation', 'City prices in money', "Buying leaves you ahead by, ₹ in today's money"], 5); b_.row_dimensions[3].height = 46
SG = '#,##0;[Red]-#,##0;0'; cost = f"('Rent flows'!$B$5*(1+{Z['buy']}+{Z['brk']}))"
for i, (a, k) in enumerate((('Bad (1 in 10 worse)', 1), ('Middle', 2), ('Good (1 in 10 better)', 3)), 4):
    b_.cell(i, 5, a).font = f(bold=k == 2); c = b_.cell(i, 6, '=' + gr(k)); c.number_format = '0.0%;-0.0%;0.0%'; c.font = f(color=GREEN); c = b_.cell(i, 7, f"=(1+F{i})*(1+{Z['infl']})-1"); c.number_format = '0.0%;-0.0%;0.0%'; c.font = f()
    sale = f"('Rent flows'!$B$5*((1+F{i}-{Z['age']})*(1+{Z['infl']}))^{Z['yrs']}*(1-{Z['brk']}))"
    c = b_.cell(i, 8, f"=({sale}-IF({Z['again']}=\"Yes\",0,{Z['cg']}*MAX(0,{sale}-{cost}))-{at('G')}+{at('E')}-{at('F')})/(1+{Z['infl']})^{Z['yrs']}"); c.number_format = SG; c.font = f(bold=True); c.fill = PALE
b_['E8'] = 'Sale price after brokerage needed for a tie, ₹'; b_['F8'] = f"={at('F')}-{at('E')}+{at('G')}"
b_['E9'] = 'City price growth a year needed, after inflation'; b_['F9'] = f"=(IF(OR({Z['again']}=\"Yes\",F8<={cost}),F8,(F8-{Z['cg']}*{cost})/(1-{Z['cg']}))/(1-{Z['brk']})/'Rent flows'!B5)^(1/{Z['yrs']})/(1+{Z['infl']})-1+{Z['age']}"
b_['E10'] = 'Same, in money'; b_['F10'] = f"=(1+F9)*(1+{Z['infl']})-1"
b_['E11'] = 'Odds that buying wins, in 100'; b_['F11'] = '=ROUND(100*(1-NORMSDIST((F9-F5)/(IF(F9>F5,F6-F5,F5-F4)/1.2816))),0)'
b_['E12'] = 'Monthly cost of owning at first, ₹'; b_['F12'] = "='Rent flows'!F5+'Rent flows'!B9"
b_['E13'] = 'In short'; b_['F13'] = '=IF(F11>=60,"Buying probably leaves you richer",IF(F11<=40,"Renting probably leaves you richer","Too close to call on money alone"))'
for r_, nf in ((8, SG), (9, '0.0%;-0.0%;0.0%'), (10, '0.0%;-0.0%;0.0%'), (11, '0'), (12, SG), (13, None)):
    b_.cell(r_, 5).font = f(); b_.cell(r_, 6).font = f(bold=True)
    if nf: b_.cell(r_, 6).number_format = nf
b_['F11'].fill = PALE; b_['F13'].fill = PALE
b_['E15'] = 'The renter must really invest the difference. Left out: the deposit, tax relief under the old regime, and the worth of not having a landlord.'; b_['E15'].font = f(color='555555', size=9)
head(b_, 22, ['Already have a home loan?', '', 'Note']); PI = [('Loan left, ₹ lakh', 50, '#,##0'), ('Loan rate', .085, '0.00%'), ('Years left', 15, '0'), ('Spare money, ₹ lakh', 5, '#,##0.0')]
for i, (a, v, nf) in enumerate(PI, 23): b_.cell(i, 1, a).font = f(); c = b_.cell(i, 2, v); c.font = f(color=BLUE, bold=True); c.fill = YEL; c.number_format = nf
head(b_, 22, ['If you pay the spare money off the loan', 'Result'], 5)
for i, (a, v, nf) in enumerate([('It earns, a year, without risk', '=(1+B24/12)^12-1', '0.0%'), ('Instalment, ₹ a month', '=B23*100000*(B24/12)/(1-(1+B24/12)^(-12*B25))', SG), ('Loan ends sooner by, months', '=IF(B26>=B23,12*B25,12*B25+LN(1-(B23-B26)*100000*(B24/12)/F24)/LN(1+B24/12))', '0.0'), ('Interest saved, ₹', '=F24*F25-MIN(B23,B26)*100000', SG)], 23): b_.cell(i, 5, a).font = f(); c = b_.cell(i, 6, v); c.number_format = nf; c.font = f(bold=True); c.fill = PALE
b_['C23'] = 'Assumes no tax relief on the interest, as for a home you live in under the default regime'; b_['C23'].font = f(color='555555'); b_['C23'].alignment = Alignment(indent=1); b_.freeze_panes = 'A4'

# building calculators
def inputs(w, items, row=4):
    ref = {}
    for i, (key, a, v, nf, note) in enumerate(items, row):
        w.cell(i, 1, a).font = f(); c = w.cell(i, 2, v); c.font = f(color=BLUE, bold=True); c.fill = YEL
        if nf: c.number_format = nf
        w.cell(i, 3, note).font = f(color='555555'); w.cell(i, 3).alignment = Alignment(indent=1); ref[key] = f'$B${i}'
    return ref
COMMON = lambda c: [('own', 'Do you already own the land?', 'No', None, 'Yes counts only the money you put into the building'), ('plot', 'Plot, sq ft', c['plot'], '#,##0', ''), ('land', 'Land price, ₹ per sq ft', c['land'], '#,##0', ''), ('duty', 'Duty and fees on land', c['duty'], PCT, ''), ('built', 'Area you build, sq ft', c['built'], '#,##0', 'Ask a licensed architect what the plot allows'), ('cost', 'Building cost, ₹ per sq ft', c['cost'], '#,##0', ''), ('over', 'Cost overrun', c['over'], '0%', ''), ('soft', 'Architect and approvals, share of building', c['soft'], PCT, ''), ('fixed', 'Fixed fees, ₹', c['fixed'], '#,##0', 'Borewell, connections, plan fees'), ('appr', 'Months for approval', c['appr'], '0', ''), ('build', 'Months to build', c['build'], '0', ''), ('delay', 'Months late', c['delay'], '0', ''), ('ltc', 'Loan, share of building cost', c['ltc'], '0%', ''), ('rate', 'Loan rate', c['rate'], '0.00%', 'Small builders pay more than home buyers')]
def results(w, items):
    head(w, 3, ['Answer', 'Result'], 5)
    for i, (a, v, nf, hot) in enumerate(items, 4): w.cell(i, 5, a).font = f(bold=hot); c = w.cell(i, 6, v); c.number_format = nf; c.font = f(bold=True); c.fill = PALE if hot else PatternFill()
RT = dict(plot=1200, land=6000, duty=.076, built=3500, cost=2750, over=.10, soft=.09, fixed=500000, appr=4, build=15, delay=3, ltc=0, rate=.10)
w = sheet('Build to rent', [42, 14, 44, 3, 44, 16, 3] + [6] + [13] * 12); title(w, 'Buy a plot, build, let for ten years, then sell', 'Change the yellow cells. Monthly flows are to the right.'); head(w, 3, ['Your project', '', 'Note'])
k_ = inputs(w, COMMON(RT) + [('rent', 'Total rent today, ₹ a month', 68000, '#,##0', 'Four flats at ₹17,000'), ('vac', 'Rent lost to empty flats', .08, '0%', ''), ('fill', 'Months to fill the building', 4, '0', ''), ('opex', 'Running costs, share of rent', .08, '0%', ''), ('muni', 'Property tax, share of rent', .05, '0%', ''), ('landg', 'Land growth a year', .05, PCT, ''), ('rentg', 'Rent growth a year', .05, PCT, ''), ('costg', 'Building cost growth a year', .04, PCT, ''), ('wear', 'Building wears out each year', .02, PCT, ''), ('tax', 'Income tax rate', .312, PCT, ''), ('brk', 'Brokerage on sale', .0118, '0.00%', ''), ('cg', 'Tax on the gain', .13, PCT, '')])
dv = DataValidation(type='list', formula1='"Yes,No"'); w.add_data_validation(dv); dv.add('B4')
e0 = 34; w.cell(e0 - 1, 1, 'Worked out').font = f(bold=True)
calc = [('LAND', 'Land, ₹', f'=IF({k_["own"]}="Yes",0,{k_["plot"]}*{k_["land"]})'), ('DUTY', 'Duty, ₹', '=B34*' + k_['duty']), ('BUILD', 'Building, ₹', f'={k_["built"]}*{k_["cost"]}*(1+{k_["over"]})'), ('SOFT', 'Architect, approvals, fees, ₹', f'=B36*{k_["soft"]}+{k_["fixed"]}'), ('END', 'Month the building is ready', f'={k_["appr"]}+{k_["build"]}+{k_["delay"]}'), ('LOAN', 'Loan, ₹', f'=B36*{k_["ltc"]}'), ('EMI', 'Monthly payment over 15 years, ₹', f'=IF(B39=0,0,B39*({k_["rate"]}/12)/(1-(1+{k_["rate"]}/12)^-180))'), ('WORTH', 'Worth after ten years, ₹', f'=B34*(1+{k_["landg"]})^10+{k_["built"]}*{k_["cost"]}*(1+{k_["costg"]})^10*MAX(0.5,1-{k_["wear"]}*(120-B38)/12)'), ('GAIN', 'Tax on the gain, ₹', f'=MAX(0,B41*(1-{k_["brk"]})-B34-B35-B36-B37)*{k_["cg"]}')]
for i, (z, a, v) in enumerate(calc, e0): w.cell(i, 1, a).font = f(); c = w.cell(i, 2, v); c.font = f(); c.number_format = '0' if z == 'END' else INR
head(w, 3, ['Month', 'Land and duty', 'Fees', 'Building', 'Loan drawn', 'Loan owed', 'Interest', 'Rent', 'Running costs and property tax', 'Loan repaid', 'Tax on rent', 'Sale less loan', 'Net'], 8); w.row_dimensions[3].height = 44
for m in range(121):
    r = 4 + m; w.cell(r, 8, m); bld = f'AND(H{r}>{k_["appr"]},H{r}<=$B$38)'; op = f'H{r}>$B$38'; prev = f'M{r-1}'
    w[f'I{r}'] = '=-(B34+B35)' if not m else 0; w[f'J{r}'] = f'=IF(H{r}={k_["appr"]},-$B$37,0)'; w[f'K{r}'] = f'=IF({bld},-$B$36/({k_["build"]}+{k_["delay"]}),0)'; w[f'L{r}'] = f'=IF({bld},$B$39/({k_["build"]}+{k_["delay"]}),0)'
    w[f'N{r}'] = 0 if not m else f'=-{prev}*{k_["rate"]}/12'; w[f'O{r}'] = f'=IF({op},{k_["rent"]}*(1+{k_["rentg"]})^(H{r}/12)*IF({k_["fill"]}=0,1,MIN(1,(H{r}-$B$38)/{k_["fill"]}))*(1-{k_["vac"]}),0)'
    w[f'P{r}'] = f'=-O{r}*({k_["opex"]}+{k_["muni"]})'; w[f'Q{r}'] = 0 if not m else f'=IF({op},-MIN({prev},MAX(0,$B$40+N{r})),0)'
    w[f'M{r}'] = 0 if not m else f'={prev}+L{r}+Q{r}'
    if m and m % 12 == 0: a, b = r - 11, r; w[f'R{r}'] = f'=-MAX(0,SUM(O{a}:O{b})*(1-{k_["muni"]})*0.7+SUMIF(H{a}:H{b},">"&$B$38,N{a}:N{b}))*{k_["tax"]}'
    else: w[f'R{r}'] = 0
    w[f'S{r}'] = f'=IF(H{r}=120,$B$41*(1-{k_["brk"]})-$B$42-M{r},0)'; w[f'T{r}'] = f'=I{r}+J{r}+K{r}+L{r}+N{r}+O{r}+P{r}+Q{r}+R{r}+S{r}'
    for c_ in range(8, 21): w.cell(r, c_).font = f(size=9); w.cell(r, c_).number_format = '0' if c_ == 8 else FLOW
w.column_dimensions['U'].width = 14; head(w, 3, ['Running total'], 21)
for m in range(121): r = 4 + m; w[f'U{r}'] = f'=T{r}' if not m else f'=U{r-1}+T{r}'; w[f'U{r}'].font = f(size=9); w[f'U{r}'].number_format = FLOW
results(w, [('Return a year after tax', '=(1+' + IR('T4:T124', 0.005, -0.02) + ')^12-1', '0.0%;-0.0%;0.0%', True), ('Your own money at the peak, ₹', '=-MIN(U4:U124)', INR, True), ('First rent as a share of cost', f'={k_["rent"]}*12/SUM(B34:B37)', PCT, False), ('Floor area as a multiple of the plot', f'={k_["built"]}/{k_["plot"]}', '0.0', False), ('Against a government bond (about 5%)', '=F4-0.05', '+0.0%;-0.0%;0.0%', False)]); w.freeze_panes = 'A4'
SL = dict(plot=3600, land=4444.444444, duty=.075, built=11500, cost=2600, over=.10, soft=.08, fixed=1200000, appr=2, build=18, delay=3, ltc=.5, rate=.12)
w = sheet('Build to sell', [42, 14, 44, 3, 44, 16, 3] + [6] + [13] * 10); title(w, 'Buy a plot, build, sell the floors', 'Change the yellow cells. Up to 12 units and 150 months.'); head(w, 3, ['Your project', '', 'Note'])
k_ = inputs(w, COMMON(SL) + [('area', 'Area you can sell, sq ft', 9200, '#,##0', ''), ('price', 'Sale price, ₹ per sq ft', 5500, '#,##0', 'Use three recent registered sales nearby'), ('units', 'Number of floors or flats, up to 12', 4, '0', ''), ('months', 'Months to sell them all', 12, '0', 'After the completion certificate, so no GST'), ('tax', 'Tax on profit', .3432, PCT, 'Business income with surcharge'), ('brk', 'Brokerage on sale', .0118, '0.00%', '')])
dv = DataValidation(type='list', formula1='"Yes,No"'); w.add_data_validation(dv); dv.add('B4')
w.cell(25, 1, 'Worked out').font = f(bold=True)
calc = [('Land, ₹', f'=IF({k_["own"]}="Yes",0,{k_["plot"]}*{k_["land"]})', INR), ('Duty, ₹', f'=B26*{k_["duty"]}', INR), ('Building, ₹', f'={k_["built"]}*{k_["cost"]}*(1+{k_["over"]})', INR), ('Architect, approvals, fees, ₹', f'=B28*{k_["soft"]}+{k_["fixed"]}', INR), ('Month the building is ready', f'={k_["appr"]}+{k_["build"]}+{k_["delay"]}', '0'), ('Last month', f'=B30+{k_["months"]}', '0'), ('Sales, ₹', f'={k_["area"]}*{k_["price"]}', INR), ('Interest, ₹', '=-SUM(N4:N154)', INR), ('Profit before tax, ₹', f'=B32*(1-{k_["brk"]})-B26-B27-B28-B29-B33', FLOW), ('Tax, ₹', f'=MAX(0,B34)*{k_["tax"]}', INR)]
for i, (a, v, nf) in enumerate(calc, 26): w.cell(i, 1, a).font = f(); c = w.cell(i, 2, v); c.font = f(); c.number_format = nf
w.cell(37, 1, 'Unit sold in month').font = f(bold=True)
for n in range(1, 13): w.cell(37 + n, 1, n).font = f(); w.cell(37 + n, 1).alignment = Alignment(horizontal='left'); z = f'{n}*{k_["months"]}/{k_["units"]}'; c = w.cell(37 + n, 2, f'=IF({n}>{k_["units"]},"",$B$30+MAX(1,IF(ABS(MOD({z},1)-0.5)<0.000001,2*ROUND({z}/2,0),ROUND({z},0))))'); c.font = f(); c.number_format = '0'
head(w, 3, ['Month', 'Land and duty', 'Fees', 'Building', 'Loan drawn', 'Loan owed', 'Interest', 'Sales', 'Loan repaid', 'Tax and what is left of the loan', 'Net', 'Running total'], 8); w.row_dimensions[3].height = 44
for m in range(151):
    r = 4 + m; w.cell(r, 8, m); bld = f'AND(H{r}>{k_["appr"]},H{r}<=$B$30)'; prev = f'M{r-1}'
    w[f'I{r}'] = '=-(B26+B27)' if not m else 0; w[f'J{r}'] = f'=IF(H{r}={k_["appr"]},-$B$29,0)'; w[f'K{r}'] = f'=IF({bld},-$B$28/({k_["build"]}+{k_["delay"]}),0)'; w[f'L{r}'] = f'=IF({bld},$B$28*{k_["ltc"]}/({k_["build"]}+{k_["delay"]}),0)'
    w[f'N{r}'] = 0 if not m else f'=IF(H{r}<=$B$31,-{prev}*{k_["rate"]}/12,0)'; w[f'O{r}'] = f'=COUNTIF($B$38:$B$49,H{r})*$B$32/{k_["units"]}*(1-{k_["brk"]})'; w[f'P{r}'] = 0 if not m else f'=-MIN({prev},O{r})'; w[f'M{r}'] = 0 if not m else f'={prev}+L{r}+P{r}'
    w[f'Q{r}'] = f'=IF(H{r}=$B$31,-$B$35-M{r},0)'; w[f'R{r}'] = f'=IF(H{r}<=$B$31,I{r}+J{r}+K{r}+L{r}+N{r}+O{r}+P{r}+Q{r},0)'; w[f'S{r}'] = f'=R{r}' if not m else f'=S{r-1}+R{r}'
    for c_ in range(8, 20): w.cell(r, c_).font = f(size=9); w.cell(r, c_).number_format = '0' if c_ == 8 else FLOW
results(w, [('Return a year after tax', '=(1+' + IR('R4:R154', 0.005, -0.02) + ')^12-1', '0.0%;-0.0%;0.0%', True), ('Your own money at the peak, ₹', '=-MIN(S4:S154)', INR, True), ('Profit after tax, ₹', '=B34-B35', FLOW, True), ('Break-even sale price, ₹ per sq ft', f'=(B26+B27+B28+B29+B33)/({k_["area"]}*(1-{k_["brk"]}))', '#,##0', False), ('Do not buy unless sales support, ₹ per sq ft', '=F7*1.2', '#,##0', False), ('Months from start to last sale', '=B31', '0', False), ('Floor area as a multiple of the plot', f'={k_["built"]}/{k_["plot"]}', '0.0', False)]); w.freeze_panes = 'A4'

# data sheets
val = (V or {}).get('cities', {}); stg = CY['cities']; em = [m for m in A['cityMetrics']]
cols = [('Place', 28, None), ('State', 20, None), ('30-year odds, in 100', 10, '0'), ('10-year odds, in 100', 10, '0'), ('Base return, 10 y, % a year', 11, '0.0'), ('Chance of 7%+, in 100', 10, '0'), ('Loses to inflation, in 100', 10, '0'), ('Price against fair value, %', 11, '0'), ('Price cycle', 20, None), ('5-year view', 15, None), ('30-year view', 15, None)] + [(f"{m['label']} ({m['unit']})", 13, '0' + ('.' + '0' * m['dec'] if m['dec'] else '') if not m['unit'].startswith('₹') else '#,##0') for m in em]
rows = [[C[i]['name'], C[i]['state'], MM[i]['odds30'], MM[i]['odds10'], TT[i]['base'], TT[i]['seven'], TT[i]['infl'], (val.get(str(i)) or {}).get('gap') if (val.get(str(i)) or {}).get('tag') != 'cannot say' else None, (stg.get(str(i)) or {}).get('stage', '').capitalize(), (CPG.get(i) or {}).get('view_5y', '').capitalize(), (CPG.get(i) or {}).get('view_30y', '').capitalize()] + [C[i].get(m['k']) for m in em] for i in IDS]
table('Places', f'{N} places', 'Blank means no trustworthy figure. Meanings, dates and sources are on the Sources sheet.', cols, rows, 'C5', [(3, 1), (4, 1), (5, 1), (6, 1), (7, 0)])
rows = [[C[i]['name'], C[i]['state'], TT[i]['y'], 'Counted' if TT[i]['y_known'] else 'Thin or assumed'] + [TT[i][k] for k in ('bear', 'base', 'bull', 'seven', 'bond', 'infl', 'loss')] + [TT[i]['loan'][k] for k in ('bear', 'base', 'bull', 'seven', 'infl', 'loss')] for i in sorted(IDS, key=lambda i: -TT[i]['base'])]
table('10-year cases', 'A flat bought today, held 10 years, % a year after tax', 'Bear and bull are the average of the worst and best quarter of 6,000 outcomes. Chances are in 100. The last six columns borrow half the price at 8.5%.', [('Place', 28, None), ('State', 20, None), ('Rent yield used, %', 9, '0.0'), ('Rent yield', 14, None)] + [(h, 10, '0.0' if n < 3 else '0') for n, h in enumerate(('Bear', 'Base', 'Bull', 'Chance of 7%+', 'Beats a bond', 'Loses to inflation', 'Loses money'))] + [(h + ', half borrowed', 11, '0.0' if n < 3 else '0') for n, h in enumerate(('Bear', 'Base', 'Bull', 'Chance of 7%+', 'Loses to inflation', 'Loses money'))], rows, 'C5', [(6, 1), (8, 1), (10, 0), (13, 1), (16, 0)])
sm = [m for m in A['stateMetrics'] if m['k'] != 'buy']
table('States', '36 states and territories', 'Blank means no trustworthy figure.', [('State', 26, None), ('Duty and fees on a ₹1 crore home, %', 13, '0.0'), ('5-year view', 15, None), ('30-year view', 15, None)] + [(f"{m['label']} ({m['unit']})", 13, '#,##0' if m['unit'].startswith('₹') or m['unit'] in ('thousand', 'count') else '0' + ('.' + '0' * m['dec'] if m['dec'] else '')) for m in sm], [[s['name'], s.get('buy'), (SPG.get(s['name']) or {}).get('view_5y', '').capitalize(), (SPG.get(s['name']) or {}).get('view_30y', '').capitalize()] + [s.get(m['k']) for m in sm] for s in A['states']])
if B: table('Best 25', rs(B['title']), rs(B['lede'])[:250], [('Place', 26, None), ('State', 18, None), ('Group', 9, None), ('Kind of buy', 20, None), ('Rent now, % of price', 9, '0.0'), ('Rent is', 11, None), ('Least rent, % of price', 9, '0.0'), ('Bear', 8, '0.0'), ('Base', 8, '0.0'), ('Bull', 8, '0.0'), ('Chance of 7%+', 9, '0'), ('Loses to inflation', 10, '0'), ('Base, half borrowed', 10, '0.0'), ('Loses money, half borrowed', 11, '0'), ('Chance it belongs in the best 25', 12, '0'), ('Why', 70, None), ('Main risk', 44, None), ('Price rule', 50, None), ('What to buy', 50, None), ('Under way now', 70, None)], [[C[r['id']]['name'], C[r['id']]['state'], r.get('group', ''), r.get('tag', ''), r['y'], 'Counted' if r['yk'] else 'Assumed', r['need'], r['bear'], r['base'], r['bull'], r['seven'], r['infl'], r['loan']['base'], r['loan']['loss'], r.get('p25'), r['why'], r.get('risk', ''), r.get('rule', ''), r.get('buy', ''), ' '.join(r.get('now') or [])] for r in B['top']])
if R: table('Ways to invest', rs(R['title']), 'After tax, % a year. Low and high are the 1-in-10 bad and good cases.', [('Route', 34, None), ('Smallest ticket, ₹ lakh', 11, '#,##0.0'), ('Years', 8, '0'), ('Low', 8, '0.0'), ('Middle', 8, '0.0'), ('High', 8, '0.0'), ('Chance of 7%+', 9, '0'), ('Chance of a loss', 9, '0'), ('Effort', 12, None), ('In a line', 60, None), ('Bad case', 60, None), ('Best when', 44, None), ('Avoid when', 44, None)], [[r['name'], r['ticket_lakh_min'], r['years'], r['irr_low'], r['irr_mid'], r['irr_high'], r['chance_7pct'], r['chance_loss'], r['effort'], r['one_line'], r['bad_case'], r['best_when'], r['avoid_when']] for r in sorted(R['routes'], key=lambda r: -r['irr_mid'])])
table('Works', f"{len(W['works'])} dated works", 'Chance on time is ours: official dates in India are missed about three times in four.', [('Work', 52, None), ('Places', 26, None), ('State', 20, None), ('Kind', 22, None), ('Stage', 13, None), ('Official date and progress', 52, None), ('Official year', 10, '0'), ('Built, %', 9, '0'), ('Chance on time, in 100', 10, '0'), ('Who gains', 40, None), ('Checked', 18, None), ('Link', 9, None)], [[x['n'], ', '.join(C[i]['name'] for i in x['cs'] if i in C), x['st'], x['k'], x['s'].capitalize(), x['e'], x['y'], x['b'], x['o'] if x['y'] else None, x['g'], x['a'], x['u']] for x in W['works']])
if LO and LO['cities']: table('Localities', f"{sum(len(c['L']) for c in LO['cities'].values())} areas inside the big cities", 'Asking-price ranges: the two ends are different projects. Five-year change is worked out from the middle of each range, so it is rough.', [('Area', 30, None), ('City', 16, None), ('Zone', 16, None), ('Our call', 18, None), ('Low, ₹ per sq ft', 10, '#,##0'), ('High, ₹ per sq ft', 10, '#,##0'), ('1 year, %', 8, '0'), ('5 years, total %', 9, '0'), ('Rent yield, %', 8, '0.0'), ('Km from centre', 8, '0'), ('Against what its location predicts, %', 12, '0'), ('Metro', 34, None), ('Hazard', 44, None), ('Why', 60, None), ('Link', 9, None)], [[l['n'], C[int(i)]['name'], l['z'], l['call'].capitalize(), l['p'][0], l['p'][1], l['c1'], l['c5'], l['y'], l['k'], l['g']['g'] if l.get('g') else None, (l['mt'] or '').capitalize() + (f", {l['mk']} km" if l.get('mk') is not None and l['mt'] != 'none' else '') + (f", {l['mw']}" if l.get('mw') and l['mt'] != 'none' else ''), l['hz'], l['why'], l['u']] for i, c in LO['cities'].items() for l in c['L']], 'C5')
if P: table('Patterns', f"{len(P['library'])} patterns and what is left of them in India", 'Buying rules are at the bottom.', [('Pattern', 44, None), ('Strength', 11, None), ('Use it to', 16, None), ('In plain words', 56, None), ('Size', 50, None), ('How often it held', 44, None), ('Indian check', 13, None), ('Size in India', 60, None), ('World evidence', 50, None), ('Link', 9, None)], [[x['title'], x['strength'].capitalize(), x['use_it_to'], x['plain_words'], x['size'], x['odds'], x['india_check'].capitalize(), x['india_adjusted_size'], x['world_evidence'], x.get('url') or ''] for x in P['library']] + [['', '', '', '', '', '', '', '', '', '']] + [[f'Rule {n}', '', '', r, '', '', '', '', '', ''] for n, r in enumerate(P['rules']['p'], 1)])
LI, CA, SI, HI, PH, ST0 = (J(f) for f in ('listed.json', 'calendar.json', 'signals.json', 'history.json', 'price-history.json', 'stage-india.json'))
if V:
    VR = sorted(((int(i), v) for i, v in V['cities'].items()), key=lambda x: (x[1]['tag'] == 'cannot say', x[1]['gap'] if x[1]['gap'] is not None else 999))
    table('Fair value', 'What a new flat asks against what it is worth to hold', 'Fair means 5% a year above inflation. At 4% the gaps shrink by about half. Where the rent is assumed treat the row as a rough guide.', [('Place', 28, None), ('Verdict', 14, None), ('Confidence', 11, None), ('Asks, ₹ per sq ft', 11, '#,##0'), ('Fair value, ₹', 10, '#,##0'), ('Low', 9, '#,##0'), ('High', 9, '#,##0'), ('Above fair, %', 9, '0'), ('Worth on rent, ₹', 10, '#,##0'), ('Worth on incomes, ₹', 11, '#,##0'), ('Worth on cost, ₹', 10, '#,##0'), ('Rent yield, %', 9, '0.0'), ('Rent is', 11, None), ('Households that could carry it, %', 13, '0'), ('Why', 70, None)],
        [[C[i]['name'], v['tag'].capitalize(), (v['conf'] or '').capitalize(), v['p'], v['mid'], v['lo'], v['hi'], None if v['tag'] == 'cannot say' else v['gap'], *(v['rt'][:3]), v['y'], {'measured': 'Measured', 'assumed': 'Assumed'}.get(v.get('yb'), ''), v['reach'], v['why']] for i, v in VR if i in C], 'C5', [(8, 0)])
def JJ(f):
    try: return J(f)
    except Exception: return None
RT2, MO, PAY = JJ('rents.json'), JJ('monitor.json'), JJ('pay.json')
if B and B.get('stress'): table('Stress tests', 'How the best 25 hold up when one thing changes', 'All 100 places worked out again each time. After tax, percent a year, no loan unless it says so.', [('If we change this', 58, None), ('Our 25', 9, '0.0'), ('The other 75', 9, '0.0'), ('Our lead, points a year', 11, '0.00'), ('Of ours, beat the rest', 11, '0'), ('Of the four to avoid, among the ten worst', 13, '0'), ('Ours among the 25 worst', 60, None)], [[t['test'], t['ours'], t['rest'], t['lead'], t['beat'], t['avoid'], ', '.join(t['low'])] for t in B['stress']])
if RT2 and RT2.get('areas'): table('Rent by area', 'Rent for the price, area by area', 'Bare or half-furnished rents set against sale prices in the same area, for the same bedrooms and size. A blank count means the figure comes from a smaller study of that city. Under about 20 rents, treat it as a place to look.', [('Area', 40, None), ('City', 26, None), ('Rent, % of price a year', 11, '0.0'), ('Asking price, ₹ a sq ft', 11, '#,##0'), ('Km from centre', 9, '0.0'), ('Rents matched', 9, '#,##0'), ('Our call', 22, None)], [[a['n'], C[a['c']]['name'], a['y'], a['m'], a['k'], a.get('cnt'), a['call'].capitalize()] for a in RT2['areas'] if a['c'] in C])
if PAY:
    table('Before you pay', rs(PAY['headline']), rs(PAY['lede'])[:400], [('Step', 6, '0'), ('What', 30, None), ('When', 34, None), ('Do this, or walk away', 14, None), ('Detail', 90, None), ('Cost and time', 50, None)], [[n, s['name'], rs(s['when']), k, rs(x), rs(s['cost']) if j == 0 and k == 'Do' else None] for n, s in enumerate(PAY['steps'], 1) for k, L_ in (('Do', s['do']), ('Walk away if', s['ends_the_deal'])) for j, x in enumerate(L_)])
    table('Tax rules', 'Tax on buying, letting and selling a home, under the law in force in December 2026', 'The Income-tax Act, 2025 replaced the old one on 1 April 2026. Old section numbers are in brackets. Research, not tax advice.', [('When', 32, None), ('Rule', 70, None), ('Rate or limit', 34, None), ('Example', 56, None), ('Section', 34, None), ('How sure', 24, None), ('Link', 9, None)], [[rs(t['event']), rs(t['rule']), rs(t['number']), rs(t['example']), t['section'], t['sure'], t['url']] for t in PAY['tax']])
    table('State checks', 'What to check, state by state', 'Rates change with state budgets. Get a local lawyer to read the papers.', [('State', 20, None), ('Duty and fees', 44, None), ('Land record', 30, None), ('Past sales and loans on it', 44, None), ('The local trap', 60, None), ('Farm land for an outsider', 40, None), ('Link', 9, None)], [[s['state'], rs(s['cost']), s['record'], rs(s['encumbrance']), rs(s['trap']), rs(s['farm_land']), s['record_url']] for s in sorted(PAY['states'], key=lambda s: s['state'])])
if RT2: table('Rent for the price', "A year's rent as a share of the price", 'Asking rent against asking price for the same kind of flat, before costs and tax. Counted: listings matched flat to flat, or two sources that agree. Thin: a few dozen listings. Assumed: the typical counted smaller city.', [('Place', 28, None), ('State', 20, None), ('Rent now, %', 9, '0.0'), ('Probably from', 9, '0.0'), ('Probably to', 9, '0.0'), ('How we know', 12, None), ('Rent needed to match a bond, %', 12, '0.0'), ('Middle case, 10 years, % a year', 12, '0.0'), ('What stands behind it', 60, None)], [[C[r['id']]['name'], C[r['id']]['state'], r['y'], r['lo'], r['hi'], r['g'].capitalize(), r['need'], r['base'], r['n']] for r in RT2['rows'] if r['id'] in C], 'C5', [(3, 1), (8, 1)])
if MO: table('Market now', rs(MO['headline']), rs(MO['lede'])[:300], [('Reading', 40, None), ('Group', 22, None), ('Unit', 24, None), ('Now', 11, '#,##0.0'), ('As of', 13, None), ('A year ago', 11, '#,##0.0'), ('Lowest', 11, '#,##0.0'), ('Middle of its history', 11, '#,##0.0'), ('Highest', 11, '#,##0.0'), ('Higher than, in 100 past readings', 12, '0'), ('For a buyer', 16, None), ('What it says', 60, None), ('Does it come before prices?', 60, None), ('Next release', 34, None), ('Link', 9, None)], [[x['name'], x['group'], x['unit'], x['latest'], x['latest_date'], x['year_ago'], x['low'], x['median'], x['high'], x['percentile'], x['meaning'].capitalize(), x['reads'], x['lead'], x['next_release'], x['source_url']] for x in MO['items']], 'B5')
if LI:
    fk = {x['name']: x for x in LI['reits']}
    table('REITs', rs(LI['title']), 'After tax for a buyer in the 31.2% bracket. Bear and bull are the average of the worst and best quarter of outcomes. The ranges rest partly on our judgement.', [('Trust', 32, None), ('Kind', 16, None), ('Price, ₹', 9, '#,##0.0'), ('Price date', 26, None), ('Asset value, ₹', 9, '#,##0.0'), ('Below asset value, %', 10, '0'), ('Occupied, %', 9, '0'), ('Lease left, years', 8, '0.0'), ('Payout yield, %', 8, '0.0'), ('After tax, %', 8, '0.0'), ('Payout growth needed for 7%', 11, '0.0'), ('Debt, % of value', 9, '0'), ('Floating debt, %', 9, '0'), ('Bear', 7, '0.0'), ('Base', 7, '0.0'), ('Bull', 7, '0.0'), ('Chance of 7%+', 9, '0'), ('Chance of a loss', 9, '0'), ('In a line', 60, None), ('Main risk', 60, None), ('Link', 9, None)],
        [[x['name'], x['kind'], x['price'], x['price_date'], x['nav'], round((1 - x['price'] / x['nav']) * 100) if x['nav'] and x['price'] else None, x['occupancy_pct'], x['lease_years'], x['yield_now'], x['after_tax'], x['need'], x['loan_to_value_pct'], x['floating_debt_pct']] + ([fk[x['name']][k] for k in ('bear', 'base', 'bull', 'chance_7', 'chance_loss', 'one_line', 'main_risk')] if x['name'] in fk else [None] * 7) + [x['url']] for x in LI['facts']], 'C5')
    table('Developers', f"{len(LI['developers'])} listed developers", 'Bookings are sales signed, not revenue. Net debt in minus means cash in hand. This is about delivery and supply, not a view on any share.', [('Developer', 30, None), ('Main cities', 44, None), ('Bookings, year to March 2026, ₹ crore', 13, '#,##0'), ('April to September 2026, ₹ crore', 13, '#,##0'), ('Change, %', 9, '0'), ('Net debt, ₹ crore', 11, '#,##0'), ('Net debt to equity', 9, '0.00'), ('Finished homes', 50, None), ('Coming launches', 50, None), ('Note', 60, None), ('Link', 9, None)],
        [[x['name'], x['main_cities'], x['sales_fy26_cr'], x['sales_h1_fy27_cr'], x['sales_h1_change_pct'], x['net_debt_cr'], x['net_debt_to_equity'], x['homes_delivered'], x['planned_launches'], x['note'], x['url']] for x in LI['developers']])
if CA: table('Calendar', f"{len(CA['events'])} dates to March 2028", rs(CA['lede'])[:250], [('When', 30, None), ('From', 12, None), ('How sure', 15, None), ('What happens', 50, None), ('What it changes', 70, None), ('Watch for', 50, None), ('Matters to', 36, None), ('Places', 34, None), ('Link', 9, None)], [[e['d'], e['s'], e['c'].capitalize(), e['e'], e['w'], e['l'], e['m'], ', '.join(C[i]['name'] for i in e['p'] if i in C), e['u']] for e in CA['events']], 'A5')
if SI: table('Signals', 'What the two early signals say for the next one or two years', 'A lean, not a forecast: at most half a point a year, against a typical miss of about four points. They say nothing about later years.', [('Place', 28, None), ('Lean', 12, None), ('Lean, points a year', 12, '0.0'), ('New cars, last year, %', 14, '0'), ('New cars, a year over 3 years, %', 14, '0'), ('Unsold homes against own normal, quarters', 16, '0.0'), ('Note', 34, None)], [[C[r['id']]['name'], r['word'], r['tilt'], r['car'], r['car3'], r['stock'], '; '.join(x for x in (r['flag'], r['note']) if x)] for r in SI['rows'] if r['id'] in C])
if HI: table('Since 1990', 'The longest price pairs we found', 'Official rates are set by policy, so they show the level of a place, not its market growth.', [('Place', 34, None), ('City', 18, None), ('Kind of price', 50, None), ('From', 10, None), ('To', 10, None), ('Start', 11, '#,##0'), ('End', 11, '#,##0'), ('Unit', 22, None), ('% a year', 8, '0.0'), ('After inflation, % a year', 11, '0.0'), ('Link', 9, None)], [[t['p'], t['c'], t['k'], t['f'], t['t'], t['a'], t['b'], t['u'], t['n'], t['r'], t['s']] for t in HI['table']])
if PH and PH.get('funds'):
    q = PH['quarters']; ids = sorted((int(i) for i in PH['cities']), key=lambda i: C[i]['name'])
    table('Price index', 'Lenders\' valuation index by city, June 2013 = the bank\'s own base', 'National Housing Bank reports, four-quarter averages. Three quarters in 2019-20 were never published and are filled by a straight line. Fund values are four-quarter averages too.', [('Quarter', 12, None), ('Consumer prices', 11, '0.0'), ('Nifty 50 fund', 10, '0.0'), ('Gold fund', 10, '#,##0'), ('Bond fund', 10, '0.0')] + [(C[i]['name'], 12, '0.0') for i in ids], [[q[n], PH['cpi4'][n], PH['funds']['shares'][n], PH['funds']['gold'][n], PH['funds']['gilt'][n]] + [PH['cities'][str(i)][n] for i in ids] for n in range(len(q))], 'B5')
OD, MO, INN = J('odds.json'), J('models.json'), J('inner.json')
if OD:
    NM = {c['id']: c['name'] for c in A['cities']}; H3 = ('5', '10', '30'); P3 = OD['places']; per = lambda p, h: [p[h]['rk'], p[h]['b'][0], p[h]['v'][0]['q'][1], p[h]['v'][0]['q'][5], round(p[h]['v'][0]['loss']), round(p[h]['v'][0]['s7']), p[h]['t25'], p[h]['b'][1], round(p[h]['v'][1]['loss'])]
    table('Odds', 'One flat in each of 100 places, held 5, 10 and 30 years', 'After rent, costs and tax, % a year. Every place gets the same price forecast, because no model could tell them apart: rent and buying costs set the order. Bad and good are 1 in 10. Chances are in 100; luck alone gives 25 for the best 25.',
          [('Place', 30, None), ('Rent, % of price', 9, '0.0'), ('Rent is', 10, None), ('Buying costs, %', 9, '0.0')] + [(f'{h} years: {l}', w, z) for h in H3 for l, w, z in (('rank', 9, '0'), ('middle', 9, '0.0'), ('bad case', 9, '0.0'), ('good case', 9, '0.0'), ('loses money', 9, '0'), ('7% or more', 9, '0'), ('really ends in best 25', 11, '0'), ('middle, half borrowed', 11, '0.0'), ('loses money, half borrowed', 11, '0'))],
          [[NM[int(i)], p['y'], p['yg'], p['buy']] + [x for h in H3 for x in per(p, h)] for i, p in sorted(P3.items(), key=lambda z: z[1]['10']['rk'])])
if MO:
    table('Model contest', '11 ways to forecast, scored on years and places they had not seen', 'Right order: 1 is perfect, 0 is chance. Right size: % better or worse than calling every place average. Good picks: of 100 top-quarter picks, how many ended in the better half (chance is 50).',
          [('Test', 22, None), ('Model', 46, None), ('Right order', 10, '0.00'), ('Right size, %', 10, '0'), ('Good picks', 10, '0')], [[t['l'], r['n'], r['o'], r['s'], r['h']] for t in MO['tests'] for r in t['rows']])
if INN:
    table('Area clues', 'Which part of a city rises faster: 25 clues, none passed', 'Areas with most of each clue less those with least, inside the same city, points a year, 2015 to 2026.', [('Clue', 44, None), ('Verdict', 10, None), ('Points a year', 10, '0.0'), ('Low', 8, '0.0'), ('High', 8, '0.0'), ('What it means', 90, None)], [[r['n'], w, r['v'], r['lo'], r['hi'], r['t']] for w, L_ in (('leans', INN['lean']), ('nothing', INN['none'])) for r in L_])
TR, STR = J('triggers.json'), J('street.json')
if TR:
    CN = {c['id']: c['name'] for c in A['cities']}; WORD = {1: 'fired', 2: 'watch', 0: 'quiet'}
    table('Triggers', TR['title'], f"{TR['tests']:,} tests so far. 'Growth' changes how fast prices rise. 'Paid once' is already in the price.",
          [('Trigger', 42, None), ('For', 8, None), ('Plus or warning', 11, None), ('How sure', 9, None), ('Kind of effect', 12, None), ('Fires when', 52, None), ('Size', 52, None), ('Timing', 36, None), ('What to do', 48, None), ('Wrong if', 44, None), ('Rests on', 60, None)],
          [[t['n'], t['l'], 'plus' if t['d'] == 'up' else 'warning', t['s'], 'growth' if t['g'] == 'growth' else 'paid once', t['f'], t['z'] + (' ' + t['o'] if t['o'] else ''), t['w'], t['do'], t['x'], t['b']] for t in TR['T']])
    table('Trigger board', 'What has fired in each place today', "Fired, watch, quiet, or blank where no data exist. 'Works nearly done' is a note, not a sign that prices will rise.",
          [('Place', 30, None)] + [(c['n'], 13, None) for c in TR['col']] + [('Why', 90, None)],
          [[CN[int(i)]] + [None if v is None else WORD[v[0]] for v in b] + [' '.join(f"{c['n']}: {v[1]}" for c, v in zip(TR['col'], b) if v and v[0])] for i, b in sorted(TR['board'].items(), key=lambda z: CN[int(z[0])])])
    table('Failed ideas', 'What sounds true but failed', 'Each with the number that killed it.', [('Idea and result', 150, None)], [[x] for x in TR['dropped']])
if STR:
    table('Street and flat', 'What each feature adds to the asking price and the asking rent', f"Percent, for about {round(sum(STR['flats']), -3):,} flats in 11 city markets, compared inside one locality or one building, {STR['day']}. Middle of two analysts' figures, with the span of their readings.",
          [('Feature', 46, None), ('Evidence', 10, None), ('Price, %', 9, '0.0'), ('Price, lowest reading', 11, '0.0'), ('Price, highest reading', 11, '0.0'), ('Rent, %', 9, '0.0'), ('Rent, lowest reading', 11, '0.0'), ('Rent, highest reading', 11, '0.0'), ('Rent less price, points', 12, '0.0'), ('What it means', 70, None)],
          [[r['n'], {'good': 'solid', 'weak': 'weak', 'none': 'nothing'}[r['w']], *r['price'][:3], *r['rent'][:3], round(r['rent'][0] - r['price'][0], 1), r['note']] for r in STR['rows']] + [[f"{r['n']} from the centre, against 3 to 6 km", 'solid', r['price'], None, None, r['rent'], None, None, r['rent'] - r['price'], 'Five big cities together.'] for r in STR['ring'][1:]])
table('Sources', 'What each figure means and where it comes from', 'Dates are the period a figure describes.', [('Figure', 40, None), ('Covers', 9, '0'), ('Unit', 16, None), ('Date', 18, None), ('Source', 44, None), ('Licence', 40, None), ('Meaning', 70, None), ('Link', 9, None)], [[m['label'], m.get('n'), m['unit'], m.get('as_of', ''), m.get('src', ''), m.get('lic', ''), m.get('meaning', ''), m.get('url') or ''] for m in A['cityMetrics'] + A['stateMetrics']])
order = ['Read me', 'Best 25', 'Odds', 'Model contest', 'Area clues', 'Stress tests', 'Before you pay', 'Tax rules', 'State checks', 'Deal check', 'Rent or buy', 'Build to rent', 'Build to sell', '10-year cases', 'Places', 'Fair value', 'Rent for the price', 'Rent by area', 'States', 'Ways to invest', 'REITs', 'Developers', 'Works', 'Market now', 'Triggers', 'Trigger board', 'Street and flat', 'Failed ideas', 'Calendar', 'Signals', 'Localities', 'Patterns', 'Since 1990', 'Price index', 'Growth', 'Deal flows', 'Rent flows', 'Loan grid', 'Sources']
left = [n for n in wb.sheetnames if n not in order]; assert not left, ('sheets missing from the order', left)
wb._sheets = [wb[n] for n in order if n in wb.sheetnames]; wb.active = 0
tabs = {'Deal check': 'D22B1F', 'Build to rent': 'D22B1F', 'Build to sell': 'D22B1F', 'Best 25': '2A6D94', 'Read me': '0B1C26'}
for s in wb: s.sheet_properties.tabColor = tabs.get(s.title); s.page_setup.orientation = 'landscape'; s.page_setup.fitToWidth = 1; s.page_setup.fitToHeight = 0; s.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(OUT); print('saved', OUT, os.path.getsize(OUT) // 1024, 'KB', wb.sheetnames)
