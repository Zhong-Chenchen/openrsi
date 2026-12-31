"""Integer, inverse, Jacobian and exhaustive competing-path checks for strip.md."""
from itertools import combinations, product
from random import Random


def cumulative(values):
    prefix = [0]
    for value in values:
        prefix.append(prefix[-1] + value)
    return prefix


def increments(prefix):
    return [b-a for a,b in zip(prefix,prefix[1:])]


def fold(left, right):
    a = cumulative(left)
    b = cumulative(right)
    maxima = [0]
    for x, y in zip(a[1:],b[1:]):
        maxima.append(max(maxima[-1],x-y))
    gap = maxima[-1]-maxima[-2]
    assert gap > 0
    u = [x-m for x,m in zip(a,maxima)]
    v = [0] + [y+gap+m for y,m in zip(b[1:],maxima[:-1])]
    return increments(u), increments(v), gap


def inverse(left, right):
    u, v = cumulative(left), cumulative(right)
    gaps = [y-x for x,y in zip(u,v)]
    suffix = [min(gaps[i:]) for i in range(1,len(gaps))]
    running = [x-suffix[0] for x in suffix] + [gaps[-1]]
    a = [x+m for x,m in zip(u,running)]
    b = [0] + [y-l for y,l in zip(v[1:],suffix)]
    return increments(a), increments(b)


def check_strip(left, right):
    u,v,c = fold(left,right)
    assert min(u+v) > 0
    assert sum(u) == sum(right) and sum(v) == sum(left)
    assert inverse(u,v) == (left,right)
    assert min(y-x for x,y in zip(cumulative(u)[1:], cumulative(v)[1:])) == c
    # Compare all fixed entry rows and allowed crossing rows, without
    # using the closed formula for the new advantage in the proof.
    for t in range(1,len(left)+1):
        old = sum(left[t-1:])
        for k in range(t,len(left)+1):
            new = sum(u[t-1:k]) + sum(v[k:])
            assert new + c <= old
    return u,v,c


def test_all_arrays():
    for s in range(1,6):
        images = set()
        cases = 0
        for z in product(range(1,4), repeat=2*s):
            left, right = list(z[:s]), list(z[s:])
            diffs = [x-y for x,y in zip(cumulative(left),cumulative(right))]
            if diffs[-1] <= max(diffs[:-1]):
                continue
            x,y,_ = check_strip(left,right)
            images.add(tuple(x+y))
            cases += 1
        assert len(images) == cases
        print("s",s,"integer strips, entries, inverses, distinct images",cases)


def paths(m,n):
    for north in combinations(range(m+n),n):
        x = y = 0
        vertices = [(x,y)]
        for k in range(m+n):
            if k in north:
                y += 1
            else:
                x += 1
            vertices.append((x,y))
        yield vertices


def score(grid, walk):
    return sum(grid[x][y] for x,y in walk)


def test_full_grids():
    rng = Random(91648051)
    cases = 0
    for m,n in [(2,1),(2,5),(3,3),(4,6),(5,4),(7,7)]:
        candidates = list(paths(m,n))
        corner = candidates[-1]
        assert corner[m] == (m,0)
        for s in range(1,n+1):
            target = next(p for p in candidates if
                          p[m-1] == (m-1,0) and p[m-1+s] == (m-1,s)
                          and p[m+s] == (m,s))
            for _ in range(12):
                grid = [[rng.randrange(1,1000000) for _ in range(n+1)] for _ in range(m+1)]
                for x,y in target:
                    grid[x][y] += rng.randrange(1000000,3000000)
                before = score(grid,target)
                assert all(score(grid,p) < before for p in candidates if p != target)
                left, right, c = check_strip(grid[m-1][1:s+1], grid[m][:s])
                grid[m-1][1:s+1] = left
                grid[m][:s] = right
                assert score(grid,corner) == before
                for p in candidates:
                    if p == corner:
                        continue
                    loss = before-score(grid,p)
                    assert loss > 0
                    entry = next(y for x,y in p if x==m-1)
                    if 1 <= entry <= s:
                        assert loss >= c
                cases += 1
            grid = [[1 for _ in range(n+1)] for _ in range(m+1)]
            for x,y in corner:
                grid[x][y] = 10
            grid[m-2][1] = 18
            gap = score(grid,corner)-max(score(grid,p) for p in candidates if p!=corner)
            assert gap == 1
            assert min(9*i for i in range(1,s+1)) > gap
    print("full rectangles with all competing paths checked",cases)
    print("strictness examples verified for each rectangle and height")


def jacobians():
    from sympy import Matrix, eye, zeros
    count = 0
    for s in range(1,10):
        basis = eye(2*s)
        a = [zeros(1,2*s)]
        b = [zeros(1,2*s)]
        for j in range(s):
            a.append(a[-1]+basis.row(j))
            b.append(b[-1]+basis.row(j+s))
        for flags in product((False,True), repeat=s-1):
            maximum = [zeros(1,2*s)]
            for j,record in enumerate((*flags,True),1):
                maximum.append(a[j]-b[j] if record else maximum[-1])
            c = maximum[s]-maximum[s-1]
            u = [a[j]-maximum[j] for j in range(1,s+1)]
            v = [b[j]+c+maximum[j-1] for j in range(1,s+1)]
            det = Matrix.vstack(*u,*v).det(method="domain-ge")
            assert abs(det) == 1
            count += 1
    print("symbolic integer Jacobians with absolute determinant 1",count)


if __name__ == "__main__":
    test_all_arrays()
    test_full_grids()
    jacobians()
    print("PASS strip transformation")
