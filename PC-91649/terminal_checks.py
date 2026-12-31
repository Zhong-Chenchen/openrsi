#!/usr/bin/env python3
"""Exact checks of the terminal-link trace identity and degree counts."""

from sympy import I, Matrix, Rational, eye, prod, zeros


def terminal_example(d, distance, skew=False):
    """Return a path example whose first nonzero core hit is at distance."""
    core = d - 2
    assert 0 <= distance < core
    assert not skew or distance + 1 < core

    adjacency = zeros(core)
    for k in range(core - 1):
        adjacency[k, k + 1] = 1
        adjacency[k + 1, k] = 1

    x = zeros(d)
    y = zeros(d)
    x[:core, :core] = adjacency
    x[0, core] = 1
    x[core, 0] = 1
    y[0, core] = -I
    y[core, 0] = I
    y[0, core + 1] = 1
    y[core + 1, 0] = 1

    operator = zeros(d)
    if skew:
        operator[distance, distance + 1] = 1
        operator[distance + 1, distance] = -1
    else:
        operator[distance, distance] = 1

    p = zeros(d, 1)
    p[0] = 1
    for k in range(distance):
        assert operator * x**k * p == zeros(d, 1)
    assert operator * x**distance * p != zeros(d, 1)

    z = x**distance
    dz = operator * z
    assert dz[:core, core:] == zeros(core, 2)
    assert dz[core:, :] == zeros(2, d)
    r = dz.conjugate().T * dz
    assert r[core:, :] == zeros(2, d)
    assert r[:, core:] == zeros(d, 2)
    value = (r * (x * y - y * x)).trace().expand(complex=True)
    assert value == 2 * I
    assert (p.T * r * p)[0] == 1
    return value


def parity_test(m):
    """Construct a largest-rank real symmetric anticommuting partner."""
    for plus in range(m + 1):
        minus = m - plus
        involution = Matrix.diag(*([1] * plus + [-1] * minus))
        partner = zeros(m)
        for k in range(min(plus, minus)):
            partner[k, plus + k] = 1
            partner[plus + k, k] = 1
        assert involution * partner + partner * involution == zeros(m)
        assert partner.rank() == 2 * min(plus, minus)
        if m % 2:
            assert partner.det() == 0
        elif plus == minus:
            assert partner * partner == eye(m)


def vandermonde_test(d):
    """Verify the moment vector proportional to inverse derivatives."""
    eigenvalues = list(range(1, d + 1))
    weights = [
        Rational(1, prod(value - other for other in eigenvalues if other != value))
        for value in eigenvalues
    ]
    for degree in range(d - 1):
        assert sum(weight * value**degree for value, weight in zip(eigenvalues, weights)) == 0
    assert sum(weight * value**(d - 1) for value, weight in zip(eigenvalues, weights)) == 1


def main():
    print("Exact complex terminal-link tests")
    for d in (7, 9, 11):
        core = d - 2
        count = 0
        for distance in range(core):
            terminal_example(d, distance)
            count += 1
        for distance in range(core - 1):
            terminal_example(d, distance, skew=True)
            count += 1
        parity_test(core)
        vandermonde_test(d)
        budget = 3 * d - 8
        quadratic_cost = 2 * d - 2
        cubic_cost = 2 * d - 1
        print(
            f"d={d}: {count} symmetric/skew path identities passed; "
            f"odd-core parity and moments passed; quadratic={quadratic_cost}, "
            f"cubic={cubic_cost}, budget={budget}"
        )
    parity_test(4)
    print("even-core control: invertible anticommuting partner exists")
    print("All checks passed. Finite examples do not prove the general bound.")


if __name__ == "__main__":
    main()
