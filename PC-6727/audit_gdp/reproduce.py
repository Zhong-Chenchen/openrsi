"""Independent fixed-point likelihood and diagnostics for the two US GDP fits."""
import csv
import hashlib
import io
import json
import math
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy import linalg, stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from count_bound import box_loss, hierarchy_box_certificate, person_certificate, propose


FIT_DIR = ROOT / 'results/us_gdp'
KNN = (1, 4, 8, 16)
MODELS = ('matern_jump', 'exp_jump')


def source_rows(archive, suffix, separator=','):
    path, = [m for m in archive.namelist() if m.endswith('/usa/' + suffix)]
    return list(csv.reader(io.StringIO(archive.read(path).decode()), delimiter=separator))


def rejoin():
    manifest = json.loads((ROOT / 'evidence/inputs.json').read_text())
    archives = []
    for name in ('scaling16.zip', 'scaling.zip'):
        path = ROOT / '.cache/sources' / name
        pin, = [item for item in manifest if item['filename'] == name]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pin['sha256']
        archives.append(ZipFile(path))
    with archives[0] as old, archives[1] as new:
        bea = source_rows(old, 'raw_data/US_metro_gdp_2013.csv')
        census = source_rows(old, 'raw_data/US_metro_pop_2013.csv')
        coords = source_rows(new, 'USA-locations.csv')
        old_table = source_rows(old, 'USmetro_gdp_pop_2013', '\t')[1:]
        table = source_rows(new, 'USmetro_gdp_pop_2013', '\t')[1:]
    assert bea[4][2] == census[3][3] == '2013'
    people = {r[0][:-len(' Metro Area')].strip(): int(r[3].replace(',', ''))
              for r in census if r and r[0].endswith(' Metro Area')}
    totals = {r[1].split(' (Metropolitan Statistical Area)')[0].strip(): (int(r[0]), int(r[2]))
              for r in bea if len(r) == 3 and r[0].isdigit() and int(r[0]) >= 10000}
    assert len(people) == 388 and len(totals) == 381
    assert all(name.endswith(', PR') for name in people.keys() - totals.keys())
    raw = {(people[name], value): (name, code) for name, (code, value) in totals.items()}
    assert len(raw) == len(old_table) == len(table) == len(coords) == 381
    for name, population, amount in old_table:
        assert raw[int(population), float(amount)][0] == name.replace('_', ' ')
    lookup = {r[0].strip(): tuple(float(t) for t in r[-2:]) for r in coords}
    rows = []
    for label, population, amount in table:
        pair = int(population), int(float(amount))
        assert float(amount) == pair[1]
        historical, code = raw[pair]
        name = label.replace('_', ' ').strip()
        states = name.rsplit(',', 1)[1].strip().split('-')
        assert historical.rsplit(',', 1)[1].strip().split('-') == states
        rows.append((*pair, *lookup[name], states[0], code, name != historical, len(states) > 1))
    x, y, lat, lon, state, fips, renamed, multi = map(np.asarray, zip(*rows))
    assert all(len(set(a)) == len(x) for a in (x, lat, lon, fips))
    assert min(x) > 0 and min(y) > 0
    assert sum(y) == int(bea[5][2]) and sum(x) == int(census[6][3].replace(',', ''))
    groups = [np.flatnonzero(state == g) for g in sorted(set(state))]
    inventory = dict(n=len(x), population=int(x.sum()), gdp_musd=int(y.sum()),
                     minimum=int(y.min()), zero=int((y == 0).sum()), renamed=int(renamed.sum()),
                     multistate=int(multi.sum()), states=len(groups),
                     singleton=sum(len(g) == 1 for g in groups), unmatched=len(people) - len(x))
    return x, y, lat, lon, fips, groups, inventory


def geometry(lat, lon):
    a, b = np.deg2rad(lat), np.deg2rad(lon)
    h = np.sin(np.subtract.outer(a, a) / 2) ** 2
    h += np.outer(np.cos(a), np.cos(a)) * np.sin(np.subtract.outer(b, b) / 2) ** 2
    distance = 12742 * np.sqrt(h)
    indices = np.argsort(distance, axis=1)[:, 1:17]
    edges = np.eye(len(lat))[indices[:, 0]]
    adj = edges + edges.T
    degree = adj.sum(axis=1)
    return distance, adj / np.sqrt(np.outer(degree, degree)), indices


def transform(p, model, d, graph):
    argument = d / math.exp(p['log_range'])
    if model == 'matern_jump':
        argument *= math.sqrt(3)
        kernel = (1 + argument) * np.exp(-argument)
    else:
        kernel = np.exp(-argument)
    rho, lam = p['rho'], p['lambda']
    r = rho * kernel + (1 - rho) * (np.eye(len(d)) + lam * graph)
    s = math.exp(p['log_scale'])
    b = linalg.sqrtm(s * s * r)
    assert np.isrealobj(b)
    assert np.max(abs(b - b.T)) < 1e-11
    assert np.max(abs(b @ b.T - s * s * r)) < 1e-11
    return b, r


