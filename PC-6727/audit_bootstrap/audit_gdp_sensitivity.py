import csv, hashlib, json, math
from pathlib import Path
import numpy as np
from scipy.special import expit, logit

root = Path(__file__).resolve().parents[1]
out = root / 'results' / 'us_gdp'
audit = root / 'audit_bootstrap'
expected = [
    ('matern', 'expanded', 'free'), ('matern', 'expanded', 'linear'),
    ('exp', 'expanded', 'free'), ('exp', 'expanded', 'linear'),
    ('matern', 'hetero', 'free'), ('matern', 'hetero', 'linear'),
    ('matern', 'quadratic', 'free'), ('matern', 'hinge', 'free'),
]
with (out / 'sensitivity.csv').open(newline='') as f:
    fits = list(csv.DictReader(f))
with (out / 'sensitivity_starts.csv').open(newline='') as f:
    starts = list(csv.DictReader(f))

issues = []
def require(ok, msg):
    if not ok:
        issues.append(msg)

def f(row, key):
    return float(row[key])

keys = [(r['kernel'], r['kind'], r['constraint']) for r in fits]
require(keys == expected, f'row keys mismatch: {keys!r}')
require(len(fits) == len(expected), f'fit rows {len(fits)}')
require(len(starts) == 27, f'start rows {len(starts)} expected 27')

bounds = {
    'c': (None, None), 'beta': (.01, 3.), 'log_scale': (math.log(.03), math.log(1.5)),
    'logit_prob': (logit(.0001), logit(.9999)), 'log_ratio': (0., math.log(8.)),
    'shift': (-8., 8.), 'rho': (0., .995), 'log_range': (math.log(10.), math.log(8000.)),
    'lambda': (0., .97), 'logit_jump': (logit(.0001), logit(.9999)), 'jump_var': (0., 50.),
}
fields = list(bounds)
for r in fits:
    key = (r['kernel'], r['kind'], r['constraint'])
    n = int(r['n']); k = int(r['k'])
    more = int(r['kind'] == 'hetero' or r['kind'] in ('quadratic', 'hinge'))
    expected_k = 11 + more - int(r['constraint'] == 'linear')
    require(n == 381, f'{key}: n={n}')
    require(k == expected_k, f'{key}: k={k}, expected {expected_k}')
    for name in fields:
        value = f(r, name)
        lo, hi = bounds[name]
        require(math.isfinite(value), f'{key}: nonfinite {name}')
        if lo is not None:
            require(value >= lo - 2e-10, f'{key}: {name} below bound {value}<{lo}')
        if hi is not None:
            require(value <= hi + 2e-10, f'{key}: {name} above bound {value}>{hi}')
    if r['constraint'] == 'linear':
        require(abs(f(r, 'beta') - 1.) < 1e-12, f'{key}: beta is not fixed')
    bic = k * math.log(n) - 2. * f(r, 'll')
    require(abs(bic - f(r, 'bic')) < 5e-8, f'{key}: BIC discrepancy {bic-f(r, "bic")}')
    require(abs(expit(f(r, 'logit_jump')) - f(r, 'jump')) < 2e-12, f'{key}: jump transform')
    require(abs(expit(f(r, 'logit_prob')) - f(r, 'regional')) < 2e-12, f'{key}: regional transform')
    if more:
        require(math.isfinite(f(r, 'extra')), f'{key}: extra is nonfinite')
        if r['kind'] == 'hetero':
            require(-.5 - 2e-10 <= f(r, 'extra') <= .5 + 2e-10,
                    f'{key}: heteroskedastic coefficient outside [-.5,.5]')
    else:
        require(abs(f(r, 'extra')) < 1e-14, f'{key}: extra should be zero')
    require(f(r, 'grad') < 1e-3, f'{key}: projected gradient {f(r, "grad")}')
    trial = [f(s, 'nll') for s in starts if (s['kernel'], s['kind'], s['constraint']) == key]
    require(len(trial) >= 3, f'{key}: missing starts')
    require(all(math.isfinite(v) for v in trial), f'{key}: nonfinite start nll')
    require(abs(min(trial) + f(r, 'll')) < 5e-7,
            f'{key}: best start nll {min(trial)} versus ll {f(r,"ll")}')

for key in expected:
    vals = [int(s['attempt']) for s in starts if (s['kernel'], s['kind'], s['constraint']) == key]
    require(vals == list(range(len(vals))), f'{key}: attempt sequence {vals}')

for label, rows in [('fits', fits), ('starts', starts)]:
    for i, row in enumerate(rows):
        for name, value in row.items():
            if name in ('kernel', 'kind', 'constraint', 'attempt'):
                continue
            try:
                require(math.isfinite(float(value)), f'{label}[{i}] nonfinite {name}')
            except ValueError:
                issues.append(f'{label}[{i}] nonnumeric {name}={value!r}')

manifest = {}
for p in [root/'scripts'/'hierarchy_bootstrap.py', root/'scripts'/'gdp_sensitivity.py',
          out/'sensitivity.csv', out/'sensitivity_starts.csv']:
    manifest[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()

report = {
    'model': 'GPT-6.1 Terra ultra', 'expected_rows': expected,
    'fit_rows': len(fits), 'start_rows': len(starts), 'issues': issues,
    'fit_keys': keys, 'hashes': manifest,
    'observed': [{k: r[k] for k in ('kernel','kind','constraint','n','k','ll','bic','beta','grad','stat_p')} for r in fits],
}
(audit/'gdp_sensitivity_audit.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(1 if issues else 0)
