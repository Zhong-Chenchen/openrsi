"""Exploratory proxy-only maximum-mark test with coupled rate envelopes.

The IMB overlap variants assume a lower fraction of coincident signal fluence
in IMB live time; they are not established by the local detector clocks.
"""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import gammainc, gammaincinv

ROOT = Path(__file__).resolve().parents[1]
MASS = (2.14, .280, 6.80)
PARTS = 1024
SLOPES = np.linspace(0., 1., 129)
IMB_SLOPES = np.linspace(0., 24., 385)
# Fractions of signal fluence, not fractions of elapsed clock time.  With no
# demonstrated coincident live exposure the appropriate default is zero.
OVERLAPS = (0.,.5,1.)


def projected_minima():
    """Mandatory per-template signal in the two counters and an IMB stress model."""
    spectra = {}
    with (ROOT/"data/akaho_rates.csv").open() as stream:
        for row in csv.DictReader(stream):
            key = "_".join([row["mass_solar"],row["ordering"],row["mdot_milli_solar_per_s"]])
            assert int(row["bin_low_MeV"]) == len(spectra.setdefault(key,[]))
            mass = float(row["bin_per_s"])-float(row["per_plot_unit"])-1.e-8
            spectra[key].append(max(0.,mass))
    e = np.maximum(0.,np.arange(70)-1.293)
    kam = np.zeros(70)
    x = e[e>4.]
    kam[e>4.] = .932/np.hypot(1.,34./((x-3.)*(x-4.)))
    bak = -.8*np.expm1(-(e/10.17)**9)
    # Lower end of both IMB trigger-shift boxes and 86% effective live time.
    x = .09*e
    imb = .86*np.maximum(0.,.3975*x-.02625*x*x-.64)
    matrix = np.array([kam,bak,imb])
    matrix[:,e<.511] = 0
    rates = matrix * np.array(MASS)[:,None]/(32.5*25)
    return {name: rates @ np.array(mass) for name,mass in spectra.items()}


def last_cdf(mu, t):
    """CDF of Q_N(Lambda(Y_max)), missing if N=0, Q_n(x)=P(Pois(x)>=n)."""
    out = np.zeros_like(mu)
    pending = np.ones(mu.shape, dtype=bool)
    term = np.exp(-mu)
    for n in range(1,100):
        # All subsequent ranks cross for any mark when their count tails are <= t.
        rest = gammainc(n,mu)
        final = (rest <= t) & pending
        out[final] += rest[final]
        pending[final] = False
        if not np.any(pending):
            return out
        x = gammaincinv(n,t[pending])
        # term = exp(-mu)/n! for the count-n contribution.
        term /= n
        out[pending] += term[pending]*x**n
    raise ArithmeticError("unclosed last-rank tail")


def envelope(case, lower, names, d):
    """Upper soft rate vs detected signal and lower coincident IMB expectation."""
    duration = case["duration"]
    bg = case["groups"]["any"]["no_signal"]["detectors"][d]
    b = bg["total_mean"]
    bsoft = bg["soft_counts"][-1]
    min_signal = duration*np.array([lower[name][d] for name in names])
    min_imb = duration*np.array([lower[name][2] for name in names])
    trials = [case["templates"][name] for name in names]
    signals = [t["joint"]["detectors"][d] for t in trials]
    S = np.array([r["total_mean"]-b for r in signals])
    soft = np.array([r["soft_counts"][-1]-bsoft for r in signals])
    idx = len(case["marks"][0])-1 if d == 0 else -1
    P = np.array([t["cdf"][idx] for t in trials])
    assert np.all(S >= min_signal-1.e-12) and np.all(P <= 1.)
    a = SLOPES[:,None]
    # Both soft <= A and soft <= P*s hold. For each line use the smaller of
    # their upper intercepts, then maximize over the templates and zero signal.
    intercept = np.minimum(soft-a*min_signal, np.maximum(P-a,0.)*S)
    intercept = np.maximum(0.,intercept.max(axis=1))+1e-12
    i_intercept = np.maximum(0.,(IMB_SLOPES[:,None]*S-min_imb).max(axis=1))+1e-12
    return dict(n=len(case["marks"][d]), background=b, bsoft=bsoft,
                maximum=float(max(S)), intercept=intercept, imb_intercept=i_intercept)


