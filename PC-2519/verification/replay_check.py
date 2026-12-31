"""Replay one saved turbulent restart in a fresh process and compare every array."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np


def main():
    with tempfile.TemporaryDirectory(prefix='pc2519-replay-') as folder:
        output=Path(folder)/'replay.npz'
        command=[sys.executable,'-B','src/ttsh.py','--n','256','--alpha','-6','--dt','.004',
                 '--burn','0','--duration','.1','--stride','5',
                 '--restart','results/strong256-fixed.npz','--output',str(output)]
        env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
        result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True)
        if result.returncode:
            raise RuntimeError('Replay failed: '+result.stdout.replace(str(Path.home()),'<home>'))
        a=np.load('results/dt-0.004.npz');b=np.load(output)
        keys=[k for k in a.files if k!='args']
        maximum=max(float(np.max(np.abs(a[k]-b[k]))) for k in keys)
        print(json.dumps({'replayed_arrays':keys,'maximum_absolute_error':maximum,
                          'replay_window':[16.0,16.1]},indent=2))
        assert maximum<1e-12
        print('PASS fresh-process deterministic restart replay')

if __name__=='__main__': main()
