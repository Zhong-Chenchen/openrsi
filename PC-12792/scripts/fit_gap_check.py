"""Intersect an all-gap timing confidence set with near-optimal marked fits."""
import argparse
from fractions import Fraction
import json
from math import exp, log
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.special import ndtr

from gap_scan import data, product_cdf
from tail_fraction import scan_cutoff

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import joint_likelihood as jl


def gap_record(times, end, expected):
    remaining = np.array([expected(t) for t in times])
    n = len(times)-1
    raw = (remaining[1:] / remaining[:-1]) ** np.arange(n, 0, -1)
    j = int(np.argmin(raw))
    assert np.all((raw > 0) & (raw <= 1))
    return dict(n=n, end=end, min_score=float(raw[j]),
                gap=[times[j], times[j+1]], scores=raw.tolist())


def evaluate(raw, pulse, condition, audit=False):
    model = jl.JointLikelihood("all")
    ll, parts = model.loglike(raw, pulse, return_parts=True)
    _, tau, _, _, clocks, _, _, frac, center, width = model.unpack(raw, pulse)
    records = {}
    series = data()
    for det, label in (("kamiokande", "KII"), ("baksan", "Baksan")):
        times = [v/1000 for v in series[label]]
        stop = times.pop() if condition in (label, "both") else 13.
        rate = model.detectors[det].background_rate
        mu, shift = parts[det]["mu_signal"], clocks[det]

        def residual(t):
            integral = jl.temporal_interval(t+shift, stop+shift, tau, frac, center, width)
            value = (stop-t)*rate + mu*integral
            if audit:
                def intensity(x):
                    u = x+shift
                    if u < 0:
                        return rate
                    g = (1-frac)*exp(-u/tau)/tau
                    g += frac*exp(-.5*((u-center)/width)**2)/(np.sqrt(2*np.pi)*width*ndtr(center/width))
                    return rate + mu*g
                alt, _ = quad(intensity, t, stop, epsabs=1e-12, epsrel=1e-12,
                              points=[-shift] if t < -shift < stop else [])
                assert abs(value-alt) < 1.e-10
            return value

        records[label] = gap_record(times, stop, residual)
    z = records["KII"]["min_score"]*records["Baksan"]["min_score"]
    result = dict(loglike=ll, raw=list(map(float, raw)), observed_product=z, detectors=records)
    if audit:
        result["candidate_p"] = product_cdf(Fraction(z), records["KII"]["n"],
                                            records["Baksan"]["n"])["p"]
    return result


def witness(initial):
    # One feasible counterexample suffices. Hold the clocks at zero and
    # leave a positive margin from the exact 5% confidence boundary.
    model = jl.JointLikelihood("all")
    active = [0, 1, 2, 3, 7, 8]
    bounds = [model.bounds(False)[i] for i in active]
    threshold = scan_cutoff(11, 4)
    def restore(x):
        raw = np.zeros(9)
        raw[active] = x
        return raw
    def objective(x):
        return -model.loglike(restore(x), False)
    def constraint(x):
        row = evaluate(restore(x), False, "none")
        return log(row["observed_product"]/threshold)-.01
    x0 = np.array(initial)[active]
    fit = minimize(objective, x0, method="SLSQP", bounds=bounds,
                   constraints=[dict(type="ineq", fun=constraint)],
                   options={"ftol":1.e-11, "maxiter":500})
    assert fit.success, fit.message
    point = restore(fit.x)
    assert all(a <= x <= b for x, (a,b) in zip(point, model.bounds(False)))
    result = evaluate(point, False, "none", True)
    assert result["candidate_p"] > .05
    result["loglike_loss"] = model.loglike(initial, False)-result["loglike"]
    result["evaluations"] = fit.nfev
    result["parameters"] = model.unpack(point, False)
    return result


def run():
    fits = json.loads((ROOT/"results/sn-profile-bounded.json").read_text())
    points = {"cooling":fits["best_cooling"]["raw"], "pulse":fits["best_pulse"]["raw"]}
    output = {}
    for model, raw in points.items():
        output[model] = {mode:evaluate(raw, model=="pulse", mode, True)
                         for mode in ("none", "KII", "both")}
        assert abs(output[model]["none"]["loglike"]-fits["best_"+model]["loglike"]) < 1.e-9
    output["feasible_cooling"] = witness(points["cooling"])
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assert __debug__
    report = run()
    args.output.write_text(json.dumps(report, indent=2)+"\n")
    for label in ("cooling", "pulse"):
        print(label, {mode:r["candidate_p"] for mode,r in report[label].items()})
    print("feasible cooling", report["feasible_cooling"])
