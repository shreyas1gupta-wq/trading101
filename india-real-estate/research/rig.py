"""One fair test for every candidate proxy of Indian city house prices.
Usage: python rig.py my_panel.csv --name "UPI payments" [--kind level|growth|static] [--lag 1] [--by city|state]
my_panel.csv columns: key,period,value   key = NHB city name (see nhb_cities.csv) or state name with --by state; period = YYYY (year ends Dec), FYYYYY (year ends March, e.g. FY2024) or YYYYQn
kind=level: value is a level, the rig turns it into yearly growth over the past 1 and 3 years. kind=growth: used as is. kind=static: one value per key, period = when it was known.
lag = quarters between the end of the period and the day the figure was public. It is added so nothing is used before it was known.
Target = city growth minus the average of all cities (nominal, NHB linked assessment index, 50 cities, 2013Q2-2026Q1). The index is a four-quarter average, so the honest target skips the first 4 quarters after the forecast date ("clean"); the raw one is shown too.
Output: rank correlation by horizon, the same after removing the city's own past 3-year growth, placebo p-value (smooth random maps and whole-history swaps between cities), and out-of-sample gain over "every city the same" and over "momentum only".
Fast version: same statistics as before; the placebo tests use 4,000 draws on the cities that have data on every date.
"""
import argparse, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from scipy.stats import rankdata
B = '/tmp/claude-0/s/368265425706/scratchpad/proxylab/'

def q(p):
    p = str(p)
    if p.startswith('FY'): return pd.Period(f'{int(p[2:])}Q1', freq='Q')
    if 'Q' in p: return pd.Period(p, freq='Q')
    return pd.Period(f'{int(float(p))}Q4', freq='Q')

