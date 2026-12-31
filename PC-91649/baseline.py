"""Unnormalised Vandermonde witness from Shen, Fei and Ma, Appendix C.1."""
import itertools
import sympy as sp


def witness(d):
    a = sp.diag(*range(1, d+1))
    moments = sp.Matrix([[j**p for j in range(1, d+1)] for p in range(d)])
    target = sp.zeros(d, 1)
    target[d-2], target[d-1] = 1, sp.I
    u = moments.inv() * target
    assert moments * u == target
    # Only the cross moments enter the threshold. Norms and diagonal moments
    # may be changed by real scaling of the two vectors at each site.
    psi = sp.ones(d, 1)
    p, q = psi * psi.H, (u * u.H).expand()
    test = sp.trace(a**(d-2) * p * a**(d-1) * q).expand()
    assert sp.im(test) == 1
    return a, p, q


if __name__ == "__main__":
    for d in range(3, 13):
        a, p, q = witness(d)
        print("d", d, "moment system and length", 2*d-1, "imaginary part 1")
        if d <= 4:
            matrices = [a, p, q]
            products = [sp.eye(d)]
            for length in range(1, 2*d-1):
                products = [(u * m).expand() for u in products for m in matrices]
                assert all(sp.im(sp.trace(t)) == 0 for t in products)
                print("  length", length, "real:", len(products))
