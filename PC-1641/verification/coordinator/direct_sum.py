"""Independently sum all ordered closed quintets for sharp and Gaussian filters."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal as Q, getcontext
from itertools import combinations_with_replacement, permutations


# For n >= 16 closure is equivalent to vanishing sums of all three entries
# (b_x, b_y, d) in the representation k = n*b + (d,0).
labels = [(0, 0, 1), (1, 1, 0), (1, 1, 1), (0, 1, 0),
          (0, -2, 2), (2, -1, 0), (-6, 3, 1)]
labels += [tuple(-z for z in k) for k in labels]
words = []
for multiset in combinations_with_replacement(range(14), 5):
    if all(sum(k) == 0 for k in zip(*(labels[i] for i in multiset))):
        words.extend(sorted(set(permutations(multiset))))


def audit(n, s, beta, sigma):
    # Invert the proposed prescription to get Fourier amplitudes. The export
    # computation below uses only these coefficients and the Euler kernel.
    a = Q(2 * (2*n*n + 2*n + 1)) / (2*n + 1)
    md = (4*n*n + (1+s)*a*a) / 2
    U = -Q(n*n*(3*n*n + 4)) / (8*(n*n + 1))
    W = 16*n**3 * (-Q(3)/5 + Q(3*n*n)/(45*n*n - 12*n + 1))
    ct = (beta + 1) / U
    cp = (sigma + Q(3)/4 + 9*md/4 + 51*n*n - Q(3)*(beta+1)/4) / W
    assert abs(ct) <= 1 and abs(cp) <= 1
    re = [Q(-1)/2, Q(n), a/2, Q(n)/2, n*ct/2, 2*Q(n), 2*n*cp] * 2
    im = [Q(0), Q(0), -s*a/2, Q(0), n*(1-ct**2).sqrt()/2,
          Q(0), 2*n*(1-cp**2).sqrt()]
    im += [-z for z in im]
    k = [(n*b + d, n*c) for b, c, d in labels]
    norm = [x*x + y*y for x, y in k]

    def kp(i, j):
        return (k[i][0] + k[j][0])**2 + (k[i][1] + k[j][1])**2

    rows = []
    for word in words:
        i, j, t, p, q = word
        z, y = Q(1), Q(0)
        for u in word:
            z, y = z*re[u] - y*im[u], z*im[u] + y*re[u]
        # Sum over both orderings of the nonlinear pair p,q. Conjugate
        # words cancel imaginary parts, so only the real product z is needed.
        cross = k[p][1]*k[q][0] - k[p][0]*k[q][1]
        h = Q(cross) * (Q(1)/norm[p] - Q(1)/norm[q]) / 2
        if z*h:
            rows.append((-z*h, norm[i], norm[j], norm[t], kp(p, q), kp(i, j)))

    # K2 = 0 is a sentinel for the sharp cutoff K = 2. For the Gaussian,
    # K^2 = n. No Gaussian factor is manually set to zero.
    freq = {r for row in rows for r in row[1:]}
    for K2 in (0, n):
        g = {r: (-Q(r)/(2*K2)).exp() if K2 else Q(r <= 4) for r in freq | {1, 4}}
        C = B = S = Q(0)
        for c, i, j, t, pq, ij in rows:
            C += 4*c*g[i]*g[j]*g[t]*g[pq]
            B += 4*c*g[ij]*g[ij]
            S += c*(g[pq] + 3*g[i])
        err = max(abs(C + Q('1.5')*g[1]**4), abs(B - beta*g[4]**2), abs(S - sigma*g[1]))
        if K2 == 0:
            assert err < Q('1e-30'), err
        elif beta == 2:
            print(n, s, 'Gaussian K=sqrt(n) actual', *[float(x) for x in (C, B, S)],
                  'max high-tail error', float(err))
    return S


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--positive', action='store_true',
                        help='use targets (2,3) to test the finite-n sign reversal')
    args = parser.parse_args()
    getcontext().prec = 52
    print(datetime.now(timezone.utc))
    print('ordered closed quintets', len(words))
    assert len(words) == 1420
    if args.positive:
        for n in [16, 32, 64]:
            for s in [0, 1]:
                value = audit(n, s, 2, 3)
                assert (value < 0 if n == 16 else value > 0)
        print('6 sharp cases OK', datetime.now(timezone.utc))
    else:
        for n in [16, 64, 256, 1024]:
            for s in [0, 1]:
                audit(n, s, 2, -3)
                for i in [-1, 1]:
                    for j in [-1, 1]:
                        audit(n, s, -1 + i*Q(3*n*n)/8, j*(8*n**3 - 68*n*n))
        print('All 40 sharp cases incl. 32 corners OK', datetime.now(timezone.utc))


if __name__ == '__main__':
    main()
