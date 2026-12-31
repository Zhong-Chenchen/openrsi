"""Pair public municipal statistics and estimate log-area elasticities."""
import csv
from dataclasses import dataclass
import unicodedata

import numpy as np
from scipy.stats import t

from sources import RESULTS, ibge, mobile, sheet


def normalize(name):
    letters = unicodedata.normalize('NFKD', name)
    return ''.join(c for c in letters if c.isalnum()).lower()


def match_data():
    rows = mobile()
    _, geocodes = sheet('data/dados_cidades_paper.xlsx')
    by_pair = {(r['C'], r['D']): r for r in geocodes}
    assert len(by_pair) == len(rows) == len({r['A'] for r in rows}) == 100
    n10, names = ibge('n2010', 93, 2010)
    n13, _ = ibge('est', 9324, 2013)
    n19, _ = ibge('est', 9324, 2019)
    n22, _ = ibge('n2022', 93, 2022)
    area, _ = ibge('a2019', 12749, 2019)
    dense, _ = ibge('a2019', 12747, 2019)
    revised, _ = ibge('aupdate', 12749, 2019)
    later, _ = ibge('aupdate', 12749, 2022)
    top = set(sorted(n10, key=n10.get, reverse=True)[:100])
    data = []
    for line, r in enumerate(rows, 2):
        source_code = int(r['A'])
        geo = by_pair[r['E'], r['I']]
        assert normalize(r['B']) == normalize(geo['A'])
        assert normalize(r['B']) == normalize(names[source_code].split(' - ')[0])
        assert r['C'] == geo['B']
        options = [('matched', source_code, r['E'])]
        if n10[source_code] != r['E']:
            assert line == 101 and source_code == 2303501 and r['E'] == 286142
            options = [('naive-CE', source_code, r['E']), ('census-CE', source_code, n10[source_code]),
                       ('census-PR', 4104808, n10[4104808])]
        for label, code, population in options:
            data.append(dict(line=line, link=label, source_code=source_code, code=code,
                             city=names[code], state=code//100000, region=code//1000000,
                             top100=code in top, n10=population, n13=n13[code], n19=n19[code],
                             n22=n22[code], area=area[code], dense=dense[code], revised=revised[code],
                             later=later[code], admin=r['AA'], degree=r['W'], users=r['I'],
                             detected=r['H'], income=r['L'], gdp=r['M'], towers=r['AB'],
                             trips=r['J'], density=r['F'], lat=geo['E'], lon=geo['F']))
    assert len(data) == 102 and sum(d['link'] == 'matched' for d in data) == 99
    return data


def select(data, alternative=None):
    subset = [r for r in data if r['link'] in ('matched', alternative)]
    return {k: np.array([r[k] for r in subset]) for k in subset[0]}


def save_rows(path, rows):
    with path.open('w', newline='', encoding='utf-8') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


@dataclass
class Model:
    coef: np.ndarray
    hc3: np.ndarray
    cr1: np.ndarray
    resid: np.ndarray
    leverage: np.ndarray
    df: int
    groups: int

    def summary(self, contrast):
        c = np.asarray(contrast)
        estimate = float(c @ self.coef)
        values = {'estimate': estimate}
        for key, cov, df in [('HC3', self.hc3, self.df), ('state', self.cr1, self.groups - 1)]:
            se = np.sqrt(c @ cov @ c)
            half = t.ppf(.975, df) * se
            values.update({key + '_se': se, key + '_lo': estimate - half,
                           key + '_hi': estimate + half, key + '_p': 2*t.sf(abs(estimate/se), df)})
        return values


def regress(X, y, states, weight=None):
    """QR least squares with city HC3 and CR1 across federative units."""
    w = np.ones(len(y)) if weight is None else np.sqrt(weight / np.mean(weight))
    design = w[:, None] * X
    q, r = np.linalg.qr(design, mode='reduced')
    if np.linalg.matrix_rank(r) != X.shape[1]:
        raise ValueError('Singular design')
    left = np.linalg.solve(r, q.T)
    beta = left @ (w * y)
    residual = y - X @ beta
    leverage = (q**2).sum(axis=1)
    if max(leverage) >= 1 - 1e-10:
        raise ValueError('Drop fixed-effect singletons for HC3')
    influence = left * (w * residual)
    adjusted = influence / (1 - leverage)
    units = np.unique(states)
    sums = np.array([influence[:, states == g].sum(axis=1) for g in units])
    n, k = X.shape
    G = len(units)
    correction = G / (G-1) * (n-1) / (n-k)
    return Model(beta, adjusted @ adjusted.T, correction * sums.T @ sums,
                 residual, leverage, n-k, G)


def indicators(group):
    return [(group == g).astype(float) for g in np.unique(group)[1:]]


def model(d, *, pop='n10', land='area', outcome='degree', weight=None,
          nuisance=(), subset=None, fixed=None):
    x, a = np.log(d[pop]), np.log(d[land])
    y = np.log(d[outcome]) if isinstance(outcome, str) else outcome
    keep = np.ones(len(x), bool) if subset is None else subset.copy()
    cols = [np.ones(len(x)), x, a, *nuisance]
    if fixed:
        groups = d[fixed][keep]
        keys, counts = np.unique(groups, return_counts=True)
        keep &= np.isin(d[fixed], keys[counts > 1])
        cols = [v[keep] for v in cols] + indicators(d[fixed][keep])
    else:
        cols = [v[keep] for v in cols]
    weights = None if weight is None else d[weight][keep]
    return regress(np.column_stack(cols), y[keep], d['state'][keep], weights)


