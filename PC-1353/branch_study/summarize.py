"""Summarize paired kinetic branches using pin layouts as the replicate unit."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, t


HERE = Path(__file__).resolve().parent
SEEDS = range(135320, 135335)
PLACEMENTS = ('offsite', 'lattice')
MODES = ('open', 'isolated', 'frozen')
METRICS = ('near', 'far', 'excess')
BOOTSTRAP_SEED = 135350
RESAMPLES = 20000


def write_csv(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summary(x, indices):
    x = np.asarray(x, dtype=float)
    if x.shape != (15,) or not np.isfinite(x).all():
        raise ValueError('Expected a finite value for each of 15 matched seed pairs')
    mean = x.mean()
    se = x.std(ddof=1) / np.sqrt(len(x))
    halfwidth = t.ppf(0.975, len(x) - 1) * se
    bootstrap = np.quantile(x[indices].mean(axis=1), [0.025, 0.975])
    positive = int((x > 0).sum())
    negative = int((x < 0).sum())
    p_value = binomtest(positive, positive + negative).pvalue if positive + negative else 1.0
    leave_one_out = (x.sum() - x) / (len(x) - 1)
    return {'n': len(x), 'mean': mean, 'se': se, 't_low': mean - halfwidth,
            't_high': mean + halfwidth, 'boot_low': bootstrap[0], 'boot_high': bootstrap[1],
            'positive': positive, 'negative': negative, 'sign_p': p_value,
            'minimum': x.min(), 'maximum': x.max(), 'loo_low': leave_one_out.min(),
            'loo_high': leave_one_out.max()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='Pool the original and remaining blocks')
    args = parser.parse_args()
    dense = {(r['start'], r['seed']): r
             for r in json.loads((HERE / 'baseline_check.json').read_text())}
    if len(dense) != 30:
        raise ValueError('Expected 30 verified baselines')
    rows = []
    for seed in SEEDS:
        for placement in PLACEMENTS:
            row = {'seed': seed, 'placement': placement}
            observed = {}
            for mode in MODES:
                path = HERE / 'series' / f'{placement}-{seed}' / mode / 'complete.json'
                result = json.loads(path.read_text())
                result['accepted_jump2'] = float(np.load(path.parent / 'stats.npy')[:, 7].sum())
                if (result['start'] != placement or result['seed'] != seed
                        or result['mode'] != mode or result['blocks'] != [0, 5, 10, 15]
                        or result['source_sha256'] != dense[placement, seed]['source_sha256']):
                    raise ValueError(f'Unexpected branch output {path}')
                expected_checks = 576 if mode == 'open' else 12
                if result['graph_checks'] != expected_checks or result['energy_error'] > 1e-6:
                    raise ValueError(f'Failed branch audit in {path}')
                if args.full:
                    remaining_path = (HERE / 'series_remaining' / f'{placement}-{seed}' /
                                      mode / 'complete.json')
                    remaining = json.loads(remaining_path.read_text())
                    remaining['accepted_jump2'] = float(
                        np.load(remaining_path.parent / 'stats.npy')[:, 7].sum())
                    if (remaining['start'] != placement or remaining['seed'] != seed
                            or remaining['mode'] != mode
                            or remaining['blocks'] != [1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14]
                            or remaining['source_sha256'] != result['source_sha256']
                            or remaining['binary_sha256'] != result['binary_sha256']):
                        raise ValueError(f'Unexpected branch output {remaining_path}')
                    expected_checks = 1728 if mode == 'open' else 36
                    if remaining['graph_checks'] != expected_checks or remaining['energy_error'] > 1e-6:
                        raise ValueError(f'Failed branch audit in {remaining_path}')
                    for measures in ('measure', 'open_measure'):
                        for band in ('near', 'far'):
                            prefix = result[measures]
                            extra = remaining[measures]
                            total_sum = sum(prefix[band + '_block_sums']) + sum(extra[band + '_block_sums'])
                            total_count = sum(prefix[band + '_block_counts']) + sum(extra[band + '_block_counts'])
                            prefix[band] = total_sum / total_count
                        result[measures]['excess'] = (result[measures]['near'] -
                                                      result[measures]['far'])
                    for metric in ('attempts', 'accepted', 'graph_proposals', 'vetoes',
                                   'accepted_swaps', 'accepted_jump2'):
                        result[metric] += remaining[metric]
                    result['energy_error'] = max(result['energy_error'], remaining['energy_error'])
                observed[mode] = result
                for metric in METRICS:
                    row[f'{mode}_{metric}'] = result['measure'][metric]
                for metric in ('attempts', 'accepted', 'graph_proposals', 'vetoes',
                               'accepted_swaps', 'energy_error'):
                    row[f'{mode}_{metric}'] = result[metric]
                row[f'{mode}_jump2_per_attempt'] = result['accepted_jump2'] / result['attempts']
            for mode in ('isolated', 'frozen'):
                for metric in METRICS:
                    np.testing.assert_allclose(observed[mode]['open_measure'][metric],
                                               observed['open']['measure'][metric],
                                               atol=1e-12, rtol=0)
                    row[f'{mode}_reduction_{metric}'] = (
                        row[f'open_{metric}'] - row[f'{mode}_{metric}'])
            for metric in METRICS:
                row[f'frozen_vs_isolated_{metric}'] = (row[f'isolated_{metric}'] -
                                                       row[f'frozen_{metric}'])
                row[f'open_minus_dense_{metric}'] = (row[f'open_{metric}'] -
                                                    dense[placement, seed][metric])
            rows.append(row)
    suffix = '_full' if args.full else ''
    write_csv(HERE / f'series_rows{suffix}.csv', rows)
    vectors = {(r['placement'], r['seed']): r for r in rows}
    indices = np.random.default_rng(BOOTSTRAP_SEED).integers(15, size=(RESAMPLES, 15))
    summaries = []
    for condition in ('open', 'isolated', 'frozen', 'isolated_reduction',
                      'frozen_reduction', 'frozen_vs_isolated', 'open_minus_dense'):
        for metric in METRICS:
            by_placement = {p: np.array([vectors[p, seed][f'{condition}_{metric}']
                                         for seed in SEEDS]) for p in PLACEMENTS}
            by_placement['paired'] = by_placement['offsite'] - by_placement['lattice']
            for placement, values in by_placement.items():
                summaries.append({'condition': condition, 'metric': metric,
                                  'placement': placement, **summary(values, indices)})
    write_csv(HERE / f'summary{suffix}.csv', summaries)
    for row in summaries:
        if row['condition'] in ('open', 'isolated_reduction', 'frozen_reduction',
                                'frozen_vs_isolated'):
            print(f"{row['condition']:20} {row['metric']:6} {row['placement']:7} "
                  f"{row['mean']:+.6f} [{row['t_low']:+.6f}, {row['t_high']:+.6f}] "
                  f"bootstrap [{row['boot_low']:+.6f}, {row['boot_high']:+.6f}] "
                  f"positive {row['positive']}/15")
    for placement in PLACEMENTS:
        for mode in ('isolated', 'frozen'):
            subset = [r for r in rows if r['placement'] == placement]
            vetoes = sum(r[f'{mode}_vetoes'] for r in subset)
            proposals = sum(r[f'{mode}_graph_proposals'] for r in subset)
            attempts = sum(r[f'{mode}_attempts'] for r in subset)
            print(f'{placement:7} {mode:8} vetoed {vetoes}/{proposals} topology proposals '
                  f'and {vetoes}/{attempts} total attempts')
        subset = [r for r in rows if r['placement'] == placement]
        for mode in MODES:
            accepted = sum(r[f'{mode}_accepted'] for r in subset)
            attempts = sum(r[f'{mode}_attempts'] for r in subset)
            jump2 = np.mean([r[f'{mode}_jump2_per_attempt'] for r in subset])
            print(f'{placement:7} {mode:8} acceptance {accepted / attempts:.9f} '
                  f'and squared jump per attempt {jump2:.9f}')


if __name__ == '__main__':
    main()
