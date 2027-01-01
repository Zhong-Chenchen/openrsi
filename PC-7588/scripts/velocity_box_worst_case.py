#!/usr/bin/env python3
"""Deterministic host-velocity box bounds for the PC-7588 GLS contrast.

For each matched host, Table D1 supplies asymmetric Manticore velocity
quantiles.  Holding the released full covariance fixed, this script computes
exact GLS coefficient weights and minimizes/maximizes the intercept contrast
over the Cartesian product of those host intervals.  Because every calibrator
row depends on only one host velocity, the box optimization separates by host.
It also reports the common interval scale at which the lower bound first
reaches zero, with an endpoint witness.
"""
from __future__ import annotations
import argparse, csv, json, math, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from intercept_replay import (C_KMS, MANTICORE_HOST, MANTICORE_EXCLUDED_CIDS,
                              read_cov, read_table)


_GLX, _GLW = np.polynomial.legendre.leggauss(64)
def dl(z, z_pref):
    z = np.asarray(z, dtype=float)
    zz = 0.5*z[..., None]*(_GLX + 1.0)
    E = np.sqrt(0.3153*(1.0+zz)**3 + 0.6847)
    integ = 0.5*z*np.sum(_GLW/E, axis=-1)
    return (1.0+np.asarray(z_pref, dtype=float))*integ


def dy_dv(table, idx, rows, v):
    """Analytic derivative of each y row with respect to host velocity."""
    zcmb = table["zCMB"][idx[rows]]
    zhel = table["zHEL"][idx[rows]]
    z = (1.0 + zcmb) / (1.0 + float(v) / C_KMS) - 1.0
    if np.any(z <= 0):
        return np.full(len(rows), np.inf)
    dldz = (1.0 + zhel) / np.sqrt(0.3153*(1.0+z)**3 + 0.6847)
    dL = dl(z, zhel)
    dzdv = -(1.0 + zcmb) / (C_KMS*(1.0 + float(v)/C_KMS)**2)
    return -(5.0/np.log(10.0)) * (dldz/dL) * dzdv


def derivative_interval_bounds(table, idx, rows, vlo, vhi, parts=64):
    """Continuous derivative enclosure using I(z) in [z/E(z), z]."""
    K = 5.0 / np.log(10.0)
    zcmb = table["zCMB"][idx[rows]]
    bounds = []
    edges = np.linspace(float(vlo), float(vhi), parts + 1)
    for a, b in zip(edges[:-1], edges[1:]):
        za = (1.0 + zcmb) / (1.0 + a / C_KMS) - 1.0
        zb = (1.0 + zcmb) / (1.0 + b / C_KMS) - 1.0
        zlo = np.minimum(za, zb); zhi = np.maximum(za, zb)
        if np.any(zlo <= 0):
            return -np.inf, np.inf
        # A=(1+z)/(c+v), 1/E and 1/z are positive monotone factors.
        A_a = (1.0 + za) / (C_KMS + a)
        A_b = (1.0 + zb) / (C_KMS + b)
        A_lo = np.minimum(A_a, A_b); A_hi = np.maximum(A_a, A_b)
        E_hi = np.sqrt(0.3153*(1.0+zhi)**3 + 0.6847)
        qlo = K * A_lo / (E_hi * zhi)
        qhi = K * A_hi / zlo
        bounds.append((qlo, qhi))
    return bounds


def read_velocity(path: Path):
    out = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out[row["host"]] = {
                "v": float(row["manticore_vpec_kms"]),
                "lo": float(row["manticore_err_low_kms"]),
                "hi": float(row["manticore_err_high_kms"]),
            }
    hosts = sorted(set(MANTICORE_HOST.values()))
    if set(out) != set(hosts):
        raise ValueError("velocity table does not contain exactly the 35 mapped hosts")
    return out


def fit_for_velocity(table, C, velocity, remove_hosts=()):
    cid = table["CID"]
    cal = table["IS_CALIBRATOR"] == 1
    hf = table["USED_IN_SH0ES_HF"] == 1
    mapped = np.array([str(c) in MANTICORE_HOST for c in cid])
    keep = hf | (cal & mapped & ~np.isin(cid, np.asarray(MANTICORE_EXCLUDED_CIDS, dtype=object)))
    if remove_hosts:
        host_for_cid = np.array([MANTICORE_HOST.get(str(c), "") for c in cid], dtype=object)
        keep &= ~np.isin(host_for_cid, np.asarray(tuple(remove_hosts), dtype=object))
    idx = np.flatnonzero(keep)
    cal_mask = cal[idx]
    host_for_row = np.array([MANTICORE_HOST.get(str(c), "HF") for c in cid[idx]], dtype=object)
    z = table["zHD"][idx].copy()
    for j, i in enumerate(idx):
        if cal[i]:
            h = host_for_row[j]
            v = float(velocity[h])
            z[j] = (1.0 + table["zCMB"][i]) / (1.0 + v / C_KMS) - 1.0
    y = table["m_b_corr"][idx] - 5.0 * np.log10(dl(z, table["zHEL"][idx]))
    X = np.column_stack((np.ones(len(idx)), cal_mask.astype(float)))
    Cs = C[np.ix_(idx, idx)]
    CiX = np.linalg.solve(Cs, X)
    covb = np.linalg.inv(X.T @ CiX)
    # Explicit coefficient map for the contrast row.
    coeff = np.linalg.solve(Cs, X) @ covb[:, 1]
    beta = coeff @ y
    return {
        "delta": float(beta), "se": float(math.sqrt(covb[1, 1])),
        "coeff": coeff, "idx": idx, "cal": cal_mask,
        "host_for_row": host_for_row, "y": y, "n_rows": len(idx),
    }


