"""Conservative, set-valued uncertainty propagation for A.3 marker positions."""
import argparse
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from assess import write_csv
from raster_check import pixel_centres
from registered import classify, register
from read_msd import ROOT


def bounds(x, mobile, tagged, error_um, guard):
    radius = cKDTree(x[~mobile]).query(x)[0]
    edge = np.minimum(x-x.min(axis=0),x.max(axis=0)-x).min(axis=1)
    certain = mobile & (edge>guard+2*error_um)
    possible = mobile & (edge>guard-2*error_um)
    corner = np.array([550,402.5])
    in_ll = np.all(x<corner-error_um,axis=1)
    may_ll = np.all(x<corner+error_um,axis=1)
    strata = {'all':(mobile,mobile),'LL':(in_ll,may_ll),'rest':(~may_ll,~in_ll)}
    regions = {'near':(radius<36-2*error_um,radius<36+2*error_um),
               'far':(radius>108+2*error_um,radius>108-2*error_um)}
    results=[]
    for stratum,(s0,s1) in strata.items():
        row=dict(guard_um=guard,error_um=error_um,stratum=stratum)
        for region,(r0,r1) in regions.items():
            must = certain&s0&r0
            may = possible&s1&r1
            assert np.all(~must|may) and must.any()
            c0 = np.count_nonzero(must & tagged)
            c1 = np.count_nonzero(may & tagged)
            n0 = np.count_nonzero(must & ~tagged)
            n1 = np.count_nonzero(may & ~tagged)
            row.update({region+'_min_hits':c0,region+'_max_hits':c1,
                        region+'_min_others':n0,region+'_max_others':n1,
                        region+'_lower':c0/(c0+n1),region+'_upper':c1/(c1+n0)})
        row['diff_lower']=row['near_lower']-row['far_upper']
        row['diff_upper']=row['near_upper']-row['far_lower']
        results.append(row)
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path,default=ROOT/'.private/sources')
    parser.add_argument('--out',type=Path,default=ROOT/'results/location_bounds.csv')
    args=parser.parse_args()
    exp=classify(register(args.sources)['A3'])
    x=exp['x']*13.46
    mobile=exp['mobile']
    tagged=np.zeros(len(x),bool)
    tagged[exp['black']]=True
    second,pins,black=pixel_centres(args.sources)
    error,ids=cKDTree(second).query(x)
    assert len(set(ids))==len(x)==len(second)
    np.testing.assert_array_equal(~mobile,pins[ids])
    np.testing.assert_array_equal(tagged&mobile,black[ids])
    print('Euclidean discrepancies (median, max) in um',np.median(error),error.max())
    table=[]
    for guard in (26.92,108.):
        for e in (0.,.25,.5,1.,2.):
            rows=bounds(x,mobile,tagged,e,guard)
            print('guard',guard,'error',e,'ranges',[(r['stratum'],round(r['diff_lower'],6),
                                                       round(r['diff_upper'],6)) for r in rows])
            table.extend(rows)
    write_csv(args.out,table)
