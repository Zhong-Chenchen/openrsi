"""Audit all per-layout budgets and estimate paired contribution ratios."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

import numpy as np

from assess import write_csv


def read(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--primary', type=Path, default=Path('results/series-summary/primary.csv'))
    parser.add_argument('--cold', type=Path, default=Path('results/event-series-cold'))
    parser.add_argument('--warm', type=Path, default=Path('results/event-series-warm'))
    parser.add_argument('--out', type=Path, default=Path('results/event-series-check'))
    args = parser.parse_args()
    primary = {(r['start'], r['seed'], r['stage']): r for r in read(args.primary)}
    expected_seeds = tuple(range(135320, 135335))
    maxima = Counter()
    census_rows = budget_rows = events_checked = 0
    proportions = []
    rng = np.random.default_rng(135350)
    resamples = rng.integers(15, size=(20000, 15))

    def close(label, value, target):
        error = abs(float(value) - float(target))
        maxima[label] = max(maxima[label], error)
        if error > 1e-8:
            raise AssertionError((label, value, target, error))

    for stage, folder in enumerate((args.cold, args.warm)):
        counts = read(folder / 'counts.csv')
        footprints = read(folder / 'footprints.csv')
        if len(counts) != 30 or len(footprints) != 30 * 12:
            raise ValueError(f'Incomplete results in {folder}')
        actual = {(r['start'], int(r['seed'])) for r in counts}
        expected = {(start, seed) for start in ('offsite', 'lattice') for seed in expected_seeds}
        if actual != expected:
            raise ValueError(f'Unexpected layout set in {folder}')
        for census in counts:
            start, seed = census['start'], census['seed']
            events = read(folder / 'layouts' / f'{start}-{seed}-T{stage}' / 'events.csv')
            names = Counter(r['event'] for r in events)
            for name in ('birth', 'death', 'split', 'join', 'glide'):
                if names[name] != int(census[name]):
                    raise AssertionError((start, seed, stage, name))
            deaths = {(int(e['frame']), e['participants']) for e in events if e['event'] == 'death'}
            undone = sum((int(e['frame']) + 1, e['participants']) in deaths
                         for e in events if e['event'] == 'birth')
            if undone != int(census['birth_undo_next']):
                raise AssertionError((start, seed, stage, 'birth_undo_next'))
            for name in ('split', 'join'):
                family = [event for event in events if event['event'] == name]
                checks = {'short': sum(int(e['span_steps']) >= 3 for e in family),
                          'tau': sum(int(e['span_steps']) >= 9 for e in family),
                          'wide': sum(int(e['span_steps']) >= 9 and float(e['max_gap_b']) >= 3
                                      for e in family),
                          'edge': sum(int(e['censored']) and int(e['span_steps']) < 9
                                      for e in family)}
                for suffix, value in checks.items():
                    if value != int(census[f'{name}_{suffix}']):
                        raise AssertionError((start, seed, stage, name, suffix))
            census_rows += 1
            events_checked += len(events)
        for row in footprints:
            baseline = primary[(row['start'], row['seed'], str(stage))]
            close('excess_vs_primary', row['excess'], baseline['excess'])
            close('centered_closure', float(row['centered_diff']) + float(row['other_diff']),
                  row['excess'])
            close('synchronous_closure', float(row['centered_diff']) - float(row['shifted_diff']),
                  row['synchronous_diff'])
            for region in ('near', 'far'):
                close('fraction', row[f'fraction_{region}'],
                      int(row[f'n_{region}']) / int(row[f'total_{region}']))
                close('incidence_rate', row[f'per_tau_{region}'],
                      9 * int(row[f'incidence_{region}']) / int(row[f'risk_{region}']))
                close('centered_definition', row[f'centered_{region}'],
                      float(row[f'raw_{region}']) - float(baseline['far']) *
                      float(row[f'fraction_{region}']))
            budget_rows += 1
        index = {(r['event'], r['start'], int(r['seed'])): r for r in footprints}
        total = np.array([float(primary[('offsite', str(seed), str(stage))]['excess']) -
                          float(primary[('lattice', str(seed), str(stage))]['excess'])
                          for seed in expected_seeds])
        for name in ('split', 'split_tau', 'split_wide', 'split_halo',
                     'wide_halo', 'unbinding_or_birth'):
            part = np.array([float(index[(name, 'offsite', seed)]['centered_diff']) -
                             float(index[(name, 'lattice', seed)]['centered_diff'])
                             for seed in expected_seeds])
            denominator = total[resamples].mean(axis=1)
            if np.any(denominator <= 0):
                raise ValueError('Bootstrap denominator crosses zero')
            sample_ratio = part[resamples].mean(axis=1) / denominator
            lo, hi = np.quantile(sample_ratio, [.025, .975])
            proportions.append(dict(stage=stage, event=name, paired_total=total.mean(),
                                    paired_part=part.mean(), ratio=part.mean()/total.mean(),
                                    bootstrap_low=lo, bootstrap_high=hi,
                                    minimum_bootstrap_denominator=denominator.min()))
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / 'proportions.csv', proportions)
    (args.out / 'aggregate.json').write_text(json.dumps(
        dict(census_rows=census_rows, event_rows=events_checked, budget_rows=budget_rows,
             maximum_absolute_errors=dict(maxima)), indent=2) + '\n')
    print(census_rows, 'censuses,', events_checked, 'event rows,', budget_rows, 'budgets')
    print('Maximum absolute errors', dict(maxima))
    for row in proportions:
        print(row['stage'], row['event'], 'ratio', round(row['ratio'], 6),
              'bootstrap 95%', round(row['bootstrap_low'], 6), round(row['bootstrap_high'], 6))


if __name__ == '__main__':
    main()
