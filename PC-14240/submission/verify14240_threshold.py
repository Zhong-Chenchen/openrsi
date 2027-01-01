"""Independent exhaustive completion of both low-energy HEL1OS depth columns.

Insert missing ranks in every possible order. For every placement and endpoint
choice store each quadratic's three integer coefficients, retaining only the
largest quadratic coefficient for a given constant and linear term. Isolate
the first zero for Gamma >= 1. No selection model or source parser is imported.
"""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
import json
import math
from pathlib import Path
import subprocess

import numpy as np


PDF = "85a67d5ba6ee2952a5052764be8e07c638a55c8c64388ee34e8f9701a36db99b"
EXPECTED = {"8-11": {17: Fraction(-29,269), 18: Fraction(-1,19)},
            "11-14": {17: Fraction(-20,247), 18: Fraction(-13,293)}}


def read_pdf(path):
    assert sha256(path.read_bytes()).hexdigest() == PDF
    text = subprocess.check_output(["pdftotext", "-layout", "-f", "5", "-l", "6", str(path), "-"])
    classes = {}
    depth = {b:{} for b in EXPECTED}
    for line in text.decode().splitlines():
        parts = line.replace("–", "-").split()
        if len(parts) >= 6 and parts[0].isdigit() and parts[4].startswith("M"):
            event = int(parts[0])
            classes[event] = int(parts[4][1:].replace(".",""))
            parts = parts[5:]
        if parts and parts[0] in depth:
            assert parts[2] == "±"
            depth[parts[0]][event] = int(parts[4].replace(".", ""))
    assert sorted(classes) == list(range(1,19))
    for values in depth.values():
        assert set(classes)-values.keys() == {7,11} and len(set(values.values())) == 16
    return classes, depth


def sign(x):
    return int(x > 0)-int(x < 0)


def polynomial(a, b, c, t):
    return a*t*t + b*t + c


def first_zero(coefficients):
    # All constants are strictly negative. Isolate a positive root of one
    # polynomial with a sign change. Verify every other polynomial at the
    # root exactly by reducing it to a linear function there.
    roots = []
    for a,b,c in coefficients:
        assert c < 0
        disc = b*b-4*a*c
        if disc < 0 or b+math.sqrt(disc) <= 0:
            continue
        t = -2*c/(b+math.sqrt(disc))
        roots.append((t,a,b,c))
    t, a, b, c = min(roots)
    assert a and b*b-4*a*c > 0
    # First positive crossing t=(-b+sqrt(D))/(2a), for either sign of a.
    disc = b*b-4*a*c
    for p,q,r in coefficients:
        # 2*a^2 * (p*t^2+q*t+r) = u + v*sqrt(D)
        v = q*a-p*b
        u = 2*a*(r*a-p*c)-v*b
        if v >= 0:
            assert u <= 0 and u*u >= v*v*disc
        else:
            assert u <= 0 or u*u <= v*v*disc
    scale = 10**10
    lo = Fraction(math.floor(t*scale),scale)
    hi = lo+Fraction(1,scale)
    assert polynomial(a,b,c,lo) < 0 <= polynomial(a,b,c,hi)
    return dict(gamma=1+t, polynomial_in_gamma_minus_one=[a,b,c], discriminant=disc,
                bracket=[str(1+lo),str(1+hi)], retained_polynomials=len(coefficients))


def exhaustive(classes, depth, band, size):
    known = sorted(depth,key=depth.get)
    absent = [7] if size == 17 else [7,11]
    n = len(known)
    x = np.array([classes[i] for i in known], dtype=np.int32)
    bits = ((np.arange(2**n)[:,None] >> np.arange(n)) & 1).astype(np.int32)
    counts = bits.sum(axis=1, dtype=np.int32)
    signed = np.triu(np.sign(x[None,:]-x[:,None]), 1)
    constant = int(signed.sum())
    linear = bits @ (signed + signed.T).sum(axis=0,dtype=np.int32)
    square = ((bits @ signed)*bits).sum(axis=1,dtype=np.int32)
    # Each missing flare in each possible gap contributes a signed
    # weighted sum against the 16 reported flares.
    extra = {}
    for event in absent:
        diff = np.sign(classes[event]-x)
        for gap in range(n+1):
            mask = np.where(np.arange(n)<gap,diff,-diff).astype(np.int32)
            extra[event,gap] = (int(mask.sum()),bits @ mask)
    m = size*(size-1)//2
    table = np.full((2*m+1,4*m+1), -m-1, dtype=np.int32)
    target = EXPECTED[band][size]
    hit = None
    placements = 0
    for pos in permutations(range(size),len(absent)):
        placements += 1
        gaps = [p-sum(q<p for q in pos) for p in pos]
        cross = sign((pos[0]-pos[-1])*(classes[absent[0]]-classes[absent[-1]]))
        interactions = [extra[i,g] for i,g in zip(absent,gaps)]
        c = constant+sum(v[0] for v in interactions)+cross
        b0 = linear+sum(v[1] for v in interactions)
        for pattern in range(2**len(absent)):
            high = [(pattern >> j) & 1 for j in range(len(absent))]
            total = counts+sum(high)
            b = b0+sum(h*v[0] for h,v in zip(high,interactions))+sum(high)*cross
            a = square+sum(h*v[1] for h,v in zip(high,interactions))+math.prod(high)*cross
            np.maximum.at(table[c+m],b+2*m,a)
            # At Gamma=2 each high flag increases its vertex weight by 1.
            den = ((size+total)**2-size-3*total)//2
            excess = (a+b+c)*target.denominator-target.numerator*den
            assert excess.max() <= 0
            if hit is None and excess.max() == 0:
                idx = int(np.argmax(excess))
                hit = dict(missing=absent, slots_zero_based=list(pos),
                           upweighted=[k for k,h in zip(known+absent,bits[idx].tolist()+high) if h])
    assert hit is not None
    coeff = [(int(table[i,j]), int(j-2*m), int(i-m)) for i,j in zip(*np.where(table>=-m))]
    root = first_zero(coeff)
    return dict(events=size, placements=placements, corners_per_placement=2**size,
                maximum_at_two=str(target), witness_at_two=hit, first_nonnegative=root)


if __name__ == "__main__":
    ap = ArgumentParser()
    ap.add_argument("pdf",type=Path)
    ap.add_argument("output",type=Path)
    args = ap.parse_args()
    classes, depths = read_pdf(args.pdf)
    result = {}
    for band, depth in depths.items():
        for size in (17,18):
            row = exhaustive(classes,depth,band,size)
            result[f"{band}/{size}"] = row
            print(band,size,row,flush=True)
    args.output.write_text(json.dumps(dict(source_sha256=PDF, results=result),indent=2)+"\n")
