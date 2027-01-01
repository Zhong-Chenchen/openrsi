#!/usr/bin/env python3
"""Independent standard-library audit of Cheon's Li15Si4 summaries."""
import bisect
import csv
import hashlib
import itertools
import re
import statistics
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKSPACE = ROOT.parent
RAW = ROOT / 'sources/raw'
OUT = Path(__file__).resolve().parent
FILES = {
    'default': 'Li15Si4_02_summary.txt',
    'Li+CG': 'Li15Si4_02_fa_summary.txt',
    'k=0.5': 'Li15Si4_02_k_summary.txt',
    'k=1.0': 'Li15Si4_02_k2_summary.txt',
    'POTIM=0.8': 'Li15Si4_02_p_summary.txt',
}
ARMS = list(FILES)
COMPARATORS = ARMS[:-1]
TARGET = ARMS[-1]
EXPECTED = {
    'default': (5000, 4916, 4299, 548, 69, '812.51'),
    'Li+CG': (800, 798, 675, 114, 9, '787.60'),
    'k=0.5': (800, 799, 678, 112, 9, '820.59'),
    'k=1.0': (800, 800, 690, 100, 10, '853.69'),
    'POTIM=0.8': (800, 800, 781, 8, 11, '525.45'),
}
META = ((3, 'initial_space_group'), (5, 'initial_volume'), (7, 'formula_units'))
SIGN = {1: '+', 0: '0', -1: '-'}


def classify(row):
    if row[1] == '':
        return 'clean'
    if ('Electronic convergence reached: True.' in row[1]
            and 'Ionic convergence reached: False.' in row[1]):
        return 'ionic'
    return 'other'


def read_arm(path):
    records = {}
    with path.open(newline='', encoding='utf-8') as handle:
        for row in csv.reader(handle):
            row = [field.strip() for field in row]
            assert len(row) == 9, (path, row)
            identifier = row[0]
            assert re.fullmatch(r'Li15Si4_02_[0-7][0-9]{5}', identifier), identifier
            assert identifier not in records, (path, identifier)
            kind = classify(row)
            steps = None if row[8] == 'None' else int(row[8])
            if kind in ('clean', 'ionic'):
                assert steps is not None and 1 <= steps <= 2000
            records[identifier] = {'row': row, 'kind': kind, 'steps': steps}
    return records


def details(values):
    return ','.join(sorted(values)) if values else '-'


def summary(values):
    if not values:
        return 'n=0'
    return ('n={} min={} median={} mean={:.8f} max={}'
            .format(len(values), min(values), statistics.median(values),
                    statistics.mean(values), max(values)))


def sign_intervals(values):
    result = []
    start = 1
    previous = (values[0] > 0) - (values[0] < 0)
    for cap, value in enumerate(values[1:], start=2):
        sign = (value > 0) - (value < 0)
        if sign != previous:
            result.append((start, cap - 1, previous))
            start, previous = cap, sign
    result.append((start, len(values), previous))
    return result


def stable_cap(gaps):
    if gaps[-1] <= 0:
        return None
    failures = [i for i, gap in enumerate(gaps, start=1) if gap <= 0]
    return failures[-1] + 1 if failures else 1


def first_cap(gaps):
    return next((i for i, gap in enumerate(gaps, start=1) if gap > 0), None)


def summary_path(name):
    original = RAW / name
    if original.is_file():
        return original
    if name.endswith('_p_summary.txt'):
        return OUT.parent / 'paired' / name
    return OUT / 'summaries' / name


