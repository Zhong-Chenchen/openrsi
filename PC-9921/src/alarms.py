"""Trailing, out-of-calibration CESM warning test, defined in log.md."""
from pathlib import Path
import json
from functools import lru_cache

import h5py
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as windows
from scipy.linalg import null_space, toeplitz

ROOT = Path(__file__).resolve().parents[1]
FIT = json.loads((ROOT / "results/results.json").read_text())["calibration"]
RCP = ("0600_RCP45", "0600_RCP85", "1500_RCP45", "1500_RCP85")
FIXED = ("branch_0600", "branch_1500", "branch_1550")
NAMES = ("tangent", "variance", "lag1", "weak_level")
# These reference laws can be varied in parameter_sensitivity.py.  The
# defaults reproduce the prespecified alarm exactly.
FORCE_REFERENCE = .200
FORCE_NEAR = .500


def series(key):
    with h5py.File(ROOT / "data" / (key + ".nc")) as f:
        t = f["time"][:]
        x = f["Transport"][:].astype(float)
    assert np.isfinite(x).all() and np.array_equal(t, np.arange(t[0], t[-1]+1))
    return t.astype(int), x


def decay(force):
    coeffs = [-1., 0., FIT["beta"], FIT["mu0"] + force]
    roots = np.roots(coeffs)
    assert max(abs(roots.imag)) < 1e-8
    return (3 * min(roots.real)**2 - FIT["beta"]) / FIT["inertia_prime"]


@lru_cache(None)
def tangent_contrast(width):
    # Exact likelihood for the two projected stationary Gaussian tangent laws.
    time = np.arange(width, dtype=float)
    basis = null_space(np.stack([np.ones(width), time]))
    parts = []
    for force in (FORCE_REFERENCE, FORCE_NEAR):
        rate = decay(force)
        covariance = toeplitz(np.exp(-rate*time)) * FIT["sigma_X_per_sqrt_year"]**2/(2*rate)
        projected = basis.T @ covariance @ basis
        sign, logdet = np.linalg.slogdet(projected)
        assert sign > 0
        parts.append((np.linalg.inv(projected), logdet))
    (p0, d0), (p1, d1) = parts
    return basis, (p0-p1)/2, (d0-d1)/2


def scores(data, width):
    block = windows(data, width)
    basis, matrix, constant = tangent_contrast(width)
    coords = block @ basis
    residual = coords @ basis.T
    llr = np.sum((coords @ matrix) * coords, axis=1) + constant
    left = residual[:, :-1] - residual[:, :-1].mean(axis=1, keepdims=True)
    right = residual[:, 1:] - residual[:, 1:].mean(axis=1, keepdims=True)
    corr = np.sum(left*right, axis=1) / np.sqrt(np.sum(left**2, axis=1)*np.sum(right**2, axis=1))
    return np.column_stack([llr, residual.var(axis=1), corr, -block.mean(axis=1)])


def outcome(key, years, x, cutoff):
    if key == "qe_half":
        return 2559
    if key in FIXED or x[-50:].mean() >= cutoff:
        return None
    event = years[19:][windows(x, 20).mean(axis=1) < cutoff]
    return int(event[0])


def evaluate(flag, time, event):
    eligible = time if event is None else time[time < event]
    times = eligible[flag[:len(eligible)]]
    near = times[times >= event - 100] if event is not None else []
    return dict(first=int(times[0]) if len(times) else None, flagged=times.tolist(),
                hit100=bool(len(near)) if event is not None else None,
                lead_within100=int(event-near[0]) if len(near) else None,
                early_or_false_years=len(times)-len(near), monitored=len(eligible))


def trial(width=50, quantile=.95, persist=5, cutoff=5):
    t, x = series("AMOC_hysteresis_4400")
    calibrate = scores(x[(451 <= t) & (t <= 900)], width)
    threshold = np.quantile(calibrate, quantile, axis=0)
    flags = {}
    for key in (*RCP, "qe_half", *FIXED):
        years, values = series(key)
        if key in FIXED:
            years, values = years[-500:], values[-500:]
        entry = outcome(key, years, values, cutoff)
        dates = years[width-1:]
        use = dates >= (2006 if key in RCP else dates[0])
        above = scores(values, width)[use] > threshold
        flags_now = windows(above, persist, axis=0).all(axis=2)
        times = dates[use][persist-1:]
        assert np.all(np.diff(times) == 1)
        flags[key] = dict(event=entry, final50=float(values[-50:].mean()),
            scores={name:evaluate(flags_now[:, j], times, entry) for j, name in enumerate(NAMES)})
    return dict(width=width, quantile=quantile, persist=persist, cutoff=cutoff,
                thresholds=dict(zip(NAMES, threshold.tolist())), runs=flags)


def summarize(tr):
    print("window", tr["width"], "quantile", tr["quantile"],
          "persistence", tr["persist"], "cutoff", tr["cutoff"])
    print("columns: method, number of hits in final 100y / events, flags on recovery, early years on collapsing RCPs, half-rate lead within 100y, flagged fixed runs")
    run = tr["runs"]
    pos = [a for a in RCP if run[a]["event"] is not None]
    neg = [a for a in RCP if run[a]["event"] is None]
    for name in NAMES:
        m = {a:s["scores"][name] for a,s in run.items()}
        print(name, sum(m[a]["hit100"] for a in pos), "/", len(pos),
              sum(len(m[a]["flagged"]) for a in neg),
              sum(m[a]["early_or_false_years"] for a in pos),
              m["qe_half"]["lead_within100"], sum(bool(m[a]["flagged"]) for a in FIXED))


def main():
    for code in ("0600", "1500"):
        t, a = series(code + "_RCP45")
        u, b = series(code + "_RCP85")
        assert np.array_equal(t, u) and np.array_equal(t, np.arange(1850,2500))
        assert np.array_equal(a[t <= 2005], b[t <= 2005])
        assert np.any(a[t > 2005] != b[t > 2005])
    print("decay rates", decay(.200), decay(.500))
    base = trial()
    print("thresholds", base["thresholds"])
    print("primary columns: run, outcome year, per-method (first, hit lead within 100, early or false years, total flagged years)")
    print(NAMES)
    for k, v in base["runs"].items():
        print(k, v["event"], [(s["first"], s["lead_within100"], s["early_or_false_years"],
                                len(s["flagged"])) for s in v["scores"].values()])
    fits = [base, trial(width=25), trial(width=100), trial(persist=1), trial(persist=10),
            trial(quantile=.90), trial(quantile=.99), trial(cutoff=4), trial(cutoff=6)]
    for fit in fits:
        summarize(fit)
    (ROOT / "results/alarms.json").write_text(json.dumps(fits, allow_nan=False, indent=2)+"\n")


if __name__ == "__main__":
    main()
