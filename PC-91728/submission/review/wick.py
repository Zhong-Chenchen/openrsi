from collections import defaultdict, Counter
from itertools import product
from math import comb, factorial
from fractions import Fraction
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import four, intervals

# Build the Vandermonde squared in the original four independent variables.
delta = {(0, 0, 0, 0): 1}
for i in range(4):
    for j in range(i+1, 4):
        nxt = defaultdict(int)
        for powers, c in delta.items():
            for a, b, coeff in ((2,0,1),(1,1,-2),(0,2,1)):
                p = list(powers); p[i] += a; p[j] += b
                nxt[tuple(p)] += c*coeff
        delta = {p:c for p,c in nxt.items() if c}

def moment_polynomial(m):
    out = [0]*7
    for powers, coeff in delta.items():
        cur = [coeff]
        for n, mi in zip(powers,m):
            terms = [0]*(n+1)
            for r in range(n%2,n+1,2):
                gaussian = 1 if n == r else factorial(n-r)//(2**((n-r)//2)*factorial((n-r)//2))
                terms[r] = comb(n,r)*gaussian*mi**r
            nxt = [0]*(len(cur)+len(terms)-1)
            for i,a in enumerate(cur):
                for j,b in enumerate(terms): nxt[i+j] += a*b
            cur = nxt
        for j in range(0,len(cur),2): out[j//2] += (-1)**(j//2)*cur[j]
    return out

assert moment_polynomial((0,0,0,0)) == [288,0,0,0,0,0,0]
for m in ((1,-1,0,0),(2,-1,-1,0),(3,2,-4,-1),(7,-7,0,0),(3,3,-3,-3)):
    assert moment_polynomial(m)==four.polynomial(m),m
print('Original-coordinate Wick expansion matches five shell polynomials, including normalization 288')
for s in range(1,9):
    actual = Counter()
    for a,b,c in product(range(-s,s+1),repeat=3):
        m=(a,b,c,-a-b-c)
        if sum(max(0,z) for z in m)==s:
            actual[sum(z*z for z in m)//2] += 1
    claimed=Counter()
    for m,size in four.orbits(s): claimed[sum(z*z for z in m)//2]+=size
    assert actual==claimed,(s,actual,claimed)
print('Brute-force shell orbit counts match for s=1..8 at every q')

# Explicit exact rational interval coverage, without the production coverage assertions.
cells=list(intervals.cells())
assert cells[0][0]*cells[0][1]==Fraction(1,48)
assert all((a+1)*h == b*g for (a,h,_),(b,g,_) in zip(cells,cells[1:]))
assert (cells[-1][0]+1)*cells[-1][1] >= 40
for k in range(1,71):
    for a,h,last in cells:
        left=a*h
        if k>last:
            assert (left<Fraction(1,6) and (k+3)**2*left>=36) or (left>=Fraction(1,6) and (k//2+1)**2*left>=216)
for a,h,_ in cells:
    if a*h < Fraction(1,6): assert (70+3)**2*a*h >= 36
    else: assert (70//2+1)**2*a*h >= 216
print('All 88 cells adjacent and analytic/finite regions cover ranks 1..70; monotonicity covers all ranks >=70')

# Independent Bernstein conversion at representative cells, using direct fractions.
for offset,h,last in [(8,Fraction(1,384),4),(8,Fraction(1,48),4),(10,Fraction(1,6),4)]:
    for k,p,scale in intervals.lower_polynomials(offset,h,last):
        for i in (0,1,17,39,60,78):
            direct=sum(Fraction(p[j]*comb(i,j),comb(78,j)) for j in range(i+1))
            implementation=sum(c*t for c,t in zip(p,intervals.BERNSTEIN[i]))
            assert direct*factorial(78)==implementation
print('Fraction-based Bernstein conversion matches integer implementation on representative cells')

# Rebuild corner expansions directly from original-coordinate Wick contractions.
def multiply(A,B):
    out=defaultdict(int)
    for p,c in A.items():
        for q,d in B.items(): out[tuple(a+b for a,b in zip(p,q))] += c*d
    return {p:c for p,c in out.items() if c}
def corner(forms):
    out=defaultdict(int)
    for powers,coefficient in delta.items():
        terms={(0,0,0,0):coefficient}
        for n,form in zip(powers,forms):
            factors={}
            for r in range(n%2,n+1,2):
                norm=factorial(n-r)//(2**((n-r)//2)*factorial((n-r)//2))
                cur={(0,0,0):1}
                for _ in range(r): cur=multiply(cur,form)
                for e,c in cur.items(): factors[e+(r,)]=comb(n,r)*norm*c
            terms=multiply(terms,factors)
        for (p,a,b,r),c in terms.items():
            assert r%2==0
            out[p,a,b] += (-1)**(r//2)*c
    return {p:c for p,c in out.items() if c}
P={(1,0,0):1}; A={(0,1,0):1}; B={(0,0,1):1}
same=corner([P,{(1,0,0):-1,(0,1,0):-1,(0,0,1):-1},A,B])
opp=corner([{(1,0,0):1,(0,0,1):1},{(1,0,0):-1,(0,1,0):-1},A,{(0,0,1):-1}])
assert same.pop((10,0,0))==opp.pop((10,0,0))==-8
errors=Counter()
for j,a,b in same.keys()|opp.keys():
    exponent=10-j+a+b
    assert exponent>=2 and exponent%2==0
    errors[exponent]+=(2 if a else 1)*factorial(a)*(2 if b else 1)*factorial(b)*max(0,same.get((j,a,b),0),opp.get((j,a,b),0))
margin=8-sum(Fraction(v,6**e) for e,v in errors.items())
assert margin == Fraction(90657717935,297538935552) and margin > Fraction(24,100)
print('Independent Wick corner expansions reproduce all two-free moment errors and margin',margin)
