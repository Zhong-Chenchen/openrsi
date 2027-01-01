#!/usr/bin/env python3
"""Blockwise OZ inversion audit for the Gamma=10 MC trajectory.

This intentionally excludes k<2, where finite-box S is ill-conditioned, and
reports a descriptive bridge envelope from each paired block. It is an audit,
not a second likelihood or a thermodynamic-limit estimate.
"""
import argparse, csv, json
from pathlib import Path
import sys
import numpy as np
from scipy import special
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'baseline'))
import hnc

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,default=Path('inversion/results/direct_block_inversion')); a=ap.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parent.parent; pref=root/'simulation/baseline_g10_n64_s62991001'; ref=np.load(root/'baseline/results/N768_R30/G10.npz'); t=hnc.Hankel(768,30); G=10.
    gr=np.genfromtxt(str(pref)+'_g.csv',delimiter=',',names=True); sr=np.genfromtxt(str(pref)+'_sk.csv',delimiter=',',names=True); blocks=np.unique(gr['block']);
    g0=gr[gr['block']==blocks[0]]; r=(g0['r_low']+g0['r_high'])/2; g=np.array([gr['g'][gr['block']==b] for b in blocks]);
    q0=sr[sr['block']==blocks[0]]; k=np.unique(np.round(q0['k'],8)); S=np.array([[q['S'][np.isclose(q['k'],kk,atol=1e-8)].mean() for kk in k] for q in [sr[sr['block']==b] for b in blocks]])
    ul=2*np.pi*G*special.erfc(k/2)/k; c0=np.interp(k,t.k,t.forward(ref['cshort'])); cobs=np.pi*(1-1/S)+ul; delta=cobs-c0
    sel=(k>=2)&(k<=6.5); centers=np.linspace(1.5,7,14); width=.7; phi=np.exp(-.5*((k[:,None]-centers)/width)**2); sem=np.maximum(delta.std(0,ddof=1)/np.sqrt(len(blocks)),.2)
    B=[]; co=[]
    for j in range(len(blocks)):
        A=np.vstack([phi[sel]/sem[sel,None],np.sqrt(.1)*np.eye(len(centers))]); y=np.r_[delta[j,sel]/sem[sel],np.zeros(len(centers))]; aj=np.linalg.lstsq(A,y,rcond=None)[0]; co.append(aj)
        cs=ref['cshort']+t.inverse(np.exp(-.5*((t.k[:,None]-centers)/width)**2)@aj); gb=np.interp(t.r,r,g[j]); us=G*special.erfc(t.r)/t.r; valid=(t.r>=1.2)&(t.r<=4.5)&(gb>.1); raw=np.zeros_like(t.r); raw[valid]=np.log(gb[valid])-(gb[valid]-1)+cs[valid]+us[valid]; taper=np.clip((t.r-1.15)/.25,0,1)*np.clip((4.65-t.r)/.35,0,1); B.append(raw*taper)
    B=np.array(B); mask=(t.r>=1.5)&(t.r<=4.0); probe=[1.5,2,2.5,3,3.5,4]
    rows=[]
    for rr in probe:
        ii=np.argmin(abs(t.r-rr)); x=B[:,ii]; rows.append({'r':float(t.r[ii]),'B_mean':float(x.mean()),'B_sem':float(x.std(ddof=1)/np.sqrt(len(x))),'B_min':float(x.min()),'B_max':float(x.max())})
    model=np.genfromtxt(root/'inversion/results/bridge_gamma10.csv',delimiter=',',names=True); bm=np.interp(t.r,model['r'],model['B_operational']); d=B[:,mask]-bm[mask]; summary={'gamma':10,'blocks':len(blocks),'k_fit_region':[2,6.5],'r_report_region':[1.2,4.5],'basis_centers':centers.tolist(),'ridge':.1,'B_mean_abs_block_sem':float(np.mean(np.std(B[:,mask],axis=0,ddof=1)/np.sqrt(len(blocks)))),'model_vs_block_mean_rmse':float(np.sqrt(np.mean((B[:,mask].mean(0)-bm[mask])**2))),'block_jackknife_probe':rows,'caution':'paired blocks from one trajectory, finite-box and low-k systematics are not included'}
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n'); np.savetxt(a.out/'bridge_blocks.csv',np.c_[t.r,B.T],delimiter=',',header='r,'+','.join('block%d'%i for i in range(len(blocks))),comments=''); (a.out/'coefficients.csv').write_text('block,'+','.join('a%d'%i for i in range(len(centers)))+'\n'+'\n'.join(','.join([str(i)]+[f'{v:.17g}' for v in co[i]]) for i in range(len(co)))+'\n'); print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
