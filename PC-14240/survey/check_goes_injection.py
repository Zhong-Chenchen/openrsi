#!/usr/bin/env python3
"""Independently recompute selected GOES target-bin injection experiments.

Directly FFT each injected light curve rather than adding precomputed Fourier
components.  Inputs are explicit so this can run in a clean directory.
"""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import numpy as np

AMPLITUDES=[0,.0005,.001,.002,.004,.008,.016,.032,.064,.128,.256,.512]
TESTS=[("20110209","012301",16.),("20110209","012301",64.),
       ("20110213","172801",32.),("20110218","095501",32.)]


def sec(s):
    return int(s[:2])*3600+int(s[2:4])*60+float(s[4:])


def load_observations(path):
    with path.open(newline="") as f:
        for line in f:
            if line.startswith("time_tag,A_QUAL_FLAG"):break
        else: raise ValueError("CSV header missing")
        rows=list(csv.reader(f))
    t=np.array([int(r[0][11:13])*3600+int(r[0][14:16])*60+float(r[0][17:]) for r in rows])
    return t,np.array([float(r[6]) for r in rows]),np.array([int(r[4]) for r in rows])


def run_one(record,path,period):
    t,y,q=load_observations(path)
    start,end=sec(record["start"]),sec(record["end"])
    good=(q==0)&np.isfinite(y)&(y>0)
    baseline=np.median(y[good&(t>=start-120)&(t<start-20)])
    valid=good&(t>=start)&(t<=end)
    grid=np.arange(start,end,2.)
    signal=np.interp(grid,t[valid],y[valid]); amp_scale=float(signal.max()-baseline)
    window=np.hanning(len(grid)); freq=np.fft.rfftfreq(len(grid),2.)
    initial=np.fft.rfft((signal-signal.mean())*window); power=np.abs(initial)**2
    target=int(np.argmin(abs(freq-1/period)))
    band=(freq>=.5/period)&(freq<=2/period)&(abs(np.arange(len(freq))-target)>2)
    noise=np.median(power[band])/math.log(2)
    count=np.count_nonzero((freq>=1/300)&(freq<=1/6))
    threshold=float(noise*math.log(count/.01))
    indices=np.arange(max(target-1,1),min(target+2,len(freq)))
    fractions=[]; demeaned_fractions=[]
    for amplitude in AMPLITUDES:
        hits=0; reprocessed_hits=0
        for phase in np.arange(16)*2*np.pi/16:
            injection=amplitude*amp_scale*np.sin(2*np.pi*(grid-start)/period+phase)
            # Match the current program's frozen pre-injection mean.
            direct=np.fft.rfft((signal-signal.mean()+injection)*window)
            hits+=float(np.max(np.abs(direct[indices])**2)>threshold)
            # Also recompute the mean after injection, as a fresh processing pass.
            combined=signal+injection
            demeaned=np.fft.rfft((combined-combined.mean())*window)
            reprocessed_hits+=float(np.max(np.abs(demeaned[indices])**2)>threshold)
        fractions.append(hits/16); demeaned_fractions.append(reprocessed_hits/16)
    return {"period_s":period,"threshold":threshold,"peak_minus_preflare":amp_scale,
            "baseline_target_to_threshold":float(power[indices].max()/threshold),
            "fractions":fractions,"fractions_with_refreshed_mean":demeaned_fractions}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalogue",type=Path,required=True)
    p.add_argument("--curves-dir",type=Path,required=True)
    p.add_argument("--results",type=Path,required=True)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    with args.catalogue.open(newline="") as f: catalogue=list(csv.DictReader(f))
    with args.results.open(newline="") as f: results=list(csv.DictReader(f))
    checked=[]
    for date,start,period in TESTS:
        cat=next(r for r in catalogue if r["date"]==date and r["start"]==start)
        expected=next(r for r in results if r["date"]==date and r["start"]==start and float(r["period_s"])==period)
        observed=run_one(cat,args.curves_dir/f"g15_xrs_2s_{date}.csv",period)
        expected_frac=[float(expected[f"recovery_at_{a:g}"]) for a in AMPLITUDES]
        np.testing.assert_allclose(observed["fractions"],expected_frac,atol=0,rtol=0)
        np.testing.assert_allclose(observed["threshold"],float(expected["threshold_power_unnormalized"]),rtol=1e-12)
        checked.append({"date":date,"start":start,"period_s":period,"label":cat["detection"],**observed})
    counts={}
    for period in (16.,32.,64.):
        rs=[r for r in results if float(r["period_s"])==period]
        hits=sum(float(r["recovery_at_0"])>0 for r in rs)
        nonmono=0
        for r in rs:
            vals=[float(r[f"recovery_at_{a:g}"]) for a in AMPLITUDES]
            nonmono+=any(b<a for a,b in zip(vals,vals[1:]))
        counts[str(period)]={"events":len(rs),"zero_amplitude_flagged":hits,"nonmonotonic_curves":nonmono}
    report={"full_direct_fft_checks":checked,"zero_amplitude_counts":counts,
            "limitation":"These checks validate the reported statistic, not that it detects the added signal."}
    text=json.dumps(report,indent=2)+"\n"
    if args.output:args.output.write_text(text,encoding="utf-8")
    print(text,end="")


if __name__=="__main__":main()
