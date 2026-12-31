"""Periodic Delaunay bonds, coordination and PRE-style defect components."""
from itertools import product

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay

from mc import periodic


def torus_bonds(xy, box, pad=2.8):
    """Return directed bond arrays. Validate empty circumdisks against omitted images."""
    xy = xy % box
    n = len(xy)
    images = [xy]
    owners = [np.arange(n)]
    for sx,sy in product((-1,0,1),repeat=2):
        if sx==0 and sy==0:
            continue
        shifted = xy + [sx*box,sy*box]
        take = np.flatnonzero((shifted.min(axis=1)>-pad)&(shifted.max(axis=1)<box+pad))
        images.append(shifted[take])
        owners.append(take)
    owner = np.concatenate(owners)
    points = np.concatenate(images)
    mesh = Delaunay(points)
    # A triangle incident to a base point cannot meet an omitted image if its
    # diameter is less than pad. Qhull equations are scaled lifted planes.
    touches = mesh.simplices.min(axis=1)<n
    planes = mesh.equations[touches]
    centers = -planes[:,:2] / (2*mesh.paraboloid_scale*planes[:,2,None])
    radii = centers-points[mesh.simplices[touches,0]]
    max_diameter = 2*np.sqrt(np.einsum('ij,ij->i',radii,radii).max())
    if max_diameter>=pad or mesh.convex_hull.min()<n:
        if pad>=box:
            raise ValueError('Oversized circumdisk in fully tiled torus')
        return torus_bonds(xy,box,min(box,pad*2))
    ptr, index = mesh.vertex_neighbor_vertices
    degree = np.diff(ptr[:n+1])
    u = np.repeat(np.arange(n),degree)
    v = owner[index[:ptr[n]]]
    if len(u)!=6*n or np.any(u==v):
        raise ValueError('Invalid triangulated torus')
    return u,v,degree


def psi6(xy, box, u, v, degree):
    delta = periodic(xy[v]-xy[u],box)
    bond = (delta[:,0]+1j*delta[:,1])**6
    bond /= np.abs(bond)
    return (np.bincount(u,bond.real)+1j*np.bincount(u,bond.imag))/degree


def defect_labels(u, v, degree):
    """Each non-sixfold component classified once, including complex or ambiguous ones.

    Codes are 0 (ordered site), 1 (single 5 or 7), 2 (isolated 5-7),
    4 (connected, two 5-7 pairs admitting disjoint matching), 3 (other).
    """
    defect = degree!=6
    ids = np.flatnonzero(defect)
    category = np.zeros(len(degree),np.uint8)
    if not len(ids):
        return category,[]
    select = defect[u]&defect[v]
    idx = np.cumsum(defect)-1
    graph = csr_matrix((np.ones(select.sum(),np.uint8),(idx[u[select]],idx[v[select]])),
                       shape=(len(ids),len(ids)))
    total,cc = connected_components(graph,directed=False)
    size = np.bincount(cc,minlength=total)
    fives = np.bincount(cc,(degree[ids]==5),minlength=total)
    sevens = np.bincount(cc,(degree[ids]==7),minlength=total)
    kind = np.full(total,3,dtype=np.uint8)
    kind[(size==1)&(fives+sevens==1)] = 1
    kind[(size==2)&(fives==1)&(sevens==1)] = 2
    # With two sites of each sign a perfect matching exists exactly when
    # every site has at least one opposite neighbour in the component.
    opposite = select & (degree[u]+degree[v]==12)
    count = np.bincount(u[opposite],minlength=len(degree))
    unmatched = np.bincount(cc,(count[ids]==0),minlength=total)
    kind[(size==4)&(fives==2)&(sevens==2)&(unmatched==0)] = 4
    category[ids] = kind[cc]
    ordered = ids[np.argsort(cc,kind='stable')]
    return category,np.split(ordered,np.cumsum(size)[:-1])
