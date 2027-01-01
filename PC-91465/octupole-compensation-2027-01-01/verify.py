from fractions import Fraction as F
def a(N,K,L):
    term=s=F(1)
    for j in range(min(K,L)):
        term *= F((-K+j)*(K+1+j)*(-L+j)*(L+1+j),(1+j)**2*(-N+j)*(N+2+j))
        s += term
    return s
count=0; maxval=F(0); where=None
for N in range(8,46):
    D=N*(N+2)
    for t in range(7,N):
        E=t*(t+2); B=D*(D-3)*(D-8)
        p=[F(0),F(3*E*(D-E)*(2*D-3*E-7),B),F(5*E*(E-3)*(D-E),B),F(E*(E-3)*(E-8),B)]
        p[0]=1-sum(p[1:])
        for L in range(t+1):
            assert sum(p[k]*a(t,k,L) for k in range(4))==a(N,3,L)
            count+=1
        lam=-p[1]*F(D,E)
        if lam>maxval:
            maxval=lam;where=(N,t)
assert (count,maxval,where)==(15067,F(51,154),(8,7))
print(count,maxval,where)
