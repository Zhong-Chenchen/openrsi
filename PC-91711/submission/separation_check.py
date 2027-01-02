"""Reproduce the independent basis-uniform and measurement-gap checks."""
from fractions import Fraction as F
import math
import numpy as np

from certificate import entropy_bounds
from independent_check import concurrence_svd
from scan import entropy, reduced


P = (F(49, 160), F(47, 160), F(35, 160), F(29, 160))


def purification():
    bells = np.array([[1, 0, 0, 1], [1, 0, 0, -1],
                      [0, 1, 1, 0], [0, 1, -1, 0]], dtype=complex) / math.sqrt(2)
    rng = np.random.default_rng(184)
    matrix = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
    q, r = np.linalg.qr(matrix)
    unitary = q @ np.diag(np.conj(np.diag(r) / np.abs(np.diag(r))))
    psi = np.zeros((4, 2, 2, 2), dtype=complex)
    for k in range(4):
        psi[:, :, :, 0] += (math.sqrt(float(P[k])) * bells[k, :, None, None]
                             * unitary[:, k].reshape(1, 2, 2))
    before = psi.copy()
    theta = math.pi / 5
    psi[:, :, 1, 0] = math.cos(theta) * before[:, :, 1, 0] - math.sin(theta) * before[:, :, 0, 1]
    psi[:, :, 0, 1] = math.sin(theta) * before[:, :, 1, 0] + math.cos(theta) * before[:, :, 0, 1]
    return psi.reshape(-1)


def bound_in_basis(rho):
    total = 0.0
    for direction in (1, 2):
        roots = []
        for x in range(4):
            y = x ^ direction
            if x < y:
                minor = (rho[x, x].real * rho[y, y].real - abs(rho[x, y]) ** 2)
                roots.append(math.sqrt(max(0.0, minor)))
        total += 4 * sum(roots) ** 2
    return total


def main():
    p_lower, p_upper = entropy_bounds(P)
    h_lower, h_upper = entropy_bounds((F(2, 5), F(3, 5)))
    gap_lower = p_lower - 2 * h_upper
    gap_upper = p_upper - 2 * h_lower
    assert F(26, 1000) < gap_lower <= gap_upper < F(27, 1000)
    spectral_bound = 32 * P[-1] ** 2
    assert spectral_bound == F(841, 800) and spectral_bound > 1
    assert P[0] * P[3] != P[1] * P[2]
    print('exact rational checks: 0.026 < H(P)-2*h2(2/5) < 0.027')
    print('exact rational all-product-basis bound: B >=', spectral_bound, '> 1')
    print('exact product-spectrum cross products:', P[0] * P[3], P[1] * P[2])
    print('certified entropy gap:', float(gap_lower), float(gap_upper))

    psi = purification()
    rho = reduced(psi, (2,) * 5, (0, 1))
    assert np.allclose(np.linalg.eigvalsh(rho), sorted(map(float, P)), atol=1e-12)
    u = 2 * (-0.4 * math.log2(0.4) - 0.6 * math.log2(0.6))
    assert abs(entropy(rho) - u - float(gap_lower)) < 1e-12
    rng = np.random.default_rng(91711)
    observed = []
    for _ in range(256):
        local = []
        for _ in range(2):
            matrix = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
            q, r = np.linalg.qr(matrix)
            local.append(q @ np.diag(np.conj(np.diag(r) / np.abs(np.diag(r)))))
        basis = np.kron(*local)
        observed.append(bound_in_basis(basis.conj().T @ rho @ basis))
    assert min(observed) >= float(spectral_bound) - 1e-12
    concurrences = [[concurrence_svd(reduced(psi, (2,) * 5, (i, 2 + j)))
                     for j in range(3)] for i in range(2)]
    print('numerical rho eigenvalues:', np.linalg.eigvalsh(rho).tolist())
    print('numerical E and sum u:', entropy(rho), u)
    print('256 product bases, B minimum:', min(observed))
    print('cross-pair concurrences:', concurrences)
    print('separation_check=PASS')


if __name__ == '__main__':
    main()
