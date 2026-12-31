"""Reproduce published one-predictor fits before any joint analysis (stdlib)."""
from collections import Counter
from math import fsum, log, sqrt
from statistics import fmean

from sources import ibge, mobile, sheet


def fit(x, y):
    """Log-log OLS with intercept and classical slope standard error."""
    assert len(x) == len(y) > 2
    lx, ly = [list(map(log, column)) for column in (x, y)]
    mx, my = fmean(lx), fmean(ly)
    dx = [v - mx for v in lx]
    dy = [v - my for v in ly]
    ss = fsum(u * u for u in dx)
    slope = fsum(u * v for u, v in zip(dx, dy)) / ss
    rss = fsum((v - slope * u) ** 2 for u, v in zip(dx, dy))
    return slope, sqrt(rss / (len(dx) - 2) / ss)


def compare(name, result, target, se=None):
    b, s = result
    reported_se = '' if se is None else f'{se:.2f}'
    delta_se = '' if se is None else f'{s - se:+.6f}'
    print(f'{name:<23} {b:10.6f} {s:10.6f} {target:7.2f} {reported_se:>7} {b - target:+10.6f} {delta_se:>10}'.rstrip())


def phones():
    rows = mobile()
    _, short = sheet('data/dados_cidades_paper.xlsx')
    print('Alencar et al. arXiv:2503.00550v1. Table 1, figures and text. Equal weight on 100 municipalities.')
    print('Users = N (workbook cols I and V):',sum(r['I'] == r['V'] for r in rows))
    print('Paired population and user totals shared by both workbooks:',
          sum((Counter((r['E'], r['I']) for r in rows) & Counter((r['C'], r['D']) for r in short)).values()))
    n, u, k, trips, gdp, gdp17, towers = [[r[c] for r in rows] for c in ('E', 'I', 'W', 'J', 'M', 'N', 'AB')]
    print('Degree proxies, workbook W (K) vs approximate examples in text:',
          [(r['B'], r['W'], approx) for r in rows for name, approx in [('sao paulo', 10), ('belem', 7)] if r['B'] == name])
    print('Min and max degree', min(k), max(k))
    print('Columns: y ~ x, OLS, SE, printed slope, printed SE, slope diff, SE diff')
    compare('GDP 2010 ~ N', fit(n, gdp), 1.12, .08)
    compare('GDP 2017 ~ N (alt.)', fit(n, gdp17), 1.12, .08)
    b0, s0 = fit(n, u)
    compare('U ~ N', (b0, s0), 1.29, .03)
    compare('U/N ~ N', fit(n, [a / b for a,b in zip(u,n)]), .35, .03)
    ba, sa = fit(n, towers)
    compare('antennas ~ N', (ba, sa), 1.11, .06)
    compare('antennas ~ U', fit(u, towers), .84, .04)
    bu, su = fit(u, k)
    compare('mean degree ~ U', (bu, su), .15, .01)
    ks = [a * b for a, b in zip(k,u)]
    compare('sample total ~ U', fit(u, ks), 1.15, .01)
    compare('sample total ~ N', fit(n, ks), 1.49)
    bt, st = fit(u, [a / b for a,b in zip(trips,u)])
    compare('trips/user ~ U', (bt, st), .19, .04)
    compare('trips ~ U', fit(u, trips), 1.19, .04)
    print('Algebraic predictions, indicative first-order SE assuming zero covariance:')
    compare('antenna ratio', (ba / b0, sqrt(sa**2 / b0**2 + ba**2 * s0**2 / b0**4)), .86, .05)
    compare('city total (eq 7)', (1 + b0 * bu, sqrt((su*b0)**2 + (s0*bu)**2)), 1.19, .02)
    compare('city trips (eq 9)', (1 + b0 * bt, sqrt((st*b0)**2 + (s0*bt)**2)), 1.25, .05)
    print('Rounded inputs: 1.29 * 0.15 = 0.193500, 1 + 1.29 * 0.19 = 1.245100.')
    print('Direct fit for comparison: mean degree ~ N: %.6f (SE %.6f)' % fit(n,k))
    print('Direct fit minus b0 * bu: %+.6f' % (fit(n,k)[0] - b0 * bu))
    print('OLS identity b(U/N ~ N) = b(U ~ N) - 1. Printed slopes inconsistent by 0.06.')


def areas():
    print('\nDeppman et al. arXiv:2407.12681v1. Fig. 2, sec. 4. IBGE 8418 v12749, 2019 urbanized km².')
    print('Reconstruction: citation keys IBGEarea2019, IBGEpopulation2022. Threshold from figure then prose.')
    area, _ = ibge('a2019',12749,2019)
    census, _ = ibge('n2022',93,2022)
    for limit in (100000,300000):
        selected = [c for c,n in census.items() if n > limit]
        keys = [c for c in selected if area.get(c,0) > 0]
        b, s = fit([census[c] for c in keys], [area[c] for c in keys])
        print('N > %i: selected %d, used %d, beta %.8f, classical SE %.8f, differences from .80, .03 = %+.8f, %+.8f' %
              (limit,len(selected),len(keys),b,s,b-.8,s-.03))
        print('Implied contact parameter d=2: %.8f' % (1/(1-b)))
    print('At published beta .80: q = 1.20, n_c = 5. Endpoints .77, .83 map to %.6f and %.6f (no CI level assumed).' %
          (1/.23,1/.17))
    print('Published mean fractal dimension divided by 2 beta = %.6f, difference from .97 = %+.6f.' %
          (1.55/1.6,1.55/1.6-.97))


if __name__ == '__main__':
    phones()
    areas()
