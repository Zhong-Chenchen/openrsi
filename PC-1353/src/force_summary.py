"""Equal-weight summaries for force, defect occupancy, and selected motion."""
import argparse
import csv
import math
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

from assess import write_csv


def average_rows(rows):
    keys = ('start', 'seed', 'stage', 'gamma', 'tau', 'region')
    groups = {}
    for row in rows:
        group = tuple(row[k] for k in keys)
        groups.setdefault(group, []).append(row)
    result = []
    numeric = [k for k in rows[0] if k not in keys]
    for group, values in groups.items():
        out = dict(zip(keys, group))
        for key in numeric:
            x = np.array([float(row[key]) for row in values], dtype=float)
            out[key] = float(np.nanmean(x)) if np.isfinite(x).any() else np.nan
        out['origins'] = len(values)
        result.append(out)
    return result


def interval(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return dict(n=len(x), mean=float(x.mean()) if len(x) else math.nan,
                    se=math.nan, t_low=math.nan, t_high=math.nan)
    mean = float(x.mean())
    se = float(x.std(ddof=1) / np.sqrt(len(x)))
    half = float(student_t.ppf(.975, len(x)-1) * se)
    return dict(n=len(x), mean=mean, se=se, t_low=mean-half, t_high=mean+half)


def summarize(rows):
    keys = ('start', 'stage', 'gamma', 'tau', 'region', 'metric')
    groups = {}
    fields = ('force', 'force2', 'pin_energy', 'msd', 'fraction_non6', 'fraction_isolated',
              'fraction_bound', 'fraction_other', 'msd_non6', 'msd_isolated', 'msd_bound',
              'msd_regular', 'force_non6', 'force_isolated', 'force_bound', 'force_regular')
    for row in rows:
        for metric in fields:
            group = tuple(row[k] for k in ('start', 'stage', 'gamma', 'tau', 'region')) + (metric,)
            groups.setdefault(group, []).append(float(row[metric]))
    result = []
    for group, values in groups.items():
        row = dict(zip(keys, group))
        row.update(interval(values))
        result.append(row)
    return result


def selection(rows):
    keys = ('start', 'seed', 'stage', 'gamma', 'tau')
    groups = {}
    for row in rows:
        group = tuple(row[k] for k in keys)
        groups.setdefault(group, []).append(row)
    result = []
    fields = ('near_start', 'far_start', 'near_end', 'far_end', 'enter_near', 'leave_near',
              'enter_far', 'leave_far')
    for group, values in groups.items():
        row = dict(zip(keys, group))
        for field in fields:
            row[field] = float(np.mean([float(value[field]) for value in values]))
        row['near_net'] = row['enter_near'] - row['leave_near']
        row['far_net'] = row['enter_far'] - row['leave_far']
        row['near_turnover'] = row['enter_near'] + row['leave_near']
        row['far_turnover'] = row['enter_far'] + row['leave_far']
        result.append(row)
    return result


def contributions(rows):
    keys = ('start', 'seed', 'stage', 'gamma', 'tau')
    grouped = {}
    for row in rows:
        grouped.setdefault(tuple(row[k] for k in keys), {})[row['region']] = row
    categories = ('regular', 'isolated', 'bound', 'other', 'single')
    result = []
    for group, regions in grouped.items():
        if set(regions) != {'near', 'far'}:
            continue
        out = dict(zip(keys, group))
        total = 0.0
        for category in categories:
            near = float(regions['near']['contribution_' + category])
            far = float(regions['far']['contribution_' + category])
            value = near - far
            out['contribution_' + category] = value
            total += value
        out['contribution_total'] = total
        out['measured_excess'] = float(regions['near']['msd']) - float(regions['far']['msd'])
        result.append(out)
    return result


def pooled_contributions(rows):
    keys = ('start', 'seed', 'stage', 'gamma', 'tau')
    grouped = {}
    for row in rows:
        group = tuple(row[k] for k in keys)
        region = row['region']
        data = grouped.setdefault(group, {}).setdefault(region, {'n': 0.0, 'sum': {}})
        count = float(row['n'])
        data['n'] += count
        for category in ('regular', 'isolated', 'bound', 'other', 'single'):
            data['sum'][category] = data['sum'].get(category, 0.0) + count * float(
                row['contribution_' + category])
    result = []
    for group, regions in grouped.items():
        if set(regions) != {'near', 'far'}:
            continue
        out = dict(zip(keys, group))
        total = 0.0
        for category in ('regular', 'isolated', 'bound', 'other', 'single'):
            near = regions['near']['sum'][category] / regions['near']['n']
            far = regions['far']['sum'][category] / regions['far']['n']
            out['contribution_' + category] = near - far
            total += out['contribution_' + category]
        out['contribution_total'] = total
        out['weighting'] = 'pooled_particle_origin'
        result.append(out)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    with (args.folder / 'force_defects.csv').open(newline='') as handle:
        rows = list(csv.DictReader(handle))
    with (args.folder / 'selection_crossings.csv').open(newline='') as handle:
        crossings = list(csv.DictReader(handle))
    means = average_rows(rows)
    write_csv(args.folder / 'force_by_layout.csv', means)
    write_csv(args.folder / 'force_summary.csv', summarize(means))
    write_csv(args.folder / 'selection_by_layout.csv', selection(crossings))
    contribution_rows = contributions(means)
    write_csv(args.folder / 'category_contributions.csv', contribution_rows)
    pooled_rows = pooled_contributions(rows)
    write_csv(args.folder / 'category_contributions_pooled.csv', pooled_rows)
    summary_rows = []
    for stage in sorted({row['stage'] for row in contribution_rows}):
        subset = [row for row in contribution_rows if row['stage'] == stage]
        for metric in ('contribution_regular', 'contribution_isolated', 'contribution_bound',
                       'contribution_other', 'contribution_single', 'contribution_total',
                       'measured_excess'):
            row = dict(stage=stage, gamma=subset[0]['gamma'], tau=subset[0]['tau'], metric=metric)
            row.update(interval([float(item[metric]) for item in subset]))
            summary_rows.append(row)
    write_csv(args.folder / 'category_contribution_summary.csv', summary_rows)
    pooled_summary = []
    for stage in sorted({row['stage'] for row in pooled_rows}):
        subset = [row for row in pooled_rows if row['stage'] == stage]
        for metric in ('contribution_regular', 'contribution_isolated', 'contribution_bound',
                       'contribution_other', 'contribution_single', 'contribution_total'):
            row = dict(stage=stage, gamma=subset[0]['gamma'], tau=subset[0]['tau'], metric=metric)
            row.update(interval([float(item[metric]) for item in subset]))
            pooled_summary.append(row)
    write_csv(args.folder / 'category_contribution_pooled_summary.csv', pooled_summary)
    for row in summarize(means):
        if row['metric'] in ('force', 'msd', 'fraction_non6', 'fraction_isolated', 'fraction_bound'):
            print(row)
