"""Numerical-abscissa audit for the full finite Galerkin stability matrix."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.sparse.linalg import eigsh

from stability import matrix


def run_case(n, Lambda, moving, nev):
    mat, ks, base = matrix(n, Lambda, moving=moving)
    herm = (mat + mat.getH()) * 0.5
    vals, vecs = eigsh(herm, k=nev, which='LA', return_eigenvectors=True,
                       tol=1.e-9, maxiter=max(1000, 10*len(ks)))
    order = np.argsort(vals)[::-1]
    vals = [float(vals[i]) for i in order]
    residual = float(np.linalg.norm(herm @ vecs[:, order[0]] - vals[0] * vecs[:, order[0]]))
    return dict(n=n, Lambda=Lambda, moving=moving, dimension=len(ks), nnz=mat.nnz,
                numerical_abscissa=vals[0], leading=vals, leading_residual=residual)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=16)
    p.add_argument('--Lambda', type=int, default=112)
    p.add_argument('--nev', type=int, default=4)
    p.add_argument('--output', type=Path, default=Path('results/stability_abscissa_n16.json'))
    a = p.parse_args()
    out = {'cases': [run_case(a.n, a.Lambda, moving, a.nev) for moving in (False, True)]}
    a.output.write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
