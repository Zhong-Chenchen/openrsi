import math
import numpy as np

from scan import concurrence, entropy, eof_from_c, reduced


def state():
    # Bell diagonal rho_A with c_x=.10, c_y=.05, c_z=.70.
    p = np.array([0.4375, 0.4125, 0.1125, 0.0375], dtype=float)
    bells = [
        np.array([1, 0, 0, 1], complex) / math.sqrt(2),
        np.array([1, 0, 0, -1], complex) / math.sqrt(2),
        np.array([0, 1, 1, 0], complex) / math.sqrt(2),
        np.array([0, 1, -1, 0], complex) / math.sqrt(2),
    ]
    # A fixed global unitary on B1B2, with B3 in |0>.
    rng = np.random.default_rng(184)
    X = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
    Q, R = np.linalg.qr(X)
    phases = np.diag(R) / np.maximum(np.abs(np.diag(R)), 1e-300)
    U = Q @ np.diag(np.conj(phases))
    psi = np.zeros(32, complex)
    for k in range(4):
        for b12, coeff in enumerate(U[:, k]):
            for a, amp in enumerate(bells[k]):
                index = (a << 3) | (b12 << 1)
                psi[index] += math.sqrt(p[k]) * amp * coeff
    # Rotate |10> and |01> on B2 B3. This activates B3 without
    # changing rho_A or its analytic information certificate.
    tensor = psi.reshape(4, 2, 2, 2).copy()
    theta = math.pi / 5
    old = tensor.copy()
    tensor[:, :, 1, 0] = math.cos(theta) * old[:, :, 1, 0] - math.sin(theta) * old[:, :, 0, 1]
    tensor[:, :, 0, 1] = math.sin(theta) * old[:, :, 1, 0] + math.cos(theta) * old[:, :, 0, 1]
    return tensor.reshape(32), p


def partial_trace_one(rho, keep):
    tensor = rho.reshape(2, 2, 2, 2)
    if keep == 0:
        return np.trace(tensor, axis1=1, axis2=3)
    return np.trace(tensor, axis1=0, axis2=2)


def info(rho):
    # Z measurements on q=A1 and R=A2.
    rho_q = partial_trace_one(rho, 0)
    rho_r = partial_trace_one(rho, 1)
    pxy = np.real(np.diag(rho)).reshape(2, 2)
    px = pxy.sum(axis=1)
    py = pxy.sum(axis=0)
    I_cl = sum(
        pxy[x, y] * math.log2(pxy[x, y] / (px[x] * py[y]))
        for x in range(2) for y in range(2) if pxy[x, y] > 0
    )
    cond_r = []
    for x in range(2):
        block = rho[x * 2:(x + 1) * 2, x * 2:(x + 1) * 2] / px[x]
        cond_r.append(entropy(block))
    cond_q = []
    for y in range(2):
        block = np.array([[rho[2 * x + y, 2 * x2 + y] for x2 in range(2)] for x in range(2)]) / py[y]
        cond_q.append(entropy(block))
    J_q_to_R = entropy(rho_r) - sum(px[x] * cond_r[x] for x in range(2))
    J_R_to_q = entropy(rho_q) - sum(py[y] * cond_q[y] for y in range(2))
    I_quantum = entropy(rho_q) + entropy(rho_r) - entropy(rho)
    return I_quantum, I_cl, J_q_to_R, J_R_to_q, pxy, rho_q, rho_r


def pauli_correlations(rho):
    sx = np.array([[0, 1], [1, 0]], complex)
    sy = np.array([[0, -1j], [1j, 0]], complex)
    sz = np.array([[1, 0], [0, -1]], complex)
    pauli = (sx, sy, sz)
    return np.array([[float(np.real(np.trace(rho @ np.kron(a, b)))) for b in pauli] for a in pauli])


def main():
    psi, p = state()
    dims = (2,) * 5
    rho_a = reduced(psi, dims, (0, 1))
    E = entropy(rho_a)
    es = np.array([[eof_from_c(concurrence(reduced(psi, dims, (i, 2 + j)))) for j in range(3)] for i in range(2)])
    alpha = 1.3608021083178212
    lhs = float(np.sum(es ** alpha))
    rhs = math.floor(E) + max(0.0, E - math.floor(E)) ** alpha
    Iq, Icl, J1, J2, pxy, rho_q, rho_r = info(rho_a)
    T = pauli_correlations(rho_a)
    print('p', p.tolist(), 'unitary_seed', 184, 'B2_B3_rotation', 'pi/5')
    print('E', repr(E), 'lhs', repr(lhs), 'rhs', repr(rhs), 'gap', repr(lhs - rhs))
    print('e matrix')
    print(np.array2string(es, precision=12))
    print('I_quantum', repr(Iq), 'I_classical', repr(Icl), 'JqR', repr(J1), 'JRq', repr(J2))
    print('condition gap Jsum-Iquantum', repr(J1 + J2 - Iq), 'sufficient gap 2Icl-Iquantum', repr(2 * Icl - Iq))
    print('diag', pxy.tolist(), 'offdiag_norm', repr(float(np.linalg.norm(rho_a - np.diag(np.diag(rho_a))))) )
    print('Pauli_T')
    print(np.array2string(T, precision=12))
    print('Pauli_T_rank', int(np.linalg.matrix_rank(T, tol=1e-10)))


if __name__ == '__main__':
    main()

