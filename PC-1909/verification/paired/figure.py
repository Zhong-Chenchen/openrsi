"""Static research figure from the archived summaries."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from summarize import HERE,rows,classify

fig,axes=plt.subplots(1,2,figsize=(11.2,4.5),layout='constrained')
navy,red,light='#1b4965','#b83e2b','#358778'
paths=rows('full.csv')
for name,color,label in [('both_clean',navy,'Both clean'),('recovery',red,'Recovered')]:
    samples=[r for r in paths if classify(r)==name and r['early_equal_atoms']]
    x=np.array([float(r['early_equal_atoms']) for r in samples])
    y=np.array([float(r['early_twice_atoms']) for r in samples])
    axes[0].scatter(x,y,color=color,alpha=.72,s=13,edgecolors='none',label=f'{label}  ({len(x)})')
axes[0].plot([.0003,2],[.0003,2],color='.38',lw=1,ls='--')
axes[0].set(xscale='log',yscale='log',xlabel='Displacement at equal updates (Å)',
            ylabel='Displacement at 2× default updates (Å)',title='First 50 updates')
axes[0].legend(frameon=False,loc='upper left')
transport={r['identifier']:r for r in rows('transport.csv')}
matches=rows('matches.csv')
for arm,label,color in [('control','Matched common successes',navy),('recovery','Fast recoveries',red)]:
    v=np.sort([float(transport[r[arm]]['terminal_lb']) for r in matches])
    axes[1].step(v,1-np.arange(1,len(v)+1)/len(v),where='post',color=color,lw=2,label=label)
axes[1].axvline(.1,linestyle='--',lw=1,color='.25')
axes[1].scatter([.1,.1],[16/27,5/27],c=[red,navy],zorder=5)
for y,k,color in [(16/27,16,red),(5/27,5,navy)]:
    axes[1].annotate(f'{k}/27',(.1,y),xytext=(6,4),textcoords='offset points',color=color)
axes[1].set(xscale='log',xlabel='Terminal lower bound against all default frames (Å)',
            ylabel='Fraction above threshold',title='No matching default frame',ylim=(-.02,1.04))
axes[1].legend(frameon=False,loc='lower left')
for ax in axes:
    ax.spines[['top','right']].set_visible(False)
    ax.grid(which='major',color='#e8edf1',lw=.6)
    ax.set_axisbelow(True)
fig.savefig(HERE/'paired.png',dpi=200)
