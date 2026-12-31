"""Independent high-precision audit of the projection lift, k=3,4,5,6.

The k=3 pair here is a rational unitary rotation, independent of the published
qutrit.  For k>=4 the source's Vandermonde moments are solved over QQ before
forming its spinors at high precision.  Binary words shorter than the sharp
threshold are exhaustively checked; the lifted witness is multiplied directly
as a 2k-dimensional matrix word.  No random seeds or downloaded data are used.
"""
from itertools import product

import mpmath as mp
import numpy as np
import scipy.linalg
import sympy as sp

mp.mp.dps = 100
ZERO = mp.mpf("1e-76")


def mpq(q):
    q = sp.sympify(q)
    return mp.mpf(int(sp.numer(q))) / int(sp.denom(q))


def mpcomplex(x):
    return mp.mpc(mpq(sp.re(x)), mpq(sp.im(x)))


def maxnorm(a):
    return max((abs(x) for x in a), default=mp.mpf(0))


def tr(a):
    return sum((a[j, j] for j in range(a.rows)), mp.mpc(0))


def rational_qutrit():
    c, s = sp.Rational(3, 5), sp.Rational(4, 5)
    r12 = sp.Matrix([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    r23 = sp.Matrix([[1, 0, 0], [0, c, s], [0, -s, c]])
    r13 = sp.Matrix([[c, 0, sp.I*s], [0, 1, 0], [sp.I*s, 0, c]])
    u = r12*r23*r13
    a = sp.diag(0, 1, 2)
    b = sp.simplify(u*sp.diag(0, 1, 2)*u.H)
    assert sp.simplify(u.H*u) == sp.eye(3) and b.eigenvals() == {0: 1, 1: 1, 2: 1}
    first = sp.im(sp.trace(a**2*b*a*b**2)).expand()
    assert first == sp.Rational(20736, 78125)
    total = 0
    for length in range(1, 6):
        for word in product((a, b), repeat=length):
            z = sp.eye(3)
            for op in word:
                z = z*op
            assert sp.im(sp.trace(z)).expand() == 0
            total += 1
    # The rows of z are an exact-radical square root of b.
    z = mp.matrix([[mpcomplex(u[j, i].conjugate())*mp.sqrt(i)
                    for j in range(3)] for i in (1, 2)])
    print("qutrit QQ: 62 shorter binary words real; target Im=20736/78125")
    return z


def vandermonde_factor(k):
    v = sp.Matrix([[j**p for j in range(1, k+1)] for p in range(k)])
    rhs = sp.zeros(k, 3)
    for j in range(3):
        rhs[k-3+j, j] = 1
    xi = v.inv()*rhs
    assert v*xi == rhs
    x = [[mpq(xi[j, h]) for h in range(3)] for j in range(k)]
    norms = [mp.sqrt(sum(y*y for y in row)) for row in x]
    scale = sum(norms)
    phi = mp.matrix(k, 2)
    for j, (xx, yy, zz) in enumerate(x):
        assert norms[j]+zz > 0
        a = mp.sqrt((norms[j]+zz)/scale)
        b = mp.mpc(xx, yy)/(scale*a)
        # The j-th row is the conjugate transpose of the column spinor.
        phi[j, 0], phi[j, 1] = a, mp.conj(b)
    assert maxnorm(phi.H*phi-mp.eye(2)) < ZERO
    return phi.H, scale


def mul2(a, b):
    return (a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3],
            a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3])


def word_matrix(word, ops):
    p = mp.eye(ops[0].rows)
    for bit in word:
        p = p*ops[bit]
    return p


