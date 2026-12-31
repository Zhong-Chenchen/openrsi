"""Reproducible audit of the Brazil zero-count and spatial-count model.

This file is deliberately independent of the fitting script's command line.  It
checks the probability algebra first, then records descriptive fits and
randomized discrete-PIT diagnostics for the recovered public data.  Simulated
values are used only for software normalization checks and are labelled as
such in the outputs.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy import stats
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from audit_americas import brazil  # noqa: E402
from counts import Layer, SpatialCounts, margins, ordered_neighbors, rectangle  # noqa: E402
from spatial import sphere  # noqa: E402


OUT = ROOT / "audit_counts"
STAMP = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
SEED_PIT = 6727600
SEED_PERM = 6727601


def write_json(name: str, value) -> None:
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def write_csv(name: str, rows: list[dict]) -> None:
    if not rows:
        return
    fields = list(rows[0])
    for row in rows[1:]:
        fields.extend(key for key in row if key not in fields)
    with (OUT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n",
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def finite_float(value):
    value = float(value)
    return value if math.isfinite(value) else None


def frank_cdf_mp(theta: float, u: float, v: float) -> mp.mpf:
    t = mp.mpf(theta)
    uu = mp.mpf(u)
    vv = mp.mpf(v)
    if t == 0:
        return uu * vv
    return -mp.log1p(mp.expm1(-t * uu) * mp.expm1(-t * vv) / mp.expm1(-t)) / t


def test_rectangle() -> list[dict]:
    """Compare the implementation with 80-digit Frank-CDF rectangles."""
    mp.mp.dps = 80
    rng = np.random.default_rng(6727602)
    rows = []
    all_run_rows = []
    for theta in (0.0, 1e-8, 0.1, 1.0, 5.0, 20.0, 24.0):
        absolute = []
        relative = []
        minimum = math.inf
        maximum = -math.inf
        for _ in range(400):
            # Avoid exact endpoints while covering very small and large cells.
            u, v = rng.uniform(1e-10, 0.97, 2)
            du = rng.uniform(1e-10, min(0.08, 1 - u - 1e-10))
            dv = rng.uniform(1e-10, min(0.08, 1 - v - 1e-10))
            direct = (frank_cdf_mp(theta, u + du, v + dv)
                      - frank_cdf_mp(theta, u + du, v)
                      - frank_cdf_mp(theta, u, v + dv)
                      + frank_cdf_mp(theta, u, v)) / (mp.mpf(du) * mp.mpf(dv))
            got = float(rectangle(theta, np.array([u]), np.array([du]),
                                  np.array([v]), np.array([dv]))[0])
            ref = float(direct)
            err = abs(got - ref)
            absolute.append(err)
            relative.append(err / max(abs(ref), 1e-300))
            minimum = min(minimum, got)
            maximum = max(maximum, got)
        rows.append({
            "check": "frank_rectangle_vs_80digit_cdf",
            "theta": theta,
            "trials": 400,
            "max_abs_error": max(absolute),
            "max_relative_error": max(relative),
            "min_ratio": minimum,
            "max_ratio": maximum,
            "status": "pass" if max(absolute) < 2e-7 else "review",
        })
    return rows


def test_margins() -> list[dict]:
    """Compare NB margins and positive truncation against scipy's PMF/CDF."""
    rng = np.random.default_rng(6727603)
    max_zero = 0.0
    max_mass = 0.0
    max_lower = 0.0
    max_tail = 0.0
    for _ in range(20):
        n = 25
        t = rng.normal(0, 1.4, n)
        p = np.array([0.3, 1.15, 0.2, 0.25, 1.0, 2.0, math.log(100.)])
        y = rng.integers(0, 100, n)
        log0, log_mark, lower, mass = margins(t, y, p)
        mu = np.exp(p[0] + p[1] * t)
        size = np.exp(p[2] + p[3] * t)
        prob = size / (size + mu)
        p0 = stats.nbinom.pmf(0, size, prob)
        max_zero = max(max_zero, float(np.max(np.abs(np.exp(log0) - p0))))
        positive = y > 0
        if np.any(positive):
            k = y[positive]
            posprob = 1. - p0[positive]
            pmf = stats.nbinom.pmf(k, size[positive], prob[positive]) / posprob
            tail = stats.nbinom.sf(k - 1, size[positive], prob[positive])
            expected_lower = (posprob - tail) / posprob
            max_mass = max(max_mass, float(np.max(np.abs(np.exp(log_mark) - pmf))))
            max_lower = max(max_lower, float(np.max(np.abs(lower - expected_lower))))
        # A 2,000-cell tail check is a software normalization check.  It is not
        # a data simulation and is not used as evidence for the empirical fit.
        for i in range(n):
            k = np.arange(1, 2001)
            conditional = stats.nbinom.pmf(k, size[i], prob[i]) / (1. - p0[i])
            max_tail = max(max_tail, abs(1. - float(conditional.sum())))
    return [{
        "check": "negative_binomial_margins",
        "trials": 20 * 25,
        "max_zero_pmf_error": max_zero,
        "max_positive_pmf_error": max_mass,
        "max_positive_cdf_lower_error": max_lower,
        "max_conditional_mass_tail_at_2000": max_tail,
        "status": "pass" if max(max_zero, max_mass, max_lower, max_tail) < 2e-12 else "review",
    }]


