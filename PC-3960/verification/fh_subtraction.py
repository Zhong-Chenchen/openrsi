#!/usr/bin/env python3
"""Report frozen-field FH subtraction and cross terms for all 13 windows."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np


def one(row, runs):
    z = np.load(runs / row['file'], allow_pickle=False)
    t = z['time']; lo, hi = row['window']
    take = (t >= lo) & (t < hi)
    u = z['uk'][take].reshape(-1, 9)
    d = z['duk'][take].reshape(-1, 9)
    if z['groups'].ndim != 4:
        raise ValueError('stored group array missing for '+row['file'])
    fh = z['groups'][take, :, 4, :].reshape(-1, 9)
    base = d - fh
    tau_eq = float(row['full']['total_tau_eq_fixed'])

    def stats(mask):
        uu, dd, ff = u[mask], d[mask], fh[mask]
        bb = dd - ff
        U = np.sum(np.abs(uu)**2)
        D = np.sum(np.abs(dd)**2)
        Db = np.sum(np.abs(bb)**2)
        Df = np.sum(np.abs(ff)**2)
        cross = 2*np.real(np.vdot(bb, ff))
        return {
            'samples': int(mask.sum()),
            'tau_ratio': float(np.sqrt(U/D)/tau_eq),
            'without_fh_tau_ratio': float(np.sqrt(U/Db)/tau_eq),
            'fh_squared_fraction': float(Df/D),
            'cross_over_total': float(cross/D),
            'base_squared_fraction': float(Db/D),
            'closure_error': float(abs(D-Db-Df-cross)/D),
        }

    mid = 0.5*(lo+hi)
    full = stats(np.ones(len(u), dtype=bool))
    # The selected arrays are already windowed; use their order for halves so
    # continuation windows with an endpoint remain unambiguous.
    n = len(u); split = n//2
    first = stats(np.arange(n) < split)
    second = stats(np.arange(n) >= split)
    return {
        'file': row['file'], 'window': row['window'], 'tau_eq_fixed': tau_eq,
        'full': full, 'first_half': first, 'second_half': second,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--runs', type=Path, default=Path('dns/runs'))
    p.add_argument('--analysis', type=Path, default=Path('equilibrium'))
    p.add_argument('--output', type=Path, default=Path('verification/fh_subtraction.json'))
    a = p.parse_args()
    rows = []
    for folder in ('analysis-final-v1', 'analysis-continuation-final'):
        rows += json.loads((a.analysis/folder/'results.json').read_text())
    out = [one(r, a.runs) for r in rows]
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=2, sort_keys=True)+'\n')
    csv_path = a.output.with_suffix('.csv')
    fields = ['file','window_start','window_end','tau_eq_fixed',
              'tau_ratio','without_fh_tau_ratio','fh_squared_fraction',
              'cross_over_total','base_squared_fraction','closure_error',
              'first_tau_ratio','first_without_fh_tau_ratio','first_cross_over_total',
              'second_tau_ratio','second_without_fh_tau_ratio','second_cross_over_total',
              'first_fh_squared_fraction','first_base_squared_fraction','first_closure_error',
              'second_fh_squared_fraction','second_base_squared_fraction','second_closure_error']
    with csv_path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in out:
            row = {'file':r['file'],'window_start':r['window'][0],
                   'window_end':r['window'][1],'tau_eq_fixed':r['tau_eq_fixed']}
            row.update(r['full'])
            for prefix,key in (('first_','first_half'),('second_','second_half')):
                for k,v in r[key].items():
                    if k != 'samples': row[prefix+k] = v
            row.pop('samples',None); w.writerow(row)
    for r in out:
        print(r['file'], 'actual=%.8f without_FH=%.8f cross/D=%.8f half=(%.8f,%.8f)' %
              (r['full']['tau_ratio'], r['full']['without_fh_tau_ratio'],
               r['full']['cross_over_total'], r['first_half']['without_fh_tau_ratio'],
               r['second_half']['without_fh_tau_ratio']))


if __name__ == '__main__':
    main()