def audit_shorter(k, f1, factor, t, threshold):
    # For k>=4, use the 2x2 compression as an independent algorithm.
    # For k=3 use direct multiplication in the original dimension.
    b = factor.H*factor
    moments = []
    for p in range(threshold):
        m = factor*(f1**p)*factor.H
        moments.append((m[0, 0], m[0, 1], m[1, 0], m[1, 1]))
    counts = []
    worst = mp.mpf(0)
    for length in range(1, threshold):
        count = 0
        for word in product((0, 1), repeat=length):
            if k == 3:
                value = tr(word_matrix(word, (f1, t*b)))
            elif 1 not in word:
                value = tr(f1**length)
            else:
                first = word.index(1)
                rotated = word[first:]+word[:first]
                powers, p = [], 0
                for bit in rotated[1:]:
                    if bit == 1:
                        powers.append(p)
                        p = 0
                    else:
                        p += 1
                powers.append(p)
                cur = (mp.mpc(1), mp.mpc(0), mp.mpc(0), mp.mpc(1))
                for p in powers:
                    cur = mul2(cur, moments[p])
                value = (cur[0]+cur[3])*t**len(powers)
                # Independently compare the compression and full matrices
                # for every word of length at most 4.
                if length <= 4:
                    direct = tr(word_matrix(word, (f1, t*b)))
                    assert abs(value-direct) < ZERO
            worst = max(worst, abs(mp.im(value)))
            assert abs(mp.im(value)) < ZERO
            count += 1
        counts.append(count)
    return counts, worst


def realify_projection_pair(p, q):
    """Build a CS basis, independently verifying pairwise realifiability."""
    ev, up = np.linalg.eigh(p)
    on = np.flatnonzero(ev > 0.5)
    off = np.flatnonzero(ev <= 0.5)
    u1, u0 = up[:, on], up[:, off]
    q11, q21, q00 = u1.conj().T@q@u1, u0.conj().T@q@u1, u0.conj().T@q@u0
    lam, w = np.linalg.eigh(q11)
    u1 = u1@w
    v = []
    for j, value in enumerate(lam):
        if 1e-9 < value < 1-1e-9:
            col = q21@w[:, j]
            v.append(col/np.linalg.norm(col))
    vv = np.column_stack(v) if v else np.empty((len(off), 0), dtype=complex)
    rest = scipy.linalg.null_space(vv.conj().T) if v else np.eye(len(off))
    if rest.shape[1]:
        _, rot = np.linalg.eigh(rest.conj().T@q00@rest)
        rest = rest@rot
    u0 = u0@np.column_stack((vv, rest))
    basis = np.column_stack((u1, u0))
    return max(np.max(np.abs(np.imag(basis.conj().T@p@basis))),
               np.max(np.abs(np.imag(basis.conj().T@q@basis))),
               np.max(np.abs(basis.conj().T@basis-np.eye(len(p)))))


