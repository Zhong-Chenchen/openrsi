"""Repeat the geographic-tree fit on explicitly recorded AIDS rows."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'scripts'))
from audit_americas import brazil
from counts import residual_stats
from fit import Model


def main():
    data,overview = brazil()
    take = data['in_file']
    model = Model(data['key'][take],data['pop'][take],data['aids'][take],data['coordinates'][take])
    saved = json.loads((ROOT/'audit_counts'/'best_parameters.json').read_text())['aids_recorded_rows']
    iid_start = np.array(saved['iid_params'][:6]); iid_start[4:] = 0.
    iid,iid_runs = model.fit([iid_start],iid=True)
    starts = [list(iid_start[:4])+[1.,2.],list(iid_start[:4])+[6.,8.],
              list(saved['params'][:4])+[3.,5.]]
    best,runs = model.fit(starts)
    p = np.array(best['params'])
    null,null_runs = model.fit([p,starts[0]],fixed_beta=1.)
    ls,lm = model.likelihood(p)
    left,width,_,_ = model.likelihood(p,intervals=True)
    checks = []
    for seed in range(6727702,6727722):
        rng = np.random.default_rng(seed)
        u = left+rng.random(model.n)*width
        z = stats.norm.ppf(np.clip(u,np.finfo(float).tiny,1-np.finfo(float).eps))
        diag = residual_stats(model.x,model.xyz,z)
        checks.append({'seed':seed,'k3':float(diag['k3']),'p':float(diag['p']),
                       'signed_I16':float(diag['signed_I16']),
                       'squared_I16':float(diag['squared_I16'])})
    out = {'n':model.n,'zero':int((~model.positive).sum()),'positive':int(model.positive.sum()),
           'tree_nearest_neighbors':{'status':model.status_tree.k,'mark':model.mark_tree.k},
           'log_population_center':float(np.log(model.x).mean()),
           'iid':iid,'iid_runs':iid_runs,'spatial':best,'spatial_runs':runs,
           'beta_one':null,'beta_one_runs':null_runs,
           'status_ll':ls,'conditional_mark_ll':lm,
           'iid_bic':float(-2*iid['loglik']+4*np.log(model.n)),
           'spatial_bic':float(-2*best['loglik']+6*np.log(model.n)),
           'beta_one_bic':float(-2*null['loglik']+5*np.log(model.n)),
           'conditional_mark_bic_six_parameters':float(-2*lm+6*np.log(model.positive.sum())),
           'diagnostics':checks}
    (OUT/'recorded_results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__ == '__main__':
    main()
