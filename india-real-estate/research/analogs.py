"""When other countries' home prices had the shape India's has today, what came next? And does this way of forecasting beat a plain average?
Real house price indices, BIS, about 57 countries. Shape = growth over 1, 3 and 5 years, distance from the past high, and level against the last ten years."""
import json
import sys
import numpy as np
import pandas as pd

S = '/tmp/claude-0/s/368265425706/scratchpad/'


def load():
    d = pd.read_csv(S + 'bis_data/real_index.csv')
    d['q'] = pd.PeriodIndex(pd.to_datetime(d['date']), freq='Q')
    return d.pivot_table(index='q', columns='country_code', values='price').sort_index()


AGG = {'XM', 'XW', '4T', '5R', '5A', 'XA'}


def shapes(P):
    L = np.log(P)
    f = {'g1': L - L.shift(4), 'g3': (L - L.shift(12)) / 3, 'g5': (L - L.shift(20)) / 5, 'peak': L - L.rolling(80, min_periods=40).max(), 'level': L - L.rolling(40, min_periods=40).mean()}
    out = pd.concat({k: v.stack() for k, v in f.items()}, axis=1)
    for h in (3, 5, 10):
        out[f'n{h}'] = (100 * (np.exp((L.shift(-4 * h) - L) / h) - 1)).stack().reindex(out.index)
    return out


F = ['g1', 'g3', 'g5', 'peak', 'level']


def near(pool, x, h, k, gap=20):
    """the k closest country-dates, at least five years apart within one country"""
    q = pool.dropna(subset=F + [f'n{h}'])
    if len(q) < 200:
        return None
    sd = q[F].std()
    dist = (((q[F] - x[F].astype(float)) / sd) ** 2).sum(axis=1).sort_values()
    keep, used = [], {}
    for (t, c), v in dist.items():
        if all(abs(t.ordinal - u) >= gap for u in used.get(c, [])):
            keep.append((t, c))
            used.setdefault(c, []).append(t.ordinal)
            if len(keep) == k:
                break
    return q.loc[keep]


if __name__ == '__main__':
    P = load()
    P = P[[c for c in P.columns if c not in AGG]]
    Z = shapes(P)
    ind = [c for c in P.columns if c in ('IN', 'India')][0]
    now = Z.xs(ind, level=1).dropna(subset=F).iloc[-1]
    print('countries', P.shape[1], 'from', P.index[0], 'to', P.index[-1], '| India today', {k: round(float(now[k]) * 100, 1) for k in F}, 'at', Z.xs(ind, level=1).dropna(subset=F).index[-1])
    pool = Z[Z.index.get_level_values(1) != ind]
    R = {}
    for h in (3, 5, 10):
        a = near(pool, now, h, 40)
        u = pool[f'n{h}'].dropna()
        base = u.groupby(level=1).apply(lambda s: s.iloc[::4 * h]).to_numpy()
        q = lambda v: [round(float(np.percentile(v, p)), 1) for p in (10, 25, 50, 75, 90)]
        R[h] = dict(like=q(a[f'n{h}']), all=q(base), neg=round(float((a[f'n{h}'] < 0).mean() * 100)), negall=round(float((base < 0).mean() * 100)), n=len(a), nall=len(base), who=[(str(t), c, round(float(v), 1)) for (t, c), v in a[f'n{h}'].head(14).items()], countries=int(a.index.get_level_values(1).nunique()))
        print(h, 'years | looked like India: 10-25-50-75-90', R[h]['like'], 'fell', R[h]['neg'], '| any date', R[h]['all'], 'fell', R[h]['negall'], '| from', R[h]['countries'], 'countries;', R[h]['who'][:8])
    # honest test: stand at each past date, use only outcomes already known, forecast every country, compare misses
    T = {}
    for h in (3, 5, 10):
        e = []
        for y in range(1995, 2026 - h):
            t0 = pd.Period(f'{y}Q2', freq='Q')
            known = Z[Z.index.get_level_values(0) <= t0 - 4 * h]
            if len(known.dropna(subset=F + [f'n{h}'])) < 400:
                continue
            try:
                here = Z.xs(t0, level=0).dropna(subset=F + [f'n{h}'])
            except KeyError:
                continue
            plain = float(known[f'n{h}'].dropna().median())
            for c, row in here.iterrows():
                a = near(known, row, h, 30)
                e.append((y, c, abs(float(a[f'n{h}'].median()) - row[f'n{h}']), abs(plain - row[f'n{h}'])))
        e = pd.DataFrame(e, columns=['y', 'c', 'like', 'plain'])
        by = e.groupby('y')[['like', 'plain']].mean()
        T[h] = dict(like=round(float(e.like.mean()), 2), plain=round(float(e.plain.mean()), 2), n=len(e), years=int(e.y.nunique()), better=int((by.like < by.plain).sum()))
        print(h, 'years: typical miss, look-alikes', T[h]['like'], 'against one plain average', T[h]['plain'], '| start years', T[h]['years'], 'look-alikes better in', T[h]['better'])
    json.dump(dict(now={k: round(float(now[k]) * 100, 1) for k in F}, res=R, test=T), open(S + 'model/analogs.json', 'w'), indent=1)
