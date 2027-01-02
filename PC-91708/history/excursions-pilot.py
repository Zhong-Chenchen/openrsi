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


def float_trial(dim, moves, delta, f, z):
    from scipy.sparse import csr_matrix
    w = [float(x) for x in cost(delta, f, z)]
    n = int(np.prod(dim))
    rows = np.arange(n)
    weights = [np.full(n, val) for val in w]
    weights[4][::2] = 0
    mat = csr_matrix((np.concatenate(weights),
                      (np.tile(rows, 6), np.concatenate([t for _, _, t in moves]))),
                     shape=(n, n))
    summed = np.array([[mat[a, b::2].sum() for b in range(2)] for a in range(2)])
    rho = max(np.linalg.eigvals(summed))
    if rho >= 1:
        return rho, float("inf")
    v = np.zeros((n,2))
    for g in range(2):
        e = v[:,g].reshape(dim)
        e[0, 1, 2, 1-g:] = 1
    rhs = v.copy()
    for i in range(1, 3001):
        v = mat @ v + rhs
        if rho**i < 1e-9:
            break
    a = v[:,0].reshape(dim)[0,0,0,0]
    b = v[:,1].reshape(dim)[0,0,-1,1]
    return rho, float(delta)/4+float(f)/2+(a+b/float(z))/float(z)**2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("side", type=int)
    parser.add_argument("turns", type=int)
    parser.add_argument("z", type=F)
    parser.add_argument("delta", type=F)
    parser.add_argument("f", nargs="+", type=F)
    args=parser.parse_args()
    dim, moves = lifted_graph(args.side,args.turns)
    for f in args.f:
        rho, rhs = float_trial(dim, moves, args.delta, f, args.z)
        print(f"side={args.side} turns={args.turns} z={args.z} delta={args.delta} f={f} rho~{rho:.9f} bound~{rhs:.9f}", flush=True)


if __name__ == "__main__":
    main()
