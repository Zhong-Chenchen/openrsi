#!/usr/bin/env python3
"""Same-disorder multi-particle collective LP experiment and no-pair control."""
from __future__ import annotations
import argparse, csv, json, math, platform, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np
from lp_calippso import solve_joint, state_key


def wvar(x,w):
    x=np.asarray(x,float); w=np.asarray(w,float); w/=w.sum(); m=np.sum(w*x); return float(np.sum(w*(x-m)**2))


def key_text(k):
    return repr(k)


def run(args):
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    rho=float(args.rho); M=int(args.M); L=math.sqrt(M/rho); r_mode=math.sqrt(1.0/math.pi/rho)
    ns=[int(x) for x in args.n.split(',')]; modes=['coupled','no_pair']; rows=[]; summaries=[]; failures=[]; retry_events=[]; terminal_records=[]; obstacle_store={}
    rng_global=np.random.default_rng(args.seed0); t0=time.time()
    progress=out/'progress.jsonl'
    with progress.open('w') as pf:
      for sample in range(int(args.samples)):
        obs_rng=np.random.default_rng(int(args.seed0)+sample*1009)
        obstacles=obs_rng.random((M,2))*L
        obstacle_store[sample]=obstacles.copy()
        for n in ns:
          starts_rng=np.random.default_rng(int(args.seed0)+sample*1009+n*100000)
          starts=starts_rng.random((int(args.starts),n,2))*L
          # Same starts are fed to the coupled and no-pair preparations.
          for mode in modes:
            include_pairs=(mode=='coupled')
            counts=defaultdict(int); state_stats=defaultdict(lambda: {'r':[],'phi':[],'contacts':[],'rank':[],'nullity':[],'logdet':[],'iter':[],'inc':[],'retry':[],'backtrack':[],'strict':[],'feasible':[],'stop':[]})
            converged=0; lp_fail=0; local=[]
            for j,X in enumerate(starts):
              try:
                res=solve_joint(X,obstacles,L,include_pairs=include_pairs,max_iter=args.max_iter,trust=args.trust,min_increment=args.min_increment,terminal_tol=args.terminal_tol,gap_tol=args.gap_tol,seed=int(args.seed0)+j)
                k=key_text(state_key(res,args.key_decimals)); counts[k]+=1
                phi=0.5*math.pi*rho*res.radius*res.radius
                rank=int(np.sum(res.singular_values>args.rank_tol)); nullity=2*n-rank
                logdet=float(2*np.log(res.singular_values[res.singular_values>args.rank_tol]).sum()) if rank else float('-inf')
                st=state_stats[k]; st['r'].append(res.radius); st['phi'].append(phi); st['contacts'].append(len(res.contacts)); st['rank'].append(rank); st['nullity'].append(nullity); st['logdet'].append(logdet); st['iter'].append(res.iterations); st['inc'].append(res.terminal_increment); st['retry'].append(res.retry_count); st['backtrack'].append(res.backtrack_count); st['strict'].append(int(res.bounded_lp_tolerance_pass)); st['feasible'].append(int(res.min_gap>=-args.gap_tol)); st['stop'].append(res.stop_reason)
                rows.append({'sample':sample,'n':n,'mode':mode,'start':j,'state':k,'radius':res.radius,'phi_hat':phi,'bounded_lp_tolerance_pass':int(res.bounded_lp_tolerance_pass),'feasible':int(res.min_gap>=-args.gap_tol),'min_gap':res.min_gap,'iterations':res.iterations,'contacts':len(res.contacts),'rank':rank,'nullity':nullity,'logdet_gram':logdet,'lp_failures':res.lp_failures,'retry_count':res.retry_count,'backtrack_count':res.backtrack_count,'terminal_increment':res.terminal_increment,'terminal_lp_success':int(res.terminal_lp_success),'terminal_lp_status':res.terminal_lp_status,'terminal_recheck_gap':res.terminal_recheck_gap,'terminal_gap_clipped':int(res.terminal_gap_clipped),'ascent_stop_reason':res.ascent_stop_reason,'stop_reason':res.stop_reason})
                if res.retry_count or not res.bounded_lp_tolerance_pass:
                    retry_events.append({'sample':sample,'n':n,'mode':mode,'start':j,
                                         'ascent_stop_reason':res.ascent_stop_reason,'stop_reason':res.stop_reason,
                                         'terminal_lp_message':res.terminal_lp_message,'history':res.history})
                terminal_records.append({'sample':sample,'n':n,'mode':mode,'start':j,'positions':res.positions.copy(),'radius':res.radius,'terminal_increment':res.terminal_increment,'terminal_lp_success':int(res.terminal_lp_success),'terminal_lp_status':res.terminal_lp_status,'terminal_recheck_gap':res.terminal_recheck_gap,'terminal_gap_clipped':int(res.terminal_gap_clipped),'min_gap':res.min_gap,'bounded_lp_tolerance_pass':int(res.bounded_lp_tolerance_pass),'feasible':int(res.min_gap>=-args.gap_tol),'retry_count':res.retry_count,'backtrack_count':res.backtrack_count,'stop_reason':res.stop_reason})
                converged+=int(res.bounded_lp_tolerance_pass); lp_fail+=res.lp_failures
              except Exception as exc:
                failures.append({'sample':sample,'n':n,'mode':mode,'start':j,'type':type(exc).__name__,'message':str(exc)})
            # State estimates and finite-start diagnostics.
            for k,cnt in counts.items():
              st=state_stats[k]; p=cnt/float(args.starts)
              summaries.append({'sample':sample,'n':n,'mode':mode,'state':k,'count':cnt,'starts':int(args.starts),'p_hat':p,
                                'radius_mean':float(np.mean(st['r'])),'radius_sd':float(np.std(st['r'])),'phi_mean':float(np.mean(st['phi'])),
                                'contacts_mean':float(np.mean(st['contacts'])),'rank_mean':float(np.mean(st['rank'])),'nullity_mean':float(np.mean(st['nullity'])),
                                'logdet_gram_mean':float(np.mean(st['logdet'])),'iterations_mean':float(np.mean(st['iter'])),'terminal_increment_mean':float(np.mean(st['inc'])),'retry_mean':float(np.mean(st['retry'])),'backtrack_mean':float(np.mean(st['backtrack'])),'bounded_lp_pass_fraction':float(np.mean(st['strict'])),'feasible_fraction':float(np.mean(st['feasible'])),'stop_reasons':dict((q,st['stop'].count(q)) for q in sorted(set(st['stop'])))})
            rec={'sample':sample,'n':n,'mode':mode,'n_states':len(counts),'singletons':sum(v==1 for v in counts.values()),
                 'zero_observations_one_prespecified_category_95pct_upper':1.0-0.05**(1.0/args.starts),'bounded_lp_pass_fraction':converged/max(1,args.starts),'feasible_fraction':float(sum(int(x['feasible']) for x in rows if x['sample']==sample and x['n']==n and x['mode']==mode and x['start']<args.starts)/max(1,args.starts)),'lp_failures':lp_fail,
                 'retry_total':int(sum(int(x['retry_count']) for x in rows if x['sample']==sample and x['n']==n and x['mode']==mode and x['start']<args.starts)),'terminal_recheck_failures':int(sum(not bool(x['terminal_lp_success']) for x in rows if x['sample']==sample and x['n']==n and x['mode']==mode and x['start']<args.starts)),
                 'time_s':time.time()-t0}
            pf.write(json.dumps(rec)+'\n'); pf.flush()
    # Write row-level and state-level tables.
    for name,arr in [('runs',rows),('states',summaries)]:
      with (out/f'{name}.csv').open('w',newline='') as f:
        if arr:
          w=csv.DictWriter(f,fieldnames=list(arr[0])); w.writeheader(); w.writerows(arr)
    with (out/'failures.json').open('w') as f: json.dump(failures,f,indent=2)
    with (out/'retry_events.jsonl').open('w') as f:
      for event in retry_events: f.write(json.dumps(event)+chr(10))
    # Preserve unrounded terminal positions and the exact disorder for an
    # independent strict LP audit.  NaN padding handles mixed n lists.
    max_n=max(ns) if ns else 0; Nrec=len(terminal_records)
    pos_arr=np.full((Nrec,max_n,2),np.nan,float); sample_arr=np.empty(Nrec,int); n_arr=np.empty(Nrec,int); start_arr=np.empty(Nrec,int)
    mode_arr=np.empty(Nrec,object); radius_arr=np.empty(Nrec,float); inc_arr=np.empty(Nrec,float); term_ok=np.empty(Nrec,int); term_status=np.empty(Nrec,int); recheck_gap=np.empty(Nrec,float); gap_clip=np.empty(Nrec,int); min_gap_arr=np.empty(Nrec,float); conv_arr=np.empty(Nrec,int); feas_arr=np.empty(Nrec,int); retry_arr=np.empty(Nrec,int); back_arr=np.empty(Nrec,int); stop_arr=np.empty(Nrec,object)
    for q,r in enumerate(terminal_records):
        nn=int(r['n']); pos_arr[q,:nn]=r['positions']; sample_arr[q]=r['sample']; n_arr[q]=nn; start_arr[q]=r['start']; mode_arr[q]=r['mode']; radius_arr[q]=r['radius']; inc_arr[q]=r['terminal_increment']; term_ok[q]=r['terminal_lp_success']; term_status[q]=r['terminal_lp_status']; recheck_gap[q]=r['terminal_recheck_gap']; gap_clip[q]=int(r['terminal_gap_clipped']); min_gap_arr[q]=r['min_gap']; conv_arr[q]=r['bounded_lp_tolerance_pass']; feas_arr[q]=r['feasible']; retry_arr[q]=r['retry_count']; back_arr[q]=r['backtrack_count']; stop_arr[q]=r['stop_reason']
    obs_arr=np.full((max(obstacle_store)+1,M,2),np.nan,float)
    for q,ob in obstacle_store.items(): obs_arr[q]=ob
    np.savez_compressed(out/'terminal_records.npz',positions=pos_arr,sample=sample_arr,n=n_arr,start=start_arr,mode=mode_arr,radius=radius_arr,terminal_increment=inc_arr,terminal_lp_success=term_ok,terminal_lp_status=term_status,terminal_recheck_gap=recheck_gap,terminal_gap_clipped=gap_clip,min_gap=min_gap_arr,bounded_lp_tolerance_pass=conv_arr,feasible=feas_arr,retry_count=retry_arr,backtrack_count=back_arr,stop_reason=stop_arr,obstacles=obs_arr,L=np.array([L]),rho=np.array([rho]),terminal_tol=np.array([args.terminal_tol]),gap_tol=np.array([args.gap_tol]))
    # Radius-band comparison, explicitly separating state-uniform and volume weights.
    band=[]
    for eps in [float(x) for x in args.eps.split(',')]:
      for sample in range(int(args.samples)):
        for n in ns:
          for mode in modes:
            sub=[r for r in summaries if r['sample']==sample and r['n']==n and r['mode']==mode and abs(r['radius_mean']-r_mode)<=eps]
            if not sub: continue
            x=np.log(np.asarray([r['p_hat'] for r in sub],float)); w=np.asarray([r['p_hat'] for r in sub],float)
            band.append({'eps':eps,'sample':sample,'n':n,'mode':mode,'n_states':len(sub),'band_probability':float(w.sum()),
                         'var_log_state':float(np.var(x)),'var_log_volume':wvar(x,w),'mean_log_state':float(x.mean()),'mean_log_volume':float(np.average(x,weights=w)),
                         'min_log_p':float(x.min()),'max_log_p':float(x.max()),'singletons':sum(r['count']==1 for r in sub),
                         'mean_nullity':float(np.average([r['nullity_mean'] for r in sub],weights=w)),
                         'mean_logdet_gram':float(np.average([r['logdet_gram_mean'] for r in sub],weights=w))})
    with (out/'bands.csv').open('w',newline='') as f:
      if band:
        w=csv.DictWriter(f,fieldnames=list(band[0])); w.writeheader(); w.writerows(band)
    meta={'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,'M':M,'rho':rho,'L':L,'samples':int(args.samples),'starts':int(args.starts),'n':ns,'seed0':int(args.seed0),'r_mode':r_mode,'eps':[float(x) for x in args.eps.split(',')],'key_decimals':args.key_decimals,'rank_tol':args.rank_tol,'min_increment':args.min_increment,'terminal_tol':args.terminal_tol,'gap_tol':args.gap_tol,'elapsed_s':time.time()-t0}
    with (out/'metadata.json').open('w') as f: json.dump(meta,f,indent=2)
    print(json.dumps({'metadata':meta,'n_runs':len(rows),'n_states_rows':len(summaries),'n_failures':len(failures)},indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--M',type=int,default=25); p.add_argument('--rho',type=float,default=1.0); p.add_argument('--samples',type=int,default=3); p.add_argument('--starts',type=int,default=500); p.add_argument('--n',default='1,2,4'); p.add_argument('--seed0',type=int,default=20270201); p.add_argument('--max-iter',type=int,default=100); p.add_argument('--trust',type=float,default=.35); p.add_argument('--min-increment',type=float,default=2e-8); p.add_argument('--terminal-tol',type=float,default=5e-8); p.add_argument('--gap-tol',type=float,default=5e-8); p.add_argument('--rank-tol',type=float,default=1e-6); p.add_argument('--key-decimals',type=int,default=4); p.add_argument('--eps',default='0.04,0.08,0.12'); p.add_argument('--out',default='PC-4657/data/multibody_M25_K500'); run(p.parse_args())

