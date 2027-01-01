#!/usr/bin/env python3
"""Stable fixed-window marked Poisson profile for SN 1987A.

This independent validation fixes the event-search windows, requires source-time
clock offsets IMB >= 0, KII >= 0, Baksan >= 5.247 s, and uses Powell with box
constraints. A fixed-shape one-dimensional amplitude calibration is included.
"""
from __future__ import annotations
import json, math, platform, sys, time
from pathlib import Path
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import profile_analysis as pa
import joint_likelihood as jl

DETS = ("imb", "kamiokande", "baksan")
WINDOWS = {"imb": (0.0, 5.582), "kamiokande": (0.0, 13.0), "baksan": (-5.247, 13.0)}


class WindowProfile(pa.Profile):
    """Profile with fixed windows and source-start compatible clock bounds."""
    windows = WINDOWS

    def clock_bounds(self):
        return {"imb": (0.0, 12.0), "kamiokande": (0.0, 12.0), "baksan": (5.247, 20.0)}

    def fit_powell(self, pulse=False, starts=4, seed=12792):
        bd = self.bounds(pulse)
        rng = np.random.default_rng(seed + (1000 if pulse else 0))
        d0 = [0.25, 0.30, 5.547]
        x0 = [math.log(3.0), math.log(3.0), *d0]
        if pulse:
            x0 += [math.log(1.0), 10.0, math.log(1.0)]
        if self.bkg_free:
            x0 += [0.0, 0.0]
        starts_list = [np.asarray(x0, float)]
        while len(starts_list) < starts:
            starts_list.append(np.asarray([rng.uniform(a, b) for a, b in bd], float))
        records, best = [], None
        for idx, x in enumerate(starts_list):
            x = np.clip(x, [a for a, _ in bd], [b for _, b in bd])
            try:
                res = minimize(lambda z: -self.loglike(z, pulse=pulse), x, method="Powell",
                               bounds=bd, options={"maxiter": 1000, "xtol": 2e-6, "ftol": 2e-8})
                records.append({"start": idx, "success": bool(res.success), "fun": float(res.fun),
                                "nfev": int(res.nfev), "message": str(res.message)})
                if np.isfinite(res.fun) and res.fun < 1e199 and (best is None or res.fun < best.fun):
                    best = res
            except Exception as exc:
                records.append({"start": idx, "success": False, "error": repr(exc)})
        if best is None:
            raise RuntimeError("all Powell starts failed: " + repr(records))
        ll, parts = self.loglike(best.x, pulse=pulse, parts=True)
        vals = self._unpack(best.x, pulse)
        return {"loglike": float(ll), "pulse": bool(pulse), "mean_c": self.mean_c,
                "mean_p": self.mean_p, "alpha": self.alpha, "windows_s": WINDOWS,
                "raw": best.x.tolist(),
                "parameters": {"F_c_1e52erg": float(vals[0]), "tau_s": float(vals[1]),
                               "clock_offsets_s": vals[2], "F_p_1e52erg": float(vals[3]),
                               "pulse_t_s": float(vals[4]), "pulse_sigma_s": float(vals[5]),
                               "beta_KII": float(vals[6]), "beta_Baksan": float(vals[7])},
                "parts": parts, "records": records}


def _sample_truncated_exponential(lo, hi, tau, rng, n):
    if n <= 0 or hi <= lo:
        return np.empty(0, float)
    aa, bb = max(float(lo), 0.0), max(float(hi), 0.0)
    if bb <= aa:
        return np.full(n, aa, float)
    u = rng.random(n)
    ea, eb = math.exp(-aa / tau), math.exp(-bb / tau)
    return -tau * np.log(ea - u * (ea - eb))


def _simulate_fixed(shape, seed):
    rng = np.random.default_rng(seed)
    fc, tau, mean, alpha = shape["fc"], shape["tau"], shape["mean"], shape["alpha"]
    delta = shape["delta"]
    model = WindowProfile(mean_c=mean, mean_p=12.0, alpha=alpha,
                          clock_mode="local", bkg_free=False)
    out = {}
    for det in DETS:
        lo, hi = WINDOWS[det]
        rc, q = model.resp[det]
        a, b = lo + delta[det], hi + delta[det]
        h = pa.exp_interval(a, b, tau)
        ns = int(rng.poisson(fc * rc * h))
        nb = int(rng.poisson(model.bg[det][0] * (hi - lo)))
        ts = _sample_truncated_exponential(a, b, tau, rng, ns) - delta[det]
        es = jl.sample_from_grid(jl.OBS_GRID, q, rng, ns)
        tb = rng.uniform(lo, hi, nb) if nb else np.empty(0, float)
        eb = jl.sample_from_grid(jl.OBS_GRID, jl.bkg_density(det, jl.OBS_GRID), rng, nb) if nb else np.empty(0, float)
        out[det] = (np.r_[ts, tb], np.r_[es, eb])
    return out


