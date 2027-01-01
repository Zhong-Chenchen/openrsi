"""Independently recompute the fixed cross-bin gap result from the row tables."""
import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def table(path):
    with (ROOT / path).open(newline='', encoding='utf-8') as src:
        return list(csv.DictReader(src))


def check(task):
    geometry = 'J5' if task == 'U5' else task
    coverage = table(f'evidence/coverage/{geometry}.csv')
    labels = {r['row']: r for r in table(f'evidence/pairwise/labels-{geometry}.csv')}
    preds = {}
    for size in (20000, 55000):
        for model in ('graph', 'composition'):
            path = f'evidence/estimates/{task}-{size}-{model}.csv'
            preds[size, model] = {r['row']: float(r['ensemble']) for r in table(path)}
    by_formula = defaultdict(lambda: [[], []])
    for r in coverage:
        row = r['row']
        sites = int(r['sites'])
        label = float(labels[row]['uniform' if task == 'U5' else 'native'])
        item = (row, label)
        if int(r['poor20000']) / sites < .5:
            by_formula[r['formula']][0].append(item)
        if int(r['poor55000']) / sites >= .5:
            by_formula[r['formula']][1].append(item)
    effects = []
    total_pairs = 0
    for low, high in by_formula.values():
        if not low or not high:
            continue
        values = []
        for size in (20000, 55000):
            pair_gains = []
            for low_id, low_y in low:
                for high_id, high_y in high:
                    target_gap = high_y-low_y
                    prediction_gap = preds[size, 'graph'][high_id]-preds[size, 'graph'][low_id]
                    pair_gains.append(abs(target_gap)-abs(prediction_gap-target_gap))
            values.append(sum(pair_gains)/len(pair_gains))
        effects.append(values)
        total_pairs += len(low)*len(high)
    summary = table('evidence/pairwise/summary.csv')
    for index, endpoint in enumerate(('20000', '55000', 'change')):
        record, = [r for r in summary if r['task'] == task and r['cohort'] == 'LLxHH'
                   and r['seed'] == 'ensemble' and r['endpoint'] == endpoint
                   and r['metric'] == 'zero_minus_graph_gap_mae']
        expected = sum((v[index] if index < 2 else v[1]-v[0]) for v in effects)/len(effects)
        assert int(record['formulas']) == len(effects)
        assert int(record['pairs']) == total_pairs
        assert abs(float(record['estimate'])-expected) < 1e-12
        print(task, endpoint, 'formulas', len(effects), 'pairs', total_pairs,
              'independent_estimate', f'{expected:.12f}', 'PASS')


if __name__ == '__main__':
    for name in ('U5', 'J5', 'M5'):
        check(name)
