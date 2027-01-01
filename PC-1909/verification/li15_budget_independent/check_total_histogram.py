#!/usr/bin/env python3
"""Independent frequency-table check of the shared-total-step calculation."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'sources/raw'


def read(name):
    with (RAW / name).open(newline='', encoding='utf-8') as handle:
        return {row[0].strip(): [item.strip() for item in row] for row in csv.reader(handle)}


def best_cost(row):
    if row is None:
        return 0
    if not row[1]:
        return int(row[8])
    if ('Electronic convergence reached: True.' in row[1]
            and 'Ionic convergence reached: False.' in row[1]):
        return None
    return 0


def main():
    target = read('Li15Si4_02_p_summary.txt')
    rivals = [read('Li15Si4_02_summary.txt'), read('Li15Si4_02_fa_summary.txt'),
              read('Li15Si4_02_k_summary.txt'), read('Li15Si4_02_k2_summary.txt')]
    clean = [int(row[8]) for row in target.values() if row[1] == '']
    budget = sum(clean) + 2000 * (len(target) - len(clean))
    frequencies = Counter()
    no_candidate = 0
    for identifier in target:
        candidates = [best_cost(rival.get(identifier)) for rival in rivals]
        valid = [cost for cost in candidates if cost is not None]
        if valid:
            frequencies[min(valid)] += 1
        else:
            no_candidate += 1
    successes = 0
    spent = 0
    next_cost = None
    for cost in range(2001):
        available = frequencies[cost]
        if cost == 0:
            take = available
        else:
            take = min(available, max(0, (budget - spent) // cost))
        successes += take
        spent += take * cost
        if take < available and next_cost is None:
            next_cost = cost
    desired = len(clean)
    desired_left = desired
    desired_cost = 0
    for cost in range(2001):
        take = min(desired_left, frequencies[cost])
        desired_left -= take
        desired_cost += take * cost
    assert desired_left == 0
    print(f'POTIM successes={len(clean)} actual_clean_steps={sum(clean)} '
          f'other_charged_2000={len(target)-len(clean)} total_upper={budget}')
    print(f'candidate_ids={sum(frequencies.values())} all_ionic={no_candidate} '
          f'zero_cost={frequencies[0]}')
    print(f'maximum_successes={successes} minimum_steps_for_max={spent} '
          f'next_cost={next_cost} minimum_steps_for_next={spent+next_cost}')
    print(f'minimum_steps_for_{desired}_successes={desired_cost}')
    print('step_cost,number_at_cost,cumulative_count,cumulative_steps')
    cumulative_count = 0
    cumulative_cost = 0
    for cost in range(2001):
        count = frequencies[cost]
        if count:
            cumulative_count += count
            cumulative_cost += cost * count
            print(f'{cost},{count},{cumulative_count},{cumulative_cost}')


if __name__ == '__main__':
    main()
