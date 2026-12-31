"""Rebuild dates, all summaries and paired Q2 estimates with alternative solvers."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from dual_fit import count_projection
from independent_audit import make_distance_grid
from pair_effects import fit_pair
from selection_common_support import write_output
from tlc_panel import GEOMETRY, SAMPLES, grid_path, read_panel
from validate_tlc_inputs import digest_file


def load(name):
    return json.loads(Path(f"results/{name}.json").read_text())


def regenerate(year, reps, seed):
    # Draw start positions in the order used by the archived experiment.
    # Generate dates directly and count how often each index occurs.
    rng = np.random.Generator(np.random.PCG64([seed, year, 2, 91, 7]))
    starts = rng.integers(0, 91, size=reps*13)
    rows = []
    for row in starts.reshape(reps, 13):
        dates = [(begin + t) % 91 for begin in row for t in range(7)]
        assert np.bincount(np.array(dates) % 7).tolist() == [13]*7
        rows.append(np.bincount(dates, minlength=91))
    return np.asarray(rows, dtype=float)


def check_summaries(ppml, pairs):
    errors = []
    gamma = {(r["year"], r["sample"]):
             np.r_[r["gamma"], r["weekday_standardized"], r["first_28_days"], r["samples"]]
             for r in ppml["records"]}
    monthly = {(r["year"], r["month"], r["sample"]):r["gamma"] for r in ppml["months"]}
    sign_counts = {}
    for key, reports in ppml["summary"].items():
        a,b = map(int, key.split("_"))
        for label, saved in reports.items():
            sample = label.removesuffix("_minus_filtered")
            delta = gamma[b,sample] - gamma[a,sample]
            months = np.array([monthly[b,m,sample]-monthly[a,m,sample] for m in (4,5,6)])
            if label != sample:
                delta -= gamma[b,"filtered"]-gamma[a,"filtered"]
                months -= [monthly[b,m,"filtered"]-monthly[a,m,"filtered"] for m in (4,5,6)]
            expected = np.r_[delta[:3], np.percentile(delta[3:], [2.5,50,97.5]),
                             delta[3:].std(ddof=1), months, months.mean()]
            found = np.r_[saved["point"], saved["weekday_standardized"], saved["first_28_days"],
                          saved["percentiles"], saved["sd"], saved["month_changes"],
                          saved["equal_month_change"]]
            errors.append(float(np.abs(expected-found).max()))
    for label,saved in pairs["summary"].items():
        sample = label.removesuffix("_minus_filtered")
        def value(record):
            fitted = record["fits"]
            contrast = fitted[sample]["delta"]
            if label != sample:
                contrast -= fitted["filtered"]["delta"]
            return contrast
        dd = np.array(list(map(value, pairs["draws"])))
        space = np.array(list(map(value, pairs["spatial"])))
        sign_counts[label] = [int((dd < 0).sum()), int((dd == 0).sum()), int((dd > 0).sum())]
        jack = np.sqrt((len(space)-1)/len(space) * np.sum((space-space.mean())**2))
        expected = np.r_[value(pairs["point"]), jack, min(space), max(space),
                         dd.std(ddof=1), np.percentile(dd, [2.5,50,97.5])]
        found = np.r_[saved["point"],saved["block_se"],saved["block_range"],
                      saved["date_sd"],saved["date_quantiles"]]
        errors.append(float(np.abs(expected-found).max()))
    assert len(errors) == 20 and max(errors) < 1e-12
    return dict(count=len(errors), max_error=max(errors), negative_zero_positive=sign_counts)


def load_daily(ids, mask, year):
    # Keep only in-band cells for the selected year.
    return np.concatenate([read_panel(year,m,ids)[:,:,mask] for m in (4,5,6)], axis=1).astype(float)


def setup(ids, band):
    initial = band.copy()
    matrices = []
    for source in ("tlc_panel", "q2_panel"):
        for rec in load(source)["records"]:
            year, month = rec["year"], rec["month"]
            assert digest_file(grid_path(year,month)) == rec["panel_sha256"]
            matrices.append(read_panel(year, month, ids)[0].sum(0, dtype=np.int64))
    assert len(matrices)==20
    while True:
        old = initial.copy()
        for raw in matrices:
            grid = raw*initial
            initial[grid.sum(1)==0,:] = False
            initial[:,grid.sum(0)==0] = False
        if np.array_equal(initial,old):
            return initial


def verify_draw(counts, x, initial, expected, pair):
    # PPML at a zero margin has a unique limiting prediction of zero there.
    differences = []
    common = initial.copy()
    for k in range(3):
        for t in range(3):
            grid = counts[t,k]
            active = initial & (grid.sum(1)>0)[:,None] & (grid.sum(0)>0)[None,:]
            if t != 1:
                common &= active
            fit,_ = count_projection(grid, x, active)
            differences.append(abs(fit["coef"][0]-expected[t,k]))
    while True:
        old = common.copy()
        for grid in counts[[0,2]].reshape(-1,*initial.shape):
            z = grid*common
            common &= (z.sum(1)>0)[:,None] & (z.sum(0)>0)[None,:]
        if np.array_equal(old,common):
            break
    assert int(common.sum()) == pair["retained"] and not pair["removed"]
    pair_errors = []
    for k,s in enumerate(SAMPLES):
        fit = fit_pair(counts[0,k],counts[2,k],x,common)
        assert fit["converged"] and not fit["separated_cells_excluded"]
        ref = pair["fits"][s]
        assert [fit["early_trips_used"],fit["late_trips_used"]] == ref["trips"]
        assert fit["informative_cells_used"] == ref["informative"]
        pair_errors.append(abs(fit["delta_gamma_later_minus_earlier"]-ref["delta"]))
    assert max(differences + pair_errors)<2e-7
    return dict(max_ppml=max(differences),max_pair=max(pair_errors),candidate=int(common.sum()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all",action="store_true")
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    p = load("q2_7d")
    b = load("q2_pair_7d")
    assert p["complete"] and b["complete"]
    count = p["metadata"]["reps"]
    assert count == len(b["draws"]) == 500 and len(b["spatial"]) == 8
    seed = p["metadata"]["seed"]
    assert seed == b["metadata"]["seed"]
    ids,x,band = make_distance_grid(GEOMETRY)
    support = setup(ids,band)
    target = p["metadata"]["support"]
    assert ids[support.any(1)].tolist()==target["origin_ids"]
    assert ids[support.any(0)].tolist()==target["destination_ids"]
    assert int(support.sum())==target["cells"]==32138
    selected = [k for k,r in enumerate(b["draws"]) if r["lost"]]
    indices = [-1,*(range(count) if args.all else sorted(set([0,count-1,*selected])))]
    meta = dict(sources={name:digest_file(Path(f"results/{name}.json"))
                         for name in ("q2_7d","q2_pair_7d")},
                hashes={name:digest_file(Path(f"src/{name}.py"))
                        for name in ("check_q2_draws","dual_fit","pair_effects")},
                reduced_draws=selected, indices=indices, seed=seed)
    if args.out.exists():
        audit = json.loads(args.out.read_text())
        assert audit["metadata"]==meta
    else:
        audit = dict(metadata=meta, complete=False, summaries=check_summaries(p,b), fits=[])
    assert [r["index"] for r in audit["fits"]] == indices[:len(audit["fits"])]
    bootstrap = {(r["year"],r["sample"]):r for r in p["records"]}
    weights = []
    daily = []
    expected = []
    for y in (2023,2024,2025):
        days = load_daily(ids,support,y)
        for s,grid in zip(SAMPLES,days):
            assert grid.sum(1).tolist()==bootstrap[y,s]["by_day"]
        daily.append(days)
        weights.append(np.vstack([regenerate(y,count,seed),np.ones(91)]))
        expected.append([bootstrap[y,s]["samples"]+[bootstrap[y,s]["gamma"]] for s in SAMPLES])
    predictions = np.array(expected)
    counts = np.zeros((3,3,*support.shape))
    for k in indices[len(audit["fits"]):]:
        for t in range(3):
            counts[t][:,support] = weights[t][k] @ daily[t]
        original = b["point"] if k==-1 else b["draws"][k]
        record = verify_draw(counts,x,support,predictions[:,:,k],original)
        audit["fits"].append(dict(index=k,**record))
        if k < 3 or k in selected or (k+1)%10==0:
            write_output(args.out,audit)
            print(datetime.now(timezone.utc).isoformat(),k,record,flush=True)
    audit["complete"] = True
    audit["maxima"] = {key:max(v[key] for v in audit["fits"]) for key in ("max_pair","max_ppml")}
    write_output(args.out,audit)
    print(audit["summaries"],audit["maxima"],flush=True)


if __name__=="__main__":
    main()