def test_layer_normalization() -> list[dict]:
    """Check status and positive-mark conditionals row by row.

    The layer is sequential because every selected neighbor has a lower index.
    For each row, the two status events and all positive mark cells are summed
    conditional on a fixed set of earlier intervals.  This proves numerical
    normalization of the implemented product law up to the finite tail used in
    the mark check.
    """
    rng = np.random.default_rng(6727604)
    n = 14
    coords = np.column_stack((rng.uniform(-55, 15, n), rng.uniform(-75, -35, n)))
    xyz = sphere(coords)
    index, distance = ordered_neighbors(xyz, k=4)
    layer = Layer(index, distance)
    weights = layer.weights(math.log(10000.))
    q = rng.uniform(.005, .995, n)
    status_errors = []
    for theta in (0.0, 1.0, 12.0, 24.0):
        for _ in range(30):
            positive = rng.random(n) < q
            prior_lo = np.where(positive, q, 0.)
            prior_mass = np.where(positive, 1. - q, q)
            zero = np.zeros(n)
            p_zero = q * layer.multiplier(theta, weights, prior_lo, prior_mass,
                                          zero, q)
            p_positive = (1. - q) * layer.multiplier(theta, weights, prior_lo,
                                                     prior_mass, q, 1. - q)
            status_errors.append(float(np.max(np.abs(p_zero + p_positive - 1.))))
    # Positive marks with heterogeneous NB margins and arbitrary earlier marks.
    t = rng.normal(0, 1.1, n)
    p = np.array([0.5, 1.05, 0.3, 0.2, 1.0, 2.0, math.log(10000.)])
    prior_y = rng.integers(1, 30, n)
    _, _, prior_lo, prior_mass = margins(t, prior_y, p)
    mark_errors = []
    kmax = 2000
    lower_by_k = []
    mass_by_k = []
    for k in range(1, kmax + 1):
        y = np.full(n, k)
        _, _, lo, mass = margins(t, y, p)
        lower_by_k.append(lo)
        mass_by_k.append(mass)
    for theta in (0.0, 1.0, 12.0, 24.0):
        for i in range(n):
            total = 0.0
            for lo, mass in zip(lower_by_k, mass_by_k):
                target_lo = np.zeros(n)
                target_mass = np.zeros(n)
                target_lo[i] = lo[i]
                target_mass[i] = mass[i]
                factor = layer.multiplier(theta, weights, prior_lo, prior_mass,
                                         target_lo, target_mass)[i]
                total += mass[i] * factor
            mark_errors.append(abs(total - 1.))
    return [{
        "check": "sequential_layer_normalization",
        "status_trials": len(status_errors),
        "mark_rows": len(mark_errors),
        "mark_cells_per_row": kmax,
        "max_status_sum_error": max(status_errors),
        "max_mark_sum_error_at_2000": max(mark_errors),
        "status": "pass" if max(status_errors) < 3e-12 and max(mark_errors) < 2e-8 else "review",
    }]


def fit_one(f: SpatialCounts, iid: bool, start=None):
    started = time.perf_counter()
    params, evaluations = f.fit(iid=iid, start=start)
    ll_status, ll_mark = f.likelihood(params)
    return params, evaluations, ll_status, ll_mark, time.perf_counter() - started


