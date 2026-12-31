"""Audit transport fits and spatial summaries with an independent block-Newton solver."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from dual_fit import conditional_pair, count_projection, rebalance
from independent_audit import make_distance_grid
from tlc_panel import GEOMETRY, SAMPLES, read_panel
from verify_london_independent import read_inputs


def verify_model(y, x, mask, saved):
    y = np.where(mask,y,0.).astype(float)
    assert int(mask.sum()) == saved["candidate_cells"]
    assert int((y.sum(0)>0).sum()) == saved["informative_cells"]
    assert y.sum((1,2)).tolist() == saved["trips"]
    report, kernels = conditional_pair(y,x,mask)
    assert report["components"] == saved["conditional_components"]
    delta = report["coef"][0]
    pair_err = abs(delta-saved["pair_change"])
    margin = np.max([np.max(abs(kernels.sum(ax)-y.sum(ax))/np.maximum(1.,y.sum(ax)))
                     for ax in (1,2)])
    moment = float(np.max(np.abs(((kernels-y)*x).sum((1,2)))/y.sum((1,2))))
    # Refit the observed matrices plus both transported alternatives. A
    # diagonal kernel already has the required margins by the pair scores.
    table = np.empty((2,2))
    max_score = report["score"]
    for t in range(2):
        estimate,_ = count_projection(y[t],x,mask)
        scaled, other = rebalance(kernels[1-t],y[t],mask)
        alt,_ = count_projection(other,x,mask)
        table[t,t] = estimate["coef"][0]
        table[t,1-t] = alt["coef"][0]
        max_score = max(max_score,estimate["score"],scaled["score"],alt["score"])
    error = float(np.max(abs(table - saved["projection_table"])))
    m = np.diff(table,axis=0).mean()
    k = np.diff(table,axis=1).mean()
    components = max(abs(m-saved["margin_component"]),abs(k-saved["kernel_component"]))
    if max(error, components, pair_err, moment, margin)>2e-7 or max_score>5e-12:
        raise ArithmeticError((error, components, pair_err, moment, margin, max_score))
    assert min(np.diff(table,axis=1).ravel()*np.sign(delta)) > 0
    return dict(pair_error=pair_err,table_error=error,component_error=float(components),
                margin=float(margin),moment=moment, max_score=max_score)


def fit_group(cubes, x, initial, group, runs, pilot=False):
    results = []
    for entry in runs:
        mask = initial.copy()
        if entry["block"] >= 0:
            keep = group != entry["block"]
            mask &= keep[:,None] & keep[None,:]
        assert not entry["separated"]
        for _ in range(len(x)*2):
            previous = mask.copy()
            for pair in cubes.values():
                z = pair*mask
                mask &= (z.sum(2).min(0)>0)[:,None] & (z.sum(1).min(0)>0)[None,:]
            if np.array_equal(previous,mask):
                break
        for label, pair in cubes.items():
            saved = entry["fits"][label]
            out = verify_model(pair, x, mask, saved)
            results.append(dict(block=entry["block"],sample=label,**out))
        if pilot:
            break
    return results


def recount_jackknife(v):
    errors = []
    for sample,methods in v["paired_delete_geography"].items():
        for measure,info in methods.items():
            x = [r["fits"][sample][measure] for r in v["deletions"]]
            assert len(x) == 8
            errors.extend([abs(info["se"] - np.std(x)*np.sqrt(7)),
                           abs(info["min"] - min(x)),abs(info["max"] - max(x))])
    assert max(errors) < 1e-12
    return float(max(errors))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot",action="store_true")
    ap.add_argument("--out",type=Path,required=True)
    args = ap.parse_args()
    results = {"complete":False,"pilot":args.pilot,"checks":{}}
    def save(key, records):
        results["checks"][key] = records
        tmp = args.out.with_suffix(".partial.json")
        tmp.write_text(json.dumps(results,indent=2)+"\n")
        tmp.replace(args.out)
        print(datetime.now(timezone.utc).isoformat(),key,len(records),flush=True)

    reference = json.loads(Path("results/margin_transport.json").read_text())
    q2 = json.loads(Path("results/q2_7d.json").read_text())
    assert reference["complete"] and q2["complete"]
    _,_,d,y = read_inputs(Path(".cache/london_14159"))
    original = json.loads(Path("results/london_independent.json").read_text())
    blocks = np.empty(32,dtype=int)
    for k, part in enumerate(original["blocks"]):
        blocks[[original["zones"].index(n) for n in part]] = k
    mask = (d>=2)&(d<=50)
    london = reference["london"]
    records = fit_group({"commute":y},np.log(np.where(mask,d,1)),mask,blocks,
                        [london["full"],*london["deletions"]],args.pilot)
    results["max_jackknife_error"] = max(recount_jackknife(v) for v in [london,*reference["nyc"].values()])
    save("London",records)
    ids,x,eligible = make_distance_grid(GEOMETRY)
    monthly = {}
    fixed = []
    periods = [(y,m) for y in range(2019,2026) for m in (1,4)]
    extra = [(y,m) for y in [2023,2024,2025] for m in [5,6]]
    band = eligible.copy()
    for times in (periods,extra):
        for y,m in times:
            monthly[y,m] = read_panel(y,m,ids).sum(axis=1,dtype=np.int64)
        for _ in range(260):
            before = band.copy()
            for data in monthly.values():
                z = data[0] * band
                band &= (z.sum(1)>0)[:,None] & (z.sum(0)>0)[None,:]
            if np.array_equal(before,band):
                break
        fixed.append(band.copy())
    assert [int(mask.sum()) for mask in fixed] == [32707,32138]
    group = np.full(len(ids),-1)
    for k, member in enumerate(reference["blocks"]):
        group[np.isin(ids,member)] = k
    assert np.min(group) == 0
    for key, v in reference["nyc"].items():
        if args.pilot and key != "04_2023_2025":
            continue
        m,a,b = map(int,key.split("_"))
        pairs = np.stack([monthly[y,m] for y in (a,b)]).transpose(1,0,2,3)
        save("NYC_"+key,fit_group(dict(zip(SAMPLES,pairs)),x,fixed[0],group,
                                 [v["full"],*v["deletions"]],args.pilot))
    for key, item in q2["comparisons"].items():
        if args.pilot and key != "2023_2025_quarter":
            continue
        a,b,m = key.split("_")
        months = [4,5,6] if m == "quarter" else [int(m)]
        pairs = np.stack([sum(monthly[y,t] for t in months)
                          for y in (int(a),int(b))]).transpose(1,0,2,3)
        save("Q2_"+key,fit_group(dict(zip(SAMPLES,pairs)),x,fixed[1],None,[item]))
    all_fits = [r for rows in results["checks"].values() for r in rows]
    assert len(all_fits)==(7 if args.pilot else 261)
    results["maxima"] = {k:max(r[k] for r in all_fits) for k in all_fits[0] if k not in ("block","sample")}
    results["fit_count"] = len(all_fits)
    results["complete"] = True
    args.out.write_text(json.dumps(results,indent=2)+"\n")
    print(results["maxima"],flush=True)


if __name__ == "__main__":
    main()
