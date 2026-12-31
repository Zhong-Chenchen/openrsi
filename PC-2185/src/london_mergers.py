"""Independent WU03EW census aggregation and enumeration of workplace mergers."""
from __future__ import annotations

import argparse
import csv
from itertools import combinations
import json
from pathlib import Path
import zipfile

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as csv_arrow
from shapely.affinity import affine_transform
from shapely.geometry import shape

from dual_fit import conditional_pair, count_projection
from london_opportunities import populations
from validate_tlc_inputs import digest_file
from verify_london_independent import read_inputs

LONDON = Path(".cache/london_14159")
D = Path("work/d_comparison")
MSOA = D/"cache/london_msoa"
CHECKSUMS = {
    "lookup.csv": "68a2d55d288c80189fc41f460f4167eb51cfe7c5aa5d8b7b974db6c4326f2537",
    "wu03ew_v2.zip": "9b0bea04a8c0f20ead0dd7b6b5f40d4eecae29cf807e435d8c62264ca1e7254a",
}


def rebuild(names):
    # Use numeric borough codes in the lookup after independently testing
    # the one-to-one borough name crosswalk. Match only London MSOA codes.
    for name,sha in CHECKSUMS.items():
        assert digest_file(MSOA/name)==sha
    rows=csv_arrow.read_csv(MSOA/"lookup.csv",read_options=csv_arrow.ReadOptions(use_threads=False))
    mapping={}
    boroughs={}
    for code,lad,name in zip(*(rows[z].to_pylist() for z in ("MSOA11CD","LAD11CD","LAD11NM"))):
        assert mapping.setdefault(code,lad)==lad
        assert boroughs.setdefault(lad,name)==name
    assert len(mapping)==983 and len(boroughs)==33 and set(boroughs.values())==set(names)
    sorted_codes=sorted(mapping)
    codes=pa.array(sorted_codes)
    index=np.array([names.index(boroughs[mapping[k]]) for k in sorted_codes])
    flat=np.zeros(33**2,dtype=np.int64)
    keys=np.zeros((983,983),dtype=bool)
    read=used=home=0
    with zipfile.ZipFile(MSOA/"wu03ew_v2.zip") as data:
        with data.open("wu03ew_v2.csv") as stream:
            table=csv_arrow.open_csv(stream,read_options=csv_arrow.ReadOptions(use_threads=False,
                                                                          block_size=2**20))
            assert table.schema.names[:2]==["Area of residence","Area of workplace"]
            assert table.schema.names[3]=="Work mainly at or from home"
            for batch in table:
                read+=len(batch)
                i,j=[pc.fill_null(pc.index_in(batch.column(k),value_set=codes),-1).to_numpy()
                     for k in (0,1)]
                within=(i>=0)&(j>=0)
                a,b=i[within],j[within]
                if not len(a):
                    continue
                used+=len(a)
                total=batch.column(2).to_numpy()[within]
                assert np.array_equal(total,sum(batch.column(k).to_numpy()[within]
                                                  for k in range(3,batch.num_columns)))
                assert (total>0).all()
                home+=int(batch.column(3).to_numpy()[within].sum())
                keys[a,b]=True
                np.add.at(flat,index[a]*33+index[b],total)
    assert read==2402201 and used==int(keys.sum())==352300
    assert int(flat.sum())==2926149
    saved=json.loads((MSOA/"wu03ew_borough_matrix.json").read_text())
    ix=[saved["names"].index(n) for n in names]
    matrix=flat.reshape((33,33))
    assert np.array_equal(matrix,np.array(saved["matrix"])[np.ix_(ix,ix)])
    return matrix,dict(rows=read,london_rows=used,geocoded_homeworkers=home,people=int(flat.sum()),
                       comparison_to_D_cells=matrix.size,lookup_msoas=len(mapping))


def xy_polygons(names):
    geo=json.loads((LONDON/"london.json").read_text())
    scale=6371*np.pi/180
    affine=[scale*np.cos(np.deg2rad(51.5)),0,0,scale,0,-51.5*scale]
    all_shapes={f["properties"]["name"]:affine_transform(shape(f["geometry"]),affine)
                for f in geo["features"]}
    polygons=[all_shapes[n] for n in names]
    assert all(p.is_valid for p in polygons)
    xy=np.array([(p.centroid.x,p.centroid.y) for p in polygons])
    return polygons,np.linalg.norm(xy[:,None]-xy[None,:],axis=-1)


def series(flow,pop,d):
    i,j=np.where(np.triu((d>=2)&(d<=50),1))
    x=np.log(d[i,j])
    enrolled=flow.sum(2)
    assert (enrolled<=pop).all()
    exposures=np.stack([pop[:,i]*pop[:,j],enrolled[:,i]*enrolled[:,j]])
    same=(flow@flow.transpose(0,2,1))[:,i,j]
    assert (same>0).all() and (same<=exposures).all()
    return i,j,x,exposures,same


def project(x,exposure,numerator):
    # Simultaneously invert four tilted mean log distances by bisection.
    target=(numerator@x)/numerator.sum(1)
    lo=np.full((2,2),-5.)
    hi=-lo
    for _ in range(56):
        mid=(lo+hi)/2
        weights=exposure*np.exp(-mid[:,:,None]*x)
        residual=(weights@x)/weights.sum(2)-target
        lo=np.where(residual>0,mid,lo)
        hi=np.where(residual<=0,mid,hi)
    assert np.max(abs(residual))<5e-13
    return mid