def fit_variants() -> tuple[list[dict], dict[str, SpatialCounts], dict[str, dict]]:
    data, overview = brazil()
    variants = [
        ("aids_full_join_zero", "aids", np.ones(len(data["pop"]), dtype=bool)),
        ("aids_recorded_rows", "aids", data["in_file"]),
        ("aids_positive_only", "aids", data["aids"] > 0),
        ("external_full_join", "ext", np.ones(len(data["pop"]), dtype=bool)),
        ("external_positive_only", "ext", data["ext"] > 0),
    ]
    rows = []
    all_run_rows = []
    objects = {}
    best = {}
    for name, field, take in variants:
        x = data["pop"][take]
        y = data[field][take]
        coords = data["coordinates"][take]
        model = SpatialCounts(x, y, coords)
        objects[name] = model
        p_iid, n_iid, ls_iid, lm_iid, wall_iid = fit_one(model, True)
        total_iid = ls_iid + lm_iid
        rows.append({
            "variant": name,
            "model": "iid",
            "n": len(x),
            "zero": int(np.sum(y == 0)),
            "positive": int(np.sum(y > 0)),
            "sum_y": float(np.sum(y)),
            "loglik_status": float(ls_iid),
            "loglik_mark": float(lm_iid),
            "loglik_total": float(total_iid),
            "bic": float(-2. * total_iid + 4. * np.log(len(x))),
            "free_parameters": 4,
            "nfev": n_iid,
            "wall_seconds": wall_iid,
            "p": json.dumps([float(v) for v in p_iid]),
            "hit_bounds": "",
        })
        # Use the iid fit only to initialize the scale margins.  The three
        # spatial starts test whether the reported candidate is a local optimum.
        spatial_starts = [None]
        for theta_status, theta_mark, log_range in ((.5, .5, math.log(100.)),
                                                     (2., 3., math.log(100.)),
                                                     (8., 8., math.log(1000.))):
            start = p_iid.copy()
            start[4:] = (theta_status, theta_mark, log_range)
            spatial_starts.append(start)
        run_rows = []
        best_tuple = None
        for run_number, start in enumerate(spatial_starts):
            try:
                p_sp, n_sp, ls_sp, lm_sp, wall_sp = fit_one(model, False, start)
                total_sp = ls_sp + lm_sp
                candidate = (total_sp, p_sp, n_sp, ls_sp, lm_sp, wall_sp)
                if best_tuple is None or total_sp > best_tuple[0]:
                    best_tuple = candidate
                run_rows.append({
                    "variant": name,
                    "model": "spatial",
                    "run": run_number,
                    "success": True,
                    "loglik_total": float(total_sp),
                    "nfev": n_sp,
                    "wall_seconds": wall_sp,
                    "p": json.dumps([float(v) for v in p_sp]),
                    "error": "",
                })
            except Exception as exc:  # preserve failed starts as evidence
                run_rows.append({
                    "variant": name,
                    "model": "spatial",
                    "run": run_number,
                    "success": False,
                    "loglik_total": "",
                    "nfev": "",
                    "wall_seconds": "",
                    "p": "",
                    "error": repr(exc),
                })
        all_run_rows.extend(run_rows)
        # Keep a resumable per-variant checkpoint before moving to the next
        # data definition.  A long fit can therefore be inspected or rerun
        # without losing completed variants.
        write_csv(f"fit_runs_{name}.csv", run_rows)
        if best_tuple is None:
            continue
        total_sp, p_sp, n_sp, ls_sp, lm_sp, wall_sp = best_tuple
        hit = []
        bounds = model.bounds
        for j, (value, (lo, hi)) in enumerate(zip(p_sp, bounds)):
            if lo is not None and abs(value - lo) < 1e-7:
                hit.append(f"{j}=lo")
            if hi is not None and abs(value - hi) < 1e-7:
                hit.append(f"{j}=hi")
        rows.append({
            "variant": name,
            "model": "spatial",
            "n": len(x),
            "zero": int(np.sum(y == 0)),
            "positive": int(np.sum(y > 0)),
            "sum_y": float(np.sum(y)),
            "loglik_status": float(ls_sp),
            "loglik_mark": float(lm_sp),
            "loglik_total": float(total_sp),
            "bic": float(-2. * total_sp + 7. * np.log(len(x))),
            "free_parameters": 7,
            "nfev": n_sp,
            "wall_seconds": wall_sp,
            "p": json.dumps([float(v) for v in p_sp]),
            "hit_bounds": ",".join(hit),
        })
        best[name] = {
            "params": p_sp,
            "iid_params": p_iid,
            "iid_loglik": float(total_iid),
            "spatial_loglik": float(total_sp),
            "field": field,
            "take": take,
            "x": x,
            "y": y,
            "coords": coords,
            "overview": overview[field],
        }
        write_csv("fits_partial.csv", rows)
    write_csv("fit_runs.csv", all_run_rows)
    return rows, objects, best


