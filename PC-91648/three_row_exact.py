"""Exact rational checks of the three-row integral and the uniform tail bounds."""
from fractions import Fraction as F
from math import comb, factorial
from pathlib import Path

from independent_check import path_probability, boundary


def moments(n):
    g = factorial(n-1)
    m = F(factorial(2*n-1), 2**(2*n) * g*g)
    d = F(factorial(3*n-1), 3**(3*n) * g**3)
    # Integrals of y f_n(y)^2 times exp(-y) y^j/j! .
    term = F(factorial(2*n-1), 3**(2*n) * g*g)
    a, b = m, F(0)
    for j in range(n):
        a -= term
        b += term / 2**(n-j)
        term *= F(2*n+j,3*(j+1))
    return m, d, a, b


def formula(n):
    m, d, a, b = moments(n)
    assert 0 <= a <= m and 0 <= b <= m
    return ((9*n+F(9,2))*d - 3*n*a + (18*n+12)*b)/(n*(n+1)*(n+2))


def anchors(start=32):
    g = factorial(start-1)
    m = F(factorial(2*start-1), 2**(2*start) * g*g)
    d = F(factorial(3*start-1), 3**(3*start) * g**3)
    total = F(2,9*start)
    assert 0 < total < 1
    assert start==32 and m/start < F(1,20)
    assert d/start > F(9,100)
    assert d/start/(1-total) < F(93,1000)
    density_upper = F(31**31,factorial(31))/sum(F(31**j,factorial(j)) for j in range(49))
    assert density_upper < F(1,8)
    assert F(9*start*start,(start+1)*(start+2)) > F(82,10)
    assert F(82,10)*F(9,100)-F(3,20) > F(58,100)
    assert F(9)*F(93,1000)+F(19,160) < 1
    print("anchors",start,"M/n",float(m/start),"D/n",float(d/start),
          "tail upper D/n",float(d/start/(1-total)),"PASS")


def finite_proof():
    p = [F(1)] + [formula(n) for n in range(1,65)]
    q = [F(comb(2*t,t),4**t) for t in range(33)]
    ratios = [(q[t]*p[n-t]/p[n],n,t) for n in range(2,65) for t in range(1,n//2+1)]
    assert len(ratios)==1024
    assert max(ratios)==(F(18,23),2,1)
    print("PASS exact finite comparisons",len(ratios),"largest ratio",max(ratios))
    anchors()
    print("PASS rational anchors and inequalities for n>=32")


def cross_check():
    rows=Path("results/thin-full.txt").read_text().splitlines()[1:]
    assert len(rows) == 4096
    scale=2**58
    for n in list(range(1,65))+[100,128,256,512,1024,2048,4096]:
        p=formula(n)
        lo,hi=map(int,rows[n-1].split()[1:3])
        assert lo<=p*scale<=hi, (n,float(p),lo/scale,hi/scale)
        if n<=20:
            assert p == path_probability(2,n,"EE"+"N"*n)
            boundary.cache_clear()
        print("n",n,"nP",float(n*p),"PASS",flush=True)
    print("PASS integral identity against three clocks and exact forward growth")


if __name__=="__main__":
    finite_proof()
    cross_check()
