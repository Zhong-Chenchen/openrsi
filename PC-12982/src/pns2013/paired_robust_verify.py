#!/usr/bin/env python3
"""Verify OLS, city HC3, deletion and design SE with centered scalar formulas."""

import csv
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/pns_cdr_paired_robust'
FILES = {
    'paired': ROOT / 'results/pns_cdr_paired/paired_capitals.csv',
    'witness': ROOT / 'results/calibration_audit_terra_witness.csv',
    'joint': ROOT / 'results/pns2013_design_covariance.csv',
    'fixed_weight': ROOT / 'results/pns_cdr_paired_robust/fixed_weight_covariance.csv',
    'fixed_target': ROOT / 'results/pns_cdr_paired_robust/poststratified_covariance.csv',
    'results': OUT / 'audit_results.json',
    'leave_one_out': OUT / 'leave_one_out.csv',
    'verifier': Path(__file__).resolve(),
}


def rows(path):
    with path.open(newline='', encoding='utf-8') as source:
        return list(csv.DictReader(source))


def fit(population, area, outcome):
    n = len(population)
    p = [math.log(value) for value in population]
    a = [math.log(value) for value in area]
    pbar, abar, ybar = (math.fsum(values) / n for values in (p, a, outcome))
    pc = [value - pbar for value in p]
    ac = [value - abar for value in a]
    yc = [value - ybar for value in outcome]
    pp = math.fsum(value * value for value in pc)
    aa = math.fsum(value * value for value in ac)
    pa = math.fsum(x * y for x, y in zip(pc, ac))
    py = math.fsum(x * y for x, y in zip(pc, yc))
    ay = math.fsum(x * y for x, y in zip(ac, yc))
    determinant = pp * aa - pa * pa
    bp = (aa * py - pa * ay) / determinant
    ba = (pp * ay - pa * py) / determinant
    weights = [(pp * a_i - pa * p_i) / determinant for p_i, a_i in zip(pc, ac)]
    leverage = [1 / n + (aa * p_i ** 2 - 2 * pa * p_i * a_i + pp * a_i ** 2) / determinant
                for p_i, a_i in zip(pc, ac)]
    residual = [y_i - bp * p_i - ba * a_i for y_i, p_i, a_i in zip(yc, pc, ac)]
    se = math.sqrt(math.fsum((weight * error / (1 - h)) ** 2
                             for weight, error, h in zip(weights, residual, leverage)))
    return ba, se, weights


def main():
    paired = rows(FILES['paired'])
    states = [row['state'] for row in paired]
    witness = {(row['control_year'], row['code']): int(row['n_control'])
               for row in rows(FILES['witness']) if row['graph_year'] == '2010'}
    area = [float(row['urban_area_km2_2019']) for row in paired]
    means = [float(row['pns_weighted_total_mean']) for row in paired]
    pns = [math.log(value) for value in means]
    phone = [math.log(float(row['phone_w'])) for row in paired]
    difference = [x - y for x, y in zip(pns, phone)]
    saved = json.loads(FILES['results'].read_text(encoding='utf-8'))
    errors = []
    weights = None
    for year in ('2010', '2013', '2019'):
        population = [witness[(year, row['ibge_code'])] for row in paired]
        for name, outcomes in (('pns', pns), ('phone', phone), ('difference', difference)):
            ba, se, current_weights = fit(population, area, outcomes)
            expected = saved['population_year_sensitivity'][year][name]
            errors.extend((abs(ba - expected['area_slope']), abs(se - expected['hc3_se'])))
            if year == '2013' and name == 'difference':
                weights = current_weights
    population = [witness[('2013', row['ibge_code'])] for row in paired]
    unit_conversion_errors = []
    for outcomes in (pns, phone, difference):
        base_slope, base_se, _ = fit(population, area, outcomes)
        scaled_slope, scaled_se, _ = fit([value / 1_000_000 for value in population],
                                        [value * 1_000_000 for value in area], outcomes)
        unit_conversion_errors.extend((abs(scaled_slope - base_slope), abs(scaled_se - base_se)))
    errors.extend(unit_conversion_errors)
    deletion_rows = {row['ibge_code']: row for row in rows(FILES['leave_one_out'])}
    for i, row in enumerate(paired):
        keep = [j for j in range(len(paired)) if j != i]
        ba, se, _ = fit([population[j] for j in keep], [area[j] for j in keep], [difference[j] for j in keep])
        expected = deletion_rows[row['ibge_code']]
        errors.extend((abs(ba - float(expected['area_slope_difference'])), abs(se - float(expected['hc3_se']))))
    gradient = [weight / mean for weight, mean in zip(weights, means)]
    for name, saved_name in (('joint', 'joint_estimated_targets'), ('fixed_weight', 'fixed_weights'),
                             ('fixed_target', 'fixed_adult_targets')):
        table = {row['state']: row for row in rows(FILES[name])}
        variance = math.fsum(gradient[i] * float(table[state][other]) * gradient[j]
                             for i, state in enumerate(states) for j, other in enumerate(states))
        errors.append(abs(math.sqrt(variance) - saved['survey_design_sensitivity'][saved_name]['slope_design_se']))
    maximum = max(errors)
    if maximum > 1e-10:
        raise AssertionError(f'Independent scalar check exceeds tolerance: {maximum}')
    hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in FILES.items()}
    print(json.dumps({'maximum_absolute_difference': maximum, 'comparisons': len(errors),
                      'maximum_population_and_area_unit_conversion_difference': max(unit_conversion_errors),
                      'method': 'centered scalar OLS, leverage and HC3, direct full survey covariance',
                      'input_sha256': hashes, 'random_seed': None}, indent=2))


if __name__ == '__main__':
    main()
