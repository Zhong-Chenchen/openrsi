"""Recover plotted RM coordinates, then separate sample and mass changes."""
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import zlib

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.stats import spearmanr

from run_analysis import (LOG_BOL_CORR, LOG_EDD, MASS_ALPHA, MASS_BETA,
                          fwl_slope, lag_log_error_mean, log_lum)


ROOT = Path(__file__).resolve().parents[1]
FIGURE = ROOT / 'data/raw/edd.pdf'
FIG_HASH = '095d9a85f6e82c06843e5b8d996fdfa51479746d4a278188273aab1d9e34a672'
PANELS = [('Ha', 'Ha'), ('Ha', '5100'), ('Hb', 'Ha'), ('Hb', '5100')]
PAPER = [(2.336, .571), (1.601, .543), (2.184, .616), (1.408, .584)]
SEED = 581601


def recover_markers():
    """Decode the four Matplotlib marker paths in the pinned source PDF."""
    raw = FIGURE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FIG_HASH
    content = zlib.decompress(raw.split(b'stream\n', 1)[1]).decode('latin1')
    panels = []
    for i in range(4):
        moves = re.findall(r'1 0 0 1 ([-.0-9]+) ([-.0-9]+) cm /M%d Do' % i, content)
        assert len(moves) == 41
        xy = np.cumsum(np.asarray(moves, float), axis=0)
        origin = [65.340625 + 279*(i % 2), 236.411875 - 194.04*(i // 2)]
        panels.append((xy - origin) * [3.16/279, 1.9/194.04] - [2.56, 1.2])
    return np.stack(panels, axis=1)


def identify(table, xy):
    # Fingerprint by four residuals only, excluding x, sigma and fitted effects.
    prediction = []
    for (line, control), (b, g) in zip(PANELS, PAPER):
        y = np.log10(table['tau_'+line].to_numpy())
        prediction.append(y - b - g*(table['logL_'+control+'_printed'].to_numpy()-44))
    distances = np.max(abs(np.array(prediction).T[:, None, :] - xy[None, :, :, 1]), axis=2)
    closest = np.argmin(distances, axis=1)
    assert np.array_equal(closest, np.arange(41))
    sorted_dist = np.sort(distances, axis=1)
    assert np.all(sorted_dist[:, 1] > sorted_dist[:, 0])
    np.testing.assert_allclose(xy[:, 0, 0], xy[:, 1, 0], atol=1e-9)
    np.testing.assert_allclose(xy[:, 2, 0], xy[:, 3, 0], atol=1e-9)
    rho = [float(spearmanr(*panel.T).statistic) for panel in xy.transpose(1, 0, 2)]
    assert [round(v, 2) for v in rho] == [-.10, -.18, -.28, -.39]
    return dict(rho=rho, unique_nearest=len(closest), worst_linf_dex=max(sorted_dist[:, 0]),
                min_margin_dex=min(sorted_dist[:, 1]-sorted_dist[:, 0]),
                max_panel_x_difference=max(abs(xy[:, 0, 0] - xy[:, 2, 0])))


def rowslope(y, x, control):
    """Vectorized OLS coefficient on x with intercept and one covariate."""
    y, x, c = [u - u.mean(axis=1, keepdims=True) for u in (y, x, control)]
    inner = lambda u, v: (u*v).sum(axis=1, keepdims=True)
    r = x - c * inner(c, x)/inner(c, c)
    return (inner(r, y) / inner(r, r)).ravel()


def contrasts(y, control, rm, proxy, observed, draws):
    all_rm = fwl_slope(y, rm, control)
    ix = np.flatnonzero(observed)
    sub_rm = fwl_slope(y[ix], rm[ix], control[ix])
    sub_proxy = fwl_slope(y[ix], proxy[ix], control[ix])
    rows = np.c_[ix[draws[0]], np.flatnonzero(~observed)[draws[1]]]
    sub = rows[:, :len(ix)]
    full_fit = rowslope(y[rows], rm[rows], control[rows])
    rm_fit = rowslope(y[sub], rm[sub], control[sub])
    proxy_fit = rowslope(y[sub], proxy[sub], control[sub])
    samples = np.c_[rm_fit-full_fit, proxy_fit-rm_fit, proxy_fit-full_fit]
    assert np.isfinite(samples).all()
    return dict(rm41=all_rm, rm28=sub_rm, sigma28=sub_proxy,
                sample_step=sub_rm-all_rm, mass_step=sub_proxy-sub_rm,
                total=sub_proxy-all_rm,
                bootstrap_p025_p50_p975=np.percentile(samples, [2.5, 50, 97.5], axis=0).T.tolist())


def cuts(c, v):
    """Line separations, allowing any sign at each point on a boundary."""
    assert len(np.unique(c)) == len(c) and len(c) < 63
    powers = 1 << np.arange(len(c))
    masks = set()
    for i, j in combinations(range(len(c)), 2):
        residual = (v-v[i]) - (c-c[i])*(v[j]-v[i])/(c[j]-c[i])
        on_line = abs(residual) < 1e-10
        assert on_line[i] and on_line[j]
        above = int(powers[residual > 1e-10].sum())
        local = [above]
        for bit in powers[on_line]:
            local += [mask | int(bit) for mask in local]
        masks.update(local)
    return np.array(sorted(masks))


def selection_envelope(y, c, x, names):
    """First sign change over bounded positive weights on common support."""
    c, x, y = c-c.mean(), x-x.mean(), y-y.mean()
    left, right = cuts(c, x), cuts(c, y)
    mask = (1 << len(c))-1
    same = np.unique(mask ^ (left[:, None] ^ right[None, :]))
    high = ((same[:, None] >> np.arange(len(c))) & 1).astype(float)
    # Build the determinant from the eight sufficient sums of each subset.
    terms = np.c_[np.ones(len(x)), c, x, y, c*c, x*c, y*c, x*y]
    base = terms.sum(axis=0)
    extra = (high @ terms).T

    def numerator(ratio):
        n, sc, sx, sy, cc, cx, cy, xy = base[:, None] + (ratio-1)*extra
        return (n*cc-sc**2)*xy - (cc*sx*sy-sc*(sx*cy+sy*cx)+n*cx*cy)

    lo, hi = 1., 2.
    assert numerator(1).max() < 0
    while numerator(hi).max() < 0:
        hi *= 2
        if hi > 1e5:
            raise ValueError('no finite tipping ratio bracketed')
    while hi - lo > 1e-8:
        mid = (lo+hi)/2
        if numerator(mid).max() < 0:
            lo = mid
        else:
            hi = mid
    witness = high[np.argmax(numerator(hi))].astype(bool)
    return dict(candidates=len(same), first_nonnegative=[lo, hi], witness_high=names[witness].tolist())


def covariance_sensitivity(table, observed, luminosity, rm, proxy, line, control):
    """Subtract shared measurement covariance under explicitly varied assumptions."""
    data = table.loc[observed]
    y = np.log10(data['tau_'+line].to_numpy())
    c = luminosity[control][observed]
    # Primitive errors in LHa, L5100, lag Ha, lag Hb and measured stellar log mass.
    sigma = data.sigma_km_s.to_numpy()
    variances = [data.elogF_Ha.to_numpy()**2, data.elogF_5100.to_numpy()**2]
    for lag in ['tau_Ha', 'tau_Hb']:
        variances.append(lag_log_error_mean(data, lag, lag+'_up', lag+'_dn')**2)
    variances.append((MASS_BETA*data.sigma_err_km_s.to_numpy()/(sigma*np.log(10)))**2)
    noise = np.diag(np.mean(variances, axis=1))
    basis = np.eye(5)
    ctrl = basis[0 if control == 'Ha' else 1]
    target = basis[2 if line == 'Ha' else 3]
    result = {}
    for key, variable, err in [('stellar', proxy, basis[1] - basis[4]),
                               ('rm_no_lag', rm, basis[1]),
                               ('rm_half_lag', rm, basis[1] - 0.5*basis[3]),
                               ('rm_full_lag', rm, basis[1] - basis[3])]:
        obs = np.cov(np.vstack([c, variable[observed], y]), ddof=1)
        mapping = np.array([ctrl, err, target])
        latent = obs - mapping @ noise @ mapping.T
        smallest = np.linalg.eigvalsh(latent)[0]
        slope = np.linalg.solve(latent[:2, :2], latent[:2, 2])[1] if smallest > 0 else None
        # A second estimand deconvolves only the flux errors shared with x.
        flux = obs - mapping[:, :2] @ noise[:2, :2] @ mapping[:, :2].T
        assert np.linalg.eigvalsh(flux)[0] > 0
        flux_slope = np.linalg.solve(flux[:2, :2], flux[:2, 2])[1]
        result[key] = dict(min_eigenvalue=smallest, slope=slope,
                           shared_flux_only_slope=flux_slope)
    return result


def completion_certificate(residual, observed, proxy, centre):
    """Smallest common log-mass box permitting all four nonnegative slopes."""
    base = residual @ np.where(observed, proxy, centre)
    missing = residual[:, ~observed]
    m = missing.shape[1]
    bounds = np.vstack([np.c_[-missing, np.zeros(4)],
                        np.c_[np.eye(m), -np.ones(m)],
                        np.c_[-np.eye(m), -np.ones(m)]])
    res = linprog(np.r_[np.zeros(m), 1.0], A_ub=bounds, b_ub=np.r_[base, np.zeros(2*m)],
                  bounds=(None, None), method='highs')
    assert res.success
    # For any nonnegative w, w·(base + missing d) <= w·base + t ||w·missing||_1.
    w = -res.ineqlin.marginals[:4]
    w /= w.sum()
    lower = -(w @ base) / abs(w @ missing).sum()
    assert min(w) >= 0 and abs(lower-res.fun) < 1e-9
    assert min(base + missing @ res.x[:-1]) > -1e-9
    return dict(numerators_at_centre=base.tolist(),
                separate_thresholds=np.maximum(0, -base/abs(missing).sum(axis=1)).tolist(),
                joint_threshold=res.fun, dual_lower=lower, dual_weights=w.tolist(),
                missing_loglambda_shifts=res.x[:-1].tolist())


def main():
    table = pd.read_csv(ROOT/'data/agn_table.csv').merge(
        pd.read_csv(ROOT/'data/sigma_proxy.csv'), how='left', on='name', validate='1:1')
    observed = table.sigma_km_s.notna().to_numpy()
    assert len(table) == 41 and sum(observed) == 28
    xy = recover_markers()
    result = dict(figure=identify(table, xy), seed=SEED, replicates=10000,
                  missing=table.name[~observed].tolist(), panels={})
    luminosity = {key: log_lum(table, 'logF_'+key) for key in ['Ha', '5100']}
    mass = MASS_ALPHA + MASS_BETA*np.log10(table.sigma_km_s.to_numpy()/200)
    proxy = LOG_BOL_CORR + luminosity['5100'] - LOG_EDD - mass
    # Repeat with the other aperture definition in Winkel et al., Table 4.
    alternate = {'NGC6814': 95, 'Zw229-015': 88, 'Mrk142': 87, 'PG2130+099': 160}
    bulge = table.name.map(alternate).fillna(table.sigma_km_s).to_numpy()
    bulge_proxy = proxy - MASS_BETA*np.log10(bulge/table.sigma_km_s.to_numpy())
    ifu = table.measurement_kind.eq('sigma_ap_galaxy').to_numpy()
    local = observed & ~table.measurement_kind.eq('sigma_sdss').to_numpy()
    unflagged = observed & ~table.aperture_note.str.endswith('warning 1', na=False).to_numpy()
    assert (sum(ifu), sum(local), sum(unflagged)) == (14, 21, 25)
    rng = np.random.default_rng(SEED)
    draws = [rng.integers(n, size=(result['replicates'], n)) for n in [28, 13]]
    residuals = []
    for i, (line, control) in enumerate(PANELS):
        y = np.log10(table['tau_'+line].to_numpy())
        c = luminosity[control]
        rm = xy[:, i, 0]
        panel = contrasts(y, c, rm, proxy, observed, draws)
        panel['selection'] = {
            label: selection_envelope(y[observed], c[observed], x[observed],
                                      table.name.to_numpy()[observed])
            for label, x in [('rm', rm), ('stellar', proxy)]
        }
        panel['bulge28'] = fwl_slope(y[observed], bulge_proxy[observed], c[observed])
        panel['subsets'] = {
            label: [fwl_slope(y[keep], x[keep], c[keep]) for x in (rm, proxy)]
            for label, keep in [('ifu14', ifu), ('local21', local), ('unflagged25', unflagged)]
        }
        panel['other_row_rm28'] = fwl_slope(y[observed], xy[observed, (i+2)%4, 0], c[observed])
        panel['covariance'] = covariance_sensitivity(table, observed, luminosity, rm, proxy, line, control)
        result['panels'][line+'_'+control] = panel
        design = np.c_[np.ones(len(y)), c]
        residuals.append(y - design @ np.linalg.lstsq(design, y, rcond=None)[0])
    centres = {'mean': xy[:, :, 0].mean(axis=1), 'Ha': xy[:, 0, 0], 'Hb': xy[:, 2, 0]}
    result['completion'] = {name: completion_certificate(np.asarray(residuals), observed, proxy, x)
                            for name, x in centres.items()}
    result['known_abs_differences_dex'] = np.percentile(
        abs(proxy[observed]-centres['mean'][observed]), [0, 50, 100]).tolist()
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
