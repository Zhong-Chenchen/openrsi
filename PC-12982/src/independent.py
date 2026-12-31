"""Independent numerical audit. Read only municipal aggregates, with no derived inputs."""

import io
import json
import tarfile
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import openpyxl
from scipy import linalg, stats


CACHE = Path(__file__).resolve().parents[1] / '.cache' / 'literature'


def normalize(name):
    decomposed = unicodedata.normalize('NFKD', name.casefold())
    return ''.join(ch for ch in decomposed if ch.isalnum())


def workbook(archive, member, sheet, ncol):
    # Limit traversal even though Excel marks the last physical row as used.
    data = archive.extractfile(member).read()
    book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=False)
    try:
        rows = book[sheet].iter_rows(max_row=101, max_col=ncol, values_only=True)
        header = next(rows)
        return [dict(zip(header, row, strict=True)) for row in rows]
    finally:
        book.close()


def read_phones():
    with tarfile.open(CACHE / 'mobile-src.tar.gz') as archive:
        panel = workbook(archive, 'data-scaling.xlsx', 'Completo', 28)
        cities = workbook(archive, 'data/dados_cidades_paper.xlsx', 'Planilha1', 6)

    def key(r):
        return normalize(r['City']), r['Region'].strip(), r['Population 2010'], r['Users']

    assert len(set(map(key, panel))) == len(panel) == len(cities) == 100
    assert Counter(map(key, panel)) == Counter(map(key, cities))
    misplaced = sum(key(r) != key(t) for r, t in zip(panel, cities, strict=True))
    assert len({r['Code'] for r in panel}) == 100
    assert all(r['N'] == r['Users'] < r['Detected Users'] for r in panel)
    assert all(r['User^0.15'] == f'=V{i}^0.15' for i, r in enumerate(panel, 2))
    assert all(isinstance(r['K'], (int, float)) and r['K'] == round(r['K'], 2) for r in panel)
    print('Workbook keys matched=100, different positions=' + str(misplaced))
    print('V=I, X=V^0.15 formula, W numeric at cent precision for all rows')
    for r in cities:
        if normalize(r['City']) == 'cascavel':
            print(f"Cascavel region={r['Region'].strip()} lat={r['Latitude']} lon={r['Longitude']}")
    for r in panel:
        if normalize(r['City']) in ('belem', 'saopaulo'):
            print(f"{r['City']} W={r['K']}")
    return panel


def read_ibge(filename, var, year):
    data = json.loads((CACHE / filename).read_text(encoding='utf-8'))
    variable, = (item for item in data if item['id'] == str(var))
    result, = variable['resultados']
    assert all(c['categoria'] == {'0': 'Total'} for c in result['classificacoes'])
    numbers = {}
    labels = {}
    for row in result['series']:
        locality = row['localidade']
        assert locality['nivel']['id'] == 'N6'
        code = int(locality['id'])
        assert code not in labels
        labels[code] = locality['nome']
        v = row['serie'][str(year)]
        if v != '...':
            numbers[code] = float(v)
    print(f'{filename} v{var} {year}: {len(numbers)} numeric, {len(labels)-len(numbers)} missing')
    return numbers, labels


def values(rows, field):
    return np.array([r[field] for r in rows], dtype=float)


def phone_baselines(rows):
    n, u, w = (values(rows, f) for f in ('Population 2010', 'Users', 'K'))
    antenna, trips = (values(rows, f) for f in ('Numero Antenas', 'Trips'))
    print(f'Phone baseline n={len(n)}, totals N={n.sum():.0f} U={u.sum():.0f} W={w.sum():.2f}')
    print('Reference for W~N is the indirect 0.19. GDP vintage in Table 1 is unspecified.')
    print('log(y) ~ 1 + log(x)     slope        OLS se     reported   difference')
    slopes = {}
    for label, y, x, target in [
        ('GDP2010~N', values(rows, 'GDP 2010'), n, 1.12),
        ('GDP2017~N', values(rows, 'GDP 2017'), n, 1.12),
        ('U~N', u, n, 1.29),
        ('(U/N)~N', u/n, n, 0.35),
        ('antennas~N', antenna, n, 1.11),
        ('antennas~U', antenna, u, 0.84),
        ('W~U', w, u, 0.15),
        ('UW~U', u*w, u, 1.15),
        ('UW~N', u*w, n, 1.49),
        ('W~N', w, n, 0.19),
        ('(trips/U)~U', trips/u, u, 0.19),
        ('trips~U', trips, u, 1.19),
    ]:
        fit = stats.linregress(np.log(x), np.log(y))
        slopes[label] = fit.slope
        print(f'{label:20s} {fit.slope:12.9f} {fit.stderr:12.9f} {target:9.2f} {fit.slope-target:+12.9f}')
    print('Equation (7) mapped per-capita exponent', f"{slopes['U~N']*slopes['W~U']:.9f}")
    print('Mapped trips total exponent', f"{1 + slopes['U~N']*slopes['(trips/U)~U']:.9f}")
    print('Mapped antenna/user exponent', f"{slopes['antennas~N']/slopes['U~N']:.9f}")


