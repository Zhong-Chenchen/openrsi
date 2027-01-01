#!/usr/bin/env python3
"""Independent determinant sampling, geometric sanity checks and quadrature."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from math import factorial
import json
import math
from pathlib import Path
import numpy as np
from scipy.integrate import dblquad, quad


def verify_dimension(d,theory,blocks,batch):
    rng=np.random.default_rng(4657900+d)
    rows=[]; max_identity=0.; min_step_margin=math.inf; min_path_margin=math.inf
    rhs=np.zeros((batch,d+1,1));rhs[:,-1,0]=1.
    for _ in range(blocks):
        u=rng.normal(size=(batch,d+1,d))
        u/=np.linalg.norm(u,axis=2,keepdims=True)
        augmented=np.concatenate([np.transpose(u,(0,2,1)),np.ones((batch,1,d+1))],axis=1)
        bary=np.linalg.solve(augmented,rhs)[:,:,0]
        good=np.all(bary>0,axis=1)
        dval=np.stack([np.abs(np.linalg.det(np.delete(u,i,axis=1))) for i in range(d+1)],axis=1)
        S=np.sum(dval,axis=1)
        volume=np.abs(np.linalg.det(u[:,1:,:]-u[:,:1,:]))/factorial(d)
        if np.any(good):
            max_identity=max(max_identity,float(np.max(np.abs(volume[good]-S[good]/factorial(d)))))
        vv=volume[good]
        rows.append([len(vv),np.sum(vv),np.sum(vv**2),np.sum(vv**3),
                     np.sum(S),np.sum(S**2),np.sum(S**3),
                     np.sum(dval[:,0]*dval[:,1]),np.sum(dval[:,0]**2*dval[:,1]),
                     np.sum(dval[:,0]*dval[:,1]*dval[:,2])])
        # Choose x as a convex combination of the root vertices, y=0 and
        # a further obstacle p outside the root unit ball. This merely tests
        # the algebraic step/segment inequalities, not infinite termination.
        w=rng.exponential(size=(batch,d+1));w/=w.sum(axis=1,keepdims=True)
        x=np.einsum('bi,bij->bj',w,u)
        root_rx2=np.min(np.sum((u-x[:,None,:])**2,axis=2),axis=1)
        p=rng.normal(size=(batch,d));p/=np.linalg.norm(p,axis=1,keepdims=True)
        p*=rng.uniform(1,3,size=(batch,1))
        rx2=np.minimum(root_rx2,np.sum((p-x)**2,axis=1))
        margin=1-rx2-np.sum(x*x,axis=1)
        min_step_margin=min(min_step_margin,float(np.min(margin)))
        t=rng.uniform(0,1,size=(batch,1));seg=(1-t)*x
        min_path_margin=min(min_path_margin,float(np.min(np.sum((p-seg)**2,axis=1)-rx2)))
    obs=np.asarray(rows,float)
    def q(s):
        return np.stack([s[...,0]/(blocks*batch),s[...,2]/s[...,1],s[...,3]/s[...,1],
                         s[...,4]/(blocks*batch),s[...,5]/(blocks*batch),s[...,6]/(blocks*batch),
                         s[...,7]/(blocks*batch),s[...,8]/(blocks*batch),s[...,9]/(blocks*batch)],axis=-1)
    total=obs.sum(axis=0); estimate=q(total)
    leave=q(total-obs); leave[:,[0,3,4,5,6,7,8]]*=blocks/(blocks-1)
    se=np.std(leave,axis=0)*math.sqrt(blocks-1)
    mid=lambda name:sum(theory[name])/2
    target=np.array([2**(-d),mid('shape_mean'),mid('shape_second'),mid('S1'),mid('S2'),mid('S3'),
                     mid('det_pair_11'),mid('det_pair_21'),mid('det_triple_111')])
    score=np.abs(estimate-target)/se
    assert np.max(score)<8 and max_identity<1e-12
    assert min_step_margin>-1e-12 and min_path_margin>-1e-12
    rate=2**(d/2)-1
    numerical=quad(lambda z:z**(d-1)*math.exp(-(1+rate)*z)/factorial(d-1),
                   0,math.inf,epsabs=1e-12)[0]
    exact=(1+rate)**(-d)
    assert abs(numerical-exact)<1e-11
    return {'dimension':d,'seed':4657900+d,'blocks':blocks,'batch':batch,'accepted':int(total[0]),
            'names':['well_centered_rate','shape_mean','shape_second','S1','S2','S3','D0_D1','D0_sq_D1','D0_D1_D2'],
            'estimate':estimate.tolist(),'target':target.tolist(),'jackknife_se':se.tolist(),
            'abs_deviation_in_se':score.tolist(),'max_stable_volume_identity_error':max_identity,
            'min_step_margin':min_step_margin,'min_segment_margin':min_path_margin,
            'gamma_expectation_quad':numerical,'gamma_expectation_exact':exact}


def main(reference,out,blocks,batch):
    data=json.loads(Path(reference).read_text())
    angular=2/math.pi**2*dblquad(lambda b,a:math.sin(a)*math.sin(b)*math.sin(a-b),
                                0,math.pi,lambda a:0,lambda a:a,epsabs=1e-12)[0]
    assert abs(angular-3/(4*math.pi))<1e-12
    rows=[verify_dimension(d,data['dimensions'][str(d)],blocks,batch) for d in (2,3,4,5)]
    result={'generated_utc':datetime.now(timezone.utc).isoformat(),
            'method':'independent iid sphere sampling, direct barycentric acceptance and determinant mixed moments; separate numerical angular and Gamma integrations',
            'sphere_angle_triple_quad':angular,'sphere_angle_triple_exact':3/(4*math.pi),
            'dimensions':rows,
            'qualification':'finite numerical cross-checks; the infinite graph termination is proved analytically, not by this simulation'}
    text=json.dumps(result,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text);print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reference',default='results/dimensions.json')
    p.add_argument('--out',default='results/dimensions_independent.json')
    p.add_argument('--blocks',type=int,default=32);p.add_argument('--batch',type=int,default=4096)
    a=p.parse_args();main(a.reference,a.out,a.blocks,a.batch)
