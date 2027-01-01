"""Bound the finite-sample pair score for every rank completion and weight.

Requires the study's hash-checking PDF parser. All reported fractions are exact.
This is a descriptive sensitivity calculation conditional on the listed flares.
"""
import argparse
from fractions import Fraction
import itertools
import json
from pathlib import Path
import sys

import numpy as np


def corners(size, low, high):
    if low == high:
        return np.full((1, size), low, dtype=np.int32)
    masks = np.arange(2**size, dtype=np.int32)[:, None]
    return low + (high-low)*((masks >> np.arange(size, dtype=np.int32)) & 1)


def sign(a):
    return int(a > 0) - int(a < 0)


def score(ids, classes, ranks, weights):
    signed = total = 0
    for i, j in itertools.combinations(ids, 2):
        w = weights[i]*weights[j]
        signed += w*sign(classes[i]-classes[j])*sign(ranks[i]-ranks[j])
        total += w
    return Fraction(signed, total)


def bounds(classes, values, gamma):
    """Maximize and minimize weighted Kendall tau-a. Ties contribute zero."""
    obs = sorted(values, key=values.get)
    miss = sorted(classes.keys() - values.keys(), key=classes.get)
    x = np.array([classes[i] for i in obs])
    y = np.array([values[i] for i in obs])
    # Gap g places a missing value after the first g sorted values. Only
    # gaps between distinct reported values, or the two extremes, are needed.
    gaps = np.flatnonzero(np.r_[True, y[:-1] != y[1:], True])
    assert len(obs)+len(miss) <= 18 and 1 <= gamma <= 100
    lo, hi = gamma.denominator, gamma.numerator
    assert hi <= 100
    a = corners(len(obs), lo, hi)
    b = corners(len(miss), lo, hi)
    match = np.sign(x[:,None]-x) * np.sign(y[:,None]-y)
    nominal = np.sum((a @ np.triu(match,1).astype(np.int32))*a, axis=1)
    pair_mass = (a.sum(axis=1)**2 - (a*a).sum(axis=1)) // 2
    delta = []
    for event in miss:
        v = a*np.sign(classes[event]-x).astype(np.int32)
        prefix = np.column_stack((np.zeros(len(a), dtype=np.int64), v.cumsum(axis=1)))
        delta.append(2*prefix[:,gaps]-prefix[:,[-1]])
    answer = {}
    for direction, name in ((1,"maximum"), (-1,"minimum")):
        best = None
        optimum = [np.argmax(direction*d, axis=1) for d in delta]
        for wb in b.tolist():
            numerator = direction*nominal.copy()
            for w, z, d in zip(wb, optimum, delta):
                numerator += direction*w*d[np.arange(len(a)),z]
            for j, k in itertools.combinations(range(len(miss)), 2):
                if classes[miss[j]] != classes[miss[k]]:
                    numerator += wb[j]*wb[k]
            denominator = pair_mass + a.sum(axis=1)*sum(wb) + (sum(wb)**2-sum(w*w for w in wb))//2
            # Reduce as integers after finding a candidate. The cross-product
            # verification checks every entry and removes reliance on division.
            j = int(np.argmax(numerator/denominator))
            assert np.all(numerator*denominator[j] <= numerator[j]*denominator)
            val = Fraction(int(numerator[j]), int(denominator[j]))
            if best is not None and val <= best:
                continue
            best = val
            weights = dict(zip(obs+miss, a[j].tolist()+wb))
            targets = [int(gaps[index[j]]) for index in optimum]
            assert targets == sorted(targets, reverse=direction<0)
            # Within the same gap, use class order or its reverse. Equal
            # observed values retain one common rank.
            step = len(miss)+1
            ranks = {k: (1+int(np.searchsorted(y, values[k])))*step for k in obs}
            for i, (k, gap) in enumerate(zip(miss, targets)):
                ranks[k] = gap*step + (i+1 if direction>0 else len(miss)-i)
            value = score(sorted(classes), classes, ranks, weights)
            assert value == direction*val
            answer[name] = dict(tau_a=str(value), decimal=float(value), weight_units=lo,
                                upweighted=sorted(i for i,w in weights.items() if w>lo),
                                insertions=[dict(event=i, after=g) for i,g in zip(miss,targets)])
    return answer


def analyze(events, rows, bands):
    present = {k:v["goes_m_subclass"] for k,v in events.items()}
    positive = {k for k,v in events.items() if not v["no_qpp_reported"]}
    components = {b:{r["event_id"]:r for r in rows if r["component"]=="P1" and r["band_kev"]==b}
                  for b in bands}
    common = set.intersection(*(set(d) for d in components.values()))
    result = {}
    for label in ("modulation_depth_percent", "period_min"):
        for band, data in components.items():
            for sample, ids in (("reported",set(data)), ("same_flares",common),
                                ("any_P1",positive), ("all_listed",set(present))):
                x = {k:present[k] for k in sorted(ids)}
                y = {k:row[label] for k,row in data.items() if k in ids}
                key = "/".join([label,band,sample])
                rec = dict(n=len(x), missing=sorted(x.keys()-y.keys()))
                for g in ("1","3/2","2","3"):
                    rec[g] = bounds(x,y,Fraction(g))
                result[key] = rec
                print(key, len(x), len(x)-len(y),*[rec[g]["maximum"]["tau_a"] for g in ("1","3/2","2","3")])
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("study",type=Path)
    ap.add_argument("pdf",type=Path)
    ap.add_argument("output",type=Path)
    args = ap.parse_args()
    sys.path.insert(0,str(args.study.resolve()/"baseline"))
    import analyze as parser
    args.download = False
    events, rows = parser.read_table(parser.pdf_bytes(args))
    data = analyze(events,rows,parser.BANDS)
    args.output.write_text(json.dumps(dict(source_sha256=parser.PDF_SHA256, results=data),indent=2)+"\n")
