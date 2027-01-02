#!/usr/bin/env python3
"""Exact rational checks for the all-branch small-cap comparison."""
from fractions import Fraction

# A 16-qubit stabilizer/product overlap is at most c^16, c=cos^2(pi/8).
# The proof gives c < 7/8 and the following purely rational relaxation.
assert Fraction(7, 8) ** 16 < Fraction(1, 8)
print('stabilizer overlap bound: c^16 < (7/8)^16 < 1/8')
print('nonzero harmful coefficient: b > 2^-45')

# c=(1+1/sqrt(2))/2 < 427/500 by squaring positive terms.
assert 2 * 177**2 > 250**2
c_upper = Fraction(427, 500)
floor = Fraction(1, 2**48) / c_upper**16
print('sharper coefficient floor: b > 2^-48 * (500/427)^16')

# The RM odd weight enumerator is reconstructed from syndrome labels.
odd_counts = [0] * 16
for mask in range(1 << 15):
    syndrome = 0
    for i in range(15):
        if mask & (1 << i):
            syndrome ^= i + 1
    weight = mask.bit_count()
    if syndrome == 0 and weight % 2:
        odd_counts[weight] += 1
assert odd_counts == [0, 0, 0, 35, 0, 168, 0, 435, 0, 280, 0, 105, 0, 0, 0, 1]
tail_bound = sum(Fraction(odd_counts[w], 99 ** (w - 3)) for w in range(3, 16, 2))
assert tail_bound < 36
print('RM odd counts:', odd_counts)
print('RM error < 36 z^3 for z <= 1/99')

# Titov's first-acceptance bound j<=7 and k-j<=2 improve the ratio.
ratios = [Fraction(15-k, 15-j) for j in range(8)
          for k in range(j+1, j+3)]
assert min(ratios) == Fraction(3, 4)
print('minimum permutation factor ratio for j <= 7:', min(ratios))

# z <= 1/(2^50-1), and 36 z^3 < (3/4) floor z^2.
assert Fraction(36, 2**50 - 1) < Fraction(3, 4) * floor
print('uniform probability cap 2^-50: exact comparison passed')
print('PASS')
