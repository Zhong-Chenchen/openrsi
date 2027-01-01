#!/usr/bin/env python3
"""Verify a shared event-weight bound for the two low-energy depth bands.

The lower certificate uses Gamma=5/2 with integer weight units 2 and 5.
For each corner, each band's missing ranks are optimized independently. Since
2*N_low+N_high is multi-affine in the event weights, its maximum on the box is
at a corner. The resulting exact maximum is negative, which rules out an
interior joint witness as well. A rational Gamma=51/20 witness is checked with
Fraction arithmetic.
"""
from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import hashlib
import json
import numpy as np
import analyze

HERE = Path(__file__).resolve().parent
PDF_SHA256 = analyze.PDF_SHA256

def sgn(x):
    return int(x > 0) - int(x < 0)

def groups(values):
    out = []
    for i in sorted(values, key=values.get):
        if not out or values[i] != values[out[-1][0]]:
            out.append([i])
        else:
            out[-1].append(i)
    return out

def corner_band_scores(classes, values, low, high):
    ids = sorted(classes)
    masks = np.arange(1 << len(ids), dtype=np.uint32)
    weights = {i: (low + (high-low)*((masks >> k) & 1)).astype(np.int64)
               for k, i in enumerate(ids)}
    known = sorted(values)
    missing = sorted(set(ids) - set(known), key=lambda i: (classes[i], i))
    observed_groups = groups(values)
    out = np.zeros(len(masks), dtype=np.int64)
    for i, j in combinations(known, 2):
        out += sgn(classes[i]-classes[j])*sgn(values[i]-values[j])*weights[i]*weights[j]
    for i in missing:
        current = np.zeros(len(masks), dtype=np.int64)
        for j in known:
            current -= sgn(classes[i]-classes[j])*weights[j]
        best = current.copy()
        for block in observed_groups:
            for j in block:
                current += 2*sgn(classes[i]-classes[j])*weights[j]
            best = np.maximum(best, current)
        out += weights[i]*best
    for i, j in combinations(missing, 2):
        if classes[i] != classes[j]:
            out += weights[i]*weights[j]
    return out, weights

def exact_score(classes, ranks, weights):
    num = den = Fraction(0)
    for i, j in combinations(sorted(classes), 2):
        mass = weights[i]*weights[j]
        num += mass*sgn(classes[i]-classes[j])*sgn(ranks[i]-ranks[j])
        den += mass
    return num, den

def witness_ranks(values):
    order = sorted(values, key=values.get)
    ranks = {i: 3*(k+1) for k, i in enumerate(order)}
    ranks[11] = 1       # below all reported depths
    ranks[7] = 49       # above all 16 reported depths
    return ranks

def main():
    ap = ArgumentParser()
    ap.add_argument('--pdf', type=Path, default=HERE.parent/'verification'/'inputs'/'2610.39866v1.pdf')
    ap.add_argument('--output', type=Path, default=HERE/'joint_ratio_results.json')
    args = ap.parse_args()
    pdf = args.pdf.read_bytes()
    digest = hashlib.sha256(pdf).hexdigest()
    if digest != PDF_SHA256:
        raise ValueError(f'wrong PDF SHA-256 {digest}')
    events, records = analyze.read_table(pdf)
    classes = {i: int(round(e['goes_m_subclass']*10)) for i, e in events.items()}
    rows = {band: {r['event_id']: r for r in records
                   if r['component'] == 'P1' and r['band_kev'] == band}
            for band in ('8-11', '11-14')}
    values = {band: {i: r['modulation_depth_percent'] for i, r in rows[band].items()}
              for band in rows}
    low, high = corner_band_scores(classes, values['8-11'], 2, 5)
    high_band, _ = corner_band_scores(classes, values['11-14'], 2, 5)
    scalar = 2*low + high_band
    max_scalar = int(scalar.max())
    winner = int(np.argmax(scalar))
    ids = sorted(classes)
    upweighted_lower = [i for k, i in enumerate(ids) if ((winner >> k) & 1)]
    # Explicit Gamma=51/20 witness, with the same completion in both bands.
    weight = {i: (Fraction(51, 20) if i in {2, 3, 7, 11, 15, 16, 18}
                  else Fraction(1)) for i in ids}
    witness = {}
    for band in ('8-11', '11-14'):
        n, d = exact_score(classes, witness_ranks(values[band]), weight)
        witness[band] = {'numerator': str(n), 'denominator': str(d),
                         'tau': str(n/d)}
    if max_scalar >= 0:
        raise AssertionError(f'lower certificate failed: {max_scalar}')
    if Fraction(331, 155161) != Fraction(witness['8-11']['numerator'])/Fraction(witness['8-11']['denominator']):
        raise AssertionError('8-11 witness mismatch')
    if Fraction(9, 155161) != Fraction(witness['11-14']['numerator'])/Fraction(witness['11-14']['denominator']):
        raise AssertionError('11-14 witness mismatch')
    result = {
        'source_sha256': digest,
        'lower_gamma': '5/2',
        'lower_weight_units': [2, 5],
        'lower_scalarization': '2*N_8-11 + N_11-14',
        'lower_max_scalar_integer_units': max_scalar,
        'lower_corner_upweighted': upweighted_lower,
        'lower_conclusion': 'No common weight vector in [1,5/2]^18 can make both low-band numerators nonnegative, including interior weights and independent missing-rank completions.',
        'upper_gamma': '51/20',
        'upper_upweighted': [2, 3, 7, 11, 15, 16, 18],
        'upper_missing_completion': {'event_11': 'below all reported depths', 'event_7': 'above all reported depths'},
        'upper_witness': witness,
        'bracket': ['5/2', '51/20'],
        'note': 'The exact minimum is not claimed here. The lower certificate handles multi-objective interior points through multi-affine corner interpolation; the upper witness uses one shared event-weight vector and one completion in each band.'
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2, sort_keys=True))

if __name__ == '__main__':
    main()
