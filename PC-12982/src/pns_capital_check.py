#!/usr/bin/env python3
"""Independently check descriptive capital means and area exponents."""

import csv
from pathlib import Path

import numpy as np
from scipy.stats import t


ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / 'results' / 'pns2013_capitals.csv'
DISTRICT = '5300108'


def area_fit(rows):
    population = np.log([float(row['population_2013']) for row in rows])
    area = np.log([float(row['urban_area_km2_2019']) for row in rows])
    design = np.column_stack((np.ones(len(rows)), population))
    q, r = np.linalg.qr(design)
    coefficients = np.linalg.solve(r, q.T @ area)
    residuals = area - design @ coefficients
    leverages = np.sum(q * q, axis=1)
    projection = np.linalg.solve(r, q.T)
    robust_se = np.linalg.norm(projection[1] * residuals / (1 - leverages))
    half_width = t.ppf(.975, len(rows) - 2) * robust_se
    return coefficients[1], coefficients[1] - half_width, coefficients[1] + half_width


def transformed_interval(lower, upper):
    if lower < 1 < upper:
        return f'(-inf, {1 / (1 - upper):+.9f}] U [{1 / (1 - lower):+.9f}, +inf)'
    if lower == 1 or upper == 1:
        return 'endpoint at pole; report one-sided limits'
    return f'[{1 / (1 - lower):+.9f}, {1 / (1 - upper):+.9f}]'


def main():
    with TABLE.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 27 or len({row['code'] for row in rows}) != 27:
        raise ValueError('expected 27 distinct capital domains')
    print('Exploratory capital-domain comparison; area 2019, population and survey 2013')
    print('Survey outcomes are discussion partners and lack a same-city or contact-window restriction.')
    for label, subset in (
        ('26 capitals excluding Federal District', [row for row in rows if row['code'] != DISTRICT]),
        ('27 including Federal District', rows),
    ):
        means = np.array([float(row['weighted_total_mean']) for row in subset])
        beta, lower, upper = area_fit(subset)
        leave_one_out = [area_fit(subset[:i] + subset[i + 1:])[0] for i in range(len(subset))]
        print(label)
        print('  n:', len(subset), 'discussion mean range:',
              f'{means.min():.9f}', f'{means.max():.9f}', 'city mean:', f'{means.mean():.9f}')
        print('  beta area~population:', f'{beta:.9f}',
              'city HC3 95%:', f'[{lower:.9f}, {upper:.9f}]')
        print('  transformed 1/(1-beta):', f'{1 / (1 - beta):.9f}',
              'inverted interval:', transformed_interval(lower, upper))
        print('  beta leave-one-out min/max:',
              f'{min(leave_one_out):.9f}', f'{max(leave_one_out):.9f}')
    print('No random draws; seed = none.')


if __name__ == '__main__':
    main()
