"""Exact and numerical checks for the comparison with #18659, section 6."""
from fractions import Fraction as F
import numpy as np

from certificate import entropy_bounds
from separation_check import bound_in_basis


def main():
    entropy_lo, entropy_hi = entropy_bounds((F(1, 20), F(1, 10), F(3, 4), F(1, 10)))
    u_lo, u_hi = entropy_bounds((F(3, 20), F(17, 20)))
    assert F(119, 100) < entropy_lo <= entropy_hi < F(1192, 1000)
    assert F(609, 1000) < u_lo <= u_hi < F(611, 1000)
    assert 2 * u_lo > entropy_hi
    # 4/3 < alpha_W < 11/8. For u<611/1000 and E>1.19,
    # the following rational inequalities imply 2u^alpha < 1.1 < G(E).
    assert (F(17, 20) ** 3) > F(611, 1000)
    assert 2 * F(611, 1000) * F(17, 20) < F(11, 10)
    assert F(19, 100) ** 11 > F(1, 10) ** 8
    assert 2 * (1 - F(7, 10) ** 2) == F(51, 50)
    print('exact rational bounds: 1.19 < E < 1.192')
    print('exact rational bounds: 0.609 < min u_i < 0.611')
    print('all rank-one POVMs: sum u_i > E')
    print('fixed Z measurements: sum u_i^alpha_W < 1.1 < G(E)')
    print('all product bases: B >= 51/50 > 1')
    print('E and min u_i:', float(entropy_lo), float(u_lo))

    paulis = [np.array([[0, 1], [1, 0]], complex),
              np.array([[0, -1j], [1j, 0]], complex),
              np.array([[1, 0], [0, -1]], complex)]
    rho = (np.eye(4) + sum(c * np.kron(s, s) for c, s in
           zip((0.6, 0.7, -0.7), paulis))) / 4
    rng = np.random.default_rng(18659)
    max_formula_error = 0.0
    minimum = float('inf')
    for _ in range(256):
        local = []
        for _ in range(2):
            matrix = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
            q, r = np.linalg.qr(matrix)
            local.append(q @ np.diag(np.conj(np.diag(r) / np.abs(np.diag(r)))))
        basis = np.kron(*local)
        rotated = basis.conj().T @ rho @ basis
        corr = np.array([[np.trace(rotated @ np.kron(a, b)).real for b in paulis] for a in paulis])
        value = bound_in_basis(rotated)
        formula = 2 - sum(corr[:, 2] ** 2) - sum(corr[2, :] ** 2)
        minimum = min(minimum, value)
        max_formula_error = max(max_formula_error, abs(value - formula))
    assert minimum >= 51 / 50 - 1e-12 and max_formula_error < 1e-12
    print('256 basis checks: min B =', minimum, ', max formula error =', max_formula_error)
    print('comparison_18659_check=PASS')


if __name__ == '__main__':
    main()
