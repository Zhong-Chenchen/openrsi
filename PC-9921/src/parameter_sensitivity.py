"""Perturb surrogate calibration; independently audit every tangent flag."""
import json
from pathlib import Path

import h5py
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

import analyze
import alarms
import verify_alarms

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = json.loads((ROOT/"results/results.json").read_text())["calibration"]
PRIMARY = json.loads((ROOT/"results/alarms.json").read_text())[0]


def independent_flags(cal, near, key, threshold, event):
    verify_alarms.CAL = cal
    with h5py.File(ROOT/"data"/(key+".nc")) as f:
        t = f["time"][:].astype(int)
        x = f["Transport"][:].astype(float)
    if key.startswith("branch_"):
        t,x = t[-500:],x[-500:]
    blocks = sliding_window_view(x, 50)
    score = (verify_alarms.whitened_loglik(blocks, near)
             - verify_alarms.whitened_loglik(blocks, .2))
    flags, streak = [], 0
    for year, val in zip(t[49:], score):
        if "RCP" in key and year < 2006:
            continue
        if event is not None and year >= event:
            break
        streak = streak+1 if val > threshold else 0
        if streak >= 5:
            flags.append(int(year))
    return flags


def main():
    transport, _ = analyze.load_series()
    # Endpoint states are kept fixed: this probes input sensitivity, not a
    # claim that those states were observed at each alternative static fold.
    specs = [(v,.093,.025) for v in (.495,.505,.515,.525)]
    specs += [(.525,v,.025) for v in (.075,.110)]
    specs += [(.525,.093,v) for v in (.010,.050)]
    outputs = []
    for fold, recovery, gap in specs:
        pars = analyze.parameters(fold,recovery,REFERENCE["state_fold"],REFERENCE["state_recovery"])
        inertia, sigma, _, _, _, _ = analyze.fit(transport,pars)
        cal = dict(REFERENCE, fold_forcing=fold,recovery_forcing=recovery,
                   beta=pars[0],a0=pars[1],a1=pars[2],mu0=pars[3],
                   inertia_prime=inertia,sigma_X_per_sqrt_year=sigma)
        alarms.FIT = cal
        alarms.FORCE_NEAR = fold-gap
        alarms.tangent_contrast.cache_clear()
        trial = alarms.trial()
        np.testing.assert_allclose([trial["thresholds"][k] for k in ("variance","lag1","weak_level")],
                                   [PRIMARY["thresholds"][k] for k in ("variance","lag1","weak_level")],atol=1e-12)
        train = sliding_window_view(transport[450:900],50)
        verify_alarms.CAL = cal
        training_score = (verify_alarms.whitened_loglik(train,fold-gap)
                          - verify_alarms.whitened_loglik(train,.2))
        check_threshold = np.percentile(training_score,95)
        delta = abs(check_threshold-trial["thresholds"]["tangent"])
        assert delta < 1e-8, delta
        tangents = {}
        for key, run in trial["runs"].items():
            score = run["scores"]["tangent"]
            independent = independent_flags(cal,fold-gap,key,check_threshold,run["event"])
            assert independent == score["flagged"], (fold,recovery,gap,key)
            tangents[key] = dict(event=run["event"], **score)
        result = dict(fold=fold,recovery=recovery,gap=gap,near=fold-gap,
                      beta=pars[0],a0=pars[1],a1=pars[2],mu0=pars[3],
                      inertia_prime=inertia,sigma=sigma,
                      rate_reference=alarms.decay(.2),rate_near=alarms.decay(fold-gap),
                      threshold=trial["thresholds"]["tangent"],
                      max_independent_threshold_error=delta, runs=tangents)
        outputs.append(result)
        hit = sum(tangents[k]["hit100"] for k in alarms.RCP if tangents[k]["event"] is not None)
        false = len(tangents["0600_RCP45"]["flagged"])
        print("fold/recovery/gap",fold,recovery,gap,"inertia",inertia,"sigma",sigma,
              "rates",result["rate_reference"],result["rate_near"],
              "RCP hits",hit,"/3, recovery false years",false,
              "half-rate lead",tangents["qe_half"]["lead_within100"],"audit error",delta)
    (ROOT/"results/parameter-sensitivity.json").write_text(json.dumps(outputs,indent=2)+"\n")
    print("PASS 8 sensitivity settings, fixed control thresholds and 64 independently recomputed tangent flag histories")


if __name__ == "__main__":
    main()