def mgf(p, b, groups):
    # Sum the two local Gaussian MGFs first, multiply within a state, then integrate states.
    pi, q = [1 / (1 + math.exp(-p[t])) for t in ('logit_prob', 'logit_jump')]
    r2, d, v = math.exp(2 * p['log_ratio']), p['shift'], p['jump_var']
    city = []
    for variance in (1.0, r2):
        city.append((1 - q) * np.exp(variance * b**2 / 2)
                    + q * np.exp((variance + v) * b**2 / 2 + d * b))
    mgf_total = np.ones(len(b))
    for g in groups:
        mgf_total *= (1 - pi) * city[0][:, g].prod(1) + pi * city[1][:, g].prod(1)
    local = np.log1p(q * np.expm1(d * b + v * b**2 / 2)).sum(1)
    variance_sums = np.column_stack([(b[:, g]**2).sum(1) for g in groups])
    region = np.log1p(pi * np.expm1((r2 - 1) * variance_sums / 2)).sum(1)
    psi = region + local + math.exp(2 * p['log_scale']) / 2
    error = np.max(abs(mgf_total * np.exp(-psi) - 1))
    assert error < 1e-11
    return np.log(mgf_total), error


def mixture(p, u):
    pi, q = [1 / (1 + math.exp(-p[t])) for t in ('logit_prob', 'logit_jump')]
    variances = np.array([1, math.exp(2 * p['log_ratio'])])[:, None]
    low = stats.norm(loc=0, scale=np.sqrt(variances))
    high = stats.norm(loc=p['shift'], scale=np.sqrt(variances + p['jump_var']))
    density = (1 - q) * low.pdf(u) + q * high.pdf(u)
    cdf = (1 - q) * low.cdf(u) + q * high.cdf(u)
    return np.array([1 - pi, pi]), density, cdf


def pit(prior, density, cdf, groups, order):
    # The prefix products are unnormalized state probabilities given preceding shocks.
    positions = order.argsort()
    z = np.empty(len(order))
    seq_log = 0.0
    for g in groups:
        idx = g[positions[g].argsort()]
        products = density[:, idx].cumprod(axis=1)
        weights = prior[:, None] * np.column_stack((np.ones(2), products[:, :-1]))
        weights /= weights.sum(axis=0)
        z[idx] = stats.norm.ppf((weights * cdf[:, idx]).sum(axis=0))
        seq_log += np.log((weights * density[:, idx]).sum(axis=0)).sum()
    assert np.isfinite(z).all()
    return z, seq_log


def diagnostics(x, z, neighbors):
    n = len(x)
    assert len(set(z)) == n
    rank_diff = x.argsort().argsort() - z.argsort().argsort()
    rho = 1 - 6 * (rank_diff @ rank_diff) / (n * (n * n - 1))
    shape = stats.normaltest(z).statistic
    k3 = shape + math.atan(rho)**2 * (n - 3) / 1.06
    result = dict(rho=rho, k3=k3, p=stats.chi2.sf(k3, 3), mean=z.mean(), sd=z.std(),
                  ks_stat=stats.kstest(z, 'norm').statistic, ad_stat=stats.anderson(z).statistic)
    for prefix, w in [('', z), ('squared_', z**2)]:
        w = w - w.mean()
        products = w[:, None] * w[neighbors]
        for k in KNN:
            result[prefix + 'I' + str(k)] = products[:, :k].sum() / (k * (w @ w))
    return result


FIELDS = ('c', 'beta', 'log_scale', 'logit_prob', 'log_ratio', 'shift', 'rho',
          'log_range', 'lambda', 'logit_jump', 'jump_var')


