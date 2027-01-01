#!/usr/bin/env python3
"""Reconstruct the constrained training fit without using any test data."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import optimize

import run as inv


def train():
    grid = inv.hnc.Hankel(inv.NGRID, inv.RGRID)
    ref = np.load(inv.ROOT / 'baseline/results/N768_R30/G10.npz')
    model = inv.JointFit(grid, ref, inv.data(inv.TRAIN))
    target_g = model.gmean[model.mg]
    target_s = model.smean[model.ms]
    scale_g = model.gsigma * np.sqrt(model.ng)
    scale_s = model.ssigma * np.sqrt(model.ns)
    ridge = np.sqrt(.1 / inv.NCOEF)
    smooth = np.sqrt(.1 / (inv.NCOEF - 2))

    def residual(coef):
        g, s, *_ = model.forward(coef)
        return np.r_[(g - target_g) / scale_g, (s - target_s) / scale_s,
                     ridge * coef, smooth * (model.D @ coef)]

    def objective(coef):
        err = residual(coef)
        return .5 * np.dot(err, err)

    def gradient(coef):
        dg, ds, _ = model.forward(coef, True)
        jacobian = np.vstack([dg / scale_g[:, None], ds / scale_s[:, None],
                              ridge * np.eye(inv.NCOEF), smooth * model.D])
        return jacobian.T @ residual(coef)

    seed = inv.ROOT / 'inversion/results/coefficients_gamma10.csv'
    initial = np.genfromtxt(seed, delimiter=',', names=True)['coefficient']
    positive = {
        'type': 'ineq',
        'fun': lambda a: model.forward(a)[2][model.mnonneg] - 1e-8,
        'jac': lambda a: model.forward(a, True)[2][model.mnonneg, :],
    }
    result = optimize.minimize(objective, initial, jac=gradient, constraints=[positive],
                               method='SLSQP', options={'ftol': 1e-12, 'maxiter': 2000})
    gp, sp, g, _, den = model.forward(result.x)
    minimum = float(g[model.mnonneg].min())
    if not (result.success and minimum >= 1e-8 - 1e-12 and den > 0):
        raise RuntimeError((result.message, minimum, den))
    return dict(success=True, message=result.message, nit=result.nit,
                objective=float(result.fun), min_g_r_le_6p5=minimum, min_den=den,
                coef=result.x.tolist(),
                training_g_rmse=float(np.sqrt(np.mean((gp - target_g)**2))),
                training_S_rmse=float(np.sqrt(np.mean((sp - target_s)**2))))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True, help='Directory for regenerated fit')
    folder = parser.parse_args().out
    folder.mkdir(exist_ok=True, parents=True)
    fit = train()
    report = json.dumps(fit, indent=2, allow_nan=False)
    print(report)
    (folder / 'positive_fit.json').write_text(report + '\n')
    np.savetxt(folder / 'positive_coefficients.csv', np.c_[inv.CENTERS, fit['coef']],
               delimiter=',', header='center,coefficient', comments='')
