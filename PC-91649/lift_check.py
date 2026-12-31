"""Numerical illustration of the analytic even-dimensional lift (mpmath, 160 digits)."""
from mpmath import mp

mp.dps = 160


def data(k):
    if k == 3:
        return mp.matrix([[1,0], [1,1], [1,-mp.j]]), [2,1,0], mp.mpf(-2)
    vdm = mp.matrix([[j**p for j in range(1,k+1)] for p in range(k)])
    rhs = mp.zeros(k,3)
    for i in range(3):
        rhs[k-3+i,i] = 1
    xyz = vdm**-1 * rhs
    radii = [mp.norm(xyz[j,:]) for j in range(k)]
    total = sum(radii)
    u = mp.zeros(k,2)
    for j in range(k):
        x,y,z = xyz[j,:]
        u[j,0] = mp.sqrt((radii[j]+z)/total)
        u[j,1] = (x-mp.j*y)/(total*u[j,0])
    assert mp.norm(u.H*u-mp.eye(2)) < mp.mpf("1e-130")
    return u, [k-3,k-2,k-1], 2/total**3


def factor(f,r):
    vals, basis = mp.eighe(f)
    nullity = len(vals)-r
    assert all(abs(v)<mp.mpf("1e-120") for v in vals[:nullity])
    assert vals[nullity]>mp.mpf("1e-80")
    fac = mp.diag([mp.sqrt(v) for v in vals[nullity:]])*basis[:,nullity:].H
    assert mp.norm(fac.H*fac-f)<mp.mpf("1e-120")
    return fac


def trace(m):
    return mp.fsum(m[j,j] for j in range(m.rows))


def check(k):
    u, powers, original = data(k)
    a = mp.diag([mp.mpf(j)/(2*(k-1)) for j in range(k)])
    t = 1 / mp.eighe(u.H*(mp.eye(k)-a)**-1*u,eigvals_only=True)[1]
    b = t*u*u.H
    effects = [a,b,mp.eye(k)-a-b]
    d = 2*k
    v = mp.zeros(d,k)
    for start,rank,f in zip([0,k-1,k+1],[k-1,2,k-1],effects):
        v[start:start+rank,:]=factor(f,rank)
    p = mp.diag([int(i<k-1) for i in range(d)])
    r = mp.diag([int(i in (k-1,k)) for i in range(d)])
    q = v*v.H
    assert mp.norm(q*q-q)<mp.mpf("1e-120")
    assert mp.norm(v.H*p*v-a)+mp.norm(v.H*r*v-b)<mp.mpf("1e-120")
    spectrum = mp.eighe(p+2*r+mp.mpf("0.37")*q,eigvals_only=True)
    gap = min(spectrum[i+1]-spectrum[i] for i in range(d-1))
    assert gap>mp.mpf("1e-80") and spectrum[0]>0
    small, large = mp.eye(k),mp.eye(d)
    for power in powers:
        small = small * (a**power)*b
        large = large * ((q*p)**power)*q*r
    predicted = original*t**3/(2*(k-1))**sum(powers)
    error = abs(mp.im(trace(large))/predicted-1)
    assert abs(mp.im(trace(small))/predicted-1)<mp.mpf("1e-90")
    assert error<mp.mpf("1e-90")
    assert 2*(sum(powers)+3)==3*d-6
    print("d",d,"L",3*d-6,"Im trace",mp.nstr(predicted,12),"gap",mp.nstr(gap,7),
          "relative error",mp.nstr(error,5))
    if k<=5:
        # All shorter nonzero reduced cyclic traces. Non-alternating words
        # reduce by the projection identities or have zero trace.
        count=0
        letters=[q*p,q*r]
        def visit(m,rem):
            nonlocal count
            if not rem:
                return
            for letter in letters:
                child=m*letter
                assert abs(mp.im(trace(child)))<mp.mpf("1e-120")
                count+=1
                visit(child,rem-1)
        visit(mp.eye(d),3*k-4)
        print("  exhaustive reduced binary check",count)


if __name__=="__main__":
    for k in range(3,13):
        check(k)
    print("PASS analytic witness illustration")