def evaluate(row, null, data, geo, references):
    x, y, lat, lon, fips, groups, _ = data
    dist, graph, neighbors = geo
    model = row['model']
    params = {key: row[('null_' if null else '') + key] for key in FIELDS}
    p = {key: float(value) for key, value in params.items()}
    k = len(FIELDS) - int(null)
    if null:
        assert p['beta'] == 1
    else:
        assert k == int(row['k'])
    b, r = transform(p, model, dist, graph)
    log_mean = p['c'] + p['beta'] * (np.log(x) - np.log(x).mean())
    alpha = math.exp(p['c'] - p['beta'] * np.log(x).mean())
    if not null:
        assert abs(alpha - float(row['alpha'])) < 1e-12
    psi, error = mgf(p, b, groups)
    u = linalg.solve(b, np.log(y) - log_mean + psi, assume_a='pos')
    prior, density, cdf = mixture(p, u)
    log_u = sum(math.log(prior @ density[:, g].prod(axis=1)) for g in groups)
    sign, log_det = np.linalg.slogdet(b)
    assert sign == 1
    loglik = log_u - log_det - np.log(y).sum()
    reference = float(row['ll_b1'] if null else row['ll'])
    assert abs(loglik - reference) < 5e-8
    bic = k * math.log(len(y)) - 2 * loglik
    if not null:
        assert abs(bic - float(row['bic'])) < 5e-8
    # Conditional on design, Cov(log Y) = Var(u_i) B B^T. All u_i have the same mean.
    pi = prior[1]
    q = 1 / (1 + math.exp(-p['logit_jump']))
    var_u = 1 + pi * math.expm1(2 * p['log_ratio']) + q * p['jump_var']
    var_u += q * (1 - q) * p['shift']**2
    s = math.exp(p['log_scale'])
    floor_singular = s * math.sqrt((1 - p['rho']) * (1 - p['lambda']))
    arguments = (y, floor_singular, np.linalg.norm(u), abs(p['shift']))
    slack = box_loss(*arguments)
    full_slack = box_loss(*arguments, radius=1)
    certificate = hierarchy_box_certificate(x, y, params, len(groups))
    result = dict(beta=p['beta'], k=k, alpha=alpha, ll=loglik, ll_error=loglik - reference,
                  bic=bic, mgf_max_relative_error=error, psi_min=psi.min(), psi_max=psi.max(),
                  innovation_log_density=log_u, log_det_b=log_det, log_y_sum=np.log(y).sum(),
                  innovation_norm=np.linalg.norm(u), singular_lower=floor_singular,
                  covariance_min_eigenvalue=linalg.eigvalsh(r, subset_by_index=[0, 0])[0],
                  covariance_eigenvalue_lower=(1 - p['rho']) * (1 - p['lambda']),
                  log_response_variance=var_u * s * s,
                  mean_log_corr_nn=r[np.arange(len(x)), neighbors[:, 0]].mean(),
                  mean_log_corr_all=(r.sum() - len(x)) / (len(x) * (len(x) - 1)),
                  box_loss=slack, nearest_log_mass_numerical_lower=loglik - slack,
                  unbiased_box_loss=full_slack,
                  unbiased_log_mass_numerical_lower=loglik - full_slack,
                  certificate=certificate)
    orders = dict(ascending=x.argsort(), descending=(-x).argsort(), latitude=lat.argsort(),
                  longitude=lon.argsort(), fips=fips.argsort())
    diagnostics_rows = []
    for tag, order in orders.items():
        z, log_product = pit(prior, density, cdf, groups, order)
        assert abs(log_product - log_u) < 1e-9
        diag = diagnostics(x, z, neighbors)
        label = model + '_' + tag
        if not null and label in references:
            diff = max(abs(v - float(references[label][key])) for key, v in diag.items())
            assert diff < 1e-8, (label, diff)
        else:
            diff = ''
        diagnostics_rows.append(dict(model=model, fixed=int(null), order=tag, **diag,
                                     seq_ll_error=log_product - log_u, max_ref_error=diff,
                                     squared_rho_x=stats.spearmanr(x, z**2).statistic))
    return result, diagnostics_rows


def csv_rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def main():
    data = rejoin()
    x, y, lat, lon, fips, groups, inventory = data
    geo = geometry(lat, lon)
    fit_rows = {r['model']: r for r in csv_rows(FIT_DIR / 'hierarchy_fits.csv')}
    references = {r['score']: r for r in csv_rows(FIT_DIR / 'hierarchy_diagnostics.csv')}
    baseline = {r['model']: float(r['bic_n']) for r in csv_rows(ROOT / 'results/baseline/fits.csv')
                if r['series'] == 'usa_gdp'}
    assert len(baseline) == 5
    # Auxiliary witnesses, generated independently of the two fitted models.
    total = int(y.sum())
    below, above = (propose(x, total, exponent) for exponent in (1.11, 1.13))
    certificate = person_certificate(x, y, below, above, '1.12')
    report = dict(inventory=inventory, person=certificate, baseline_bic=baseline)
    comparisons = []
    for model in MODELS:
        row = fit_rows[model]
        free, checks = evaluate(row, False, data, geo, references)
        null, null_checks = evaluate(row, True, data, geo, references)
        comparisons.extend(checks + null_checks)
        gain = null['bic'] - free['bic']
        assert abs(gain - float(row['delta_bic'])) < 5e-8
        mass = free['certificate']['unbiased_integer_log_mass_lower']
        # n=381 < exp(6). Omit even the nonnegative person-model penalty.
        upper_bic = 6 * free['k'] - 2 * mass
        lower_person_bic = -2 * certificate['log_probability_upper']
        assert upper_bic < lower_person_bic
        report[model] = dict(free=free, null=null, delta_bic=gain,
                             continuous_bic_gain=min(baseline[t] for t in ('L2', 'L', 'G1', 'G')) - free['bic'],
                             integer_bic_upper=upper_bic, person_bic_lower=lower_person_bic)
        print(model, 'loglik', free['ll'], null['ll'], 'BIC', free['bic'], 'delta', gain)
        print('K3 nominal', {d['order']: round(float(d['p']), 7) for d in checks})
        print('box', free['box_loss'], 'integer BIC upper', upper_bic, 'person lower', lower_person_bic)
    with (HERE / 'checks.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, list(comparisons[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(comparisons)
    with (HERE / 'witnesses.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['msa_fips', 'below', 'above'])
        writer.writerows(zip(fips, below, above, strict=True))
    (HERE / 'results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
