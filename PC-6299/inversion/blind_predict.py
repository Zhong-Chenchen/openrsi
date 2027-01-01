#!/usr/bin/env python3
"""Apply the frozen positive bridge at two new couplings, retaining both scorings."""
import argparse
import json
from pathlib import Path

import numpy as np

import run as inv

FROZEN = 'inversion/results/positive_fit.json'
STATES = [(20, 10, 'blind_g20_n64_s62992001'), (60, 36, 'blind_g60_n64_s62996001')]


def summary(values, base, prediction, mask):
    target = values.mean(axis=0)
    hnc_error = np.sqrt(np.mean((base[mask] - target[mask]) ** 2))
    bridge_error = np.sqrt(np.mean((prediction[mask] - target[mask]) ** 2))
    return dict(hnc_rmse=float(hnc_error), bridge_rmse=float(bridge_error),
                ratio=float(bridge_error / hnc_error))


def predict(folder):
    grid = inv.hnc.Hankel(inv.NGRID, inv.RGRID)
    hnc_folder = inv.ROOT / 'baseline/results/N768_R30'
    model = inv.JointFit(grid, np.load(hnc_folder / 'G10.npz'), inv.data(inv.TRAIN))
    coef = np.array(json.loads((inv.ROOT / FROZEN).read_text())['coef'])
    fit = {'coef': coef, 'g': model.forward(coef)[2]}
    bridge10 = model.bridge(fit)[0]
    rows = []
    for coupling, warm_start, name in STATES:
        init = np.load(hnc_folder / f'G{warm_start}.npz')['gamma'] * coupling / warm_start
        pred, route = inv.solve_with_continuation(grid, coupling, bridge10 * (coupling / 10), init)
        base = inv.hnc.solve(grid, coupling, 1, init=init, tol=1e-9)
        if not (base['success'] and base['max_residual'] <= 2e-9 and base['min_sk'] > 0):
            raise RuntimeError(f'HNC failed at {coupling}')
        inputs = inv.data(inv.ROOT / 'simulation' / name)
        scores, arrays = inv.metrics(grid, inputs, base, pred)
        _, _, g0, gp, _, _, s0, sp, mg, ms = arrays
        mid0 = np.interp(inputs['r'], grid.r, base['g'])
        midp = np.interp(inputs['r'], grid.r, pred['g'])
        for key, observations, baseline, corrected, mask in (
                ('g', inputs['g'], g0, gp, mg), ('S', inputs['s'], s0, sp, ms)):
            gains = ((baseline - observations)**2 - (corrected - observations)**2)[:, mask]
            scores[key]['block_mse_gains'] = gains.mean(axis=1).tolist()
        rows.append(dict(gamma=coupling, data=inputs['id'], blocks=len(inputs['blocks']),
                         solver_residual=pred['max_residual'], continuation=route,
                         hnc_residual=base['max_residual'],
                         g=summary(inputs['g'], mid0, midp, mg),
                         S=summary(inputs['s'], s0, sp, ms), annular=scores))
        np.savetxt(folder / f'prediction_{coupling}.csv',
                   np.c_[grid.r, grid.k, base['g'], base['sk'], pred['g'], pred['sk']],
                   header='r,k,g_hnc,S_hnc,g_bridge,S_bridge', comments='', delimiter=',')
    return dict(frozen_fit=FROZEN, bridge='B_G=(G/10)B_10 operational taper', blind=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    target = parser.parse_args().out
    target.parent.mkdir(parents=True, exist_ok=True)
    report = json.dumps(predict(target.parent), indent=2, allow_nan=False)
    target.write_text(report + '\n')
    print(report)
