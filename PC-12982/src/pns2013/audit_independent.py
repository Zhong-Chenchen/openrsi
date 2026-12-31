#!/usr/bin/env python3
"""Independently audit PNS capital estimates and PSU variance approximations."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import zipfile

import numpy as np
from scipy.stats import t


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / '.cache/pns2013/PNS_2013.zip'
PREVIOUS = ROOT / '.cache/pns2013/estimates/results.json'
JOINT = ROOT / '.cache/pns2013/joint/joint_results.json'
COVARIANCE = ROOT / '.cache/pns2013/joint/joint_covariance.csv'
AGGREGATES = ROOT / 'results/pns2013_capitals.csv'
OUTPUT = ROOT / '.cache/pns2013/independent_audit.json'
EXPECTED = '623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913'


def age_group(age):
    if age < 25:
        return '1'
    if age < 40:
        return '2'
    if age < 60:
        return '3'
    return '4'


def empty_cell():
    return {'house': 0.0, 'adult': 0.0, 'outcome': 0.0,
            'preweight': 0.0, 'targets': set(), 'state': ''}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pns', type=Path, default=ARCHIVE)
    parser.add_argument('--previous', type=Path, default=PREVIOUS)
    parser.add_argument('--joint', type=Path, default=JOINT)
    parser.add_argument('--covariance', type=Path, default=COVARIANCE)
    parser.add_argument('--aggregates', type=Path, default=AGGREGATES)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    digest = hashlib.sha256(args.pns.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise ValueError(f'Unexpected archive hash {digest}')
    joint = json.loads(args.joint.read_text(encoding='utf-8'))
    previous = json.loads(args.previous.read_text(encoding='utf-8'))
    saved_rows = sorted(joint['city_estimates'], key=lambda row: row['state'])
    states = [row['state'] for row in saved_rows]
    state_index = {state: index for index, state in enumerate(states)}

    psus = {'all': defaultdict(set), 'house': defaultdict(set), 'adult': defaultdict(set)}
    capital_psus = {kind: defaultdict(set) for kind in psus}
    strata_areas = defaultdict(set)
    psu_areas = defaultdict(set)
    cells = defaultdict(empty_cell)
    geo_weight = defaultdict(float)
    geo_preweight = defaultdict(float)
    geo_targets = defaultdict(set)
    geo_domains = defaultdict(set)
    geo_ratio_bounds = defaultdict(lambda: [float('inf'), 0.0])
    adult_ratio_bounds = defaultdict(lambda: [float('inf'), 0.0])
    house_by_psu_geo = defaultdict(float)
    house_by_psu_cell = defaultdict(float)
    adult_by_psu_cell = defaultdict(lambda: [0.0, 0.0])
    interview_status = Counter()
    high_outcomes = Counter()
    adult_by_state = Counter()
    capital_location = defaultdict(Counter)
    capital_location_weight = defaultdict(Counter)
    health_counts = Counter()
    national_adults = 0
    national_weight = 0.0
    good_health_weight = 0.0
    hh_person_count = 0

    with zipfile.ZipFile(args.pns) as archive, archive.open('PNS_2013.txt') as data:
        for line in data:
            state = line[0:2].decode('ascii')
            stratum = (state, line[2:9].decode('ascii'))
            psu = (state, stratum[1], line[9:16].decode('ascii'))
            capital = line[38:39] == b'1'
            psus['all'][stratum].add(psu)
            strata_areas[stratum].add(capital)
            psu_areas[psu].add(capital)
            if capital:
                capital_psus['all'][state].add(psu)
            household = line[29:31] == b'01'
            selected = line[39:40] == b'1'
            completed = selected and line[520:521] == b'1'
            if household and selected and capital:
                interview_status[line[520:521].decode('ascii')] += 1
            if not household:
                continue
            psus['house'][stratum].add(psu)
            if capital:
                capital_psus['house'][state].add(psu)
            if completed:
                psus['adult'][stratum].add(psu)
                if capital:
                    capital_psus['adult'][state].add(psu)

            hh_person_count += 1
            geo = line[1444:1447].decode('ascii')
            weight = float(line[1390:1404].strip())
            preweight = float(line[1362:1376].strip())
            geo_weight[geo] += weight
            geo_preweight[geo] += preweight
            geo_targets[geo].add(float(line[1418:1427].strip()))
            geo_domains[geo].add((state, capital))
            ratio = weight / preweight
            geo_ratio_bounds[geo][0] = min(ratio, geo_ratio_bounds[geo][0])
            geo_ratio_bounds[geo][1] = max(ratio, geo_ratio_bounds[geo][1])
            age = int(line[114:117])
            cell = None
            if age >= 18:
                cell = geo + line[105:106].decode('ascii') + age_group(age)
                cells[cell]['house'] += weight
                cells[cell]['state'] = state
            if capital:
                house_by_psu_geo[(psu, geo)] += weight
                if cell is not None:
                    house_by_psu_cell[(psu, cell)] += weight
            if not completed:
                continue
            recorded_cell = line[1447:1452].decode('ascii')
            if recorded_cell != cell:
                raise ValueError('Adult group differs from geography/sex/age group')
            adult_weight = float(line[1404:1418].strip())
            adult_preweight = float(line[1376:1390].strip())
            national_adults += 1
            national_weight += adult_weight
            health = line[551:552].decode('ascii')
            health_counts[health] += 1
            if health in ('1', '2'):
                good_health_weight += adult_weight
            cell_data = cells[cell]
            cell_data['adult'] += adult_weight
            cell_data['preweight'] += adult_preweight
            cell_data['targets'].add(float(line[1427:1444].strip()))
            ratio = adult_weight / adult_preweight
            adult_ratio_bounds[cell][0] = min(ratio, adult_ratio_bounds[cell][0])
            adult_ratio_bounds[cell][1] = max(ratio, adult_ratio_bounds[cell][1])
            if not capital:
                continue
            family = int(line[543:545])
            friend = int(line[545:547])
            if max(family, friend) > 98:
                raise ValueError('Outcome outside documented range')
            high_outcomes['family_98'] += family == 98
            high_outcomes['friends_98'] += friend == 98
            high_outcomes['either_98'] += family == 98 or friend == 98
            high_outcomes['total_ge_50'] += family + friend >= 50
            adult_by_state[state] += 1
            location = line[37:38].decode('ascii')
            capital_location[state][location] += 1
            capital_location_weight[state][location] += adult_weight
            outcome = family + friend
            cell_data['outcome'] += adult_weight * outcome
            selected_data = adult_by_psu_cell[(psu, cell)]
            selected_data[0] += adult_weight
            selected_data[1] += adult_weight * outcome

    if any(len(domains) != 1 for domains in geo_domains.values()):
        raise ValueError('A calibration geography crosses a capital boundary')
    if any(len(targets) != 1 for targets in geo_targets.values()):
        raise ValueError('Household geography has multiple targets')
    if any(len(cell['targets']) != 1 for cell in cells.values()):
        raise ValueError('Adult cell has multiple targets')
    household_target_error = max(abs(geo_weight[g] - next(iter(values)))
                                 for g, values in geo_targets.items())
    adult_target_error = max(abs(cell['house'] - next(iter(cell['targets'])))
                             for cell in cells.values())
    adult_final_error = max(abs(cell['adult'] - next(iter(cell['targets'])))
                            for cell in cells.values())
    household_ratio_error = max(abs(bound * geo_preweight[g] / next(iter(geo_targets[g])) - 1)
                                for g, bounds in geo_ratio_bounds.items() for bound in bounds)
    adult_ratio_error = max(abs(bound * cells[g]['preweight'] / next(iter(cells[g]['targets'])) - 1)
                            for g, bounds in adult_ratio_bounds.items() for bound in bounds)

    capital_cells = {g: cell for g, cell in cells.items()
                     if next(iter(geo_domains[g[:3]]))[1]}
    group_mean = {g: cell['outcome'] / cell['adult'] for g, cell in capital_cells.items()}
    adult_total = np.zeros(len(states))
    outcome_total = np.zeros(len(states))
    for cell in capital_cells.values():
        i = state_index[cell['state']]
        adult_total[i] += cell['adult']
        outcome_total[i] += cell['outcome']
    means = outcome_total / adult_total

    geographic_term = defaultdict(float)
    for g, cell in capital_cells.items():
        i = state_index[cell['state']]
        geographic_term[(i, g[:3])] += cell['house'] * (group_mean[g] - means[i])
    for key in geographic_term:
        geographic_term[key] /= geo_weight[key[1]]

    # The direct differential retains H_g/S_g even though calibration makes it 1.
    # This is algebraically equivalent to independently perturbing both stages.
    joint_scores = defaultdict(lambda: np.zeros(len(states)))
    fixed_scores = defaultdict(lambda: np.zeros(len(states)))
    post_scores = defaultdict(lambda: np.zeros(len(states)))
    for (psu, geo), weight in house_by_psu_geo.items():
        i = state_index[psu[0]]
        joint_scores[psu][i] -= weight * geographic_term[(i, geo)] / adult_total[i]
    for (psu, group), weight in house_by_psu_cell.items():
        i = state_index[psu[0]]
        joint_scores[psu][i] += weight * (group_mean[group] - means[i]) / adult_total[i]
    for (psu, group), (weight, weighted_outcome) in adult_by_psu_cell.items():
        i = state_index[psu[0]]
        residual = weighted_outcome - group_mean[group] * weight
        joint_scores[psu][i] += cells[group]['house'] / cells[group]['adult'] * residual / adult_total[i]
        post_scores[psu][i] += residual / adult_total[i]
        fixed_scores[psu][i] += (weighted_outcome - means[i] * weight) / adult_total[i]

    def design(scores, kind):
        covariance = np.zeros((len(states), len(states)))
        components = []
        for stratum, members in psus[kind].items():
            if len(members) < 2:
                raise ValueError(f'Singleton {kind} stratum')
            vectors = np.array([scores.get(member, np.zeros(len(states))) for member in members])
            centered = vectors - vectors.mean(axis=0)
            component = len(members) / (len(members) - 1) * (centered.T @ centered)
            covariance += component
            components.append((component, len(members) - 1))
        return covariance, components

    joint_cov, joint_components = design(joint_scores, 'house')
    joint_all_cov, _ = design(joint_scores, 'all')
    fixed_cov, _ = design(fixed_scores, 'adult')
    fixed_house_cov, _ = design(fixed_scores, 'house')
    post_cov, _ = design(post_scores, 'adult')
    post_house_cov, _ = design(post_scores, 'house')
    saved_cov = np.loadtxt(args.covariance, delimiter=',', skiprows=1, usecols=range(1, 28))
    old_by_state = {row['state']: row for row in previous['city_estimates']}

    city_results = []
    for i, row in enumerate(saved_rows):
        state = row['state']
        strata = {stratum for stratum, members in psus['house'].items()
                  if members & capital_psus['house'][state]}
        df = len(capital_psus['house'][state]) - len(strata)
        se = math.sqrt(joint_cov[i, i])
        interval = [float(means[i] - t.ppf(.975, df) * se),
                    float(means[i] + t.ppf(.975, df) * se)]
        variance_of_variance = sum(float(component[i, i]) ** 2 / component_df
                                   for component, component_df in joint_components)
        effective_df = float(joint_cov[i, i]) ** 2 / variance_of_variance
        alternative_interval = [float(means[i] - t.ppf(.975, effective_df) * se),
                                float(means[i] + t.ppf(.975, effective_df) * se)]
        city_results.append({'state': state, 'n': adult_by_state[state],
                             'mean': float(means[i]), 'se': se, 'df': df,
                             'interval': interval,
                             'illustrative_satterthwaite_df': effective_df,
                             'illustrative_satterthwaite_interval': alternative_interval,
                             'house_psus': len(capital_psus['house'][state]),
                             'adult_psus': len(capital_psus['adult'][state]),
                             'all_psus': len(capital_psus['all'][state])})

    composite = {}
    for label, indices in [('26_states', [i for i, state in enumerate(states) if state != '53']),
                           ('27_including_federal_district', list(range(len(states))))]:
        weights = np.zeros(len(states))
        weights[indices] = 1 / len(indices)
        selected_states = {states[i] for i in indices}
        selected_psus = set().union(*(capital_psus['house'][state] for state in selected_states))
        selected_strata = {stratum for stratum, members in psus['house'].items()
                           if members & selected_psus}
        df = len(selected_psus) - len(selected_strata)
        variance = float(weights @ joint_cov @ weights)
        stratum_variances = [(float(weights @ component @ weights), component_df)
                             for component, component_df in joint_components]
        variance_of_variance = sum(value * value / component_df
                                   for value, component_df in stratum_variances)
        effective_df = variance ** 2 / variance_of_variance
        estimate = float(weights @ means)
        standard_error = math.sqrt(variance)
        composite[label] = {
            'mean': estimate, 'se_joint': standard_error, 'df': df,
            'ci95_joint': [estimate - t.ppf(.975, df) * standard_error,
                           estimate + t.ppf(.975, df) * standard_error],
            'se_all_public_psus_zero_for_no_household': math.sqrt(float(weights @ joint_all_cov @ weights)),
            'se_adult_fixed_adult_psus': math.sqrt(float(weights @ fixed_cov @ weights)),
            'se_adult_fixed_household_psus': math.sqrt(float(weights @ fixed_house_cov @ weights)),
            'se_adult_poststratified_adult_psus': math.sqrt(float(weights @ post_cov @ weights)),
            'se_adult_poststratified_household_psus': math.sqrt(float(weights @ post_house_cov @ weights)),
            'illustrative_satterthwaite_df': effective_df,
            'illustrative_satterthwaite_ci95': [
                estimate - t.ppf(.975, effective_df) * standard_error,
                estimate + t.ppf(.975, effective_df) * standard_error],
        }

    with args.aggregates.open(encoding='utf-8', newline='') as handle:
        area_rows = list(csv.DictReader(handle))
    regressions = {}
    for label, selected_rows in [
        ('26_states', [row for row in area_rows if row['state'] != '53']),
        ('27_including_federal_district', area_rows),
    ]:
        x = np.log(np.array([float(row['population_2013']) for row in selected_rows]))
        y = np.log(np.array([float(row['urban_area_km2_2019']) for row in selected_rows]))
        centered_x = x - x.mean()
        slope = float(centered_x @ (y - y.mean()) / (centered_x @ centered_x))
        residual = y - y.mean() - slope * centered_x
        leverage = 1 / len(x) + centered_x ** 2 / (centered_x @ centered_x)
        se = math.sqrt(float(np.sum((centered_x * residual / (1 - leverage)) ** 2))) / float(centered_x @ centered_x)
        critical = float(t.ppf(.975, len(x) - 2))
        beta_ci = [slope - critical * se, slope + critical * se]
        if beta_ci[0] >= 1 or beta_ci[1] >= 1:
            raise ValueError('This audit requires the observed beta interval below one')
        regressions[label] = {'beta': slope, 'hc3_se': se, 'df': len(x) - 2,
                              'beta_ci95': beta_ci,
                              'transformed_point': 1 / (1 - slope),
                              'transformed_ci95': [1 / (1 - beta_ci[0]), 1 / (1 - beta_ci[1])],
                              'beta_diff_from_report': abs(slope - previous['area_regressions'][label]['beta']),
                              'se_diff_from_report': abs(se - previous['area_regressions'][label]['hc3_standard_error'])}
    checks = {
        'input_sha256': digest,
        'household_person_records': hh_person_count,
        'adult_interviews_national': national_adults,
        'national_selected_weight': national_weight,
        'national_health_response_counts': dict(health_counts),
        'national_good_health_weighted_share': good_health_weight / national_weight,
        'adult_interviews_capitals': sum(adult_by_state.values()),
        'capital_selected_interview_status': dict(interview_status),
        'capital_location_by_state': {state: dict(counts) for state, counts in capital_location.items()},
        'capital_location_weight_by_state': {state: dict(counts) for state, counts in capital_location_weight.items()},
        'public_psus_by_state': dict(sorted(Counter(
            psu[0] for members in psus['all'].values() for psu in members).items())),
        'psus': {kind: sum(map(len, groups.values())) for kind, groups in psus.items()},
        'strata': {kind: len(groups) for kind, groups in psus.items()},
        'strata_spanning_capital_and_noncapital': sum(len(values) > 1 for values in strata_areas.values()),
        'psus_spanning_capital_and_noncapital': sum(len(values) > 1 for values in psu_areas.values()),
        'capitals_with_all_public_psus_above_household_psus': {
            state: len(capital_psus['all'][state] - capital_psus['house'][state])
            for state in states if capital_psus['all'][state] - capital_psus['house'][state]},
        'capitals_with_household_psus_above_adult_psus': {
            state: len(capital_psus['house'][state] - capital_psus['adult'][state])
            for state in states if capital_psus['house'][state] - capital_psus['adult'][state]},
        'capital_geographies': len({g[:3] for g in capital_cells}),
        'adult_calibration_cells': len(cells),
        'max_household_target_error': household_target_error,
        'max_adult_target_from_household_error': adult_target_error,
        'max_adult_target_from_selected_error': adult_final_error,
        'max_household_calibration_weight_relative_error': household_ratio_error,
        'max_adult_calibration_weight_relative_error': adult_ratio_error,
        'outcome_extremes': dict(high_outcomes),
        'max_mean_difference_from_joint_report': max(abs(city['mean'] - saved['estimated_targets']['mean'])
                                                     for city, saved in zip(city_results, saved_rows)),
        'max_joint_se_difference_from_report': max(abs(city['se'] - saved['estimated_targets']['standard_error'])
                                                    for city, saved in zip(city_results, saved_rows)),
        'max_joint_ci_difference_from_report': max(
            max(abs(city['interval'][0] - saved['estimated_targets']['ci95_lower']),
                abs(city['interval'][1] - saved['estimated_targets']['ci95_upper']))
            for city, saved in zip(city_results, saved_rows)),
        'max_df_difference_from_report': max(abs(city['df'] - saved['estimated_targets']['degrees_of_freedom'])
                                             for city, saved in zip(city_results, saved_rows)),
        'max_fixed_se_difference_from_report': max(abs(math.sqrt(fixed_cov[i, i]) - old_by_state[state]['fixed_weight']['standard_error'])
                                                   for i, state in enumerate(states)),
        'max_post_se_difference_from_report': max(abs(math.sqrt(post_cov[i, i]) - old_by_state[state]['poststratified_fixed_targets']['standard_error'])
                                                  for i, state in enumerate(states)),
        'max_joint_covariance_difference_from_report': float(np.max(np.abs(joint_cov - saved_cov))),
        'max_cross_city_joint_covariance': float(np.max(np.abs(joint_cov - np.diag(np.diag(joint_cov))))),
    }
    report = {'checks': checks, 'composites': composite, 'area_regressions': regressions,
              'cities': city_results}
    with args.output.open('x', encoding='utf-8') as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write('\n')
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
