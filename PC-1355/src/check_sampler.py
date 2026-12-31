"""Replay identical proposals in linked-cell and independent all-pairs samplers."""
import ctypes
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from simulate import SCALE, advance, crystal


def main():
    source=Path('src/mc_direct.cpp').resolve()
    with tempfile.TemporaryDirectory() as temp:
        library=Path(temp)/'direct.so'
        subprocess.run(['g++','-O3','-std=c++17','-fPIC','-shared',str(source),'-o',str(library)],check=True)
        direct=ctypes.CDLL(str(library)).advance_direct
        array=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        direct.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_double,ctypes.c_double,
                         ctypes.c_double,ctypes.c_double,ctypes.c_double,
                         ctypes.c_uint64,ctypes.c_int,ctypes.c_int,array,array,array]
        direct.restype=ctypes.c_int
        rng=np.random.default_rng(135598)
        initial,box=crystal(16)
        initial=(initial+rng.normal(0,0.15,initial.shape))%box
        tests=[]
        for index,(gamma,width) in enumerate([(0.0056,0.075),(0.014,0.12),(0.2,0.32)]):
            fast=initial.copy()
            slow=initial.copy()
            seed=135590+index
            frames=4
            stride=10
            sampled,stats=advance(fast,9,box,SCALE*gamma,width,seed,frames,stride)
            saved=np.empty_like(sampled)
            count=np.zeros(4,dtype=np.float64)
            code=direct(len(slow),9,*box,SCALE*gamma,width,4.0,seed,frames,stride,slow,saved,count)
            assert code==0 and np.array_equal(fast,slow) and np.array_equal(sampled,saved)
            assert int(count[0])==stats['attempts'] and int(count[1])==stats['accepted']
            assert abs(count[2]-stats['energy_change'])<1e-9
            tests.append(dict(gamma_inverse=gamma,seed=seed,proposals=int(count[0]),
                              accepted=int(count[1]),identical_positions=True,
                              energy_increment_difference=float(count[2]-stats['energy_change'])))
    Path('results/sampler-audit.json').write_text(json.dumps(tests,indent=2)+'\n')
    print(json.dumps(tests,indent=2))
    print('Independent all-pairs trajectory comparisons passed')


if __name__=='__main__':
    main()
