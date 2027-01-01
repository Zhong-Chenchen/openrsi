#!/usr/bin/env python3
"""Repeat the bounded terminal LP and report per-sample key sensitivity.

This reuses the preparation LP builder. An independently assembled LP is
provided separately by independent_lp_recheck.py.
"""
from __future__ import annotations
import argparse, json, math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from lp_calippso import terminal_increment_lp


def state_key(pos, n, decimals=4):
    return tuple(float(x) for x in np.round(np.asarray(pos[:n]).reshape(-1), decimals))


def _variance_for_records(records):
    """Rounded-position key log-frequency variances, not basin volumes."""
    if not records:
        return {'n': 0, 'unique_states': 0, 'singleton_fraction': float('nan'),
                'var_log_state': float('nan'), 'var_log_volume': float('nan')}
    counts=Counter(x['position_key'] for x in records)
    probs=np.asarray(list(counts.values()), float)/len(records)
    logs=np.log(probs)
    mean=float(np.average(logs, weights=probs))
    return {'n':len(records), 'unique_states':len(counts),
            'singleton_fraction':float(np.mean(np.asarray(list(counts.values()))==1)),
            'var_log_state':float(np.var(logs)),
            'var_log_volume':float(np.average((logs-mean)**2, weights=probs))}


def summarize(rows, r_mode, eps_list):
    groups=[]
    for key, rr0 in sorted(rows.items()):
        rr=list(rr0); inc=np.asarray([x['independent_increment'] for x in rr],float); rad=np.asarray([x['radius'] for x in rr],float)
        strict=[x for x in rr if x['independent_within_tol']]
        g=_variance_for_records(rr); gs=_variance_for_records(strict)
        groups.append({'group':key,'n':len(rr),'n_strict':len(strict),
                       'n_unique_positions':g['unique_states'],'n_unique_positions_strict':gs['unique_states'],
                       'radius_mean':float(rad.mean()),'increment_max':float(np.nanmax(inc)),
                       'increment_p95':float(np.nanquantile(inc,.95)),
                       'independent_success_fraction':float(np.mean([x['independent_success'] for x in rr])),
                       'within_tol_fraction':float(np.mean([x['independent_within_tol'] for x in rr])),
                       'strict_var_log_state':gs['var_log_state'],'strict_var_log_volume':gs['var_log_volume']})
    bands=[]
    for key, values in sorted(rows.items()):
      for eps in eps_list:
        sub=[x for x in values if abs(x['radius']-r_mode)<=eps]
        if not sub: continue
        strict=[x for x in sub if x['independent_within_tol']]
        allv=_variance_for_records(sub); strictv=_variance_for_records(strict)
        bands.append({'group':key,'eps':eps,'starts':len(sub),'unique_states':allv['unique_states'],
                      'singleton_fraction':allv['singleton_fraction'],
                      'var_log_state_all':allv['var_log_state'],'var_log_volume_all':allv['var_log_volume'],
                      'strict_starts':len(strict),'strict_unique_states':strictv['unique_states'],
                      'strict_singleton_fraction':strictv['singleton_fraction'],
                      'var_log_state_strict':strictv['var_log_state'],'var_log_volume_strict':strictv['var_log_volume'],
                      'strict_within_tol_fraction':float(np.mean([x['independent_within_tol'] for x in sub])),
                      'terminal_increment_max':float(max(x['independent_increment'] for x in sub))})
    return groups,bands


