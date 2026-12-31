#!/usr/bin/env python3
"""Explore fixed-city survey and paired-city uncertainty for a descriptive difference."""

import argparse
import csv
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import norm, t


ROOT = Path(__file__).resolve().parents[2]
AGGREGATES = ROOT / 'results/pns2013_capitals.csv'
JOINT = ROOT / '.cache/pns2013/joint/joint_results.json'
COVARIANCE = ROOT / 'results/pns2013_design_covariance.csv'
PREVIOUS = ROOT / '.cache/pns2013/estimates/results.json'


def fit(x, y, weights=None):
    if weights is None:
        weights = np.ones(len(x))
    weight_sum = float(weights.sum())
    x_centered = x - float(weights @ x) / weight_sum
    y_centered = y - float(weights @ y) / weight_sum
    denominator = float(weights @ (x_centered * x_centered))
    if denominator <= 1e-14:
        raise ValueError('No usable variation in log population')
    return float(weights @ (x_centered * y_centered)) / denominator


def quantiles(values):
    levels = [0.005, 0.025, 0.5, 0.975, 0.995]
    estimates = np.quantile(values, levels)
    return {str(level): float(value) for level, value in zip(levels, estimates)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--aggregates', type=Path, default=AGGREGATES)
    parser.add_argument('--joint', type=Path, default=JOINT)
    parser.add_argument('--covariance', type=Path, default=COVARIANCE)
    parser.add_argument('--previous', type=Path, default=PREVIOUS)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--draws', type=int, default=200000)
    parser.add_argument('--seed', type=int, default=20261230)
    parser.add_argument('--batch-size', type=int, default=2048)
    args = parser.parse_args()
    if args.draws < 1000 or args.batch_size < 1:
        raise ValueError('Insufficient draws or invalid batch size')

    with args.aggregates.open(encoding='utf-8', newline='') as handle:
        rows = [row for row in csv.DictReader(handle) if row['state'] != '53']
    rows.sort(key=lambda row: row['state'])
    states = [row['state'] for row in rows]
    if len(rows) != 26 or len(set(states)) != 26:
        raise ValueError('Expected 26 distinct state capitals')
    joint = json.loads(args.joint.read_text(encoding='utf-8'))
    previous = json.loads(args.previous.read_text(encoding='utf-8'))
    cities = {row['state']: row for row in joint['city_estimates']}
    with args.covariance.open(encoding='utf-8', newline='') as handle:
        covariance_rows = list(csv.reader(handle))
    covariance_states = covariance_rows[0][1:]
    if [row[0] for row in covariance_rows[1:]] != covariance_states:
        raise ValueError('Covariance matrix row and column orders differ')
    covariance_all = np.array([[float(value) for value in row[1:]]
                               for row in covariance_rows[1:]])
    indices = [covariance_states.index(state) for state in states]
    covariance = covariance_all[np.ix_(indices, indices)]
    if not np.allclose(covariance, covariance.T, rtol=0, atol=1e-14):
        raise ValueError('Survey covariance is not symmetric')

    x = np.log(np.array([float(row['population_2013']) for row in rows]))
    y = np.log(np.array([float(row['urban_area_km2_2019']) for row in rows]))
    means = np.array([float(row['weighted_total_mean']) for row in rows])
    joint_means = np.array([cities[state]['estimated_targets']['mean'] for state in states])
    n = len(means)
    mean = float(means.mean())
    beta = fit(x, y)
    if beta == 1:
        raise ValueError('The observed transform is at its pole')
    transform = 1 / (1 - beta)
    difference = mean - transform
    averaging = np.full(n, 1 / n)
    survey_variance = float(averaging @ covariance @ averaging)
    if survey_variance < 0:
        raise ValueError('Negative survey variance')
    survey_se = math.sqrt(survey_variance)
    survey_df = joint['equal_city_means']['26_states']['estimated_targets']['degrees_of_freedom']
    survey_critical = float(t.ppf(.975, survey_df))
    fixed_interval = [difference - survey_critical * survey_se,
                      difference + survey_critical * survey_se]

    centered_x = x - x.mean()
    residual = y - y.mean() - beta * centered_x
    sum_squares_x = float(centered_x @ centered_x)
    mean_influence = (means - mean) / n
    beta_influence = centered_x * residual / sum_squares_x
    derivative = 1 / (1 - beta) ** 2
    difference_influence = mean_influence - derivative * beta_influence
    influence_mean_variance = float(mean_influence @ mean_influence)
    influence_beta_variance = float(beta_influence @ beta_influence)
    influence_covariance = float(mean_influence @ beta_influence)
    influence_difference_variance = float(difference_influence @ difference_influence)
    influence_independent_variance = influence_mean_variance + derivative ** 2 * influence_beta_variance
    influence_identity_error = abs(influence_difference_variance -
                                   (influence_independent_variance - 2 * derivative * influence_covariance))
    normal_critical = float(norm.ppf(.975))
    influence_difference_se = math.sqrt(influence_difference_variance)

    finite_difference_errors = []
    epsilon = 1e-5
    for i in range(n):
        weights_plus = np.ones(n)
        weights_minus = np.ones(n)
        weights_plus[i] += epsilon
        weights_minus[i] -= epsilon
        beta_plus = fit(x, y, weights_plus)
        beta_minus = fit(x, y, weights_minus)
        mean_plus = float(weights_plus @ means / weights_plus.sum())
        mean_minus = float(weights_minus @ means / weights_minus.sum())
        numeric_mean = (mean_plus - mean_minus) / (2 * epsilon)
        numeric_beta = (beta_plus - beta_minus) / (2 * epsilon)
        numeric_difference = ((mean_plus - 1 / (1 - beta_plus)) -
                              (mean_minus - 1 / (1 - beta_minus))) / (2 * epsilon)
        finite_difference_errors.extend([abs(numeric_mean - mean_influence[i]),
                                         abs(numeric_beta - beta_influence[i]),
                                         abs(numeric_difference - difference_influence[i])])

    rng = np.random.Generator(np.random.PCG64(args.seed))
    bootstrap_mean = np.empty(args.draws)
    bootstrap_beta = np.empty(args.draws)
    degenerate = 0
    for start in range(0, args.draws, args.batch_size):
        count = min(args.batch_size, args.draws - start)
        sample = rng.integers(0, n, size=(count, n))
        sample_x = x[sample]
        sample_y = y[sample]
        sample_x_centered = sample_x - sample_x.mean(axis=1, keepdims=True)
        sample_y_centered = sample_y - sample_y.mean(axis=1, keepdims=True)
        denominator = np.sum(sample_x_centered ** 2, axis=1)
        valid = denominator > 1e-14
        degenerate += int(np.count_nonzero(~valid))
        slopes = np.full(count, np.nan)
        slopes[valid] = (np.sum(sample_x_centered[valid] * sample_y_centered[valid], axis=1)
                         / denominator[valid])
        bootstrap_beta[start:start + count] = slopes
        bootstrap_mean[start:start + count] = np.mean(means[sample], axis=1)
    if degenerate:
        raise ValueError(f'{degenerate} bootstrap samples had no log-population variation')
    exact_poles = int(np.count_nonzero(bootstrap_beta == 1))
    if exact_poles:
        raise ValueError(f'{exact_poles} bootstrap samples exactly equal beta=1')
    bootstrap_transform = 1 / (1 - bootstrap_beta)
    bootstrap_difference = bootstrap_mean - bootstrap_transform

    check_rng = np.random.Generator(np.random.PCG64(args.seed))
    independent_sample = check_rng.integers(0, n, size=(min(512, args.draws), n))
    scalar_errors = []
    for draw, sample in enumerate(independent_sample):
        scalar_beta = fit(x[sample], y[sample])
        scalar_mean = float(sum(means[i] for i in sample) / n)
        scalar_errors.append(abs(scalar_beta - bootstrap_beta[draw]))
        scalar_errors.append(abs(scalar_mean - bootstrap_mean[draw]))

    beta_at_or_above_one = int(np.count_nonzero(bootstrap_beta >= 1))
    near_pole = {str(distance): int(np.count_nonzero(np.abs(1 - bootstrap_beta) < distance))
                 for distance in [0.1, 0.05, 0.02, 0.01, 0.005, 0.001]}
    simulated_covariance = float(np.cov(bootstrap_mean, bootstrap_beta, ddof=1)[0, 1])
    simulated_transform_covariance = float(np.cov(bootstrap_mean, bootstrap_transform, ddof=1)[0, 1])
    bootstrap_difference_variance = float(np.var(bootstrap_difference, ddof=1))
    bootstrap_identity = (float(np.var(bootstrap_mean, ddof=1)) +
                          float(np.var(bootstrap_transform, ddof=1)) - 2 * simulated_transform_covariance)

    leave_one_out = []
    for i in range(n):
        keep = np.arange(n) != i
        leave_beta = fit(x[keep], y[keep])
        leave_mean = float(means[keep].mean())
        leave_one_out.append({'state': states[i], 'city': rows[i]['city'], 'beta': leave_beta,
                              'difference': leave_mean - 1 / (1 - leave_beta)})

    pair_slopes = []
    for i, j in combinations(range(n), 2):
        if abs(x[i] - x[j]) <= 1e-14:
            continue
        pair_slopes.append(((y[i] - y[j]) / (x[i] - x[j]), i, j))
    above_pole = [pair for pair in pair_slopes if pair[0] > 1]
    if above_pole:
        witness_beta, first, second = min(above_pole, key=lambda pair: pair[0] - 1)
        witness_sample = np.array([first] * (n // 2) + [second] * (n // 2))
        witness_refit = fit(x[witness_sample], y[witness_sample])
        witness_mean = float(means[witness_sample].mean())
        witness = {
            'cities': [rows[first]['city'], rows[second]['city']],
            'copies_of_each': n // 2,
            'beta': witness_refit,
            'mean': witness_mean,
            'transform': 1 / (1 - witness_refit),
            'difference': witness_mean - 1 / (1 - witness_refit),
            'exact_probability_of_this_two_city_multiset': math.comb(n, n // 2) / n ** n,
            'pair_vs_refit_absolute_beta_difference': abs(witness_beta - witness_refit),
        }
    else:
        witness = None

    saved_composite = joint['equal_city_means']['26_states']['estimated_targets']
    saved_beta = previous['area_regressions']['26_states']['beta']
    input_paths = [args.aggregates, args.joint, args.covariance, args.previous]
    input_hashes = {str(path.resolve().relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in input_paths}
    report = {
        'inputs_sha256': input_hashes,
        'configuration': {'cities': n, 'rng': 'NumPy Generator PCG64', 'seed': args.seed,
                          'draws': args.draws, 'batch_size': args.batch_size,
                          'bootstrap_unit': 'paired city mean and city log-population/log-area',
                          'federal_district_excluded': True},
        'point': {'mean': mean, 'beta': beta, 'transform': transform, 'difference': difference},
        'fixed_city_survey_design': {
            'variance': survey_variance, 'se': survey_se, 'df': survey_df,
            'ci95': fixed_interval, 'survey_covariance_with_beta': 0.0,
            'interpretation': 'Condition on the 26 cities and treat 2013 population and 2019 area as fixed'},
        'paired_city_influence': {
            'mean_se': math.sqrt(influence_mean_variance),
            'beta_se': math.sqrt(influence_beta_variance),
            'mean_beta_covariance': influence_covariance,
            'mean_beta_correlation': influence_covariance / math.sqrt(influence_mean_variance * influence_beta_variance),
            'transform_derivative': derivative,
            'difference_se': influence_difference_se,
            'difference_ci95_normal': [difference - normal_critical * influence_difference_se,
                                       difference + normal_critical * influence_difference_se],
            'difference_se_if_zero_city_covariance': math.sqrt(influence_independent_variance),
            'variance_identity_error': influence_identity_error,
            'meaning': 'First-order empirical-city bootstrap influence, no finite-sample multiplier'},
        'paired_city_bootstrap': {
            'mean_quantiles': quantiles(bootstrap_mean), 'beta_quantiles': quantiles(bootstrap_beta),
            'transform_quantiles': quantiles(bootstrap_transform),
            'difference_quantiles': quantiles(bootstrap_difference),
            'mean_se': float(np.std(bootstrap_mean, ddof=1)),
            'beta_se': float(np.std(bootstrap_beta, ddof=1)),
            'transform_se': float(np.std(bootstrap_transform, ddof=1)),
            'difference_se': math.sqrt(bootstrap_difference_variance),
            'mean_beta_covariance': simulated_covariance,
            'mean_beta_correlation': float(np.corrcoef(bootstrap_mean, bootstrap_beta)[0, 1]),
            'mean_transform_covariance': simulated_transform_covariance,
            'difference_variance_decomposition_error': abs(bootstrap_difference_variance - bootstrap_identity),
            'beta_min': float(bootstrap_beta.min()), 'beta_max': float(bootstrap_beta.max()),
            'beta_at_or_above_one_count': beta_at_or_above_one,
            'beta_at_or_above_one_share': beta_at_or_above_one / args.draws,
            'absolute_distance_from_beta_one_counts': near_pole,
            'maximum_absolute_transform': float(np.max(np.abs(bootstrap_transform))),
            'zero_crossing_one_sided_95pct_upper_bound': (1 - 0.05 ** (1 / args.draws)) if beta_at_or_above_one == 0 else None,
            'degenerate_log_population_samples': degenerate, 'exact_beta_one_samples': exact_poles},
        'leave_one_out': {
            'minimum_beta': min(leave_one_out, key=lambda row: row['beta']),
            'maximum_beta': max(leave_one_out, key=lambda row: row['beta']),
            'minimum_difference': min(leave_one_out, key=lambda row: row['difference']),
            'maximum_difference': max(leave_one_out, key=lambda row: row['difference'])},
        'pole_support': {
            'distinct_population_pairs': len(pair_slopes),
            'pairs_with_beta_above_one': len(above_pole),
            'two_city_multiset_witness': witness,
            'probability_all_draws_are_the_same_city': n ** (1 - n),
            'interpretation': 'Pair counts are not bootstrap-event probabilities; witness probability is exact for the specified multiset'},
        'validation': {
            'max_city_mean_difference_from_joint_result': float(np.max(np.abs(means - joint_means))),
            'mean_difference_from_joint_result': abs(mean - saved_composite['mean']),
            'survey_se_difference_from_joint_result': abs(survey_se - saved_composite['standard_error']),
            'beta_difference_from_saved_area_fit': abs(beta - saved_beta),
            'maximum_influence_finite_difference_error': max(finite_difference_errors),
            'maximum_scalar_bootstrap_replication_error': max(scalar_errors),
            'max_absolute_cross_city_survey_covariance': float(np.max(np.abs(covariance - np.diag(np.diag(covariance)))))},
    }
    if max(report['validation'].values()) > 1e-8 or influence_identity_error > 1e-12:
        raise AssertionError(json.dumps(report['validation']))
    with args.output.open('x', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write('\n')
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
