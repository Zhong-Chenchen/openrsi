#!/usr/bin/env python3
"""Audit matched capital statistics and their pre-specified sensitivities."""

import argparse
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import tarfile
import zipfile

import numpy as np
import openpyxl
import scipy
from scipy.stats import norm, t


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '.cache/pns_paired_robust_replay'
INPUTS = {
    'paired': ROOT / 'results/pns_cdr_paired/paired_capitals.csv',
    'paired_results': ROOT / 'results/pns_cdr_paired/results.json',
    'pns_summary': ROOT / 'results/pns2013_capitals.csv',
    'joint_city': ROOT / 'results/pns2013_design_capitals.csv',
    'joint_covariance': ROOT / 'results/pns2013_design_covariance.csv',
    'fixed_weight_covariance': ROOT / 'results/pns_cdr_paired_robust/fixed_weight_covariance.csv',
    'fixed_target_covariance': ROOT / 'results/pns_cdr_paired_robust/poststratified_covariance.csv',
    'alternative_city_results': ROOT / 'results/pns_cdr_paired_robust/survey_design_estimates.json',
    'phone_witness': ROOT / 'results/calibration_audit_terra_witness.csv',
    'linkage': ROOT / 'results/linkage.csv',
    'population_census_2010': ROOT / '.cache/literature/n2010.json',
    'population_estimates': ROOT / '.cache/literature/est.json',
    'urban_area': ROOT / '.cache/literature/a2019.json',
    'phone_archive': ROOT / '.cache/literature/mobile-src.tar.gz',
    'pns_archive': ROOT / '.cache/pns2013/PNS_2013.zip',
    'plan': ROOT / 'notes/pns_paired_robust_plan.md',
    'audit_code': Path(__file__).resolve(),
}


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as source:
        return list(csv.DictReader(source))


def keyed(rows, field):
    result = {row[field]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f'Duplicate {field}')
    return result


def ibge_series(path, variable, year):
    entries = json.loads(path.read_text(encoding='utf-8'))
    variable_data = next(entry for entry in entries if entry['id'] == variable)
    if len(variable_data['resultados']) != 1:
        raise ValueError('Unexpected IBGE series structure')
    return {entry['localidade']['id']: entry['serie'][year]
            for entry in variable_data['resultados'][0]['series']}


def read_covariance(path, states):
    table = keyed(read_csv(path), 'state')
    matrix = np.array([[float(table[state][other]) for other in states] for state in states])
    asymmetry = float(np.max(np.abs(matrix - matrix.T)))
    minimum_eigenvalue = float(np.min(np.linalg.eigvalsh(matrix)))
    if asymmetry > 1e-13 or minimum_eigenvalue < -1e-12:
        raise ValueError(f'Covariance check failed for {path}')
    return matrix, {
        'max_asymmetry': asymmetry,
        'minimum_eigenvalue': minimum_eigenvalue,
        'maximum_absolute_off_diagonal': float(np.max(np.abs(matrix - np.diag(np.diag(matrix))))),
    }


def fit(population, area, outcome):
    x = np.column_stack((np.ones(len(population)), np.log(population), np.log(area)))
    q, r = np.linalg.qr(x, mode='reduced')
    projection = np.linalg.solve(r, q.T)
    coefficient = projection @ outcome
    residual = outcome - x @ coefficient
    leverage = np.sum(q ** 2, axis=1)
    if np.any(leverage >= 1.0 - 1e-12):
        raise ValueError('Leverage is too close to one for HC3')
    scaled_residual = residual / (1.0 - leverage)
    covariance = (projection * scaled_residual) @ (projection * scaled_residual).T
    se = float(np.sqrt(covariance[2, 2]))
    degrees = len(outcome) - x.shape[1]
    critical = t.ppf(0.975, degrees)
    return {
        'population_slope': float(coefficient[1]),
        'area_slope': float(coefficient[2]),
        'hc3_se': se,
        'hc3_df': degrees,
        'hc3_t95': [float(coefficient[2] - critical * se), float(coefficient[2] + critical * se)],
    }, {'projection': projection, 'residual': residual, 'leverage': leverage, 'x': x}


