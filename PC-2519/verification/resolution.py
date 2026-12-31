"""Compare matching physical shells and equal-duration windows, not fitted curves."""
import json
import numpy as np


def lslope(y,lo,hi):
    k=np.arange(lo,hi+1)
    return float(np.polyfit(np.log(k),np.log(y[k]),1)[0])


def inspect(name):
    z=np.load('results/'+name+'.npz')
    use=(z['time']>=4-1e-9)&(z['time']<=12+1e-9)
    t=z['time'][use]; e=z['energy'][use]; a=z['adv'][use]; c=z['cubic'][use]
    mean=e.mean(axis=0); amean=a.mean(axis=0); cmean=c.mean(axis=0)
    flux=-np.cumsum(amean)
    blocks=[]
    for start in (4,6,8,10):
        m=(t>=start-1e-9)&(t<start+2-1e-9)
        blocks.append(lslope(e[m].mean(axis=0),1,4))
    return {'samples':len(t),'energy_mean':float(mean.sum()),
            'E_k1_4_slope':lslope(mean,1,4),'block_slopes_k1_4':blocks,
            'E_k3_10_slope':lslope(mean,3,10),'E_k1_4':mean[1:5].tolist(),
            'flux_k1_4':flux[1:5].tolist(),
            'cubic_to_quasinormal_k1_4':(cmean[1:5]/(-4*mean.sum()*mean[1:5])).tolist()}


def main():
    a=inspect('strong256-fixed'); b=inspect('strong384-fixed')
    out={'common_window':'4 <= t <= 12','n256':a,'n384':b,
         'notes':'same PDE, box, seed number and time window; grids have independently sampled initial fields; 4 blocks are descriptive, not confidence intervals.'}
    print(json.dumps(out,indent=2))
    assert a['samples']==b['samples']==401
    print('PASS matching-window comparison generated; agreement is not asserted')

if __name__=='__main__': main()
