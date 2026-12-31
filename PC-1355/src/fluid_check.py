"""Measure orientational order in saved pre-pinning high-temperature fluids."""
import argparse
import csv
from pathlib import Path

import numpy as np
from analyze import bonds, orientational_order


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('runs',type=Path,nargs='+')
    p.add_argument('--out',type=Path,default=Path('results/fluid-check.csv'))
    a=p.parse_args()
    rows=[]
    for run in a.runs:
        path=run/'fluid.npz'
        if not path.exists():
            continue
        with np.load(path) as data:
            xy=data['positions'][-1]
            box=data['box']
            u,v,degree=bonds(xy,box)
            psi=orientational_order(xy,box,u,v,degree)
            rows.append(dict(run=run.name,n=len(xy),psi6=abs(np.mean(psi)),
                             defect_density=np.mean(degree!=6)))
    with a.out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(a.out.read_text())


if __name__=='__main__':
    main()
