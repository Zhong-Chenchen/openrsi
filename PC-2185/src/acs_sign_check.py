"""Independent ACS/TLC comparison and exact signs over rounded margin rectangles."""
from __future__ import annotations

import argparse
import csv
import hashlib
from itertools import product
import json
from pathlib import Path

import numpy as np

DATA = Path("results/acs_nyc_b28002.csv")
GAMMA = Path("results/temporal_7d.json")
REFERENCE = Path("results/acs_associations.json")
PRECISION = 10**9
SAMPLES = ("filtered","filtered_plus_flex","all_zone_trips")


def integer_projector(t, detrend):
    n = len(t)
    centering = n*np.eye(n,dtype=np.int64)-1
    if not detrend:
        return centering,n
    yr = centering @ t
    square = yr @ yr
    return centering*square - n*np.outer(yr,yr), int(n*square)


def signs(xbounds, ybounds, projector, divisor):
    # The real rectangle is enlarged by outward rounding at nine decimals.
    # Every covariance numerator is a convex combination of corner values.
    def integer_endpoints(bounds):
        return [(int(np.floor(a*PRECISION)), int(np.ceil(b*PRECISION))) for a,b in bounds]
    xcorners = list(product(*integer_endpoints(xbounds)))
    ycorners = list(product(*integer_endpoints(ybounds)))
    # Use Python integers throughout. Floating point is only for displaying magnitudes.
    H = projector.tolist()
    values = []
    for ix, x in enumerate(xcorners):
        projection = [sum(a*b for a,b in zip(h,x)) for h in H]
        for iy, y in enumerate(ycorners):
            value = sum(a*b for a,b in zip(projection,y))
            values.append((value,ix,iy))
    lower, upper = min(values), max(values)
    sign = "negative" if upper[0]<0 else "positive" if lower[0]>0 else "contains zero"
    denominator = divisor*PRECISION**2
    return dict(extrema_numerators=[str(lower[0]),str(upper[0])], denominator=str(denominator),
                covariance_sum_range=[lower[0]/denominator,upper[0]/denominator],
                lower_corner_indices=list(lower[1:]),upper_corner_indices=list(upper[1:]),
                sign=sign, corners=len(values),
                x_bounds_integer=integer_endpoints(xbounds), y_bounds_integer=integer_endpoints(ybounds))


def stats(x,y,t):
    time = np.column_stack((np.ones(len(t)),t-t[0]))
    residual = np.eye(len(t))-time@np.linalg.pinv(time)
    def corr(u,v):
        return float(np.corrcoef(u,v)[0,1])
    adjacent = np.diff(t)==1
    return dict(level_r=corr(x,y),detrended_r=corr(residual@x,residual@y),
                first_difference_r=corr(np.diff(x)[adjacent],np.diff(y)[adjacent]),
                without_2019=corr(x[1:],y[1:]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path,required=True)
    args = ap.parse_args()
    with DATA.open() as f:
        rows=list(csv.DictReader(f))
    def column(name):
        return np.array([int(r[name]) for r in rows],dtype=np.int64)
    ref=json.loads(REFERENCE.read_text())
    temporal=json.loads(GAMMA.read_text())
    years=column("year")
    assert years.tolist()==ref["years"]==[2019,2021,2022,2023,2024]
    assert hashlib.sha256(GAMMA.read_bytes()).hexdigest()==ref["gamma_source_sha256"]
    records={(r["year"],r["month"],r["sample"]):r for r in temporal["records"]}
    output=dict(years=years.tolist(), geoid="1600000US3651000",precision=PRECISION,series={},
                hashes={path.name:hashlib.sha256(path.read_bytes()).hexdigest()
                        for path in [DATA,GAMMA,REFERENCE,Path(__file__)]})
    errors=[]
    for name in ("any","cell_only","cable_fiber_dsl"):
        p=column(name)/column("total")
        diff=column(name+"_moe")**2-(column("total_moe")*p)**2
        assert np.all(diff>=0)
        moe=np.sqrt(diff)/column("total")*100
        x=100*p
        xb=np.column_stack((x-moe,x+moe))
        comparisons={}
        output["series"][name]=dict(percent=x.tolist(),moe90_pp=moe.tolist(),comparisons=comparisons)
        for m,s in product([1,4],SAMPLES):
            period=f"{m:02d}_{s}"
            matches=[records[y,m,s] for y in years]
            y=np.array([r["gamma"] for r in matches])
            yb=np.quantile([r["samples"] for r in matches],[.025,.975],axis=1).T
            result=stats(x,y,years)
            for label,detrend in (("level",False),("detrended",True)):
                result[label+"_sign"]=signs(xb,yb,*integer_projector(years,detrend))
            if name=="any":
                prev=ref["results"]["broadband"]["periods"][period]
                errors.extend(abs(result[k]-prev[k]) for k in ("level_r","detrended_r","first_difference_r"))
                errors.append(abs(result["without_2019"]-prev["leave_one_year_out"]["2019"]["level_r"]))
                assert y.tolist()==prev["gamma"]
                assert np.allclose(yb,prev["gamma_marginal_perturbation_percentiles"],atol=1e-14,rtol=0)
            comparisons[period]=result
            print(name,period,*(f"{result[k]:+.5f}" for k in
                  ("level_r","detrended_r","first_difference_r","without_2019")),
                  result["level_sign"]["sign"],result["detrended_sign"]["sign"],flush=True)
    output["reference_check"]=dict(count=len(errors),max_difference=max(errors))
    assert len(errors)==24 and max(errors)<1e-11
    args.out.write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    print(output["reference_check"])


if __name__=="__main__":
    main()
