"""Cross-check event transcription, numerical kernels, profiles and scan results."""
import csv
from hashlib import sha256
import json
from math import exp, log
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.stats import poisson

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import joint_likelihood as jl
from profile_analysis_window import WindowProfile
from verify12792_profile import Audit


def read(name):
    return json.loads((ROOT/"results"/(name+".json")).read_text())


def close(actual, expected, tol=1.e-8):
    assert abs(actual-expected) <= tol, (actual, expected, tol)


def input_check():
    with (ROOT/"data/events.csv").open() as stream:
        events = list(csv.DictReader(stream))
    baseline = json.loads((ROOT/"baseline_results.json").read_text())
    assert len(events) == 30
    for label, key, ref, num, first in (("IMB","imb","IMB",8,1),
                                        ("KII","kamiokande","Kam-II",16,1),
                                        ("Baksan","baksan","BUST",6,0)):
        rows = [e for e in events if e["detector"] == label]
        assert [int(e["event"]) for e in rows] == list(range(first,first+num))
        assert all(float(e["energy_sigma_mev"]) > 0 for e in rows)
        times = [float(e["time_s"]) for e in rows]
        energies = [float(e["energy_mev"]) for e in rows]
        assert times == jl.RAW_EVENTS[key]["times"] == baseline["event_times_seconds"][ref]
        assert energies == jl.RAW_EVENTS[key]["energies"]
    late = [(e["detector"], int(e["event"])) for e in events if int(e["late_flag"])]
    assert late == [("KII",10),("KII",11),("KII",12),("Baksan",4),("Baksan",5)]
    for name, value in zip(("IMB","Kam-II","BUST","LSD"),(6.230197,13.959994,1.521070,.961904)):
        close(baseline["expected_counts_no_deadtime"][name],value,1.e-6)
    check_imb(baseline)
    late = baseline["late_background_poisson"]
    close(late["BUST_exactly2_from_7_to_13s"], poisson.pmf(2, .0345*6))
    close(late["BUST_atleast2_from_7_to_13s"], poisson.sf(1, .0345*6))
    print("PASS 30 event times and energies, 5 target flags, 4 fiducial counts")


def check_imb(baseline):
    """Direct full-range Gauss rule, independent of the incremental integral."""
    x, w = np.polynomial.legendre.leggauss(100)
    c6 = baseline["IMB_C6_zero_shifts"]
    root = 10*min(np.roots([-.02625, .3975, -.59]))
    close(root, c6["zero_MeV"], 1.e-12)
    for cut, count, mean in (
        (19., baseline["expected_counts_no_deadtime"]["IMB"],
         baseline["expected_mean_positron_energy_MeV"]["IMB"]),
        (root, c6["expected_count_no_deadtime"], c6["expected_mean_positron_energy_MeV"]),
    ):
        moments = np.zeros(2)
        for left, right in ((cut, 76.), (76., 200.)):
            e = (left + right + (right-left)*x)/2
            nu = e + 1.293
            rate = jl.imb_eff(e) * jl.ibd_sigma(nu) * jl.nu_gamma_pdf(nu, 12., 2.)
            density = 4.55e32 * (3.49e10/4) * rate
            moments += (right-left)/2 * np.array([w @ density, w @ (e*density)])
        # The second implementation rounds the electron mass to .511 MeV.
        close(moments[0], count, 2.e-8)
        close(moments[1]/moments[0], mean, 2.e-8)
    assert round(count, 1) == 6.4 and round(mean, 1) == 30.1
    print("PASS IMB hard cut and continued polynomial by Gauss quadrature", count, mean)


def response_check():
    grid = np.array([.01, 5., 17., 18., 19., 22., 66., 76., 90.])
    for xi in (-1.,0.,1.):
        for zeta in (-1.,0.,1.):
            expected = []
            for e in grid:
                x = e*(1+.1*zeta)/10.
                poly = -.59 + x*(.3975-.02625*x) if x < 7.6 else .915
                expected.append(max(poly+.05*xi, 0.))
            np.testing.assert_allclose(jl.imb_eff(grid,xi,zeta), expected, atol=1.e-14)
    max_err = 0.
    for det in jl.DETECTORS:
        norm, density, _, _ = jl.detector_response(det,11.5,2.,.5,-.4)
        direct_norm, direct = jl.detector_marks(det,11.5,2.,jl.OBS_GRID,.5,-.4)
        close(norm/direct_norm,1.,1.e-13)
        direct /= np.trapezoid(direct, jl.OBS_GRID)
        max_err = max(max_err, float(np.max(abs(density-direct))))
    assert max_err < 1.e-13
    print("PASS C6 at 81 triples, max block vs full response error",max_err)


