"""Independent checks for the projection-corrected finite-window analysis."""

from collections import defaultdict
from io import BytesIO
import json
import math
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from budgets import Budgets
from galerkin_tradeoff import calculate, squared_field_moments


def direct_square(field, width):
    square = defaultdict(complex)
    for (px, py), first in field.items():
        for (qx, qy), second in field.items():
            square[(px+qx, py+qy)] += first*second
    return sum(abs(value)**2 * math.exp(-(x*x+y*y)/(2*width**2))
               for (x, y), value in square.items())


def bisection_bound(row, global_values):
    r, c = row["r"], row["c"]
    xi = global_values["xi"]
    d0 = global_values["D0_over_A"]
    ell_s, ell_b = row["ell_S"], row["ell_B"]
    e, f = row["e"], row["F_B"]
    w = (1-r)**2 * min(1, math.e * math.log(1/r)/2)
    kappa = f/(2*w)
    effective = e+xi+4*ell_s-3*ell_b
    target = max(0.0, r-(1-c)-xi-2*ell_s+2*effective/7)
    h = kappa+2/7

    def function(z):
        return h*z + math.sqrt(z*(d0+kappa*z))

    low, high = 0.0, 1.0
    while function(high) < target:
        high *= 2
    for _ in range(100):
        mid = (low+high)/2
        if function(mid) < target:
            low = mid
        else:
            high = mid
    return max(0.0, ((low+high)/2-effective)/7)


def synthetic():
    radius = 4
    cutoffs = np.array([2.0, 3.0, 4.0])
    modes = {(1, 0): 0.25-0.10j, (-2, 1): -0.18+0.17j,
             (0, 3): -0.32j, (2, 2): -0.22+0.14j, (4, 0): -0.1+0.12j}
    modes.update({(-x, -y): value.conjugate() for (x, y), value in modes.items()})
    field = np.zeros((2*radius+1, 2*radius+1), dtype=complex)
    for (x, y), value in modes.items():
        field[radius+x, radius+y] = value
    # The second field is a distinct real field, not an assumed stationary sample.
    fields = np.stack([field, field*0.73])
    ops = Budgets(radius, nu=0.05, alpha=0.12, q=1.7,
                  kmin=1.8, kmax=2.3, cutoffs=cutoffs)
    data = [ops.evaluate(sample) for sample in fields]
    table, pair, extra = [np.stack([sample[i] for sample in data]) for i in range(3)]
    diag = {"M": np.asarray(radius), "t": np.array([0.0, 1.0]),
            "cutoffs": cutoffs, "table": table}
    with tempfile.TemporaryDirectory(prefix="pc1641-fixture-") as directory:
        path = Path(directory) / "sample.npz"
        data_stream = BytesIO()
        np.lib.format.write_array(data_stream, fields, version=(2, 0), allow_pickle=False)
        with ZipFile(path, "w") as archive:
            archive.writestr("w.npy", data_stream.getvalue())
        large, grid, error = squared_field_moments(path, diag, 0)
    direct = np.array([[direct_square(modes, K) for K in cutoffs],
                       [direct_square({k: .73*v for k, v in modes.items()}, K)
                        for K in cutoffs]])
    difference = float(np.max(np.abs(large-direct)))
    assert difference < 1e-12 and error < 1e-12
    count = len(cutoffs)
    summary = calculate(extra.mean(axis=0), pair[:, count:].mean(axis=0),
                        table[:, count:].mean(axis=0), large.mean(axis=0),
                        q=1.7, cutoffs=cutoffs)
    slack_changes = []
    for row in summary["rows"]:
        assert abs(bisection_bound(row, summary)-row["bound_over_A"]) < 1e-12
        slack_changes.append(abs(row["gram_slack_corrected"]-row["gram_slack_uncorrected"]))
    assert max(slack_changes) > 0.01
    return {"grid": grid, "direct_convolution_max_error": difference,
            "old_B_max_error": error, "max_correction_to_gram": max(slack_changes)}


def stationary_ou():
    # Unit-variance OU shear with q=M=1, alpha=0, nu=1/2, G(1)=1/2.
    # The random sinusoidal field has Gaussian fourth moments.
    extra = np.array([1.0, 3.0, 6.0, 0.0, 0.0, 0.5, 0.5])
    pair = np.array([[0.5, 0.5, 17/32, 3/8]])
    table = np.zeros((1, 6, 5))
    table[0, 3] = [33/16, 33/8, -33/8, 0, 0]
    table[0, 5] = [3/2, 3, -3, 0, 0]
    result = calculate(extra, pair, table, np.array([9/4]), q=1.0,
                       cutoffs=np.array([1.0]))
    row = result["rows"][0]
    assert result["xi"] == result["projected_full_export_over_A"] == 0
    assert result["global_stationarity_residual_over_A"] == 0
    assert row["ell_S"] == row["ell_B"] == 0
    assert row["e"] == 17/16 and row["F_B"] == 9/4
    assert row["directional_max_over_A"] == row["bound_over_A"] == 0
    assert abs(row["gram_slack_corrected"]-row["gram_slack_uncorrected"]) < 1e-14
    return {"e": row["e"], "F_B": row["F_B"],
            "gram_slack": row["gram_slack_corrected"], "residuals": 0}


