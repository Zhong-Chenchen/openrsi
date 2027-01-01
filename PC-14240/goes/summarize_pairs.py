#!/usr/bin/env python3
"""Within-event comparisons of first grid response crossings."""
from pathlib import Path
import json, statistics

HERE=Path(__file__).resolve().parent
rec=json.loads((HERE/'results/calibrated_injections.json').read_text())['results']
index={(r['date'],r['start'],r['window'],r['detrend_seconds'],r['period_seconds']):r for r in rec}
events=sorted({(r['date'],r['start']) for r in rec})
results={}
for p in (16.,32.,64.):
    for name,left,right in [
        ('400s_over_full_no_detrend',('peak_400s',0),('full',0)),
        ('30s_over_raw_full',('full',30),('full',0)),
        ('122s_over_raw_full',('full',122),('full',0))]:
        pairs=[]
        for date,start in events:
            a=index.get((date,start,*left,p)); b=index.get((date,start,*right,p))
            if not a or not b or a['first_grid_m50'] is None or b['first_grid_m50'] is None: continue
            pairs.append({'date':date,'start':start,'label':a['label'],
                          'numerator_m50':a['first_grid_m50'],'denominator_m50':b['first_grid_m50'],
                          'ratio':a['first_grid_m50']/b['first_grid_m50']})
        ratios=[q['ratio'] for q in pairs]
        results[f'{p:g}s_{name}']={'n':len(pairs),'median_ratio':statistics.median(ratios) if ratios else None,
                                   'increased':sum(x>1 for x in ratios),'equal':sum(x==1 for x in ratios),
                                   'decreased':sum(x<1 for x in ratios),'pairs':pairs}
controls={}
for window,width in [('full',0),('full',30),('full',122),('peak_400s',0),('peak_400s',30),('peak_400s',122)]:
    rows=[v for v in rec if v['window']==window and v['detrend_seconds']==width and v['period_seconds']==16 and v['any_control_above_threshold'] is not None]
    controls[f'{window}_{width}']={'settings':len(rows),'exceeding':sum(v['any_control_above_threshold'] for v in rows),
                                   'distinct_dates':len({v['date'] for v in rows}),
                                   'dates_with_any_exceedance':len({v['date'] for v in rows if v['any_control_above_threshold']})}
summary={'pair_comparisons':results,'off_target_real_data_diagnostics':controls,
         'warning':'Paired responses refer to one finite amplitude grid and 32 phases, not population completeness. Exclude pre-existing target peaks. Off-target peaks may be real; overlapping windows/controls are not independent.'}
(HERE/'results/pair_comparisons.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk!='pairs'} for k,v in results.items()},indent=2))
print(json.dumps(controls,indent=2))