def cover(env, parts, unknown=False, outer=False, extra=0.):
    """Cover every allowed total mean by intervals, including the no-signal end."""
    b = env["background"]
    soft = b if unknown else env["bsoft"]
    if outer:
        b *= .1055/.0345
        soft *= .1055/.0345
    edges = np.linspace(0.,env["maximum"]+extra,parts+1)
    lo, hi = edges[:-1], edges[1:]
    lines = env["intercept"][:,None] + SLOPES[:,None]*hi
    lines += (1-SLOPES[:,None])*extra
    cumulative = soft+np.minimum(hi,lines.min(axis=0))
    mu = b+hi
    score = gammainc(env["n"], cumulative)
    cap = -np.expm1(-mu)
    bound = np.minimum(cap,np.exp(hi-lo)*last_cdf(mu,score))
    imb_lines = IMB_SLOPES[:,None]*(lo-extra)-env["imb_intercept"][:,None]
    imb = np.maximum(0.,imb_lines.max(axis=0))
    assert np.all(bound>0.) and np.all(bound<=cap)
    return dict(lo=b+lo,hi=mu,bound=bound,cap=cap,imb=imb,soft=cumulative)


def joint(envelopes, parts, unknown=False, outer=False, extra=0.):
    first, second = [cover(e,parts,unknown,outer and d==1,extra) for d,e in enumerate(envelopes)]
    best = {o:dict(upper=-1.) for o in OVERLAPS}
    # Slabs avoid a quadratic memory footprint on finer audits.
    for start in range(0,parts,64):
        sl = slice(start,start+64)
        p = first["bound"][sl,None]*second["bound"]
        top = first["cap"][sl,None]*second["cap"]
        pair = p*(1+np.log(top/p))
        needed = np.maximum(first["imb"][sl,None],second["imb"])
        for o in OVERLAPS:
            values = pair*np.exp(-o*needed)
            i,j = np.unravel_index(values.argmax(),values.shape)
            if values[i,j] > best[o]["upper"]:
                best[o] = dict(upper=float(values[i,j]),imb_lower=float(o*needed[i,j]),
                               maximizing_boxes=[{k:float(x[k][m]) for k in x}
                                                for x,m in [(first,start+i),(second,j)]])
    return {str(o):v for o,v in best.items()}


def run(data):
    lower = projected_minima()
    results = {}
    for key, case in data.items():
        if not key.startswith("envelope"):
            continue
        cases = {}
        for group in ("any","normal","inverted"):
            names = [n for n in lower if group=="any" or group in n]
            env = [envelope(case,lower,names,d) for d in range(2)]
            cases[group] = joint(env,PARTS)
            if group=="any":
                cases["unknown"] = joint(env,PARTS,unknown=True)
                cases["outer"] = joint(env,PARTS,outer=True)
                if key=="envelope":
                    cases["fine"] = joint(env,4*PARTS)
                    cases["coarse"] = joint(env,PARTS//4)
                    for extra in (.01,.025,.05,.10,.20,.50):
                        cases[f"extra_{extra}"] = joint(env,PARTS,extra=extra)
                    for o in OVERLAPS:
                        tag = str(o)
                        assert cases["coarse"][tag]["upper"] >= cases["any"][tag]["upper"]-1.e-10
                        assert cases["any"][tag]["upper"] >= cases["fine"][tag]["upper"]-1.e-10
        results[key] = cases
        for k,r in cases.items():
            print(key,k,[round(v["upper"],8) for v in r.values()])
    starts = ["envelope", "envelope_start_6", "envelope_start_8", "envelope_start_9"]
    # Four starts fixed for this sensitivity exercise. Both maximization rules
    # were studied after inspecting the records. Retain their family cost.
    scans = [data[key]["groups"]["any"]["joint"]["all_ranks"] for key in starts]
    max_only = {str(o):min(1.,4*min(results[key]["any"][str(o)]["upper"]
                                   for key in starts)) for o in OVERLAPS}
    eight = min(1.,2*max_only["0.0"],8*min(scans))
    return dict(parts=PARTS,overlap_fractions=OVERLAPS,
                minimum_rates={n:q.tolist() for n,q in lower.items()},cases=results,
                four_starts_maximum_only=max_only,eight_tests_no_imb=eight)


if __name__=="__main__":
    assert __debug__
    data=json.loads(Path(sys.argv[1]).read_text())
    result=run(data)
    Path(sys.argv[2]).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
