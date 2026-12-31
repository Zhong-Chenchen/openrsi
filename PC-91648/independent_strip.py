"""Audit the strip map without importing strip_check.py or using SymPy.

Use fraction-free integer determinants and exhaustively enumerate every
three-valued 3-by-3 vertex environment, including exterior competitors.
"""
from collections import Counter
from itertools import combinations, product


def subtract(a, b):
    return [x-y for x, y in zip(a, b)]


def plus(a, b):
    return [x+y for x, y in zip(a, b)]


def determinant(a):
    """Bareiss elimination, exact integer arithmetic and row pivoting."""
    a = [row[:] for row in a]
    sign = denominator = 1
    for k in range(len(a)-1):
        if not a[k][k]:
            pivot = next((j for j in range(k+1,len(a)) if a[j][k]), None)
            if pivot is None:
                return 0
            a[k], a[pivot] = a[pivot], a[k]
            sign = -sign
        for i in range(k+1,len(a)):
            for j in range(k+1,len(a)):
                numerator = a[i][j]*a[k][k] - a[i][k]*a[k][j]
                assert numerator % denominator == 0
                a[i][j] = numerator//denominator
        denominator = a[k][k]
        for i in range(k+1,len(a)):
            a[i][k] = 0
    return sign*a[-1][-1]


def check_jacobians():
    count = 0
    for s in range(1, 10):
        size = 2*s
        z = [0]*size
        a, b = [z], [z]
        for i in range(s):
            e = [int(j == i) for j in range(size)]
            f = [int(j == s+i) for j in range(size)]
            a.append(plus(a[-1],e))
            b.append(plus(b[-1],f))
        for bits in product((0,1), repeat=s-1):
            maxima = [z]
            for i, record in enumerate((*bits,1),1):
                maxima.append(subtract(a[i],b[i]) if record else maxima[-1])
            c = subtract(maxima[s],maxima[s-1])
            u = [z]+[subtract(a[i],maxima[i]) for i in range(1,s+1)]
            v = [z]+[plus(plus(b[i],c),maxima[i-1]) for i in range(1,s+1)]
            rows = [subtract(u[i],u[i-1]) for i in range(1,s+1)]
            rows += [subtract(v[i],v[i-1]) for i in range(1,s+1)]
            assert abs(determinant(rows)) == 1, (s,bits)
            count += 1
    assert count == 511
    print(f"independent Bareiss determinants: {count} out of {count} have absolute value 1")


def all_paths(m,n):
    for north in combinations(range(m+n),n):
        north = set(north)
        p = [(0,0)]
        x = y = 0
        for i in range(m+n):
            if i in north:
                y += 1
            else:
                x += 1
            p.append((x,y))
        yield p


def weight(g,p):
    return sum(g[3*x+y] for x,y in p)


def image(g,s):
    a = [0]
    b = [0]
    mx = [0]
    for i in range(1,s+1):
        a.append(a[-1]+g[3+i])
        b.append(b[-1]+g[6+i-1])
        mx.append(max(mx[-1],a[-1]-b[-1]))
    c = mx[-1]-mx[-2]
    assert c > 0 and a[-1]-b[-1] == mx[-1]
    u = [0]+[a[i]-mx[i] for i in range(1,s+1)]
    v = [0]+[b[i]+c+mx[i-1] for i in range(1,s+1)]
    out = list(g)
    for i in range(1,s+1):
        out[3+i] = u[i]-u[i-1]
        out[6+i-1] = v[i]-v[i-1]
    assert min(out)>0 and sum(out)==sum(g)
    return tuple(out),c


def check_environments():
    paths = list(all_paths(2,2))
    corner = next(p for p in paths if p[2] == (2,0))
    targets = {s: next(p for p in paths if p[1] == (1,0)
                      and p[1+s] == (1,s) and p[2+s] == (2,s))
               for s in (1,2)}
    images = {1:set(), 2:set()}
    cases = Counter()
    comparisons = Counter()
    for g in product(range(1,4),repeat=9):
        scores = [weight(g,p) for p in paths]
        for s,target in targets.items():
            original = weight(g,target)
            if any(score >= original for p,score in zip(paths,scores) if p != target):
                continue
            out,c = image(g,s)
            assert out not in images[s]
            images[s].add(out)
            assert weight(out,corner) == original
            changed = {3+i for i in range(1,s+1)} | {6+i-1 for i in range(1,s+1)}
            assert all(out[i] == g[i] for i in range(9) if i not in changed)
            for p in paths:
                if p == corner:
                    continue
                loss = original-weight(out,p)
                assert loss > 0
                entry = next(y for x,y in p if x == 1)
                crossing = next(y for x,y in p if x == 2)
                if 1 <= entry <= s:
                    assert loss >= c
                comparisons[(s,entry,crossing)] += 1
            cases[s] += 1
    assert all(cases[s] for s in targets)
    print(f"exhaustive 3x3 environments: 19683; unique target cases {dict(sorted(cases.items()))}")
    print("external entry and crossing comparisons (s,entry,crossing):", dict(sorted(comparisons.items())))
    print("all images distinct, all exterior weights fixed, all transformed corners uniquely optimal: PASS")


if __name__ == "__main__":
    check_jacobians()
    check_environments()
