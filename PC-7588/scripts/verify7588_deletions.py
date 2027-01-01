"""Audit all one-, two- and three-host omissions in the fixed-covariance GLS contrast.

Run with --data, --cov and --out. The speedup uses a Schur complement of
the precision matrix. Direct fits of principal covariance submatrices check
all extreme and named triples. No external project imports are required.
"""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.linalg import cho_factor, cho_solve, solve_triangular

C = 299792.458
FIXED = ("M101", "N4424", "N4536")
# Stiskalek et al., arXiv:2509.09665v3, Table D1. Both velocity columns
# condition on the paper's SN-magnitude selection model. Units km/s.
# Host, cz_CMB, Manticore-Local central, C15 central.
TABLE = """M101 366 -81 -14
M1337 2896 155 105
N0691 2581 147 191
N1015 2401 29 -2
N1309 2003 -180 -155
N1365 1379 -17 -46
N1448 1097 -46 -50
N1559 1304 -93 -76
N2442 1544 166 140
N2525 1787 25 -65
N2608 2386 -191 -298
N3021 1775 -355 -394
N3147 2977 -294 -319
N3254 1649 -430 -405
N3370 1619 -353 -329
N3447 1394 -205 -296
N3583 2317 -313 -403
N3972 1106 -465 -364
N3982 1106 -453 -359
N4038 1979 340 350
N4424 767 452 401
N4536 1049 646 467
N4639 1385 -414 -182
N4680 2791 207 169
N5468 2992 28 -30
N5584 1904 142 22
N5643 1433 351 451
N5728 3148 150 121
N5861 2179 175 51
N5917 2108 1 -55
N7250 878 -375 -398
N7329 3124 79 11
N7541 2305 -18 -70
N7678 3145 75 88
U9391 1991 -446 -385"""
HOSTS = {name: tuple(map(int, x)) for name, *x in map(str.split, TABLE.splitlines())}
SERIES = ["zHD", "Manticore_HF_zHD", "Manticore_HF_zCMB", "C15_HF_zHD",
          "Manticore_HF_zHD_swap", "Manticore_D1_cz_HF_zHD"]


def host_label(cid, z):
    if cid in ("1999dq", "2007A"):
        assert z*C > 3500
        return None
    # The shared Cepheid distance and sky position identify these two
    # events even though their individual release redshifts differ.
    if cid in ("2001el", "2021hpr"):
        return {"2001el": "N1448", "2021hpr": "N3147"}[cid]
    matches = [key for key, (cz, *_) in HOSTS.items() if abs(cz - z*C) < 2.]
    if len(matches) == 1:
        return matches[0]
    assert set(matches) == {"N3972", "N3982"}
    return {"2011by": "N3972", "1998aq": "N3982"}[cid]


def inv_e(z):
    return (0.3153*(1+z)**3 + 0.6847)**(-.5)


def magnitude(row, z):
    assert z > 0
    integral = quad(inv_e, 0., z, epsabs=1.e-14)[0]
    return float(row["m_b_corr"]) - 5*np.log10((1+float(row["zHEL"]))*integral)


def read(data, cov):
    assert hashlib.sha256(data.read_bytes()).hexdigest() == "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8"
    assert hashlib.sha256(cov.read_bytes()).hexdigest() == "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc"
    with data.open() as f:
        cols = f.readline().split()
        table = [dict(zip(cols, line.split(), strict=True)) for line in f if line.strip()]
    by_cid = {r["CID"]: r for r in table}
    for a, b in [("2001el", "2021pit"), ("2021hpr", "1997bq")]:
        x, y = by_cid[a], by_cid[b]
        assert x["CEPH_DIST"] == y["CEPH_DIST"]
        ra, dec = np.radians([[float(t["RA"]), float(t["DEC"])] for t in (x, y)]).T
        cos_sep = np.sin(dec).prod() + np.cos(dec).prod()*np.cos(ra[1]-ra[0])
        assert cos_sep > np.cos(np.radians(.05))
    n = len(table)
    matrix = np.fromfile(cov, dtype=float, sep=" ")
    assert matrix[0] == n == 1701
    matrix = matrix[1:].reshape(n, n)
    idx, labels, rows, cids = [], [], [], {}
    for i, row in enumerate(table):
        z, zcmb = float(row["zHD"]), float(row["zCMB"])
        if row["IS_CALIBRATOR"] == "1":
            name = host_label(row["CID"], zcmb)
            if not name:
                continue
            cids.setdefault(name, set()).add(row["CID"])
            cz, v, c15 = HOSTS[name]
            other = {"N3972": "N3982", "N3982": "N3972"}.get(name, name)
            def correct(vel, base=zcmb):
                return (1.+base)/(1.+vel/C)-1.
            zs = [z, correct(v), correct(v), correct(c15), correct(HOSTS[other][1]), correct(v, cz/C)]
        elif row["USED_IN_SH0ES_HF"] == "1":
            name = "HF"
            zs = [z, z, zcmb, z, z, z]
        else:
            continue
        idx.append(i)
        labels.append(name)
        rows.append([float(name == "HF"), float(name != "HF")] + [magnitude(row, x) for x in zs])
    assert set(cids) == set(HOSTS) and len(idx) == 350 and labels.count("HF") == 277
    sub = matrix[np.ix_(idx, idx)]
    return (sub+sub.T)/2, np.array(rows), np.array(labels), {k: sorted(v) for k, v in cids.items()}