def fits_check():
    all_fit = read("likelihood_results")["fits"]
    audit = read("sn-profile-bounded")
    assert audit["source_sha256"] == sha256((ROOT/"joint_likelihood.py").read_bytes()).hexdigest()
    for sample in all_fit.values():
        ts = 2*(sample["cooling_plus_pulse"]["loglike"]-sample["cooling"]["loglike"])
        close(sample["delta_TS_pulse"],ts)
        close(sample["delta_AIC_pulse"],6-ts)
    for i, (name, label) in enumerate((("cooling","best_cooling"),("cooling_plus_pulse","best_pulse"))):
        row = all_fit["all"][name]
        close(row["loglike"],audit[label]["loglike"],1.e-7)
        close(row["loglike"],audit["fine_fixed_parameter_loglikes"][i],2.e-5)
        assert row["parameters"]["alpha"] == 2.
    assert max(x["upper_loglike_gain"] for x in audit["conditional_clock_bounds"].values()) < 1.e-7
    close(audit["delta_TS"],8.06502764)
    close(audit["delta_AIC"],6-audit["delta_TS"])
    clocks = read("clock_sensitivity")
    for name in ("all_zero","baksan_start"):
        fit = clocks[name]
        ts = 2*(fit["pulse"]["loglike"]-fit["cooling"]["loglike"])
        close(fit["delta_TS"],ts)
        close(fit["delta_AIC_fixed_template"],2-ts)
        assert fit["pulse"]["loglike"] <= audit["best_pulse"]["loglike"]+1.e-7
    finite = read("window_replay/profile_window_results")
    profile = WindowProfile(mean_c=15.,mean_p=12.,alpha=2.3,clock_mode="local",bkg_free=True)
    assert profile.windows == {"imb":(0.,5.582),"kamiokande":(0.,13.),"baksan":(-5.247,13.)}
    for name in ("cooling","pulse"):
        row = finite[name]
        close(profile.loglike(row["raw"],name=="pulse"),row["loglike"])
        part = row["parts"]["baksan"]
        close(part["mu_background"],part["beta_background"]*jl.bkg_integral("baksan")*18.247)
    close(finite["delta_AIC"],6-2*(finite["pulse"]["loglike"]-finite["cooling"]["loglike"]))
    assert read("validation_window")["coverage"]["covered"] == 113
    print("PASS profile scores, AIC signs, finite-window integrals, coverage count")


def scans_check():
    scan = read("sn-scan")
    simulated = read("sn-mc")
    grid = read("scan_results")
    assert len(grid["pulse_scan"]["rows"]) == 24
    table = {x["start_s"]:x for x in grid["late_window_scan"]["rows"]}
    for row in scan["windows"]:
        st = row["start"]
        close(row["p"], table[st]["discrete_joint_tail"], 1.e-13)
        close(row["score"],table[st]["joint_tail_product"],1.e-13)
    close(table[7]["discrete_joint_tail"],.0049412930105481,1.e-13)
    for key, start, prob in (("discrete_min_product",7.,.00749010522211),
                             ("continuous_min_product",7.687,.00650899607231)):
        row = scan[key]
        close(row["start"],start)
        close(row["probability"],prob,1.e-13)
        raw = poisson.sf(2,.187*(13-start))*poisson.sf(1,.0345*(13-start))
        close(row["score"],raw,1.e-13)
        assert abs(simulated[key]["z"]) < 3
    gap = read("gap-scan")["cases"]
    z = (3.781/11.085)**3 * (5.313/11.290)**2
    close(gap["fixed_suffix_3_2"]["reference"]["p"], z*(1-log(z)),1.e-14)
    close(gap["all_suffix_pairs"]["reference"]["p"],.52986385160948,1.e-13)
    print("PASS 24 templates, fixed and scanned count tails, two profiles of the observed gaps")


def envelope_check():
    report = read("tail-fraction")
    checked = 0
    for case in report["analyses"]:
        cutoff = report["cutoffs"][int(case["condition_last_KII"])]
        for rec in case["bounds"]:
            tau = rec["tau_s"]
            for label, col in (("fixed","pointwise"),("six","simultaneous_six_starts"),
                               ("all_pairs","arbitrary_starts")):
                bound = rec[col]
                assert not bound["empty"]
                close(bound["maximum"],bound["independent_maximum"],1.e-8)
                total, count, product = 0.,0,1.
                for row in case["observations"]:
                    r = bound["fractions"][row["detector"]]
                    assert 0 <= r <= 1
                    n, w, t = row["n"],row["duration"],row["wait"]
                    def f(x):
                        return exp(-x/tau)
                    s = quad(f,t,w)[0]/quad(f,0,w)[0]
                    product *= ((1-r)*(1-t/w)+r*s)**n
                    total += n*r
                    count += n
                assert product >= cutoff[label]-1.e-12
                if bound["maximum"] < 1.-1.e-10:
                    close(product,cutoff[label],1.e-12)
                close(total/count,bound["maximum"])
                checked += 1
    assert checked == 216
    fits = read("fit-gaps")
    candidate = fits["feasible_cooling"]
    raw = np.asarray(candidate["raw"])
    values = np.r_[raw[:4],raw[7:]]
    independent = Audit(jl)
    value = independent.estimate(values,raw[4:7])[0]
    close(candidate["loglike"],value)
    assert candidate["candidate_p"] > .05 and 0 < candidate["loglike_loss"] < 1
    for fit in (fits["cooling"]["none"],fits["pulse"]["none"],candidate):
        z = fit["observed_product"]
        value = 1-quad(lambda u:4*(1-u)**3*(1-z/u)**11,z,1,epsabs=1.e-12,epsrel=1.e-12)[0]
        close(value,fit["candidate_p"],1.e-10)
    print("PASS",checked,"tail bounds and alternative cooling witness, independent score", value)


if __name__ == "__main__":
    assert __debug__
    input_check()
    response_check()
    fits_check()
    scans_check()
    envelope_check()
    print("PASS PC-12792 local consistency checks")
