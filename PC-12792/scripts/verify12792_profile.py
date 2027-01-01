"""Independent conditional clock profiling for the all-event, full-source model.

All input marks are read from the study's joint_likelihood.py. The independent
quadrature and likelihood are checked at the resulting parameter points against
its callable likelihood. Only the exponential clock maximization is exact
conditional on the spectrum, scale and decay parameter. Pulse starts are a
finite sensitivity study, not an exhaustive continuous optimum.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln, ndtr, expit


class Audit:
    def __init__(self, jl, nodes=800):
        self.jl = jl
        self.source = jl.JointLikelihood("all")
        ee = np.linspace(.001, 100., nodes)
        self.e = ee
        self.nu = ee+1.293
        self.lognu = np.log(self.nu)
        weak = -.07056 + .02018*self.lognu - .001953*self.lognu**3
        self.measure = (ee * np.sqrt(np.maximum(0., ee**2-.511**2))
                        * np.exp(weak*self.lognu) * 1.e-43 * (ee[1]-ee[0]))
        self.measure[[0,-1]] *= .5
        self.base = {}
        self.names = ["imb", "kamiokande", "baksan"]
        for index, name in enumerate(self.names):
            time, mark = self.source.events[name]
            det = self.source.detectors[name]
            sigma = det.resolution*np.sqrt(ee)
            kernel = np.exp(-.5*((mark[:,None]-ee)/sigma)**2)/(math.sqrt(2*math.pi)*sigma)
            lo, hi = self.source.bounds(False)[4+index]
            clocks = sorted({lo} | {-float(t) for t in time if lo <= -t <= hi})
            background = jl.bkg_density(name, mark)
            left, right = self.source.windows[name]
            self.base[name] = dict(kernel=kernel, time=time, background=background,
                                   adjustment=det.np_ratio*det.dead_factor,
                                   cost=det.background_rate*(right-left), clocks=np.array(clocks))
        self.fixed_eff = {"kamiokande":jl.kami_eff(ee), "baksan":jl.baksan_eff(ee)}
        self.ref = float(self.spectrum(15., 2.3) @ self.fixed_eff["kamiokande"])

    def spectrum(self, mean, alpha):
        k = 1+alpha
        return self.measure*np.exp(k*math.log(k/mean)-gammaln(k)+alpha*self.lognu-k*self.nu/mean)

    def estimate(self, x, offsets=None):
        loga, logtau, mean, alpha, xi, zeta = x[:6]
        tau = np.exp(logtau)
        signal = self.spectrum(mean,alpha)*np.exp(loga)/self.ref
        efficiencies = dict(self.fixed_eff, imb=self.jl.imb_eff(self.e,xi,zeta))
        loglike, argmax = 0., []
        for j, name in enumerate(self.names):
            obs = self.base[name]
            intensity = signal*efficiencies[name]*obs["adjustment"]
            expected = intensity.sum()
            strength = obs["kernel"] @ intensity
            shifts = obs["clocks"] if offsets is None else np.array([offsets[j]])
            source_times = obs["time"][None,:]+shifts[:,None]
            t = np.maximum(0.,source_times)
            g = np.exp(-t/tau)/tau
            if len(x)>6:
                f, center, width = expit(x[6]), x[7], np.exp(x[8])
                gaussian = np.exp(-.5*((t-center)/width)**2)/(np.sqrt(2*np.pi)*width*ndtr(center/width))
                g = (1.-f)*g + f*gaussian
            intensity_mark = obs["background"] + np.where(source_times>=0, g, 0.)*strength
            with np.errstate(divide="ignore"):
                ll = np.log(intensity_mark).sum(axis=1) - expected - obs["cost"]
            i = np.argmax(ll)
            loglike += ll[i]
            argmax.append(float(shifts[i]))
        return float(loglike), argmax

    def project(self, x, shifts):
        return np.r_[x[:4],shifts,x[4:]]

    def result(self, x, shifts=None):
        ll, shifts = self.estimate(x, shifts)
        raw = self.project(x, shifts)
        other = self.source.loglike(raw,len(x)>6)
        assert abs(ll-other)<1.e-8 or len(self.e)!=800, (ll, other)
        return dict(loglike=ll, study_loglike=other, offsets=shifts, raw=raw.tolist(),
                    parameters=self.source.unpack(raw,len(x)>6))

    def optimize(self, initial, shifts=None):
        bounds = self.source.bounds(len(initial)>6)
        active = bounds[:4]+bounds[7:]
        def objective(y):
            return -self.estimate(y,shifts)[0]
        fit = minimize(objective, initial, method="L-BFGS-B", bounds=active,
                       options={"maxiter":400, "ftol":1.e-12, "maxls":45})
        end = fit.x if fit.fun <= objective(initial) else initial
        return dict(**self.result(end,shifts), nfev=fit.nfev, success=bool(fit.success))

    def free_pulse(self, row):
        # Remain in the onset stratum of the candidate. Boundaries are also
        # included explicitly in the separate onset-only fit.
        original = np.array(row["raw"])
        bounds = self.source.bounds(True)
        for j, name in enumerate(self.names):
            lower = original[4+j]
            upper = min([t for t in self.base[name]["clocks"] if t>lower] + [bounds[4+j][1]])
            bounds[4+j] = (lower, upper)
        def objective(z):
            return -self.estimate(np.r_[z[:4],z[7:]], z[4:7])[0]
        fit = minimize(objective, original, method="L-BFGS-B", bounds=bounds,
                       options={"maxiter":400, "ftol":1.e-12, "maxls":45})
        point = fit.x if fit.fun <= objective(original) else original
        return dict(**self.result(np.r_[point[:4],point[7:]],point[4:7]),
                    nfev=fit.nfev, success=bool(fit.success))

    def clock_bound(self, row, tol=1.e-7):
        """Upper-envelope audit over every clock interval at fixed pulse parameters."""
        x = row["raw"]
        tau, f, center, width = math.exp(x[1]), expit(x[9]), x[10], math.exp(x[11])
        norm = f/(math.sqrt(2*math.pi)*width*ndtr(center/width))
        _, parts = self.source.loglike(x, True, return_parts=True)
        records = {}
        for j, name in enumerate(self.names):
            obs = self.base[name]
            _, energy = self.source.events[name]
            _, marks = self.jl.detector_marks(name, x[2], x[3], energy,
                                               x[7] if j==0 else 0., x[8] if j==0 else 0.)
            signal = parts[name]["mu_signal"]*marks
            ref = parts[name]["loglike"] + parts[name]["mu_signal"] + obs["cost"]
            def envelope(a, b, closed):
                t = obs["time"]
                left = np.maximum(t+a, 0.)
                right = np.maximum(t+b, 0.)
                nearest = np.clip(center, left, right)
                upper = (1-f)*np.exp(-left/tau)/tau + norm*np.exp(-.5*((nearest-center)/width)**2)
                active = t+b>=0 if closed else t+b>0
                return np.log(obs["background"]+signal*upper*active).sum()
            knots = sorted(set(obs["clocks"]) | {self.source.bounds(True)[4+j][1]})
            endpoints = [envelope(s,s,True) for s in knots]
            largest = max(endpoints)
            pending = list(zip(knots, knots[1:]))
            visited = 0
            while pending:
                a, b = pending.pop()
                visited += 1
                ub = envelope(a,b,False)
                if ub <= ref+tol:
                    largest = max(largest, ub)
                    continue
                mid = (a+b)/2
                assert a < mid < b and visited < 100000
                assert envelope(mid,mid,True) <= ref+tol, (name,mid,ref)
                pending.extend([(a,mid),(mid,b)])
            assert largest <= ref+tol
            records[name] = dict(intervals=visited, upper_loglike_gain=largest-ref)
        return records


def run(jl, path):
    audit = Audit(jl)
    starts = [[math.log(a),math.log(t),m,k,xi,zeta] for a,t,m,k,xi,zeta in
              [(22.,2.1,11.6,2.,0.,.95), (12.,3.,14.,2.5,0.,0.), (18.,1.7,12.,2.,-.3,.5)]]
    cooling = [audit.optimize(x) for x in starts]
    best = max(cooling, key=lambda r:r["loglike"])
    print("cooling",best,flush=True)
    x0 = np.array(best["raw"])
    spectral = np.r_[x0[:4],x0[7:]]
    configs = [(11.,1.5), (8.,1.), (9.1,.3), (10.4,.3), (12.44,.3),
               (5.3,.5), (7.687,.2), (11.,3.), (15.,1.5), (17.6,.5)]
    boundary = []
    for tp,width in configs:
        entry = audit.optimize(np.r_[spectral, -1.8, tp, math.log(width)])
        boundary.append(entry)
        print("start",tp,width,"end",entry["loglike"],entry["offsets"],flush=True)
    free = [audit.free_pulse(r) for r in boundary]
    pulse = max(free,key=lambda r:r["loglike"])
    ts = 2*(pulse["loglike"]-best["loglike"])
    assert ts>=-1.e-8 and all(f["loglike"]>=b["loglike"]-1.e-7 for f,b in zip(free,boundary))
    print("pulse",pulse,flush=True)
    fine = Audit(jl,3200)
    def refine(entry):
        z = np.array(entry["raw"])
        return fine.estimate(np.r_[z[:4],z[7:]], z[4:7])[0]
    output = dict(source_sha256=sha256(Path(jl.__file__).read_bytes()).hexdigest(),
                  grid=[800,3200], pulse_starts=configs, onset_cooling=cooling, onset_pulse=boundary,
                  refined_pulse=free, best_cooling=best, best_pulse=pulse, delta_TS=ts,
                  delta_AIC=6-ts, fine_fixed_parameter_loglikes=[refine(best),refine(pulse)],
                  conditional_clock_bounds=audit.clock_bound(pulse))
    path.write_text(json.dumps(output,indent=2)+"\n")
    print("TS", ts, "AIC pulse minus cooling",6-ts, "fine",output["fine_fixed_parameter_loglikes"])


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("study",type=Path)
    parser.add_argument("output",type=Path)
    a = parser.parse_args()
    sys.path.insert(0,str(a.study.resolve()))
    import joint_likelihood
    run(joint_likelihood,a.output)
