"""Enumerate cost lines for every allocation that could match all clean POTIM 0.8 successes."""
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
import sys

from baseline import RAW, TABLE, read_arm
from budget import COMPARATORS, LIMIT, audit_starts
from work import optimistic_costs, spent


def frontier(arms):
    trial = arms['p']
    audit_starts(arms, set(trial))
    envelope = {}
    charge = {}
    credited = 0
    for group in ('1', '2', 'None'):
        jobs = {i for i in trial if trial[i][7] == group}
        prices = optimistic_costs(arms, jobs, COMPARATORS)
        envelope[group] = [0, *accumulate(prices)]
        count, charge[group] = spent(trial, jobs, LIMIT)
        credited += count
        print('units', group, 'IDs', len(jobs), 'comparator_possible', len(prices),
              'free', prices.count(0), 'p_credits', count, 'p_charge', charge[group])
    # Unknown-size IDs are all zero-price credits for the optimistic controls.
    assert not any(envelope['None'])
    target = credited - (len(envelope['None']) - 1)
    assert target == 772
    lines = []
    for one, cost_one in enumerate(envelope['1']):
        two = target - one
        if 0 <= two < len(envelope['2']):
            lines.append((one, two, cost_one, envelope['2'][two]))
    breakpoints = []
    for one, two, x, y in lines:
        # q is the price of one two-formula-unit step in one-formula-unit step units.
        # q<=1 and q>=1 differ in the adverse allocation of the unknown-size charge.
        dx_small = x - charge['1'] - charge['None']
        dy_small = y - charge['2']
        dx_large = x - charge['1']
        dy_large = y - charge['2'] - charge['None']
        assert dx_small > 0 and dy_small > 0 and dx_large + dy_large > 0
        threshold = None
        if dy_large < 0:
            threshold = Fraction(dx_large, -dy_large)
            breakpoints.append(threshold)
        print('allocation', one, two, 'control_cost_coefficients', x, y,
              'difference_q_le_1', dx_small, dy_small,
              'difference_q_ge_1', dx_large, dy_large, 'first_tie', threshold)
    q_star = min(breakpoints)
    print('strict_lead_for_0_less_q_less', q_star, float(q_star))
    assert min(x + q_star*y for _, _, x, y in lines) == charge['1'] + q_star*(charge['2'] + charge['None'])
    for q in (1, 2, 4, 5, 6, 8):
        lhs = min(x + q*y for _, _, x, y in lines)
        rhs = charge['1'] + q*charge['2'] + max(1, q)*charge['None']
        print('q', q, 'optimistic_minimum_for_tie', lhs, 'p_upper', rhs, 'gap', lhs-rhs)


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW
    frontier({a: read_arm(a, folder) for a in TABLE})
