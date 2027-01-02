"""Exhaustive finite-path check of the two-exterior max-clock argument.

The diagnostic weight w(k)=k+1 keeps calculations exact. This checks
algebraic implications on finite paths, not almost-sure asymptotics.
"""

from collections import Counter
from fractions import Fraction


DEPTH = 13
ZERO = Fraction(0)


def weight(k):
    return k + 1


def visit_clock(local_time):
    return sum((Fraction(1, weight(k)) for k in range(1, local_time)), ZERO)


totals = Counter()
largest_gap = ZERO
max_positive_step = ZERO


def walk(position, local_times, edges, time, previous_q, residual_bound):
    global largest_gap, max_positive_step

    h = {site: visit_clock(local_times.get(site, 1)) for site in (-2, 0, 2)}
    right = edges.get((3, 2), ZERO) - edges.get((-1, 0), ZERO)
    left = edges.get((-3, -2), ZERO) - edges.get((1, 0), ZERO)
    q = max(ZERO, right, left)
    residual_right = h[2] - h[0] - right
    residual_left = h[-2] - h[0] - left
    residual_bound = max(residual_bound, abs(residual_right), abs(residual_left))

    totals['states'] += 1
    if time == DEPTH:
        totals['terminal_paths'] += 1
        return

    for dest in (position - 1, position + 1):
        next_times = local_times.copy()
        old_count = next_times.get(dest, 1)
        next_times[dest] = old_count + 1
        next_edges = edges.copy()
        step = Fraction(1, weight(old_count))
        next_edges[(position, dest)] = next_edges.get((position, dest), ZERO) + step
        next_right = next_edges.get((3, 2), ZERO) - next_edges.get((-1, 0), ZERO)
        next_left = next_edges.get((-3, -2), ZERO) - next_edges.get((1, 0), ZERO)
        next_q = max(ZERO, next_right, next_left)
        delta = next_q - q
        assert previous_q == q
        if delta > 0:
            assert (position, dest) in ((3, 2), (-3, -2))
            assert delta <= step
            assert next_q == (next_right if dest == 2 else next_left)
            next_h = {site: visit_clock(next_times.get(site, 1)) for site in (-2, 0, 2)}
            new_bound = max(
                residual_bound,
                abs(next_h[2] - next_h[0] - next_right),
                abs(next_h[-2] - next_h[0] - next_left),
            )
            gap = max(next_h.values()) - next_h[dest]
            assert gap <= 2 * new_bound
            largest_gap = max(largest_gap, gap)
            max_positive_step = max(max_positive_step, delta)
            totals['positive_steps'] += 1
            totals['right_positive' if dest == 2 else 'left_positive'] += 1
        elif delta < 0:
            totals['negative_steps'] += 1
        else:
            totals['zero_steps'] += 1
        walk(dest, next_times, next_edges, time + 1, next_q, residual_bound)


for start in range(-2, 3):
    walk(start, {start: 2}, {}, 0, ZERO, ZERO)

print(f'weight: w(k)=k+1, exact rational arithmetic, depth={DEPTH}')
print('starting positions relative to centre: -2, -1, 0, 1, 2')
for label in ('states', 'terminal_paths', 'positive_steps', 'right_positive',
              'left_positive', 'negative_steps', 'zero_steps'):
    print(f'{label}: {totals[label]}')
print(f'largest winner clock gap: {largest_gap}')
print(f'largest positive increment of max: {max_positive_step}')
print('All winner, clock-gap, and increment-bound assertions passed.')