def moran_i(value: np.ndarray, xyz: np.ndarray, k: int) -> float:
    idx = cKDTree(xyz).query(xyz, k=k + 1, workers=1)[1][:, 1:]
    centered = value - value.mean()
    return float((centered * centered[idx].mean(axis=1)).sum() / (centered @ centered))


def permutation_p(value: np.ndarray, xyz: np.ndarray, k: int, rng: np.random.Generator,
                  draws: int = 199) -> tuple[float, float]:
    observed = moran_i(value, xyz, k)
    exceed = 0
    for _ in range(draws):
        if abs(moran_i(value[rng.permutation(len(value))], xyz, k)) >= abs(observed):
            exceed += 1
    return observed, (exceed + 1.) / (draws + 1.)


def diagnostics(best: dict[str, dict], objects: dict[str, SpatialCounts]) -> list[dict]:
    rows = []
    rng = np.random.default_rng(SEED_PIT)
    perm_rng = np.random.default_rng(SEED_PERM)
    for name, item in best.items():
        model = objects[name]
        p = item["params"]
        left, delta, zero_pred = model.likelihood(p, scores=True)
        u = left + rng.random(model.n) * delta
        clipped = np.clip(u, 1e-12, 1. - 1e-12)
        eps = stats.norm.ppf(clipped)
        rows.append({
            "variant": name,
            "order": "ascending_x",
            "model": "spatial_best",
            "pit_seed": SEED_PIT,
            "pit_min": float(u.min()),
            "pit_max": float(u.max()),
            "pit_mean": float(u.mean()),
            "pit_interval_min": float(left.min()),
            "pit_interval_max": float((left + delta).max()),
            "pit_invalid_intervals": int(np.sum((left < -1e-10) | (delta < -1e-10)
                                                 | (left + delta > 1. + 1e-10))),
            "zero_pred_min": float(zero_pred.min()),
            "zero_pred_max": float(zero_pred.max()),
            "normal_eps_mean": float(eps.mean()),
            "normal_eps_sd": float(eps.std()),
            "k1_I": moran_i(eps, model.xyz, 1),
            "k4_I": moran_i(eps, model.xyz, 4),
            "k8_I": moran_i(eps, model.xyz, 8),
            "k16_I": moran_i(eps, model.xyz, 16),
            "k1_I2": moran_i(eps ** 2, model.xyz, 1),
            "k4_I2": moran_i(eps ** 2, model.xyz, 4),
            "k8_I2": moran_i(eps ** 2, model.xyz, 8),
            "k16_I2": moran_i(eps ** 2, model.xyz, 16),
            "k1_perm_p": permutation_p(eps, model.xyz, 1, perm_rng)[1],
            "k4_perm_p": permutation_p(eps, model.xyz, 4, perm_rng)[1],
            "k8_perm_p": permutation_p(eps, model.xyz, 8, perm_rng)[1],
            "k16_perm_p": permutation_p(eps, model.xyz, 16, perm_rng)[1],
            "k1_I2_perm_p": permutation_p(eps ** 2, model.xyz, 1, perm_rng)[1],
            "k4_I2_perm_p": permutation_p(eps ** 2, model.xyz, 4, perm_rng)[1],
            "k8_I2_perm_p": permutation_p(eps ** 2, model.xyz, 8, perm_rng)[1],
            "k16_I2_perm_p": permutation_p(eps ** 2, model.xyz, 16, perm_rng)[1],
            "reverse_loglik": "",
            "reverse_loglik_delta": "",
        })
        # The model uses the x-sorted order.  Re-score the same fitted law after
        # reversing the order to expose order sensitivity of the sequential law.
        reverse = SpatialCounts(item["x"], item["y"], item["coords"], descending=True)
        ls, lm = reverse.likelihood(p)
        rleft, rdelta, rzero = reverse.likelihood(p, scores=True)
        ru = rleft + rng.random(reverse.n) * rdelta
        reps = stats.norm.ppf(np.clip(ru, 1e-12, 1. - 1e-12))
        rows.append({
            "variant": name,
            "order": "descending_x_same_params",
            "model": "spatial_best",
            "pit_seed": SEED_PIT,
            "pit_min": float(ru.min()),
            "pit_max": float(ru.max()),
            "pit_mean": float(ru.mean()),
            "pit_interval_min": float(rleft.min()),
            "pit_interval_max": float((rleft + rdelta).max()),
            "pit_invalid_intervals": int(np.sum((rleft < -1e-10) | (rdelta < -1e-10)
                                                 | (rleft + rdelta > 1. + 1e-10))),
            "zero_pred_min": float(rzero.min()),
            "zero_pred_max": float(rzero.max()),
            "normal_eps_mean": float(reps.mean()),
            "normal_eps_sd": float(reps.std()),
            "reverse_loglik": float(ls + lm),
            "reverse_loglik_delta": float(ls + lm - item["spatial_loglik"]),
            "k1_I": moran_i(reps, reverse.xyz, 1),
            "k4_I": moran_i(reps, reverse.xyz, 4),
            "k8_I": moran_i(reps, reverse.xyz, 8),
            "k16_I": moran_i(reps, reverse.xyz, 16),
            "k1_I2": moran_i(reps ** 2, reverse.xyz, 1),
            "k4_I2": moran_i(reps ** 2, reverse.xyz, 4),
            "k8_I2": moran_i(reps ** 2, reverse.xyz, 8),
            "k16_I2": moran_i(reps ** 2, reverse.xyz, 16),
            "k1_perm_p": "",
            "k4_perm_p": "",
            "k8_perm_p": "",
            "k16_perm_p": "",
            "k1_I2_perm_p": "",
            "k4_I2_perm_p": "",
            "k8_I2_perm_p": "",
            "k16_I2_perm_p": "",
        })
    return rows


