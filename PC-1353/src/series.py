"""Serial independent-disorder series for two temperatures from the source figures."""
import argparse
from pathlib import Path
import subprocess
import sys

from mc import ROOT


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start',choices=('offsite','lattice'),required=True)
    parser.add_argument('--first',type=int,default=135320)
    parser.add_argument('--count',type=int,default=15)
    parser.add_argument('--runs',type=Path,default=ROOT/'.private/runs/series')
    parser.add_argument('--results',type=Path,default=ROOT/'results/series')
    args = parser.parse_args()
    for seed in range(args.first,args.first+args.count):
        name = f'{args.start}-{seed}'
        run = args.runs/name
        results = args.results/name
        subprocess.run([sys.executable,'-B',str(ROOT/'src/simulate.py'),
                        '--out',str(run),'--seed',str(seed),'--start',args.start,
                        '--gamma','85.47008547008546','70','--equil','12000',
                        '--sweeps','9216','--stride','4'], check=True)
        subprocess.run([sys.executable,'-B',str(ROOT/'src/assess.py'),str(run),
                        '--out',str(results)],check=True)
