#!/usr/bin/env python3
"""Independent exact-rational audit of the three-row corner theorem."""
from fractions import Fraction as Q
from math import comb, factorial
from random import Random


def corner_probabilities(limit):
    # Competing independent clocks, using exact fractions and retaining only
    # the preceding top-clock layer.  At c=b the top clock causes failure.
    previous = [[Q(1)]]
    probabilities = [Q(1)]
    for c in range(1, limit + 1):
        current = []
        for b in range(c + 1):
            row = []
            for a in range(b + 1):
                total = Q(0)
                if a:
                    total += row[a - 1]
                if b > a:
                    total += current[b - 1][a]
                if c > b:
                    total += previous[b][a]
                row.append(total / (1 + (a > 0) + (b > a)))
            current.append(row)
        # Average the initial bottom-count geometric distribution.
        value = current[c][0]
        for a in range(1, c + 1):
            value = (value + current[c][a]) / 2
        probabilities.append(value)
        previous = current
    return probabilities


def integral_formula(n):
    fac = factorial(n - 1)
    m = Q(factorial(2*n - 1), 2**(2*n) * fac**2)
    d = Q(factorial(3*n - 1), 3**(3*n) * fac**3)
    terms = [Q(factorial(2*n+j-1), 3**(2*n+j)*fac**2*factorial(j))
             for j in range(n)]
    a = m - sum(terms)
    b = sum(t / 2**(n-j) for j, t in enumerate(terms))
    assert 0 <= a <= m and 0 <= b <= m
    return ((9*n+Q(9,2))*d - 3*n*a + (18*n+12)*b)/(n*(n+1)*(n+2))


def polyadd(*polys):
    size = max(map(len, polys))
    return [sum(p[i] if i < len(p) else 0 for p in polys) for i in range(size)]


def polyscale(poly, scale):
    return [x * scale for x in poly]


def derivative(poly):
    return [i*poly[i] for i in range(1, len(poly))] or [0]


def d_operator(poly, n, j):
    assert poly[0] == 0
    return polyadd(derivative(poly), polyscale(poly[1:], 2*(n-1)),
                   polyscale(poly, -j))


def check_polynomials(n):
    k = (n+1)*(n+2)
    p = [0, -(2*n+3), Q(4*n+1,n+1), Q(-2,n+2)]
    u = [0, 0, -1+Q(3,2*(n+1))-Q(3,2*(n+2)), Q(1,n+2)]
    v = [0, 0, 2-Q(3,n+1)+Q(6,n+2), Q(-2,n+2)]
    def equal(x, y):
        z = polyadd(x, polyscale(y, -1))
        assert all(coefficient == 0 for coefficient in z), (n, z)
    equal(polyadd(derivative(p), polyscale(p[1:], n-1)),
          [-2*n*n-3*n, 4*n+1, -2])
    equal(polyadd([0,3], p), polyadd(d_operator(u,n,2), [0,Q(-3*n,k)]))
    equal(polyadd([0,3+2*n,-2], polyscale(p,-1)),
          polyadd(d_operator(v,n,1), [0,Q(18*n+12,k)]))
    # Integral of (v-u)f^3 divided by D, using int y^3 f^3 = nD.
    assert v[2]-u[2]+n*(v[3]-u[3]) == Q(18*n+9,2*k)


