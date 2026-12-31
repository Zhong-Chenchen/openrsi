"""Common informative cells, TPEP reporting providers, and record-class mix in Q2."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from dual_fit import conditional_pair, count_projection
from independent_audit import make_distance_grid
from q2_pair_bootstrap import common_mask
from selection_common_support import write_output
from tlc_panel import SAMPLES, GEOMETRY
from validate_tlc_inputs import digest_file


def load_strata():
    ids,x,band = make_distance_grid(GEOMETRY)
    src = json.loads(Path("results/q2_source_audit.json").read_text())
    q = json.loads(Path("results/q2_7d.json").read_text())
    cfg = q["metadata"]["support"]
    mask = (band & np.isin(ids,cfg["origin_ids"])[:,None]
            & np.isin(ids,cfg["destination_ids"])[None,:])
    assert int(mask.sum()) == cfg["cells"] and src["complete"] and q["complete"]
    # Last two axes are always origin and destination. Class 0 is the primary
    # filter, 1 the added code-zero group and 2 the disjoint remainder.
    codes = [1,2,6,7]
    counts = np.zeros((2,4,3,len(ids),len(ids)), dtype=np.int64)
    for row in src["records"]:
        year,month = row["year"],row["month"]
        if year==2024:
            continue
        path=Path(f".cache/q2_vendor/{year}-{month:02d}.npz")
        assert digest_file(path)==row["archive_sha256"]
        with np.load(path) as data:
            assert np.array_equal(data["ids"], ids)
            assert str(data["source"])==row["sha256"]
            for c,grid in zip(data["codes"],data["counts"]):
                assert grid.sum((1,2)).tolist()==row["vendor_exclusive"][str(c)]
                counts[(year-2023)//2,codes.index(c)] += grid
    joint = counts.sum(1).cumsum(1)
    for t,y in enumerate((2023,2025)):
        for s,label in enumerate(SAMPLES):
            rec, = [r for r in q["records"] if r["year"]==y and r["sample"]==label]
            assert int(joint[t,s][mask].sum()) == rec["trips"]
    return ids,x,mask,counts,q["comparisons"]["2023_2025_quarter"]["fits"]


def stable_masks(sources, initial, x):
    # Positive weights leave each sign pattern unchanged. Check the unweighted
    # source tables and take the union of zero-margin and separation exclusions.
    keep=initial.copy()
    excluded=[]
    for _ in range(20):
        old=keep.copy()
        for name,grids in sources.items():
            keep,lost=common_mask(grids,x,keep)
            excluded.extend([name,*r] for r in lost)
        if np.array_equal(old,keep):
            return keep,excluded
    raise RuntimeError("Provider support failed to stabilize")


def model(counts,x,mask):
    table = np.where(mask, counts,0.)
    report,_=conditional_pair(table,x,mask)
    ppml = [count_projection(m,x,mask)[0] for m in table]
    gamma = [r["coef"][0] for r in ppml]
    return dict(trips=table.sum((1,2)).tolist(),zeros=[int((mask & (m==0)).sum()) for m in table],
                informative=int((table.sum(0)>0).sum()),pair=report["coef"][0],
                separate=gamma,change=gamma[1]-gamma[0],
                worst_score=max(r["score"] for r in [report,*ppml]),
                worst_margin=max(r["margin_error"] for r in [report,*ppml]))


def standardized(strata,mask,axis):
    if axis=="provider":
        groups = strata.sum(2)
    elif axis=="class":
        groups = strata.sum(1)
    elif axis=="joint":
        groups = strata.reshape(2,-1,*mask.shape)
    else:
        raise ValueError(axis)
    groups=groups*mask
    size=groups.sum((2,3))
    total=size.sum(1,keepdims=True)
    shares=size/total
    assert (shares>0).all()
    for target,mix in (("early",shares[0]),("midpoint",shares.mean(0)),("late",shares[1])):
        weights=mix/shares
        rescaled=groups*weights[:,:,None,None]
        assert np.allclose(rescaled.sum((2,3))/total,mix[None,:],rtol=1e-12,atol=0.)
        assert np.array_equal(rescaled.sum(1)>0,groups.sum(1)>0)
        yield target,rescaled.sum(1),dict(original=shares.tolist(),target=mix.tolist(),
                                         factors=weights.tolist())


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--pilot",action="store_true")
    opt=ap.parse_args()
    ids,x,initial,counts,reference=load_strata()
    sources={"all":counts.sum(1),"codes_1_2":counts[:,:2].sum(1),
             "code_1":counts[:,0],"code_2":counts[:,1]}
    samples={k:v.cumsum(1).swapaxes(0,1) for k,v in sources.items()}
    primary=samples["all"][0]
    experiments=[
        ("original",initial,["all","codes_1_2"]),
        ("primary_nonzero_total",initial & (primary.sum(0)>0),["all"]),
        ("primary_both_positive",initial & (primary.min(0)>0),["all"]),
        ("providers",initial,list(sources)),
        ("provider_common_informative",initial & (samples["code_1"][0].sum(0)>0)
            & (samples["code_2"][0].sum(0)>0),list(sources))]
    if opt.pilot:
        experiments=[experiments[0],experiments[3]]
    output=dict(complete=False,years=[2023,2025],providers=[1,2,6,7],
                exclusive_classes=["primary","code_zero_joint_missing","other"],pilot=opt.pilot,
                sources={str(p):digest_file(p) for p in
                         [Path("results/q2_source_audit.json"),Path("results/q2_7d.json")]},
                scripts={p:digest_file(Path(f"src/{p}.py")) for p in
                         ("q2_composition","q2_pair_bootstrap","dual_fit")},designs={})
    for key,candidate,labels in experiments:
        mask,excluded=stable_masks({k:samples[k] for k in labels},candidate,x)
        fits={}
        info=dict(candidate=int(candidate.sum()),retained=int(mask.sum()),excluded=excluded,
                  origins=ids[mask.any(1)].tolist(),destinations=ids[mask.any(0)].tolist(),
                  exclusive_counts=counts[:,:,:,mask].sum(3).tolist(),fits=fits)
        for label in labels:
            for s,z in zip(SAMPLES,samples[label]):
                result=model(z,x,mask)
                fits[f"{label}_{s}"]=result
                if key=="original" and label=="all":
                    assert int(mask.sum())==32138
                    assert abs(result["pair"]-reference[s]["pair_change"]) < 1e-8
                if key in ("primary_nonzero_total","primary_both_positive","provider_common_informative"):
                    assert result["informative"]==int(mask.sum())
        if key=="providers":
            for k,s in enumerate(SAMPLES,1):
                strata=counts[:,:2,:k]
                axes=["provider"] if k==1 else ["provider","class","joint"]
                for axis in axes:
                    for target,z,shares in standardized(strata,mask,axis):
                        if opt.pilot and target!="midpoint":
                            continue
                        result=model(z,x,mask)
                        result["weights"]=shares
                        fits[f"{axis}_{target}_{s}"]=result
        output["designs"][key]=info
        write_output(opt.out,output)
        print(datetime.now(timezone.utc).isoformat(),key,info["retained"],len(excluded),flush=True)
        for name,r in fits.items():
            print(name,r["informative"],f'{r["change"]:+.7f}',f'{r["pair"]:+.7f}',flush=True)
    output["complete"]=True
    write_output(opt.out,output)


if __name__=="__main__":
    main()
