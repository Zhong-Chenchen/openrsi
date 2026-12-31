import csv, hashlib, json, math
from pathlib import Path
import numpy as np
from scipy import stats

root = Path(__file__).resolve().parents[1]
target = root / 'results' / 'us_gdp' / 'hierarchy_mc_6727311'
audit = root / 'audit_bootstrap'
issues = []
def require(ok, msg):
    if not ok:
        issues.append(msg)

def num(v):
    return float(v)

with (target / 'draws.csv').open(newline='') as f:
    draws = list(csv.DictReader(f))
with (target / 'tests.csv').open(newline='') as f:
    tests = list(csv.DictReader(f))
require(len(draws) == 201, f'draw count {len(draws)}')
require(len(tests) == 19, f'test count {len(tests)}')
reps = [int(r['replicate']) for r in draws]
require(reps == list(range(201)), f'replicates are not 0..200: {reps[:3]}..{reps[-3:]}')
require(len(set(reps)) == len(reps), 'duplicate replicate')
for i, row in enumerate(draws):
    require(int(row['starts']) in (1, 2), f'replicate {i} invalid starts {row["starts"]}')
    for k, v in row.items():
        if k in ('replicate', 'starts'):
            continue
        require(math.isfinite(num(v)), f'replicate {i} nonfinite {k}')

measures = list(draws[0])[list(draws[0]).index('k3_ascending'):]
require([r['measure'] for r in tests] == measures, 'measure order mismatch')
for row, measure in zip(tests, measures):
    sims = np.array([num(r[measure]) for r in draws[1:]], dtype=float)
    observed = num(draws[0][measure])
    exceed = int(np.count_nonzero(sims >= observed))
    q025, median, q975 = np.quantile(sims, [.025, .5, .975])
    ci = stats.binomtest(exceed, len(sims)).proportion_ci()
    require(int(row['simulations']) == 200, f'{measure}: simulations')
    require(abs(num(row['value']) - observed) < 1e-12, f'{measure}: observed mismatch')
    require(int(row['exceed']) == exceed, f'{measure}: exceed {row["exceed"]} != {exceed}')
    require(abs(num(row['p']) - (1 + exceed) / 201) < 1e-14, f'{measure}: p mismatch')
    for key, value in [('q025', q025), ('median', median), ('q975', q975),
                       ('mc_lo', ci.low), ('mc_hi', ci.high)]:
        require(abs(num(row[key]) - value) < 5e-14, f'{measure}: {key} mismatch')
    for key, value in row.items():
        if key == 'measure':
            continue
        require(math.isfinite(num(value)), f'{measure}: nonfinite {key}')

# The 15 model parameters are within hierarchy.py's original bounds.
param_bounds = {
    'beta': (.01, 3.), 'log_scale': (math.log(.03), math.log(1.5)),
    'logit_prob': (math.log(.002 / .998), 0.), 'log_ratio': (0., math.log(8.)),
    'shift': (0., 6.), 'rho': (0., .995), 'log_range': (math.log(10.), math.log(8000.)),
    'lambda': (0., .97), 'logit_jump': (math.log(.002 / .998), 0.), 'jump_var': (0., 24.),
}
for i, row in enumerate(draws):
    for name, (lo, hi) in param_bounds.items():
        value = num(row[name])
        require(lo - 1e-10 <= value <= hi + 1e-10,
                f'replicate {i} parameter {name} outside [{lo},{hi}]: {value}')

hashes = {}
for p in [root/'scripts'/'hierarchy_bootstrap.py', target/'draws.csv', target/'tests.csv']:
    hashes[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
report = {
    'model': 'GPT-6.1 Terra ultra', 'draw_rows': len(draws), 'test_rows': len(tests),
    'measures': measures, 'issues': issues, 'hashes': hashes,
    'observed_p': {r['measure']: r['p'] for r in tests},
}
(audit/'hierarchy_bootstrap_audit.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(1 if issues else 0)

