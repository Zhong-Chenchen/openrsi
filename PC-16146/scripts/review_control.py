"""Reproduce the withdrawn cumulative-count diagnostic for issue #17695.

This audit shows why the original change in RMS cannot identify an orbit.
Only the point-spectrum analysis and exponent calculations are used as results.
"""
import argparse
from pathlib import Path
import tempfile

import numpy as np
from scipy.optimize import minimize_scalar

from study import Q, orbit, read_spectrum, selected, unpack_vectors


def three_harmonic_test(points,frequencies,maximum):
    """Historical fit, retained solely for the reviewer's negative control."""
    k=np.arange(1,maximum+1,dtype=float)
    y=np.searchsorted(points,k,side='right').astype(float)
    h=np.column_stack([column for f in frequencies for column in (np.cos(f*k),np.sin(f*k))])
    def solve(alpha,augmented):
        base=(k/maximum)**alpha
        matrix=np.column_stack((base,h)) if augmented else base[:,None]
        beta=np.linalg.lstsq(matrix,y,rcond=None)[0]
        residual=y-matrix@beta
        return np.mean(residual**2),beta
    out=[]
    for augmented in (False,True):
        opt=minimize_scalar(lambda a:solve(a,augmented)[0],bounds=(.5,2.5),
                            method='bounded',options={'xatol':1e-12})
        mse,beta=solve(opt.x,augmented)
        amp=sum(np.hypot(beta[i],beta[i+1]) for i in (1,3,5)) if augmented else 0
        out.append((opt.x,np.sqrt(mse),amp))
    return out


def projected_fit(points, frequencies, maximum):
    """Independently profile out the whole harmonic subspace by QR projection."""
    k = np.arange(1, maximum + 1, dtype=float)
    counts = np.searchsorted(points, k, side="right").astype(float)
    phases = np.outer(k, frequencies)
    q, _ = np.linalg.qr(np.hstack((np.sin(phases), np.cos(phases))))
    target = counts - q @ (q.T @ counts)

    def mse(alpha):
        v = (k / maximum) ** alpha
        v -= q @ (q.T @ v)
        residual = target - v * (target @ v) / (v @ v)
        return np.mean(residual**2)

    optimum = minimize_scalar(mse, bounds=(.5, 2.5), method="bounded",
                              options={"xatol": 1e-12})
    assert optimum.success
    return np.sqrt(optimum.fun)


def main(archive):
    with tempfile.TemporaryDirectory() as directory:
        svg, _, _ = unpack_vectors(archive, Path(directory))
        coords, _ = read_spectrum(svg)
    points = selected(coords, .35)
    physical = orbit(10.)
    alternatives = {
        "old_plot_alias": physical - 2*np.pi/Q,
        "physical": physical,
        "integer_grid_alias": physical - 2*np.pi,
        "arbitrary": np.array([2., 2.3, 2.6]),
    }
    print("WITHDRAWN diagnostic. No inference about the source of the count oscillations.")
    print("C=0.35, right-continuous counts at integer K. Frequencies in radians per K.")
    for label, freq in alternatives.items():
        print(label, " ".join(f"{x:.9f}" for x in freq))
    for maximum in (2000, 3000, 4000, 5000):
        rms = {}
        for label, freq in alternatives.items():
            base, augmented = three_harmonic_test(points, freq, maximum)
            check = projected_fit(points, freq, maximum)
            assert abs(augmented[1] - check) < 1e-8
            rms[label] = augmented[1]
            print(f"M={maximum} {label:18} base={base[1]:.9f} RMS={augmented[1]:.9f} "
                  f"QR={check:.9f} delta_alpha={augmented[0]-base[0]:+.9g}")
        assert abs(rms["physical"] - rms["integer_grid_alias"]) < 1e-8
    print("PASS: all fits checked by QR. The physical and integer-grid versions agree.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True)
    main(parser.parse_args().archive)