def main(args):
    z=np.load(args.input,allow_pickle=True); N=len(z['radius']); limit=args.limit if args.limit>0 else N
    L=float(z['L'][0]); tol=float(z['terminal_tol'][0]); obs=z['obstacles']; rows=defaultdict(list); raw=[]
    pass_field='bounded_lp_tolerance_pass' if 'bounded_lp_tolerance_pass' in z.files else 'converged'
    for i in range(min(N,limit)):
        n=int(z['n'][i]); sample=int(z['sample'][i]); mode=str(z['mode'][i]); pos=np.asarray(z['positions'][i,:n],float); include=(mode=='coupled')
        a=terminal_increment_lp(pos,float(z['radius'][i]),obs[sample],L,include_pairs=include,trust=args.trust,strict_tol=tol)
        pk=state_key(pos,n,args.key_decimals)
        rec={'index':i,'sample':sample,'n':n,'mode':mode,'start':int(z['start'][i]),'radius':float(z['radius'][i]),
             'position_key':repr(pk),'stored_bounded_lp_tolerance_pass':int(z[pass_field][i]),'stored_feasible':int(z['feasible'][i]),
             'stored_terminal_increment':float(z['terminal_increment'][i]),'stored_terminal_success':int(z['terminal_lp_success'][i]),
             'stored_stop_reason':str(z['stop_reason'][i]),'independent_increment':a['increment'],'independent_success':int(a['success']),
             'independent_within_tol':int(a['within_increment_tol']),'independent_status':a['status'],
             'independent_min_gap':a['min_gap'],'independent_gap_clipped':int(a.get('gap_clipped',False)),'independent_message':a['message']}
        raw.append(rec); rows[(sample,n,mode)].append(rec)
    groups,bands=summarize(rows,float(math.sqrt(1/math.pi)),[.04,.08,.12])
    keys=defaultdict(dict)
    for x in raw: keys[(x['sample'],x['n'],x['start'])][x['mode']]=x
    paired=[]
    for k,d in keys.items():
        if 'coupled' in d and 'no_pair' in d:
            c=d['coupled']; q=d['no_pair']
            paired.append({'sample':k[0],'n':k[1],'start':k[2],
                           'radius_delta_coupled_minus_no_pair':c['radius']-q['radius'],
                           'both_independent_success':int(c['independent_success'] and q['independent_success']),
                           'both_within_tol':int(c['independent_within_tol'] and q['independent_within_tol']),
                           'either_failed':int(not(c['independent_within_tol'] and q['independent_within_tol'])),
                           'coupled_stop':c['stored_stop_reason'],'no_pair_stop':q['stored_stop_reason']})
    pair_radius=[x['radius_delta_coupled_minus_no_pair'] for x in paired]
    out={'input':args.input,'records_replayed':len(raw),'records_available':N,'terminal_tol':tol,'strict_trust':args.trust,
         'stop_reason_counts':dict(Counter(x['stored_stop_reason'] for x in raw)),
         'stored_bounded_lp_pass_fraction':float(np.mean([x['stored_bounded_lp_tolerance_pass'] for x in raw])) if raw else float('nan'),
         'independent_success_fraction':float(np.mean([x['independent_success'] for x in raw])) if raw else float('nan'),
         'independent_within_tol_fraction':float(np.mean([x['independent_within_tol'] for x in raw])) if raw else float('nan'),
         'independent_increment_max':float(max([x['independent_increment'] for x in raw] or [float('nan')])),
         'gap_clipped_count':int(sum(x.get('independent_gap_clipped',0) for x in raw)),
         'groups':groups,'bands':bands,'paired':paired,
         'paired_summary':{'n_pairs':len(paired),
                           'both_within_tol_fraction':float(np.mean([x['both_within_tol'] for x in paired])) if paired else float('nan'),
                           'either_failed_fraction':float(np.mean([x['either_failed'] for x in paired])) if paired else float('nan'),
                           'radius_delta_mean':float(np.mean(pair_radius)) if pair_radius else float('nan'),
                           'radius_delta_sd':float(np.std(pair_radius)) if pair_radius else float('nan')}}
    Path(args.out).parent.mkdir(parents=True,exist_ok=True); Path(args.out).write_text(json.dumps(out,indent=2)+chr(10)); print(json.dumps(out,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--input',required=True); p.add_argument('--out',default='terminal_lp_audit.json'); p.add_argument('--limit',type=int,default=0); p.add_argument('--trust',type=float,default=.35); p.add_argument('--key-decimals',type=int,default=4); main(p.parse_args())

