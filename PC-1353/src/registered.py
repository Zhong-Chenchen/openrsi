"""Cross-register the two colder experimental plots using only marked pin locations."""
import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree, Delaunay, distance_matrix

from assess import write_csv
from mc import DIAM, ROOT
from snapshots import supplement, thesis
from topology import defect_labels


def register(directory):
    x, z, pins, _ = supplement(directory)
    y, w, anchors, marked = thesis(directory)
    nx = (pins-x.min(0))/np.ptp(x,axis=0)
    ny = (anchors-y.min(0))/np.ptp(y,axis=0)
    costs = distance_matrix(ny,nx)
    rows,cols = linear_sum_assignment(costs)
    assert np.array_equal(cols,costs.argmin(axis=1))
    assert np.max(costs[rows,cols])<np.min(np.sort(costs,axis=1)[:,1])
    # Convert display units to ell via thesis A.3 stated field size and axis limits.
    # A small unknown drawing distortion remains possible, so retain a scale control.
    def scale(v):
        return (v-[5.2777,17.3753])*[1100/479.651,805/353.112]/13.46
    def design(v):
        return np.column_stack([v,np.ones(len(v))])
    predictor = design(pins[cols])
    target = scale(anchors)
    model = np.linalg.lstsq(predictor,target,rcond=None)[0]
    cv = []
    for i in rows:
        keep = rows!=i
        fit = np.linalg.lstsq(predictor[keep],target[keep],rcond=None)[0]
        cv.append(np.linalg.norm(predictor[i]@fit-target[i]))
    print('normalised pin match max and minimum runner-up distance',
          costs[rows,cols].max(), np.sort(costs,axis=1)[:,1].min())
    print('leave-one-out RMS and maximum in ell',np.mean(np.square(cv))**.5,max(cv))
    print('affine using all crosses, PDF drawing units to ell',model)
    print('S10 raw aspect rescaling',np.linalg.norm(model[0])/np.linalg.norm(model[1]))
    return {'S10':(design(x)@model,z,design(pins)@model,np.empty((0,2))),
            'A3':(scale(y),w,scale(anchors),scale(marked))}


def classify(data):
    x,degree,anchors,marks=data
    tree = cKDTree(x)
    ds, ids = tree.query(anchors)
    marked = tree.query(marks)[1]
    assert ds.max()<.2 and len(set(ids))==len(ids)
    mobile = np.ones(len(x),bool)
    mobile[ids]=False
    tri = Delaunay(x)
    ptr,v = tri.vertex_neighbor_vertices
    measured = np.diff(ptr)
    u = np.repeat(np.arange(len(x)),measured)
    boundary = np.minimum(x-x.min(0),x.max(0)-x).min(1)
    d = cKDTree(x[ids]).query(x)[0]
    by_marks, groups = defect_labels(u,v,degree)
    by_geometry,_ = defect_labels(u,v,measured)
    return dict(x=x,degree=degree,measured=measured,d=d,edge=boundary,mobile=mobile,
                by_marks=by_marks,by_geometry=by_geometry,black=marked,groups=groups,ids=ids)


def screen(name, data):
    graph = classify(data)
    x, degree, measured = graph['x'], graph['degree'], graph['measured']
    mobile, edge, d = graph['mobile'],graph['edge'],graph['d']
    bad = (measured!=degree) & ((degree!=-1)|(abs(measured-6)<=1))
    black = np.isin(np.arange(len(x)),graph['black'])
    print(name,'N and crosses',len(x),len(graph['ids']), 'non6',(degree!=6).sum())
    print('interior errors (2 ell)',(bad&(edge>2)).sum(),(edge>2).sum(),
          'marked defects recovered',np.sum(~bad&(edge>2)&(degree!=6)),np.sum((edge>2)&(degree!=6)))
    for label in ['by_marks','by_geometry']:
        isolated = graph[label]==2
        print(label,'interior isolated particles',np.sum(isolated&(edge>2)),
              'overlap with black rings',np.sum(black&isolated),'of',black.sum())
    if len(graph['black']):
        print('A3 distances of highlighted sites in diameters',np.round(np.sort(d[black]/DIAM),2))
    rows=[]
    for edge_margin in (2., 24*DIAM):
        for radius_scale in (.97,1.,1.03):
            near, far = DIAM*radius_scale*np.array([8,24])
            valid = mobile & (edge>edge_margin)
            for region,mask in [('near',d<near),('far',d>far),('middle',(d>=near)&(d<=far))]:
                take = valid&mask
                rows.append(dict(plot=name,edge_over_ell=edge_margin,scale=radius_scale,
                                 region=region,particles=take.sum(),non6=(degree[take]!=6).sum(),
                                 degree_mismatch=bad[take].sum(),marked_isolated=black[take].sum(),
                                 isolated_from_colour=(graph['by_marks'][take]==2).sum(),
                                 bound_from_colour=(graph['by_marks'][take]==4).sum(),
                                 isolated_from_xy=(graph['by_geometry'][take]==2).sum(),
                                 bound_from_xy=(graph['by_geometry'][take]==4).sum()))
    return rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources',type=Path,default=ROOT/'.private/sources')
    p.add_argument('--out',type=Path,default=ROOT/'results/snapshots.csv')
    args=p.parse_args()
    output=[]
    for key,item in register(args.sources).items():
        output.extend(screen(key,item))
    write_csv(args.out,output)
