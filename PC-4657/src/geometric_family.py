#!/usr/bin/env python3
"""Open-set geometric family proving fixed-density basin-volume separation."""
from __future__ import annotations
import argparse, json, math, platform, sys
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from rlg_delaunay import circumcenter, barycentric, signed_area


def motif(a=1.0,h=0.8):
    # Central equilateral triangle has circumradius 2a/sqrt(3).
    c=np.array([0.0,a/math.sqrt(3.0)])
    p=np.array([[0.0,math.sqrt(3.0)*a],[-a,0.0],[a,0.0]])
    mids=np.array([(p[1]+p[2])/2,(p[0]+p[2])/2,(p[0]+p[1])/2])
    # outward normal is midpoint minus central centroid, normalized.
    q=mids+h*(mids-c)/np.linalg.norm(mids-c,axis=1)[:,None]
    pts=np.vstack([p,q])
    tri=Delaunay(pts,qhull_options='Qbb Qc Qz Q12')
    geoms=[]
    for ind,s in enumerate(tri.simplices):
        t=pts[s]; cc,rr=circumcenter(t); bc=barycentric(cc,t)
        geoms.append({'index':int(ind),'vertices':[int(x) for x in s],
                      'area':abs(signed_area(t)),'center':cc.tolist(),'radius':rr,
                      'barycentric':bc.tolist(),'stable':bool(np.all(bc>=-1e-10))})
    root=None
    for g in geoms:
        if set(g['vertices'])=={0,1,2}: root=g
    assert root is not None
    # Follow circumcenter transitions in the finite patch.
    for g in geoms:
        if g['stable']:
            g['terminal']=g['index']
        else:
            j=int(tri.find_simplex(np.asarray(g['center'])))
            g['terminal']=j
    basin=[g for g in geoms if g['terminal']==root['index']]
    return {'a':a,'h':h,'points':pts.tolist(),'triangles':geoms,
            'root_index':root['index'],'root_area':root['area'],'root_radius':root['radius'],
            'basin_area':sum(g['area'] for g in basin),'basin_members':[g['index'] for g in basin],
            'ratio':sum(g['area'] for g in basin)/root['area']}


def protected_enumeration(h, a=1.0):
    """Enumerate every six-point empty circumcircle whose center is in root.

    If an additional Delaunay triangle has center x in the central triangle,
    its radius is at most the nearest central-obstacle distance and hence at
    most R. Since |x-O| <= R, every vertex lies in B(O,2R). Clearing that disk
    apart from the six prescribed points, and clearing all candidate
    circumdisks, makes this finite enumeration exhaustive for the Poisson event.
    """
    d=motif(a=a,h=h); pts=np.asarray(d['points'],float)
    root_pts=pts[:3]; O=np.array([0.0,1.0/math.sqrt(3.0)*a]); R=2.0*a/math.sqrt(3.0)
    candidates=[]
    all_margins=[]
    from itertools import combinations
    for triple in combinations(range(6),3):
        t=pts[list(triple)]
        cc,rr=circumcenter(t); bc=barycentric(cc,root_pts)
        # Empty circumcircle against all six points, with the three vertices
        # excluded from the strict comparison.
        empty=all((j in triple) or np.linalg.norm(pts[j]-cc)>rr+1e-9 for j in range(6))
        in_root=bool(np.all(bc>=-1e-9))
        margin=min(np.linalg.norm(pts[j]-cc)-rr for j in range(6) if j not in triple)
        all_margins.append({'triple':list(triple),'empty_margin':float(margin),
                            'root_bary_min':float(np.min(bc)),'empty':bool(empty),
                            'in_root':bool(in_root)})
        if empty and in_root:
            candidates.append({'triple':list(triple),'center':cc.tolist(),'radius':rr,'empty':empty,'in_root':in_root})
    if a <= 0:
        raise ValueError('a must be positive')
    guard=[-3.0*a,-2.5*a,3.0*a,3.5*a]
    disks=[(O[0],O[1],2*R)]+[(float(q['center'][0]),float(q['center'][1]),float(q['radius'])) for q in candidates]
    guard_contains=all((cx-r>=guard[0] and cx+r<=guard[2] and cy-r>=guard[1] and cy+r<=guard[3]) for cx,cy,r in disks)
    d['protected']={'O':O.tolist(),'R':R,'two_R':2*R,'candidate_empty_centers_in_root':candidates,
                    'all_triple_margin_audit':all_margins,
                    'min_abs_empty_margin':float(min(abs(x['empty_margin']) for x in all_margins)),
                    'min_abs_root_bary_margin':float(min(abs(x['root_bary_min']) for x in all_margins)),
                    'candidate_count':len(candidates),'expected_A_or_B':'A=1, B=4','guard_rectangle':guard,
                    'guard_contains_protection_disks':guard_contains,
                    'proof_bound':'For x in root, the Delaunay radius r_s equals nearest-obstacle distance <= R. Thus every vertex y satisfies |y-O| <= |y-x|+|x-O| <= 2R.',
                    'guard_instruction':'Require no additional Poisson points in B(O,2R) and in every candidate circumdisk; the rectangle used below contains this finite guard union.'}
    return d

