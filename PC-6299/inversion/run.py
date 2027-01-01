#!/usr/bin/env python3
"""Exploratory regularized 2D-OZ inversion; see PLAN.md before use."""
import argparse
import csv
import datetime
import json
from pathlib import Path
import sys
import time
import warnings

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'baseline'))
import hnc
import numpy as np
from scipy import optimize, special

ALPHA = 1.0
NGRID, RGRID = 768, 30.0
GTRAIN = 10.0
NCOEF = 12
CENTERS = np.linspace(.25, 5.75, NCOEF)
WIDTH = .55
TRAIN = ROOT / 'simulation/baseline_g10_n64_s62991001'
HOLD = {
    5: ROOT / 'simulation/baseline_g5_n64_s62990501',
    36: ROOT / 'simulation/baseline_g36_n100_s62993601',
}


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def data(prefix):
    gr = np.atleast_1d(np.genfromtxt(str(prefix)+'_g.csv', delimiter=',', names=True))
    sr = np.atleast_1d(np.genfromtxt(str(prefix)+'_sk.csv', delimiter=',', names=True))
    bg = np.unique(gr['block']); bs = np.unique(sr['block'])
    if not np.array_equal(bg, bs):
        raise ValueError('g and S block identifiers differ')
    g0 = gr[gr['block'] == bg[0]]
    s0 = sr[sr['block'] == bs[0]]
    g = np.array([gr['g'][gr['block'] == b] for b in bg])
    s = np.array([sr['S'][sr['block'] == b] for b in bs])
    for b in bs:
        x=sr[sr['block']==b]
        if not np.allclose(x['k'], s0['k'], atol=1e-12):
            raise ValueError('S wave-vector grid changed between blocks')
    keys, groups, count = np.unique(np.round(s0['k'], 8), return_inverse=True, return_counts=True)
    shell = np.zeros((len(bs),len(keys)))
    for j in range(len(keys)):
        shell[:,j] = s[:,groups==j].mean(axis=1)
    return {'id': str(prefix.relative_to(ROOT)), 'blocks': bg.tolist(), 'rlo':g0['r_low'],
            'rhi':g0['r_high'], 'r':.5*(g0['r_low']+g0['r_high']), 'g':g,
            'k':keys, 's':shell, 'count':count}


def means(x):
    return np.mean(x,axis=0), np.std(x,axis=0,ddof=1)/np.sqrt(len(x))


def binavg(r, values, lo, hi):
    """Area-weighted 4-point quadrature over annular bins, interpolated grid."""
    nodes, weights=np.polynomial.legendre.leggauss(4)
    x=(lo[:,None]+hi[:,None])/2+(hi-lo)[:,None]*nodes/2
    w=weights[None,:]*(hi-lo)[:,None]*x/(hi*hi-lo*lo)[:,None]
    v=np.asarray(values)
    if v.ndim == 1:
        return np.sum(w*np.interp(x.ravel(),r,v).reshape(x.shape),axis=1)
    return np.stack([np.sum(w*np.interp(x.ravel(),r,v[:,j]).reshape(x.shape),axis=1)
                     for j in range(v.shape[1])],axis=1)


def synthetic(t, ref, out):
    s=ref['sk']; k=t.k; G=GTRAIN; r=t.r
    ulk=2*np.pi*G*special.erfc(k/2)/k
    reconstructed=t.inverse(np.pi*(1-1/s)+ulk)
    g=ref['g']; h=g-1
    us=G*special.erfc(r)/r
    mask=(r>=1)&(r<=5.5)&(g>=.1)
    B=np.full_like(r,np.nan)
    B[mask]=np.log(g[mask])-h[mask]+reconstructed[mask]+us[mask]
    names=['r','g','cshort_original','cshort_inverted','B_reconstructed','valid']
    writecsv(out/'synthetic_hnc.csv', names, zip(r,g,ref['cshort'],reconstructed,B,mask.astype(int)))
    result={'state':G,'max_abs_cshort_inversion':float(np.max(np.abs(reconstructed-ref['cshort']))),
            'max_abs_B_valid':float(np.max(np.abs(B[mask]))),'n_valid':int(mask.sum()),
            'min_g_valid':float(g[mask].min())}
    if result['max_abs_B_valid']>1e-6 or result['max_abs_cshort_inversion']>1e-6:
        raise RuntimeError('synthetic inversion did not recover B=0: '+str(result))
    return result