def pair_results(gamma):
    return dict(gamma=gamma.tolist(),delta=(gamma[:,1]-gamma[:,0]).tolist())


def merged_stats(rows,baseline,label):
    idx=next(k for k,r in enumerate(rows) if r["core"])
    delta=np.array([r["delta"] for r in rows])
    change=delta-baseline[:,None].ravel()
    return dict(set=label,count=len(rows),negative=(delta<0).sum(0).tolist(),
                positive=(delta>0).sum(0).tolist(),
                opposite_to_split=(delta*baseline<0).sum(0).tolist(),
                core_abs_shift_rank_desc=(1+(abs(change)>abs(change[idx])).sum(0)).tolist(),
                min=delta.min(0).tolist(),max=delta.max(0).tolist(),
                extremes=[[rows[k]["workplaces"] for k in indices] for indices in
                          (delta.argmin(0),delta.argmax(0))])


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--pilot",action="store_true")
    ap.add_argument("--out",type=Path,required=True)
    opt=ap.parse_args()
    with (LONDON/"2001.csv").open(encoding="latin1",newline="") as f:
        tab=list(csv.reader(f))
    names=tab[0][2:35]
    first=np.array([r[2:35] for r in tab[1:34]],dtype=np.int64)
    assert names==[r[1] for r in tab[1:34]]
    assert first.diagonal().tolist()==[int(r[tab[0].index("Within Borough (excludes home-workers)")])
                                     for r in tab[1:34]]
    last,audit=rebuild(names)
    print("input",audit,flush=True)
    raw=np.stack([first,last])
    names32,_,d32,expected=read_inputs(LONDON)
    assignment=np.array([[int(n in g.split(",")) for n in names] for g in names32])
    assert np.array_equal(assignment@raw@assignment.T,expected)
    pop=populations(names)
    pop32=pop@assignment.T
    assert np.array_equal(pop32,populations(names32))
    source=assignment@raw
    source[:,assignment.astype(bool)]=0
    assert np.array_equal(source.sum(2),expected.sum(2)-np.diagonal(expected,axis1=1,axis2=2))
    polygons,d33=xy_polygons(names)
    i,j,x,exposure,same=series(source,pop32,d32)
    assert len(i)==496
    split=project(x,exposure,same)
    report=dict(complete=False,pilot=opt.pilot,source_sha=CHECKSUMS,
                script=digest_file(Path(__file__)),audit=audit,names=names,
                gamma_order=["resident","cross_area_worker"],split=pair_results(split))
    reference=json.loads((D/"wu03ew_split_summary.json").read_text())
    def compare(gamma,key):
        ref=reference[key]["years"]
        target=np.array([[r[field] for r in ref] for field in ("gamma_resident","gamma_worker")])
        error=float(abs(gamma-target).max())
        assert error<1e-9
        return error
    report["split_error"]=compare(split,"split_33_workplace_fit")
    rows=[]
    for a,b in combinations(range(33),2):
        core={names[a],names[b]}=={"City of London","Westminster"}
        if opt.pilot and not core and len(rows)>=3:
            continue
        extra=source[:,i,a]*source[:,j,b]+source[:,i,b]*source[:,j,a]
        added=same+extra
        # Direct reconstruction of the merged workplace labels.
        direct=source.copy()
        direct[:,:,a]+=direct[:,:,b]
        direct[:,:,b]=0
        assert np.array_equal((direct @ direct.transpose(0,2,1))[:,i,j],added)
        assert (added<=exposure).all()
        estimate=project(x,exposure,added)
        edge=polygons[a].boundary.intersection(polygons[b].boundary).length
        rec=dict(workplaces=[names[a],names[b]],core=core,edge_km=float(edge),
                 added_pairs=extra.sum(1).tolist(),**pair_results(estimate))
        rows.append(rec)
        if core:
            report["core_error"]=compare(estimate,"combined_32_workplace_fit")
            report["core"]=rec
    report["mergers"]=rows
    if not opt.pilot:
        assert len(rows)==528
        baseline=split[:,1]-split[:,0]
        report["summary"]=[merged_stats(rows,baseline,"all"),
                           merged_stats([r for r in rows if r["edge_km"]>.001],baseline,"edge_gt_1m")]
        print("summary",report["summary"],flush=True)
    native=raw.copy()
    native[:,np.eye(33,dtype=bool)]=0
    u,v,x33,e33,n33=series(native,pop,d33)
    score=project(x33,e33,n33)
    band=(d33>=2)&(d33<=50)
    logd=np.log(np.where(band,d33,1))
    point=[count_projection(grid,logd,band)[0] for grid in native]
    pair,_=conditional_pair(native,logd,band)
    report["native"]=dict(unordered_pairs=len(u),exposed_people=native.sum((1,2)).tolist(),
                          pair_counts=n33.sum(1).tolist(),directed_zero=[int(((z==0)&band).sum()) for z in native],
                          separate=point,pair=pair,**pair_results(score))
    print("errors",report["split_error"],report["core_error"],flush=True)
    print("native",report["native"],flush=True)
    report["complete"]=True
    opt.out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
