#!/usr/bin/env python3
"""Independently validate the source data and all recorded rank witnesses."""
import argparse
from fractions import Fraction
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

from independent_check import read_author_source, BANDS


def load(path):
    spec=importlib.util.spec_from_file_location("rank_under_review",path)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def sign(x):return (x>0)-(x<0)


def fill_values(ids, x, observed, insertion, maximize):
    ranks={i:Fraction(str(v)) for i,v in observed.items()}
    ordered=sorted(observed,key=observed.get)
    values=[ranks[i] for i in ordered]
    if not values:raise ValueError("Require at least one observed rank")
    groups={}
    for item in insertion:
        event,gap=item["event"],item["after"]
        if event in ranks or not 0<=gap<=len(values):raise ValueError("Invalid insertion")
        groups.setdefault(gap,[]).append(event)
    for gap, events in groups.items():
        events.sort(key=lambda k:(x[k],k),reverse=not maximize)
        lo=values[gap-1] if gap else (values[0]/2 if values[0]>0 else values[0]-1)
        hi=values[gap] if gap<len(values) else values[-1]+1
        if lo>=hi:raise ValueError("Insertion splits tied observed values")
        for j,event in enumerate(events,1):ranks[event]=lo+(hi-lo)*j/(len(events)+1)
    if set(ranks)!=set(ids):raise ValueError("Wrong set of completed ranks")
    return ranks


def calc(ids,x,y,gamma,upweighted):
    up=set(upweighted)
    if not up<=set(ids):raise ValueError("Unknown weight ID")
    weights={i:gamma if i in up else Fraction(1) for i in ids}
    numerator=denominator=Fraction(0)
    for i,j in itertools.combinations(ids,2):
        w=weights[i]*weights[j]
        numerator+=w*sign(x[i]-x[j])*sign(y[i]-y[j])
        denominator+=w
    if denominator<=0:raise ValueError("nonpositive all-pairs denominator")
    return numerator/denominator


def coeffs(ids,x,y,upweighted):
    up=set(upweighted); a=b=c=0
    for i,j in itertools.combinations(ids,2):
        s=sign(x[i]-x[j])*sign(y[i]-y[j]); e=int(i in up); f=int(j in up)
        c+=s; b+=s*(e+f); a+=s*e*f
    return [a,b,c]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--rank-json",type=Path,required=True)
    p.add_argument("--threshold-json",type=Path,required=True)
    p.add_argument("--rank-program",type=Path,required=True)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    events,rows=read_author_source(args.source)
    source=json.loads(args.rank_json.read_text())["results"]
    thresholds=json.loads(args.threshold_json.read_text())["results"]
    algorithm=load(args.rank_program)
    bandrows={band:{r["event_id"]:r for r in rows if r["component"]=="P1" and r["band"]==band} for band in BANDS}
    common=set.intersection(*(set(v) for v in bandrows.values()))
    nchecked=0; examples={}
    for key,rec in source.items():
        label,band,sample=key.split("/"); data=bandrows[band]
        sets={"reported":set(data),"same_flares":common,
              "any_P1":{i for i,v in events.items() if not v["no_qpp"]},"all_listed":set(events)}
        ids=sorted(sets[sample]); x={i:events[i]["class"] for i in ids}
        field={"modulation_depth_percent":"depth","period_min":"period"}[label]
        y={i:r[field] for i,r in data.items() if i in ids}
        assert rec["n"]==len(ids) and rec["missing"]==sorted(set(ids)-set(y))
        for gs in ("1","3/2","2","3"):
            gamma=Fraction(gs)
            for kind in ("minimum","maximum"):
                w=rec[gs][kind]
                completed=fill_values(ids,x,y,w["insertions"],kind=="maximum")
                result=calc(ids,x,completed,gamma,w["upweighted"])
                assert result==Fraction(w["tau_a"]),(key,gs,kind,result,w["tau_a"])
                nchecked+=1
        if label=="modulation_depth_percent" and sample in ("all_listed","any_P1"):
            examples[key]=rec["2"]["maximum"]["tau_a"]
    roots={}
    for key,rec in thresholds.items():
        band,count=key.split("/"); count=int(count)
        ids=sorted(events if count==18 else [i for i,v in events.items() if not v["no_qpp"]])
        x={i:events[i]["class"] for i in ids}; y={i:r["depth"] for i,r in bandrows[band].items() if i in ids}
        info=rec["first_nonnegative"]; target=float(info["gamma"])
        near=min((Fraction(i,j) for i in range(1,101) for j in range(1,i+1)
                  if 1<=Fraction(i,j)<=3),key=lambda z:abs(float(z)-target))
        w=algorithm.bounds(x,y,near)["maximum"]
        completed=fill_values(ids,x,y,w["insertions"],True)
        witness=coeffs(ids,x,completed,w["upweighted"])
        expected=info["polynomial_in_gamma_minus_one"]
        equal=witness==expected
        left,right=map(Fraction,info["bracket"])
        def q(coeff,t):a,b,c=coeff;return a*t*t+b*t+c
        assert q(expected,left-1)<0<=q(expected,right-1)
        assert left<=Fraction(str(target))<=right
        roots[key]={"nearest_allowed_gamma":str(near),"witness_tau":w["tau_a"],
                    "witness_polynomial":witness,"recorded_polynomial":expected,
                    "polynomials_match":equal,"root_bracket":info["bracket"]}
        # Independently check the explicit Gamma=2 threshold witness, whose
        # stored placements are full-order slots rather than observed gaps.
        known=sorted(y,key=y.get); missing=rec["witness_at_two"]["missing"]
        slots=rec["witness_at_two"]["slots_zero_based"]
        order=[None]*count
        for i,slot in zip(missing,slots):
            if order[slot] is not None:raise ValueError("Repeated full-order slot")
            order[slot]=i
        it=iter(known)
        for j in range(count):
            if order[j] is None:order[j]=next(it)
        completed={event:Fraction(j) for j,event in enumerate(order)}
        result=calc(ids,x,completed,Fraction(2),rec["witness_at_two"]["upweighted"])
        assert result==Fraction(rec["maximum_at_two"])
        roots[key]["gamma_2_witness_tau"]=str(result)
    out={"recorded_rank_witnesses_checked":nchecked,"gamma_2_depth_maxima":examples,
         "threshold_root_sign_and_gamma2_witness":roots,
         "limitations":"Witness verification alone does not prove global optimality; see exhaustive small cases and separate proof audit."}
    text=json.dumps(out,indent=2)+"\n"
    if args.output:args.output.write_text(text,encoding="utf-8")
    print(text,end="")


if __name__=="__main__":main()
