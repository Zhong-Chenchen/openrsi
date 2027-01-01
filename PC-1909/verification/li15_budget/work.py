"""Adversarial ionic-work comparison on fixed archived trajectories, one credit per start."""
from bisect import bisect_right
import csv
from itertools import accumulate
from pathlib import Path
import sys

from baseline import RAW, TABLE, read_arm
from budget import COMPARATORS, LIMIT, ROOT, audit_starts, status


def opportunity(arm, job):
    """Most favorable cost of one convergence in this comparator, in archived ionic rows."""
    flag = status(arm, job)
    if flag == 'ionic_limit':
        return None
    if flag == 'clean':
        return int(arm[job][8])
    return 0


def optimistic_costs(arms, jobs, choices):
    result = []
    for job in jobs:
        options = [opportunity(arms[name], job) for name in choices]
        available = [cost for cost in options if cost is not None]
        if available:
            result.append(min(available))
    return sorted(result)


def spent(trial, jobs, cap):
    total = 0
    successes = 0
    for job in jobs:
        if status(trial, job) == 'clean' and int(trial[job][8]) <= cap:
            successes += 1
            total += int(trial[job][8])
        else:
            total += cap
    return successes, total


def compare(arms, jobs, choices, cap):
    successes, cost = spent(arms['p'], jobs, cap)
    costs = optimistic_costs(arms, jobs, choices)
    required = [0, *accumulate(costs)]
    best = bisect_right(required, cost) - 1
    next_cost = required[best + 1] if best < len(costs) else None
    tie_cost = required[successes] if successes <= len(costs) else None
    print('controls', '+'.join(choices), 'cap_p', cap, 'n', len(jobs), 'p_success', successes,
          'p_cost_upper', cost, 'free', costs.count(0), 'possible', len(costs),
          'oracle', best, 'margin', successes - best, 'cost_at_oracle', required[best],
          'next_cost', next_cost, 'tie_cost', tie_cost)
    return required


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW
    arms = {arm: read_arm(arm, folder) for arm in TABLE}
    ids = set(arms['p'])
    audit_starts(arms, ids)
    for arm in COMPARATORS:
        compare(arms, ids, [arm], LIMIT)
    for cap in (1068, 1429, LIMIT):
        required = compare(arms, ids, COMPARATORS, cap)
    with (ROOT / 'oracle.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['distinct_successes', 'optimistic_minimum_control_steps'])
        writer.writerows(enumerate(required))
    for block in range(8):
        print('id_block', block)
        compare(arms, {i for i in ids if int(i[-6]) == block}, COMPARATORS, LIMIT)
    for size in ('1', '2'):
        print('formula_units', size)
        compare(arms, {i for i in ids if arms['p'][i][7] == size}, COMPARATORS, LIMIT)
