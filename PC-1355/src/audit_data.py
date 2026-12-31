"""Check saved run hashes, pin immobility, energies, and continuation states."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from simulate import energy


def check_stage(run, spec, record, pins_expected):
    path=run/(record['name']+'.npz')
    assert sha256(path.read_bytes()).hexdigest()==record['sha256'], path
    with np.load(path) as data:
        xy=data['positions']
        initial=data['initial']
        box=data['box']
        pinned=int(data['pins'])
        assert xy.shape==(record['frames'],spec['n'],2)
        assert initial.shape==(spec['n'],2)
        assert np.all(box==np.array(spec['box']))
        assert np.all(xy>=0) and np.all(xy<box)
        assert record['attempts']==(spec['n']-pinned)*record['sweeps']
        assert 0 <= record['accepted'] <= record['attempts']
        if pinned:
            assert pinned==spec['pins']
            assert np.array_equal(initial[:pinned],pins_expected)
            assert np.all(xy[:,:pinned,:]==pins_expected[None,:,:])
        residual=energy(xy[-1],box)-energy(initial,box)-record['energy_change']
        assert abs(residual)<2e-7, (path,residual)
        return float(abs(residual))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('runs',type=Path,nargs='+')
    p.add_argument('--out',type=Path,default=Path('results/data-audit.json'))
    a=p.parse_args()
    count=0
    high_count=0
    age_count=0
    maximum=0.
    verified=[]
    for run in a.runs:
        spec=json.loads((run/'spec.json').read_text())
        complete=json.loads((run/'complete.json').read_text())
        assert complete['spec']==spec
        pins=np.load(run/'quenched.npy')
        assert pins.shape==(spec['pins'],2)
        for record in complete['stages']:
            maximum=max(maximum,check_stage(run,spec,record,pins))
            count+=1
        for warm,stage in [('low_warmup','low'),('near_warmup','near')]:
            with np.load(run/(warm+'.npz')) as first, np.load(run/(stage+'.npz')) as second:
                assert np.array_equal(first['positions'][-1],second['initial'])
        with np.load(run/'low.npz') as first, np.load(run/'near_warmup.npz') as second:
            assert np.array_equal(first['positions'][-1],second['initial'])
        high=run/'high-record.json'
        if high.exists():
            rec=json.loads(high.read_text())
            assert rec['source_near_sha256']==sha256((run/'near.npz').read_bytes()).hexdigest()
            for stage in rec['stages']:
                maximum=max(maximum,check_stage(run,spec,stage,pins))
                high_count+=1
            with np.load(run/'near.npz') as first, np.load(run/'high_warmup.npz') as second:
                assert np.array_equal(first['positions'][-1],second['initial'])
            with np.load(run/'high_warmup.npz') as first, np.load(run/'high.npz') as second:
                assert np.array_equal(first['positions'][-1],second['initial'])
        age=run/'age-record.json'
        if age.exists():
            rec=json.loads(age.read_text())
            assert rec['source_high_sha256']==sha256((run/'high.npz').read_bytes()).hexdigest()
            maximum=max(maximum,check_stage(run,spec,rec,pins))
            age_count+=1
            with np.load(run/'high.npz') as first, np.load(run/'age.npz') as second:
                assert np.array_equal(first['positions'][-1],second['initial'])
        verified.append(run.name)
    pairs=[]
    for seed in (135510,135511):
        fluid=Path(f'data/base-rp-{seed}')
        implanted=Path(f'data/matched-rp-{seed}')
        if fluid in a.runs and implanted in a.runs:
            assert np.array_equal(np.load(fluid/'quenched.npy'),np.load(implanted/'quenched.npy'))
            pairs.append(seed)
    output=dict(runs=len(verified),stages=count,high_stages=high_count,age_stages=age_count,
                maximum_abs_energy_residual=maximum,matched_pin_seeds=pairs,verified=verified)
    a.out.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))
    print('All data integrity and energy checks passed')


if __name__=='__main__':
    main()
