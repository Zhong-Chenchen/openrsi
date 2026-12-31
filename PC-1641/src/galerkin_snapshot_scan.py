"""Compare stationary and corrected Gram expressions at each saved snapshot."""

import json
from pathlib import Path

import numpy as np


def scan(path):
    with np.load(path, allow_pickle=False) as archive:
        first = np.flatnonzero(np.isclose(archive["t"], 100, rtol=0, atol=1e-10)).item()
        times = archive["t"][first:]
        extra = archive["extra"][first:]
        count = len(archive["cutoffs"])
        table = archive["table"][first:, count:]
        pair = archive["pair"][first:, count:]
        q = archive["q"].item()
        cutoffs = archive["cutoffs"]
        A = 6*q*extra[:, 0]
        d0 = extra[:, 2]/A
        xi = d0-1
        B, S = table[:, :, 3], table[:, :, 5]
        c = pair[:, :, 1]/q
        r = pair[:, :, 0]/extra[:, 0, None]
        d = pair[:, :, 2]/(q*extra[:, 0, None])
        e = 2*(1-c-r+d)
        lam = pair[:, :, 3]/A[:, None]
        s, b = 2*S[:, :, 4]/A[:, None], 3*B[:, :, 4]/A[:, None]
        ell_s = (S[:, :, 1]-S[:, :, 4]+S[:, :, 2])/A[:, None]
        ell_b = (B[:, :, 1]-B[:, :, 4]+B[:, :, 2])/A[:, None]
        uncorrected = (1+lam)*(e+2*s-b) - (1-c+lam-r+s)**2
        corrected = ((d0[:, None]+lam)*(e+2*s-b+xi[:, None]+4*ell_s-3*ell_b)
                     - (1-c+lam-r+s+xi[:, None]+2*ell_s)**2)
        if np.min(corrected) < -1e-10:
            raise ArithmeticError("A corrected Gram slack is negative")
        i, j = np.unravel_index(np.argmin(uncorrected), uncorrected.shape)
        return {"frames": len(times), "widths": count,
                "negative_uncorrected_count": int(np.count_nonzero(uncorrected < -1e-10)),
                "comparison_count": int(uncorrected.size),
                "minimum_uncorrected": float(uncorrected[i, j]),
                "minimum_uncorrected_time": float(times[i]),
                "minimum_uncorrected_K": float(cutoffs[j]),
                "corrected_at_that_point": float(corrected[i, j]),
                "minimum_corrected": float(np.min(corrected))}


def main():
    runs = {name: scan(Path(".private/dns") / f"{name}_diag.npz")
            for name in ("base", "fine60", "halfdt")}
    output = {"start": 100.0, "end": 600.0,
              "meaning": "snapshot algebra, not a test of stationary ensemble averages",
              "runs": runs}
    Path("results/galerkin_snapshot_scan.json").write_text(json.dumps(output, indent=2)+"\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