def area_baselines(populations, area):
    print('Area baseline candidates: year threshold n slope OLS_se slope_minus_0.80')
    for year, pop in populations.items():
        for threshold in (100000, 300000):
            codes = sorted(i for i in pop if pop[i] > threshold)
            n = np.array([pop[i] for i in codes])
            a = np.array([area[i] for i in codes])
            assert min(a) > 0
            fit = stats.linregress(np.log(n), np.log(a))
            print(f'{year} {threshold} {len(codes):3d} {fit.slope:.9f} {fit.stderr:.9f} {fit.slope-.8:+.9f}')


def inputs():
    rows = read_phones()
    phone_baselines(rows)
    pop10, names = read_ibge('n2010.json', 93, 2010)
    populations = {2010: pop10}
    for year in [2013, 2019, 2020, 2021]:
        populations[year], _ = read_ibge('est.json', 9324, year)
    populations[2022], _ = read_ibge('n2022.json', 93, 2022)
    area, area_names = read_ibge('a2019.json', 12749, 2019)
    dense, _ = read_ibge('a2019.json', 12747, 2019)
    sparse, _ = read_ibge('a2019.json', 12748, 2019)
    area_baselines(populations, area)
    return rows, populations, names, area, area_names, dense, sparse


def audit(rows, populations, names, area, area_names, dense, sparse):
    pop = populations[2010]
    ordered = sorted(pop, key=pop.get, reverse=True)
    rank = {code: i for i, code in enumerate(ordered, 1)}
    selected = []
    for r in rows:
        code = r['Code']
        for labels in (names, area_names):
            assert normalize(r['City']) == normalize(labels[code].rsplit(' - ', 1)[0])
        if pop[code] != r['Population 2010']:
            print(f"Conflict {code} {names[code]} workbook={r['Population 2010']}")
            for candidate, name in names.items():
                if normalize(name.rsplit(' - ', 1)[0]) == normalize(r['City']):
                    print(f'  {candidate} {name} N2010={pop[candidate]:.0f} A2019={area[candidate]:.2f}')
        else:
            selected.append(r)
    selected.sort(key=lambda r: r['Code'])
    assert len(selected) == 99
    codes = [r['Code'] for r in selected]
    print('Within top 100 N2010:', sum(rank[i] <= 100 for i in codes))
    print('Below top 100:', [(names[i], rank[i]) for i in codes if rank[i] > 100])
    print('Missing top 100:', [(names[i], rank[i]) for i in ordered[:100] if i not in codes])
    diff = [round(area[i] - dense[i] - sparse[i], 2) for i in codes]
    print('A - dense - sparse km2:', sorted(Counter(diff).items()))
    assert max(map(abs, diff)) <= .01
    return selected


def residual(z, x):
    centered = z - z.mean()
    if x is None:
        return centered
    control = x - x.mean()
    return centered - (control @ centered)/(control @ control) * control


