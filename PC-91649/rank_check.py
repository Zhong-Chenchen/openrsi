"""Exact tests of rank-two core isolation with deliberately coincident scalar blocks."""
from itertools import combinations
import sympy as sp


def audit(c, r):
    d = c+r
    a = sp.diag(*([i+1 for i in range(c)]+[1+j % c for j in range(r)]))
    b = sp.diag(sp.ones(c, c), *[j % 2 for j in range(r)])
    comm = a*b-b*a
    assert comm.rank()==2
    assert not any(comm[c:, :]) and not any(comm[:, c:])
    units = 0
    for i in range(c):
        row_op = comm
        for j in range(c):
            if i!=j:
                row_op = (a-(j+1)*sp.eye(d))*row_op/(i-j)
        assert row_op[i,:] == comm[i,:]
        assert all(not any(row_op[k,:]) for k in range(d) if k!=i)
        rows = [row_op[i,:]]
        for step in range(c-1):
            candidates = rows + [row*letter for row in rows for letter in (a,b)]
            _, keep = sp.Matrix.vstack(*candidates).T.rref()
            new = [candidates[k] for k in keep]
            assert len(new)>len(rows)
            rows = new
            if len(rows)==c:
                break
        assert len(rows)==c
        matrix = sp.Matrix.vstack(*rows)
        assert matrix[:,:c].inv()*matrix == sp.eye(d)[:c,:]
        assert c+1+step+1<=2*c
        assert (comm**2)[i,i]<0
        units += c
    return units


def persistent_collision():
    # The 3x3 star has a zero eigenvalue for every combination, as does the
    # exterior scalar. Thus no perturbation within this pair removes the collision.
    a = sp.zeros(4)
    b = sp.zeros(4)
    a[0,1]=a[1,0]=b[0,2]=b[2,0]=1
    z,t=sp.symbols("z t")
    assert sp.expand((a+t*b).charpoly(z).as_expr()-z**2*(z**2-1-t**2))==0
    j=a*b-b*a
    assert j.rank()==2 and (j*j)[2,2]==-1
    # Direct word span: the missing projector and every other core unit
    # can be expressed at length <= 2c-1 in this particular example.
    words = [sp.eye(4)]
    for _ in range(5):
        words = words + [w*x for w in words for x in (a,b)]
        basis = sp.Matrix.hstack(*[m.reshape(16,1) for m in words])
        _, pivots=basis.rref()
        words = [words[k] for k in pivots]
    for i in range(3):
        for k in range(3):
            unit=sp.zeros(4)
            unit[i,k]=1
            assert basis.row_join(unit.reshape(16,1)).rank()==len(words)
    print("PASS 3+1 persistent scalar collision, J squared and all nine matrix units")


def chains():
    # All generators are degenerate projectors. Neighbouring projectors
    # have rank-two commutators, while the rest commute. A generic weighted
    # sum is simple (irreducible Jacobi matrix).
    for d in range(3,11):
        vec = [sp.eye(d)[:,k]+sp.eye(d)[:,k+1] for k in range(d-1)]
        vec.append(sp.eye(d)[:,d-1])
        generators = [x*x.T for x in vec]
        assert all((x*y-y*x).rank() in (0,2) for x,y in combinations(generators,2))
        comb = sum(generators,sp.zeros(d))
        assert comb.charpoly().as_poly().sqf_part().degree()==d
    print("PASS degenerate projector chains d=3,...,10")


if __name__=="__main__":
    total=0
    for c in range(2,10):
        for r in (0,1,2,5):
            total+=audit(c,r)
    print("PASS 32 exact core configurations,",total,"matrix-unit reconstructions")
    persistent_collision()
    chains()
