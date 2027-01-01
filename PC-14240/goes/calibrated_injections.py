#!/usr/bin/env python3
"""Matched real-GOES injections with model-conditional null validation.

Two disjoint random draws calibrate and validate the threshold. The stationary
Gaussian null has a smoothed PSD fitted to each *observed* window. The 1% error
rate is conditional on this null, not a measured false-alarm rate on the Sun.
The score searches only three fixed frequencies and is not AFINO.
"""
import csv, json, math
from collections import Counter
from pathlib import Path
import numpy as np
from inject_goes import DATES, read_daily, seconds

HERE=Path(__file__).resolve().parent
PERIODS=[16.,32.,64.]
AMPS=np.array([0,.000125,.00025,.0005,.001,.002,.004,.008,.016,.032,.064,.128,.256,.512])
PHASES=np.arange(32)*2*np.pi/32
NTRAIN=1024
NVALID=1024
SEED=14240

def highpass(x, width):
    # Caller mean-centres in-place: return a copy so the original observation
    # (including the peak used to choose each crop) is never modified.
    if width==0: return x.copy()
    if width%2==0: width+=1
    h=width//2
    padded=np.pad(x,((0,0),(h,h)),mode='reflect')
    cs=np.cumsum(np.pad(padded,((0,0),(1,0))),axis=1)
    return x-(cs[:,width:]-cs[:,:-width])/width

def features(n, periods):
    freq=np.fft.rfftfreq(n,2.)
    js=[int(np.argmin(abs(freq-1/p))) for p in periods]
    bands=[]; nearby=[]
    for p,j in zip(periods,js):
        side=(freq>=.5/p)&(freq<=3/p)&(abs(np.arange(len(freq))-j)>2)
        if side.sum()<5: raise ValueError(f'not enough sideband bins, n={n} period={p}')
        bands.append(side); nearby.append(np.arange(max(j-1,1),min(j+2,len(freq))))
    return js,bands,nearby

def score(power,bands,nearby):
    # Sideband median / ln(2) estimates the *mean* exponential power. This
    # factor cancels if used consistently; calibration does not assume it exact.
    return np.stack([np.max(power[:,near],axis=1)/(np.median(power[:,side],axis=1)/math.log(2))
                     for side,near in zip(bands,nearby)],axis=1)

def estimate_psd(series):
    p=np.abs(np.fft.rfft(series-series.mean()))**2
    out=np.empty_like(p); out[0]=0
    for j in range(1,len(p)):
        if j<=3: out[j]=p[j]; continue
        lo=max(1,j-5); hi=min(len(p),j+6)
        out[j]=np.median(p[lo:hi])/math.log(2)
    return out

def null_maxima(rng, psd, n, width, bands, nearby, count):
    maxima=[]
    for offset in range(0,count,128):
        k=min(128,count-offset)
        z=(rng.standard_normal((k,len(psd)))+1j*rng.standard_normal((k,len(psd))))*np.sqrt(psd/2)
        z[:,0]=0
        if n%2==0: z[:,-1]=rng.standard_normal(k)*np.sqrt(psd[-1])
        x=np.fft.irfft(z,n=n,axis=1)
        x=highpass(x,width); x-=x.mean(axis=1)[:,None]
        power=np.abs(np.fft.rfft(x*np.hanning(n),axis=1))**2
        maxima.extend(np.max(score(power,bands,nearby),axis=1))
    return np.array(maxima)

def get_trace(v,t,y,q):
    start=seconds(v['start']); end=seconds(v['end']); good=(q==0)&(y>0)&np.isfinite(y)
    early=(t>=start-120)&(t<start-20)&good
    raw=(t>=start)&(t<=end); valid=raw&good
    if end<=start or early.sum()<30 or valid.sum()<200 or 1-valid.sum()/raw.sum()>.005 or np.max(np.diff(t[valid]))>4.2:
        raise ValueError('missing preflare baseline, bad quality, too few samples, gap, or date crossing')
    grid=np.arange(start,end,2.); trace=np.interp(grid,t[valid],y[valid])
    baseline=float(np.median(y[early])); scale=float(max(trace)-baseline)
    if scale<=0: raise ValueError('nonpositive peak-minus-preflare')
    return grid,trace,scale

