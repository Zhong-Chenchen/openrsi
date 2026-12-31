"""Exact counterexamples and terminal-plane checks, independent of odd.md.

All arithmetic is in Q(i).  These finite examples check identities and
budget boundaries; they do not replace the all-dimensional odd proof.
"""
import sympy as s


def unit(n, i):
    v = s.zeros(n, 1)
    v[i] = 1
    return v


def matrix_unit(n, i, j):
    return unit(n, i)*unit(n, j).T


def imtrace(a):
    return s.simplify(s.im(s.trace(a)).expand(complex=True))


def simple_combination_counterexample():
    a = s.diag(0, 1, 3)
    b = s.Matrix([[0, 1, 2], [1, 0, 3], [2, 3, 0]])
    u = s.Matrix([1, s.I, 1+s.I])
    c = s.simplify(u*u.H)
    ident = s.eye(3)
    rho1, rho2, rho3 = (a+ident)/7, (b+6*ident)/18, (c+ident)/7
    assert all(s.trace(m) == 1 and m == m.H for m in (rho1, rho2, rho3))
    assert c.rank() == 1
    # Diagonal dominance of b+6I proves rho2 is positive; the other two
    # matrices are manifestly positive. Pairs with rho3 contain a rank-one
    # perturbation of a scalar and are therefore jointly realifiable.
    assert all(6 > sum(abs(b[i,j]) for j in range(3) if j != i)
               for i in range(3))
    t = rho1+rho3
    x = s.symbols("x")
    discriminant = s.discriminant(t.charpoly(x).as_expr(), x)
    imaginary = imtrace(t**2*rho2*t*rho2**2)
    assert discriminant == s.Rational(1101, 7**6)
    assert imaginary == -s.Rational(90, 7**3*18**3)
    print("PASS pairwise inputs do not pass to a simple sum:")
    print("  discriminant", discriminant, "binary trace Im", imaginary)


def terminal_tests(d):
    m, n = d-2, d
    p, q1, q2 = m-1, m, m+1
    chain = s.zeros(n)
    for i in range(m-1):
        chain[i,i+1] = chain[i+1,i] = 1
    x = matrix_unit(n,p,q1)+matrix_unit(n,q1,p)
    y = matrix_unit(n,p,q2)+matrix_unit(n,q2,p)
    h = s.I*(matrix_unit(n,q1,q2)-matrix_unit(n,q2,q1))
    pvec = unit(n, p)
    tests = 0
    for j in range(m):
        index = m-1-j
        dmat = matrix_unit(n,index,index)
        assert all(dmat*chain**ell*pvec == s.zeros(n,1) for ell in range(j))
        assert dmat*chain**j*pvec != s.zeros(n,1)
        r = chain**j*dmat*chain**j
        assert dmat*dmat == dmat and dmat.rank() == 1
        assert imtrace(r*x*h*y) == 1
        assert 2*j+1+3 <= 3*d-7
        tests += 1
    for j in range(m-1):
        a, b = m-1-j, m-2-j
        dmat = matrix_unit(n,a,b)-matrix_unit(n,b,a)
        assert all(dmat*chain**ell*pvec == s.zeros(n,1) for ell in range(j))
        assert dmat*chain**j*pvec != s.zeros(n,1)
        r = chain**j*dmat.T*dmat*chain**j
        assert dmat.rank() == 2 and dmat.T == -dmat
        assert imtrace(r*x*h*y) == 1
        assert 2*j+2+3 <= 3*d-7
        tests += 1
    # The final plane can have a genuinely nonreal internal coupling even
    # while its vector Gram matrix and all other entries are real.
    assert h[q1,q2] == s.I and h[:m,:] == s.zeros(m,n)
    assert d-1+2*(d-3) == 3*d-7
    assert d-1+2*(d-3)+1 == 3*d-6
    print("PASS d=%d: %d shortest-product/rank endpoint tests; plane entry costs %d" %
          (d, tests, 3*d-6))


def sandwich_tests():
    d, m, p, q1, q2 = 7, 5, 4, 5, 6
    ident = s.eye(d)
    c = s.diag(1,1,0,0,0,1,0)
    v = ident-c
    x = s.diag(1,2,3,4,0,0,0)
    x += matrix_unit(d,p,q1)+matrix_unit(d,q1,p)
    x += s.I*(matrix_unit(d,q1,q2)-matrix_unit(d,q2,q1))
    left, right = c*x*c, v*x*v
    assert c*c == c and v*v == v and c*v == s.zeros(d)
    assert left*left == c*x*c*x*c
    assert right*right == v*x*v*x*v
    assert left[q1,:] == s.zeros(1,d) and left[q2,:] == s.zeros(1,d)
    assert right[q1,:] == s.zeros(1,d) and right[q2,:] == s.zeros(1,d)
    assert left == left.conjugate() and right == right.conjugate()
    chain = s.zeros(d)
    for j in range(m-1):
        chain[j,j+1] = chain[j+1,j] = 1
    pvec = unit(d,p)
    assert all(left*chain**j*pvec == s.zeros(d,1) for j in range(3))
    assert left*chain**3*pvec != s.zeros(d,1)
    assert left.rank() == 2 and 2*3+5+3 == 3*d-7
    print("PASS CXC and UXU squares use five letters; d=7 bound saturated")

    # Exercise the X^2[C,H] identity with both possible values of Cp.
    h = matrix_unit(d,p,q2)+matrix_unit(d,q2,p)
    values = []
    for include_p in (0,1):
        cc = c+include_p*matrix_unit(d,p,p)
        comm = cc*h-h*cc
        assert comm.T == -comm and comm*unit(d,q1) == s.zeros(d,1)
        values.append(imtrace(x*x*comm))
    assert values[0] == 0 and values[1] != 0
    print("PASS X^2[C,H] test: Cp=0 versus Cp=p gives Im", values)


if __name__ == "__main__":
    simple_combination_counterexample()
    for dimension in (7,9,11):
        terminal_tests(dimension)
    sandwich_tests()
    print("PASS exact terminal-plane audit (finite tests, not a universal proof)")
