#!/usr/bin/env python3
"""Inspect released covariance entries without assuming a velocity decomposition.

Run in a standalone package: python3 -B scripts/audit_covariance_scope.py --source-dir inputs
Read-only; covariance indices below are zero-based data-row indices, excluding
the table header and the covariance's first dimension line.
"""

from collections import Counter
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, default=Path("inputs"))
    source = parser.parse_args().source_dir
    table = source / "Pantheon+SH0ES.dat"
    with table.open(encoding="utf-8") as f:
        names = f.readline().split()
        rows = [dict(zip(names, line.split())) for line in f if line.strip()]
    n = len(rows)
    wanted_cids = {"2011fe", "1999dq", "1999cp", "2002cr", "2009cz"}
    positions = {cid: [i for i, row in enumerate(rows) if row["CID"] == cid]
                 for cid in wanted_cids}
    checks = [("2011fe 51/56", positions["2011fe"][0], positions["2011fe"][1]),
              ("1999cp/2002cr", positions["1999cp"][0], positions["2002cr"][0]),
              ("2009cz 56/5", positions["2009cz"][0], positions["2009cz"][1])]
    entries = {i * n + i for i in range(n)}
    entries.update(i * n + j for _, i, j in checks)
    matrices = {}
    hashes = {table.name: digest(table)}
    for variant in ("STATONLY", "STAT+SYS"):
        path = source / f"Pantheon+SH0ES_{variant}.cov"
        hashes[path.name] = digest(path)
        with path.open("rb") as f:
            if int(f.readline()) != n:
                raise ValueError(f"{path}: table/covariance dimension mismatch")
            found = {}
            for k, line in enumerate(f):
                if k in entries:
                    found[k] = float(line)
        if k + 1 != n * n or set(found) != entries:
            raise ValueError(f"{path}: unexpected number of covariance entries")
        matrices[variant] = found

    result = {"dimension": n, "sha256": hashes, "counts": {}, "examples": {}, "pairs": {}}
    groups = {
        "all_calibrators": [i for i, r in enumerate(rows) if r["IS_CALIBRATOR"] == "1"],
        "matched_35_hosts": [i for i, r in enumerate(rows)
                             if r["IS_CALIBRATOR"] == "1" and r["CID"] not in {"1999dq", "2007A"}],
        "SH0ES_hubble_flow": [i for i, r in enumerate(rows) if r["USED_IN_SH0ES_HF"] == "1"],
    }
    for group, ix in groups.items():
        vals = [float(rows[i]["m_b_corr_err_VPEC"]) ** 2 - matrices["STAT+SYS"][i*n+i] for i in ix]
        result["counts"][group] = {
            "rows": len(ix),
            "vpec_column_squared_exceeds_full_diagonal": sum(v > 0 for v in vals),
            "max_excess_mag2": max(vals),
        }
    for cid in sorted(wanted_cids):
        result["examples"][cid] = [{
            "data_row_1based": i+1, "file_line_1based": i+2,
            "IDSURVEY": rows[i]["IDSURVEY"], "zCMB": float(rows[i]["zCMB"]),
            "RA_deg": float(rows[i]["RA"]), "DEC_deg": float(rows[i]["DEC"]),
            "VPECERR_km_s": float(rows[i]["VPECERR"]),
            "vpec_mag_err": float(rows[i]["m_b_corr_err_VPEC"]),
            "vpec_mag_err_squared": float(rows[i]["m_b_corr_err_VPEC"])**2,
            "plot_diag_squared": float(rows[i]["m_b_corr_err_DIAG"])**2,
            "stat_cov_diag": matrices["STATONLY"][i*n+i],
            "full_cov_diag": matrices["STAT+SYS"][i*n+i],
        } for i in positions[cid]]
    for label, i, j in checks:
        result["pairs"][label] = {
            "data_rows_1based": [i+1, j+1],
            "stat_cov": matrices["STATONLY"][i*n+j],
            "full_cov": matrices["STAT+SYS"][i*n+j],
            "vpec_mag_err_product": float(rows[i]["m_b_corr_err_VPEC"]) * float(rows[j]["m_b_corr_err_VPEC"]),
        }
    i, j = positions["1999dq"][0], positions["1999cp"][0]
    ra1, dec1, ra2, dec2 = map(math.radians, [float(rows[i]["RA"]), float(rows[i]["DEC"]),
                                              float(rows[j]["RA"]), float(rows[j]["DEC"])])
    result["1999dq_to_1999cp_angular_separation_deg"] = math.degrees(math.acos(
        math.sin(dec1)*math.sin(dec2) + math.cos(dec1)*math.cos(dec2)*math.cos(ra1-ra2)))
    result["VPECERR_value_counts"] = dict(Counter(r["VPECERR"] for r in rows))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