class JointFit:
    def __init__(self, t, ref, d):
        self.t=t; self.ref=ref; self.d=d; self.n=1/np.pi
        r=t.r; k=t.k
        taper=smoothstep((6.5-r)/.75)
        self.phi=np.column_stack([taper*np.exp(-.5*((r-c)/WIDTH)**2) for c in CENTERS])
        self.fphi=np.column_stack([t.forward(self.phi[:,j]) for j in range(NCOEF)])
        self.c0=ref['cshort']; self.ck0=t.forward(self.c0)
        self.ulk=2*np.pi*GTRAIN*special.erfc(k/2)/k
        self.mg=(d['r']>=0)&(d['r']<=6.5)
        self.mnonneg=(r<=6.5)
        self.ms=(d['k']>0)&(d['k']<=7)
        self.gmean,self.gsem=means(d['g']); self.smean,self.ssem=means(d['s'])
        self.gsigma=np.maximum(self.gsem[self.mg],.02)
        self.ssigma=np.maximum(self.ssem[self.ms],.04)
        self.ng=int(self.mg.sum()); self.ns=int(self.ms.sum())
        self.D=np.diff(np.eye(NCOEF),2,axis=0)
        self.last=None
    def forward(self,a,jac=False):
        ck=self.ck0+self.fphi@a-self.ulk
        den=1-self.n*ck
        safe=np.maximum(den,1e-4)
        sk=1/safe
        h=self.t.inverse((sk-1)/self.n)
        g=1+h
        gp=binavg(self.t.r,g,self.d['rlo'][self.mg],self.d['rhi'][self.mg])
        sp=np.interp(self.d['k'][self.ms],self.t.k,sk)
        if not jac:
            return gp,sp,g,sk,float(den.min())
        deriv=(den>1e-4).astype(float)*sk**2
        ds=self.n*deriv[:,None]*self.fphi
        dh=(self.t.mat @ ((deriv[:,None]*self.fphi)*self.t.weight[:,None]))/(np.pi*self.t.R**2)
        gj=binavg(self.t.r,dh,self.d['rlo'][self.mg],self.d['rhi'][self.mg])
        sj=np.column_stack([np.interp(self.d['k'][self.ms],self.t.k,ds[:,j]) for j in range(NCOEF)])
        return gj,sj,dh
    def fit(self,lam,omit=None,x0=None):
        mask=np.ones(len(self.d['blocks']),dtype=bool)
        if omit is not None: mask[omit]=False
        targetg=self.d['g'][mask].mean(axis=0)[self.mg]
        targets=self.d['s'][mask].mean(axis=0)[self.ms]
        def fun(a):
            gp,sp,g,_,_=self.forward(a)
            negative=np.minimum(g[self.mnonneg],0)/(.00005*np.sqrt(self.mnonneg.sum()))
            return np.r_[(gp-targetg)/(self.gsigma*np.sqrt(self.ng)),
                         (sp-targets)/(self.ssigma*np.sqrt(self.ns)),
                         negative, np.sqrt(lam/NCOEF)*a,
                         np.sqrt(lam/(NCOEF-2))*(self.D@a)]
        def jac(a):
            gj,sj,dh=self.forward(a,True)
            g=self.forward(a)[2]
            negjac=dh[self.mnonneg]*(g[self.mnonneg,None]<0)/(.00005*np.sqrt(self.mnonneg.sum()))
            return np.vstack([gj/(self.gsigma[:,None]*np.sqrt(self.ng)),
                              sj/(self.ssigma[:,None]*np.sqrt(self.ns)), negjac,
                              np.sqrt(lam/NCOEF)*np.eye(NCOEF),
                              np.sqrt(lam/(NCOEF-2))*self.D])
        result=optimize.least_squares(fun,np.zeros(NCOEF) if x0 is None else x0,
                jac=jac, max_nfev=5000,xtol=1e-10,ftol=1e-10,gtol=1e-10,
                bounds=(-8*np.ones(NCOEF),8*np.ones(NCOEF)))
        gp,sp,g,s,den=self.forward(result.x)
        if not result.success or den<=0:
            raise RuntimeError(f'fit failed: {result.message}, min denominator {den}')
        return {'coef':result.x, 'g':g,'s':s,'min_den':den,
                'min_g_r_le_6p5':float(np.min(g[self.mnonneg])),
                'success':bool(result.success),'message':result.message,
                'nfev':result.nfev,'cost':float(result.cost),
                'training_g_rmse':float(np.sqrt(np.mean((gp-targetg)**2))),
                'training_S_rmse':float(np.sqrt(np.mean((sp-targets)**2)))}
    def bridge(self,fit):
        r=self.t.r; g=fit['g']; cs=self.c0+self.phi@fit['coef']
        valid=(r>=1)&(r<=5.5)&(g>=.1)
        ii=np.flatnonzero(valid)
        if len(ii)<20 or np.any(np.diff(ii)!=1) or r[ii[0]]>1.1 or r[ii[-1]]<5.45:
            raise RuntimeError('invalid or disconnected positive-g region for bridge extraction')
        raw=np.full_like(r,np.nan)
        raw[valid]=np.log(g[valid])-(g[valid]-1)+cs[valid]+GTRAIN*special.erfc(r[valid])/r[valid]
        # Never evaluate log outside the validity mask. Assumption outside it is B=0.
        taper=smoothstep((r-1)/.3)*smoothstep((5.5-r)/1.0)
        B=np.zeros_like(r); B[valid]=raw[valid]*taper[valid]
        return B,raw,cs,valid


