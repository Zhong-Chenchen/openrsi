#!/usr/bin/env python3
"""Independent checks of data, the published fold identities and summaries."""

import argparse
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.signal import detrend

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "AMOC_transport_depth_0-1000m.nc": "28b21d2e851af4a7348860059cbbcd8e80671fe0592065c006f7720a55f215a5",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_stats(signal):
    z = detrend(signal, type="linear")
    denominator = np.dot(z, z)
    variance = denominator / len(z)
    correlations = [np.dot(z[:-lag], z[lag:]) / denominator for lag in (1, 2, 5)]
    return np.array([variance, *correlations, correlations[2] - correlations[1]])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="results")
    args = parser.parse_args()
    outcome = json.loads((ROOT / "results" / (args.name + ".json")).read_text())
    for name, expected in EXPECTED.items():
        actual = digest(ROOT / "data" / name)
        assert actual == expected
        print(f"PASS SHA-256 {name}: {actual}")
    with h5py.File(ROOT / "data/AMOC_hysteresis_4400.nc") as source:
        year, transport = source["time"][:], source["Transport"][:]
    with h5py.File(ROOT / "data/AMOC_transport_depth_0-1000m.nc") as source:
        forward = source["Transport"][:]
    assert np.array_equal(year, np.arange(1, 4401))
    difference = max(abs(forward - transport[:2200]))
    assert difference < 1e-6
    print(f"PASS full/forward trajectory agreement max absolute error {difference:.12g} Sv")
    print(f"PASS SHA-256 AMOC_hysteresis_4400.nc: {digest(ROOT / 'data/AMOC_hysteresis_4400.nc')}")

    # Evaluate the published example from its stored coefficients, using the
    # physical fold conditions f=0 and df/dX=0, independent of root fitting.
    baseline = outcome["baseline"]
    b, a, s, mu = (baseline[k] for k in ("beta", "a0", "a1", "mu0"))
    for force, state in ((2.3, 8.4), (0.4, 10.85)):
        x = a + s * state
        f = -x**3 + b*x + mu + force
        derivative = s * (b - 3*x*x)
        assert abs(f) < 1e-12 and abs(derivative) < 1e-12
        print(f"PASS paper fold forcing={force}, state={state}: f={f:.3g}, df/dX={derivative:.3g}")
    assert abs(baseline["X_PI"] - 7.06) < .01
    assert abs(baseline["euler_end_X"] - baseline["ivp_end_X"]) < 1e-3
    print(f"PASS paper X_PI={baseline['X_PI']:.9f}, Fig. 2 ODE integrators agree")

    windows = ((1001, 1200), (1201, 1400), (1401, 1600))
    for i, (start, end) in enumerate(windows):
        independent = verify_stats(transport[start-1:end])
        np.testing.assert_allclose(independent, outcome["observed_blocks"][i], rtol=1e-12, atol=1e-12)
        print(f"PASS held-out window {start}-{end}: variance, r1, r2, r5, D = {independent}")
    train = verify_stats(transport[450:900])
    np.testing.assert_allclose(train, outcome["calibration"]["train_statistics"], rtol=1e-12, atol=1e-12)
    print(f"PASS training moments = {train}")

    # Recompute coefficients from physical parameters without importing analysis code.
    cal = outcome["calibration"]
    width = cal["fold_forcing"] - cal["recovery_forcing"]
    beta = np.cbrt(27*width**2/16)
    scale = np.cbrt(width/4)
    a1 = 2*scale/(cal["state_recovery"]-cal["state_fold"])
    a0 = -scale*(cal["state_recovery"]+cal["state_fold"])/(cal["state_recovery"]-cal["state_fold"])
    np.testing.assert_allclose([beta, a0, a1], [cal["beta"], cal["a0"], cal["a1"]], rtol=1e-14)
    np.testing.assert_allclose(cal["state_fold"], transport[1700:1750].mean(), rtol=1e-14)
    np.testing.assert_allclose(cal["state_recovery"], transport[4050:4090].mean(), rtol=1e-14)
    assert cal["colored_max_root"] < 1
    print(f"PASS CESM fold calibration and AR(10) stationarity, max root {cal['colored_max_root']:.9f}")

    # Recompute Monte Carlo aggregate from its saved distribution summaries.
    obs_d = np.mean([verify_stats(transport[a-1:b])[-1] for a, b in windows])
    np.testing.assert_allclose(obs_d, outcome["observed_aggregate_D"], rtol=1e-12)
    simulated = outcome["simulations"]
    assert simulated["survivors_by_window_end"] == sorted(simulated["survivors_by_window_end"], reverse=True)
    assert simulated["escaped_by_1600"] + simulated["survivors_by_window_end"][-1] == outcome["arguments"]["replicates"]
    print(f"PASS held-out mean D={obs_d:.9f} and first-escape accounting")
    print("PASS independent checks; expert review is required for the physical assumptions")


if __name__ == "__main__":
    main()
