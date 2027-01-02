#!/usr/bin/env python3
"""Check the exact planar two-disk logarithmic cost, not Euler dynamics."""
import math

# Unit disks carry masses 1-m and m. Their rearrangement puts the lower
# density on 1 < |y| < sqrt(2). Angular averaging evaluates all integrals.
# I(unit disk)=1/4, I(unit annulus)=-1/4, and their cross energy is
# 1/2-log(2). The separated-disk cross energy is -log(d) for d>2.
for a in (0.1, 0.3, 0.49):
    print(f"a={a:.2f}")
    for length in (50, 200, 1000, 10000):
        gamma = 0.7
        mass = gamma / length
        log_distance = (1 - a) * length
        deficit = (2 * mass * (1 - mass)
                   * (log_distance + 0.5 - math.log(2)) - mass**2 / 2)
        predicted = 2 * gamma * (1 - a)
        scaled_error = length * (deficit - predicted)
        print(f"  L={length:5d} deficit={deficit:.9f} limit={predicted:.9f} L*error={scaled_error:.9f}")
        assert mass < 0.5 and log_distance > math.log(2)
        assert abs(deficit - predicted) < 3 / length
print("PASS: exact planar disk formula converges to 2 gamma (1-a)")
print("The example is an energy calculation, not an Euler trajectory.")
