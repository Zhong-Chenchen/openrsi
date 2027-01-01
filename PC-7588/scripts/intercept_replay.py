#!/usr/bin/env python3
"""Independent Pantheon+ intercept replay and exploratory stress tests.

The script only uses the public Pantheon+SH0ES table and its published full
covariance. It fits two intercepts (calibrator host and SH0ES Hubble flow)
with GLS, retaining the row ordering of the covariance file. Optional
selection and velocity calculations are sensitivity checks: their parameters
are supplied externally and are never fitted to the intercept difference.

Example (from a standalone package directory):
  python3 scripts/intercept_replay.py \
    --data inputs/Pantheon+SH0ES.dat \
    --cov inputs/Pantheon+SH0ES_STAT+SYS.cov \
    --out results/intercept_replay.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
import time
from pathlib import Path

import numpy as np

DATA_URL = "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES.dat"
COV_URL = "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES_STAT%2BSYS.cov"
DATA_SHA256 = "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8"
COV_SHA256 = "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc"
C_KMS = 299792.458

# Table D1 of Stiskalek et al. (arXiv:2509.09665), central Manticore-Local
# line-of-sight velocities (km/s), matched to Pantheon+ CIDs by the published
# equatorial sky positions transformed with the IAU J2000 rotation.  Repeated
# CIDs from multiple surveys share the same host velocity.  This map is a
# descriptive external re-evaluation; the paper's posterior already includes
# its own selection prior, so it is not combined with the selection stress
# correction below.
MANTICORE_VPEC = {
    "2011fe": -81.0, "2006D": 155.0, "2005W": 147.0, "2009ig": 29.0,
    "2002fk": -180.0, "2012fr": -17.0, "2001el": -46.0,
    "2021pit": -46.0, "2005df": -93.0, "2005df_ANU": -93.0,
    "2015F": 166.0, "2018gv": 25.0, "2001bg": -191.0,
    "1995al": -355.0, "2008fv_comb": -294.0, "2021hpr": -294.0,
    "2019np": -430.0, "1994ae": -353.0, "2012ht": -205.0,
    "1997bq": -294.0,
    "ASASSN-15so": -313.0, "2011by": -465.0, "1998aq": -453.0,
    "2007sr": 340.0, "2012cg": 452.0, "1981B": 646.0,
    "1999cp": 28.0,
    "1990N": -414.0, "1997bp": 207.0, "2002cr": 28.0,
    "2007af": 142.0, "2013aa": 351.0, "2017cbv": 351.0,
    "2009Y": 150.0, "2017erp": 175.0, "2005cf": 1.0,
    "2013dy": -375.0, "2006bh": 79.0, "1998dh": -18.0,
    "2002dp": 75.0, "2003du": -446.0,
}
# Physical-host labels corresponding to the velocity map.  This is deliberately
# explicit so a clean replay does not depend on the parent repository's notes.
MANTICORE_HOST = {
    "2011fe": "M101", "2006D": "M1337", "2005W": "N0691", "2009ig": "N1015",
    "2002fk": "N1309", "2012fr": "N1365", "2001el": "N1448", "2021pit": "N1448",
    "2005df": "N1559", "2005df_ANU": "N1559", "2015F": "N2442", "2018gv": "N2525",
    "2001bg": "N2608", "1995al": "N3021", "2008fv_comb": "N3147", "2021hpr": "N3147",
    "1997bq": "N3147", "2019np": "N3254", "1994ae": "N3370", "2012ht": "N3447",
    "ASASSN-15so": "N3583", "2011by": "N3972", "1998aq": "N3982", "2007sr": "N4038",
    "2012cg": "N4424", "1981B": "N4536", "1990N": "N4639", "1997bp": "N4680",
    "1999cp": "N5468", "2002cr": "N5468", "2007af": "N5584", "2013aa": "N5643",
    "2017cbv": "N5643", "2009Y": "N5728", "2017erp": "N5861", "2005cf": "N5917",
    "2013dy": "N7250", "2006bh": "N7329", "1998dh": "N7541", "2002dp": "N7678",
    "2003du": "U9391",
}
MANTICORE_EXCLUDED_CIDS = ("1999dq", "2007A")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _is_number(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def read_table(path: Path):
    """Read the release without pandas so a clean package has no extra deps."""
    with path.open("r", encoding="utf-8") as f:
        header = f.readline().split()
        rows = [[float(x) if _is_number(x) else x for x in line.split()]
                for line in f if line.strip()]
    out = {h: [] for h in header}
    for row in rows:
        if len(row) != len(header):
            raise ValueError(f"bad table row length {len(row)} != {len(header)}")
        for h, v in zip(header, row):
            out[h].append(v)
    for h in header:
        out[h] = np.asarray(out[h], dtype=object if h == "CID" else float)
    return out, header


def read_cov(path: Path):
    # np.fromstring is faster and less memory hungry than np.loadtxt here.
    raw = np.fromstring(path.read_text(encoding="utf-8"), sep=" ")
    if raw.size < 2:
        raise ValueError("empty covariance")
    n = int(round(float(raw[0])))
    if raw.size != 1 + n * n:
        raise ValueError(f"covariance has {raw.size-1} entries, expected {n*n}")
    C = raw[1:].reshape(n, n)
    # The release has round-off asymmetry up to 3e-8; use the documented
    # symmetric average. It remains positive definite.
    return n, (C + C.T) * 0.5


def dl_flat_lcdm(z, z_prefactor=None, omega_m=0.3153):
    """Dimensionless luminosity distance (c/H0 units), Gauss-Legendre 64."""
    z = np.asarray(z, dtype=float)
    if np.any(z <= 0):
        raise ValueError("redshifts must be positive")
    x, w = np.polynomial.legendre.leggauss(64)
    zz = 0.5 * z[:, None] * (x[None, :] + 1.0)
    E = np.sqrt(omega_m * (1.0 + zz) ** 3 + 1.0 - omega_m)
    integ = 0.5 * z * np.sum(w[None, :] / E, axis=1)
    if z_prefactor is None:
        z_prefactor = z
    return (1.0 + np.asarray(z_prefactor, dtype=float)) * integ


def _solve_gls(y, X, C):
    # Cholesky is unnecessary for 354 rows; solve preserves the covariance
    # convention and avoids explicitly forming C^{-1}.
    CiX = np.linalg.solve(C, X)
    Ciy = np.linalg.solve(C, y)
    fisher = X.T @ CiX
    covb = np.linalg.inv(fisher)
    b = covb @ (X.T @ Ciy)
    return b, covb


def _subset(table, C, z_mode="zHD", row_mode="all", vshift=0.0,
           remove_cids=(), matched_only=False,
           one_per_host=False):
    cid = table["CID"]
    cal = table["IS_CALIBRATOR"] == 1
    hf = table["USED_IN_SH0ES_HF"] == 1
    keep = cal | hf
    if row_mode == "one_per_cid":
        first = np.zeros(len(cid), dtype=bool)
        seen = set()
        for i, c in enumerate(cid):
            if keep[i] and c not in seen:
                first[i] = True
                seen.add(c)
        keep &= first
    if remove_cids:
        keep &= ~np.isin(cid, np.asarray(tuple(remove_cids), dtype=object))
    if matched_only:
        keep &= ~np.isin(cid, np.asarray(MANTICORE_EXCLUDED_CIDS, dtype=object))
    if one_per_host:
        # Table D1 has one host-level velocity per physical host.  Select the
        # first release row (the deterministic file order) for each mapped
        # calibrator host, retaining all Hubble-flow rows.  This is a baseline
        # for host-level identifiability, not a weighted re-analysis of the
        # discarded light curves.
        first = np.zeros(len(cid), dtype=bool)
        seen_hosts = set()
        for i, c in enumerate(cid):
            if not keep[i]:
                continue
            if cal[i]:
                host = MANTICORE_HOST.get(str(c))
                if host is None:
                    continue
                if host in seen_hosts:
                    continue
                seen_hosts.add(host)
            first[i] = True
        keep &= first
    idx = np.flatnonzero(keep)
    if idx.size == 0:
        raise ValueError("empty selected sample")
    external_unmapped = []
    if z_mode in ("zManticore", "zManticore_hf_zHD"):
        # Legacy zManticore also changed the HF redshift to zCMB. Retain it
        # solely as a clearly labelled sensitivity calculation. The matched
        # comparison keeps every HF row on its published zHD.
        z = (table["zCMB"][idx].copy() if z_mode == "zManticore"
             else table["zHD"][idx].copy())
        for j, i in enumerate(idx):
            c = str(cid[i])
            if cal[i] and c in MANTICORE_VPEC:
                # Dong et al. Eq. (8), using the paper's nonrelativistic
                # peculiar-velocity redshift composition.
                z[j] = (1.0 + table["zCMB"][i]) / (1.0 + MANTICORE_VPEC[c] / C_KMS) - 1.0
            elif cal[i]:
                external_unmapped.append(c)
    else:
        z = table[z_mode][idx].copy()
    if vshift:
        z[cal[idx]] = np.maximum(
            (1.0 + z[cal[idx]]) / (1.0 + float(vshift) / C_KMS) - 1.0, 1e-8)
    # Pantheon convention (Dong et al. Eq. 6): integrate to zHD (or the
    # externally corrected counterpart) but use the observed heliocentric
    # prefactor (1+zHEL). At these redshifts the distinction is small but
    # retaining it avoids silently changing the published luminosity distance.
    z_pref = table["zHEL"][idx]
    y = table["m_b_corr"][idx] - 5.0 * np.log10(dl_flat_lcdm(z, z_pref))
    group = cal[idx].astype(float)
    X = np.column_stack((np.ones(idx.size), group))
    Cs = C[np.ix_(idx, idx)].copy()
    b, covb = _solve_gls(y, X, Cs)
    return {
        "n_rows": int(idx.size),
        "n_cal_rows": int(cal[idx].sum()),
        "n_hf_rows": int((~cal[idx]).sum()),
        "n_cal_cid": int(len(set(cid[idx][cal[idx]]))),
        "n_hf_cid": int(len(set(cid[idx][~cal[idx]]))),
        "beta_hf": float(b[0]),
        "delta_cal_minus_hf": float(b[1]),
        "sigma_delta": float(math.sqrt(covb[1, 1])),
        "z_mode": z_mode,
        "row_mode": row_mode,
        "matched_only": bool(matched_only),
        "one_per_host": bool(one_per_host),
        "vshift_kms_cal": float(vshift),
        "external_vpec_unmapped_cal_cids": sorted(set(external_unmapped)),
        "cal_cids": sorted(set(str(x) for x in cid[idx][cal[idx]])),
    }


def _jackknife(table, C, base):
    cids = base["cal_cids"]
    rows = []
    for c in cids:
        try:
            r = _subset(table, C, z_mode="zHD", row_mode="all", remove_cids=(c,))
            rows.append({"CID": c, "delta": r["delta_cal_minus_hf"],
                         "change": r["delta_cal_minus_hf"] - base["delta_cal_minus_hf"]})
        except Exception as e:
            rows.append({"CID": c, "error": repr(e)})
    rows = [r for r in rows if "change" in r]
    rows.sort(key=lambda r: abs(r["change"]), reverse=True)
    top3 = tuple(r["CID"] for r in rows[:3])
    try:
        leave3 = _subset(table, C, z_mode="zHD", row_mode="all", remove_cids=top3)
    except Exception as e:
        leave3 = {"error": repr(e)}
    return {"ranked": rows, "top3": list(top3), "leave_top3": leave3}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--cov", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seed", type=int, default=7588)
    args = ap.parse_args()
    t0 = time.time()
    np.random.seed(args.seed)
    table, _ = read_table(args.data)
    n, C = read_cov(args.cov)
    if n != len(table["CID"]):
        raise ValueError(f"table rows {len(table['CID'])} != covariance n {n}")
    fid = _subset(table, C, z_mode="zHD", row_mode="all")
    diagnostics = {
        "zHD_fullcov_all_rows": fid,
        "matched35_zHD_same_HF": _subset(
            table, C, z_mode="zHD", row_mode="all", matched_only=True),
        "matched35_Manticore_HF_zHD": _subset(
            table, C, z_mode="zManticore_hf_zHD", row_mode="all", matched_only=True),
        "one_per_host_zHD_same_HF": _subset(
            table, C, z_mode="zHD", row_mode="all", matched_only=True, one_per_host=True),
        "one_per_host_Manticore_HF_zHD": _subset(
            table, C, z_mode="zManticore_hf_zHD", row_mode="all", matched_only=True, one_per_host=True),
        "zCMB_fullcov_all_rows": _subset(table, C, z_mode="zCMB", row_mode="all"),
        "zManticore_fullcov_all_rows": _subset(table, C, z_mode="zManticore", row_mode="all"),
        "zManticore_matched35_fullcov_all_rows": _subset(
            table, C, z_mode="zManticore", row_mode="all", matched_only=True),
        "zManticore_one_per_D1_host_cal_all_HF": _subset(
            table, C, z_mode="zManticore", row_mode="all", matched_only=True,
            one_per_host=True),
        "zHEL_fullcov_all_rows": _subset(table, C, z_mode="zHEL", row_mode="all"),
        "zHD_fullcov_one_row_per_cid": _subset(table, C, z_mode="zHD", row_mode="one_per_cid"),
        "zHD_diagcov_all_rows": None,
        "velocity_shift_tests": [],
        "retired_explorations": "Per-row independent velocity noise and the early truncated-magnitude calculation are preserved in historical files; neither is a validated hierarchical selection analysis.",
    }
    D = np.diag(np.diag(C))
    diagnostics["zHD_diagcov_all_rows"] = _subset(table, D, z_mode="zHD", row_mode="all")
    for shift in (-300.0, -150.0, 0.0, 150.0, 300.0):
        diagnostics["velocity_shift_tests"].append(_subset(
            table, C, z_mode="zCMB", row_mode="all", vshift=shift))
    diagnostics["jackknife"] = _jackknife(table, C, fid)
    diagnostics["manticore_leaveout_three_hosts"] = _subset(
        table, C, z_mode="zManticore", row_mode="all", matched_only=True,
        remove_cids=("2012cg", "1981B", "2011fe"))
    diagnostics["manticore_leaveout_three_hosts_HF_zHD"] = _subset(
        table, C, z_mode="zManticore_hf_zHD", row_mode="all", matched_only=True,
        remove_cids=("2012cg", "1981B", "2011fe"))
    out = {
        "schema": "pc7588-intercept-replay/1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seed": args.seed,
        "runtime_seconds": time.time() - t0,
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "cosmology": {"flat_LCDM_omega_m": 0.3153,
                      "distance_convention": "(1+zHEL) times integral to integration redshift"},
        "data": {"path": str(args.data), "sha256": sha256(args.data), "url": DATA_URL,
                 "expected_sha256": DATA_SHA256, "rows": len(table["CID"])},
        "covariance": {"path": str(args.cov), "sha256": sha256(args.cov), "url": COV_URL,
                       "expected_sha256": COV_SHA256, "n": n,
                       "symmetrization": "(C+C.T)/2"},
        "counts": {"table_rows": int(len(table["CID"])),
                   "unique_cid": int(len(set(table["CID"]))),
                   "cal_rows": int((table["IS_CALIBRATOR"] == 1).sum()),
                   "cal_cid": int(len(set(table["CID"][table["IS_CALIBRATOR"] == 1]))),
                   "hf_rows": int((table["USED_IN_SH0ES_HF"] == 1).sum()),
                   "hf_cid": int(len(set(table["CID"][table["USED_IN_SH0ES_HF"] == 1])))},
        "diagnostics": diagnostics,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2, sort_keys=True) + chr(10), encoding="utf-8")
    host_out = {
        "schema": "pc7588-one-per-D1-host/1",
        "rule": "Exclude the two Table-D1-excluded CIDs; retain all HF rows; for calibrators select the first release row per explicit Table-D1 host map in MANTICORE_HOST. No reweighting or intercept-tuned host choice.",
        "source_result": str(args.out),
        "baseline": diagnostics["one_per_host_Manticore_HF_zHD"],
    }
    args.out.with_name("one_per_host_baseline.json").write_text(
        json.dumps(host_out, indent=2, sort_keys=True) + chr(10), encoding="utf-8")
    print(json.dumps({"out": str(args.out), "fid_delta": fid["delta_cal_minus_hf"],
                      "fid_sigma": fid["sigma_delta"], "jackknife_top3": diagnostics["jackknife"]["top3"]},
                     sort_keys=True))


if __name__ == "__main__":
    main()
