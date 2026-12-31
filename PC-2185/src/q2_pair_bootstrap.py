"""Pair changes and paired selection contrasts on common Q2 date/space draws."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from dual_fit import conditional_pair
from independent_audit import make_distance_grid
from pair_effects import (make_design, no_separation_certificate, restrict_margins,
                          separation_check)
from q2_longitudinal import quarter_draws
from selection_common_support import write_output
from tlc_panel import GEOMETRY, SAMPLES, grid_path, read_panel
from validate_tlc_inputs import digest_file


def common_mask(cubes, x, initial):
    """Delete the union of separated cells across samples, repairing incident margins."""
    mask = initial.copy()
    omitted = []
    for _ in range(20):
        mask,_ = restrict_margins(*cubes[0],mask)
        removed = []
        for s,(a,b) in zip(SAMPLES,cubes):
            origins = np.flatnonzero(mask.any(1))
            destinations = np.flatnonzero(mask.any(0))
            cert = no_separation_certificate(a,b,x,mask,origins,destinations)
            if cert["certified"]:
                continue
            design,i,j,*_ = make_design(a,b,x,mask)
            check = separation_check(design,a[i,j],b[i,j],cert)
            removed.extend((s,int(i[t]),int(j[t])) for t in check.get("selected_rows",[]))
        if not removed:
            return mask, omitted
        for _,i,j in removed:
            mask[i,j] = False
        omitted.extend(removed)
    raise ArithmeticError("Exclusions failed to stabilize")


def refit(cubes,x,initial):
    mask, removed = common_mask(cubes,x,initial)
    fitted = {}
    for sample, counts in zip(SAMPLES,cubes):
        result,_ = conditional_pair(counts,x,mask)
        informative = ((counts.sum(0)>0)&mask).sum()
        fitted[sample] = dict(delta=result["coef"][0], score=result["score"],
                              margin_error=result["margin_error"], informative=int(informative),
                              trips=counts[:,mask].sum(1).tolist())
    return dict(retained=int(mask.sum()), lost=int(initial.sum()-mask.sum()), removed=removed,
                fits=fitted)


def estimates(rows):
    arrays = {s:np.array([r["fits"][s]["delta"] for r in rows]) for s in SAMPLES}
    for s in SAMPLES[1:]:
        arrays[s+"_minus_filtered"] = arrays[s]-arrays["filtered"]
    return arrays


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int,default=500)
    ap.add_argument("--out",type=Path,required=True)
    args = ap.parse_args()
    qfile = Path("results/q2_7d.json")
    q2 = json.loads(qfile.read_text())
    cfg = q2["metadata"]
    assert q2["complete"] and 2 <= args.reps <= cfg["reps"]
    ids,x,eligible = make_distance_grid(GEOMETRY)
    initial = (eligible & np.isin(ids,cfg["support"]["origin_ids"])[:,None]
               & np.isin(ids,cfg["support"]["destination_ids"])[None,:])
    assert int(initial.sum()) == cfg["support"]["cells"]
    meta = dict(years=[2023,2025], cells=int(initial.sum()), seed=cfg["seed"],reps=args.reps,
                source=digest_file(qfile), scripts={s:digest_file(Path(f"src/{s}.py")) for s in
                ("dual_fit","pair_effects","q2_longitudinal","q2_pair_bootstrap")})
    hashes = {}
    for source in ("tlc_panel","q2_panel"):
        doc = json.loads(Path(f"results/{source}.json").read_text())
        hashes.update({(r["year"],r["month"]):r["panel_sha256"] for r in doc["records"]})
    weights = []
    days = []
    for year in meta["years"]:
        blocks = []
        for month in (4,5,6):
            assert digest_file(grid_path(year,month)) == hashes[year,month]
            panels = read_panel(year,month,ids)
            blocks.append(panels[:,:,initial])
            del panels
        days.append(np.ascontiguousarray(np.concatenate(blocks,axis=1),dtype=np.float64))
        weights.append(quarter_draws(year,args.reps,cfg["seed"])[3:])
        del blocks

    def make_counts(rep):
        out = np.zeros((3,2,*initial.shape))
        for idx, grid in enumerate(days):
            w = np.ones(91) if rep < 0 else weights[idx][rep]
            out[:,idx,initial] = w @ grid
        return out

    if args.out.exists():
        report = json.loads(args.out.read_text())
        assert report["metadata"] == meta
    else:
        baseline = make_counts(-1)
        point = refit(baseline,x,initial)
        original = q2["comparisons"]["2023_2025_quarter"]["fits"]
        for sample,rec in point["fits"].items():
            assert abs(rec["delta"]-original[sample]["pair_change"]) < 1e-8
        deletions = []
        for group in json.loads(Path("results/margin_transport.json").read_text())["blocks"]:
            keep = ~np.isin(ids,group)
            deletion = refit(baseline,x,initial & keep[:,None] & keep[None,:])
            deletions.append(deletion)
        report = dict(metadata=meta,point=point,spatial=deletions,draws=[],complete=False)
        write_output(args.out,report)
    for rep in range(len(report["draws"]),args.reps):
        try:
            rec = refit(make_counts(rep),x,initial)
        except Exception:
            write_output(args.out,report)
            print("failure at",rep,flush=True)
            raise
        report["draws"].append(rec)
        if (rep+1)%25==0 or rep<5:
            write_output(args.out,report)
            print(datetime.now(timezone.utc).isoformat(),rep+1,rec["lost"],len(rec["removed"]),flush=True)
    draws = estimates(report["draws"])
    deletes = estimates(report["spatial"])
    report["summary"] = {}
    for sample,v in estimates([report["point"]]).items():
        series = deletes[sample]
        report["summary"][sample] = dict(point=float(v[0]), block_se=float(np.std(series)*np.sqrt(7)),
            block_range=[float(series.min()),float(series.max())],
            date_sd=float(np.std(draws[sample],ddof=1)),
            date_quantiles=np.quantile(draws[sample],[.025,.5,.975]).tolist())
    report["complete"] = True
    write_output(args.out,report)
    print(report["summary"],flush=True)


if __name__ == "__main__":
    main()