def regress(y, exposure, x, states, label):
    # FWL slope and CR1 via one score per state. HC3 via actual city deletion.
    r = residual(exposure, x)
    z = residual(y, x)
    slope = (r @ z) / (r @ r)
    errors = z - slope * r
    scores = (r * errors) / (r @ r)
    design = np.column_stack([np.ones_like(r), exposure] + ([] if x is None else [x]))
    n, k = design.shape
    clusters, ids = np.unique(states, return_inverse=True)
    g = len(clusters)
    correction = (g / (g-1)) * ((n-1) / (n-k))
    cluster_se = np.sqrt(correction) * np.linalg.norm(np.bincount(ids, weights=scores))

    def direct(mask):
        b, _, rank, _ = linalg.lstsq(design[mask], y[mask], lapack_driver='gelsy')
        assert rank == k
        return b

    b = direct(slice(None))
    assert abs(b[1] - slope) < 1e-11
    assert np.max(np.abs(errors - (y - design @ b))) < 1e-11
    leave = np.array([direct(np.arange(n) != i)[1] for i in range(n)])
    hc3_se = np.linalg.norm(slope - leave)
    q, _ = linalg.qr(design, mode='economic')
    leverage = np.sum(q**2, axis=1)
    assert np.max(np.abs(slope - leave - scores / (1 - leverage))) < 1e-11
    hc3_half = stats.t.ppf(.975, n-k) * hc3_se
    cluster_half = stats.t.ppf(.975, g-1) * cluster_se
    print(f'{label:25s} {slope:+.9f} HC3 {hc3_se:.9f} [{slope-hc3_half:+.9f},{slope+hc3_half:+.9f}]'
          f' CR1 {cluster_se:.9f} [{slope-cluster_half:+.9f},{slope+cluster_half:+.9f}]')
    if label == 'primary':
        leave_group = np.array([direct(states != group)[1] for group in clusters])
        print(f'  QR intercept={b[0]:.9f} logN={b[2]:.9f} logA={b[1]:.9f} FWL abs diff < 1e-11')
        print(f'  n={n} df={n-k} states={g} singleton_states={sum(np.bincount(ids) == 1)}')
        print(f'  HC3 p={2*stats.t.sf(abs(slope)/hc3_se,n-k):.9f} CR1 p={2*stats.t.sf(abs(slope)/cluster_se,g-1):.9f}')
        print(f'  delete-city min/max={leave.min():+.9f}/{leave.max():+.9f}')
        print(f'  delete-state min/max={leave_group.min():+.9f}/{leave_group.max():+.9f}')
    return slope, hc3_half, leave


def rounding(a, w, x):
    # Conditional on nearest 0.01 rounding in both series and exact population.
    r = residual(np.log(a), x)
    z = residual(np.log(w), x)
    weights = r / (r @ r)
    slope = weights @ z
    neg = weights * np.log1p(-.005/w)
    pos = weights * np.log1p(.005/w)
    low = slope + np.minimum(neg, pos).sum()
    high = slope + np.maximum(neg, pos).sum()
    print(f'If W rounded to .01, fixed A: slope in [{low:+.9f},{high:+.9f}]')
    ra = np.linalg.norm(np.log1p(-.005/a))
    rw = np.linalg.norm(np.log1p(-.005/w))
    length = np.linalg.norm(r)
    assert length > ra
    bound = (length*rw + np.linalg.norm(z)*ra + ra*rw + abs(slope)*ra**2)/(length-ra)**2
    print(f'If A and W rounded to .01, conservative |change| <= {bound:.9f},'
          f' slope in [{slope-bound:+.9f},{slope+bound:+.9f}]')