def one(v,grid,trace,scale,window,width,rng):
    input_trace=trace.copy()
    if window=='peak_400s':
        if len(trace)<400: return None
        peak=int(np.argmax(trace)); left=max(0,min(len(trace)-200,peak-100))
        grid=grid[left:left+200]; trace=trace[left:left+200]
    n=len(trace); _,bands,nearby=features(n,PERIODS)
    psd=estimate_psd(trace)
    train=null_maxima(rng,psd,n,width,bands,nearby,NTRAIN)
    threshold=float(np.quantile(train,.99,method='higher'))
    valid=null_maxima(rng,psd,n,width,bands,nearby,NVALID)
    null_hits=int((valid>threshold).sum())
    w=np.hanning(n)
    def fft(x):
        xx=highpass(x[None,:],width); xx-=xx.mean(axis=1)[:,None]
        return np.fft.rfft(xx[0]*w)
    ft=fft(trace); base_power=np.abs(ft[None,:])**2
    base=score(base_power,bands,nearby)[0]
    # Real-data, frequency-shift control bins cannot be certified free of QPPs.
    # They are deliberately not used to set the threshold.
    cand=[11.,24.,48.,96.,192.]; target_js,_,_=features(n,PERIODS); controls=[]; ctl_js=[]
    for p in cand:
        j=int(np.argmin(abs(np.fft.rfftfreq(n,2.)-1/p)))
        if min(abs(j-x) for x in target_js)>3 and all(abs(j-x)>3 for x in ctl_js):
            try: features(n,[p])
            except ValueError: continue
            controls.append(p); ctl_js.append(j)
        if len(controls)==3: break
    if controls:
        _,cb,cn=features(n,controls); cscore=score(base_power,cb,cn)[0]; control_hit=bool(max(cscore)>threshold)
    else: cscore=[]; control_hit=None
    records=[]
    for k,p in enumerate(PERIODS):
        sinft=fft(scale*np.sin(2*np.pi*(grid-grid[0])/p)); cosft=fft(scale*np.cos(2*np.pi*(grid-grid[0])/p))
        response=[]
        for a in AMPS:
            z=ft[None,:]+a*(np.cos(PHASES)[:,None]*sinft[None,:]+np.sin(PHASES)[:,None]*cosft[None,:])
            response.append(float(np.mean(score(abs(z)**2,bands,nearby)[:,k]>threshold)))
        # A pre-existing peak is not a successful recovery or an upper limit.
        already=bool(base[k]>threshold)
        m50=None if already else next((float(a) for a,r in zip(AMPS,response) if r>=.5),None)
        records.append({'date':v['date'],'start':v['start'],'label':v['detection'],'reported_class':v['class'],
                        'window':window,'window_seconds':2*n,'detrend_seconds':2*width,'period_seconds':p,
                        'cycles':2*n/p,'threshold_global_3freq':threshold,'baseline_score':float(base[k]),
                        'baseline_above_threshold':already,'first_grid_m50':m50,'response':response,
                        'train_null':NTRAIN,'heldout_null':NVALID,'heldout_null_hits_global':null_hits,
                        'control_periods_s':controls,'control_scores':[float(x) for x in cscore],
                        'any_control_above_threshold':control_hit})
    # Prevent a processing branch from changing the source series used by the
    # next crop or detrending run.
    if window=='full': assert np.array_equal(trace,input_trace)
    else: assert np.array_equal(trace,input_trace[left:left+200])
    return records

def main():
    rng=np.random.default_rng(SEED)
    cat=list(csv.DictReader((HERE/'results/afino_catalogue.csv').open()))
    selected=[v for v in cat if v['date'] in DATES and v['instrument']=='GOES' and v['waveband']=='1-8A' and int(v['duration_s'])>=400]
    data={d:read_daily(d) for d in DATES}; records=[]; failures=[]
    for v in selected:
        try: grid,trace,scale=get_trace(v,*data[v['date']])
        except ValueError as e: failures.append({'date':v['date'],'start':v['start'],'reason':str(e)}); continue
        for window in ['full','peak_400s']:
            for width in [0,15,61]:
                try: out=one(v,grid,trace,scale,window,width,rng)
                except ValueError as e: failures.append({'date':v['date'],'start':v['start'],'window':window,'width':width,'reason':str(e)}); continue
                if out: records.extend(out)
    (HERE/'results/calibrated_injections.json').write_text(json.dumps({'results':records,'failures':failures},indent=2)+'\n')
    with (HERE/'results/calibrated_injections.csv').open('w',newline='') as f:
        keys=[k for k in records[0] if k not in ('response','control_periods_s','control_scores')]+[f'response_{a:g}' for a in AMPS]+['control_periods_s','control_scores']
        out=csv.DictWriter(f,fieldnames=keys); out.writeheader()
        for v in records:
            row={k:x for k,x in v.items() if k!='response'}; row.update({f'response_{a:g}':x for a,x in zip(AMPS,v['response'])}); out.writerow(row)
    # Collapse one threshold/null/control validation per event/window/detrend.
    settings=[v for v in records if v['period_seconds']==16.]
    summary={'selected_events':len(selected),'distinct_dates':len(set(v['date'] for v in selected)),
             'selected_labels':dict(Counter(v['detection'] for v in selected)),'failures':failures,
             'n_detector_settings':len(settings),'periods':PERIODS,'amplitudes':list(AMPS),'phases':len(PHASES),
             'null_seed':SEED,'per_setting_train_surrogates':NTRAIN,'per_setting_heldout_surrogates':NVALID,
             'model_conditional_heldout_hits':sum(v['heldout_null_hits_global'] for v in settings),
             'model_conditional_heldout_trials':NVALID*len(settings),
             'observed_frequency_control_any_hits':sum(v['any_control_above_threshold'] is True for v in settings),
             'observed_frequency_control_settings':sum(v['any_control_above_threshold'] is not None for v in settings),
             'results':{}}
    for window in ['full','peak_400s']:
        for width in [0,15,61]:
            for p in PERIODS:
                rr=[v for v in records if v['window']==window and v['detrend_seconds']==2*width and v['period_seconds']==p]
                valid=[v['first_grid_m50'] for v in rr if v['first_grid_m50'] is not None]
                if rr: summary['results'][f'{window}_{2*width}s_detrend_{p:g}s_period']={
                    'n':len(rr),'preexisting_above_threshold':sum(v['baseline_above_threshold'] for v in rr),
                    'usable_m50':len(valid),'median_first_grid_m50':float(np.median(valid)) if valid else None,
                    'range_first_grid_m50':[float(min(valid)),float(max(valid))] if valid else None}
    (HERE/'results/calibrated_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