def solve_bridge(t,G,B,initial):
    model=hnc.HNC(t,G,ALPHA)
    model.us=model.us-B
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',category=RuntimeWarning)
        sol=optimize.root(model.calc,initial,method='anderson',
             options={'maxiter':3500,'fatol':1e-9,
                      'jac_options':{'alpha':.05,'M':12,'w0':.01},'line_search':None})
    ans=model.result(sol.x)
    if (not sol.success) or ans['max_residual']>2e-9 or ans['min_sk']<=0:
        raise RuntimeError(f'closure failed at G={G}: {sol.message}, residual={ans["max_residual"]}')
    return ans


def solve_with_continuation(t,G,B,initial):
    """Try requested full bridge; retain failure and continue its amplitude."""
    try:
        ans=solve_bridge(t,G,B,initial)
        return ans, {'direct_success':True,'continuation_steps':0}
    except Exception as err:
        direct=str(err)
        print('direct_closure_failed',G,repr(direct),flush=True)
        gamma=initial
        for stage in range(1,11):
            try:
                ans=solve_bridge(t,G,B*(stage/10),gamma)
                gamma=ans['gamma']
            except Exception as continuation_err:
                raise RuntimeError(f'direct failed: {direct}; continuation failed at {stage}/10: {continuation_err}') from continuation_err
        return ans, {'direct_success':False,'direct_failure':direct,'continuation_steps':10}


def metrics(t,d,base,pred):
    gm,gs=means(d['g']);sm,ss=means(d['s'])
    gb=binavg(t.r,base['g'],d['rlo'],d['rhi'])
    gp=binavg(t.r,pred['g'],d['rlo'],d['rhi'])
    sb=np.interp(d['k'],t.k,base['sk']);sp=np.interp(d['k'],t.k,pred['sk'])
    mg=(d['r']>=.8)&(d['r']<=5.5);ms=(d['k']>=.5)&(d['k']<=7)
    def row(obs,b,p,mask,block):
        eb=float(np.sqrt(np.mean((b[mask]-obs[mask])**2)))
        ep=float(np.sqrt(np.mean((p[mask]-obs[mask])**2)))
        delta=np.mean((p[None,mask]-block[:,mask])**2-(b[None,mask]-block[:,mask])**2,axis=1)
        return {'baseline_rmse':eb,'bridge_rmse':ep,'ratio_bridge_to_hnc':ep/eb,
                'delta_mse_block_mean':float(delta.mean()),
                'delta_mse_block_sem_descriptive':float(delta.std(ddof=1)/np.sqrt(len(delta))),
                'n_points':int(mask.sum())}
    return {'g':row(gm,gb,gp,mg,d['g']), 'S':row(sm,sb,sp,ms,d['s']),
            'max_residual':pred['max_residual'],'min_S':pred['min_sk']},(gm,gs,gb,gp,sm,ss,sb,sp,mg,ms)


