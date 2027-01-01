"""Whole-structure tests from compact evidence, in eV per atom."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent


def read(path):
    with (ROOT/path).open(newline='') as f:
        return list(csv.DictReader(f))


navy = '#15436A'
teal = '#007F72'
clay = '#B74A30'
fig, (left,right) = plt.subplots(1,2,figsize=(11.4,4.6),layout='constrained',
                                gridspec_kw={'width_ratios':[1.15,1]})
data = read('mixture/cases.csv')
for ds,marker,color,label in [('OQ','o',teal,'OQMD'),('MP','^',navy,'Materials Project'),('U5','s',clay,'JARVIS')]:
    rows = [r for r in data if r['side']=='high' and r['dataset']==ds and r['reference_error_20000']]
    x = [max(float(r['loss_'+n]) for n in ['20000','55000']) for r in rows]
    y = [min(float(r['reference_error_'+n]) for n in ['20000','55000']) for r in rows]
    left.scatter(x,y,c=color,marker=marker,s=28,alpha=.77,edgecolor='white',linewidth=.4,
                 label=f'{label} ({len(rows)})')
left.axhline(.1,color='.32',ls=':',lw=1.2)
left.axvline(.1,color='.32',ls=':',lw=1.2)
left.fill_between([0,.1],.1,.85,color='#E1F1ED',zorder=-1)
left.set_yscale('symlog',linthresh=.10)
left.set_xscale('symlog',linthresh=.10)
left.set(xlabel='Larger graph error across sizes',ylabel='Smaller mixture error floor across sizes',
         title='Feasible element mixtures on fixed high-p panels')
left.set_xticks([0,.05,.10,.2,.5,1],['0','.05','.10','.2','.5','1'])
left.set_yticks([0,.05,.10,.2,.4,.8],['0','.05','.10','.2','.4','.8'])
left.set_xlim(-.004,1.25)
left.set_ylim(-.006,.85)
left.legend(loc='upper right',frameon=False,fontsize=9)
row = next(r for r in data if r['dataset']=='OQ' and r['id']=='1505989')
y = float(row['y'])
right.axvspan(y-.1,y+.1,color='#E1F1ED',label='Reference ±0.10')
right.axvline(y,ls=':',lw=1.4,c=teal)
for j,n in enumerate(['20000','55000']):
    pos = 1-j
    lo,hi = [float(row['reference_'+k+'_'+n]) for k in ['lo','hi']]
    right.plot([lo,hi],[pos,pos],c=navy,lw=6,solid_capstyle='butt',label='Training mixtures' if j==0 else None)
    score = next(t for t in read('hull/cases.csv') if t['dataset']=='OQ' and t['id']==row['id'])
    pred = float(score['mean_pred_'+n])
    right.scatter(pred,pos,marker='D',s=65,c=clay,label='Graph prediction' if j==0 else None,zorder=4)
    right.annotate(f'{lo:.3f}',(lo,pos),xytext=(0,11),textcoords='offset points',ha='center',fontsize=9)
    right.annotate(f'{hi:.3f}',(hi,pos),xytext=(0,11),textcoords='offset points',ha='center',fontsize=9)
right.set(yticks=[0,1],yticklabels=['55k','20k'],ylim=(-.65,1.53),xlim=(-1.1,.75),
          title='AsGaNdPdRh  ·  OQMD 1505989',xlabel='Formation energy (eV/atom)')
right.legend(loc='lower right',frameon=False,fontsize=9)
for ax in (left,right):
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=9)
fig.savefig(ROOT/'transfer.png',dpi=180)
print('saved transfer.png')
