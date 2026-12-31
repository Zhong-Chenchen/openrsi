"""Stratify experimental defect counts using the reported lower-left distortion."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label
from scipy.spatial import distance_matrix
from scipy.optimize import linear_sum_assignment

from registered import classify, register
from read_msd import ROOT, image_file
from assess import write_csv
from mc import DIAM


def stratify(data, tag, name, margin, scale=1., xcut=.5, ycut=.5, corner='LL'):
    # Rectangle of thesis A.3 in units ell. Use the same frame for S10.
    rel = data['x']*13.46/[1100,805]
    left = rel[:,0]<xcut
    lower = rel[:,1]<ycut
    region = (left if corner[1]=='L' else ~left) & (lower if corner[0]=='L' else ~lower)
    near = 8*DIAM*scale
    far = 24*DIAM*scale
    guard = far if margin=='far' else float(margin)
    take = data['mobile'] & (data['edge']>=guard)
    counts = np.zeros((2,2),int)
    hits = np.zeros((2,2),int)
    for i,subset in enumerate([data['d']<near,data['d']>far]):
        for j,location in enumerate([region,~region]):
            group = take&subset&location
            counts[i,j] = group.sum()
            hits[i,j] = (group&tag).sum()
    if counts.min()==0:
        return None
    p = hits/counts
    weights = counts/counts.sum(axis=1,keepdims=True)
    globally = hits.sum(axis=1)/counts.sum(axis=1)
    diff = globally[0]-globally[1]
    within = weights.mean(axis=0)@(p[0]-p[1])
    mix = (weights[0]-weights[1])@p.mean(axis=0)
    assert abs(within+mix-diff)<1e-12
    return dict(outcome=name,margin=margin,scale=scale,xcut=xcut,ycut=ycut,corner=corner,
                near_corner_n=counts[0,0],near_corner_hits=hits[0,0],
                far_corner_n=counts[1,0],far_corner_hits=hits[1,0],
                near_rest_n=counts[0,1],near_rest_hits=hits[0,1],
                far_rest_n=counts[1,1],far_rest_hits=hits[1,1],
                corner_delta=p[0,0]-p[1,0],rest_delta=p[0,1]-p[1,1],
                pooled=diff,within=within,mixing=mix)


def cross_centres(directory):
    # The partly clipped white cross at the extreme left is not used.
    img = image_file(directory,'prl.pdf',4,'f4')
    with Image.open(img) as im:
        crop = np.asarray(im.crop((331,154,1753,1576)))
    labels,_ = label(crop.min(axis=2)>244)
    markers=[]
    for y,x in find_objects(labels):
        if 52<=x.stop-x.start<=60 and 52<=y.stop-y.start<=60:
            markers.append([(x.start+x.stop)/2,len(crop)-(y.start+y.stop)/2])
    return np.array(markers)*450/len(crop)/13.46


def match_panels(directory,anchors):
    """Translation consensus, then a small similarity correction on matched crosses."""
    marks = cross_centres(directory)
    candidates=[]
    for observed in marks:
        for reference in anchors:
            delta = reference-observed
            distance = distance_matrix(marks+delta,anchors)
            # Allow new or missing pins instead of forcing every cross to match.
            augmented = np.column_stack([distance,np.full((len(marks),len(marks)),.9)])
            i,j = linear_sum_assignment(augmented)
            good = j<len(anchors)
            candidates.append((good.sum(),-distance[i[good],j[good]].mean(),i[good],j[good]))
    top = max(candidates,key=lambda key:key[:2])
    i,j = top[2:]
    a = marks[i]@[1,1j]
    b = anchors[j]@[1,1j]
    design = np.column_stack([a,np.ones(len(a))])
    fit = np.linalg.lstsq(design,b,rcond=None)[0]
    heldout=[]
    for index in range(len(a)):
        keep = np.arange(len(a))!=index
        partial = np.linalg.lstsq(design[keep],b[keep],rcond=None)[0]
        heldout.append(abs(design[index]@partial - b[index]))
    print('Fig 4a complete crosses, matched, maximum leave-one-out error in ell',
          len(marks),len(i),max(heldout))
    print('Fig 4a similarity',fit,'RMS',np.mean(abs(design@fit-b)**2)**.5)
    print('Fig 4a nominal field corners in registered coordinates',
          np.array([0,1,1j,1+1j])*450/13.46*fit[0]+fit[1])


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path,default=ROOT/'.private/sources')
    parser.add_argument('--out',type=Path,default=ROOT/'results')
    args=parser.parse_args()
    panels=register(args.sources)
    match_panels(args.sources,panels['A3'][2])
    rows=[]
    sensitivity=[]
    for plot,raw in panels.items():
        g=classify(raw)
        if plot=='A3':
            tagged=np.zeros(len(g['x']),bool)
            tagged[g['black']]=True
            np.testing.assert_array_equal(tagged,g['by_marks']==2)
        else:
            tagged=g['by_marks']==2
        for label,mask in [('isolated',tagged),('xy_isolated',g['by_geometry']==2),
                           ('non6',g['degree']!=6),('bound',g['by_marks']==4)]:
            name=plot+'_'+label
            for margin in ('0','1','2','3','4','far'):
                base=stratify(g,mask,name,margin)
                rows.append(base)
                if label=='isolated' and margin in ('2','far'):
                    print(name,margin,base)
                checks=[stratify(g,mask,name,margin,rad,h,v)
                        for rad,h,v in product([.97,1.,1.03],[.45,.50,.55],[.45,.50,.55])]
                valid=[r for r in checks if r is not None]
                sensitivity.append(dict(outcome=name,margin=margin,valid=len(valid),
                    pooled_positive=sum(r['pooled']>0 for r in valid),
                    within_negative=sum(r['within']<0 for r in valid),
                    strict_reversal=sum(r['pooled']>0 and max(r['corner_delta'],r['rest_delta'])<0 for r in valid),
                    min_within=min((r['within'] for r in valid),default=None),
                    max_within=max((r['within'] for r in valid),default=None)))
            for corner in ['LR','UL','UR']:
                rows.append(stratify(g,mask,name,'2',corner=corner))
    write_csv(args.out/'stratified.csv',[r for r in rows if r is not None])
    write_csv(args.out/'strata_sensitivity.csv',sensitivity)


if __name__=='__main__':
    main()
