"""Exhaustive small-grid check of the joint-spectral interpolation budgets."""
from collections import defaultdict, Counter
from itertools import combinations, product
from math import gcd


def direction(a,b):
    x,y = b[0]-a[0], b[1]-a[1]
    g = gcd(x,y)
    if x<0 or (x==0 and y<0):
        g = -g
    return x//g, y//g


def det(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


def lines(p,others):
    groups = defaultdict(list)
    for x in others:
        groups[direction(p,x)].append(x)
    ordered = sorted(groups.values(), key=len, reverse=True)
    points = sum(ordered,[])
    r = len(points)
    split = max((r+1)//2,len(ordered[0]))
    pairs = list(zip(points[:r-split],points[split:]))
    for q in points[r-split:split]:
        # A line at right angles to p-q through q.
        pairs.append((q,(q[0]+p[1]-q[1],q[1]-p[0]+q[0])))
    assert len(pairs) == split
    assert all(det(a,b,p)!=0 for a,b in pairs)
    assert all(any(det(a,b,x)==0 for a,b in pairs) for x in others)
    return split


def main():
    totals = Counter()
    budgets = 0
    grid = list(product(range(4),range(3)))
    for d in range(3,13):
        for pts in combinations(grid,d):
            candidates = {frozenset(p for p in pts if det(a,b,p)==0)
                          for a,b in combinations(pts,2)}
            long_line = max(candidates,key=len)
            heavy = len(long_line) > (d+1)//2
            totals["long" if heavy else "ordinary"] += 1
            for i in pts:
                if heavy and i in long_line:
                    continue
                rest = [p for p in pts if p!=i]
                q = d-len(long_line) if heavy else lines(i,rest)
                for j in rest:
                    cost = q+lines(j,[p for p in rest if p!=j])
                    assert cost <= d-1
                    budgets += 1
    print("spectral sets",dict(totals),"ordered edge budgets",budgets,"PASS")


if __name__=="__main__":
    main()
