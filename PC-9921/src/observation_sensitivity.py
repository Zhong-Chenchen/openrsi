"""Alarm sensitivity to exact annual averages of the stationary OU tangent."""
from functools import lru_cache
import json
from pathlib import Path

import h5py
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.integrate import quad
from scipy.linalg import cho_factor, cho_solve, null_space, toeplitz

import alarms

ROOT = Path(__file__).resolve().parents[1]


def covariance(force, width):
    rate = alarms.decay(force)
    var = alarms.FIT["sigma_X_per_sqrt_year"]**2/(2*rate)
    v = np.empty(width)
    v[0] = var*2*(rate + np.expm1(-rate))/rate**2
    v[1:] = var*np.exp(-rate*(np.arange(1,width)-1))*(-np.expm1(-rate)/rate)**2
    return toeplitz(v)


@lru_cache(None)
def averaged_contrast(width):
    t = np.arange(width,dtype=float)
    basis = null_space(np.stack([np.ones(width),t]))
    pieces = []
    for force in (.2,.5):
        s = basis.T @ covariance(force,width) @ basis
        sign, det = np.linalg.slogdet(s)
        assert sign>0
        pieces.append((np.linalg.inv(s),det))
    (p0,d0),(p1,d1) = pieces
    return basis,(p0-p1)/2,(d0-d1)/2


def independent_scores(blocks, force):
    # Full-covariance GLS plus determinant identity, independent of nullspace.
    n = blocks.shape[1]
    k = covariance(force,n)
    factor = cho_factor(k,lower=True)
    design = np.column_stack((np.ones(n),np.arange(n)))
    ki_d = cho_solve(factor,design)
    ki_y = cho_solve(factor,blocks.T)
    gram = design.T @ ki_d
    coef = np.linalg.solve(gram,design.T @ ki_y)
    residual = blocks.T-design@coef
    q = np.sum(residual*cho_solve(factor,residual),axis=0)
    logdet = 2*np.log(np.diag(factor[0])).sum()+np.linalg.slogdet(gram)[1]
    return -(q+logdet)/2


def main():
    # Independently integrate the covariance kernel before using the formula.
    for force in (.2,.5):
        r = alarms.decay(force)
        var = alarms.FIT["sigma_X_per_sqrt_year"]**2/(2*r)
        for lag in (0,1,2,5):
            integral = quad(lambda delta: (1-abs(delta))*np.exp(-r*abs(lag+delta)),
                            -1,1,points=[0],epsabs=1e-12)[0]*var
            np.testing.assert_allclose(covariance(force,50)[0,lag],integral,rtol=1e-11,atol=1e-12)
    alarms.tangent_contrast = averaged_contrast
    trial = alarms.trial()
    with h5py.File(ROOT/"data/AMOC_hysteresis_4400.nc") as f:
        train = sliding_window_view(f["Transport"][450:900],50)
    threshold = np.percentile(independent_scores(train,.5)-independent_scores(train,.2),95)
    delta = abs(threshold-trial["thresholds"]["tangent"])
    assert delta < 1e-8
    baseline = json.loads((ROOT/"results/alarms.json").read_text())[0]
    out = {}
    for key,run in trial["runs"].items():
        with h5py.File(ROOT/"data"/(key+".nc")) as f:
            t, x = f["time"][:].astype(int),f["Transport"][:]
        if key.startswith("branch_"):
            t,x = t[-500:],x[-500:]
        blocks = sliding_window_view(x,50)
        llr = independent_scores(blocks,.5)-independent_scores(blocks,.2)
        streak,flags = 0,[]
        for year,score in zip(t[49:],llr):
            if "RCP" in key and year<2006:
                continue
            if run["event"] is not None and year>=run["event"]:
                break
            streak = streak+1 if score>threshold else 0
            if streak>=5:
                flags.append(int(year))
        assert flags==run["scores"]["tangent"]["flagged"]
        out[key] = dict(event=run["event"],**run["scores"]["tangent"])
        print(key,"event",run["event"],"annual-average",flags,
              "point-sampled",baseline["runs"][key]["scores"]["tangent"]["flagged"])
    output = dict(annual_average_threshold=threshold,independent_threshold_difference=delta,
                  same_latent_parameters_as_point_fit=True,runs=out)
    (ROOT/"results/observation-sensitivity.json").write_text(json.dumps(output,indent=2)+"\n")
    print("PASS analytic annual-average covariance vs quadrature, full GLS thresholds and all 8 alarm histories")


if __name__=="__main__":
    main()