def actual_snapshots():
    """Use a full complex FFT grid, independent of the rFFT diagnostic."""
    comparisons = []
    with np.load(ROOT / "results/galerkin_snapshot_fixture.npz", allow_pickle=False) as fixture:
        for name in ("base", "fine60", "halfdt"):
            radius = int(fixture[f"{name}_M"])
            q = float(fixture[f"{name}_q"])
            cutoffs = fixture[f"{name}_cutoffs"]
            snapshots = fixture[f"{name}_w"]
            table = fixture[f"{name}_table"]
            pair = fixture[f"{name}_pair"]
            extra = fixture[f"{name}_extra"]
            # No fast-length rounding, full two-sided spectrum and no rFFT weights.
            grid = 4*radius+1
            coordinates = np.arange(-radius, radius+1)
            frequencies = np.fft.fftfreq(grid)*grid
            k2 = frequencies[:, None]**2+frequencies[None, :]**2
            largest_error = 0.0
            least_slack = math.inf
            smallest_uncorrected = math.inf
            example = None
            for i, coefficients in enumerate(snapshots):
                padded = np.zeros((grid, grid), dtype=complex)
                padded[coordinates[:, None], coordinates] = coefficients
                vort = np.fft.ifft2(padded, norm="forward")
                assert np.max(np.abs(vort.imag)) < 1e-12
                sq = np.fft.fft2(vort*vort, norm="forward")
                power = np.abs(sq)**2
                ordinary = np.array([np.sum(power*np.exp(-k2/K**2)) for K in cutoffs])
                large = np.array([np.sum(power*np.exp(-k2/(2*K**2))) for K in cutoffs])
                count = len(cutoffs)
                error = float(np.max(np.abs(ordinary-table[i, count:, 3, 0])))
                largest_error = max(largest_error, error)
                sample = calculate(extra[i], pair[i, count:], table[i, count:],
                                   large, q=q, cutoffs=cutoffs)
                for row in sample["rows"]:
                    assert abs(bisection_bound(row, sample)-row["bound_over_A"]) < 1e-12
                    least_slack = min(least_slack, row["gram_slack_corrected"])
                    smallest_uncorrected = min(smallest_uncorrected, row["gram_slack_uncorrected"])
                    if name == "fine60" and fixture[f"{name}_t"][i] == 350 and row["K"] == 40:
                        example = {"time": 350, "K": 40,
                                   "uncorrected": row["gram_slack_uncorrected"],
                                   "corrected": row["gram_slack_corrected"]}
                        assert example["uncorrected"] < 0 < example["corrected"]
            assert largest_error < 1e-9 and least_slack >= -1e-10
            comparisons.append({"run": name, "times": fixture[f"{name}_t"].tolist(),
                                "two_sided_grid": grid, "max_B_error": largest_error,
                                "min_corrected_gram_slack": least_slack,
                                "min_uncorrected_gram_slack": smallest_uncorrected,
                                "example": example})
    return comparisons


def stored():
    cases = []
    scan = json.loads((ROOT / "results/galerkin_snapshot_scan.json").read_text())["runs"]
    for name in ("base", "fine60", "halfdt"):
        result = json.loads((ROOT / "results" / f"galerkin_tradeoff_{name}.json").read_text())
        old = json.loads((ROOT / "results" / f"blocks_{name}.json").read_text())
        whole = result["window"]
        ref_global = old["global_summary"]
        A = ref_global["A"]
        assert abs(whole["A"]-A) < 1e-9
        assert abs(whole["D0_over_A"]-ref_global["D0"]/A) < 1e-12
        assert len(result["blocks_50"]) == 10
        assert scan[name]["comparison_count"] == 12*result["frames"]
        assert 0 < scan[name]["negative_uncorrected_count"] < scan[name]["comparison_count"]
        assert scan[name]["minimum_corrected"] >= -1e-10
        for row, original in zip(whole["rows"], old["gaussian_pair"]):
            assert row["K"] == original["K"]
            for key in ("c", "r"):
                assert abs(row[key]-original[key]) < 1e-12
            assert abs(row["e"]-original["e_star"]) < 1e-12
            assert abs(row["lambda"]-original["R0_over_A"]) < 1e-12
            def old_mean(observable):
                return next(x["mean"] for x in old["rows"]
                            if x["filter"] == "gaussian" and x["K"] == row["K"]
                            and x["observable"] == observable)
            B, S = old_mean("B"), old_mean("S_pair")
            assert abs(row["ell_B"]-(B[1]-B[4]+B[2])/A) < 1e-12
            assert abs(row["ell_S"]-(S[1]-S[4]+S[2])/A) < 1e-12
            assert abs(row["export_S_over_A"]-S[4]/A) < 1e-12
            assert abs(row["minus_export_B_over_A"]+B[4]/A) < 1e-12
            assert B[0]/whole["M"]**2-1e-12 <= row["F_B"]
            assert row["F_B"] <= whole["fourth_moment"]/whole["M"]**2+1e-12
            assert abs(bisection_bound(row, whole)-row["bound_over_A"]) < 1e-12
            assert row["gram_slack_corrected"] >= -1e-12
            assert row["directional_max_over_A"]+1e-12 >= row["bound_over_A"]
        cases.append({"run": name, "rows": len(whole["rows"]),
                      "max_B_error": result["max_independent_B_absolute_error"],
                      "nonzero_bounds": sum(row["bound_over_A"] > 0 for row in whole["rows"])})
    return cases


def main():
    print(json.dumps({"status": "pass", "synthetic_direct_convolution": synthetic(),
                      "exact_stationary_ou": stationary_ou(),
                      "actual_snapshot_checks": actual_snapshots(),
                      "stored_independent_comparisons": stored()}, indent=2))


if __name__ == "__main__":
    main()
