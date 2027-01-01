#!/usr/bin/env python3
"""Exhaustively cross-check weighted Kendall completions on small examples.

This verifier builds *all* weak orders on missing values (including ties),
enumerates all weight-box vertices, and also tests a grid of interior weights.
It uses neither the production algorithm's optimal-gap rule nor its proof.
"""
import argparse
from fractions import Fraction
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random

import numpy as np


def load(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def all_weak_orders(classes, observed):
    n=len(classes); missing=[i for i in range(n) if i not in observed]; m=len(missing)
    levels=sorted(set(observed.values()))
    if not levels:
        raise ValueError("This test builder requires at least one observed ordinate")
    # m free integer slots in every gap plus every observed rank itself;
    # any order, tie to an observed level, or tie among missing values fits.
    index={y:(j+1)*(m+1) for j,y in enumerate(levels)}
    candidates=list(range(1,(len(levels)+1)*(m+1)))
    assignments=list(itertools.product(candidates,repeat=m))
    ranks=np.zeros((len(assignments),n),dtype=np.int64)
    for i,y in observed.items():ranks[:,i]=index[y]
    for j,i in enumerate(missing):ranks[:,i]=[a[j] for a in assignments]
    pairs=list(itertools.combinations(range(n),2))
    signs=np.array([np.sign(classes[i]-classes[j])*np.sign(ranks[:,i]-ranks[:,j])
                    for i,j in pairs],dtype=np.int64).T
    strict=np.ones(len(assignments),dtype=bool)
    for j,i in enumerate(missing):
        strict &= ~np.isin(ranks[:,i],list(index.values()))
        for k in missing[j+1:]:strict &= ranks[:,i]!=ranks[:,k]
    return signs, pairs, ranks, strict


def brute(signs,pairs, gamma, strict=None, interior=False):
    n=max(max(p) for p in pairs)+1
    if interior and gamma>1:
        weights=(2*gamma.denominator,gamma.denominator+gamma.numerator,2*gamma.numerator)
    else:weights=tuple(sorted({gamma.denominator,gamma.numerator}))
    candidates=np.array(list(itertools.product(weights,repeat=n)),dtype=np.int64)
    pairweights=np.stack([candidates[:,i]*candidates[:,j] for i,j in pairs],axis=1)
    den=pairweights.sum(axis=1)
    s=signs if strict is None else signs[strict]
    num=s@pairweights.T
    ratio=num/den[None,:]
    result=[]
    for upper in (False,True):
        idx=int(np.argmax(ratio) if upper else np.argmin(ratio))
        i,j=np.unravel_index(idx,ratio.shape); a=int(num[i,j]); b=int(den[j])
        if upper: assert np.all(num*b <= a*den[None,:])
        else:assert np.all(num*b >= a*den[None,:])
        result.append(Fraction(a,b))
    return result


def coefficients(signs,pairs):
    n=max(max(p) for p in pairs)+1
    bits=np.array(list(itertools.product((0,1),repeat=n)),dtype=np.int64)
    a=np.stack([bits[:,i]*bits[:,j] for i,j in pairs],axis=1)
    b=np.stack([bits[:,i]+bits[:,j] for i,j in pairs],axis=1)
    A=signs@a.T; B=signs@b.T; C=np.broadcast_to(signs.sum(axis=1)[:,None],A.shape)
    triples=np.stack((A.ravel(),B.ravel(),C.ravel()),axis=1)
    return [tuple(map(int,t)) for t in np.unique(triples,axis=0)]


def max_numerator_at(coeff,t):
    p,q=t.numerator,t.denominator
    return max(a*p*p+b*p*q+c*q*q for a,b,c in coeff)


def locate_first(coeff):
    if max(c for a,b,c in coeff)>=0:return None
    high=Fraction(1)
    while high<16 and max_numerator_at(coeff,high)<0:high*=2
    if max_numerator_at(coeff,high)<0:return None
    low=Fraction(0)
    for _ in range(65):
        mid=(low+high)/2
        if max_numerator_at(coeff,mid)>=0:high=mid
        else:low=mid
    return low,high


def expected_pair_sign_tie_example():
    # The known-known tied pair has zero contribution; every pair,
    # including those ties, remains in the tau-a denominator.
    signs,pairs,_,_=all_weak_orders([0,1,2],{0:0,1:0})
    return [str(x) for x in brute(signs,pairs,Fraction(1))]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--program",type=Path,required=True)
    p.add_argument("--threshold",type=Path,required=True)
    p.add_argument("--output",type=Path)
    p.add_argument("--random-cases",type=int,default=100)
    args=p.parse_args()
    tested=load(args.program,"rank_under_review")
    threshold=load(args.threshold,"threshold_under_review")
    rng=random.Random(20014240)
    fixed=[
       ([1,1,1,1],{0:3,1:2}),
       ([1,1,2],{0:2,1:1,2:1}),
       ([0,1,2],{0:0,1:0}),
       ([0,0,1,1,2],{0:2,2:0}),
       ([0,1,1,2,3],{0:2,1:2,3:0}),
       ([0,1,2,3,4,2],{0:5,1:4,2:3,3:2,4:1}),
       ([0,1,2,3,4],{0:4,1:3,2:2,3:1}),
       ([2,1,2,1,0,0],{0:1,1:1,4:2}),
       ([0,1,2,3,4,5],{0:5,1:4,2:3,3:2,4:1,5:0}),
    ]
    cases=list(fixed)
    for _ in range(args.random_cases):
        n=rng.randint(3,6); m=rng.randint(0,min(3,n-1))
        missing=set(rng.sample(range(n),m))
        classes=[rng.randrange(4) for _ in range(n)]
        observed={i:rng.randrange(3) for i in range(n) if i not in missing}
        cases.append((classes,observed))
    checks=0; interior_checks=0; strict_checks=0; negatives=[]; threshold_checks=[]; threshold_failures=[]
    coverage={"x_ties":0,"observed_y_ties":0,"at_least_two_missing":0,"three_missing":0}
    for case_index,(classes,observed) in enumerate(cases):
        coverage["x_ties"]+=len(set(classes))<len(classes)
        coverage["observed_y_ties"]+=len(set(observed.values()))<len(observed)
        missing_count=len(classes)-len(observed)
        coverage["at_least_two_missing"]+=missing_count>=2
        coverage["three_missing"]+=missing_count==3
        signs,pairs,ranks,strict=all_weak_orders(classes,observed)
        for gamma in (Fraction(1),Fraction(3,2),Fraction(2),Fraction(3)):
            exact=brute(signs,pairs,gamma)
            strict_value=brute(signs,pairs,gamma,strict)
            assert exact==strict_value,(case_index,classes,observed,str(gamma),exact,strict_value)
            actual=tested.bounds(dict(enumerate(classes)),observed,gamma)
            got=[Fraction(actual["minimum"]["tau_a"]),Fraction(actual["maximum"]["tau_a"])]
            assert got==exact,(case_index,classes,observed,str(gamma),got,exact)
            checks+=1; strict_checks+=1
            if gamma==3 and exact[1]<0 and len(negatives)<5:
                negatives.append({"classes":classes,"observed":observed,"gamma":"3","interval":[str(v) for v in exact]})
            if case_index<60 and len(classes)<=5 and gamma in (Fraction(3,2),2,3):
                grid=brute(signs,pairs,gamma,interior=True)
                assert grid==exact,(case_index,gamma,grid,exact)
                interior_checks+=1
        if len(threshold_checks)+len(threshold_failures)<25 and len(classes)<=5:
            coeff=coefficients(signs,pairs)
            located=locate_first(coeff)
            if located is not None:
                try:
                    actual=threshold.first_zero(coeff)
                    low,high=located
                    left,right=map(Fraction,actual["bracket"])
                    assert left<=1+high and right>=1+low
                    assert max_numerator_at(coeff,left-1)<0
                    assert max_numerator_at(coeff,right-1)>=0
                    threshold_checks.append({"classes":classes,"observed":observed,
                                             "n_coefficients":len(coeff),"bracket":actual["bracket"]})
                except Exception as exc:
                    threshold_failures.append({"classes":classes,"observed":observed,
                                               "error":type(exc).__name__,"message":str(exc),
                                               "root_t_bracket":[str(v) for v in located]})
    unsupported={}
    try:tested.bounds({0:0,1:1},{},Fraction(1))
    except Exception as exc:unsupported["all_values_missing"]={"error":type(exc).__name__,"message":str(exc)}
    for desc,coeff in (("linear_first_root",[(0,1,-1)]), ("tangential_root",[(-1,2,-1)])):
        try:threshold.first_zero(coeff)
        except Exception as exc:unsupported[desc]={"error":type(exc).__name__,"message":str(exc)}
    output={"random_seed":20014240,"cases":len(cases),"coverage":coverage,"rank_bound_comparisons":checks,
            "weak_vs_strict_comparisons":strict_checks,"interior_weight_grid_comparisons":interior_checks,
            "tie_shared_denominator_gamma1_interval":expected_pair_sign_tie_example(),
            "robust_negative_examples":negatives,"threshold_pass_cases":threshold_checks,
            "threshold_failure_cases":threshold_failures,"unsupported_general_cases":unsupported}
    rendered=json.dumps(output,indent=2,sort_keys=True)+"\n"
    if args.output:args.output.write_text(rendered,encoding="utf-8")
    print(rendered,end="")


if __name__=="__main__":main()
