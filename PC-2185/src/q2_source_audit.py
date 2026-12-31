"""Independent Q2 counts from Parquet, including vendor and factorial selection strata."""
from __future__ import annotations

import argparse
from calendar import monthrange
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from dual_fit import conditional_pair
from independent_audit import make_distance_grid
from tlc_panel import GEOMETRY, read_panel
from validate_tlc_inputs import digest_file

CACHE = Path(".cache/q2_vendor")
FIELDS = ["VendorID","tpep_pickup_datetime","PULocationID","DOLocationID","payment_type",
          "RatecodeID","passenger_count"]


def stream(y,m,ids,band):
    path = Path(f".cache/yellow_tripdata_{y}-{m:02d}.parquet")
    raw = pq.ParquetFile(path)
    start = pd.Timestamp(year=y,month=m,day=1)
    stop = start+pd.offsets.MonthBegin()
    days = monthrange(y,m)[1]
    n = len(ids)
    daily = np.zeros((3,days,n,n),dtype=np.uint32)
    vendors = {}
    groups = np.zeros((8,n,n),dtype=np.int64)
    seen = count_outside_month = count_bad_zone = count_outside_band = 0
    pay_zero = mismatches = 0
    lookup = np.full(1000,-1,dtype=np.int64)
    lookup[ids] = np.arange(n)
    for batch in raw.iter_batches(columns=FIELDS,batch_size=98304,use_threads=False):
        df = batch.to_pandas(use_threads=False)
        seen += len(df)
        valid = df.tpep_pickup_datetime.ge(start)&df.tpep_pickup_datetime.lt(stop)
        count_outside_month += int((~valid).sum())
        zones = df.PULocationID.isin(ids)&df.DOLocationID.isin(ids)
        count_bad_zone += int((valid&~zones).sum())
        frame = df.loc[valid&zones]
        i = lookup[frame.PULocationID.to_numpy(dtype=int)]
        j = lookup[frame.DOLocationID.to_numpy(dtype=int)]
        in_band = band[i,j]
        count_outside_band += int((~in_band).sum())
        kept = frame.iloc[np.flatnonzero(in_band)]
        i,j = i[in_band], j[in_band]
        day = kept.tpep_pickup_datetime.dt.day.to_numpy(dtype=int)-1
        vendor = kept.VendorID.fillna(-1).to_numpy(dtype=int)
        a = kept.RatecodeID.eq(1).fillna(False).to_numpy(bool)
        b = kept.payment_type.isin((1,2)).to_numpy(bool)
        c = kept.passenger_count.between(1,4).fillna(False).to_numpy(bool)
        fail = (~a).astype(int)+2*(~b)+4*(~c)
        zero = kept.payment_type.eq(0).fillna(False).to_numpy(bool)
        flex = zero & kept.RatecodeID.isna().to_numpy() & kept.passenger_count.isna().to_numpy()
        pay_zero += int(zero.sum())
        mismatches += int((zero != flex).sum())
        pos = i*n+j
        groups += np.bincount(fail*n*n+pos,minlength=8*n*n).reshape(groups.shape)
        # Three independent day grids with nested inclusion masks.
        for k, include in enumerate((fail==0,(fail==0)|flex,np.ones(len(i),dtype=bool))):
            np.add.at(daily[k],(day[include],i[include],j[include]),1)
        category = np.select((fail==0,flex),(0,1),default=2)
        for code in np.unique(vendor):
            v = int(code)
            if v not in vendors:
                vendors[v] = np.zeros((3,n,n),dtype=np.int64)
            active = vendor==v
            flat = category[active]*n*n+pos[active]
            vendors[v] += np.bincount(flat,minlength=3*n*n).reshape((3,n,n))
    assert raw.metadata.num_rows == seen
    assert count_outside_month+count_bad_zone+count_outside_band+int(daily[2].sum()) == seen
    assert np.array_equal(daily.sum(axis=1),np.cumsum(sum(vendors.values()),axis=0))
    reference = read_panel(y,m,ids)
    reference[:,:,~band] = 0
    assert np.array_equal(daily,reference)
    assert np.array_equal(groups[0],daily[0].sum(0)) and np.array_equal(groups.sum(0),daily[2].sum(0))
    archive = CACHE/f"{y}-{m:02d}.npz"
    tmp = archive.with_suffix(".partial.npz")
    codes = sorted(vendors)
    np.savez_compressed(tmp,codes=codes,ids=ids,groups=groups,
                        counts=np.stack([vendors[k] for k in codes]),source=digest_file(path))
    if archive.exists() and digest_file(archive)!=digest_file(tmp):
        raise RuntimeError("Existing archive differs from recount")
    tmp.replace(archive)
    return dict(year=y,month=m,raw=seen,sha256=digest_file(path),outside_month=count_outside_month,
                invalid_zones=count_bad_zone,outside_band=count_outside_band,
                counts=daily.sum((1,2,3)).tolist(),payment_zero=pay_zero,zero_not_joint=mismatches,
                vendor_exclusive={k:v.sum((1,2)).tolist() for k,v in vendors.items()},
                days=days,aligned_daily_cells=int(daily.size),archive_sha256=digest_file(archive))


def audit_factorial(x,band):
    other = json.loads(Path("work/c_taxi/decomposition.json").read_text())
    groups = np.stack([np.load(CACHE/f"{y}-04.npz")["groups"] for y in (2023,2025)])
    mask = band.copy()
    while True:
        z = groups[:,0]*mask
        reduced = mask & (z.sum(2).min(0)>0)[:,None] & (z.sum(1).min(0)>0)[None,:]
        if np.array_equal(reduced,mask):
            break
        mask = reduced
    mask &= (groups[:,0].sum(0)>0)
    assert mask.sum()==other["support_cells"]==15165
    checks = []
    for permitted in range(8):
        include = [k for k in range(8) if k|permitted==permitted]
        pair = groups[:,include].sum(1)
        report,_ = conditional_pair(pair,x,mask)
        prev = other["factorial_fits"][str(permitted)]
        assert pair[:,mask].sum(1).tolist()==[prev["early_trips_used"],prev["late_trips_used"]]
        diff = report["coef"][0]-prev["delta_gamma_later_minus_earlier"]
        assert abs(diff)<1e-8
        checks.append(dict(permitted=permitted,difference=diff,**report))
    third = sum((-1)**(3-r["permitted"].bit_count())*r["coef"][0] for r in checks)
    original = other["factorial_interactions_at_strict_baseline"]["rate_payment_passenger"]
    assert abs(third-original)<1e-8
    return dict(fits=checks,third=third,third_error=third-original)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot",action="store_true")
    ap.add_argument("--out",type=Path,required=True)
    args = ap.parse_args()
    ids,x,band = make_distance_grid(GEOMETRY)
    CACHE.mkdir(exist_ok=True)
    periods = [(2025,5)] if args.pilot else [(y,m) for y in (2023,2024,2025) for m in (4,5,6)]
    output = dict(complete=False,pilot=args.pilot,records=[],script_hash=digest_file(Path(__file__)))
    for y,m in periods:
        row = stream(y,m,ids,band)
        output["records"].append(row)
        args.out.write_text(json.dumps(output,indent=2)+"\n")
        print(datetime.now(timezone.utc).isoformat(), y,m,row["counts"],row["vendor_exclusive"],flush=True)
    if not args.pilot:
        output["factorial"] = audit_factorial(x,band)
        print("factorial",output["factorial"]["third"],flush=True)
    output["complete"] = True
    args.out.write_text(json.dumps(output,indent=2)+"\n")


if __name__ == "__main__":
    main()