def graph_completions(n, a, w, u):
    # Existence calculation on edge counts only. The hypothetical population is N2010.
    n = n.astype(np.int64)
    u = u.astype(np.int64)
    # W is printed to 0.01. Each integer in this interval is a compatible
    # example edge count. The midpoint choice below is only a convenient one.
    lower = np.ceil(u*(w-.005)-1e-10).astype(np.int64)
    upper = np.floor(u*(w+.005)+1e-10).astype(np.int64)
    compatible_midpoint = np.rint(u*w).astype(np.int64)
    assert np.all(lower <= compatible_midpoint) and np.all(compatible_midpoint <= upper)
    assert np.all(lower >= 0) and np.all(upper <= u*(u-1))
    capacity = (n-u)*(n-u-1)
    assert np.all(upper <= 3*n)
    assert np.all(lower+capacity >= 7*n)
    r = residual(np.log(a), np.log(n))
    density = np.log(n/a)
    center = .5 * (density.min() + density.max())
    error = np.sum(abs(r))/(r @ r) * (-np.log1p(-.5/(3*n.min())))
    print('Hypothetical directed-graph completions, calculated from compatible integer counts')
    print(f'  compatible edge-count width min/max={np.min(upper-lower)}/{np.max(upper-lower)}'
          f'  compatible midpoint max residual={np.max(np.abs(compatible_midpoint/u-w)):.12f}')
    print(f'  min N={n.min()} log-density midpoint={center:.9f} rounding error bound={error:.10f}')
    for power in (-.1, 0., .1):
        target = 5*np.exp(power*(density-center))
        assert np.all((target >= 3) & (target <= 7))
        total = np.rint(n*target).astype(np.int64)
        assert np.all((total >= compatible_midpoint) & (total-compatible_midpoint <= capacity))
        slope = (r @ residual(np.log(total/n), np.log(n))) / (r @ r)
        assert abs(slope+power) <= error
        print(f'  exponent={power:+.1f} target range={target.min():.9f}/{target.max():.9f}'
              f' realized area slope={slope:+.9f}')
        # Stronger witness. Interleave all sampled vertices in a directed
        # Hamilton cycle with unsampled vertices, so no cycle arc is a
        # sampled-sampled edge. The cycle itself is strongly connected.
        assert np.all(2*u <= n)
        assert np.all(total >= upper+n)
        assert np.all(total-lower-n <= capacity-(n-2*u))
        print(f'  Hamiltonian completion spare edges min={np.min(total-upper-n)}')


def partial_identification(populations, codes, area, sample):
    # Aggregate-level sharp bounds. Under the induced-graph assumption, the
    # sample edge count is constrained by W rounded to .01. Every additional
    # possible edge has an endpoint outside the sample and may occur in a
    # simple directed graph without loops.
    u = values(sample, 'Users').astype(np.int64)
    w = values(sample, 'K')
    edge_lo = np.ceil(u*(w-.005)-1e-10).astype(np.int64)
    edge_hi = np.floor(u*(w+.005)+1e-10).astype(np.int64)
    assert np.all(edge_lo >= u - 1)
    print('Sharp aggregate edge-count partial identification')
    print('  levels: free directed graph; strongly connected graph; calibrated random-edge model')
    for year in (2010, 2013, 2019, 2022):
        n = np.array([populations[year][code] for code in codes], dtype=np.int64)
        a = np.array([area[code] for code in codes], dtype=float)
        # Full unknown-edge capacity, unlike the narrower Hamilton witness
        # capacity used above. This gives the exact count-level upper endpoint.
        full_capacity = n*(n-1) - u*(u-1)
        e_hi = edge_hi + full_capacity
        e_lo_free = edge_lo
        # Each unsampled vertex needs an outgoing arc and the sampled set needs
        # an outgoing arc to the unsampled set. These are at least N-U+1 arcs
        # outside the induced sample. A Hamilton cycle with sampled vertices in
        # one block attains the bound when L >= U-1 and the topology is free.
        e_lo_sc = np.maximum(n, edge_lo + n - u + 1)
        assert np.all(e_lo_sc <= e_hi)
        r = residual(np.log(a), np.log(n))
        denominator = r @ r

        def bounds(lo):
            ylo = np.log(lo/n)
            yhi = np.log(e_hi/n)
            return ((r @ np.where(r >= 0, ylo, yhi))/denominator,
                    (r @ np.where(r >= 0, yhi, ylo))/denominator,
                    np.min(lo/n), np.max(e_hi/n))

        free = bounds(e_lo_free)
        strong = bounds(e_lo_sc)
        print(f'  N{year} free slope=[{free[0]:+.9f},{free[1]:+.9f}]'
              f' mean-degree range=[{free[2]:.9f},{free[3]:.3f}]')
        print(f'  N{year} strong slope=[{strong[0]:+.9f},{strong[1]:+.9f}]'
              f' mean-degree range=[{strong[2]:.9f},{strong[3]:.3f}]')

        # The source's representativeness assumption is alpha=0. A
        # finite-population random-edge calibration is alpha=1. Intermediate
        # alpha values are a transparent sensitivity path, not data evidence.
        c = (n-1)/(u-1)
        y = np.log(w)
        s0 = (r @ residual(y, None))/denominator
        s1 = (r @ residual(y + np.log(c), None))/denominator
        print(f'  N{year} calibration alpha[0,1] slope endpoints='
              f'[{min(s0,s1):+.9f},{max(s0,s1):+.9f}]'
              f' alpha0={s0:+.9f} alpha1={s1:+.9f}')
        lo_w = np.log(w - .005)
        hi_w = np.log(w + .005)
        s_round_lo = (r @ np.where(r >= 0, lo_w, hi_w)) / denominator
        s_round_hi = (r @ np.where(r >= 0, hi_w, lo_w)) / denominator
        print(f'  N{year} continuous W-rounding fixed-area slope='
              f'[{s_round_lo:+.9f},{s_round_hi:+.9f}]')


