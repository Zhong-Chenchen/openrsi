"""Estimate an unseen-element intercept from predictions alone.

The inputs are arrays of predictions with axes (fit, target crystal). Results
are in the same units as the input. No reference energy is accepted here.
"""
from pathlib import Path
import argparse
import json
import numpy as np


def estimate_shift(anchor, current):
    a, b = (np.asarray(p, dtype=np.float64) for p in (anchor, current))
    if a.ndim != 2 or b.ndim != 2 or not a.size or not b.size or a.shape[1] != b.shape[1]:
        raise ValueError('Expected nonempty fit-by-crystal matrices on a common population')
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError('Nonfinite prediction')
    return float(np.mean(b.mean(axis=0) - a.mean(axis=0)))


def intervene(predictions, contains_h, shift):
    values = np.asarray(predictions, dtype=float)
    mask = np.asarray(contains_h)
    if mask.dtype != np.bool_ or mask.shape != values.shape[-1:]:
        raise ValueError('Supply a Boolean H mask on the last axis')
    return values - shift * mask


def load_probes(paths, population):
    forecasts = []
    for path in paths:
        with np.load(path, allow_pickle=False) as data:
            if not np.array_equal(data['h_rows'], population):
                raise ValueError('Target indices or their ordering differ')
            forecasts.append(data['h_pred'])
    return np.stack(forecasts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--anchor', type=Path, nargs='+', required=True)
    parser.add_argument('--current', type=Path, nargs='+', required=True)
    args = parser.parse_args()
    with np.load(args.anchor[0], allow_pickle=False) as data:
        population = data['h_rows']
    if len(np.unique(population)) != len(population):
        raise ValueError('Duplicate probe rows')
    a = load_probes(args.anchor, population)
    b = load_probes(args.current, population)
    shift = estimate_shift(a, b)
    corrected = intervene(b, np.ones(len(population), dtype=bool), shift)
    anchor_mean = float(a.mean(dtype=float))
    assert abs(corrected.mean() - anchor_mean) < 1e-12
    print(json.dumps(dict(n=len(population), anchor_fits=len(a), current_fits=len(b),
                          subtract_if_h=shift, anchor_mean=anchor_mean,
                          current_mean=float(b.mean(dtype=float)), corrected_mean=float(corrected.mean())),
                     indent=2))


if __name__ == '__main__':
    main()
