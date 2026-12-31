"""Reproducible illustration of the independent PC-8619 closure reanalysis."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'verification'))
from qna_reanalysis import calculate


def main():
    fig,ax=plt.subplots(1,3,figsize=(12.1,3.5),constrained_layout=True)
    colors={'c':'#2367a1','d':'#b55232'}
    for name in ('c','d'):
        z=np.load(Path('sources/pc8619')/(name+'.npz'))
        m=z['shells'][1:-1]; dk=float(z['dk']); data=z['budget']; r=calculate(data,dk,m)
        e=data[:,0,:].mean(axis=0)[m]; col=colors[name]
        label={'c':'c: N=320, L=12.8','d':'d: N=480, L=20'}[name]
        ax[0].loglog(r['k'],e,'o-',ms=3,lw=1.3,color=col,label=label)
        ax[1].plot(r['k'],r['cubic_ratio'],'o-',ms=3,lw=1.3,color=col,label=name)
        for key,style,label2 in [('flux','-','direct flux'),
                                 ('flux_from_measured',':','measured budget'),
                                 ('flux_from_qna','--','QNA budget')]:
            val=r[key]-r[key][0]
            ax[2].semilogy(r['cut'][1:],val[1:],style,lw=1.5,color=col,
                           label=f'{name}: {label2}')
    refk=np.array([2.,7.5]);ax[0].loglog(refk,0.65*(refk/2.)**(-1.5),'k--',lw=1,label=r'$k^{-3/2}$ guide')
    ax[0].set(xlabel='shell center $k$',ylabel='$E(k)$',title='Archived strong-activity spectra')
    ax[1].axhline(1,color='black',ls='--',lw=1,label='QNA = measured')
    ax[1].set(xlabel='shell center $k$',ylabel=r'$C_{\rm measured}/C_{\rm QNA}$',
              title='Cubic spectral work',ylim=(0.55,1.05))
    ax[2].set(xlabel='cumulative cut $K$',ylabel=r'$F(K)-F(K_0)$',
              title='Flux change anchored at $K_0$')
    for a in ax:
        a.grid(alpha=.18,which='both');a.legend(frameon=False,fontsize=7,loc='best')
    fig.text(.5,-.055,'Data: Qingyun Qian, Physics Commons #13963 (CC BY 4.0); PC-2519 reanalysis',
             ha='center',fontsize=8)
    out=Path('results/closure_audit.png');fig.savefig(out,dpi=180,bbox_inches='tight');plt.close(fig)
    print('Wrote',out)

if __name__=='__main__': main()
