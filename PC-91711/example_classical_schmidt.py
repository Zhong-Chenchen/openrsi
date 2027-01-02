import math
import numpy as np
from scan import reduced, entropy, concurrence, eof_from_c

SEED = 1030
INDICES = (0, 1, 4, 7)
PROBS = np.array((0.4, 0.3, 0.2, 0.1), dtype=float)


def state(seed=SEED):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8))
    Q, R = np.linalg.qr(X)
    phases = np.diag(R) / np.maximum(np.abs(np.diag(R)), 1e-300)
    U = Q @ np.diag(np.conj(phases))
    psi = np.zeros(64, dtype=complex)
    for x, p in zip(INDICES, PROBS):
        psi[x * 8:(x + 1) * 8] = math.sqrt(p) * U[:, x]
    return psi


def alpha_w():
    x = (2 - math.sqrt(2)) / 4
    hx = -x * math.log2(x) - (1 - x) * math.log2(1 - x)
    return math.log(2) / (-math.log(hx))


def main():
    psi = state()
    dims = (2,) * 6
    E = entropy(reduced(psi, dims, (0, 1, 2)))
    es = np.array([[eof_from_c(concurrence(reduced(psi, dims, (i, 3 + j)))) for j in range(3)] for i in range(3)])
    a = alpha_w()
    k = math.floor(E)
    lhs = float(np.sum(es ** a))
    rhs = k + max(0.0, E - k) ** a
    print('seed', SEED, 'indices', INDICES, 'probabilities', PROBS.tolist())
    print('E', repr(E), 'lhs', repr(lhs), 'rhs', repr(rhs), 'gap', repr(lhs - rhs))
    print('e matrix\n', np.array2string(es, precision=12))
    print('nonzero pair count', int(np.count_nonzero(es > 1e-10)))
    print('row supports', [int(np.count_nonzero(row > 1e-10)) for row in es])
    print('nonfactorization p000*p111 - p001*p100 =', repr(float(PROBS[0] * PROBS[3] - PROBS[1] * PROBS[2])))


if __name__ == '__main__':
    main()

