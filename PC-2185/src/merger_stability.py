"""Enumerate all one-pair workplace coarsenings in shared London spatial draws."""
from __future__ import annotations

import argparse
import csv
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from london_mergers import D, LONDON, MSOA
from london_opportunities import blocks, populations, projection
from validate_tlc_inputs import digest_file
from verify_london_independent import read_inputs


def data():
    names,coords,d,ref=read_inputs(LONDON)
    saved=json.loads((MSOA/"wu03ew_borough_matrix.json").read_text())
    with (LONDON/"2001.csv").open(encoding="latin1",newline="") as f:
        raw=list(csv.reader(f))
    areas=saved["names"]
    assert areas==raw[0][2:35]
    old=np.array([r[2:35] for r in raw[1:34]],dtype=np.int64)
    source=np.stack((old,np.array(saved["matrix"])))
    mapping=[next(k for k,g in enumerate(names) if area in g.split(",")) for area in areas]
    workplaces=np.zeros((2,32,33),dtype=np.int64)
    for i,r in enumerate(mapping):
        for j,s in enumerate(mapping):
            if s!=r:
                workplaces[:,r,j]+=source[:,i,j]
    selected=workplaces.sum(2)
    assert np.array_equal(selected,ref.sum(2)-ref.diagonal(axis1=1,axis2=2))
    a,b=np.where(np.triu((d>=2)&(d<=50),1))
    x=np.log(d[a,b])
    pop=populations(names)
    exposure=np.stack((pop[:,a]*pop[:,b],selected[:,a]*selected[:,b]))
    base=(workplaces[:,a]*workplaces[:,b]).sum(2)
    pairs=list(combinations(range(33),2))
    left,right=np.array(pairs).T
    cross=(workplaces[:,a[:,None],left]*workplaces[:,b[:,None],right]
           +workplaces[:,a[:,None],right]*workplaces[:,b[:,None],left])
    outcomes=np.concatenate((base[:,:,None],base[:,:,None]+cross),axis=2)
    ordered=[[areas[i],areas[j]] for i,j in pairs]
    labels=blocks(coords)
    return ordered,x,exposure,outcomes,labels[a],labels[b]


def tilted_slopes(x,exposure,weights,targets):
    # The same 496 abscissae occur in all fits. Precompute the centered
    # moments per geographic draw and evaluate the exponential polynomials
    # simultaneously across mergers. The product bound is checked at runtime.
    bound=2.5
    order=32
    a=exposure*weights
    a=a/a.sum(axis=1,keepdims=True)
    powers=np.ones((len(x),order+3))
    for k in range(1,order+3):
        powers[:,k]=powers[:,k-1]*x
    moments=a@powers
    factorial=np.cumprod(np.arange(1,order+1,dtype=float))
    norm=np.r_[1.,factorial]
    coeff=np.stack([moments[:,i:i+order+1]/norm for i in range(3)])
    gamma=np.full_like(targets,.4)
    for step in range(12):
        if np.max(np.abs(gamma))*np.max(np.abs(x))>bound:
            raise ArithmeticError("Taylor approximation outside design bound")
        values=np.zeros((3,*targets.shape))
        for k in range(order,-1,-1):
            values*=-gamma
            values+=coeff[:,:,k,None]
        mass,first,second=values
        mean=first/mass
        variance=second/mass-mean**2
        assert float(variance.min())>1e-4
        error=mean-targets
        if np.max(np.abs(error))<5e-14:
            return gamma
        gamma+=error/variance
    raise ArithmeticError("Mean inversion failed to converge")


def contrast(x,exposure,outcomes,weights):
    center=(x.min()+x.max())/2
    u=x-center
    gamma=np.empty((len(weights),2,2,outcomes.shape[2]))
    for t in range(2):
        targets=((weights*u)@outcomes[t])/(weights@outcomes[t])
        for e in range(2):
            gamma[:,e,t]=tilted_slopes(u,exposure[e,t],weights,targets)
    return gamma


