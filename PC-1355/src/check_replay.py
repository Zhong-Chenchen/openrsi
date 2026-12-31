"""Reproduce every frame of the short saved random-pin pilot."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np


def main():
    stages=['fluid','cool0','cool1','cool2','low_warmup','low','near_warmup','near']
    with tempfile.TemporaryDirectory(prefix='pc1355-replay-') as temp:
        output=Path(temp)/'run'
        cmd=[sys.executable,'-B','src/simulate.py','--out',str(output),'--seed','135501',
             '--side','66','--protocol','random','--near','0.0140','--fluid-sweeps','400',
             '--cool-sweeps','200','--equil','400','--production','400','--frames','4','--blocks','4']
        run=subprocess.run(cmd,check=True,text=True,capture_output=True)
        verified=[]
        for stage in stages:
            with np.load(f'data/probe-rp/{stage}.npz') as stored, np.load(output/(stage+'.npz')) as replay:
                assert np.array_equal(stored['initial'],replay['initial'])
                assert np.array_equal(stored['positions'],replay['positions'])
                verified.append(stage)
        assert np.array_equal(np.load('data/probe-rp/quenched.npy'),np.load(output/'quenched.npy'))
    result={'stages':verified,'pin_positions_identical':True,'all_positions_identical':True,
            'simulation_stdout':run.stdout.splitlines()}
    Path('results/replay-check.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    print('Replay of 8 stages and pin map passed')


if __name__=='__main__':
    main()