def host_terms(table, C, vt, remove_hosts=()):
    central = {h: vt[h]["v"] for h in vt}
    fit = fit_for_velocity(table, C, central, remove_hosts)
    coeff, idx, cal_mask, hosts, y0 = fit["coeff"], fit["idx"], fit["cal"], fit["host_for_row"], fit["y"]
    terms = {}
    for h in sorted(vt):
        rows = np.flatnonzero((hosts == h) & cal_mask)
        if len(rows) == 0:
            continue
        def term(v):
            z = (1.0 + table["zCMB"][idx[rows]]) / (1.0 + float(v) / C_KMS) - 1.0
            if np.any(z <= 0):
                # Approaching z=0 sends y=m-5 log10(dL) to +infinity.
                # The coefficient signs determine whether this is an upper or
                # lower unbounded endpoint.  For the present host rows the
                # aggregate coefficient is positive, so report +infinity.
                sgn = np.sign(float(coeff[rows].sum())) or 1.0
                return float(np.inf * sgn)
            yy = table["m_b_corr"][idx[rows]] - 5.0 * np.log10(dl(z, table["zHEL"][idx[rows]]))
            return float(coeff[rows] @ yy)
        terms[h] = {"central": term(vt[h]["v"]),
                    "lo1": term(vt[h]["v"] - vt[h]["lo"]),
                    "hi1": term(vt[h]["v"] + vt[h]["hi"]),
                    "rows": int(len(rows)),
                    "coeff_sum": float(coeff[rows].sum()),
                    "coeff_min": float(coeff[rows].min()),
                    "coeff_max": float(coeff[rows].max())}
        # Verify monotonic endpoint behavior on a dense grid. y(v) is increasing,
        # but row coefficients can differ, so retain an explicit numerical audit.
        grid = np.linspace(vt[h]["v"] - vt[h]["lo"], vt[h]["v"] + vt[h]["hi"], 101)
        vals = np.array([term(v) for v in grid])
        terms[h]["grid_min"] = float(np.nanmin(vals)); terms[h]["grid_max"] = float(np.nanmax(vals))
        terms[h]["endpoint_covers_grid"] = bool(np.nanmin(vals) >= min(terms[h]["lo1"], terms[h]["hi1"]) - 1e-12 and
                                                   np.nanmax(vals) <= max(terms[h]["lo1"], terms[h]["hi1"]) + 1e-12)
        # Analytic derivative audit. If all derivative samples have one sign,
        # the endpoint choice is monotone on the physical interval.
        zcmb_rows = table["zCMB"][idx[rows]]
        physical_hi = float(np.min(C_KMS*zcmb_rows)) - 1e-6
        dgrid_hi = min(vt[h]["v"] + vt[h]["hi"], physical_hi)
        dgrid = np.linspace(vt[h]["v"] - vt[h]["lo"], dgrid_hi, 1001)
        deriv = np.array([float(coeff[rows] @ dy_dv(table, idx, rows, vv)) for vv in dgrid])
        terms[h]["derivative_min_mag_per_kms"] = float(np.nanmin(deriv))
        terms[h]["derivative_max_mag_per_kms"] = float(np.nanmax(deriv))
        terms[h]["derivative_one_sign"] = bool(np.nanmin(deriv) >= 0.0 or np.nanmax(deriv) <= 0.0)
        # Continuous interval certificate. The integral I(z) obeys
        # z/E(z) <= I(z) <= z on every positive-redshift subinterval.
        cert_lo = np.inf; cert_hi = -np.inf
        for qlo, qhi in derivative_interval_bounds(table, idx, rows,
                                                    vt[h]["v"] - vt[h]["lo"],
                                                    min(vt[h]["v"] + vt[h]["hi"], physical_hi), 64):
            acoef = coeff[rows]
            dlo = float(np.sum(np.where(acoef >= 0, acoef*qlo, acoef*qhi)))
            dhi = float(np.sum(np.where(acoef >= 0, acoef*qhi, acoef*qlo)))
            cert_lo = min(cert_lo, dlo); cert_hi = max(cert_hi, dhi)
        terms[h]["derivative_certificate_min_mag_per_kms"] = float(cert_lo)
        terms[h]["derivative_certificate_max_mag_per_kms"] = float(cert_hi)
        terms[h]["derivative_certificate_one_sign"] = bool(cert_lo >= 0.0 or cert_hi <= 0.0)
    # HF contribution is fixed, and host terms are additive. Use central fit to infer it.
    hf_rows = ~cal_mask
    hf_const = float(coeff[hf_rows] @ y0[hf_rows])
    return fit, terms, hf_const


