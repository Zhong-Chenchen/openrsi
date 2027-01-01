"""Regenerate the four-panel comparison using only the published tables."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open(newline='') as stream:
        return list(csv.DictReader(stream))


scores = read('duration-estimates.csv')
calibration = read('calibration/summary.csv')
stress = read('stress.csv')
colors = ['#136B67','#B44D2C']
fig, axes = plt.subplots(2,2,figsize=(10.8,7.1), layout='constrained')
for index, (seed, color) in enumerate(zip(('42','123'),colors)):
    ax = axes[0,index]
    mae = {(r['panel'],r['method']):float(r['mae']) for r in scores if r['seed']==seed}
    x = [8036,24110,80366]
    for panel, methods, marker, line_color, label in [
            ('all',('A','D','F'),'o','#20354B','H, raw'),
            ('all',('A','D_center','F_center'),'D',color,'H, anchored'),
            ('id',('A','D','F'),'s','#898377','H-free, raw')]:
        ax.plot(x,[mae[panel,m] for m in methods],marker=marker,color=line_color,lw=2,label=label)
    ax.set_xscale('log')
    ax.set_xticks(x,[f'{n:,}' for n in x])
    ax.minorticks_off()
    ax.set(xlim=(6400,102000),ylim=(.015,.42),xlabel='H-free training crystals',
           title=f'Seed {seed}   ·   fixed 25 epochs',ylabel='MAE (eV/atom)')
    ax.legend(loc='center',bbox_to_anchor=(.5,.47),ncol=3,fontsize=8,frameon=False,
              handlelength=1.6,columnspacing=1)
    rows = [r for r in calibration if r['seed']==seed and r['n_train']=='80366']
    values = np.array([[float(row[k]) for k in ('probes','mean','q025','q975','small')] for row in rows])
    m,center,lo,hi,small = values.T
    ax = axes[1,0]
    pos = m*(.92 if index==0 else 1.09)
    ax.errorbar(pos,center-small,yerr=[center-lo,hi-center],capsize=3,marker='o',color=color,
                label=f'Seed {seed}',lw=1.4)
    ax.set_xscale('log',base=4)
    ax.set_xticks(m,[str(int(q)) for q in m])
    candidates = [r for r in stress if r['seed']==seed and r['comparator']=='small'
                  and r['n_train']=='80366']
    deletions = [min(int(r['minimum_deletions']) for r in candidates if int(r['k'])==k)
                 for k in range(51)]
    axes[1,1].step(range(51),deletions,where='post',lw=1.9,color=color,label=f'Seed {seed}')
    axes[1,1].scatter(16,deletions[16],marker='o',color=color,zorder=4)
    axes[1,1].annotate(str(deletions[16]),(16,deletions[16]),xytext=(6,5),textcoords='offset points',
                       color=color,fontsize=10)
axes[1,0].axhline(0,c='#20354B',lw=1,ls=':')
axes[1,0].set(xlabel='Unlabelled draws per fold',title='Calibration variability at 80,366',
              ylabel='Anchored minus small MAE (eV/atom)')
axes[1,1].set(title='Worst-case deletion at 80,366',xlabel='Calibration crystals removed',
              ylabel='Fewest systems to erase the win',xlim=(0,50),ylim=(-5,190))
for ax in axes[1]:
    ax.legend(loc='upper right',fontsize=9,frameon=False)
for ax in axes.flat:
    ax.grid(axis='y',color='#E8E9E8',lw=.7)
    ax.set_axisbelow(True)
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=9)
fig.savefig(ROOT/'scaling.png',dpi=165)
print('saved scaling.png')
