"""Verify the two-phase steady and travelling solutions by exact Fourier algebra.

Run from the problem directory with Python 3.10+ (standard library only):
    python3 -B src/phase_check.py > results/phase_check.json

Each coefficient is rational. The monomials carry the spatial frequencies,
the powers of exp(i theta), exp(i psi), and two bits for i and sqrt(2).
No sampling in either angle or time is used.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations_with_replacement
import json
from typing import NamedTuple


class Term(NamedTuple):
    x: int
    y: int
    theta: int = 0
    psi: int = 0
    imag: int = 0
    root: int = 0

    def norm2(self):
        return self.x**2 + self.y**2


def clean(series):
    return {key: value for key, value in series.items() if value}


def combine(*weighted):
    result = defaultdict(Q)
    for weight, series in weighted:
        for key, value in series.items():
            result[key] += weight * value
    return clean(result)


def conjugate(series):
    return {
        Term(-k.x, -k.y, -k.theta, -k.psi, k.imag, k.root): -z if k.imag else z
        for k, z in series.items()
    }


def multiply_terms(p, q):
    # Reduce i^2 = -1 and sqrt(2)^2 = 2 immediately.
    factor = (-1 if p.imag and q.imag else 1) * (2 if p.root and q.root else 1)
    term = Term(p.x + q.x, p.y + q.y, p.theta + q.theta, p.psi + q.psi,
                p.imag ^ q.imag, p.root ^ q.root)
    return term, factor


def product(a, b, *, euler=False):
    result = defaultdict(Q)
    for p, u in a.items():
        for q, v in b.items():
            factor = Q(p.y*q.x - p.x*q.y, p.norm2()) if euler else 1
            if factor:
                term, sign = multiply_terms(p, q)
                result[term] += sign * factor * u * v
    return clean(result)


def mean_product(a, b):
    by_frequency = defaultdict(list)
    for q, value in b.items():
        by_frequency[-q.x, -q.y].append((q, value))
    result = defaultdict(Q)
    for p, u in a.items():
        for q, v in by_frequency[p.x, p.y]:
            term, sign = multiply_terms(p, q)
            result[term] += sign * u * v
    return clean(result)


def scalar(value):
    return {Term(0, 0): value} if value else {}


def angular(constant, theta, psi):
    return combine((1, scalar(constant)), (Q(1, 2), {
        Term(0, 0, 1, 0): theta, Term(0, 0, -1, 0): theta,
        Term(0, 0, 0, 1): psi, Term(0, 0, 0, -1): psi,
    }))


def check(label, actual, expected):
    if actual != expected:
        raise AssertionError((label, actual, expected))


def make_solution(n, moving):
    a = 2*n + 1 + Q(1, 2*n + 1)
    positive = {
        Term(1, 0): Q(-1, 2), Term(n, n): Q(n), Term(n+1, n): a/2,
        Term(0, n): Q(n, 2), Term(2, -2*n, theta=1): Q(n, 2),
        Term(2*n, -n): Q(2*n), Term(1-6*n, 3*n, psi=1): Q(2*n),
    }
    if moving:
        positive[Term(n+1, n, imag=1)] = -a/2
    w = positive | conjugate(positive)
    # For the travelling wave, dot w = -(partial_x + sqrt(2) partial_y) w.
    dt = drift_derivative(w) if moving else {}
    damping = {k: -z if k.norm2() == 1 else -z * Q(k.norm2(), n**4)
               for k, z in w.items()}
    nonlinear = product(w, w, euler=True)
    force = combine((1, dt), (-1, nonlinear), (-1, damping))
    return w, dt, nonlinear, damping, force


def drift_derivative(w):
    result = defaultdict(Q)
    for p, value in w.items():
        for unit, multiplier in [(Term(0, 0, imag=1), -p.x),
                                 (Term(0, 0, imag=1, root=1), -p.y)]:
            term, sign = multiply_terms(p, unit)
            result[term] += sign * multiplier * value
    return clean(result)


def check_closed_words(w):
    # Count each frequency once, regardless of the fixed complex amplitude.
    modes = sorted({k[:4] for k in w})
    counts = []
    for length in range(1, 5):
        closed = 0
        for word in combinations_with_replacement(modes, length):
            x, y, theta, psi = map(sum, zip(*word))
            if x == y == 0:
                check(('translated moment', word), (theta, psi), (0, 0))
                closed += 1
        counts.append(closed)
    return counts


def check_force(n, moving, force):
    check('real force', conjugate(force), force)
    phases = defaultdict(set)
    for k in force:
        if not (n-4)**2 <= k.norm2() <= (14*n)**2:
            raise AssertionError(('force outside band', k))
        phases[k[:2]].add(k[2:4])
    # Every mode has one angle monomial, hence its covariance is independent
    # of both angles. Compare the two bispectra including every coefficient.
    check('phases per force mode', {len(tags) for tags in phases.values()}, {1})

    def mode(x, y):
        return {k: z for k, z in force.items() if k[:2] == (x, y)}

    a = mode(-1, n)
    first = product(product(a, a), mode(2, -2*n))
    second = product(product(mode(2*n-1, -n), mode(2*n, -n)), mode(1-4*n, 2*n))
    r_factor = 4*n**3 * (Q(1, 5*n*n) - Q(1, (1-6*n)**2 + 9*n*n))
    t_prime = {Term(0, 0, theta=1): Q(2*(n*n+1), n**3)}
    r = {Term(0, 0, psi=1): Q(10, n)}
    if moving:
        t_prime[Term(0, 0, theta=1, imag=1)] = -n
        t_prime[Term(0, 0, theta=1, imag=1, root=1)] = n*n
        r[Term(0, 0, psi=1, imag=1)] = -4*n*n
        r[Term(0, 0, psi=1, imag=1, root=1)] = 2*n*n
    check('theta bispectrum', first, combine((Q(n*n-1, 4)**2, t_prime)))
    check('psi bispectrum', second, combine(((Q(1, 5)-n*n)*r_factor, r)))
    return len(phases)


def derivatives(w, rhs, g1, g2):
    # Only 0, 1 and 2 occur below the gap in the filtered inputs.
    # Apply both factors of the filter explicitly in B.
    def low(series):
        weights = {0: Q(1), 1: g1, 4: g2}
        return {k: value * weights[k.norm2()] for k, value in series.items()
                if k.norm2() in weights}

    z = low(w)
    square = product(w, w)
    c = mean_product(product(z, product(z, z)), low(rhs))
    b = mean_product(low(square), low(product(w, rhs)))
    s1 = mean_product(product(w, square), low(rhs))
    s2 = mean_product(product(z, square), rhs)
    return [combine((4, c)), combine((4, b)), combine((1, s1), (3, s2))]


def audit(n, moving):
    w, dt, nonlinear, damping, force = make_solution(n, moving)
    closed = check_closed_words(w)
    count = check_force(n, moving, force)
    a = Q(2*(2*n*n+2*n+1), 2*n+1)
    amplitude_factor = 2 if moving else 1
    md = (4*n*n + amplitude_factor*a*a)/2
    mo = 17*n*n
    m = md + mo
    length2 = 2*n*n + 2*n + 1
    j = (8*n**4 + amplitude_factor*a*a*length2 + n**2*(5*n*n+4)
         + 16*n**2*(50*n*n-12*n+1)) / (2*n**4)
    high = {k: value for k, value in w.items() if k.norm2() > 1}
    check('high viscous enstrophy loss', mean_product(high, damping), scalar(-j))
    check('enstrophy injection', mean_product(w, force), scalar(Q(1, 2) + j))
    energy_gradient = {k: value / k.norm2() for k, value in w.items()}
    check('energy injection', mean_product(energy_gradient, force), scalar(Q(1, 2) + m/n**4))
    work_d = a*(1-Q(1, length2))/4 + Q(2, n*n)
    work_d_prime = -a*(2*n*n-1)/(4*length2) + amplitude_factor*a*a/(2*n**4)
    for length, work in [(2*n*n, work_d), (length2, work_d_prime)]:
        carrier = {k: z for k, z in energy_gradient.items() if k.norm2() == length}
        check('carrier work', mean_product(carrier, force), scalar(work))
    if not work_d_prime < 0 < work_d:
        raise AssertionError(('carrier work signs', work_d, work_d_prime))
    lam = Q(4*n*n+2*n+1, 2*n**4)
    gamma2 = amplitude_factor*(2*n*a)**2
    u = -Q(n*n*(3*n*n+4), 8*(n*n+1))
    v = 16*n**3 * (-Q(3, 5) + Q(3*n*n, (6*n-1)**2 + 9*n*n))
    center = -Q(3, 4) - 9*md/4 - 3*mo
    for g1, g2 in [(Q(1), Q(1)), (Q(2, 3), Q(1, 5))]:
        values = [Q(3, 8)*g1**4, (m+Q(1, 2))**2+g2**2/8+gamma2*g1**2/2,
                  g1*(Q(3, 8)+3*m/2)]
        losses = [-Q(3, 2)*g1**4, -4*((m+Q(1, 2))*(j+Q(1, 2))+g2**2/8+gamma2*lam*g1**2/2),
                  g1*(-Q(3, 2)-3*m-3*j)]
        exports = [scalar(-Q(3, 2)*g1**4), angular(-g2**2, u*g2**2, 0),
                   angular(g1*center, 3*u*g1/4, v*g1)]
        check('values', derivatives(w, w, g1, g2), [scalar(4*x) for x in values])
        check('stationarity', derivatives(w, dt, g1, g2), [{}, {}, {}])
        check('damping', derivatives(w, damping, g1, g2), [scalar(x) for x in losses])
        check('exports', derivatives(w, nonlinear, g1, g2), [combine((-1,x)) for x in exports])
        check('forcing', derivatives(w, force, g1, g2),
              [combine((1,x), (-1,scalar(y))) for x, y in zip(exports, losses)])
        for high in [False, True]:
            part = {k: x for k, x in w.items() if (k.norm2() > 1) == high}
            rhs = product(part, part, euler=True)
            check('one band', derivatives(part, rhs, g1, g2), [{}, {}, {}])
    return {'n': n, 'c': ['1', 'sqrt(2)'] if moving else ['0', '0'],
            'closed_multisets_by_degree': closed, 'force_mode_count': count,
            'M_D': md, 'M_o': mo, 'J': j, 'U': u, 'W': v, 'S_center': center,
            'energy_work_D': work_d, 'energy_work_D_prime': work_d_prime}


def main():
    report = {
        'arithmetic': 'Q(i,sqrt(2))[exp(+-i theta), exp(+-i psi)]',
        'filters_g1_g2': [['1', '1'], ['2/3', '1/5']],
        'checks': ['closed words through degree four', 'force support and covariance',
                   'two force bispectra', 'C B S values, time derivatives, I, D and exports',
                   'single-band exports', 'energy and enstrophy injection', 'signed carrier work'],
        'cases': [audit(n, moving) for n in (16, 17, 257, 65537) for moving in (False, True)],
    }
    print(json.dumps(report, default=str, indent=2))


if __name__ == '__main__':
    main()
