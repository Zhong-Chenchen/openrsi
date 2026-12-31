"""Portable mathematical and spectral checks using the bundled finite networks."""
import csv
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
REPLAY = ROOT / "replay14842"
sys.path.insert(0, str(REPLAY))
from boundary_check import boundary
from face_identity import check
from union_modes import check_contacts, spectrum, target_modes


def scalar_checks():
    for script in ("baseline_repro.py", "independent_threshold_check.py",
                   "equality_endpoint_check.py", "stationarity_pair_check.py",
                   "geometry_audit_check.py", "parity_check.py"):
        print("python -B", script, flush=True)
        subprocess.run([sys.executable, "-B", script], cwd=ROOT, check=True)


def verify_network(path, expected):
    with np.load(path, allow_pickle=False) as saved:
        points, edges = saved["points"], saved["edges"]
        modes = target_modes(len(points))
        assert np.array_equal(modes, saved["modes"])
        contacts = check_contacts(points, edges)
        faces = check(path.stem, points, edges)
        for key in ("a", "b_deg", "c", "p", "psi6", "pair_weighted_tail"):
            assert abs(faces[key]-expected[key]) < 1e-10
        assert faces["c"] == 0 and faces["max_sector_deg"] < 180
        actual = spectrum(points, edges, modes, 12)[1]
        assert max(abs(actual-saved["amplitude"])) < 1e-11
        arcs = boundary(points, edges, modes, harmonics=18)
    error = max(abs(actual-arcs))
    chi = max(abs(actual))**2/len(points)
    independent_chi = max(abs(arcs))**2/len(points)
    assert error < 1e-11 and max(chi, independent_chi) < 1e-22
    print(json.dumps({"sample": path.stem, "modes": len(modes),
                      "disk_pairs": len(contacts["disk_pairs"]), "a": faces["a"],
                      "b_deg": faces["b_deg"], "c": faces["c"], "p": faces["p"],
                      "area_max_chi": float(chi), "boundary_max_chi": float(independent_chi),
                      "max_amplitude_difference": float(error)}), flush=True)


def stored_modes():
    with (REPLAY / "union_modes.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    modes = np.array([(int(r["nx"]), int(r["ny"])) for r in rows])
    assert np.array_equal(modes, target_modes(2000))
    info = json.loads((REPLAY / "union_modes.json").read_text())
    for column, key in (("signed", "additive"), ("union", "union")):
        z = np.array([complex(float(r[column+"_real"]), float(r[column+"_imag"])) for r in rows])
        chi = abs(z)**2/2000
        assert modes[chi.argmax()].tolist() == info[key]["argmax"]
        assert abs(chi.max()/info[key]["max_chi"] - 1) < 1e-12
        print("pinned input", column, "maximum", chi.max(), "modes above 1e-12", sum(chi > 1e-12))


if __name__ == "__main__":
    print("PC-1335 local author checks. Expert review V6.")
    scalar_checks()
    stored_modes()
    rows = [json.loads(line) for line in (REPLAY / "face_identity.jsonl").read_text().splitlines()]
    assert len(rows) == 38 and max(row["identity_error"] for row in rows) < 1e-10
    for row in rows[-7:]:
        verify_network(REPLAY / (row["label"]+".npz"), row)
    print("PASS. Old coordinates require the pinned download to rerun their integrals.")