def area_result(name, fit):
    contrast = np.zeros_like(fit.coef)
    contrast[2] = 1
    result = fit.summary(contrast)
    print(f"{name:<24} {len(fit.resid):3d} {fit.groups:2d}  {result['estimate']:+.6f} "
          f"[{result['HC3_lo']:+.6f},{result['HC3_hi']:+.6f}]  "
          f"[{result['state_lo']:+.6f},{result['state_hi']:+.6f}]")
    return dict(specification=name, n=len(fit.resid), states=fit.groups,
                **{k: f'{v:.10f}' for k,v in result.items()})


def estimates(data):
    d = select(data)
    x, a, y = [np.log(d[key]) for key in ('n10','area','degree')]
    base = np.column_stack([np.ones(len(x)), x])
    area_fit = regress(base, a, d['state'])
    phone_fit = regress(base, y, d['state'])
    fit = model(d)
    r = area_fit.resid
    fwl = r @ phone_fit.resid / (r @ r)
    assert abs(fwl - fit.coef[2]) < 1e-12
    assert abs(phone_fit.coef[1] - fit.coef[1] - area_fit.coef[1]*fwl) < 1e-12
    print('Primary exact matches',len(x),'states incl. DF',fit.groups,'in census top 100',d['top100'].sum())
    print('N range',int(d['n10'].min()),int(d['n10'].max()),'urbanized km2 range',d['area'].min(),d['area'].max())
    print('FWL %.9f, residual area SD %.6f, partial R2 %.6f' %
          (fwl, r.std(ddof=1), np.corrcoef(r, phone_fit.resid)[0,1]**2))
    print('Per doubling of A at fixed N, relative degree change %+.6f%%' % (100*np.expm1(fwl*np.log(2))))
    print('Coefficients and two-sided 95% t intervals. State denotes CR1, reference G-1.')
    for label, values in [('marginal log N',phone_fit.summary([0,1])),
                          ('area exponent',area_fit.summary([0,1])),
                          ('conditional log N',fit.summary([0,1,0])),
                          ('conditional log A',fit.summary([0,0,1])),
                          ('sum N + A slopes',fit.summary([0,1,1]))]:
        print(label, ' '.join(f'{key}={v:.9g}' for key,v in values.items()))
    beta = area_fit.coef[1]
    print('Pure power in density matching both marginal slopes requires theta = %.7f' %
          (-phone_fit.coef[1]/(1-beta)))
    print('d=2 prediction %.7f, equal-city mean %.7f, user-weighted mean %.7f, population-weighted mean %.7f' %
          (1/(1-beta), d['degree'].mean(), np.average(d['degree'],weights=d['users']),
           np.average(d['degree'],weights=d['n10'])))
    print('Spec                      n  G   theta      HC3 95% interval      State 95% interval')
    results = [area_result('primary',fit)]
    for option in ('naive-CE','census-CE','census-PR'):
        results.append(area_result(option,model(select(data,option))))
    logshare = np.log(d['users']/d['n10'])
    variants = {
        'top100 intersection':dict(subset=d['top100']),
        'population 2013':dict(pop='n13'), 'population 2019':dict(pop='n19'),
        'population 2022':dict(pop='n22'), 'dense only':dict(land='dense'),
        'revised 2019':dict(land='revised'), 'updated 2022':dict(land='later'),
        '2022 both':dict(pop='n22', land='later'), 'administrative':dict(land='admin'),
        'quadratic log N':dict(nuisance=[(x-x.mean())**2]),
        'region fixed effects':dict(fixed='region'), 'state fixed effects':dict(fixed='state'),
        'user weighted':dict(weight='users'), 'population weighted':dict(weight='n10'),
        'income':dict(nuisance=[np.log(d['income'])]), 'share':dict(nuisance=[logshare]),
        'state + share':dict(fixed='state',nuisance=[logshare]),
        'region + income + share':dict(fixed='region',nuisance=[np.log(d['income']),logshare]),
        'response log U/N':dict(outcome=logshare),
        'response log k/(U/N)':dict(outcome=y-logshare),
        'response log trips/U':dict(outcome=np.log(d['trips']/d['users'])),
    }
    for name, kw in variants.items():
        results.append(area_result(name,model(d,**kw)))
    save_rows(RESULTS/'specifications.csv',results)
    return d, r, fit


def influence(d, r, base):
    records = []
    for key in ('city','state','region'):
        deleted = []
        for unit in np.unique(d[key]):
            keep = d[key] != unit
            fitted = model(d,subset=keep)
            deleted.append((float(fitted.coef[2]),str(unit)))
            records.append(dict(group=key,omitted=unit,n=keep.sum(),theta=f'{fitted.coef[2]:.10f}',
                                area_ss_share=f'{(r[~keep] @ r[~keep])/(r @ r):.9f}'))
        print('Delete one',key,'range:', ' to '.join(f'{v:.7f} ({name})' for v,name in (min(deleted),max(deleted))))
    print('Largest leverage %.7f (%s)' % (base.leverage.max(),d['city'][base.leverage.argmax()]))
    save_rows(RESULTS/'influence.csv',records)


if __name__ == '__main__':
    data = match_data()
    save_rows(RESULTS/'linkage.csv', [{key:r[key] for key in ('line','source_code','link','code','city','top100')}
                                    for r in data])
    influence(*estimates(data))
