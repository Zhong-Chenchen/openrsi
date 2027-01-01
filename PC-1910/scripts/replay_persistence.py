"""Independent JARVIS check, with exact enumeration of the five-formula bootstrap."""
import csv
import hashlib
from itertools import product
import json
import math
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'evidence'
ACCEPTED = DATA / 'accepted-13890'
SIZES = (20000, 55000)


def rows(path):
    with path.open(newline='') as src:
        records = list(csv.DictReader(src))
    values = {int(row['row']): row for row in records}
    assert len(values) == len(records) == 463
    return values


def interval(values):
    resamples = sorted(fmean(a) for a in product(values, repeat=len(values)))
    assert len(resamples) == 3125
    def quantile(q):
        rank = (len(resamples) - 1) * q
        m = math.floor(rank)
        return resamples[m] + (rank-m) * (resamples[m+1] - resamples[m])
    return [quantile(.025), quantile(.975)]


def main():
    lock = json.loads((DATA / 'estimates/J5-lock.json').read_text())
    for path, expected in lock.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected
    labels = rows(DATA / 'pairwise/labels-J5.csv')
    y = {i: float(r['native']) for i, r in labels.items()}
    coverage = rows(DATA / 'coverage/J5.csv')
    panels = {}
    for size in SIZES:
        table = rows(ACCEPTED / f'accepted-{size}.csv')
        assert set(table) == set(coverage) == set(y)
        assert all(r['poor'] == coverage[i][f'poor{size}'] and r['sites'] == coverage[i]['sites']
                   for i, r in table.items())
        panels['accepted_retrain', size] = {i:float(r['forecast']) for i, r in table.items()}
        for variant in ('graph', 'composition'):
            local = rows(DATA / f'estimates/J5-{size}-{variant}.csv')
            assert set(local) == set(y)
            panels[variant, size] = {i:float(r['ensemble']) for i, r in local.items()}
    members = {}
    for i, row in coverage.items():
        pair = members.setdefault(row['formula'], [[], []])
        if 2 * int(row['poor20000']) < int(row['sites']):
            pair[0].append(i)
        elif 2 * int(row['poor55000']) >= int(row['sites']):
            pair[1].append(i)
    support = [v for _, v in sorted(members.items()) if all(v)]
    assert len(support) == 5 and sum(len(a)*len(b) for a,b in support) == 21
    reference = json.loads((ACCEPTED / 'check_output.json').read_text())['fixed']
    results = dict(formulas=5, pairs=21, tolerance=.1, bootstrap_size=3125)
    for method in ('accepted_retrain', 'graph', 'composition'):
        deltas, saved = [], {}
        for size in SIZES:
            residual = {i: value - y[i] for i, value in panels[method, size].items()}
            difference = []
            gain = []
            for low, high in support:
                difference.append(fmean(abs(residual[i]) for i in high) -
                                  fmean(abs(residual[i]) for i in low))
                gain.append(fmean(abs(y[i] - y[j]) - abs(residual[i] - residual[j])
                                  for i in low for j in high))
            deltas.append(gain)
            saved[size] = dict(high_minus_low=fmean(difference), gap_advantage=fmean(gain),
                               high_minus_low_interval=interval(difference))
            if method == 'accepted_retrain':
                for metric, estimate in [('advantage', fmean(gain)), ('high_minus_low', fmean(difference))]:
                    assert abs(estimate - reference[str(size)][metric]['mean']) < 1.e-12
        changes = [b - a for a, b in zip(*deltas)]
        saved['paired_change'] = fmean(changes)
        saved['exact_interval'] = interval(changes)
        if method == 'accepted_retrain':
            assert abs(fmean(changes) - reference['change']['mean']) < 1.e-12
        results[method] = saved
    for j, group in enumerate(['fixed_low', 'fixed_high']):
        items = [i for side in support for i in side[j]]
        record = {}
        for i in items:
            record[coverage[i]['id']] = {model: [abs(panels[model, n][i] - y[i]) for n in SIZES]
                                         for model in ('accepted_retrain', 'graph', 'composition')}
        both = {model: sorted(k for k, r in record.items() if max(r[model]) < .1)
                for model in ('accepted_retrain', 'graph', 'composition')}
        joint = sorted(set(both['accepted_retrain']) & set(both['graph']))
        results[group] = dict(rows=len(items), persistent=both, shared_graphs=joint,
                              shared_graphs_outside_composition=sorted(set(joint)-set(both['composition'])),
                              absolute_errors=record)
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