def main(stage: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    metadata = {
        "utc": STAMP,
        "model": "GPT-6.1 Terra",
        "reasoning_effort": "ultra",
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "purpose": "Brazil AIDS and externalCauses count-law audit",
        "simulation_policy": "synthetic draws are software normalization checks only",
    }
    write_json("metadata.json", metadata)
    (OUT / "commands.txt").write_text(
        "URBAN_PYTHON=python3 "
        "sh scripts/run audit_counts/reproduce.py --stage all\n"
    )
    if stage in ("algebra", "all"):
        algebra = test_rectangle() + test_margins() + test_layer_normalization()
        write_csv("normalization.csv", algebra)
        write_json("normalization.json", {"utc": STAMP, "checks": algebra})
    if stage in ("fits", "all"):
        fit_rows, objects, best = fit_variants()
        write_csv("fits.csv", fit_rows)
        diagnostic_rows = diagnostics(best, objects)
        write_csv("pit_spatial.csv", diagnostic_rows)
        # Copy source reconciliation figures used in the sensitivity table.
        _, overview = brazil()
        sensitivity = []
        for field in ("aids", "ext"):
            info = overview[field]
            sensitivity.append({"field": field, **info})
        write_csv("zero_source_counts.csv", sensitivity)
        write_json("best_parameters.json", {
            name: {key: (value.tolist() if isinstance(value, np.ndarray) else value)
                   for key, value in item.items() if key not in {"x", "y", "coords", "take"}}
            for name, item in best.items()
        })
    log = [
        f"{STAMP} UTC | GPT-6.1 Terra ultra | stage={stage}",
        "All writes from this script are under audit_counts/. The public source archive and scripts/counts.py were read only.",
        "Synthetic rectangle, margin, and row-conditional sums are software checks. PIT and Moran values on Brazil are descriptive diagnostics after fitting the same rows.",
        "AIDS full_join_zero maps 1,193 absent AIDS rows to zero, while aids_recorded_rows retains the 4,372 rows present in aids-1996-2012.dat. The 46 unassigned AIDS deaths remain outside the municipal frame.",
        "external_full_join uses all 5,565 census municipalities. Its 2,041 unassigned external-cause deaths remain outside the municipal frame.",
    ]
    with (OUT / "log.md").open("a") as handle:
        handle.write("\n".join(log) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("algebra", "fits", "all"), default="all")
    main(parser.parse_args().stage)