def summarize_results(paired, means, populations, area):
    survey_outcome = np.log(means)
    phone_outcome = np.log(np.array([float(row['phone_w']) for row in paired]))
    results = {}
    internals = {}
    for name, outcome in (('pns', survey_outcome), ('phone', phone_outcome),
                          ('difference', survey_outcome - phone_outcome)):
        results[name], internals[name] = fit(populations, area, outcome)
    difference = results['pns']['area_slope'] - results['phone']['area_slope']
    if abs(results['difference']['area_slope'] - difference) > 1e-11:
        raise ValueError('Paired area slope differs from difference of slopes')
    return results, internals


def process_survey_archive(states):
    accumulators = {state: {'weight': 0.0, 'weighted_sum': 0.0, 'n': 0,
                            'weight_times_98': 0.0, 'individuals_98': 0, 'fields_98': 0}
                    for state in states}
    with zipfile.ZipFile(INPUTS['pns_archive']) as archive, archive.open('PNS_2013.txt') as data:
        for line in data:
            if (line[38:39] != b'1' or line[29:31] != b'01'
                    or line[39:40] != b'1' or line[520:521] != b'1'):
                continue
            state = line[0:2].decode('ascii')
            if state not in accumulators:
                continue
            family = int(line[543:545].strip())
            friend = int(line[545:547].strip())
            weight = float(line[1404:1418].strip())
            if weight <= 0 or min(family, friend) < 0 or max(family, friend) > 98:
                raise ValueError('Invalid survey outcome or weight')
            cell = accumulators[state]
            cell['n'] += 1
            cell['weight'] += weight
            cell['weighted_sum'] += weight * (family + friend)
            fields = (family == 98) + (friend == 98)
            cell['individuals_98'] += fields > 0
            cell['fields_98'] += fields
            cell['weight_times_98'] += weight * 98 * fields
    return accumulators


