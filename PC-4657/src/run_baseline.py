#!/usr/bin/env python3
"""Reproduce the 2-D Delaunay-CALiPPSO baseline and audits."""
from __future__ import annotations
import argparse, csv, json, math, platform, sys, time
from pathlib import Path
import numpy as np
from rlg_delaunay import PeriodicRLG, poisson_points, reduced_phi


def weighted_var(x, w):
    x = np.asarray(x, float); w = np.asarray(w, float); w = w / w.sum()
    m = np.sum(w*x)
    return float(np.sum(w*(x-m)**2))


def run(args):
    root = Path(args.out); root.mkdir(parents=True, exist_ok=True)
    rho = float(args.rho); M = int(args.M); L = math.sqrt(M/rho)
    r_mode = math.sqrt((2.0/rho) * ((2-1)/2.0) / math.pi)  # phi_hat=(d-1)/d
    rows=[]; sample_summaries=[]; failures=[]
    t0=time.time()
    for s in range(int(args.samples)):
        seed = int(args.seed0+s)
        try:
            model=PeriodicRLG(poisson_points(M,L,seed),L)
            recs=model.basin_records()
            stable=model.stable_simplex_records()
            root_area={k:float(a) for k,r,a,sh in stable}
            for key, rec in recs.items():
                areas=np.asarray(rec.simplex_areas,float)
                shapes=np.asarray(rec.simplex_shapes,float)
                simplex_radii=np.asarray(rec.simplex_radii,float)
                depths=np.asarray(rec.depth_values,float)
                bott=np.asarray(rec.bottleneck_values,float)
                root_simplex_area=root_area.get(key, float(np.nan))
                rows.append({
                    'sample':s, 'seed':seed, 'state':repr(key),
                    'cx':float(rec.center[0]), 'cy':float(rec.center[1]),
                    'radius':float(rec.radius), 'phi_hat':float(reduced_phi(rec.radius,rho)),
                    'area':float(rec.area), 'log_area':float(rec.log_area),
                    'area_fraction':float(rec.area/(L*L)),
                    'n_simplex':int(rec.n_simplex), 'max_depth':int(depths.max()) if len(depths) else 0,
                    'mean_depth':float(depths.mean()) if len(depths) else 0.0,
                    'root_area':root_simplex_area, 'descendant_area_fraction':float(1-root_simplex_area/rec.area) if np.isfinite(root_simplex_area) else float('nan'),
                    'mean_simplex_area':float(areas.mean()) if len(areas) else float('nan'),
                    'min_simplex_area':float(areas.min()) if len(areas) else float('nan'),
                    'max_simplex_area':float(areas.max()) if len(areas) else float('nan'),
                    'mean_simplex_shape':float(shapes.mean()) if len(shapes) else float('nan'),
                    'min_simplex_shape':float(shapes.min()) if len(shapes) else float('nan'),
                    'max_simplex_shape':float(shapes.max()) if len(shapes) else float('nan'),
                    'mean_simplex_radius':float(simplex_radii.mean()) if len(simplex_radii) else float('nan'),
                    'min_path_bottleneck':float(np.nanmin(bott)) if np.any(np.isfinite(bott)) else float('nan'),
                })
            area_sum=model.area_sum(recs)
            sample_summaries.append({'sample':s,'seed':seed,'n_states':len(recs),'n_stable':len(stable),
                                     'n_simplex':int(sum(r.n_simplex for r in recs.values())),
                                     'area_sum':area_sum,'area_error':area_sum/(L*L)-1.0,
                                     'mean_radius_state':float(np.mean([r.radius for r in recs.values()])),
                                     'mean_radius_volume':float(np.average([r.radius for r in recs.values()],weights=[r.area for r in recs.values()])),
                                     'mean_phi_state':float(np.mean([reduced_phi(r.radius,rho) for r in recs.values()])),
                                     'mean_phi_volume':float(np.average([reduced_phi(r.radius,rho) for r in recs.values()],weights=[r.area for r in recs.values()]))})
            # Independent uniform-start check on the first two disorder samples.
            if s < int(args.validation_samples):
                counts=model.sample_flows(int(args.starts), seed=seed+1000003)
                probs=[]; empirical=[]
                for key, rec in recs.items():
                    probs.append(rec.area/(L*L)); empirical.append(counts.get(key,0)/float(args.starts))
                probs=np.asarray(probs); empirical=np.asarray(empirical)
                sample_summaries[-1]['start_l1_error']=float(np.sum(np.abs(probs-empirical)))
                sample_summaries[-1]['start_max_abs_error']=float(np.max(np.abs(probs-empirical))) if len(probs) else float('nan')
                sample_summaries[-1]['starts']=int(args.starts)
        except Exception as exc:
            failures.append({'sample':s,'seed':seed,'type':type(exc).__name__,'message':str(exc)})
    with (root/'basins.csv').open('w',newline='') as f:
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with (root/'samples.json').open('w') as f: json.dump(sample_summaries,f,indent=2)
    with (root/'failures.json').open('w') as f: json.dump(failures,f,indent=2)
    # Fixed-density radius bands.  Weighting is explicit: state-uniform versus basin area.
    band_rows=[]
    for eps in [float(x) for x in args.eps.split(',')]:
        for sm in range(int(args.samples)):
            sub=[r for r in rows if r['sample']==sm and abs(r['radius']-r_mode)<=eps]
            if not sub: continue
            x=np.array([r['log_area'] for r in sub]); w=np.array([r['area'] for r in sub])
            band_rows.append({'eps':eps,'sample':sm,'n_states':len(sub),'area_fraction':float(w.sum()/(L*L)),
                              'var_log_state':float(np.var(x)), 'var_log_volume':weighted_var(x,w),
                              'mean_log_state':float(x.mean()), 'mean_log_volume':float(np.average(x,weights=w)),
                              'min_log':float(x.min()),'max_log':float(x.max()),
                              'mean_n_simplex':float(np.mean([r['n_simplex'] for r in sub])),
                              'mean_simplex_shape':float(np.mean([r['mean_simplex_shape'] for r in sub])),
                              'corr_log_n':float(np.corrcoef(x,[r['n_simplex'] for r in sub])[0,1]) if len(sub)>2 and np.std([r['n_simplex'] for r in sub])>0 else float('nan'),
                              'corr_log_shape':float(np.corrcoef(x,[r['mean_simplex_shape'] for r in sub])[0,1]) if len(sub)>2 and np.std([r['mean_simplex_shape'] for r in sub])>0 else float('nan')})
    with (root/'bands.csv').open('w',newline='') as f:
        if band_rows:
            w=csv.DictWriter(f,fieldnames=list(band_rows[0])); w.writeheader(); w.writerows(band_rows)
    meta={'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,
          'M':M,'rho':rho,'L':L,'samples':int(args.samples),'seed0':int(args.seed0),'starts':int(args.starts),
          'r_mode':r_mode,'eps':[float(x) for x in args.eps.split(',')],'elapsed_s':time.time()-t0}
    with (root/'metadata.json').open('w') as f: json.dump(meta,f,indent=2)
    print(json.dumps({'metadata':meta,'n_rows':len(rows),'n_failures':len(failures),'samples':sample_summaries},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--M',type=int,default=64); p.add_argument('--rho',type=float,default=1.0)
    p.add_argument('--samples',type=int,default=12); p.add_argument('--seed0',type=int,default=20270101)
    p.add_argument('--starts',type=int,default=100000); p.add_argument('--validation-samples',type=int,default=2)
    p.add_argument('--eps',default='0.04,0.08,0.12'); p.add_argument('--out',default='PC-4657/data/baseline')
    run(p.parse_args())

