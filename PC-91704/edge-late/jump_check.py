#!/usr/bin/env python3
"""Finite exact checks of the ordered paused-clock jump accounting.

Deterministic positive rational clock lists are derived from SHA-256. Weights
have long plateaux. A run stops on a clock tie and counts it as a failed case.
This is a finite check of identities, not a test of asymptotic probability claims.
"""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256

STEPS = 2400
STARTS = (-2, 0, 1, 3)
SEEDS = range(1, 7)


def inverse_weight(k):
    """Nonincreasing b(k), with plateaux and positive jumps."""
    assert k >= 1
    return Fraction(1, 2 ** min((k - 1) // 12, 6))


def exponential(seed, site, direction, index, smaller):
    if (site, direction, index) == (0, 1, 1):
        return Fraction(1, 7) if smaller else Fraction(15, 7)
    key = f'{seed}/{site}/{direction}/{index}'.encode()
    value = int.from_bytes(sha256(key).digest()[:8], 'big')
    return Fraction(101 + value % 999983, 500003)


def walk(seed, start, smaller):
    visits = defaultdict(int)
    visits[start] = 1
    # lists[(site, direction)] stores (destination count, exponential).
    lists = defaultdict(list)
    clocks = {}  # Remaining local running time, or None after a ring.
    departures = defaultdict(list)  # Chronological directions per site.
    position = start
    for step in range(STEPS):
        for direction in (-1, 1):
            key = (position, direction)
            if key not in clocks or clocks[key] is None:
                index = len(lists[key]) + 1
                xi = exponential(seed, position, direction, index, smaller)
                count = 1 + visits[position + direction]
                clocks[key] = xi * inverse_weight(count)
                lists[key].append((count, xi))
        left, right = clocks[position, -1], clocks[position, 1]
        if left == right:
            raise RuntimeError(f'tie seed={seed} start={start} step={step}')
        direction = -1 if left < right else 1
        elapsed = clocks[position, direction]
        clocks[position, -direction] -= elapsed
        clocks[position, direction] = None
        departures[position].append(direction)
        position += direction
        visits[position] += 1
    # Loaded entries include a possible unconsumed final clock. Strip it.
    for key in list(lists):
        site, direction = key
        consumed = departures[site].count(direction)
        lists[key] = lists[key][:consumed]
    return departures, lists


def prefix_counts(directions):
    right = [0]
    for direction in directions:
        right.append(right[-1] + (direction == 1))
    return right


def run_case(seed, start):
    dep_x, list_x = walk(seed, start, False)
    dep_y, list_y = walk(seed, start, True)
    rx = {i: prefix_counts(dep_x[i]) for i in range(-3, 5)}
    ry = {i: prefix_counts(dep_y[i]) for i in range(-3, 5)}
    ordered_prefixes = 0
    positive_displacements = 0
    for i in range(-3, 5):
        for m in range(min(len(rx[i]), len(ry[i]))):
            d = ry[i][m] - rx[i][m]
            assert d >= 0, (seed, start, i, m, d)
            ordered_prefixes += 1
            positive_displacements += d > 0

    # Audit D_i along every available base local departure prefix. The Y lists
    # must have completed each base index used in this finite comparison.
    d_prefixes = 0
    for source in (0, 1):
        totals = {1: Fraction(0), -1: Fraction(0)}
        counts = {1: 0, -1: 0}
        previous = Fraction(0)
        for direction in dep_x[source]:
            counts[direction] += 1
            n = counts[direction]
            if n > len(list_y[source, direction]):
                break
            px, ex = list_x[source, direction][n - 1]
            py, ey = list_y[source, direction][n - 1]
            term = ex * inverse_weight(px) - ey * inverse_weight(py)
            if direction == -1:
                term = -term
            assert term >= 0
            totals[direction] += term
            current = totals[1] + totals[-1]
            assert current >= previous
            previous = current
            d_prefixes += 1

    credits = [0, 0]  # central-edge directions 1 -> 0 and 0 -> 1
    positive_jumps = [0, 0]
    plateau_credits = 0
    repeated_indices = 0
    direct_modified = Fraction(0)
    for target in (0, 1):
        source = 1 - target
        direction = target - source
        xlist = list_x[source, direction]
        ylist = list_y[source, direction]
        common = min(len(xlist), len(ylist))
        # For each index, enumerate its exact difference in inverse weights.
        expanded = {}
        direct = Fraction(0)
        actual = Fraction(0)
        for n in range(1, common + 1):
            px, ex = xlist[n - 1]
            py, ey = ylist[n - 1]
            if direction == 1:
                assert px <= py
                assert ex >= ey
                direct += (ex - ey) * inverse_weight(px)
                actual += ex * inverse_weight(px) - ey * inverse_weight(py)
                low, high, factor = px, py, ey
            else:
                assert py <= px
                assert ex == ey
                actual += ey * inverse_weight(py) - ex * inverse_weight(px)
                low, high, factor = py, px, ex
            for s in range(low, high):
                expanded[n, s] = factor * (inverse_weight(s) - inverse_weight(s + 1))
        assert actual == direct + sum(expanded.values(), Fraction(0))
        direct_modified += direct
        # Arrival counts at the s-th visit are determined by departures before it.
        max_s = min(len(rx[target]), len(ry[target]))
        for s in range(1, max_s + 1):
            m = s - 1
            d = ry[target][m] - rx[target][m]
            if direction == 1:  # arrival at target from left
                ax = m - rx[target][m] + (start < target)
                ay = m - ry[target][m] + (start < target)
                lo, hi = ay, ax
            else:  # arrival at target from right
                ax = rx[target][m] + (start > target)
                ay = ry[target][m] + (start > target)
                lo, hi = ax, ay
            assert hi - lo == d
            # Counts through this visit match the incoming indices with p <= s.
            for n in range(1, common + 1):
                assert (xlist[n - 1][0] <= s) == (n <= ax)
                assert (ylist[n - 1][0] <= s) == (n <= ay)
            # Only indices present in the base prefix and both completed lists.
            for n in range(lo + 1, min(hi, common) + 1):
                assert (n, s) in expanded, (seed, start, source, target, n, s)
                expected_xi = ylist[n - 1][1] if direction == 1 else xlist[n - 1][1]
                jump = inverse_weight(s) - inverse_weight(s + 1)
                assert expanded[n, s] == expected_xi * jump
                credits[target] += 1
                positive_jumps[target] += jump > 0
                plateau_credits += jump == 0
        by_index = defaultdict(int)
        for (n, s), amount in expanded.items():
            if amount > 0:
                by_index[n] += 1
        repeated_indices += sum(v > 1 for v in by_index.values())
    return (ordered_prefixes, positive_displacements, credits, positive_jumps,
            plateau_credits, repeated_indices, direct_modified, d_prefixes)


def main():
    totals = [0] * 10
    print(f'steps={STEPS} seeds={list(SEEDS)} starts={STARTS}')
    print('weights b(k)=2^(-min(floor((k-1)/12),6)); all clocks rational')
    for start in STARTS:
        for seed in SEEDS:
            prefixes, displaced, credits, jumps, plateau, repeated, direct, d_prefixes = run_case(seed, start)
            values = [prefixes, displaced, *credits, *jumps, plateau, repeated, int(direct > 0), d_prefixes]
            totals = [a + b for a, b in zip(totals, values)]
            print(f'start={start:2} seed={seed} prefixes={prefixes} displaced={displaced} '
                  f'credits(1->0,0->1)={tuple(credits)} positive_jumps={tuple(jumps)} '
                  f'plateau={plateau} repeated={repeated} direct={direct} D_prefixes={d_prefixes}')
    print('TOTAL prefixes=%d displaced=%d credits(1->0,0->1)=(%d,%d) '
          'positive_jumps=(%d,%d) plateau=%d repeated=%d positive_direct_cases=%d D_prefixes=%d' % tuple(totals))
    assert all(totals)
    print('PASS: exact finite clock expansions, arrival prefixes, and ordered jump credits')


if __name__ == '__main__':
    main()
