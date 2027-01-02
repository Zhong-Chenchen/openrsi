#!/usr/bin/env python3
"""Exact comparison of symmetrized fault-translated 15-to-1 RM branches."""
from fractions import Fraction as F
from math import comb

N = 15
p = F(1, 100)
counts = [[0] * 16 for _ in range(16)]
for mask in range(1 << N):
    syndrome = 0
    for j in range(N):
        if (mask >> j) & 1:
            syndrome ^= j + 1
    counts[syndrome][mask.bit_count()] += 1
assert all(counts[s] == counts[1] for s in range(1, 16))

def masses(syndrome, q):
    """Return acceptance, odd mass averaged over placement of rate q."""
    out = [F(0), F(0)]
    for w, count in enumerate(counts[syndrome]):
        if not count:
            continue
        # A uniformly randomized exceptional site is faulty with probability w/15.
        t = F(0)
        if w < N:
            t += F(N - w, N) * (1 - q) * p**w * (1-p)**(N-1-w)
        if w > 0:
            t += F(w, N) * q * p**(w-1) * (1-p)**(N-w)
        out[w % 2] += count * t
    return out[0] + out[1], out[1]

# All masses are affine in q on [0,p]. Check their cross products in
# Bernstein basis. Nonnegative coefficients prove the whole interval.
a0, n0 = masses(0, 0)
a1, n1 = masses(0, p)
s0, o0 = masses(1, 0)
s1, o1 = masses(1, p)
for label, e0, e1 in [('odd', o0, o1), ('even', s0-o0, s1-o1)]:
    b0 = e0*a0 - n0*s0
    b1 = (e0*a1 + e1*a0 - n0*s1 - n1*s0) / 2
    b2 = e1*a1 - n1*s1
    assert min(b0, b1, b2) > 0
    print(label, 'Bernstein sign coefficients:', [float(x) for x in (b0,b1,b2)])
print('zero syndrome weight spectrum:', counts[0])
print('nonzero syndrome weight spectrum:', counts[1])
print('RM acceptance endpoints:', float(a0), float(a1))
print('RM output error endpoints:', float(n0/a0), float(n1/a1))
print('nonzero odd error endpoints:', float(o0/s0), float(o1/s1))
print('nonzero even error endpoints:', float((s0-o0)/s0), float((s1-o1)/s1))
# Yang S73, checked exactly at q=0 and q=p, suffices by affinity.
for q in (F(0), p):
    x,y=1-2*q,1-2*p
    a,k=(1+7*y**8+8*x*y**7)/16,(x*y**14+7*x*y**6+8*y**7)/16
    ac,n=masses(0,q)
    assert ac == a and n == (a-k)/2
print('Yang S73 verified exactly at both endpoints and hence for all q')

# Sufficient exclusion thresholds for an arbitrary symmetrized trace-
# nonincreasing branch. beta_w is b_w / max_v a_v; all scale factors cancel.
# A_0 - 2 O_0 is positive at both endpoints, and O_0/A_0 is monotone
# because it is a ratio of affine functions. Thus n1/a1 is the maximum.
assert a0 - 2*n0 > 0 and a1 - 2*n1 > 0
assert n1*a0 >= n0*a1
for w in range(4):
    bound = (n1/a1) / (comb(14,w) * p**w * (1-p)**(15-w))
    print('excluded if b_%d/max(a_v) >' % w, float(bound), 'exact:', bound)
