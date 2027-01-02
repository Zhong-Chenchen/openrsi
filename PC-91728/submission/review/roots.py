from decimal import Decimal, getcontext
from math import sqrt, pi, log, lgamma, exp

getcontext().prec = 100

def bessel(n, x):
    term = (x / 2) ** n
    for j in range(1, n + 1):
        term /= j
    total = term
    for j in range(1, 500):
        term *= -x*x / (4*j*(j+n))
        total += term
        if abs(term) < Decimal('1e-85'):
            break
    return total

roots = []
left = Decimal('0.1')
fleft = bessel(1, left)
while len(roots) < 12:
    right = left + Decimal('0.1')
    fright = bessel(1, right)
    if fleft * fright < 0:
        lo, hi = left, right
        flo = fleft
        for _ in range(140):
            mid = (lo + hi) / 2
            fm = bessel(1, mid)
            if fm * flo > 0:
                lo, flo = mid, fm
            else:
                hi = mid
        roots.append((lo + hi) / 2)
    left, fleft = right, fright
print('First 12 J1 roots, minimum J1(2z):', min(bessel(1, 2*z) for z in roots))
print('First 12 J1 roots, minimum V(z):', min(z*z*bessel(0,z)**2/2 for z in roots))

M, k, c = 3, 100000, 10
x = c / k
tau = sqrt(x)
L = int(2*(k+1)/M - .5)
D = (L+1)*tau - 2*sqrt(M-1)
A = 1+(4*sqrt(M-1)+sqrt(2*pi))/tau
logB = lgamma(k+M-1)-lgamma(k+1)-lgamma(M-1)
log_main = log(4*pi**2.5)-(M-2)*log(8)-1.5*log(x)-pi*pi/x
log_error = log(2*M)+logB+(M-1)*log(A)-D*D/2-log(1-exp(-tau*D-x/2))
print('Criterion example M=3, k=100000, x=10/k, L=', L, 'D=', D)
print('log(positive term/error term)=', log_main-log_error)
assert D > 0 and log_main > log_error