def run(k):
    d = 2*k
    a = mp.diag([mp.mpf(j) for j in range(k)])
    epsilon = mp.mpf(1)/(2*(k-1))
    f1 = epsilon*a
    if k == 3:
        factor = rational_qutrit()
        target_word = (0, 0, 1, 0, 1, 1)
        scale = None
        target_exact = mp.mpf(20736)/78125
    else:
        factor, scale = vandermonde_factor(k)
        target_word = ((0,)*(k-3)+(1,)+(0,)*(k-2)+(1,)
                       +(0,)*(k-1)+(1,))
        target_exact = 2/scale**3
    b = factor.H*factor
    inverse = mp.diag([1/(1-f1[j, j]) for j in range(k)])
    gram = factor*inverse*factor.H
    h0, h1 = mp.re(gram[0, 0]), mp.re(gram[1, 1])
    disc = mp.sqrt((h0-h1)**2+4*abs(gram[0, 1])**2)
    top, other = (h0+h1+disc)/2, (h0+h1-disc)/2
    assert top > other > 0
    t = 1/top
    f2 = t*b
    f3 = mp.eye(k)-f1-f2
    vals, vecs = mp.eighe(f3)
    assert abs(vals[0]) < ZERO and all(vals[j] > 0 for j in range(1, k))
    # V has full-row-rank blocks with V_j^* V_j=F_j.
    v1 = mp.matrix(k-1, k)
    for j in range(1, k):
        v1[j-1, j] = mp.sqrt(f1[j, j])
    v2 = mp.sqrt(t)*factor
    v3 = mp.matrix(k-1, k)
    for j in range(1, k):
        for h in range(k):
            v3[j-1, h] = mp.sqrt(vals[j])*mp.conj(vecs[h, j])
    v = mp.matrix(d, k)
    for row, block in ((0, v1), (k-1, v2), (k+1, v3)):
        for i in range(block.rows):
            for j in range(k):
                v[row+i, j] = block[i, j]
    q = v*v.H
    p1 = mp.diag([int(j < k-1) for j in range(d)])
    p2 = mp.diag([int(k-1 <= j < k+1) for j in range(d)])
    assert maxnorm(v.H*v-mp.eye(k)) < ZERO
    assert maxnorm(q*q-q) < ZERO and maxnorm(v.H*p1*v-f1) < ZERO
    assert maxnorm(v.H*p2*v-f2) < ZERO
    assert maxnorm(v.H*(mp.eye(d)-p1-p2)*v-f3) < ZERO
    threshold = 3*k-3
    counts, worst = audit_shorter(k, f1, factor, t, threshold)
    assert len(target_word) == threshold
    base = tr(word_matrix(target_word, (f1, f2)))
    expected = target_exact*epsilon**(3*k-6)*t**3
    assert abs(mp.im(base)/expected-1) < mp.mpf("1e-70")
    lifted = tuple(bit for x in target_word for bit in (2, x))
    lifted_trace = tr(word_matrix(lifted, (p1, p2, q)))
    assert abs((lifted_trace-base)/base) < mp.mpf("1e-70")
    states = ((mp.eye(d)+p1)/(d+k-1), (mp.eye(d)+p2)/(d+2),
              (mp.eye(d)+q)/(d+k))
    state_trace = tr(word_matrix(lifted, states))
    denom = (d+k-1)**target_word.count(0)*(d+2)**target_word.count(1)*(d+k)**threshold
    assert abs(mp.im(state_trace)*denom/mp.im(base)-1) < mp.mpf("1e-60")
    pencil = p2+3*(mp.eye(d)-p1-p2)+q/7
    spectrum, _ = mp.eighe(pencil)
    gaps = [spectrum[j+1]-spectrum[j] for j in range(d-1)]
    pole_distance = min(abs(x-y) for x in spectrum for y in (0, 1, 3))
    assert min(gaps) > 0 and pole_distance > 0
    pn = [np.array([[complex(x[i, j]) for j in range(d)]
                    for i in range(d)]) for x in (p1, p2, q)]
    residuals = [realify_projection_pair(pn[i], pn[j])
                 for i, j in ((0, 1), (0, 2), (1, 2))]
    assert max(residuals) < 1e-9
    print("d=%d k=%d: ranks %d,2,%d; binary shorter counts %s" %
          (d, k, k-1, k-1, counts))
    print("  t=%s eigengap(K)=%s F3-next=%s" %
          (mp.nstr(t, 14), mp.nstr(disc, 7), mp.nstr(vals[1], 7)))
    print("  max shorter |Im|=%s; witness order %d Im=%s" %
          (mp.nstr(worst, 5), 2*threshold, mp.nstr(mp.im(base), 14)))
    print("  normalized witness Im=%s; pencil min gap=%s, pole distance=%s" %
          (mp.nstr(mp.im(state_trace), 14), mp.nstr(min(gaps), 7),
           mp.nstr(pole_distance, 7)))
    print("  explicit real CS bases: maximum residual %.3g" % max(residuals))


if __name__ == "__main__":
    print("Precision: 100 decimal digits; no random seed; zero tolerance 1e-76")
    for dim in (3, 4, 5, 6):
        run(dim)
    print("PASS independent projection-lift audit")