def perturb_trials(h, n=5000, eta=1e-3, seed=20270177):
    rng=np.random.default_rng(seed)
    vals=[]; bad=0
    for _ in range(n):
        base=np.asarray(motif(h=h)['points'])
        # isotropic perturbations inside discs (all placements remain distinct).
        z=rng.normal(size=base.shape); z/=np.linalg.norm(z,axis=1)[:,None]
        rad=eta*np.sqrt(rng.random(len(base)))
        pts=base+z*rad[:,None]
        try:
            tri=Delaunay(pts,qhull_options='Qbb Qc Qz Q12'); geoms=[]
            for ind,s in enumerate(tri.simplices):
                cc,rr=circumcenter(pts[s]); bc=barycentric(cc,pts[s])
                geoms.append((ind,set(int(x) for x in s),abs(signed_area(pts[s])),cc,rr,bool(np.all(bc>=-1e-9))))
            root=next(g for g in geoms if g[1]=={0,1,2})
            terminal=[]
            for g in geoms:
                j=g[0] if g[5] else int(tri.find_simplex(g[3]))
                terminal.append((g,j))
            basin=[g for g,j in terminal if j==root[0]]
            vals.append({'root_radius':root[4],'basin_area':sum(g[2] for g in basin),
                         'ratio':sum(g[2] for g in basin)/root[2],'n':len(basin),
                         'stable_neighbors':sum(g[5] for g in basin if g[0]!=root[0])})
        except Exception:
            bad+=1
    return vals,bad


def poisson_lower_bound(delta=1e-3, rho=1.0):
    # A conservative guard rectangle contains all six placement discs and all
    # relevant circumdisks for h in [0.75,0.85] or [1.15,1.25].
    # Rectangle [-3,3] x [-2.5,3.5] has area 36 and is disjoint from its
    # periodic images when L>8.
    area_u=36.0; area_d=math.pi*delta*delta
    logp=-rho*area_u + 6.0*math.log(rho*area_d)
    return {'rho':rho,'delta':delta,'guard_area':area_u,'disc_area':area_d,
            'probability_lower_bound':math.exp(logp),'log_probability':logp,
            'note':'fixed-window event probability, not a Palm state probability; valid guard claim only for the recorded a=1 normalized construction'}


def triangle_area_bounds(vertices, delta):
    """A conservative interval for area after moving each vertex by delta."""
    t=np.asarray(vertices,float); u=t[1]-t[0]; v=t[2]-t[0]
    area=abs(float(u[0]*v[1]-u[1]*v[0]))/2.0
    err=delta*(np.linalg.norm(v)+np.linalg.norm(u))+2*delta*delta
    return max(0.0,area-err),area+err,area


def explicit_variance_certificate(a=1.0, h_b=0.8, h_a=1.2, delta=1e-5, rho=1.0):
    """Interval-verified certificate; only the recorded normalized case.

    Old floating-point margin estimates and fixed-window Poisson probabilities
    are not used as a Palm variance bound. The interval routine independently
    classifies every triple and normalizes by the stable-state intensity.
    """
    if (a, h_b, h_a, delta, rho) != (1.0, 0.8, 1.2, 1e-5, 1.0):
        return {'certified': False,
                'reason': 'Quantitative certificate is only for a=rho=1, h_A=1.2, h_B=0.8, delta=1e-5.'}
    from interval_geometry import build_certificate
    result = build_certificate(delta=delta, rho=rho)
    result['certified'] = True
    return result


def main(args):
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for h,label in [(0.8,'B_one_or_three_unstable'),(1.2,'A_all_neighbors_stable')]:
        d=protected_enumeration(h=h); d['label']=label; rows.append(d)
        vals,bad=perturb_trials(h=h,n=args.trials,eta=args.eta,seed=args.seed+int(100*h))
        with (out/f'perturb_{label}.json').open('w') as f: json.dump({'h':h,'eta':args.eta,'trials':len(vals),'failures':bad,'values':vals},f,indent=2)
        if vals:
            for k in ['root_radius','basin_area','ratio','n']:
                a=np.array([v[k] for v in vals],float); d[f'{k}_min']=float(a.min()); d[f'{k}_max']=float(a.max()); d[f'{k}_mean']=float(a.mean())
            d['stable_neighbor_min']=int(min(v['stable_neighbors'] for v in vals))
    dA,dB=rows[1],rows[0]
    scaling=[]
    for aa,hh in [(0.5,0.4),(1.0,0.8),(2.0,1.6)]:
        mm=motif(a=aa,h=hh)
        scaling.append({'a':aa,'h':hh,'ratio':mm['ratio'],'radius':mm['root_radius'],
                        'expected_radius':2*aa/math.sqrt(3.0),'point_scale_error':float(np.max(np.abs(np.asarray(mm['points'])/aa-np.asarray(motif(a=1.0,h=0.8)['points']))))})
    d={'reference':rows,'ratio_reference':dB['basin_area']/dA['basin_area'],
       'delta_log_reference':math.log(dB['basin_area']/dA['basin_area']),
       'variance_bound_symbolic':'q_A*q_B*Delta_epsilon^2; p*(1-p)*Delta_epsilon^2 only after conditioning on E_A union E_B',
       'variance_certificate':explicit_variance_certificate(delta=args.delta,rho=args.rho),
       'scaling_audit':scaling,
       'poisson':poisson_lower_bound(delta=args.delta,rho=args.rho),
       'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,
       'eta':args.eta,'trials':args.trials,'seed':args.seed}
    with (out/'motif.json').open('w') as f: json.dump(d,f,indent=2)
    print(json.dumps(d,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--trials',type=int,default=5000); p.add_argument('--eta',type=float,default=1e-3)
    p.add_argument('--delta',type=float,default=1e-5); p.add_argument('--rho',type=float,default=1.0); p.add_argument('--seed',type=int,default=20270177)
    p.add_argument('--out',default='PC-4657/data/motif'); main(p.parse_args())

