"""Continue an above-transition stage and save a time series for aging checks."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np
from simulate import SCALE, advance


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path)
    p.add_argument('--seed',type=int,required=True)
    p.add_argument('--sweeps',type=int,default=40000)
    p.add_argument('--frames',type=int,default=20)
    a=p.parse_args()
    if a.sweeps%a.frames:
        raise ValueError('sweeps must be a multiple of frames')
    if (a.run/'age-record.json').exists() or (a.run/'age.npz').exists():
        raise FileExistsError('age stage already exists')
    high=json.loads((a.run/'high-record.json').read_text())
    previous=np.load(a.run/'high.npz')
    xy=previous['positions'][-1].copy()
    initial=xy.copy()
    box=previous['box']
    pins=int(previous['pins'])
    gamma=high['gamma_inverse']
    width=min(0.32,0.12*np.sqrt(gamma/0.0145))
    start=time.monotonic()
    saved,stats=advance(xy,pins,box,SCALE*gamma,width,a.seed,a.frames,a.sweeps//a.frames)
    path=a.run/'age.npz'
    np.savez_compressed(path,positions=saved,initial=initial,box=box,pins=pins)
    stats.update(name='age',seed=a.seed,sweeps=a.sweeps,frames=a.frames,width=width,
                 gamma_inverse=gamma,sha256=sha256(path.read_bytes()).hexdigest(),
                 source_high_sha256=sha256((a.run/'high.npz').read_bytes()).hexdigest(),
                 elapsed_seconds=time.monotonic()-start)
    (a.run/'age-record.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(datetime.now(timezone.utc).isoformat(timespec='seconds'),json.dumps(stats),flush=True)


if __name__=='__main__':
    main()