def verify_phone_workbook(paired):
    with tarfile.open(INPUTS['phone_archive']) as archive:
        workbook_bytes = archive.extractfile('data-scaling.xlsx').read()
    workbook = openpyxl.load_workbook(io.BytesIO(workbook_bytes), read_only=True, data_only=True)
    try:
        rows = workbook['Completo'].iter_rows(max_row=101, max_col=28, values_only=True)
        headings = next(rows)
        source = keyed([dict(zip(headings, row)) for row in rows], 'Code')
    finally:
        workbook.close()
    for row in paired:
        original = source[int(row['ibge_code'])]
        if not math.isclose(float(original['K']), float(row['phone_w']), rel_tol=0, abs_tol=1e-12):
            raise ValueError('Phone workbook W mismatch')
        if int(original['Users']) != int(row['phone_sample_users']):
            raise ValueError('Phone workbook user count mismatch')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pns-archive', type=Path, default=INPUTS['pns_archive'])
    args = parser.parse_args()
    INPUTS['pns_archive'] = args.pns_archive
    OUT.mkdir(parents=True, exist_ok=True)
    threads = {name: os.environ.get(name) for name in
               ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS')}
    if set(threads.values()) != {'1'}:
        raise ValueError('All four thread limits must equal 1')

    hashes = {name: file_hash(path) for name, path in INPUTS.items()}
    expected_archive = '623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913'
    if hashes['pns_archive'] != expected_archive:
        raise ValueError('Unexpected PNS archive hash')
    old = json.loads(INPUTS['paired_results'].read_text(encoding='utf-8'))
    for original, name in (('pns', 'pns_summary'), ('design', 'joint_city'),
                           ('covariance', 'joint_covariance'), ('phone', 'phone_witness'),
                           ('linkage', 'linkage')):
        if old['inputs_sha256'][original] != hashes[name]:
            raise ValueError(f'Original paired input hash changed for {name}')

    paired = read_csv(INPUTS['paired'])
    if len(paired) != 26 or len(keyed(paired, 'state')) != 26 or len(keyed(paired, 'ibge_code')) != 26:
        raise ValueError('Expected 26 distinct state/capital pairs')
    states = [row['state'] for row in paired]
    if '53' in states:
        raise ValueError('Federal District unexpectedly included')
    survey_table = keyed(read_csv(INPUTS['pns_summary']), 'state')
    joint_table = keyed(read_csv(INPUTS['joint_city']), 'state')
    alternative = json.loads(INPUTS['alternative_city_results'].read_text(encoding='utf-8'))
    alternative_table = keyed(alternative['city_estimates'], 'state')
    links = keyed([row for row in read_csv(INPUTS['linkage']) if row['link'] == 'matched'], 'code')
    witnesses = {(row['control_year'], row['code']): row for row in read_csv(INPUTS['phone_witness'])
                 if row['graph_year'] == '2010'}
    census = ibge_series(INPUTS['population_census_2010'], '93', '2010')
    population_2013 = ibge_series(INPUTS['population_estimates'], '9324', '2013')
    population_2019 = ibge_series(INPUTS['population_estimates'], '9324', '2019')
    area_data = ibge_series(INPUTS['urban_area'], '12749', '2019')
    sources = {'2010': census, '2013': population_2013, '2019': population_2019}
    for row in paired:
        state, code = row['state'], row['ibge_code']
        survey, joint, link = survey_table[state], joint_table[state], links[code]
        if survey['code'] != code or joint['code'] != code or link['source_code'] != code:
            raise ValueError('State/city identifier mismatch')
        if survey['city'] != row['city'] or joint['city'] != row['city'] or link['city'] != row['city']:
            raise ValueError('City name mismatch')
        if int(row['pns_sample_n']) != int(survey['sample_n']) or int(row['pns_sample_n']) != int(joint['sample_n']):
            raise ValueError('Survey sample size mismatch')
        means = [float(row[name]) for name in ('pns_weighted_family_mean', 'pns_weighted_friend_mean', 'pns_weighted_total_mean')]
        if abs(means[0] + means[1] - means[2]) > 1e-12:
            raise ValueError('PNS components do not sum to the city total')
        if abs(means[2] - float(survey['weighted_total_mean'])) > 1e-12 or abs(means[2] - float(joint['mean'])) > 1e-12:
            raise ValueError('PNS city mean mismatch')
        if int(row['population_2013']) != int(population_2013[code]):
            raise ValueError('2013 population mismatch')
        if float(row['urban_area_km2_2019']) != float(area_data[code]):
            raise ValueError('2019 urban area mismatch')
        for year, source in sources.items():
            witness = witnesses[(year, code)]
            if int(witness['n_control']) != int(source[code]):
                raise ValueError('Population witness does not agree with IBGE')
            if float(witness['w']) != float(row['phone_w']) or float(witness['area2019']) != float(area_data[code]):
                raise ValueError('Phone or area differs across population-year witness rows')
    verify_phone_workbook(paired)

    accumulators = process_survey_archive(states)
    means = np.array([float(row['pns_weighted_total_mean']) for row in paired])
    area = np.array([float(row['urban_area_km2_2019']) for row in paired])
    population = np.array([int(row['population_2013']) for row in paired], dtype=float)
    raw_means = np.array([accumulators[state]['weighted_sum'] / accumulators[state]['weight'] for state in states])
    max_raw_mean_error = float(np.max(np.abs(raw_means - means)))
    if max_raw_mean_error > 1e-11:
        raise ValueError('Survey raw-record mean mismatch')
    if any(accumulators[state]['n'] != int(row['pns_sample_n']) for state, row in zip(states, paired)):
        raise ValueError('Survey raw-record count mismatch')

    year_results = {}
    for year, source in sources.items():
        year_population = np.array([int(source[row['ibge_code']]) for row in paired], dtype=float)
        year_results[year], _ = summarize_results(paired, means, year_population, area)
    baseline, pieces = summarize_results(paired, means, population, area)
    for key, original_key in (('pns', 'pns'), ('phone', 'phone'), ('difference', 'pns_minus_phone')):
        for value in ('area_slope', 'population_slope', 'hc3_se'):
            if abs(baseline[key][value] - old['regression'][original_key][value]) > 1e-10:
                raise ValueError('Regression result differs from the original')
    projection = pieces['difference']['projection']
    leverage = pieces['difference']['leverage']
    e_pns = pieces['pns']['residual']
    e_phone = pieces['phone']['residual']
    cross_covariance = float(np.sum(projection[2] ** 2 * e_pns * e_phone / (1 - leverage) ** 2))
    hc3_paired_variance = baseline['pns']['hc3_se'] ** 2 + baseline['phone']['hc3_se'] ** 2 - 2 * cross_covariance
    if abs(hc3_paired_variance - baseline['difference']['hc3_se'] ** 2) > 1e-12:
        raise ValueError('Joint HC3 covariance identity failed')
    population_design = np.column_stack((np.ones(len(population)), np.log(population)))
    residual_area = np.log(area) - population_design @ np.linalg.lstsq(population_design, np.log(area), rcond=None)[0]
    fwl = float(residual_area @ (np.log(means) - np.log([float(row['phone_w']) for row in paired]))
                / (residual_area @ residual_area))
    if abs(fwl - baseline['difference']['area_slope']) > 1e-11:
        raise ValueError('Frisch-Waugh-Lovell check failed')

    gradient = projection[2] / means
    finite_differences = []
    for i in range(len(means)):
        epsilon = 1e-5
        plus, minus = means.copy(), means.copy()
        plus[i] += epsilon
        minus[i] -= epsilon
        plus_result, _ = summarize_results(paired, plus, population, area)
        minus_result, _ = summarize_results(paired, minus, population, area)
        finite_differences.append((plus_result['difference']['area_slope'] - minus_result['difference']['area_slope']) / (2 * epsilon))
    gradient_error = float(np.max(np.abs(gradient - np.array(finite_differences))))
    if gradient_error > 1e-8:
        raise ValueError('Finite-difference gradient mismatch')

    covariance_results = {}
    critical = norm.ppf(0.975)
    for label, file_key, se_key in (
            ('joint_estimated_targets', 'joint_covariance', None),
            ('fixed_weights', 'fixed_weight_covariance', 'fixed_weight'),
            ('fixed_adult_targets', 'fixed_target_covariance', 'poststratified_fixed_targets')):
        covariance, diagnostics = read_covariance(INPUTS[file_key], states)
        expected_ses = np.array([float(joint_table[state]['se']) if se_key is None else
                                 float(alternative_table[state][se_key]['standard_error']) for state in states])
        max_se_error = float(np.max(np.abs(np.sqrt(np.diag(covariance)) - expected_ses)))
        if max_se_error > 1e-11:
            raise ValueError(f'Covariance diagonal does not match city SEs for {label}')
        design_se = float(np.sqrt(gradient @ covariance @ gradient))
        slope = baseline['difference']['area_slope']
        covariance_results[label] = {
            **diagnostics, 'maximum_city_se_difference': max_se_error, 'slope_design_se': design_se,
            'slope_design_normal_95': [float(slope - critical * design_se), float(slope + critical * design_se)],
        }
    if abs(covariance_results['joint_estimated_targets']['slope_design_se']
           - old['fixed_city_survey_design_only']['delta_method_se_for_pns_and_difference']) > 1e-11:
        raise ValueError('Fixed-city slope design SE mismatch')

    leave_one_out = []
    for i, row in enumerate(paired):
        keep = np.arange(len(paired)) != i
        reduced, _ = summarize_results([paired[j] for j in np.flatnonzero(keep)], means[keep], population[keep], area[keep])
        difference = reduced['difference']
        leave_one_out.append({
            'excluded_city': row['city'], 'ibge_code': row['ibge_code'],
            'area_slope_difference': difference['area_slope'], 'hc3_se': difference['hc3_se'],
            'hc3_t95_lower': difference['hc3_t95'][0], 'hc3_t95_upper': difference['hc3_t95'][1],
            'baseline_leverage': float(leverage[i]),
        })
    with (OUT / 'leave_one_out.csv').open('w', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=list(leave_one_out[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(leave_one_out)
    most_influential = max(leave_one_out, key=lambda row: abs(row['area_slope_difference'] - baseline['difference']['area_slope']))
    all_zero = means - np.array([accumulators[state]['weight_times_98'] / accumulators[state]['weight'] for state in states])
    if np.any(all_zero <= 0):
        raise ValueError('Hypothetical all-zero outcome must remain positive')
    phone = np.array([float(row['phone_w']) for row in paired])
    area_weights = projection[2]
    lower_means = np.where(area_weights > 0, all_zero, means)
    upper_means = np.where(area_weights < 0, all_zero, means)
    difference_for = lambda values: float(area_weights @ (np.log(values) - np.log(phone)))
    lower_bound, upper_bound = difference_for(lower_means), difference_for(upper_means)
    affected = all_zero < means
    if not lower_bound - 1e-12 <= baseline['difference']['area_slope'] <= upper_bound + 1e-12:
        raise ValueError('Hypothetical 98 sensitivity bounds do not include baseline')
    affected_weight_signs = {
        'positive': int(np.sum(affected & (area_weights > 0))),
        'negative': int(np.sum(affected & (area_weights < 0))),
    }

    results = {
        'metadata': {'input_sha256': hashes, 'random_seed': None, 'thread_limits': threads,
                     'python': platform.python_version(), 'numpy': np.__version__, 'scipy': scipy.__version__,
                     'openpyxl': openpyxl.__version__},
        'checks': {'cities': len(paired), 'survey_complete_interviews': sum(accumulators[s]['n'] for s in states),
                   'maximum_raw_aggregate_mean_difference': max_raw_mean_error,
                   'maximum_finite_difference_gradient_error': gradient_error,
                   'fwl_difference_area_slope': fwl,
                   'paired_hc3_slope_covariance': cross_covariance,
                   'paired_hc3_variance_identity_error': abs(hc3_paired_variance - baseline['difference']['hc3_se'] ** 2),
                   'max_leverage': float(np.max(leverage)),
                   'max_leverage_city': paired[int(np.argmax(leverage))]['city']},
        'population_year_sensitivity': year_results,
        'survey_design_sensitivity': covariance_results,
        'leave_one_out': {
            'minimum_difference': min(item['area_slope_difference'] for item in leave_one_out),
            'maximum_difference': max(item['area_slope_difference'] for item in leave_one_out),
            'negative_difference_count': sum(item['area_slope_difference'] < 0 for item in leave_one_out),
            'confidence_interval_includes_zero_count': sum(item['hc3_t95_lower'] <= 0 <= item['hc3_t95_upper'] for item in leave_one_out),
            'most_influential': most_influential,
        },
        'hypothetical_98_sensitivity': {
            'recorded_98_individuals': sum(accumulators[s]['individuals_98'] for s in states),
            'recorded_98_fields': sum(accumulators[s]['fields_98'] for s in states),
            'affected_cities': int(np.sum(affected)),
            'affected_city_area_weight_signs': affected_weight_signs,
            'all_98_replaced_by_zero': difference_for(all_zero),
            'bound_when_each_98_in_0_to_98': [lower_bound, upper_bound],
            'interpretation': 'Hypothetical recoding, with observed survey weights and all other responses fixed',
        },
    }
    output = json.dumps(results, ensure_ascii=False, indent=2) + '\n'
    (OUT / 'audit_results.json').write_text(output, encoding='utf-8')
    print(output, end='')


if __name__ == '__main__':
    main()
