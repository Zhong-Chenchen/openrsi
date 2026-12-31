"""Check exact trajectories, energy changes, and free diffusion before production."""
import argparse
import json
from pathlib import Path
import numpy as np
from mc import advance, crystal, hard_disks, implant, potential, WIDTH, DIAM, ROOT


def validate():
    rng = np.random.default_rng(135300)
    obj = {}
    for label, gamma, width in [('strong',85.47,WIDTH),('mild',10.0,2*WIDTH),('free',0.0,WIDTH)]:
        x = hard_disks(256,rng)
        x += np.array([.95,-1.95])*16
        y = x.copy()
        e0 = potential(x,gamma)
        a, stats = advance(x,3,gamma,135301,42,3,half_width=width)
        b, direct = advance(y,3,gamma,135301,42,3,skin=0,half_width=width)
        assert stats['rebuilds']>1 and stats['accepted']==direct['accepted']
        np.testing.assert_array_equal(a,b)
        np.testing.assert_array_equal(a[:,:3],np.broadcast_to(x[:3],a[:,:3].shape))
        de = potential(x,gamma)-e0
        assert abs(de-stats['delta_energy']) < 1e-7
        obj[label] = dict(accepted=stats['accepted'],attempts=stats['attempts'],
                          rebuilds=stats['rebuilds'],abs_energy_error=abs(de-stats['delta_energy']),
                          max_coordinate_difference=float(abs(a-b).max()))
    x = crystal(20,20)
    init = x.copy()
    samples,stats = advance(x,0,0,135302,128,36)
    jumps = np.diff(np.concatenate([init[None],samples]),axis=0)
    norms = np.sum(jumps*jumps,axis=2)/DIAM**2
    assert stats['accepted']==stats['attempts']
    obj['calibration'] = dict(free_msd_per_tau_d2=float(norms.mean()),expected=1.,
                              block_se=float(norms.mean(axis=1).std(ddof=1)/np.sqrt(len(norms))))
    assert abs(norms.mean()-1.) < 5*obj['calibration']['block_se']
    lattice = crystal(35,40)
    pins = hard_disks(1400,rng)[:7]
    tagged, offset = implant(lattice,pins)
    np.testing.assert_allclose(tagged[:7],pins,atol=1e-12)
    _, probe = advance(tagged,7,85.47,135303,4,25)
    print('pilot 100 sweeps wall seconds',probe['wall_s'],flush=True)
    obj['pilot']={k:v for k,v in probe.items() if k!='wall_s'}
    return obj


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'results/mc_checks.json')
    args = parser.parse_args()
    result = json.dumps(validate(),indent=2)+'\n'
    print(result)
    args.out.write_text(result)
