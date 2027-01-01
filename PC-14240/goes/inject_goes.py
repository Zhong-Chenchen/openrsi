#!/usr/bin/env python3
"""Finite-window recovery diagnostic on real NOAA GOES-15 light curves.

This intentionally is NOT AFINO: it is a targeted-bin heuristic with an
estimated local coloured continuum and a nominal multiplicity threshold. The
catalogue labels are inputs only and do not calibrate this detector. See README.
"""
import csv, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
DATES=['20110209','20110213','20110214','20110215','20110216','20110218','20110224','20110228']
PERIODS=[16.,32.,64.]
AMPLITUDES=[0,.0005,.001,.002,.004,.008,.016,.032,.064,.128,.256,.512]
PHASES=np.arange(16)*2*np.pi/16

def seconds(s): return int(s[:2])*3600+int(s[2:4])*60+float(s[4:])

def read_daily(date):
    path=HERE/f'data/g15_xrs_2s_{date}.csv'
    lines=path.open(newline='')
    for line in lines:
        if line.startswith('time_tag,A_QUAL_FLAG'): break
    else: raise RuntimeError(f'header missing in {path}')
    times=[]; fluxes=[]; flags=[]
    for r in csv.reader(lines):
        if len(r)<7: continue
        t=r[0].strip(); times.append(int(t[11:13])*3600+int(t[14:16])*60+float(t[17:]));
        flags.append(int(r[4])); fluxes.append(float(r[6]))
    return np.array(times),np.array(fluxes),np.array(flags)

def calc_curve(date,v,t,y,q):
    start=seconds(v['start']); end=seconds(v['end'])
    if end<=start: return [],'cross_midnight_not_supported'
    good=(q==0)&(y>0)&np.isfinite(y)
    early=(t>=start-120)&(t<start-20)&good
    raw=(t>=start)&(t<=end)
    valid=raw&good
    if early.sum()<30: return [],'insufficient_preflare_samples'
    if valid.sum()<200: return [],'fewer_than_200_good_samples'
    if raw.sum()==0 or 1-valid.sum()/raw.sum()>.005: return [],'more_than_0.5_percent_bad_samples'
    tt=t[valid]; yy=y[valid]
    if np.max(np.diff(tt))>4.2: return [],'gap_over_4.2_seconds'
    grid=np.arange(start,end,2.0)
    if grid[0]<tt[0]-2.1 or grid[-1]>tt[-1]+2.1: return [],'boundary_gap'
    f=np.interp(grid,tt,yy)
    baseline=float(np.median(y[early])); scale=float(np.max(f)-baseline)
    if scale<=0: return [],'nonpositive_peak_minus_preflare'
    # Catalog full window; this is a constant-amplitude sinusoid, not a pulse
    # train with a fitted decay envelope. Native cadence is near 2.048 s; the
    # chosen 2 s grid matches the nominal survey cadence by interpolation.
    n=len(f); w=np.hanning(n); freq=np.fft.rfftfreq(n,2.)
    ft=np.fft.rfft((f-f.mean())*w); power=np.abs(ft)**2
    m=int(np.sum((freq>=1/300)&(freq<=1/6)))
    results=[]
    for period in PERIODS:
        j=int(np.argmin(abs(freq-1/period)))
        band=(freq>=.5/period)&(freq<=2/period)&(abs(np.arange(len(freq))-j)>2)
        side=power[band]
        if len(side)<5: continue
        local_mean=float(np.median(side)/math.log(2))
        threshold=local_mean*math.log(m/.01)
        inds=np.arange(max(j-1,1),min(j+2,len(freq)))
        tt0=grid-start
        sft=np.fft.rfft(np.sin(2*np.pi*tt0/period)*scale*w)
        cft=np.fft.rfft(np.cos(2*np.pi*tt0/period)*scale*w)
        fractions=[]
        for a in AMPLITUDES:
            nrec=0
            for phase in PHASES:
                z=ft[inds]+a*(sft[inds]*math.cos(phase)+cft[inds]*math.sin(phase))
                nrec+=float(np.max(abs(z)**2)>threshold)
            fractions.append(nrec/len(PHASES))
        m50=next((a for a,z in zip(AMPLITUDES,fractions) if z>=.5),None)
        results.append({'date':date,'start':v['start'],'end':v['end'],'reported_class':v['class'],
                        'catalogue_label':v['detection'],'catalogue_period_s':v['period_s'],
                        'duration_s':int(v['duration_s']),'period_s':period,'sample_count_raw':int(raw.sum()),
                        'good_count':int(valid.sum()),'native_median_cadence_s':float(np.median(np.diff(tt))),
                        'peak_minus_preflare_operational_W_m2':scale,
                        'local_background_power_unnormalized':local_mean,'sideband_bins':len(side),
                        'search_bins':m,'threshold_power_unnormalized':threshold,
                        'baseline_target_power_over_threshold':float(max(power[inds])/threshold),
                        'fraction_recovered':fractions,'first_tested_m50_fraction_of_peak_minus_background':m50})
    return results,None

def main():
    cat=list(csv.DictReader((HERE/'results/afino_catalogue.csv').open()))
    selected=[v for v in cat if v['date'] in DATES and v['instrument']=='GOES' and v['waveband']=='1-8A' and int(v['duration_s'])>=400]
    dates={d:read_daily(d) for d in DATES}; results=[]; failures=[]
    for v in selected:
        rr,error=calc_curve(v['date'],v,*dates[v['date']]); results+=rr
        if error: failures.append({'date':v['date'],'start':v['start'],'reason':error})
    fieldnames=[k for k in results[0] if k!='fraction_recovered']+[f'recovery_at_{a:g}' for a in AMPLITUDES]
    with (HERE/'results/injection_recovery.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=fieldnames); out.writeheader()
        for r in results:
            rr={k:v for k,v in r.items() if k!='fraction_recovered'}
            rr.update({f'recovery_at_{a:g}':p for a,p in zip(AMPLITUDES,r['fraction_recovered'])}); out.writerow(rr)
    summaries={}
    for p in PERIODS:
        for label in ['Yes','No']:
            vals=[r['first_tested_m50_fraction_of_peak_minus_background'] for r in results if r['period_s']==p and r['catalogue_label']==label and r['first_tested_m50_fraction_of_peak_minus_background'] is not None]
            if vals: summaries[f'{p:g}s_{label}']={'n':len(vals),'median_first_grid_m50':float(np.median(vals)),'min':float(min(vals)),'max':float(max(vals))}
    summary={'dates':DATES,'selected_events':len(selected),'events_analyzed':len(selected)-len(failures),
             'failures':failures,'periods_s':PERIODS,'semiamplitude_grid_fraction_of_peak_minus_preflare':AMPLITUDES,
             'num_even_phases':len(PHASES),'local_heuristic':summaries,
             'warning':'Heuristic local continuum and nominal multiple-bin threshold; no calibrated error probability; interpolation and injections are not the AFINO detector.'}
    (HERE/'results/injection_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
