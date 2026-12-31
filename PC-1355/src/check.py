"""Independent periodic topology and energy audits for saved configurations."""
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.spatial import Delaunay, cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from analyze import SPACING, array_components, bonds, classify_arrays, dislocations, measure, periodic
from bicrystal import bicrystal
from simulate import CUTOFF, crystal, energy


def full_tile_bonds(xy,box):
    """Independent full nine-tile Delaunay implementation."""
    n=len(xy)
    shifts=np.array(list(itertools.product((-1,0,1),repeat=2)))
    points=np.concatenate([xy % box + shift*box for shift in shifts])
    base=np.flatnonzero(np.all(shifts==0,axis=1))[0]
    simplices=Delaunay(points).simplices
    edges=np.concatenate((simplices[:,[0,1]],simplices[:,[1,2]],simplices[:,[2,0]]))
    edges=np.vstack((edges,edges[:,::-1]))
    mask=(edges[:,0]//n==base)
    pairs=np.unique(np.column_stack((edges[mask,0]%n,edges[mask,1]%n)),axis=0)
    return pairs


def direct_energy(xy,box):
    value=0.0
    for i in range(len(xy)):
        d=periodic(xy[i+1:]-xy[i],box)
        r2=np.einsum('ij,ij->i',d,d)
        within=r2<CUTOFF*CUTOFF
        value+=np.sum(np.exp(-r2[within])-np.exp(-CUTOFF*CUTOFF))
    return value


def main():
    result={}
    rng=np.random.default_rng(135599)
    xy,box=crystal(16)
    xy=(xy+rng.normal(0,1e-5,xy.shape))%box
    u,v,deg=bonds(xy,box)
    assert np.all(deg==6)
    assert len(full_tile_bonds(xy,box))==6*len(xy)
    assert np.allclose(energy(xy,box),direct_energy(xy,box),rtol=0,atol=1e-10)
    clean=measure(xy,box)
    assert clean['defects']==clean['gb_pairs']==0 and clean['psi6']>0.999999
    result['perturbed_crystal']={key:(None if isinstance(value,float) and not np.isfinite(value) else value)
                                 for key,value in clean.items()}

    # Geometry tests specify dislocation normals in units of a. A string of
    # same-signed dislocations must be separated from an alternating dipole
    # chain. Consistent synthetic orientation jumps select the string only.
    box_test=np.array([30.0,30.0])*SPACING
    centers=np.array([[10,10],[10,11.8],[10,13.6]],float)*SPACING
    direction=np.tile([1.,0.],(3,1))
    groups=array_components(centers,direction,box_test)
    assert max(map(len,groups))==3
    candidates,gb,_=classify_arrays(centers,direction,np.deg2rad([4.,5.,4.]),box_test)
    assert len(candidates)==len(gb)==3
    _,no_jump,_=classify_arrays(centers,direction,np.deg2rad([1.,1.,1.]),box_test)
    assert len(no_jump)==0
    alternating=direction.copy()
    alternating[1]*=-1
    assert len(classify_arrays(centers,alternating,np.deg2rad([4.,5.,4.]),box_test)[0])==0
    translated=(centers+np.array([0,box_test[1]-11*SPACING]))%box_test
    assert max(map(len,array_components(translated,direction,box_test)))==3
    result['synthetic_arrays']='same-sign string detected, zero-jump and alternating chains rejected, periodic translation invariant'

    xy,box,angle,removed=bicrystal(0.6)
    bicrystal_observation=measure(xy,box)
    assert bicrystal_observation['defects']==16
    assert bicrystal_observation['dislocation_pairs']==8
    assert bicrystal_observation['largest_defect_cluster']==2
    assert bicrystal_observation['cluster_ge6_defects']==0
    assert bicrystal_observation['gb_pairs']==8
    uu,vv,_=bonds(xy,box)
    actual=np.column_stack((uu,vv))
    actual=actual[np.lexsort((actual[:,1],actual[:,0]))]
    assert np.array_equal(full_tile_bonds(xy,box),actual)
    result['bicrystal']={'designed_misorientation_degrees':float(np.rad2deg(angle)),
                         'removed_overlap_sites':removed,**bicrystal_observation}

    checked=[]
    runs=[Path('data/probe-cp'),Path('data/probe-rp')]
    for run in runs:
        for stage in ['low','near']:
            data=np.load(run/f'{stage}.npz')
            xy=data['positions'][-1]
            box=data['box']
            u,v,degree=bonds(xy,box)
            reference=full_tile_bonds(xy,box)
            observed=np.column_stack((u,v))
            observed=observed[np.lexsort((observed[:,1],observed[:,0]))]
            assert np.array_equal(reference,observed)
            shift=np.array([0.314,0.827])*box
            u2,v2,degree2=bonds((xy+shift)%box,box)
            actual=np.column_stack((u2,v2))
            actual=actual[np.lexsort((actual[:,1],actual[:,0]))]
            assert np.array_equal(reference,actual)
            assert degree.sum()==6*len(xy)
            pairs=dislocations(xy,box,u,v,degree)
            assert len(np.unique(pairs[:,0]))==len(pairs)==len(np.unique(pairs[:,1]))
            if len(pairs):
                assert np.all(degree[pairs[:,0]]==5) and np.all(degree[pairs[:,1]]==7)
                separation=np.linalg.norm(periodic(xy[pairs[:,0]]-xy[pairs[:,1]],box),axis=1)
                assert np.all(separation<=1.5*SPACING)
                reference_set=set(map(tuple,reference))
                assert all((int(i),int(j)) in reference_set for i,j in pairs)
            five=np.flatnonzero(degree==5)
            seven=np.flatnonzero(degree==7)
            if len(five) and len(seven):
                fi=np.full(len(xy),-1,dtype=int)
                si=np.full(len(xy),-1,dtype=int)
                fi[five]=np.arange(len(five))
                si[seven]=np.arange(len(seven))
                keep=(degree[u]==5)&(degree[v]==7)
                r=np.linalg.norm(periodic(xy[u[keep]]-xy[v[keep]],box),axis=1)
                aa=fi[u[keep]][r<=1.5*SPACING]
                bb=si[v[keep]][r<=1.5*SPACING]
                graph=coo_matrix((np.ones(len(aa)),(aa,bb)),shape=(len(five),len(seven))).tocsr()
                cardinality=np.count_nonzero(maximum_bipartite_matching(graph,perm_type='column')!=-1)
                assert cardinality==len(pairs)
            checked.append(dict(run=run.name,stage=stage,n=len(xy),bonds=len(u),
                                defects=int((degree!=6).sum()),translation_invariant=True))
    result['independent_full_tiling']=checked

    data=np.load('data/probe-rp/low.npz')
    subset=data['positions'][-1][:256]
    subset_box=data['box']
    fast=energy(subset,subset_box)
    slow=direct_energy(subset,subset_box)
    assert abs(fast-slow)<1e-10
    result['independent_energy']={'n':len(subset),'difference':float(fast-slow)}
    out=Path('results/independent_check.json')
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    print('All independent checks passed')


if __name__=='__main__':
    main()
