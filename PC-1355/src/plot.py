"""Plot calibration, preparation dependence, size diagnostics and slow aging."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def read(path):
    with open(path,newline='') as f:
        return list(csv.DictReader(f))


def main():
    maps=read('results/study-maps.csv')
    summary=read('results/study-summary.csv')
    bicrystals=read('results/bicrystal.csv')
    frames=read('results/study-56.csv')
    fig,ax=plt.subplots(2,2,figsize=(11.5,8.4),layout='constrained')
    for seed in (135510,135511):
        points=[]
        for initial in ('fluid','implanted'):
            a=next(r for r in maps if int(r['seed'])==seed and r['n']=='4356' and
                   r['protocol']=='random' and r['initial']==initial and r['stage']=='low' and
                   float(r['gap'])==5.6 and float(r['threshold'])==3)
            points.append(float(a['psi6']))
        ax[0,0].plot([0,1],points,'o-',label=f'pin map {seed}')
    ax[0,0].set_xticks([0,1],['Fluid cooled','Implanted'])
    ax[0,0].set_ylabel(r'$|\langle\psi_6\rangle|$')
    ax[0,0].set_title('Same random pin maps, low temperature')
    ax[0,0].legend(frameon=False)
    for stage,style in [('low','o-'),('near','s-'),('high','^-')]:
        rows=[r for r in summary if r['protocol']=='random' and r['initial']=='implanted' and
              r['stage']==stage and float(r['gap'])==5.6 and float(r['threshold'])==3]
        rows.sort(key=lambda r:int(r['n']))
        xx=[int(r['n']) for r in rows]
        yy=[float(r['gb_fraction_mean']) for r in rows]
        err=[float(r['gb_fraction_sem']) if int(r['gb_fraction_n'])>1 else np.nan for r in rows]
        counts='/'.join(r['maps'] for r in rows)
        ax[0,1].errorbar(xx,yy,yerr=err,fmt=style,capsize=3,label=f'{stage} ({counts})')
    ax[0,1].set_xscale('log')
    ax[0,1].set_xticks([1024,4356,9216],['1024','4356','9216'])
    ax[0,1].set_ylabel('Fraction of defective sites in proxy')
    ax[0,1].set_xlabel('Particle count N')
    ax[0,1].set_title('Implanted RP, map mean ± SEM')
    ax[0,1].legend(frameon=False,title='Maps by N')
    for gap,style in [(2.15,'o-'),(5.6,'s-'),(8.0,'^-')]:
        rows=[r for r in bicrystals if float(r['gap_a'])==gap]
        ax[1,0].plot([float(r['offset_a']) for r in rows],
                     [float(r['gb_fraction']) for r in rows],style,label=f'{gap:g}a gap')
    ax[1,0].set_xlabel('Relative grain offset / a')
    ax[1,0].set_ylabel('Fraction of defective sites in proxy')
    ax[1,0].set_ylim(-0.04,1.05)
    ax[1,0].set_title('Known-angle bicrystal calibration')
    ax[1,0].legend(frameon=False)
    for name,label in [('base-cp-135510','CP, 0.0210'),('matched-rp-135510','RP, 0.0162')]:
        xx=[]
        yy=[]
        for r in frames:
            if r['run']!=name or r['stage'] not in ('high','age'):
                continue
            frame=int(r['frame'])
            sweep=4000+500*(frame+1) if r['stage']=='high' else 8000+2000*(frame+1)
            xx.append(sweep)
            yy.append(float(r['psi6']))
        order=np.argsort(xx)
        if len(order):
            ax[1,1].plot(np.array(xx)[order],np.array(yy)[order],'.-',label=label)
    ax[1,1].set_xlabel('Sweeps since heating to indicated temperature')
    ax[1,1].set_ylabel(r'$|\langle\psi_6\rangle|$')
    ax[1,1].set_title('One history per protocol at N=4356')
    ax[1,1].legend(frameon=False)
    fig.suptitle('Finite-history diagnostics')
    path=Path('results/diagnostics.png')
    fig.savefig(path,dpi=180)
    print(path)


if __name__=='__main__':
    main()
