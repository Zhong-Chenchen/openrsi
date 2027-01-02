"""Independently check the excursion certificate and simple prefix enumeration."""
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np


SOURCE = Path(__file__).resolve().parents[1] / 'submission' / 'excursions.py'
spec = spec_from_file_location('excursions', SOURCE)
source = module_from_spec(spec)
spec.loader.exec_module(source)

SIDE, TURNS, DEPTH = 32, 24, 7
D = 275000
C = ((141625, 64375), (18150, 8250), (49247, 22385))
SCALE = 10**9
Z = Fraction(11, 5)
F = Fraction(11, 250)
DELTA = Fraction(3, 50)
STEPS = ((1, 0), (0, 1), (-1, 0), (0, -1))

assert tuple(Fraction(c, D) for row in C for c in row) == tuple(
    (Fraction(1, 2) + DELTA / 4, DELTA / 2, DELTA / 4 + F / 2)[j]
    * Z ** (j - b) for j in range(3) for b in range(2)
)
dim, moves = source.lifted_graph(SIDE, TURNS)
values = source.majorants(dim, moves, DELTA, F, Z, 700)
assert values is not None

# Independently check all inequalities with Python integers and explicit
# Cartesian coordinates. This also checks the separator norm certificate.
min_slacks = [None, None]
min_norm = None
for x in range(SIDE):
    for y in range(SIDE):
        for angle in range(TURNS):
            for previous in range(2):
                xx, yy = x, y
                sums = [0, 0]
                norm_sum = 0
                for j in range(3):
                    dx, dy = STEPS[(angle + j) % 4]
                    xx, yy = (xx + dx) % SIDE, (yy + dy) % SIDE
                    for nxt in range(2):
                        if j == 2 and previous == nxt == 0:
                            continue
                        coeff = C[j][nxt]
                        new_angle = (angle + j - nxt) % TURNS
                        norm_sum += coeff * (1000 if nxt == 0 else 1179)
                        for g in range(2):
                            sums[g] += coeff * int(values[g][xx, yy, new_angle, nxt])
                norm_gap = D * (1000 if previous == 0 else 1179) - norm_sum
                min_norm = norm_gap if min_norm is None else min(min_norm, norm_gap)
                for g in range(2):
                    reward = SCALE if (x, y, angle) == (0, 1, 2) and g + previous > 0 else 0
                    gap = D * (int(values[g][x, y, angle, previous]) - reward) - sums[g]
                    min_slacks[g] = gap if min_slacks[g] is None else min(min_slacks[g], gap)
assert min_norm > 0 and min(min_slacks) >= 0
print('independent norm gap:', min_norm, 'supersolution gaps:', min_slacks, flush=True)

# Enumerate prefixes using immutable integer-coordinate sets and an explicit
# stack. The numerator is kept over SCALE * D**DEPTH throughout.
terminal = frontier = 0
totals = [0, 0]
for g in range(2):
    stack = [(0, 0, -g, g, 0, frozenset({(0, 0), (-1, 0), (-1, 1)}),
              frozenset({(-1, 1)}), 1)]
    while stack:
        x, y, angle, previous, length, vertices, cells, product = stack.pop()
        if length == DEPTH:
            frontier += 1
            totals[g] += product * int(values[g][x % SIDE, y % SIDE, angle % TURNS, previous])
            continue
        dx, dy = STEPS[angle % 4]
        center = (2*x + dx - dy, 2*y + dx + dy)
        if center in cells:
            continue
        used_cells = cells | {center}
        used_vertices = vertices
        for j in range(3):
            dx, dy = STEPS[(angle + j) % 4]
            x, y = x + dx, y + dy
            if (x, y) in used_vertices:
                break
            used_vertices = used_vertices | {(x, y)}
            for nxt in range(2):
                if j == 2 and previous == nxt == 0:
                    continue
                next_angle = angle + j - nxt
                next_product = product * C[j][nxt]
                if (x, y) == (0, 1):
                    if next_angle == 2 and g + nxt > 0:
                        terminal += 1
                        totals[g] += next_product * D**(DEPTH-length-1) * SCALE
                else:
                    stack.append((x, y, next_angle, nxt, length+1,
                                  used_vertices, used_cells, next_product))
            if (x, y) == (0, 1):
                break

bound = DELTA/4 + F/2 + (totals[0] + Fraction(totals[1], 1)/Z) / (SCALE * D**DEPTH * Z**2)
print('terminal:', terminal, 'frontier:', frontier)
print('totals:', totals)
print('bound:', bound, 'approx:', float(bound))
assert (terminal, frontier) == (669, 129309)
assert bound == Fraction(846615802667979955241734662447074297, 19487171000000000000000000000000000000)
assert bound < F
