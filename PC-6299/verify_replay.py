#!/usr/bin/env python3
"""Check regenerated scientific arrays within documented numerical tolerance."""
import json
import sys
from pathlib import Path

import numpy as np


def main():
    if not __debug__:
        raise RuntimeError('Assertions are required for replay')
    work = Path(sys.argv[1])
    for coupling in (1, 10, 36, 90):
        old = np.load(Path('baseline/results/N768_R30') / f'G{coupling}.npz')
        new = np.load(work / 'hnc' / f'G{coupling}.npz')
        for name in ('r', 'k', 'g', 'sk', 'gamma', 'cshort'):
            difference = float(np.max(np.abs(old[name] - new[name])))
            print(f'HNC Gamma={coupling} {name} max_abs_difference={difference:.9g}')
            if not difference < 2e-5:
                raise AssertionError((coupling, name, difference))
    old = json.loads(Path('inversion/results/summary.json').read_text())
    new = json.loads((work/'inversion/summary.json').read_text())
    print('synthetic inversion max_abs_B', new['synthetic']['max_abs_B_valid'])
    if new['synthetic']['max_abs_B_valid'] > 1e-10:
        raise AssertionError('synthetic inversion failed')
    for quantity in ('min_g_r_le_6p5', 'training_g_rmse', 'training_S_rmse'):
        a, b = old['fits']['0.1'][quantity], new['fits']['0.1'][quantity]
        print('exploratory fit', quantity, 'retained', a, 'replayed', b)
        if abs(a-b) > 0.002:
            raise AssertionError((quantity, a, b))
    for coupling in ('5', '36'):
        for observable in ('g', 'S'):
            for metric in ('baseline_rmse', 'bridge_rmse'):
                a = old['fits']['0.1']['holdout'][coupling][observable][metric]
                b = new['fits']['0.1']['holdout'][coupling][observable][metric]
                print('exploratory', coupling, observable, metric, 'retained', a, 'replayed', b)
                if abs(a-b) > 0.002:
                    raise AssertionError((coupling, observable, metric, a, b))
    old_direct = json.loads(Path('inversion/results/direct_block_inversion/summary.json').read_text())
    new_direct = json.loads((work/'direct_block_inversion/summary.json').read_text())
    for quantity in ('B_mean_abs_block_sem', 'model_vs_block_mean_rmse'):
        a, b = old_direct[quantity], new_direct[quantity]
        print('direct block audit', quantity, 'retained', a, 'replayed', b)
        if abs(a-b) > 2e-5:
            raise AssertionError((quantity, a, b))
    reference = Path('inversion/results')
    fixed = json.loads((reference/'positive_fit.json').read_text())
    fit = json.loads((work/'positive_fit.json').read_text())
    assert fit['success'] and fit['min_g_r_le_6p5'] >= 1e-8 - 1e-12 and fit['min_den'] > 0
    assert len(fit['coef']) == 12 and np.isfinite(fit['coef']).all()
    np.testing.assert_allclose(fixed['coef'], fit['coef'], rtol=0, atol=2e-7, equal_nan=False)
    print('refitted coefficients max abs difference', max(abs(np.subtract(fixed['coef'], fit['coef']))))
    original = json.loads((reference/'blind_predictions.json').read_text())['blind']
    retained = json.loads((reference/'transfer.json').read_text())['blind']
    rebuilt = json.loads((work/'blind_predictions.json').read_text())['blind']
    for rows in (original, retained, rebuilt):
        assert [(r['gamma'], r['blocks']) for r in rows] == [(20, 10), (60, 6)]
    for historical, stored, row in zip(original, retained, rebuilt, strict=True):
        assert 0 <= row['solver_residual'] <= 2e-9 and 0 <= row['hnc_residual'] <= 2e-9
        assert row['annular']['min_S'] > 0
        for key in ('g', 'S'):
            for metric in ('hnc_rmse', 'bridge_rmse', 'ratio'):
                assert abs(historical[key][metric] - row[key][metric]) < 2e-8
            scores = row['annular'][key]
            assert len(scores['block_mse_gains']) == row['blocks']
            assert min(scores['block_mse_gains']) > 0
            for metric, value in scores.items():
                assert np.isfinite(value).all()
                np.testing.assert_allclose(stored['annular'][key][metric], value,
                                           rtol=0, atol=2e-8, equal_nan=False)
            print('annular', row['gamma'], key, scores)
    print('PASS: HNC arrays, exploratory inversion, direct block audit, refit and transfer reproduced')


if __name__ == '__main__':
    main()