def paired(rows, populations, names, area, area_names, dense, sparse):
    sample = audit(rows, populations, names, area, area_names, dense, sparse)
    codes = np.array([r['Code'] for r in sample])
    states = codes // 100000
    assert len({(code//100000, names[code][-2:]) for code in codes}) == len(set(states))

    def vector(source):
        return np.array([source[code] for code in codes])

    a = vector(area)
    n = vector(populations[2010])
    w, u = (values(sample, field) for field in ('K', 'Users'))
    x, y, la = np.log(n), np.log(w), np.log(a)
    print('Paired results, natural logs, t intervals at 95%')
    print(f'W arithmetic={w.mean():.9f} geometric={np.exp(y.mean()):.9f} median={np.median(w):.9f}'
          f' min/max={w.min():.2f}/{w.max():.2f}')
    print(f'W weighted by N={np.average(w,weights=n):.9f} by U={np.average(w,weights=u):.9f}')
    print(f'Ratios U/N min/max={(u/n).min():.9f}/{(u/n).max():.9f}')
    print(f'Sampled directed edges per resident, max allowing W rounding={np.max(u*(w+.005)/n):.9f}')
    regress(y, la, x, states, 'primary')
    rounding(a, w, x)
    regress(y, x, la, states, 'logN holding logA')
    regress(y, x, x-la, states, 'sum slopes: density test')
    regress(np.log(u/n), la, x, states, 'log(U/N) outcome')
    regress(y-np.log((u-1)/(n-1)), la, x, states, 'uniform sampling model')
    regress(y, np.log(vector(dense)), x, states, 'dense area')
    regress(y, np.log(values(sample, 'surfaceOfAdministrativeArea km2')), x, states, 'administrative area')
    for year, pop in populations.items():
        predictor = np.log(vector(pop))
        if year != 2010:
            regress(y, la, predictor, states, f'W~A given N{year}')
        beta, half, leave = regress(la, predictor, None, states, f'A~N{year}')
        mean = w.mean()
        # Compare a hypothetical mean W to the model, avoiding a pole at beta=1.
        contrast = beta + 1/mean - 1
        linearized = beta - leave - (w-mean)/((len(w)-1)*mean**2)
        upper = beta + half
        limit = 'unbounded' if upper >= 1 else f'{1/(1-upper):.9f}'
        print(f'  transform={1/(1-beta):.9f} positive-branch HC3 endpoints={1/(1-beta+half):.9f}/{limit}')
        print(f'  beta + 1/mean(W) - 1 = {contrast:+.9f} linearized joint HC3 se={np.linalg.norm(linearized):.9f}')

    graph_completions(n, a, w, u)
    partial_identification(populations, codes, area, sample)
    ambiguous, = (r for r in rows if r['Code'] not in codes)
    for code, count, label in [(2303501, ambiguous['Population 2010'], 'CE area, workbook N'),
                               (4104808, ambiguous['Population 2010'], 'PR area, workbook N'),
                               (2303501, populations[2010][2303501], 'CE area and N'),
                               (4104808, populations[2010][4104808], 'PR area and N')]:
        regress(np.append(y, np.log(ambiguous['K'])), np.append(la, np.log(area[code])),
                np.append(x, np.log(count)), np.append(states, code//100000), label)


if __name__ == '__main__':
    paired(*inputs())
