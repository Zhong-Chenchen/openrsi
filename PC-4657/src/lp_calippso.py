#!/usr/bin/env python3
"""Joint linearized CALiPPSO for mobile point tracers with strict terminal audits.

Particles have a common growing radius R and move on a flat periodic torus.
The LP maximizes the next radius increment over all mobile-obstacle and,
optionally, mobile-mobile tangent constraints.  A terminal result reports a
bounded-LP tolerance pass only when a repeated maximum-increment LP succeeds
at the full-precision position. Small negative gaps are clipped as documented;
this numerical diagnostic is not a proof of physical or collective jamming.
"""
from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy.optimize import linprog

@dataclass
class LPResult:
    positions: np.ndarray
    radius: float
    iterations: int
    bounded_lp_tolerance_pass: bool
    min_gap: float
    contacts: List[Tuple]
    singular_values: np.ndarray
    lp_failures: int
    history: List[Dict]
    stop_reason: str = "unknown"
    ascent_stop_reason: str = "unknown"
    retry_count: int = 0
    backtrack_count: int = 0
    terminal_increment: float = float("nan")
    terminal_lp_success: bool = False
    terminal_lp_status: int = -1
    terminal_lp_message: str = ""
    terminal_recheck_gap: float = float("nan")
    terminal_gap_clipped: bool = False


def min_image(delta: np.ndarray, L: float) -> np.ndarray:
    return delta - L*np.round(delta/L)


def contact_matrix(X, R, obstacles, L, include_pairs=True, contact_tol=2e-6):
    n=X.shape[0]; rows=[]; gaps=[]; normals=[]
    shifts=[(i,j) for i in (-1,0,1) for j in (-1,0,1)]
    for a in range(n):
        for oi,p in enumerate(obstacles):
            d0=X[a]-p
            for sx,sy in shifts:
                d=d0-np.array([sx*L,sy*L],float)
                dist=float(np.linalg.norm(d))
                if dist < 1e-12:
                    continue
                rows.append(('obs',a,oi,sx,sy)); gaps.append(dist-R); normals.append((a,None,d/dist,1.0))
    if include_pairs:
        for a in range(n):
            for b in range(a):
                d0=X[a]-X[b]
                for sx,sy in shifts:
                    d=d0-np.array([sx*L,sy*L],float)
                    dist=float(np.linalg.norm(d))
                    if dist < 1e-12:
                        continue
                    rows.append(('pair',a,b,sx,sy)); gaps.append(dist-2*R); normals.append((a,b,d/dist,2.0))
    return rows,np.asarray(gaps),normals


def _true_min_gap(X,R,obstacles,L,include_pairs):
    n=X.shape[0]; g=math.inf; contacts=[]
    for a in range(n):
        for oi,p in enumerate(obstacles):
            d=min_image(X[a]-p,L); dist=float(np.linalg.norm(d)); gap=dist-R
            if gap<g: g=gap
            if gap<=2e-5: contacts.append(('obs',a,oi))
    if include_pairs:
        for a in range(n):
            for b in range(a):
                d=min_image(X[a]-X[b],L); dist=float(np.linalg.norm(d)); gap=dist-2*R
                if gap<g: g=gap
                if gap<=2e-5: contacts.append(('pair',a,b))
    return float(g),contacts


def _build_lp(X,R,obstacles,L,include_pairs,trust,clip_negative=True):
    n=X.shape[0]
    labels,gaps,normals=contact_matrix(X,R,obstacles,L,include_pairs)
    A=np.zeros((len(gaps)+2*n,2*n+1)); b=np.zeros(len(gaps)+2*n)
    for k,((a,bb,nh,alpha),gap) in enumerate(zip(normals,gaps)):
        A[k,2*a:2*a+2]=-nh
        if bb is not None: A[k,2*bb:2*bb+2]=nh
        A[k,-1]=alpha
        b[k]=max(0.0,float(gap)) if clip_negative else float(gap)
    for a in range(n):
        A[len(gaps)+2*a,2*a]=1.0; b[len(gaps)+2*a]=trust
        A[len(gaps)+2*a+1,2*a+1]=1.0; b[len(gaps)+2*a+1]=trust
    return labels,gaps,normals,A,b


def _solve_increment(X,R,obstacles,L,include_pairs,trust,clip_negative=True,strict=False):
    labels,gaps,normals,A,b=_build_lp(X,R,obstacles,L,include_pairs,trust,clip_negative)
    n=X.shape[0]; c=np.zeros(2*n+1); c[-1]=-1.0
    options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9} if strict else None
    try:
        res=linprog(c,A_ub=A,b_ub=b,bounds=[(-trust,trust)]*(2*n)+[(0.0,None)],method='highs',options=options)
    except Exception as exc:
        return None,float('nan'),str(exc),len(gaps)
    inc=float(res.x[-1]) if res.success and res.x is not None and np.isfinite(res.x[-1]) else float('nan')
    return res,inc,res.message,len(gaps)


def terminal_increment_lp(positions,radius,obstacles,L,include_pairs=True,trust=0.35,strict_tol=5e-8,gap_tol=None):
    """Repeat a bounded linearized LP at an unchanged full-precision state.

    No state hash enters. If all gaps exceed -gap_tol, negative right-hand
    sides are clipped to zero; the returned flag records this relaxation.
    Feasibility within tolerance and this LP pass are not mechanical jamming.
    """
    X=np.asarray(positions,float); R=float(radius)
    gap_tol=strict_tol if gap_tol is None else float(gap_tol)
    gap,_=_true_min_gap(X,R,obstacles,L,include_pairs)
    clip_negative=bool(gap>=-gap_tol)
    res,inc,msg,n_constraints=_solve_increment(X,R,obstacles,L,include_pairs,trust,clip_negative=clip_negative,strict=True)
    success=bool(res is not None and res.success and np.isfinite(inc))
    status=int(res.status) if res is not None else -1
    return {'success':success,'increment':float(inc),'status':status,'message':msg,
            'min_gap':float(gap),'gap_clipped':bool(clip_negative and gap<0.0),'n_constraints':int(n_constraints),'trust':float(trust),
            'strict_tol':float(strict_tol),'gap_tol':gap_tol,'within_increment_tol':bool(success and inc <= strict_tol)}


