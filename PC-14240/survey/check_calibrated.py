#!/usr/bin/env python3
"""Independent direct-FFT audit of the corrected GOES injection diagnostic.

Uses the saved thresholds (their Monte Carlo calibration is checked by clean
replay separately). All light-curve FFTs below are recomputed after each
injection; moving averages use convolution rather than the original cumsum.
"""
import argparse
import ast
import csv
import json
import math
from pathlib import Path
import numpy as np
from check_goes_injection import sec, load_observations

AMPS=[0,.000125,.00025,.0005,.001,.002,.004,.008,.016,.032,.064,.128,.256,.512]
CASES=[("20110209","012301","full",0,64.),
       ("20110213","172801","full",0,64.),
       ("20110213","172801","full",30,64.),
       ("20110213","172801","peak_400s",0,64.),
       ("20110218","095501","full",30,64.)]


def score(x,dt,period,seconds):
    if seconds:
        width=int(seconds/dt)
        if width%2==0:width+=1
        half=width//2
        avg=np.convolve(np.pad(x,(half,half),mode="reflect"),np.ones(width)/width,"valid")
        x=x-avg
    x=x-x.mean()
    p=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2
    freq=np.fft.rfftfreq(len(x),dt)
    j=int(np.argmin(np.abs(freq-1/period)))
    side=(freq>=.5/period)&(freq<=3/period)&(np.abs(np.arange(len(freq))-j)>2)
    ix=np.arange(max(j-1,1),min(j+2,len(freq)))
    return float(np.max(p[ix])/(np.median(p[side])/math.log(2)))


def full_trace(record, path):
    t,y,q=load_observations(path)
    begin,end=sec(record["start"]),sec(record["end"])
    valid=(q==0)&(y>0)&np.isfinite(y)
    pre=y[valid&(t>=begin-120)&(t<begin-20)]
    valid=valid&(t>=begin)&(t<=end)
    grid=np.arange(begin,end,2.)
    sample=np.interp(grid,t[valid],y[valid])
    return grid,sample,float(sample.max()-np.median(pre)),float(t[valid][0]-grid[0]),float(grid[-1]-t[valid][-1])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalogue",type=Path,required=True)
    p.add_argument("--curves-dir",type=Path,required=True)
    p.add_argument("--calibrated",type=Path,required=True)
    p.add_argument("--pairs",type=Path,required=True)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    with args.catalogue.open(newline="") as f:cat=list(csv.DictReader(f))
    with args.calibrated.open(newline="") as f:rows=list(csv.DictReader(f))
    pairs=json.loads(args.pairs.read_text())["pair_comparisons"]
    checked=[]
    for date,start,window,detrend,period in CASES:
        event=next(r for r in cat if r["date"]==date and r["start"]==start)
        row=next(r for r in rows if r["date"]==date and r["start"]==start and r["window"]==window
                 and int(r["detrend_seconds"])==detrend and float(r["period_seconds"])==period)
        t,x,scale,leftgap,rightgap=full_trace(event,args.curves_dir/f"g15_xrs_2s_{date}.csv")
        if window=="peak_400s":
            pos=int(np.argmax(x)); left=max(0,min(len(x)-200,pos-100)); t,x=t[left:left+200],x[left:left+200]
        threshold=float(row["threshold_global_3freq"])
        base=score(x,2.,period,detrend)
        np.testing.assert_allclose(base,float(row["baseline_score"]),rtol=1e-8,atol=1e-8)
        responses=[]
        for a in AMPS:
            count=0
            for phase in np.arange(32)*2*np.pi/32:
                injected=x+a*scale*np.sin(2*np.pi*(t-t[0])/period+phase)
                count+=score(injected,2.,period,detrend)>threshold
            responses.append(count/32)
        original=[float(row[f"response_{a:g}"]) for a in AMPS]
        np.testing.assert_allclose(responses,original,rtol=0,atol=0)
        already=base>threshold
        assert already==(row["baseline_above_threshold"]=="True")
        assert not already or row["first_grid_m50"]==""
        control_periods=ast.literal_eval(row["control_periods_s"])
        recorded_controls=ast.literal_eval(row["control_scores"])
        control_scores=[score(x,2.,control,detrend) for control in control_periods]
        np.testing.assert_allclose(control_scores,recorded_controls,rtol=1e-8,atol=1e-8)
        assert (max(control_scores)>threshold)==(row["any_control_above_threshold"]=="True")
        checked.append({"date":date,"start":start,"window":window,"detrend_s":detrend,
                        "period_s":period,"baseline_score":base,"threshold":threshold,
                        "preexisting":already,"response_zero":responses[0],
                        "first_grid_m50":row["first_grid_m50"],"matched_14_phase_response_entries":True,
                        "control_scores_match":True,
                        "left_grid_extrapolation_s":max(leftgap,0.),"right_grid_extrapolation_s":max(rightgap,0.)})
    for r in rows:
        pre=r["baseline_above_threshold"]=="True"
        assert float(r["response_0"])==float(pre)
        if pre:assert r["first_grid_m50"]==""
    settings=[r for r in rows if float(r["period_seconds"])==16.]
    assert len(settings)==72
    hits=sum(int(r["heldout_null_hits_global"]) for r in settings)
    trials=sum(int(r["heldout_null"]) for r in settings)
    controls=sum(r["any_control_above_threshold"]=="True" for r in settings)
    assert (hits,trials,controls)==(845,73728,16)
    bykey={(r["date"],r["start"],r["window"],int(r["detrend_seconds"]),float(r["period_seconds"])):r
           for r in rows}
    if len(bykey)!=len(rows):raise ValueError("Duplicate calibrated event/setting/period")
    checks={}
    for period in (16.,32.,64.):
        for kind,num_setting in (("400s_over_full_no_detrend",("peak_400s",0)),
                                 ("30s_over_raw_full",("full",30)),
                                 ("122s_over_raw_full",("full",122))):
            name=f"{period:g}s_{kind}"; found=[]
            for key,r in bykey.items():
                date,start,window,width,pvalue=key
                if (window,width,pvalue)!=(num_setting[0],num_setting[1],period):continue
                den=bykey.get((date,start,"full",0,period))
                if den and r["first_grid_m50"] and den["first_grid_m50"]:
                    found.append((date,start,float(r["first_grid_m50"])/float(den["first_grid_m50"])))
            expected=pairs[name]
            assert len(found)==expected["n"]
            np.testing.assert_allclose(np.median([r[2] for r in found]),expected["median_ratio"],atol=1e-12)
            published={(r["date"],r["start"]):float(r["ratio"]) for r in expected["pairs"]}
            assert len(published)==len(found)
            for date,start,ratio in found:np.testing.assert_allclose(ratio,published[(date,start)],atol=1e-12)
            checks[name]={"n":len(found),"median_ratio":float(np.median([r[2] for r in found]))}
    out={"direct_fft_cases":checked,"calibrated_rows":len(rows),"settings":len(settings),
         "surrogate_validation":{"hits":hits,"trials":trials,"real_control_any_hits":controls},
         "pair_summaries_checked":checks,
         "warning":"Fixed saved thresholds; independent direct FFT and pairing verify computation, not null-model validity or population completeness."}
    text=json.dumps(out,indent=2)+"\n"
    if args.output:args.output.write_text(text,encoding="utf-8")
    print(text,end="")


if __name__=="__main__":main()
