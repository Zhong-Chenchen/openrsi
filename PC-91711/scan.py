import argparse
import math
import platform
import sys

import numpy as np


def entropy(rho):
    vals = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    vals = vals[vals > 1e-14]
    return float(-np.sum(vals * np.log2(vals)))


def reduced(psi, dims, keep):
    n = len(dims)
    keep = tuple(keep)
    trace = tuple(i for i in range(n) if i not in keep)
    perm = keep + trace
    ten = np.asarray(psi).reshape(dims).transpose(perm)
    dk = int(np.prod([dims[i] for i in keep], dtype=int))
    dt = int(np.prod([dims[i] for i in trace], dtype=int))
    mat = ten.reshape(dk, dt)
    return mat @ mat.conj().T


def concurrence(rho):
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    yy = np.kron(sy, sy)
    rt = yy @ rho.conj() @ yy
    vals = np.linalg.eigvals(rho @ rt)
    vals = np.maximum(np.real(vals), 0.0)
    roots = np.sort(np.sqrt(vals))[::-1]
    return float(max(0.0, roots[0] - roots[1] - roots[2] - roots[3]))


def eof_from_c(c):
    p = (1 + math.sqrt(max(0.0, 1 - c * c))) / 2
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)


def alpha_w():
    x = (2 - math.sqrt(2)) / 4
    h = -x * math.log2(x) - (1 - x) * math.log2(1 - x)
    return math.log(2) / (-math.log(h))


def one_state(rng, m, n):
    N = m + n
    psi = rng.normal(size=2**N) + 1j * rng.normal(size=2**N)
    psi /= np.linalg.norm(psi)
    dims = (2,) * N
    rhoA = reduced(psi, dims, tuple(range(m)))
    E = entropy(rhoA)
    es = np.zeros((m, n))
    for i in range(m):
        for j in range(n):
            rho = reduced(psi, dims, (i, m + j))
            es[i, j] = eof_from_c(concurrence(rho))
    return E, es


def G(E, a):
    # Keep the exact integer branch stable under downward floating-point error.
    k = math.floor(E)
    residual = max(0.0, E - k)
    return k + residual ** a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--m', type=int, default=2)
    ap.add_argument('--n', type=int, default=3)
    ap.add_argument('--samples', type=int, default=2000)
    ap.add_argument('--seed', type=int, default=91711)
    args = ap.parse_args()
    a = alpha_w()
    rng = np.random.default_rng(args.seed)
    best = (-math.inf, None)
    violations = []
    for t in range(args.samples):
        E, es = one_state(rng, args.m, args.n)
        lhs = float(np.sum(es ** a))
        rhs = G(E, a)
        gap = lhs - rhs
        if gap > best[0]:
            best = (gap, (t, E, lhs, rhs, es.copy()))
        if gap > 1e-9:
            violations.append((t, gap, E, lhs, rhs, es.copy()))
    print('python', sys.version.replace('\n', ' '))
    print('numpy', np.__version__, 'platform', platform.platform())
    print('m,n,samples,seed', args.m, args.n, args.samples, args.seed)
    print('alpha_W', repr(a))
    print('best_gap', repr(best[0]))
    if best[1] is not None:
        t,E,lhs,rhs,es = best[1]
        print('best_t,E,lhs,rhs', t, repr(E), repr(lhs), repr(rhs))
        print('best_e', np.array2string(es, precision=12, suppress_small=False))
    print('violations', len(violations))


if __name__ == '__main__':
    main()