def main():
    provenance = [
        WORKSPACE / 'research/cache/join-night.txt',
        WORKSPACE / 'datasets/physics-commons-git/tasks/PC-001909/environment/task/task.md',
        ROOT / 'sources/text/2012.02920.txt',
        WORKSPACE / 'research/verification/PC-1909/protocol.md',
    ]
    print('INPUT SHA256')
    for path in provenance:
        if path.is_file():
            print(hashlib.sha256(path.read_bytes()).hexdigest(), path.relative_to(WORKSPACE))
        else:
            print('Optional provenance absent', path.relative_to(WORKSPACE))
    baseline = OUT.parent / 'li15_budget' / 'source_baseline.txt'
    expected = dict(line.split() for line in baseline.read_text().splitlines() if '_summary.txt ' in line)
    for name in FILES.values():
        path = summary_path(name)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == expected[name], name
        print(digest, path.relative_to(WORKSPACE))

    data = {arm: read_arm(summary_path(filename)) for arm, filename in FILES.items()}
    print()
    print('TABLE 1 BASELINES')
    for arm in ARMS:
        records = data[arm]
        counts = Counter(record['kind'] for record in records.values())
        steps = [record['steps'] for record in records.values() if record['kind'] == 'clean']
        average = statistics.mean(steps)
        attempt, completed, clean, ionic, other, mean = EXPECTED[arm]
        assert (len(records), counts['clean'], counts['ionic'], counts['other']) == (
            completed, clean, ionic, other)
        assert f'{average:.2f}' == mean
        ionic_steps = Counter(record['steps'] for record in records.values()
                              if record['kind'] == 'ionic')
        assert set(ionic_steps) == {2000}, (arm, ionic_steps)
        others = Counter()
        for record in records.values():
            if record['kind'] == 'other':
                status = re.sub(r'/mnt/[^ ]+', '<path>', record['row'][1])
                others[status] += 1
        print(f'{arm}: attempted={attempt} completed={completed} missing={attempt-completed} '
              f'clean={clean} ionic={ionic} other={other} clean_mean={average:.8f} '
              f'Table1_mean={mean} ionic_steps={dict(ionic_steps)}')
        for status, count in sorted(others.items()):
            print(f'  other_status n={count}: {status}')

    target_ids = set(data[TARGET])
    assert len(target_ids) == 800
    assert target_ids == set(data['k=1.0'])
    blocks = {n: {identifier for identifier in target_ids
                  if int(identifier[-6:]) // 100000 == n} for n in range(8)}
    assert all(len(block) == 100 for block in blocks.values())
    print()
    print('PAIRING AND MISSING IDS')
    for arm in ARMS:
        missing = target_ids - set(data[arm])
        print(f'{arm}: intersection={len(target_ids)-len(missing)} '
              f'missing_from_arm={len(missing)} IDs={details(missing)}')
    print('POTIM and k=1.0 have identical ID sets; eight ID blocks have 100 IDs each.')
    print()
    print('ALL PAIRWISE TEXTUAL INITIAL-FIELD CHECKS')
    for left, right in itertools.combinations(ARMS, 2):
        overlap = set(data[left]) & set(data[right])
        print(f'{left} vs {right}: common_IDs={len(overlap)}')
        for index, label in META:
            equal, missing, different = [], [], []
            for identifier in sorted(overlap):
                a = data[left][identifier]['row'][index]
                b = data[right][identifier]['row'][index]
                if a in ('', 'None') or b in ('', 'None'):
                    missing.append(identifier)
                elif a == b:
                    equal.append(identifier)
                else:
                    different.append((identifier, a, b))
            print(f'  {label}: exact_match={len(equal)} unavailable={len(missing)} '
                  f'different={len(different)} unavailable_IDs={details(missing)}')
            for identifier, a, b in different:
                print(f'    DIFFERENT {identifier}: {a!r} vs {b!r}')
            assert not different, (left, right, label, different)

    groups = {'all': target_ids}
    for block, identifiers in blocks.items():
        groups[f'ID_{block}xxxxx'] = identifiers
    for size in ('1', '2'):
        groups[f'formula_units_{size}'] = {
            identifier for identifier in target_ids
            if data[TARGET][identifier]['row'][7] == size
        }
    unknown_size = target_ids - groups['formula_units_1'] - groups['formula_units_2']
    print()
    print('GROUPS')
    for name, identifiers in groups.items():
        print(f'{name}: n={len(identifiers)}')
    print(f'formula_units_unrecorded: n={len(unknown_size)} IDs={details(unknown_size)}')
    for identifier in sorted(unknown_size):
        fields = {arm: data[arm][identifier]['row'][7]
                  for arm in ARMS if identifier in data[arm]}
        print(f'  {identifier}: available_formula_units={fields}')

    print()
    print('OBSERVED DEFAULT TO POTIM TERMINAL TRANSITIONS')
    transitions = Counter()
    for identifier in target_ids:
        default = data['default'].get(identifier)
        left = default['kind'] if default is not None else 'missing'
        right = data[TARGET][identifier]['kind']
        transitions[(left, right)] += 1
    for left in ('clean', 'ionic', 'other', 'missing'):
        print(left, ' '.join(f'{right}={transitions[(left, right)]}'
                             for right in ('clean', 'ionic', 'other', 'missing')))
    assert sum(transitions.values()) == 800

    step_deltas, energy_deltas, extreme_energies = [], [], []
    for identifier in sorted(target_ids & set(data['default'])):
        default = data['default'][identifier]
        target = data[TARGET][identifier]
        if default['kind'] != 'clean' or target['kind'] != 'clean':
            continue
        size = int(target['row'][7])
        assert size in (1, 2) and default['row'][7] == str(size)
        energies = []
        for record in (default, target):
            value = record['row'][2]
            assert value.endswith(' eV')
            energies.append(Decimal(value[:-3]))
        difference = (energies[1] - energies[0]) / Decimal(19 * size)
        step_difference = target['steps'] - default['steps']
        step_deltas.append(step_difference)
        energy_deltas.append(difference)
        if abs(difference) >= Decimal('0.01'):
            extreme_energies.append((identifier, size, difference, step_difference))
    print()
    print('COMMON CLEAN TERMINATIONS, POTIM MINUS DEFAULT')
    print('steps', summary(step_deltas))
    print('steps fewer/equal/more:', sum(x < 0 for x in step_deltas),
          sum(x == 0 for x in step_deltas), sum(x > 0 for x in step_deltas))
    print('energy eV/atom', summary(energy_deltas))
    print('energy lower/equal/higher:', sum(x < 0 for x in energy_deltas),
          sum(x == 0 for x in energy_deltas), sum(x > 0 for x in energy_deltas))
    print('energy difference <=-0.01 / >=+0.01 eV/atom:',
          sum(x <= Decimal('-0.01') for x in energy_deltas),
          sum(x >= Decimal('0.01') for x in energy_deltas))
    for identifier, size, difference, step_difference in extreme_energies:
        print(f'  {identifier} formula_units={size} '
              f'energy_delta_eV_atom={difference:.12f} step_delta={step_difference}')

    print()
    print('SHARED TOTAL IONIC STEP BUDGET')
    target_records = [data[TARGET][identifier] for identifier in target_ids]
    actual_successes = sum(r['kind'] == 'clean' for r in target_records)
    actual_clean_cost = sum(r['steps'] for r in target_records if r['kind'] == 'clean')
    charged_other = len(target_records) - actual_successes
    total_budget = actual_clean_cost + 2000 * charged_other
    print(f'POTIM clean_successes={actual_successes} clean_step_sum={actual_clean_cost} '
          f'nonclean_charged_2000={charged_other} total_step_upper={total_budget}')
    cheapest = []
    unavailable = []
    for identifier in sorted(target_ids):
        candidates = []
        for arm in COMPARATORS:
            record = data[arm].get(identifier)
            if record is None or record['kind'] == 'other':
                candidates.append((0, arm, 'optimistic_unknown'))
            elif record['kind'] == 'clean':
                candidates.append((record['steps'], arm, 'observed_clean'))
        if candidates:
            cost, arm, kind = min(candidates)
            cheapest.append((cost, identifier, arm, kind))
        else:
            unavailable.append(identifier)
    cheapest.sort()
    prefix = [0]
    for cost, identifier, arm, kind in cheapest:
        prefix.append(prefix[-1] + cost)
    maximum = bisect.bisect_right(prefix, total_budget) - 1
    assert 0 <= maximum <= len(cheapest)
    print('One fastest comparator candidate per ID; missing/other cost zero, '
          'ionic-false provides no candidate. Unselected IDs cost zero.')
    print(f'candidate_IDs={len(cheapest)} unavailable_IDs={len(unavailable)} '
          f'IDs={details(unavailable)}')
    print(f'zero_cost_candidates={sum(cost == 0 for cost, _, _, _ in cheapest)} '
          f'positive_cost_candidates={sum(cost > 0 for cost, _, _, _ in cheapest)}')
    print(f'best_successes_under_budget={maximum} minimum_cost_for_best={prefix[maximum]} '
          f'slack={total_budget-prefix[maximum]} '
          f'minimum_cost_for_next={prefix[maximum+1] if maximum < len(cheapest) else None}')
    target_cost = prefix[actual_successes] if actual_successes <= len(cheapest) else None
    print(f'minimum_cost_for_{actual_successes}_successes={target_cost}')
    print('optimal selected arm counts:', dict(sorted(Counter(x[2] for x in cheapest[:maximum]).items())))
    print('optimal selected evidence counts:', dict(sorted(Counter(x[3] for x in cheapest[:maximum]).items())))
    for index in sorted({actual_successes-1, actual_successes, maximum-1, maximum}):
        if 0 <= index < len(cheapest):
            print(f'  candidate_rank={index+1} cost_id_arm_kind={cheapest[index]} '
                  f'prefix_cost={prefix[index+1]}')

    print()
    print('BUDGET BOUNDS')
    print('POTIM lower=count(clean step<=cap). Competitor upper=group size minus '
          'clean terminations later than cap minus ionic-false records reaching cap.')
    print('All other records and missing IDs are credited at step 1 in competitor upper.')
    csv_path = OUT / 'budget_curves.csv'
    with csv_path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        columns = ['group', 'n', 'cap', 'potim_observed']
        for arm in COMPARATORS:
            columns += [f'{arm}_observed', f'{arm}_upper', f'{arm}_margin']
        writer.writerow(columns + ['all_four_strict'])
        for group_name, identifiers in groups.items():
            n = len(identifiers)
            clean_steps, ionic_steps = {}, {}
            for arm in ARMS:
                clean_steps[arm] = sorted(
                    data[arm][identifier]['steps'] for identifier in identifiers
                    if identifier in data[arm] and data[arm][identifier]['kind'] == 'clean'
                )
                ionic_steps[arm] = sorted(
                    data[arm][identifier]['steps'] for identifier in identifiers
                    if identifier in data[arm] and data[arm][identifier]['kind'] == 'ionic'
                )
            gaps = {arm: [] for arm in COMPARATORS}
            upper_at_end = {}
            print()
            print(f'GROUP {group_name} n={n}')
            for cap in range(1, 2001):
                target_count = bisect.bisect_right(clean_steps[TARGET], cap)
                line = [group_name, n, cap, target_count]
                if group_name == 'all':
                    direct = sum(1 for identifier in identifiers
                                 if data[TARGET][identifier]['kind'] == 'clean'
                                 and data[TARGET][identifier]['steps'] <= cap)
                    assert direct == target_count
                for arm in COMPARATORS:
                    observed = bisect.bisect_right(clean_steps[arm], cap)
                    later_clean = len(clean_steps[arm]) - observed
                    ionic_reaching_cap = (len(ionic_steps[arm])
                                          - bisect.bisect_left(ionic_steps[arm], cap))
                    upper = n - later_clean - ionic_reaching_cap
                    if group_name == 'all':
                        direct = 0
                        for identifier in identifiers:
                            record = data[arm].get(identifier)
                            if record is None or record['kind'] == 'other':
                                direct += 1
                            elif record['kind'] == 'clean' and record['steps'] <= cap:
                                direct += 1
                            elif record['kind'] == 'ionic' and record['steps'] < cap:
                                direct += 1
                        assert direct == upper, (cap, arm, direct, upper)
                    gap = target_count - upper
                    gaps[arm].append(gap)
                    line.extend([observed, upper, gap])
                    if cap == 2000:
                        upper_at_end[arm] = upper
                all_strict = all(gaps[arm][-1] > 0 for arm in COMPARATORS)
                writer.writerow(line + [int(all_strict)])
                if cap in (250, 500, 1000, 1500, 2000):
                    print(f'  cap={cap}: POTIM_observed={target_count}; ' + '; '.join(
                        f'{arm} observed={line[4+3*i]} upper={line[5+3*i]} '
                        f'margin={line[6+3*i]}' for i, arm in enumerate(COMPARATORS)))
            for arm in COMPARATORS:
                intervals = sign_intervals(gaps[arm])
                print(f'  {arm}: first_strict={first_cap(gaps[arm])} '
                      f'stable_strict={stable_cap(gaps[arm])} '
                      f'positive_caps={sum(g > 0 for g in gaps[arm])} '
                      f'zero_caps={sum(g == 0 for g in gaps[arm])} '
                      f'negative_caps={sum(g < 0 for g in gaps[arm])} '
                      f'gap_min={min(gaps[arm])} gap_max={max(gaps[arm])} '
                      f'upper_at_2000={upper_at_end[arm]}')
                print('    sign_intervals:', ' '.join(
                    f'{start}-{end}:{SIGN[sign]}' for start, end, sign in intervals))
            joint_gaps = [min(gaps[arm][i] for arm in COMPARATORS)
                          for i in range(2000)]
            largest_end_upper = max(upper_at_end.values())
            if largest_end_upper < len(clean_steps[TARGET]):
                fastest_against_2000 = clean_steps[TARGET][largest_end_upper]
            else:
                fastest_against_2000 = None
            print('  ALL FOUR:',
                  f'first_strict={first_cap(joint_gaps)} '
                  f'stable_strict={stable_cap(joint_gaps)} '
                  f'positive_caps={sum(g > 0 for g in joint_gaps)} '
                  f'zero_caps={sum(g == 0 for g in joint_gaps)} '
                  f'negative_caps={sum(g < 0 for g in joint_gaps)} '
                  f'max_competitor_upper_2000={largest_end_upper} '
                  f'min_POTIM_cap_beating_all_2000={fastest_against_2000}')
            print('    all_four_sign_intervals:', ' '.join(
                f'{start}-{end}:{SIGN[sign]}'
                for start, end, sign in sign_intervals(joint_gaps)))
    print()
    print('For the all-ID group, every sorted-count value was also checked by direct iteration.')
    print('Full per-cap output: verification/li15_budget_independent/budget_curves.csv')


if __name__ == '__main__':
    main()