def _fixed_shape_fit(data, shape):
    model = WindowProfile(mean_c=shape["mean"], mean_p=12.0, alpha=shape["alpha"],
                          clock_mode="local", bkg_free=False)
    model.events = data
    fc0, tau, mean, alpha = shape["fc"], shape["tau"], shape["mean"], shape["alpha"]
    delta = shape["delta"]
    pieces = []
    for det in DETS:
        lo, hi = WINDOWS[det]
        rc, q = model.resp[det]
        a, b = lo + delta[det], hi + delta[det]
        h = pa.exp_interval(a, b, tau)
        mu_per_amp = rc * h
        tt, ee = data[det]
        tc = tt + delta[det]
        gc = np.exp(-np.maximum(tc, 0.0) / tau) / tau * (tc >= 0.0)
        s = rc * gc * pa.q_at(q, ee)
        bkg = jl.bkg_density(det, ee)
        mu_b = model.bg[det][0] * (hi - lo)
        pieces.append((mu_per_amp, s, bkg, mu_b))

    def ll_logamp(x):
        amp = math.exp(float(x))
        val = 0.0
        for mu, s, b, mu_b in pieces:
            rates = amp * s + b
            if np.any(~np.isfinite(rates)) or np.any(rates <= 0.0):
                return -1e300
            val += -amp * mu - mu_b + float(np.log(rates).sum())
        return val

    res = minimize_scalar(lambda x: -ll_logamp(x), bounds=(-9.0, math.log(80.0)),
                          method="bounded", options={"xatol": 1e-9})
    xhat = float(res.x); ahat = math.exp(xhat); llmax = -float(res.fun)
    target = llmax - 3.841459 / 2.0
    failures = []
    try:
        lower = math.exp(brentq(lambda x: ll_logamp(x) - target, -9.0, xhat, maxiter=100)) if ll_logamp(-9.0) < target else 0.0
    except Exception as exc:
        lower = None; failures.append("lower:" + repr(exc))
    try:
        upper = math.exp(brentq(lambda x: ll_logamp(x) - target, xhat, math.log(80.0), maxiter=100)) if ll_logamp(math.log(80.0)) < target else math.inf
    except Exception as exc:
        upper = None; failures.append("upper:" + repr(exc))
    return {"ahat": ahat, "llmax": llmax, "lower": lower, "upper": upper, "failures": failures}


def coverage(reps=40, seed=20270101):
    shape = {"fc": 8.0, "tau": 3.5, "mean": 15.0, "alpha": 2.3,
             "delta": {"imb": 0.25, "kamiokande": 0.30, "baksan": 5.547}}
    rng = np.random.default_rng(seed)
    vals, widths, failures, covered = [], [], [], 0
    for j in range(int(reps)):
        try:
            data = _simulate_fixed(shape, int(rng.integers(1, 2**31 - 1)))
            fit = _fixed_shape_fit(data, shape)
            vals.append(fit["ahat"])
            if fit["lower"] is None or fit["upper"] is None or not np.isfinite(fit["upper"]):
                failures.append({"rep": j, "reason": fit["failures"] or ["nonfinite interval"]})
                continue
            widths.append(fit["upper"] - fit["lower"])
            covered += int(fit["lower"] <= shape["fc"] <= fit["upper"])
            if fit["failures"]:
                failures.append({"rep": j, "reason": fit["failures"]})
        except Exception as exc:
            failures.append({"rep": j, "reason": repr(exc)})
    valid = len(widths)
    return {"seed": int(seed), "replicates": int(reps), "valid_intervals": valid,
            "failures": failures, "true_fc": shape["fc"],
            "coverage_95pct": float(covered / valid) if valid else None,
            "mean_hat": float(np.mean(vals)) if vals else None,
            "sd_hat": float(np.std(vals, ddof=1)) if len(vals) > 1 else None,
            "mean_interval_width": float(np.mean(widths)) if widths else None,
            "shape": shape}


def run(outdir, reps=40, starts=4):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); failures = []
    model = WindowProfile(mean_c=15.0, mean_p=12.0, alpha=2.3,
                          clock_mode="local", bkg_free=True)
    try:
        cooling = model.fit_powell(False, starts=starts)
    except Exception as exc:
        cooling = None; failures.append("cooling:" + repr(exc))
    try:
        pulse = model.fit_powell(True, starts=starts)
    except Exception as exc:
        pulse = None; failures.append("pulse:" + repr(exc))
    if cooling and pulse:
        delta_ts = 2.0 * (pulse["loglike"] - cooling["loglike"])
        delta_aic = 2.0 * (len(pulse["raw"]) - len(cooling["raw"])) - delta_ts
    else:
        delta_ts = delta_aic = None
    cov = coverage(reps=reps)
    result = {"metadata": {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                            "python": sys.version, "numpy": np.__version__,
                            "platform": platform.platform(),
                            "source": "2308.01403 Appendix A--C, Tables II--VI",
                            "optimizer": "scipy.optimize.minimize Powell with explicit box bounds",
                            "windows_s": WINDOWS},
              "cooling": cooling, "pulse": pulse, "delta_TS": delta_ts,
              "delta_AIC": delta_aic, "coverage": cov, "failures": failures,
              "runtime_s": time.time() - t0}
    (outdir / "profile_window_results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    lines = ["fixed-window profile analysis", f"runtime_s={result['runtime_s']:.3f}", f"windows={WINDOWS}"]
    if cooling:
        cp = cooling["parameters"]
        lines.append(f"cooling logL={cooling['loglike']:.8f} F_c={cp['F_c_1e52erg']:.6f} tau={cp['tau_s']:.6f} delta={cp['clock_offsets_s']}")
    if pulse:
        pp = pulse["parameters"]
        lines.append(f"pulse logL={pulse['loglike']:.8f} dTS={delta_ts:.6f} dAIC={delta_aic:.6f} F_p={pp['F_p_1e52erg']:.6f} t0={pp['pulse_t_s']:.6f} sigma={pp['pulse_sigma_s']:.6f}")
    lines.append("coverage=" + json.dumps(cov, sort_keys=True))
    lines.append("failures=" + json.dumps(failures, sort_keys=True))
    (outdir / "profile_window_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return result


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=str(ROOT / "results"))
    ap.add_argument("--reps", type=int, default=40)
    ap.add_argument("--starts", type=int, default=4)
    args = ap.parse_args()
    run(args.outdir, reps=args.reps, starts=args.starts)
