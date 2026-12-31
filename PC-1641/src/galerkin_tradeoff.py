"""Measure the projection-corrected Gaussian tradeoff on saved DNS frames."""

import argparse
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy import fft


def trapezoid(values):
    return ((values[0] + values[-1]) / 2 + values[1:-1].sum(axis=0)) / (len(values)-1)


def frames(path):
    with ZipFile(path) as archive, archive.open("w.npy") as stream:
        if np.lib.format.read_magic(stream) != (2, 0):
            raise ValueError("Expected the recorded version-2 NPY frame stream")
        shape, fortran, dtype = np.lib.format.read_array_header_2_0(stream)
        if fortran or dtype != np.complex128:
            raise ValueError("Unexpected frame representation")
        frame_bytes = int(np.prod(shape[1:])) * dtype.itemsize
        for _ in range(shape[0]):
            raw = stream.read(frame_bytes)
            if len(raw) != frame_bytes:
                raise EOFError("Truncated snapshot archive")
            yield np.frombuffer(raw, dtype=dtype).reshape(shape[1:])


def squared_field_moments(raw_path, diag, first):
    """Reconstruct B at K and sqrt(2)K with a separately padded square."""
    radius = int(diag["M"])
    n = fft.next_fast_len(4 * radius + 1, real=True)
    if n <= 4 * radius:
        raise ValueError("Square spectrum requires a grid larger than 4M")
    kx = np.fft.fftfreq(n) * n
    ky = np.fft.rfftfreq(n) * n
    k2 = np.rint(kx[:, None]**2 + ky[None, :]**2).astype(int)
    mult = np.full((1, len(ky)), 2.0)
    mult[0, 0] = 1.0
    if n % 2 == 0:
        mult[0, -1] = 1.0
    cutoffs = np.asarray(diag["cutoffs"], dtype=float)
    bins = np.arange(int(k2.max()) + 1)
    large_weights = np.exp(-bins[None, :] / (2 * cutoffs[:, None]**2))
    normal_weights = large_weights**2
    output = []
    max_error = 0.0
    indices = np.arange(-radius, radius + 1)
    w = np.zeros((n, n//2 + 1), dtype=complex)
    for i, coefficient in enumerate(frames(raw_path)):
        if i < first:
            continue
        w[indices[:, None], np.arange(radius+1)] = coefficient[:, radius:]
        field = fft.irfft2(w, s=(n, n), norm="forward", workers=1)
        square = fft.rfft2(field*field, norm="forward", workers=1)
        power = (square.real**2 + square.imag**2) * mult
        radial = np.bincount(k2.ravel(), weights=power.ravel(), minlength=len(bins))
        normal = normal_weights @ radial
        large = large_weights @ radial
        stored = diag["table"][i, len(cutoffs):, 3, 0]
        max_error = max(max_error, float(np.max(np.abs(normal-stored))))
        output.append(large)
    if len(output) != len(diag["t"]) - first:
        raise ValueError("Raw and diagnostic archives have different frame counts")
    return np.asarray(output), n, max_error


def scalar_bound(c, r, e, d0, xi, ell_s, ell_b, f_b):
    """Evaluate the exact finite-ensemble inequality and its positive root."""
    if not (0 < r < 1 and d0 > 0):
        raise ValueError("The stated theorem requires 0 < r < 1 and D0 > 0")
    w = (1-r)**2 * min(1, math.e * math.log(1/r) / 2)
    kappa = f_b / (2*w)
    h = kappa + 2/7
    effective_e = e + xi + 4*ell_s - 3*ell_b
    target = max(0.0, r-(1-c)-xi-2*ell_s + 2*effective_e/7)
    root = 2*target**2 / (d0 + 2*h*target +
                          math.sqrt(d0*d0 + 4*d0*h*target + 4*kappa*target**2))
    return max(0.0, (root-effective_e)/7), effective_e, kappa


def calculate(extra, pairs, table, large_b, q, cutoffs):
    M, z4, D0, _, drift = extra[:5]
    A = 6*q*M
    d0 = D0/A
    xi = d0-1
    p0 = -drift/A
    ell0 = 1-p0-d0
    rows = []
    for index, K in enumerate(cutoffs):
        mg, qg, shifted, R0 = pairs[index]
        B, S = table[index, 3], table[index, 5]
        c, r = qg/q, mg/M
        d = shifted/(q*M)
        e = 2*(1-c-r+d)
        lam = R0/A
        ell_b = (B[1]-B[4]+B[2])/A
        ell_s = (S[1]-S[4]+S[2])/A
        b = 3*B[4]/A
        s = 2*S[4]/A
        maximum = max(0.0, S[4]/A, -B[4]/A)
        f_b = large_b[index]/M**2
        bound, effective_e, kappa = scalar_bound(c, r, e, d0, xi, ell_s, ell_b, f_b)
        loss = (D0+4*S[2]-3*B[2])/A
        gram = (d0+lam)*loss - ((D0+R0+2*S[2])/A)**2
        uncorrected = (1+lam)*(e+2*s-b) - ((1-c)+lam-r+s)**2
        corrected = ((d0+lam)*(e+2*s-b+xi+4*ell_s-3*ell_b)
                     - ((1-c)+lam-r+s+xi+2*ell_s)**2)
        if abs(corrected-gram) > 1e-10 or gram < -1e-10:
            raise ArithmeticError("Corrected Gram identity failed")
        if lam > kappa*loss + 1e-10 or maximum + 1e-10 < bound:
            raise ArithmeticError("Projection-corrected tradeoff failed")
        rows.append({"K": float(K), "c": c, "r": r, "e": e, "F_B": f_b,
                     "lambda": lam, "ell_S": ell_s, "ell_B": ell_b,
                     "effective_e": effective_e, "increment_loss": loss,
                     "export_S_over_A": S[4]/A, "minus_export_B_over_A": -B[4]/A,
                     "directional_max_over_A": maximum, "bound_over_A": bound,
                     "gram_slack_corrected": corrected,
                     "gram_slack_uncorrected": uncorrected})
    return {"M": M, "fourth_moment": z4, "A": A, "D0_over_A": d0,
            "xi": xi, "projected_full_export_over_A": p0,
            "global_stationarity_residual_over_A": ell0, "rows": rows}


def run(raw_path, diag_path, output):
    with np.load(diag_path, allow_pickle=False) as loaded:
        diag = {key: loaded[key] for key in loaded.files}
    with np.load(raw_path, allow_pickle=False) as raw:
        for key in ("M", "nu", "alpha", "q", "kmin", "kmax", "dt", "seed"):
            if raw[key].item() != diag[key].item():
                raise ValueError(f"Raw and diagnostic parameters differ at {key}")
        if not np.array_equal(raw["t"], diag["t"]):
            raise ValueError("Raw and diagnostic times differ")
    times = diag["t"]
    first = np.flatnonzero(np.isclose(times, 100, rtol=0, atol=1e-10)).item()
    dt = float(times[1]-times[0])
    steps = round(50/dt)
    if not np.allclose(np.diff(times), dt) or (len(times)-1-first) % steps:
        raise ValueError("Expected complete, equally sampled 50-unit blocks")
    large_b, grid, max_error = squared_field_moments(raw_path, diag, first)
    if max_error > 1e-8:
        raise ArithmeticError("Independent padded B check failed")
    count = len(diag["cutoffs"])
    extra = diag["extra"][first:]
    pairs = diag["pair"][first:, count:]
    table = diag["table"][first:, count:]
    q = float(diag["q"])
    cutoffs = diag["cutoffs"]

    def selected(a, b):
        return calculate(*(trapezoid(x[a:b+1]) for x in (extra, pairs, table, large_b)),
                         q=q, cutoffs=cutoffs)

    total = selected(0, len(extra)-1)
    blocks = [selected(i, i+steps) for i in range(0, len(extra)-1, steps)]
    out = {"parameters": {key: diag[key].item() for key in
                           ("M", "nu", "alpha", "q", "kmin", "kmax", "dt", "seed")},
           "start": float(times[first]), "end": float(times[-1]), "snapshot_dt": dt,
           "frames": len(extra), "square_grid": grid,
           "max_independent_B_absolute_error": max_error,
           "window": total, "blocks_50": blocks}
    output.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"output": str(output), "frames": len(extra), "square_grid": grid,
                      "max_B_error": max_error, "A": total["A"], "xi": total["xi"],
                      "p0": total["projected_full_export_over_A"],
                      "ell0": total["global_stationarity_residual_over_A"],
                      "rows": [row for row in total["rows"] if row["K"] in (8, 16, 32)]},
                     indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("raw", type=Path)
    parser.add_argument("diagnostic", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.raw, args.diagnostic, args.output)