def corr(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 12: return np.nan
    x = rankdata(a[m]); y = rankdata(b[m])
    if x.std() == 0 or y.std() == 0: return np.nan
    x = x - x.mean(); y = y - y.mean()
    return float((x @ y) / np.sqrt((x @ x) * (y @ y)))

def resid(y, x):
    m = np.isfinite(y) & np.isfinite(x); o = np.full_like(y, np.nan)
    if m.sum() > 8:
        u = x[m] - x[m].mean(); v = y[m] - y[m].mean(); s = (u @ v) / (u @ u) if u @ u > 0 else 0
        o[m] = v - s * u
    return o

def load():
    return pd.read_pickle(B + 'nhb_q.pkl'), pd.read_csv(B + 'nhb_cities.csv').set_index('nhb_city')

def std_ranks(M):
    R = rankdata(M, axis=1); R = R - R.mean(1, keepdims=True); n = np.sqrt((R ** 2).sum(1, keepdims=True))
    return np.divide(R, n, out=np.zeros_like(R), where=n > 0)

def zscore(a):
    s = np.nanstd(a, axis=1, keepdims=True)
    return (a - np.nanmean(a, axis=1, keepdims=True)) / np.where(s > 0, s, np.nan)

def run(panel, name, kind='level', lag=1, by='city', seed=3, nplac=4000):
    W, I = load(); L = np.log(W); cities = list(W.columns); T = W.index
    p = panel.copy(); p['q'] = [q(z) for z in p.period]; p['value'] = pd.to_numeric(p.value, errors='coerce'); p = p.dropna(subset=['value'])
    if by == 'state':
        m = I.reset_index()[['nhb_city', 'state']]; p = m.merge(p, left_on='state', right_on='key').drop(columns='key').rename(columns={'nhb_city': 'key'})
    p = p[p.key.isin(cities)]; V = p.pivot_table(index='q', columns='key', values='value', aggfunc='last').reindex(columns=cities)
    full = pd.period_range(min(V.index.min(), T[0]) - 24, T[-1], freq='Q')
    def known(M):
        M = M.copy(); M.index = M.index + lag
        return M.reindex(full.union(M.index)).ffill(limit=6 if kind != 'static' else None).reindex(T)
    sig = {}
    if kind == 'level':
        lv = np.log(V.where(V > 0)); per = lv.reindex(pd.period_range(V.index.min(), V.index.max(), freq='Q'))
        for k in (1, 3):
            g = (per - per.shift(4 * k)).dropna(how='all') / k * 100
            sig[f'past {k}y growth'] = known(g) if len(g) else None
    else:
        sig['value'] = known(V)
    sig = {k: v for k, v in sig.items() if v is not None and v.notna().sum().sum() > 0}
    LP = np.log(pd.read_pickle(B + 'nhb_q_past.pkl')[cities])  # gaps filled only with older values, so momentum never sees the future
    mom = (LP - LP.shift(12)) / 3 * 100; mom = mom.where(mom.notna(), (LP - LP.shift(4)) * 100)
    rng = np.random.default_rng(seed)
    la, lo = np.radians(I.loc[cities, 'lat'].to_numpy(float)), np.radians(I.loc[cities, 'lon'].to_numpy(float))
    D = 6371 * 2 * np.arcsin(np.sqrt(np.clip(np.sin((la[:, None] - la) / 2) ** 2 + np.cos(la[:, None]) * np.cos(la) * np.sin((lo[:, None] - lo) / 2) ** 2, 0, 1)))
    Ch = np.linalg.cholesky(np.exp(-D / 300) + 1e-5 * np.eye(len(cities)))
    out = []
    for sn, S in sig.items():
        for H in (1, 2, 3, 5):
            for tgt, skip in (('raw', 0), ('clean', 4)):
                F = (L.shift(-(skip + 4 * H)) - L.shift(-skip)) / H * 100; F = F.sub(F.mean(axis=1), axis=0)
                days = [t for t in T if F.loc[t].notna().sum() >= 20 and (S.loc[t].notna() & F.loc[t].notna()).sum() >= 12]
                if len(days) < 3: continue
                X = S.loc[days].to_numpy(float); Y = F.loc[days].to_numpy(float); M = mom.loc[days].to_numpy(float)
                r = np.array([corr(x, y) for x, y in zip(X, Y)]); rp = np.array([corr(x, resid(y, m)) for x, y, m in zip(X, Y, M)])
                ok = np.isfinite(X) & np.isfinite(Y); keep = ok.all(axis=0)
                if keep.sum() < 12: keep = ok.mean(axis=0) >= .8
                k = int(keep.sum()); pa = pb = np.nan
                if k >= 8:
                    Xk = X[:, keep]; Yk = Y[:, keep]
                    Xk = np.where(np.isfinite(Xk), Xk, np.nanmedian(Xk, axis=1, keepdims=True)); Yk = np.where(np.isfinite(Yk), Yk, 0.)
                    a, b = std_ranks(Xk), std_ranks(Yk); G = a.T @ b / len(days); obs = np.trace(G)
                    J = rng.permuted(np.tile(np.arange(k), (nplac, 1)), axis=1); pa = float((np.abs(G[J, np.arange(k)].sum(1)) >= abs(obs)).mean())
                    Z = std_ranks((Ch @ rng.standard_normal((len(cities), nplac))).T[:, keep]); pb = float((np.abs(Z @ b.mean(0)) >= abs(obs)).mean())
                # out of sample: slopes learned only from windows already finished
                zx, zm = zscore(X), zscore(M); good = np.isfinite(Y) & np.isfinite(zx) & np.isfinite(zm)
                f = lambda u, v: np.where(good, u * v, 0.).sum(1)
                n, xx, xm, mm, xy, my = good.sum(1), f(zx, zx), f(zx, zm), f(zm, zm), f(zx, Y), f(zm, Y)
                e0, e1, e2 = [], [], []
                for i, t in enumerate(days):
                    past = np.array([u + (skip + 4 * H) <= t for u in days])
                    if past.sum() < 4 or n[past].sum() < 60: continue
                    N = n[past].sum(); lam = .5 * N; A2 = np.array([[xx[past].sum() + lam, xm[past].sum()], [xm[past].sum(), mm[past].sum() + lam]])
                    w2 = np.linalg.solve(A2, np.array([xy[past].sum(), my[past].sum()])); w1 = my[past].sum() / (mm[past].sum() + lam); o = good[i]
                    e0.append(np.abs(Y[i][o]).mean()); e1.append(np.abs(Y[i][o] - w1 * zm[i][o]).mean()); e2.append(np.abs(Y[i][o] - w2[0] * zx[i][o] - w2[1] * zm[i][o]).mean())
                out.append(dict(proxy=name, signal=sn, horizon=H, target=tgt, starts=len(days), first=str(days[0]), last=str(days[-1]), cities=int(np.median(ok.sum(1))), rho=np.nanmean(r), rho_min=np.nanmin(r), rho_max=np.nanmax(r), share_pos=np.nanmean(r > 0), rho_beyond_momentum=np.nanmean(rp), p_swap=pa, p_smooth=pb, oos_n=len(e0), mae_same=np.mean(e0) if e0 else np.nan, gain_momentum_pct=(1 - np.mean(e1) / np.mean(e0)) * 100 if e0 else np.nan, gain_with_proxy_pct=(1 - np.mean(e2) / np.mean(e0)) * 100 if e0 else np.nan))
    return pd.DataFrame(out)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('csv'); a.add_argument('--name', required=True); a.add_argument('--kind', default='level'); a.add_argument('--lag', type=int, default=1); a.add_argument('--by', default='city'); a.add_argument('--out', default=None); z = a.parse_args()
    r = run(pd.read_csv(z.csv, dtype={'period': str}), z.name, z.kind, z.lag, z.by); pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40); print(r.round(2).to_string(index=False))
    if z.out: r.round(4).to_csv(z.out, index=False)
