"""Rational Fourier audit for the two-phase stationary family.

Use cosines with phases 0 or pi. Real even Fourier arrays suffice for these
corners. All exports use the full, unprojected Euler quadratic convolution.
"""
import argparse
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
import json

from baseline import average, clean, conv, euler, low, signed_pairs


def norm2(p):
    return p[0]**2 + p[1]**2


def waves(n, t, r):
    a = Q(2 * (2*n*n + 2*n + 1), 2*n + 1)
    return [
        (1, 0, -1),
        (n, n, 2*n), (n+1, n, a),
        (0, n, n), (2, -2*n, t*n),
        (2*n, -n, 4*n), (1-6*n, 3*n, 4*n*r),
    ]


def field(n, t, r):
    return signed_pairs((x, y, Q(a, 2)) for x, y, a in waves(n, t, r))


def damping(w, n):
    nu = Q(1, n**4)
    return {k: -(nu*norm2(k) + (1-nu)*(norm2(k) == 1))*z for k, z in w.items()}


def add(a, b):
    return clean({k: a.get(k, 0) + b.get(k, 0) for k in set(a) | set(b)})


def gradients(w, k):
    """Fourier gradients from the three polynomial definitions, paired with RHS."""
    z, ww = low(w, k), conv(w, w)
    a = low(conv(z, conv(z, z)), k)
    b = conv(w, low(ww, k))
    s = low(conv(w, ww), k)
    return {
        'C': {p: 4*v for p, v in a.items()},
        'B': {p: 4*v for p, v in b.items()},
        'S': add(s, {p: 3*v for p, v in conv(z, ww).items()}),
        'E': {p: v / norm2(p) for p, v in z.items()},
        'Z': z,
    }


def theory(n, t, r):
    a = Q(2 * (2*n*n + 2*n + 1), 2*n + 1)
    md, mo = Q((2*n)**2 + a*a, 2), 17*n*n
    u = -(Q(2, n) - Q(2*n, 4+4*n*n))*n**3 / 4
    v = (Q(-3, 5*n) + Q(3*n, (6*n-1)**2 + 9*n*n))*(4*n)**4 / 16
    return {'C': -Q(3, 2), 'B': -1 + t*u,
            'S': -Q(3, 4) - 9*md/4 - 3*mo + 3*t*u/4 + r*v,
            'E': -Q(1, 2), 'Z': -Q(1, 2)}


def closed_leading_words():
    """Enumerate short leading-vector resonances independently of n."""
    letters = dict(D=(1, 1), T=(0, 1), U=(0, -2), R=(2, -1), V=(-6, 3))
    letters.update({name.lower(): (-x, -y) for name, (x, y) in letters.items()})
    words = []
    for length in range(1, 5):
        for word in combinations_with_replacement(letters, length):
            if any(letter.swapcase() in word for letter in word):
                continue
            if all(sum(letters[letter][j] for letter in word) == 0 for j in (0, 1)):
                words.append(''.join(word))
    assert sorted(words) == ['RRRV', 'TTU', 'rrrv', 'ttu']
    return words


def check_inputs(n, t, r, f):
    # Distinct third-order force statistics despite identical power spectra.
    assert f[-1, n] == Q(n*n-1, 4)
    assert f[2, -2*n] == Q(2*(1+n*n)*t, n**3)
    assert f[2*n-1, -n] == -n*n + Q(1, 5)
    assert f[2*n, -n] == Q(10, n)
    assert f[1-4*n, 2*n] == 4*n**3*r*(Q(1, 5*n*n) - Q(1, (6*n-1)**2 + 9*n*n))


def check_damping(n, w, table):
    high = [(x, y, a) for x, y, a in waves(n, 1, 1)[1:]]
    m = average(w, w) - Q(1, 2)
    j = sum(Q(a*a*(x*x+y*y), 2*n**4) for x, y, a in high)
    gamma = high[0][2] * high[1][2]
    pair_rate = Q(4*n*n+2*n+1, 2*n**4)
    assert table['C']['value'] == Q(3, 8)
    assert table['C']['D'] == -Q(3, 2)
    assert table['B']['value'] == (m+Q(1, 2))**2 + Q(1, 8) + gamma**2/2
    assert table['S']['value'] == Q(3, 8) + 3*m/2
    assert table['B']['D'] == -4*((m+Q(1, 2))*(j+Q(1, 2)) + Q(1, 8) + gamma**2*pair_rate/2)
    assert table['S']['D'] == -Q(3, 2) - 3*m - 3*j


def audit(n, t, r):
    w = field(n, t, r)
    nonlinear, d = euler(w), damping(w, n)
    f = {k: -v for k, v in add(nonlinear, d).items()}
    assert not add(add(nonlinear, f), d)
    assert low(nonlinear, n//2) == low(w, 1)
    assert min(map(norm2, f)) >= (n-4)**2
    assert max(map(norm2, f)) <= (14*n)**2
    check_inputs(n, t, r, f)
    predicted = theory(n, t, r)
    table = {}
    for k in (2, n//2, 16*n):
        for label, g in gradients(w, k).items():
            export = -average(g, nonlinear)
            pump, loss = average(g, f), average(g, d)
            assert export == pump + loss
            if k == 16*n:
                assert export == 0
            else:
                assert export == predicted[label], (n, t, r, label, export, predicted[label])
            if k == 2:
                degree = 2 if label in ('E', 'Z') else 4
                table[label] = dict(value=average(g, w)/degree, export=export, I=pump, D=loss)
    check_damping(n, w, table)
    # All-high and all-low evaluations keep the velocity-vorticity relation.
    for block in (low(w, 1), {p: v for p, v in w.items() if norm2(p) > 1}):
        nb = euler(block)
        assert all(average(g, nb) == 0 for g in gradients(block, 2).values())
    signature = [{k: a*a for k, a in src.items()} for src in (w, f)]
    signature.extend([{k: w[k]*src.get(k, 0) for k in w} for src in (nonlinear, f)])
    signature.append([(row['value'], row['D']) for row in table.values()])
    return table, signature


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('n', nargs='*', type=int, default=[16, 32, 64, 257])
    args = parser.parse_args()
    records = {'irreducible_words': closed_leading_words(), 'cases': []}
    for n in args.n:
        if n < 16:
            raise ValueError('Use n >= 16')
        reference = None
        for t, r in product((1, -1), repeat=2):
            table, signature = audit(n, t, r)
            if reference is None:
                reference = signature
            assert reference == signature
            assert t*table['B']['export'] < 0 and r*table['S']['export'] < 0
            records['cases'].append(dict(n=n, cos_theta=t, cos_psi=r, gap=table))
    print(json.dumps(records, default=str, indent=2))


if __name__ == '__main__':
    main()