def strip_map(weights):
    s = len(weights)//2
    a = [Q(0)]
    b = [Q(0)]
    maxima = [Q(0)]
    for i in range(s):
        a.append(a[-1]+weights[i])
        b.append(b[-1]+weights[s+i])
        maxima.append(max(maxima[-1], a[-1]-b[-1]))
    c = a[-1]-b[-1]-maxima[-2]
    assert c > 0
    u = [Q(0)] + [a[i]-maxima[i] for i in range(1,s+1)]
    v = [Q(0)] + [b[i]+c+maxima[i-1] for i in range(1,s+1)]
    result = [u[i]-u[i-1] for i in range(1,s+1)]
    result += [v[i]-v[i-1] for i in range(1,s+1)]
    minima = [min(v[j]-u[j] for j in range(i,s+1)) for i in range(1,s+1)]
    restored_a = [Q(0)]
    restored_b = [Q(0)]
    for i in range(1,s+1):
        maximum = (minima[i]-minima[0]) if i<s else (v[s]-u[s])
        restored_a.append(u[i]+maximum)
        restored_b.append(v[i]-minima[i-1])
    restored = [restored_a[i]-restored_a[i-1] for i in range(1,s+1)]
    restored += [restored_b[i]-restored_b[i-1] for i in range(1,s+1)]
    assert restored == weights
    assert all(x>0 for x in result) and sum(result)==sum(weights)
    return result


def determinant(matrix):
    matrix = [row[:] for row in matrix]
    value = Q(1)
    for col in range(len(matrix)):
        pivot = next((row for row in range(col,len(matrix)) if matrix[row][col]), None)
        if pivot is None:
            return Q(0)
        if pivot != col:
            matrix[col],matrix[pivot] = matrix[pivot],matrix[col]
            value = -value
        entry = matrix[col][col]
        value *= entry
        for row in range(col+1,len(matrix)):
            factor = matrix[row][col]/entry
            for j in range(col+1,len(matrix)):
                matrix[row][j] -= factor*matrix[col][j]
    return value


def check_strip_map():
    rng = Random(91648)
    epsilon = Q(1,1000000)
    for s in range(1,7):
        checked = 0
        while checked < 100:
            weights = [Q(rng.randrange(1,10000)) for _ in range(2*s)]
            diffs = [sum(weights[:i])-sum(weights[s:s+i]) for i in range(1,s+1)]
            records = [0]+diffs
            if diffs[-1] <= max(records[:-1]) or len(set(records)) != len(records):
                continue
            base = strip_map(weights)
            columns = []
            for j in range(2*s):
                changed = weights[:]
                changed[j] += epsilon
                image = strip_map(changed)
                columns.append([(image[i]-base[i])/epsilon for i in range(2*s)])
            matrix = [[columns[j][i] for j in range(2*s)] for i in range(2*s)]
            assert abs(determinant(matrix)) == 1
            checked += 1
    print('strip inverse and Jacobian, 600 deterministic generic inputs PASS')


def main():
    limit = 64
    corners = corner_probabilities(limit)
    rows = open('results/thin-full.txt', encoding='utf8').read().splitlines()[1:limit+1]
    assert len(rows) == limit
    for n in range(1,limit+1):
        check_polynomials(n)
        direct = corners[n]
        assert direct == integral_formula(n), n
        length, lower, upper, _, _, verdict = rows[n-1].split()
        assert int(length) == n and verdict == 'PASS'
        assert int(lower) <= direct * 2**58 <= int(upper)
        print(f'n={n:2d} P={float(direct):.15g} nP={float(n*direct):.15g} PASS')
    ratios = [(Q(comb(2*t,t),4**t)*corners[n-t]/corners[n],n,t)
              for n in range(1,limit+1) for t in range(1,n//2+1)]
    assert len(ratios) == 1024
    assert max(ratios) == (Q(18,23), 2, 1)
    print('comparisons',len(ratios),'maximum',max(ratios),'PASS')
    n=32
    f=factorial(n-1)
    m=Q(factorial(2*n-1),2**(2*n)*f*f)
    d=Q(factorial(3*n-1),3**(3*n)*f**3)
    esum=sum(Q(31**i,factorial(i)) for i in range(49))
    assert m/n<Q(1,20)
    assert Q(9,100)<d/n<Q(93,1000)*(1-Q(2,9*n))
    assert Q(31**31,factorial(31))/esum<Q(1,8)
    print('n=32 rational anchors M/n',float(m/n),'D/n',float(d/n),'density bound PASS')
    check_strip_map()
    print('PASS independent rational clock recurrence, closed formula, bounds and 1024 comparisons')


if __name__ == '__main__':
    main()
