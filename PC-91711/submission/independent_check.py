"""Independent spin-flip SVD and four-qubit baseline checks."""
import math
import numpy as np
from scan import alpha_w, concurrence, eof_from_c, entropy, reduced
from example_open_bell_diagonal import state as open_state
from example_classical_schmidt import state as classical_state


def concurrence_svd(rho):
    values, vectors = np.linalg.eigh((rho + rho.conj().T) / 2)
    factor = vectors @ np.diag(np.sqrt(np.maximum(values, 0)))
    y = np.array([[0, -1j], [1j, 0]])
    # Singular values of the spin-flip overlap of a pure-state ensemble.
    overlap = factor.conj().T @ np.kron(y, y) @ factor.conj()
    singular = np.linalg.svd(overlap, compute_uv=False)
    return max(0.0, singular[0] - sum(singular[1:]))


def main():
    a = alpha_w()
    w4 = np.zeros(16, complex)
    w4[[1, 2, 4, 8]] = 0.5
    w3 = np.zeros(16, complex)
    w3[[2, 4, 8]] = 1 / math.sqrt(3)
    states = [(w4, 2), (w3, 2), (open_state()[0], 2), (classical_state(), 3)]
    largest = 0.0
    for psi, m in states:
        n = int(round(math.log2(len(psi)))) - m
        for i in range(m):
            for j in range(n):
                rho = reduced(psi, (2,) * (m + n), (i, m + j))
                largest = max(largest, abs(concurrence(rho) - concurrence_svd(rho)))
    assert largest < 2e-7, largest
    E = entropy(reduced(w4, (2,) * 4, (0, 1)))
    edges = [concurrence_svd(reduced(w4, (2,) * 4, (i, j))) for i in (0, 1) for j in (2, 3)]
    lhs = sum(eof_from_c(c) ** a for c in edges)
    assert abs(E - 1) < 1e-12 and max(abs(c - 0.5) for c in edges) < 1e-12
    assert lhs < 1
    # W3 on A1,B1,B2, with A2 a product spectator, attains the boundary.
    w3 = np.zeros(16, complex)
    w3[[8, 2, 1]] = [1 / math.sqrt(2), 0.5, 0.5]
    E3 = entropy(reduced(w3, (2,) * 4, (0, 1)))
    lhs3 = sum(eof_from_c(concurrence_svd(reduced(w3, (2,) * 4, (i, j)))) ** a for i in (0, 1) for j in (2, 3))
    assert abs(lhs3 - E3 ** a) < 2e-8
    print('spin_flip_svd maximum concurrence difference', largest)
    print('W4 balanced E concurrence lhs envelope', E, edges[0], lhs, 1.0)
    print('W3 plus spectator E lhs envelope', E3, lhs3, E3 ** a)
    print('independent_check=PASS')


if __name__ == '__main__':
    main()
