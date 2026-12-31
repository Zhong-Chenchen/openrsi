"""Run a reduced finite-box baseline. Checkpoint every temperature and stage."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np
from mc import ROOT, CUTOFF, DIAM, WIDTH, advance, crystal, hard_disks, implant, potential


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def save_array(path, data):
    pending = path.with_suffix('.part')
    with pending.open('wb') as out:
        np.save(out,data,allow_pickle=False)
    pending.replace(path)


def write_json(path, obj):
    pending = path.with_suffix('.part')
    pending.write_text(json.dumps(obj,indent=2)+'\n')
    pending.replace(path)


def run(args):
    n = args.nx*args.ny
    if n%200 or args.sweeps%args.stride or args.equil%args.blocks:
        raise ValueError('Need an integer number of pins, frames and equal equilibration blocks')
    pins = n//200
    spec = dict(vars(args))
    spec.pop('out')
    spec.update(pins=pins,cutoff=CUTOFF,width=WIDTH,diameter=DIAM,
                model_sha256={name:sha256((ROOT/'src'/name).read_bytes()).hexdigest()
                              for name in ['mc.cpp','mc.py','simulate.py']})
    workdir = args.out
    workdir.mkdir(parents=True,exist_ok=True)
    meta = workdir/'spec.json'
    if meta.exists() and json.loads(meta.read_text())!=spec:
        raise ValueError('The directory already holds a different run')
    write_json(meta,spec)
    rng = np.random.default_rng(args.seed)
    liquid = hard_disks(n,rng,args.minimum/np.sqrt(np.pi))
    if args.start=='liquid':
        state = liquid
    else:
        state,offsets = implant(crystal(args.nx,args.ny),liquid[:pins],
                                1. if args.start=='offsite' else 0.)
        save_array(workdir/'offsets.npy',offsets)
    save_array(workdir/'start.npy',state)
    for index, gamma in enumerate(args.gamma):
        folder = workdir/f'T{index}'
        folder.mkdir(exist_ok=True)
        complete = folder/'complete.json'
        if complete.exists():
            print(stamp(),'resuming after',index,gamma,flush=True)
            state = np.load(folder/'state.npy')
            continue
        print(stamp(),'start',args.start,args.seed,index,gamma,flush=True)
        t0 = time.monotonic()
        seed_base = 1000*args.seed + 2*index
        eq_record = folder/'equilibration.json'
        if eq_record.exists():
            eq = json.loads(eq_record.read_text())
            state = np.load(folder/'equilibrated.npy')
        else:
            samples,eq = advance(state,pins,gamma,seed_base,args.blocks,args.equil//args.blocks)
            eq['energies_per_particle'] = [potential(x,gamma)/n for x in samples]
            save_array(folder/'equilibration.npy',samples)
            save_array(folder/'equilibrated.npy',state)
            write_json(eq_record,eq)
        print(stamp(),'equilibrated',round(eq['acceptance'],4),
              np.round(eq['energies_per_particle'],4),flush=True)
        initial = state.copy()
        frames, production = advance(state,pins,gamma,seed_base+1,args.sweeps//args.stride,args.stride)
        np.testing.assert_array_equal(state[:pins],initial[:pins])
        mismatch = potential(state,gamma)-potential(initial,gamma)-production['delta_energy']
        if abs(mismatch)>1e-6:
            raise ArithmeticError(('energy change',mismatch))
        production['energy_residual'] = mismatch
        production['energy_per_particle'] = potential(state,gamma)/n
        save_array(folder/'positions.npy',frames)
        save_array(folder/'state.npy',state)
        production['end_utc'] = stamp()
        production['frame_data_sha256'] = sha256(memoryview(frames).cast('B')).hexdigest()
        write_json(complete,production)
        print(stamp(),'recorded',len(frames),'acc',round(production['acceptance'],4),
              'energy residual',mismatch,'wall seconds',round(time.monotonic()-t0,2),flush=True)
        del frames


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--seed',type=int,required=True)
    p.add_argument('--nx',type=int,default=35)
    p.add_argument('--ny',type=int,default=40)
    p.add_argument('--start',choices=['liquid','offsite','lattice'],required=True)
    p.add_argument('--gamma',type=float,nargs='+',required=True)
    p.add_argument('--minimum',type=float,default=1.,help='in units of a')
    p.add_argument('--equil',type=int,default=12000)
    p.add_argument('--blocks',type=int,default=12)
    p.add_argument('--sweeps',type=int,default=9216)
    p.add_argument('--stride',type=int,default=4)
    run(p.parse_args())
