"""Independent constant phase witnesses and Gram-matrix enclosures."""
from datetime import datetime, timezone
from pathlib import Path
import json

import numpy as np
from scipy.optimize import minimize

from verify3960_harmonics import amplitudes


def vector(theta):
    return np.r_[1.,np.cos(theta),np.sin(theta)]


def value_and_gradient(theta, gram):
    v = vector(theta)
    g = gram @ v
    return v @ g, 2*(-v[7:]*g[1:7]+v[1:7]*g[7:])


def optimize(gram, sign):
    rng = np.random.default_rng(396002)
    starts = np.vstack([np.zeros(6),rng.uniform(-np.pi,np.pi,size=(32,6))])
    trials = [minimize(value_and_gradient, x, args=(sign*gram,), method="BFGS",jac=True,
                       options={"gtol":1e-10,"maxiter":300}) for x in starts]
    best = min(trials,key=lambda r:r.fun)
    v = vector(best.x)
    w = (sign*gram)@v
    lambdas = (w[1:]*v[1:]).reshape(2,6).sum(axis=0)
    residual = sign*gram - np.diag(np.r_[w[0],lambdas,lambdas])
    floor = min(0.,np.linalg.eigvalsh(residual)[0])
    # A common spectral shift costs 7 times that shift because ||v||^2=7.
    bound = sign*(w[0]+lambdas.sum()+7*(floor-1e-12))
    assert sign*bound <= best.fun+1e-11
    return {"angles":best.x.tolist(), "value":sign*best.fun, "bound":bound,
            "residual_min_eig":float(floor), "max_gradient":float(abs(best.jac).max())}


def check(root, row):
    name = row["file"]
    start, end = row["window"]
    with np.load(root/"observed"/name) as saved, np.load(root/"dns/runs"/name) as data:
        use = (data["time"]>=start)&(data["time"]<end)
        assert np.array_equal(data["time"],saved["time"])
        fh = data["groups"][use,:,4].reshape(-1,9)
        b = data["duk"][use].reshape(-1,9)-fh
        u = data["uk"][use].reshape(-1,9)
        terms = amplitudes(saved["vectors"],saved["coefficients"][use],row["parameters"]["kf"])
    assert abs(fh-terms.sum(axis=1)).max() < 1e-12
    positive, negative = terms[:,:6],terms[:,6:]
    columns = np.concatenate([b[:,None,:],positive+negative,1j*(positive-negative)],axis=1)
    unit = np.sum(abs(u)**2)/row["full"]["total_tau_eq_fixed"]**2
    gram = np.einsum("tij,tkj->ik",columns.conj(),columns).real/unit
    gram = (gram+gram.T)/2
    original = value_and_gradient(np.zeros(6),gram)[0]**-.5
    assert abs(original-row["full"]["total_tau_ratio_fixed"]) < 1e-11
    low,high = optimize(gram,1),optimize(gram,-1)
    for entry in (low,high):
        z = np.exp(1j*np.array(entry["angles"]))
        a = b+np.einsum("tij,i->tj",terms,np.r_[z,z.conj()])
        assert abs(np.sum(abs(a)**2)/unit-entry["value"])<1e-11
    interval = [high["bound"]**-.5,high["value"]**-.5,low["value"]**-.5,
                low["bound"]**-.5 if low["bound"]>0 else None]
    outcome = "crosses" if low["value"]<1<high["value"] else "open"
    if high["bound"]<1:
        outcome = "always above"
    if low["bound"]>1:
        outcome = "always below"
    print(name,outcome,[None if x is None else round(x,5) for x in interval],flush=True)
    return dict(name=name,original=original,ratio_bounds_and_witnesses=interval,
                min_normalized_acceleration_squared=low,max_normalized_acceleration_squared=high,
                outcome=outcome)


if __name__=="__main__":
    archive=Path(__file__).resolve().parent/"round9/replay-3960-20270101T091327Z"
    root=archive/"PC-3960"
    assert json.loads((archive/"report.json").read_text())["verdict"]=="PASS"
    results=[]
    for folder in ("analysis-final-v1","analysis-continuation-final"):
        for row in json.loads((root/"equilibrium"/folder/"results.json").read_text()):
            results.append(check(root,row))
    assert len(results)==13
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output=dict(utc=stamp,seed=396002,random_starts=32,extra_start="zero",
                algorithm="real 13x13 quadratic form, BFGS witnesses, floating dual residuals",
                scope="one six-angle vector for every sample of a window; fixed observed nonforced field",
                results=results)
    (archive/f"constant-{stamp}.json").write_text(json.dumps(output,indent=2)+"\n")
