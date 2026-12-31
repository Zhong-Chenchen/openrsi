#!/usr/bin/env python3
"""Post-pilot sensitivity: 10 and 40 blocks, six held-out collections."""
import json, os
from pathlib import Path
import numpy as np
import diagnostics as d
from baseline import tokens_from

OUT = Path(os.environ.get('PC7794_OUTPUT', 'results'))
OUT.mkdir(parents=True, exist_ok=True)
manifest=json.loads(Path('data/manifest.json').read_text())
rows=[]; samples={}
for B in (10,40):
    d.B=B
    for i,item in enumerate(manifest):
        if item['split']=='train': continue
        words=tokens_from(Path(f'data/raw/{item["id"]}.txt'),item['sha256'])
        ids,totals,first,chosen,sel,edges,c,voc=d.matrix_and_ids(words)
        descending=np.argsort(first)[::-1].astype(np.int64)
        sims=[]
        for rep in range(99):
            x=d.sample_conditional(first,totals,descending,len(ids),4779400+B*10000+i*1000+rep)
            sims.append(d.dispersion(d.block_counts(x,sel,edges,len(chosen))))
        sims=np.array(sims); order,perms=d.order_test(c,4779400+B*10000+i*1000+500)
        obs=d.dispersion(c)
        row={'blocks':B,'id':item['id'],'split':item['split'],'observed':obs,
             'simon_mean':float(sims.mean()),'simon_025':float(np.quantile(sims,.025)),
             'simon_975':float(np.quantile(sims,.975)),
             'simon_p_upper':float((1+sum(sims>=obs))/(len(sims)+1)),
             'order_z':order['z'],'order_p_upper':order['p_upper_mc']}
        rows.append(row); samples[f'simon_{B}_{item["id"]}']=sims
        samples[f'order_{B}_{item["id"]}']=perms
        print(f"B={B:2} {item['id']:>4}: Q={obs:.5f}, Simon={sims.mean():.5f} "
              f"95%=[{np.quantile(sims,.025):.5f},{np.quantile(sims,.975):.5f}], "
              f"p={row['simon_p_upper']:.2f}; order Z={order['z']:.2f} p={order['p_upper_mc']:.5f}",flush=True)
OUT.joinpath('sensitivity.json').write_text(json.dumps(rows,indent=2)+'\n')
np.savez_compressed(OUT/'sensitivity_null_samples.npz',**samples)