def writecsv(path,names,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(names);w.writerows(rows)


def scalarfit(f):
    return {k:v for k,v in f.items() if not isinstance(v,np.ndarray)}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'inversion/results')
    args=ap.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
    tstart=time.time()
    print('start',datetime.datetime.now().astimezone().isoformat(),flush=True)
    print('assumptions: inversion/PLAN.md; exploratory not an exact bridge; 1 BLAS thread',flush=True)
    t=hnc.Hankel(NGRID,RGRID)
    ref=np.load(ROOT/'baseline/results/N768_R30/G10.npz')
    if not (np.allclose(t.r,ref['r']) and np.allclose(t.k,ref['k'])):
        raise RuntimeError('baseline and inversion grids differ')
    sy=synthetic(t,ref,out); print('synthetic',json.dumps(sy),flush=True)
    d=data(TRAIN); hold={G:data(p) for G,p in HOLD.items()}
    print('inputs',json.dumps({'training':d['id'],'training_blocks':d['blocks'],
          'holdout':{str(G):{'input':x['id'],'blocks':x['blocks']} for G,x in hold.items()}}),flush=True)
    J=JointFit(t,ref,d)
    bases={}
    for G in HOLD:
        if G==36:
            x=np.load(ROOT/'baseline/results/N768_R30/G36.npz')
            bases[G]={k:x[k] for k in ('g','sk','gamma')}
        else:
            x=hnc.solve(t,G,ALPHA,init=ref['gamma']*(G/GTRAIN),tol=1e-9)
            if not x['success'] or x['max_residual']>2e-9: raise RuntimeError('G5 HNC baseline failed')
            bases[G]=x
    summary={'synthetic':sy,'parameters':{'Ngrid':NGRID,'R':RGRID,'alpha':ALPHA,
          'basis_centers':CENTERS.tolist(),'basis_width':WIDTH,'train_gamma':10,
          'g_sigma_floor':.02,'S_sigma_floor':.04,'negative_g_penalty_scale':.00005,'regularizers':[.01,.1,1.],
          'primary_regularizer':.1,'core_taper':[1,1.3],'tail_taper':[4.5,5.5],
          'g_min_for_log':.1,'g_score_region':[.8,5.5],'S_score_region':[.5,7],
          'training_data':d['id'],'holdout_data':{str(k):v['id'] for k,v in hold.items()},
          'training_blocks':len(d['blocks']),'n_train_g':J.ng,'n_train_S':J.ns},
          'fits':{},'jackknife':[]}
    primary=None;primary_predictions={};results_arrays={}
    for lam in [.01,.1,1.]:
        fit=J.fit(lam)
        B,raw,cs,valid=J.bridge(fit)
        info=scalarfit(fit);info['coefficients']=fit['coef'].tolist();info['holdout']={}
        for G in HOLD:
            try:
                pred,route=solve_with_continuation(t,G,B*(G/GTRAIN),bases[G]['gamma'])
                m,arr=metrics(t,hold[G],bases[G],pred)
                m['solver_route']=route
                info['holdout'][str(G)]=m
                if lam==.1: primary_predictions[G]=pred;results_arrays[G]=arr
            except Exception as e:
                info['holdout'][str(G)]={'failure':str(e)}
        summary['fits'][str(lam)]=info
        print('regularizer',lam,json.dumps(info),flush=True)
        if lam==.1:
            primary=fit
            writecsv(out/'bridge_gamma10.csv',
                     ['r','g_model','c_short','B_raw_if_valid','B_operational','valid_for_log'],
                     zip(t.r,fit['g'],cs,raw,B,valid.astype(int)))
            writecsv(out/'coefficients_gamma10.csv',['j','center','width','coefficient'],
                     ((i,CENTERS[i],WIDTH,fit['coef'][i]) for i in range(NCOEF)))
    for G in primary_predictions:
        d0=hold[G];gm,gs,gb,gp,sm,ss,sb,sp,mg,ms=results_arrays[G]
        writecsv(out/f'holdout_G{G}_g.csv',['r_low','r_high','g_mc_mean','g_mc_block_sem',
                 'g_hnc','g_bridge','in_score_region'],zip(d0['rlo'],d0['rhi'],gm,gs,gb,gp,mg.astype(int)))
        writecsv(out/f'holdout_G{G}_S.csv',['k','n_vectors','S_mc_mean','S_mc_block_sem',
                 'S_hnc','S_bridge','in_score_region'],zip(d0['k'],d0['count'],sm,ss,sb,sp,ms.astype(int)))
    # Leave-one-block-out fits preserve paired g and S blocks and frozen weights.
    for j in range(len(d['blocks'])):
        try:
            fit=J.fit(.1,omit=j,x0=primary['coef'])
            B,raw,cs,valid=J.bridge(fit)
            jrow={'omitted_block':int(d['blocks'][j]),'coef':fit['coef'].tolist(),'holdout':{}}
            for G in HOLD:
                try:
                    pred,route=solve_with_continuation(t,G,B*(G/GTRAIN),bases[G]['gamma'])
                    m,_=metrics(t,hold[G],bases[G],pred);m['solver_route']=route;jrow['holdout'][str(G)]=m
                except Exception as e:
                    jrow['holdout'][str(G)]={'failure':str(e)}
            summary['jackknife'].append(jrow)
            print('omitted',j,json.dumps(jrow),flush=True)
        except Exception as e:
            jrow={'omitted_block':int(d['blocks'][j]),'failure':str(e)}
            summary['jackknife'].append(jrow);print('omitted_failure',json.dumps(jrow),flush=True)
    summary['elapsed_seconds']=time.time()-tstart
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('elapsed_seconds',summary['elapsed_seconds'],flush=True)

if __name__=='__main__':
    main()
