"""Recursive contour sum with exact integer supersolutions on a finite cover."""
import argparse
from fractions import Fraction as F
from math import lcm

import numpy as np


def lifted_graph(side, turns):
    """Each separator is straight (0) or a clockwise quarter turn (1)."""
    assert turns >= 4 and turns % 4 == 0 and side >= 3
    dim = (side, side, turns, 2)
    x, y, u, a = np.indices(dim).reshape(4, -1)
    dx, dy = np.array([1, 0, -1, 0]), np.array([0, 1, 0, -1])
    moves = []
    for j in range(3):
        x = (x + dx[(u+j) % 4]) % side
        y = (y + dy[(u+j) % 4]) % side
        for b in (0, 1):
            target = np.ravel_multi_index((x, y, (u+j-b) % turns, 0*u+b), dim)
            moves.append((j, b, target))
    return dim, moves


def cost(delta, f, z):
    block = [F(1, 2)+delta/4, delta/2, delta/4+f/2]
    return [block[j] * z**(j-b) for j in range(3) for b in (0, 1)]




SCALE = 10**9


def majorants(dim, moves, delta, f, z, iterations):
    w = cost(delta, f, z)
    denom = lcm(*(t.denominator for t in w))
    coeff = [int(t * denom) for t in w]
    assert all(x > 0 for x in coeff) and 0 < delta < 1 and z > 1 and f > 0
    # The separator-only matrix gives the same drift at every position and angle.
    def gaps(h1):
        a, b = sum(coeff[::2]), sum(coeff[1::2])
        return (1000*(denom-a+coeff[4])-b*h1, (denom-b)*h1-a*1000)

    h1 = max(range(1000, 2001), key=lambda x: min(gaps(x)))
    margin = min(gaps(h1))
    print(f"D={denom} entries={coeff} h=(1000,{h1}) min_gap={margin}", flush=True)
    if margin <= 0:
        return None
    n = int(np.prod(dim))
    h = np.tile(np.array([1000, h1], dtype=np.int64), n // 2)

    def apply(v):
        # Entire calculation is integral. Check each accumulator bound in Python.
        assert v.min() >= 0
        assert (int(v.max())+2*SCALE)*max(sum(coeff), denom) < 2**63
        out = np.zeros(n, dtype=np.int64)
        for c, (j, b, target) in zip(coeff, moves):
            if j == 2 and b == 0:
                out[1::2] += c*v[target[1::2]]
            else:
                out += c*v[target]
        return out

    assert int((denom*h-apply(h)).min()) == margin
    solutions = []
    for g in range(2):
        e = np.zeros(dim, dtype=np.int64)
        e[0,1,2,1-g:] = SCALE
        e = e.ravel()
        v = e.copy()
        for _ in range(iterations):
            v = e + apply(v)//denom
        lack = denom*e + apply(v) - denom*v
        extra = max(0, (int(lack.max())+margin-1)//margin)
        assert int(v.max()) + h1*extra < 2**63
        v = v + extra*h
        image = apply(v)
        assert np.all(denom*v >= denom*e + image)
        print(f"g={g} adjustment={extra} sup={int(v.max())} min_slack={int((denom*v-denom*e-image).min())}")
        solutions.append(v.reshape(dim))
    return solutions


def prefix_bound(dim, values, z, delta, f, depth):
    # Exact physical coordinates in a simple prefix of the compressed excursion.
    # Only the tail is projected to the finite cover.
    w = cost(delta, f, z)
    denom = lcm(*(v.denominator for v in w))
    c = [int(v*denom) for v in w]
    powers = [SCALE*denom**k for k in range(depth+1)]
    side, _, turns, _ = dim
    leaves = [0, 0]
    def visit(g, pos, u, a, remaining, visited, cells):
        if remaining == 0:
            leaves[1] += 1
            return int(values[g][int(pos.real)%side, int(pos.imag)%side, u%turns, a])
        direction = 1j**(u % 4)
        center = 2*pos + (1+1j)*direction
        if center in cells:
            return 0
        total = 0
        cells.add(center)
        added = []
        for j in range(3):
            pos += direction
            direction *= 1j
            if pos in visited:
                break
            added.append(pos)
            visited.add(pos)
            for b in range(2):
                if j == 2 and a == b == 0:
                    continue
                v = u+j-b
                if pos == 1j:
                    if v == 2 and g+b > 0:
                        total += c[2*j+b]*powers[remaining-1]
                        leaves[0] += 1
                else:
                    total += c[2*j+b]*visit(g,pos,v,b,remaining-1,visited,cells)
            if pos == 1j:
                break
        for t in added:
            visited.remove(t)
        cells.remove(center)
        return total

    # Directed parent sides (-1,0)->(0,0), (0,1)->(-1,1).
    start = [visit(g,0j,-g,g,depth,{0j,-1+0j,-1+1j},{-1+1j}) for g in range(2)]
    bound = delta/4+f/2 + (start[0]+F(start[1],1)/z)/(powers[depth]*z*z)
    print(f"prefix={depth} terminal={leaves[0]} frontier={leaves[1]} bound={bound} approx={float(bound):.10f} {'PASS' if bound < f else 'INCONCLUSIVE'}")
    return bound


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("side", type=int)
    parser.add_argument("turns", type=int)
    parser.add_argument("z", type=F)
    parser.add_argument("delta", type=F)
    parser.add_argument("f", nargs="+", type=F)
    parser.add_argument("--iterations", type=int, default=700)
    parser.add_argument("--depth", type=int, default=6)
    args = parser.parse_args()
    assert 0 <= args.depth <= 12 and args.iterations > 0
    dim, moves = lifted_graph(args.side, args.turns)
    passed = True
    for f in args.f:
        print(f"side={args.side} turns={args.turns} z={args.z} delta={args.delta} eps={1-args.delta} f={f} iterations={args.iterations}")
        values = majorants(dim,moves,args.delta,f,args.z,args.iterations)
        if values is None:
            print("INCONCLUSIVE separator norm")
            passed = False
            continue
        depths = sorted(set((0, min(3,args.depth), args.depth)))
        for d in depths:
            bound = prefix_bound(dim,values,args.z,args.delta,f,d)
        passed &= bound < f
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