def _active_singular_values(X,R,obstacles,L,include_pairs):
    _,contacts=_true_min_gap(X,R,obstacles,L,include_pairs); n=X.shape[0]; rows=[]
    for typ,a,b in contacts:
        if typ=='obs':
            nh=min_image(X[a]-obstacles[b],L); nh/=np.linalg.norm(nh)
            row=np.zeros(2*n); row[2*a:2*a+2]=nh; rows.append(row)
        else:
            nh=min_image(X[a]-X[b],L); nh/=np.linalg.norm(nh)
            row=np.zeros(2*n); row[2*a:2*a+2]=nh; row[2*b:2*b+2]=-nh; rows.append(row)
    return np.linalg.svd(np.asarray(rows),compute_uv=False) if rows else np.array([]),contacts


def solve_joint(start, obstacles, L, include_pairs=True, max_iter=400, trust=0.35,
                tol=2e-8, min_increment=2e-8, seed=0, terminal_tol=5e-8,gap_tol=5e-8):
    X=np.asarray(start,float).copy()%L; n=X.shape[0]; R=0.0; failures=0; retries=0; backtracks=0; hist=[]
    stop_reason='max_iter'
    for it in range(max_iter):
        labels,gaps,normals,A,b=_build_lp(X,R,obstacles,L,include_pairs,trust,clip_negative=True)
        if len(gaps)==0:
            stop_reason='no_constraints'; break
        c=np.zeros(2*n+1); c[-1]=-1.0
        try:
            res=linprog(c,A_ub=A,b_ub=b,bounds=[(-trust,trust)]*(2*n)+[(0.0,None)],method='highs')
        except Exception as exc:
            failures+=1; retries+=1; backtracks+=1; stop_reason='lp_exception'; hist.append({'iteration':it,'event':'lp_exception','message':str(exc),'trust':trust});
            if trust>1e-5: trust*=0.5; continue
            stop_reason='lp_failure'; break
        if not res.success or res.x is None or not np.isfinite(res.x[-1]):
            failures+=1; retries+=1; backtracks+=1; hist.append({'iteration':it,'event':'lp_failure','status':int(res.status),'message':res.message,'trust':trust});
            if trust>1e-5: trust*=0.5; continue
            stop_reason='lp_failure'; break
        z=res.x; inc=float(z[-1]); dx=z[:-1].reshape(n,2)
        oldX=X.copy(); oldR=R; X=(X+dx)%L; R+=inc
        true_gap,_=_true_min_gap(X,R,obstacles,L,include_pairs)
        if true_gap < -gap_tol:
            X=oldX; R=oldR; trust*=0.5; failures+=1; retries+=1; backtracks+=1
            hist.append({'iteration':it,'event':'exact_gap_reject','increment':inc,'trust':trust,'min_gap':true_gap})
            if trust<=1e-5: stop_reason='gap_rejection'; break
            continue
        hist.append({'iteration':it,'event':'accepted','radius':R,'increment':inc,'trust':trust,'min_gap':true_gap,'lp_status':res.status})
        if inc<min_increment:
            stop_reason='increment_below_tolerance'; break
        trust=min(0.5,trust*1.08)
    true_gap,contacts=_true_min_gap(X,R,obstacles,L,include_pairs)
    ascent_stop_reason=stop_reason
    # Repeat the bounded LP at unchanged full precision, recording clipping.
    audit=terminal_increment_lp(X,R,obstacles,L,include_pairs,trust=min(max(trust,1e-5),0.35),strict_tol=terminal_tol,gap_tol=gap_tol)
    if audit['success'] and audit['within_increment_tol'] and true_gap>=-gap_tol:
        bounded_lp_pass=True
        if stop_reason not in ('increment_below_tolerance','max_iter'):
            stop_reason='bounded_lp_tolerance_pass'
    else:
        bounded_lp_pass=False
        if not audit['success']: stop_reason='terminal_recheck_lp_failure'
        elif not audit['within_increment_tol']: stop_reason='terminal_increment_above_tolerance'
        elif true_gap < -gap_tol: stop_reason='terminal_gap_outside_tolerance'
    sv,contacts=_active_singular_values(X,R,obstacles,L,include_pairs)
    return LPResult(X,R,len(hist),bool(bounded_lp_pass),true_gap,list(contacts),sv,failures,hist,
                    stop_reason=stop_reason,ascent_stop_reason=ascent_stop_reason,retry_count=retries,backtrack_count=backtracks,
                    terminal_increment=audit['increment'],terminal_lp_success=audit['success'],
                    terminal_lp_status=audit['status'],terminal_lp_message=audit['message'],
                    terminal_recheck_gap=audit['min_gap'],terminal_gap_clipped=audit.get('gap_clipped',False))


def state_key(res: LPResult, decimals=4):
    return (tuple(res.contacts), tuple(float(x) for x in np.round(res.positions.reshape(-1),decimals)))

__all__=['LPResult','solve_joint','state_key','min_image','terminal_increment_lp']