def bounds_at_scale(table, vt, fit, hf_const, lam):
    # Re-evaluate each host's separable contribution at the scaled endpoints.
    idx, cal_mask, hosts, coeff = fit["idx"], fit["cal"], fit["host_for_row"], fit["coeff"]
    mins = {}; maxs = {}; witness_min = {}; witness_max = {}
    for h in sorted(vt):
        rows = np.flatnonzero((hosts == h) & cal_mask)
        if len(rows) == 0: continue
        def term(v):
            z = (1.0 + table["zCMB"][idx[rows]]) / (1.0 + float(v) / C_KMS) - 1.0
            if np.any(z <= 0):
                sgn = np.sign(float(coeff[rows].sum())) or 1.0
                return float(np.inf * sgn)
            yy = table["m_b_corr"][idx[rows]] - 5.0*np.log10(dl(z, table["zHEL"][idx[rows]]))
            return float(coeff[rows] @ yy)
        lo = vt[h]["v"] - lam*vt[h]["lo"]; hi = vt[h]["v"] + lam*vt[h]["hi"]
        a,b = term(lo), term(hi)
        if a <= b: mins[h], maxs[h] = a,b; witness_min[h], witness_max[h] = lo,hi
        else: mins[h], maxs[h] = b,a; witness_min[h], witness_max[h] = hi,lo
    low = hf_const + sum(mins.values()); high = hf_const + sum(maxs.values())
    return float(low), float(high), witness_min, witness_max


def critical_scale(table, vt, fit, hf_const, upper=100.0):
    f0 = lambda x: bounds_at_scale(table, vt, fit, hf_const, x)[0]
    low0 = f0(0.0)
    if low0 <= 0: return 0.0, bounds_at_scale(table, vt, fit, hf_const, 0.0)
    hi = 1.0
    while hi < upper and f0(hi) > 0: hi *= 2.0
    if hi >= upper and f0(upper) > 0: return None, bounds_at_scale(table, vt, fit, hf_const, upper)
    lo = 0.0
    for _ in range(60):
        mid = 0.5*(lo+hi)
        if f0(mid) > 0: lo = mid
        else: hi = mid
    return hi, bounds_at_scale(table, vt, fit, hf_const, hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--cov", type=Path, required=True)
    ap.add_argument("--velocity-table", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    table, _ = read_table(a.data); _, C = read_cov(a.cov); vt = read_velocity(a.velocity_table)
    scenarios = {"all_35_hosts": (), "omit_M101_N4424_N4536": ("M101", "N4424", "N4536")}
    result = {"schema":"pc7588-velocity-box-worst-case/1", "interval":"Manticore central plus/minus Table D1 asymmetric errors",
              "covariance":"full released Pantheon+SH0ES covariance principal submatrix, fixed",
              "redshifts":"calibrator zCMB corrected by host velocity, Hubble flow release zHD",
              "scenarios":{}, "hosts":vt}
    for name, removed in scenarios.items():
        fit, terms, hf_const = host_terms(table, C, vt, removed)
        lo, hi, wlo, whi = bounds_at_scale(table, vt, fit, hf_const, 1.0)
        crit, crit_info = critical_scale(table, vt, fit, hf_const)
        result["scenarios"][name] = {
            "removed_hosts": list(removed), "n_rows": fit["n_rows"],
            "central_delta_mag": fit["delta"], "conditional_se_mag": fit["se"],
            "box_lambda_1_lower_mag": lo,
            "box_lambda_1_upper_mag": hi if np.isfinite(hi) else None,
            "box_lambda_1_upper_unbounded": bool(not np.isfinite(hi)),
            "box_lambda_1_lower_minus_2se_mag": lo - 2*fit["se"],
            "box_lambda_1_upper_plus_2se_mag": hi + 2*fit["se"] if np.isfinite(hi) else None,
            "critical_lambda_for_lower_zero": crit,
            "lower_zero_witness_velocity_kms": crit_info[2] if crit is not None else None,
            "upper_witness_velocity_kms": whi,
            "host_terms": terms,
            "endpoint_grid_audit_all_hosts": all(x["endpoint_covers_grid"] for x in terms.values()),
            "derivative_sign_audit_all_hosts": all(x["derivative_one_sign"] for x in terms.values()),
            "derivative_interval_certificate_all_hosts": all(x["derivative_certificate_one_sign"] for x in terms.values()),
        }
    # Keep JSON strict by representing the invalid-redshift +infinity endpoint
    # as null. The scenario flag above records why the upper bound is absent.
    def finite_json(x):
        if isinstance(x, float) and not np.isfinite(x): return None
        if isinstance(x, dict): return {k: finite_json(v) for k,v in x.items()}
        if isinstance(x, list): return [finite_json(v) for v in x]
        return x
    result = finite_json(result)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    print(json.dumps({k:{kk:v for kk,v in d.items() if kk in ('central_delta_mag','conditional_se_mag','box_lambda_1_lower_mag','box_lambda_1_upper_mag','critical_lambda_for_lower_zero')} for k,d in result['scenarios'].items()}, indent=2))

if __name__ == '__main__': main()