def estimate(normal):
    weight = np.linalg.solve(normal[:2, :2], [-1., 1.])
    return weight @ normal[:2, 2:], np.sqrt(weight[1]-weight[0])


def direct(cov, matrix, labels, removed):
    keep = ~np.isin(labels, removed)
    whitened = solve_triangular(np.linalg.cholesky(cov[np.ix_(keep, keep)]), matrix[keep], lower=True)
    x, y = whitened[:, :2], whitened[:, 2:]
    q, r = np.linalg.qr(x, mode="reduced")
    a = np.linalg.solve(r.T, [-1., 1.])
    return a @ (q.T @ y), np.linalg.norm(a)


def calculate(data, cov, out):
    covariance, matrix, labels, cids = read(data, cov)
    precision = cho_solve(cho_factor(covariance), np.eye(len(labels)))
    pm = precision @ matrix
    normal = matrix.T @ pm
    result = dict(hosts=cids, order=SERIES, summary={})
    out.mkdir(parents=True, exist_ok=True)
    trials = {}
    with (out/"deletions.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["removed", "removed_rows", "sigma_mag", *SERIES])
        for size in range(4):
            level = {}
            for group in itertools.combinations(sorted(HOSTS), size):
                k = np.nonzero(np.isin(labels, group))[0]
                updated = normal
                if size:
                    updated = normal - pm[k].T @ np.linalg.solve(precision[np.ix_(k, k)], pm[k])
                delta, err = estimate(updated)
                level[group] = delta, err
                writer.writerow([" ".join(group), len(k), f"{err:.11f}", *[f"{x:.11f}" for x in delta]])
            trials.update(level)
            entries = list(level)
            report = dict(n=len(level), scenarios={})
            for j, name in enumerate(SERIES):
                values = np.array([level[g][0][j] for g in entries])
                z = np.array([level[g][0][j]/level[g][1] for g in entries])
                s = dict(min=float(values.min()), max=float(values.max()),
                         low=entries[values.argmin()], high=entries[values.argmax()],
                         min_z=float(z.min()), max_z=float(z.max()), min_abs_z=float(abs(z).min()),
                         below_2sd=int((abs(z) < 2).sum()), nonpositive=int((values <= 0).sum()))
                below = [set(entries[i]) for i in np.flatnonzero(abs(z) < 2)]
                s["in_every_below_2sd_set"] = sorted(set.intersection(*below)) if below else []
                s["below_2sd_host_counts"] = {h: sum(h in g for g in below) for h in sorted(HOSTS)}
                if size == 3:
                    pos = entries.index(FIXED)
                    s.update(fixed=float(values[pos]), fixed_z=float(z[pos]),
                             delta_rank=1+int((values < values[pos]).sum()),
                             abs_z_rank=1+int((abs(z) < abs(z[pos])).sum()))
                report["scenarios"][name] = s
            result["summary"][str(size)] = report
    checks = {(), FIXED}
    for state in result["summary"].values():
        for item in state["scenarios"].values():
            checks.update([item["low"], item["high"]])
    max_diff = 0.
    for group in sorted(checks):
        d, se = direct(covariance, matrix, labels, group)
        values, error = trials[group]
        max_diff = max(max_diff, max(abs(d-values)), abs(se-error))
    assert max_diff < 1.e-10
    assert abs(trials[()][0][2] - .107655593) < 2.e-8
    assert abs(trials[FIXED][0][2] - .038442538) < 2.e-8
    result.update(n_direct=len(checks), max_abs_error=max_diff,
                  se_full=trials[()][1], se_fixed=trials[FIXED][1])
    (out/"summary.json").write_text(json.dumps(result, indent=2)+"\n")
    print("Number of direct checks", len(checks), "maximum difference", max_diff)
    for j, name in enumerate(SERIES):
        triple = result["summary"]["3"]["scenarios"][name]
        print(name, "full", trials[()][0][j], "fixed", trials[FIXED][0][j],
              "below 2", triple["below_2sd"], "required", triple["in_every_below_2sd_set"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("data", "cov", "out"):
        p.add_argument("--"+key, type=Path, required=True)
    a = p.parse_args()
    calculate(a.data, a.cov, a.out)
