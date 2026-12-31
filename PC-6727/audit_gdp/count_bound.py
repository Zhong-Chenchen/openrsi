"""Two-table upper bound for an integer power-multinomial likelihood.

All certificate arithmetic is rational after enclosing each logarithm with
adjacent decimals. The construction of candidate tables is only a proposal.
"""
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from math import ceil, floor, fsum, isfinite, log, exp


def integer_counts(values, minimum=1):
    values = tuple(values)
    result = tuple(int(v) for v in values)
    if not result or any(v < minimum or v != x for v, x in zip(result, values, strict=True)):
        raise ValueError(f'Expected integer observations >= {minimum}')
    return result


@lru_cache(maxsize=20000)
def enclosure(value, function='ln'):
    """Use the correctly rounded Decimal ln or exp and a one-ulp guard."""
    with localcontext() as context:
        context.prec = 48
        x = Decimal(str(value))
        if function == 'ln':
            if x == 1:
                return Fraction(0), Fraction(0)
            result = x.ln()
        elif function == 'exp':
            if x == 0:
                return Fraction(1), Fraction(1)
            result = x.exp()
        else:
            raise ValueError(function)
        return Fraction(result.next_minus()), Fraction(result.next_plus())


def propose(x, total, beta, *, reserve=1):
    """Reserve zero or one in each cell, apportion the rest by power weights."""
    x = integer_counts(x)
    if reserve not in (0, 1):
        raise ValueError('Invalid reservation')
    remainder = int(total) - reserve * len(x)
    if remainder < 0 or total != int(total) or not isfinite(float(beta)):
        raise ValueError('Invalid total or exponent')
    powers = [float(beta) * log(t) for t in x]
    center = max(powers)
    weights = [exp(t - center) for t in powers]
    normalizer = fsum(weights)
    raw = [remainder * w / normalizer for w in weights]
    table = [reserve + floor(a) for a in raw]
    order = sorted(range(len(x)), key=lambda i: raw[i] - floor(raw[i]), reverse=True)
    for i in order[:int(total) - sum(table)]:
        table[i] += 1
    if sum(table) != total:
        raise ArithmeticError('Could not apportion total at working precision')
    return table


def person_certificate(x, y, below, above, cut, *, allow_zeros=False):
    """Bound log Pr(Y=y) uniformly over beta under p_i proportional to x_i**beta.

    Valid also if conditioning on any fixed event containing all three
    count vectors. Use positive integers by default. Set allow_zeros=True
    to permit zero counts in the observed and witness arrays. The
    exponent cut is interpreted as an exact decimal string or fraction.
    """
    minimum = 0 if allow_zeros else 1
    x, y = integer_counts(x), integer_counts(y, minimum)
    cut = Fraction(str(cut))
    bounds = {}
    for side, table in (('below', below), ('above', above)):
        z = integer_counts(table, minimum)
        if len(x) != len(y) or len(x) != len(z) or sum(y) != sum(z):
            raise ValueError('Incompatible lengths or totals')
        low = high = factorial_upper = Fraction(0)
        for population, observed, proposed in zip(x, y, z, strict=True):
            left, right = enclosure(population)
            d = observed - proposed
            low += d * (left if d >= 0 else right)
            high += d * (right if d >= 0 else left)
            # Integrate log from 1 to m and add log m for the upper bound.
            # Linear terms cancel after summing. Handle log(0!) = 0 exactly.
            if proposed:
                factorial_upper += (proposed + 1) * enclosure(proposed)[1] + 1
            if observed:
                factorial_upper -= observed * enclosure(observed)[0] + 1
        if (side == 'below' and low < 0) or (side == 'above' and high > 0):
            raise ValueError('Witness has the wrong sign for ' + side)
        upper = factorial_upper + cut * (high if cut >= 0 else low)
        bounds[side] = dict(delta_s_floor=floor(low), delta_s_ceil=ceil(high),
                            log_ratio_upper=ceil(upper))
    bounds['log_probability_upper'] = min(0, max(b['log_ratio_upper'] for b in bounds.values()))
    return bounds


def box_loss(y, min_singular, innovation_norm, max_shift, radius=0.5):
    """Floating-point log-density loss over a box, for variance >= 1.

    The caller supplies a lower singular-value bound on the mixing matrix,
    the innovation norm at y and the upper absolute component shift.
    """
    y = integer_counts(y)
    if min_singular <= 0 or innovation_norm < 0 or max_shift < 0:
        raise ValueError('Invalid norm bound')
    if not 0 < radius < min(y):
        raise ValueError('Box must stay in the positive orthant')
    radii = [-log(1 - radius / v) for v in y]
    h = fsum(r * r for r in radii) ** 0.5 / min_singular
    return fsum(radii) + h * (innovation_norm + len(y) ** 0.5 * max_shift) + h * h / 2


def hierarchy_box_certificate(x, y, params, groups):
    """Rigorous coarse unit-box lower bound for the homogeneous two-level model.

    params contains exact decimal strings, groups is the number of independent
    regional bits. Requires a correlation R with eigenvalue >= (1-rho)(1-lambda),
    diagonal 1, scale s <= 1, and both mixture probabilities <= 1/2.
    """
    from math import isqrt

    x, y = integer_counts(x), integer_counts(y)
    n = len(x)
    if len(y) != n or not 1 <= groups <= n:
        raise ValueError('Invalid group count or sample length')
    p = {key: Fraction(str(value)) for key, value in params.items()}
    s_lo, s_hi = enclosure(params['log_scale'], 'exp')
    r_hi = enclosure(params['log_ratio'], 'exp')[1]
    odds_hi = enclosure(params['logit_jump'], 'exp')[1]
    q_hi = odds_hi / (1 + odds_hi)
    beta, c, shift, v = p['beta'], p['c'], abs(p['shift']), p['jump_var']
    rho, lam = p['rho'], p['lambda']
    if (s_hi > 1 or p['log_ratio'] < 0 or v < 0 or beta < 0 or
            p['logit_prob'] > 0 or p['logit_jump'] > 0 or
            not (0 <= rho < 1 and 0 <= lam < 1)):
        raise ValueError('Parameters outside the proved range')
    x_log = [enclosure(a) for a in x]
    mean_lo, mean_hi = (sum(col) / n for col in zip(*x_log))
    residual_sq = jacobian = Fraction(0)
    for (lx, ux), observed in zip(x_log, y, strict=True):
        ly = enclosure(f'{observed - 1}.5')[0]
        uy = enclosure(f'{observed}.5')[1]
        residual_sq += max(abs(ly - c - beta * (ux - mean_lo)),
                           abs(uy - c - beta * (lx - mean_hi)))**2
        jacobian += uy
    residual_hi = isqrt(max(0, ceil(residual_sq) - 1)) + 1
    root_hi = isqrt(n - 1) + 1
    psi_hi = (q_hi * shift * n * s_hi
              + root_hi * ((r_hi**2 + v) / 2 + shift**2 / 8) * s_hi**2)
    min_eigen = s_lo**2 * (1 - rho) * (1 - lam)
    quadratic_hi = (residual_hi + psi_hi)**2 / (2 * min_eigen)
    density_lower = floor(-groups - 2 * n - jacobian - quadratic_hi)
    return dict(residual_norm_upper=residual_hi, psi_norm_upper=ceil(psi_hi),
                quadratic_upper=ceil(quadratic_hi), log_density_lower=density_lower,
                nearest_integer_log_mass_lower=density_lower,
                unbiased_integer_log_mass_lower=density_lower - n)
