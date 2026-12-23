"""Dry run: had we used our own rules on Indian cities at past dates, with only what was known then, would the picks have won?
Rules were fixed from world data before this test: the cycle-stage tilt and the land-limits part. Rivals: chase winners, buy losers, graduates."""
import sys, json, numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
S = '/tmp/claude-0/s/368265425706/scratchpad/'
sys.path.insert(0, S + 'model')
from realcity import load
N, R = load()
from realcity import stage, tilt
A = {x['id']: x for x in json.load(open(S + 'atlas/data/atlas.json'))['cities']}
pid = {r0['nhb_city']: int(float(r0['place_id'])) for r0 in pd.read_csv(S + 'proxylab/nhb_cities.csv').dropna(subset=['place_id']).to_dict('records')}
grad = pd.Series({k: A[v]['grad'] for k, v in pid.items() if v in A}, dtype=float)
ls = pd.read_csv(S + 'forces/land_supply_city_scores.csv').set_index('id')['scarcity_effect_judg']; land = pd.Series({k: ls.get(v) for k, v in pid.items()}, dtype=float)
def known(t):
    """Everything here uses data up to quarter t only."""
    P = R.loc[:t]; g5 = np.expm1(P.iloc[-1] - P.iloc[-21]); g1 = np.expm1(P.iloc[-1] - P.iloc[-5]); pk = np.expm1(P.iloc[-1] - P.max())
    st = pd.Series({k: stage(g5[k], g1[k], pk[k]) for k in P.columns if pd.notna(g5[k])}); oh = np.expm1(P.iloc[-1] - P.iloc[:-20].max()); cy = pd.Series({k: tilt(st[k], oh[k]) for k in st.index}, dtype=float)
    return pd.DataFrame({'our cycle rule': cy, 'our rule with land': cy.add(.5 * (land - land.mean()).reindex(cy.index).fillna(0)), 'buy what rose most in 5 years': g5, 'buy what rose least in 5 years': -g5, 'buy what rose most last year': g1, 'more graduates': grad.reindex(g5.index)}), st
rng = np.random.default_rng(5); out = []; names = list(R.columns); PERM = np.array([rng.permutation(len(names)) for _ in range(1000)])
starts = [q for q in R.index if q >= R.index[20]]; KN = {t: known(t) for t in starts}
def mrank(M):
    return pd.DataFrame(M).rank(axis=1).to_numpy()
def corr(a, b):
    """Row-wise correlation of ranks, ignoring blanks; a and b end in (rows, cities)."""
    m = ~(np.isnan(a) | np.isnan(b)); n = m.sum(-1); a0 = np.where(m, a, 0); b0 = np.where(m, b, 0); ma = a0.sum(-1) / n; mb = b0.sum(-1) / n
    da = np.where(m, a - ma[..., None], 0); db = np.where(m, b - mb[..., None], 0); return (da * db).sum(-1) / np.sqrt((da ** 2).sum(-1) * (db ** 2).sum(-1))
for H, lab in ((12, 3), (20, 5), (28, 7)):
    for skip in (0, 4):
        T = [t for t in starts if t + H + skip <= R.index[-1]]
        if not T: continue
        Y = np.array([((R.loc[t + H + skip] - R.loc[t + skip]) / (H / 4) * 100).reindex(names).to_numpy(float) for t in T]); YR = mrank(Y)
        for rule in KN[T[0]][0].columns:
            X = np.array([KN[t][0][rule].reindex(names).to_numpy(float) for t in T]); XR = mrank(X); rr = corr(XR, YR); gaps = []
            for k in range(len(T)):
                d = pd.DataFrame({'x': X[k], 'y': Y[k]}).dropna(); cut = d.x.rank(method='average'); top = d[cut >= np.sort(cut)[-10]]; gaps.append(top.y.mean() - d.y.mean())
            null = np.array([corr(XR[:, p], YR).mean() for p in PERM])
            out.append(dict(years=lab, skip_year=bool(skip), rule=rule, starts=len(T), rho=round(rr.mean(), 2), lowest=round(rr.min(), 2), highest=round(rr.max(), 2), top_minus_average=round(np.mean(gaps), 2), share_starts_right=round(float((rr > 0).mean()), 2), chance=round(float((null >= rr.mean()).mean()), 3)))
D = pd.DataFrame(out); D.to_csv(S + 'model/dry_run.csv', index=False); pd.set_option('display.width', 220); pd.set_option('display.max_columns', 20); print(D[~D.skip_year].to_string(index=False)); print(D[D.skip_year].to_string(index=False))
for t in (pd.Period('2018Q2'), pd.Period('2021Q1')):
    K, st = KN[t]; end = R.index[-1]; y = (np.expm1(R.loc[end] - R.loc[t]) * 100).round(0); d = pd.DataFrame({'stage': st, 'later': y}).dropna(); print(t, '->', end); print(d.groupby('stage').later.agg(['count', 'mean', 'median', 'min', 'max']).round(0).to_string())
