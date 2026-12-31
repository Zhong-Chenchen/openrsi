"""Independent AR(1) whitening and restricted-likelihood audit of alarms.json."""
from pathlib import Path
from functools import lru_cache
import json
from math import exp, log, sqrt

import h5py
import numpy as np
from scipy.optimize import brentq
from scipy.signal import detrend

ROOT = Path(__file__).resolve().parents[1]
CAL = json.loads((ROOT / "results/results.json").read_text())["calibration"]
METHODS = ("tangent", "variance", "lag1", "weak_level")


def whitened_loglik(blocks, forcing):
    # Solve the cubic by bracketing its leftmost root. Fit the unknown affine
    # trend in whitened observations and use the determinant identity for REML.
    b = CAL["beta"]
    x = brentq(lambda x: -x**3+b*x+forcing+CAL["mu0"], -5., -sqrt(b/3))
    r = (3*x*x-b)/CAL["inertia_prime"]
    phi = exp(-r)
    var = CAL["sigma_X_per_sqrt_year"]**2/(2*r)
    n = blocks.shape[1]
    design = np.column_stack([np.ones(n), np.arange(n)])
    def whiten(a):
        return np.vstack([a[0]/sqrt(var), (a[1:]-phi*a[:-1])/sqrt(var*(1-phi**2))])
    y, a = whiten(blocks.T), whiten(design)
    coef = np.linalg.solve(a.T @ a, a.T @ y)
    rss = ((y - a @ coef)**2).sum(axis=0)
    det = n*log(var) + (n-1)*log(1-phi**2) + log(np.linalg.det(a.T @ a))
    return -(rss + det)/2


@lru_cache(None)
def audit_scores(key, w):
    with h5py.File(ROOT / "data" / (key+".nc")) as f:
        years, x = f["time"][:].astype(int), f["Transport"][:].astype(float)
    if key.startswith("branch"):
        x, years = x[2:], years[2:]
    if key.startswith("AMOC"):
        x, years = x[450:900], years[450:900]
    chunks = np.array([x[i-w:i] for i in range(w, len(x)+1)])
    residual = detrend(chunks, axis=1)
    ell = whitened_loglik(chunks, .5)-whitened_loglik(chunks, .2)
    rho = np.array([np.corrcoef(row[:-1],row[1:])[0,1] for row in residual])
    return years, x, np.column_stack((ell, np.mean(residual**2,axis=1),rho,-chunks.mean(axis=1)))


def check(table):
    w, p, q, cut = (table[k] for k in ("width","persist","quantile","cutoff"))
    _, _, calibration = audit_scores("AMOC_hysteresis_4400",w)
    thresh = np.percentile(calibration,q*100,axis=0)
    expected = [table["thresholds"][k] for k in METHODS]
    delta = np.max(np.abs(thresh-expected))
    assert delta < 1e-9, delta
    for key, result in table["runs"].items():
        years, data, obs = audit_scores(key,w)
        end = None
        if "RCP" in key and sum(data[-50:]) < 50*cut:
            end = next(int(years[i]) for i in range(19,len(data)) if sum(data[i-19:i+1]) < 20*cut)
        elif key == "qe_half":
            end = 1999 + round((.534-.450)/.00015)
        assert end == result["event"] and abs(float(data[-50:].mean()) - result["final50"]) < 1e-10
        for j, keyscore in enumerate(METHODS):
            flags, streak, observed = [],0,0
            for year, value in zip(years[w-1:], obs[:,j]):
                if "RCP" in key and year<2006:
                    continue
                if end is not None and year>=end:
                    break
                observed += 1
                streak = streak+1 if value>thresh[j] else 0
                if streak >= p:
                    flags.append(int(year))
            row = result["scores"][keyscore]
            assert flags == row["flagged"] and row["monitored"] == observed-p+1
            assert row["first"] == (min(flags) if flags else None)
            leads = [end-t for t in flags if end is not None and 1<=end-t<=100]
            assert row["lead_within100"] == (max(leads) if leads else None)
            assert row["hit100"] == (bool(leads) if end is not None else None)
            assert row["early_or_false_years"] == len(flags)-len(leads)
    print("PASS", w,p,q,cut,"max threshold discrepancy",f"{delta:.3g}")


if __name__=="__main__":
    trials = json.loads((ROOT/"results/alarms.json").read_text())
    assert len(trials)==9 and all(len(test["runs"])==8 for test in trials)
    for trial in trials:
        check(trial)
    print("PASS independent restricted Gaussian likelihood, 288 run-method-settings and all flag dates")
