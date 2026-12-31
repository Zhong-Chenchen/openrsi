"""Recover particle centres and mark classes from two published vector graphics.

The coordinate arrays are regenerated privately, only aggregates are reported.
"""
import argparse
from collections import Counter
from pathlib import Path
import subprocess

import numpy as np
from scipy.spatial import cKDTree, Delaunay

from read_msd import ROOT, verified_file


def stream(directory, name, number):
    pdf = verified_file(directory, name)
    return subprocess.check_output(['qpdf',f'--show-object={number}',
                                    '--filtered-stream-data',str(pdf)]).decode('latin1')


def centre(xy):
    points = np.asarray(xy,float)
    return (points.max(axis=0)+points.min(axis=0))*0.5


def supplement(directory):
    # The 2013 panel draws each disk with one filled path. Some paths have an
    # additional outline. Five-segment diagonal crosses are drawn last.
    colours = {'0.437744 0.358643 0.363281 0.0133667 k':6,
               '0 0.982422 1 0 k':5,'0.679688 0 1 0 k':7,
               '0.796875 0.509766 0 0 k':-1}
    sites,labels,pins = [],[],[]
    shape = []
    for line in stream(directory,'supp.pdf',92).splitlines():
        if line.startswith('BT'):
            break
        if line in colours:
            label = colours[line]
        elif line.endswith((' m',' l',' c')):
            xy = [float(t) for t in line.split()[-3:-1]]
            if line.endswith(' m'):
                shape = []
            shape.append(xy)
        elif line=='f':
            sites.append(centre(shape))
            labels.append(label)
        elif line=='S' and len(shape)==5:
            pins.append(shape[2])
    return np.asarray(sites),np.asarray(labels),np.asarray(pins),np.empty((0,2))


def thesis(directory):
    # Each block has only a translation. Every marker begins at a move-to.
    data = stream(directory,'thesis.pdf',2058)
    data = data[data.index('0.196 0.196 0.196 RG'):]
    data = data[:data.index('0.196 0.196 0.196 RG',1)]  # exclude legend
    colours = {'0.196 0.196 0.196 RG':6,'0 0.576 0.145 rg':5,
               '1 0.58 0 rg':7,'0 0 0 rg':-2, '0 0 0 RG':-3}
    sites,labels,pins,circled = [],[],[],[]
    path = []
    for line in data.splitlines():
        line = line.strip()
        if line in colours:
            label = colours[line]
        elif line.startswith('q 1 0 0 1 ') and line.endswith(' cm'):
            shift = np.array(line.split()[-3:-1],float)
        elif line.endswith((' m',' l')):
            path.append(np.array(line.split()[:2],float)+shift)
        else:
            continue
        expected = {-3:5, 6:33}.get(label,32)
        if line.endswith((' m',' l')) and len(path)==expected:
            if label==-3:
                pins.append(path[2])
            elif label==-2:
                circled.append(centre(path))
            else:
                sites.append(centre(path))
                labels.append(label)
            path = []
    if path:
        raise ValueError('Partial marker at the end of A.3')
    return np.asarray(sites),np.asarray(labels),np.asarray(pins),np.asarray(circled)


def recover(name, directory):
    positions,labels,pins,highlight = {'S10':supplement,'A3':thesis}[name](directory)
    tree = cKDTree(positions)
    neighbors = tree.query(positions,k=2)[0][:,1]
    unit = np.median(neighbors)
    cross_distance,pin_ids = tree.query(pins)
    print(name,'sites',len(positions),'colours',Counter(labels.tolist()),'pins',len(pins),
          'marked',len(highlight),'dimensions',np.ptp(positions,axis=0))
    print('NN quantiles',np.quantile(neighbors,[0,.01,.5,.99,1]),'cross distances',
          np.round(cross_distance/unit,4))
    marked_distance,marked = tree.query(highlight)
    print('highlight distances',np.round(marked_distance/unit,4))
    delaunay = Delaunay(positions)
    degree = np.diff(delaunay.vertex_neighbor_vertices[0])
    interior = np.minimum(positions-positions.min(0),positions.max(0)-positions).min(1)>2*unit
    correct = (degree==labels) | ((labels==-1)&(abs(degree-6)>1))
    print('interior error',(~correct&interior).sum(),interior.sum(),
          'mismatches',Counter(zip(labels[interior&~correct].tolist(),degree[interior&~correct].tolist())))
    print('edge mismatches',(~correct&~interior).sum(), 'unique pins',len(set(pin_ids.tolist())))
    return positions,labels,pin_ids,marked


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources',type=Path,default=ROOT/'.private/sources')
    args = p.parse_args()
    for name in ['S10','A3']:
        recover(name,args.sources)
