"""Exact truncation audit by direct convolution and affine word enumeration.

Run from PC-1641 with Python 3.10+ and the standard library:
    python3 -B src/truncation_audit.py > results/truncation_audit.json

Letters E, D, J, H denote the low mode, D, D-prime and H. Lowercase
letters denote opposites. All Fourier coefficients are real and even.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement
import json


def norm2(k):
    return k[0]**2 + k[1]**2


def multiplier(p, q):
    return (p[1]*q[0] - p[0]*q[1]) * (F(1, norm2(p)) - F(1, norm2(q)))


def geometry(count):
    # Frequencies are (a t + b, c t) with n = unit * t.
    unit, first = (200, 1) if count == 7 else (1, 16)
    base = {'E': (0, 1, 0), 'D': (unit, 0, unit), 'J': (unit, 1, unit),
            'H': (0, 0, 6*unit)}
    if count == 7:
        base.update(P=(-680, 0, 1), Q=(1080, 0, 11), V=(-800, 0, -24))
    elif count == 6:
        base.update(P=(4, 0, 0), Q=(-4, 0, -3))
    elif count == 5:
        base.update(Q=(-1, 0, -4))
    else:
        raise ValueError(count)
    return unit, first, base


def affine_audit(count):
    unit, first, base = geometry(count)
    letters = base | {name.lower(): tuple(-x for x in k) for name, k in base.items()}

    def total(word):
        return tuple(map(sum, zip(*(letters[name] for name in word))))

    def outside(word, radius):
        # Coefficients of |sum k|^2 - radius^2 t^2 in powers of t-first.
        a, b, c = total(word)
        quadratic = a*a + c*c - radius*radius
        linear = 2*a*b
        constant = b*b
        coefficients = (quadratic, 2*first*quadratic + linear,
                        first*first*quadratic + first*linear + constant)
        if min(coefficients) >= 0 and coefficients[-1] > 0:
            return True
        if max(coefficients) <= 0:
            return False
        raise AssertionError(('inconclusive bound', word, radius, coefficients))

    gap_radius = unit//2 if count == 7 else unit
    assert all(not outside(name, 6*unit) for name in letters)
    assert all(outside(name, gap_radius) for name in base if name != 'E')
    near = [''.join(pair) for pair in combinations(letters, 2)
            if any(total(pair)) and not outside(pair, gap_radius)]
    assert near == ['Dj', 'Jd']
    closed = 0
    discarded = []
    for word in combinations_with_replacement(letters, 5):
        a, b, c = total(word)
        if a:
            assert abs(a)*first > abs(b)
        if a or b or c:
            continue
        closed += 1
        # Equal-letter interactions have zero Euler coefficient.
        for pair in combinations(sorted(set(word)), 2):
            if outside(pair, 7*unit):
                discarded.append([''.join(word), ''.join(pair), total(pair)])
    return dict(number_of_pairs=count, parameter_min=first, n_per_parameter=unit,
                closed_five_letter_multisets=closed, low_nonzero_distinct_pairs=near,
                discarded_word_pair_and_sum=discarded)


def solution(count, n):
    unit, first, base = geometry(count)
    assert n % unit == 0 and n//unit >= first
    t = n//unit
    points = {label: (a*t+b, c*t) for label, (a,b,c) in base.items()}
    a = F(2*(2*n*n+2*n+1), 2*n+1)
    factor = 34*n*n + 16*n - 1
    amplitudes = {'E': -1, 'D': 2*n, 'J': a}
    if count == 7:
        delta = F(n*n*factor, 4)
        b = -16*delta/(3*(8*n)**4*multiplier(points['P'], points['V']))
        amplitudes.update(H=n, P=8*n, Q=8*n, V=b)
        pure_pair = 'PV'
    elif count == 6:
        amplitudes.update(H=F(90*n*n, factor), P=n, Q=12)
        pure_pair = 'PH'
    else:
        amplitudes.update(H=F(136*n*n, factor), Q=4)
        pure_pair = 'DH'
    return points, amplitudes, pure_pair


def field(points, amplitudes):
    result = {}
    for name, amplitude in amplitudes.items():
        x, y = points[name]
        result[x,y] = result[-x,-y] = F(amplitude, 2)
    return result


def combine(*terms):
    result = defaultdict(F)
    for weight, series in terms:
        for k, value in series.items():
            result[k] += weight*value
    return {k: value for k, value in result.items() if value}


def convolution(a, b, *, advect=False):
    result = defaultdict(F)
    for p, u in a.items():
        for q, v in b.items():
            # Ordered, unsymmetrized Euler input. No radial truncation here.
            factor = F(p[1]*q[0] - p[0]*q[1], norm2(p)) if advect else 1
            result[p[0]+q[0], p[1]+q[1]] += factor*u*v
    return {k: value for k, value in result.items() if value}


def low(a, radius2):
    return {k: value for k, value in a.items() if norm2(k) <= radius2}


def mean(a, b):
    return sum((value*b.get((-x,-y), 0) for (x,y), value in a.items()), F(0))


def gradients(w, k):
    z = low(w, k*k)
    square = convolution(w, w)
    cube = convolution(w, square)
    return {
        'E': {p: value/norm2(p) for p, value in z.items()},
        'Z': z,
        'C': combine((4, low(convolution(z, convolution(z, z)), k*k))),
        'B': combine((4, convolution(w, low(square, k*k)))),
        'S': combine((1, low(cube, k*k)), (3, convolution(z, square))),
        'global': combine((4, cube)),
    }


def evaluate(count, n):
    points, amplitudes, pure_pair = solution(count, n)
    w = field(points, amplitudes)
    nonlinear = convolution(w, w, advect=True)
    damping = {k: -v if norm2(k) == 1 else -F(norm2(k), n**4)*v for k,v in w.items()}
    force = combine((-1, nonlinear), (-1, damping))
    gap = n//2 if count == 7 else n
    assert all(gap**2 <= norm2(k) <= (12*n)**2 for k in force)
    assert low(nonlinear, gap**2-1) == low(w, 1)
    g = gradients(w, 2)
    upper = gradients(w, gap-1)
    # The projected gradients themselves can gain empty harmonics, e.g. 3e.
    # Compare them on every occupied input including all nonlinear outputs.
    for name, grad in g.items():
        for mode in w.keys() | nonlinear.keys():
            assert grad.get(mode, 0) == upper[name].get(mode, 0)
    md = F(amplitudes['D']**2 + amplitudes['J']**2, 2)
    mo = F(sum(x*x for name,x in amplitudes.items() if name not in ('E','D','J')), 2)
    full = {key: -mean(grad, nonlinear) for key,grad in g.items()}
    assert full == {'E': -F(1,2), 'Z': -F(1,2), 'C': -F(3,2), 'B': -1,
                    'S': -F(3,4)-9*md/4-3*mo, 'global': 0}

    def radius2(pair):
        x, y = map(sum, zip(*(points[name] for name in pair)))
        return x*x + y*y

    h = amplitudes['H']
    prefactor = -F(3,4)*amplitudes['J']*n*h*h
    mixed = {radius2(pair): prefactor*multiplier(points[pair[0]], points[pair[1]])
             for pair in ('DH', 'JH')}
    delta = sum(mixed.values())
    assert delta == F(34*n*n+16*n-1, 4)*h*h
    pure_cut = radius2(pure_pair)
    cutoffs = set(mixed) | {pure_cut}
    report_radii = {(7*n)**2, (12*n)**2} | cutoffs
    if count == 7:
        report_radii.update({(71*n//10)**2, (15*n//2)**2})
    tests = sorted(report_radii | {x-1 for x in cutoffs})
    scan = []
    for radius in tests:
        pn, pf = low(nonlinear, radius), low(force, radius)
        assert not combine((1, pn), (1, pf), (1, damping))
        # Check each budget, including the nonlinear global drift at the jumps.
        output = {}
        for name, grad in g.items():
            output[name] = -mean(grad, pn)
            assert output[name] == mean(grad, pf) + mean(grad, damping)
        diff = sum((amount for cut,amount in mixed.items() if radius < cut), F(0))
        assert all(output[name] == full[name] for name in ('E','Z','C','B'))
        assert output['S'] == full['S'] + diff
        assert output['global'] == 4*(diff - (delta if radius < pure_cut else 0))
        if radius == (7*n)**2:
            assert output['S'] > 0 > full['S'] and output['global'] == 0
        if radius in report_radii:
            scan.append(dict(radius_squared=radius, S_export=output['S'], d4=-output['global']))
    # Remove the compensating letter while holding all other amplitudes fixed.
    omitted = 'V' if count == 7 else 'Q'
    sub = field(points, {k: value for k, value in amplitudes.items() if k != omitted})
    sub_n = convolution(sub, sub, advect=True)
    sub_g = gradients(sub, 2)
    assert mean(sub_g['global'], low(sub_n, (7*n)**2)) == -4*delta
    return dict(number_of_pairs=count, n=n, H=h, S_full=full['S'], delta=delta,
                pure_high_output_radius_squared=pure_cut, drift_without_compensation=-4*delta,
                tested_radii_squared=tests, exact_jump_scan=scan)


def main():
    if not __debug__:
        raise RuntimeError('Assertions are required for the audit')
    report = {'affine_checks': [affine_audit(m) for m in (7,6,5)],
              'exact_convolutions': [evaluate(m, n) for m, sizes in
                                     [(7, (200,400,20000)), (6, (16,17,200)), (5, (16,17,200))]
                                     for n in sizes]}
    print(json.dumps(report, indent=2, default=str))


if __name__ == '__main__':
    main()
