"""Heat an existing low-to-near history and record an above-transition stage."""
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
    p.add_argument('--gamma-inverse',type=float,required=True)
    p.add_argument('--seed',type=int,required=True)
    p.add_argument('--equil',type=int,default=4000)
    p.add_argument('--production',type=int,default=4000)
    p.add_argument('--blocks',type=int,default=4)
    p.add_argument('--frames',type=int,default=8)
    a=p.parse_args()
    if a.equil%a.blocks or a.production%a.frames:
        raise ValueError('stages must have whole-frame strides')
    if (a.run/'high-record.json').exists() or (a.run/'high.npz').exists():
        raise FileExistsError('high stage already exists')
    spec=json.loads((a.run/'spec.json').read_text())
    if not (a.run/'complete.json').exists():
        raise ValueError('source run is incomplete')
    previous=np.load(a.run/'near.npz')
    xy=previous['positions'][-1].copy()
    box=previous['box']
    pins=int(previous['pins'])
    rng=np.random.default_rng(a.seed)
    records=[]
    for name,sweeps,frames in [('high_warmup',a.equil,a.blocks),('high',a.production,a.frames)]:
        initial=xy.copy()
        width=min(0.32,0.12*np.sqrt(a.gamma_inverse/0.0145))
        seed=int(rng.integers(1,2**63))
        start=time.monotonic()
        saved,stats=advance(xy,pins,box,SCALE*a.gamma_inverse,width,seed,frames,sweeps//frames)
        path=a.run/(name+'.npz')
        np.savez_compressed(path,positions=saved,initial=initial,box=box,pins=pins)
        stats.update(name=name,seed=seed,sweeps=sweeps,frames=frames,width=width,
                     gamma_inverse=a.gamma_inverse,sha256=sha256(path.read_bytes()).hexdigest(),
                     elapsed_seconds=time.monotonic()-start)
        records.append(stats)
        print(datetime.now(timezone.utc).isoformat(timespec='seconds'),json.dumps(stats),flush=True)
    record=dict(source_near_sha256=sha256((a.run/'near.npz').read_bytes()).hexdigest(),
                gamma_inverse=a.gamma_inverse,seed=a.seed,stages=records)
    (a.run/'high-record.json').write_text(json.dumps(record,indent=2)+'\n')


if __name__=='__main__':
    main()