def rank_summary(delta,core,include):
    candidates=delta[:,include]
    target=delta[:,core]
    before=delta[:,0]
    n_opposite=(candidates*before[:,None]<0).sum(axis=1)
    is_positive=(target>0)
    reversal=(target*before<0)
    rank=1+(candidates>target[:,None]).sum(axis=1)
    abs_rank=1+(np.abs(candidates-before[:,None])>np.abs(target-before)[:,None]).sum(axis=1)
    lead=target-delta[:,[k for k in include if k!=core]].max(axis=1)
    return dict(merge_count=len(include),draws=len(delta),positive_split=int((before>0).sum()),
                positive_core=int(is_positive.sum()),core_flips=int(reversal.sum()),
                only_core_flips=int((reversal & (n_opposite==1)).sum()),
                core_largest_delta=int((rank==1).sum()),core_largest_abs_shift=int((abs_rank==1).sum()),
                n_flips_quantiles=np.quantile(n_opposite,[.025,.5,.975]).tolist(),
                lead_quantiles=np.quantile(lead,[.025,.5,.975]).tolist(),
                min_abs_delta=float(abs(candidates).min()),min_abs_lead=float(abs(lead).min()),
                other_comparison_indices=include,positive_per_merge=(candidates>0).sum(axis=0).tolist(),
                flipped_per_merge=(candidates*before[:,None]<0).sum(axis=0).tolist(),
                flipped_count=n_opposite.tolist(),rank=rank.tolist(),abs_rank=abs_rank.tolist())


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--reps",type=int,default=1000)
    opt=ap.parse_args()
    previous=json.loads(Path("results/london_mergers.json").read_text())
    d=json.loads((D/"wu03ew_split_summary.json").read_text())["paired_geographic_weights"]
    assert 1<=opt.reps<=d["reps"]
    names,x,exp,y,i,j=data()
    rows=previous["mergers"]
    assert [r["workplaces"] for r in rows]==names
    core,=[k+1 for k,r in enumerate(rows) if r["core"]]
    subsets={"all":list(range(1,len(rows)+1)),
             "edge":[k+1 for k,r in enumerate(rows) if r["edge_km"]>.001]}
    direct=contrast(x,exp,y,np.ones((1,len(i))))[0]
    expected=np.stack([v["gamma"] for v in [previous["split"],*rows]],axis=2)
    error=float(np.max(abs(direct-expected)))
    assert error<1e-10
    print("2116 point slopes",error,flush=True)
    weights=np.random.default_rng(d["seed"]).dirichlet(np.ones(8),size=opt.reps)*8
    assert weights.tolist()==d["weights"][:opt.reps]
    out=dict(complete=False,maximum_point_error=error,source_hash=digest_file(Path(__file__)),
             seed=d["seed"],reps=opt.reps,core_index=core,mergers=names,checks={})
    paired=weights[:,i]*weights[:,j]
    deletions=np.array([((i!=k)&(j!=k)).astype(float) for k in range(8)])
    for rule,w in [("delete",deletions),("product",paired),("geometric_mean",np.sqrt(paired))]:
        vals=np.concatenate([contrast(x,exp,y,w[k:k+40]) for k in range(0,len(w),40)])
        delta=vals[:,:,1]-vals[:,:,0]
        ref_error=0.
        if rule!="delete":
            ref=d["rules"][rule]["draws"][:opt.reps]
            for s,t in (("split",0),("combined",core)):
                for e,n in enumerate(["resident","worker"]):
                    exact=np.array([r[s+"_"+n] for r in ref])
                    ref_error=max(ref_error,float(np.max(abs(delta[:,e,t]-exact))))
        # Check every output against D's two original definitions and a
        # deterministic spread of other mergers against direct exponentials.
        checks=[]
        for r in np.unique(np.linspace(0,len(w)-1,min(len(w),16),dtype=int)):
            k=1+(137*int(r)+73)%528
            for t in range(2):
                for e in range(2):
                    g=projection(x,exp[e,t]*w[r],y[t,:,k]*w[r])
                    checks.append(abs(g-vals[r,e,t,k]))
        assert max(ref_error,max(checks))<1e-9
        summary={label:{key:rank_summary(delta[:,e],core,indices) for key,indices in subsets.items()}
                 for e,label in enumerate(("resident","worker"))}
        for label,result in summary.items():
            v=result["all"]
            print(rule,label,{k:v[k] for k in ("core_flips","only_core_flips","core_largest_delta",
                                     "core_largest_abs_shift","n_flips_quantiles","lead_quantiles")},flush=True)
        out["checks"][rule]=dict(direct_comparisons=len(checks),max_direct_error=float(max(checks)),
                                 max_reference_error=ref_error,summary=summary,
                                 split=delta[:,:,0].tolist(),combined=delta[:,:,core].tolist())
        opt.out.write_text(json.dumps(out,indent=2)+"\n")
    out["complete"]=True
    opt.out.write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
