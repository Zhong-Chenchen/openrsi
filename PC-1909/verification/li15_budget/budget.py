"""Compute matched finite-sample completion envelopes using the 800 public Li15Si4 IDs."""
from collections import Counter
import csv
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import median
import sys

from baseline import RAW, TABLE, classify, read_arm

ROOT = Path(__file__).resolve().parent
LIMIT = 2000
COMPARATORS = ('default', 'fa', 'k', 'k2')


def status(arm, job):
    return classify(arm[job]) if job in arm else 'absent'


def start(row):
    return row[3], row[5], row[7]


def audit_starts(arms, ids):
    anchor = arms['p']
    assert ids == arms['k2'].keys()
    assert ids == {f'Li15Si4_02_{block}{i:05}' for block in range(8) for i in range(1, 101)}
    for name, arm in arms.items():
        if name != 'default':
            assert arm.keys() <= ids
        overlap = ids & arm.keys()
        assert all(start(anchor[i]) == start(arm[i]) for i in overlap)
        measured = [start(arm[i]) for i in overlap if arm[i][5] != 'None']
        assert len(measured) == len(set(measured))
        assert all(arm[i][7] in ('1', '2') for i in overlap if arm[i][5] != 'None')
        counts = Counter(status(arm, i) for i in ids)
        print(name, 'matched', len(overlap), 'measured', len(measured), dict(sorted(counts.items())))


def bounds(arm, ids):
    increments = [0] * (LIMIT + 1)
    uncertain = 0
    for job in ids:
        category = status(arm, job)
        if category == 'clean':
            t = int(arm[job][8])
            assert 1 <= t <= LIMIT
            increments[t] += 1
        elif category != 'ionic_limit':
            uncertain += 1
    lower = list(accumulate(increments))
    upper = [n + uncertain for n in lower]
    return lower, upper


def segments(margins):
    # Closed integer intervals on which the worst-case margin is strictly positive.
    starts = [t for t in range(1, LIMIT + 1) if margins[t] > 0 and (t == 1 or margins[t-1] <= 0)]
    ends = [t for t in range(1, LIMIT + 1) if margins[t] > 0 and (t == LIMIT or margins[t+1] <= 0)]
    assert len(starts) == len(ends)
    return list(zip(starts, ends))


def group(name, arms, ids, writer):
    curves = {a: bounds(rows, ids) for a, rows in arms.items()}
    lower = curves['p'][0]
    worst = [max(curves[a][1][t] for a in COMPARATORS) for t in range(LIMIT+1)]
    margin = [n - m for n, m in zip(lower, worst)]
    first = next((t for t in range(1, LIMIT + 1) if lower[t] > worst[LIMIT]), None)
    good = segments(margin)
    print(name, 'n', len(ids), 'clean_p', lower[-1], 'upper_controls',
          [curves[a][1][-1] for a in COMPARATORS], 'margin', margin[-1],
          'positive', good, 'beats_full_at', first)
    for t in range(1, LIMIT + 1):
        endpoints = [x[t] for a in TABLE for x in curves[a]]
        writer.writerow([name, len(ids), t, *endpoints, margin[t]])
    if name == 'all':
        for t in (250, 500, 1000, 1500, 2000):
            print('cap', t, 'clean_p', lower[t], 'clean_controls', [curves[a][0][t] for a in COMPARATORS],
                  'upper_controls', [curves[a][1][t] for a in COMPARATORS], 'margin', margin[t])
        if first:
            print('boundary', first - 1, lower[first - 1], first, lower[first], 'vs', worst[LIMIT])
        for arm in COMPARATORS:
            gap = [x - y for x, y in zip(lower, curves[arm][1])]
            print('positive_vs', arm, segments(gap))


def energy(row):
    return Decimal(row[2].removesuffix(' eV')) / (19 * int(row[7]))


def transitions(arms, ids):
    default = arms['default']
    trial = arms['p']
    for name in ('fa', 'k', 'k2', 'p'):
        alt = arms[name]
        counts = Counter((status(default, i), status(alt, i)) for i in ids)
        print('transition default to', name, sorted(counts.items()))
    paired = [i for i in sorted(ids) if status(default, i) == status(trial, i) == 'clean']
    delta = [int(trial[i][8]) - int(default[i][8]) for i in paired]
    ediff = [energy(trial[i]) - energy(default[i]) for i in paired]
    print('both_clean', len(paired), 'steps_p_minus_default', 'median', median(delta),
          'mean', sum(delta) / len(delta), 'faster/equal/slower',
          sum(d < 0 for d in delta), delta.count(0), sum(d > 0 for d in delta))
    tol = Decimal('0.01')
    print('both_clean_energy_eV_atom', 'mae', float(sum(map(abs, ediff)) / len(ediff)),
          'median_abs', float(median(map(abs, ediff))), 'lower_by_ge_0.01', sum(d <= -tol for d in ediff),
          'higher_by_ge_0.01', sum(d >= tol for d in ediff), 'max_abs', float(max(map(abs, ediff))))
    for size in ('1', '2'):
        subset = [i for i in ids if trial[i][7] == size]
        outcomes = Counter((status(default, i), status(trial, i)) for i in subset)
        print('units', size, 'default_to_p', sorted(outcomes.items()))


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW
    arms = {arm: read_arm(arm, folder) for arm in TABLE}
    ids = set(arms['p'])
    audit_starts(arms, ids)
    transitions(arms, ids)
    with (ROOT / 'curves.csv').open('w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        endpoints = [a + '_' + x for a in TABLE for x in ('lower', 'upper')]
        writer.writerow(['stratum', 'n', 'cap', *endpoints, 'p_lower_minus_max_control_upper'])
        group('all', arms, ids, writer)
        for block in range(8):
            subset = {i for i in ids if i[-6] == str(block)}
            group(f'block{block}', arms, subset, writer)
        for size in ('1', '2'):
            subset = {i for i in ids if arms['p'][i][7] == size}
            group(f'units{size}', arms, subset, writer)
