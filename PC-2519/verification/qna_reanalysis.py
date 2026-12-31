"""New cubic-closure audit of Qian's attributed, archived shell budgets.

This uses only saved energy, cumulative linear/cubic work, and direct flux;
it does not rerun or pretend to reproduce the original fields.
"""
import json
from fractions import Fraction
from pathlib import Path
import numpy as np


def calculate(samples, dk, m, beta=.5, lam=3.5):
    e, flux, linear_cum, cubic_cum=samples.mean(axis=0)
    etot=e.sum()*dk
    # Original archive stores work integrated through each shell. Its difference,
    # divided by shell width, is the shell-resolved power density.
    cubic_shell=np.diff(cubic_cum,prepend=0)/dk
    qna=-8*beta*etot*e
    qna_cum=np.cumsum(qna)*dk
    # Published positive flux is INTO the low-pass set, with lambda omitted.
    flux_from_measured=-(linear_cum+cubic_cum)/lam
    flux_from_qna=-(linear_cum+qna_cum)/lam
    return dict(energy=float(etot),cubic_ratio=cubic_shell[m]/qna[m],
                flux=flux[m],flux_from_measured=flux_from_measured[m],
                flux_from_qna=flux_from_qna[m],k=m*dk,cut=(m+.5)*dk)


def main():
    print('PC-8619 archived DNS; new reanalysis of cubic closure, not new DNS')
    for name in ('c','d'):
        z=np.load(Path('sources/pc8619')/(name+'.npz'))
        data=z['budget']; dk=float(z['dk']); m=z['shells'][1:-1]
        r=calculate(data,dk,m)
        b=[calculate(x,dk,m) for x in np.array_split(data[:-1],4)]
        # Comparable exactly to prior verifier's steady-budget test.
        relative=float(np.linalg.norm(r['flux']-r['flux_from_measured'])/np.linalg.norm(r['flux']))
        j=len(m)//2
        info={'case':name,'samples':len(data),'k_range':[float(r['k'][0]),float(r['k'][-1])],
              'etot':r['energy'],'cubic_over_qna_min_median_max':
              [float(np.min(r['cubic_ratio'])),float(np.median(r['cubic_ratio'])),float(np.max(r['cubic_ratio']))],
              'cubic_over_qna_block_min_max':
              [float(min(np.min(x['cubic_ratio']) for x in b)),float(max(np.max(x['cubic_ratio']) for x in b))],
              'stationary_measured_budget_relative_l2':relative,
              'qna_to_direct_flux_median':float(np.median(r['flux_from_qna']/r['flux'])),
              'matched_boundary':{
                  'direct_flux_change':float(r['flux'][-1]-r['flux'][0]),
                  'measured_budget_change':float(r['flux_from_measured'][-1]-r['flux_from_measured'][0]),
                  'qna_budget_change':float(r['flux_from_qna'][-1]-r['flux_from_qna'][0]),
                  'qna_over_direct_change':float((r['flux_from_qna'][-1]-r['flux_from_qna'][0])/
                                                (r['flux'][-1]-r['flux'][0])),
                  'block_direct_changes':[float(x['flux'][-1]-x['flux'][0]) for x in b],
                  'block_qna_changes':[float(x['flux_from_qna'][-1]-x['flux_from_qna'][0]) for x in b]},
              'midpoint':{'shell_center':float(r['k'][j]),'cut':float(r['cut'][j]),
                          'direct_positive_low_flux_without_lambda':float(r['flux'][j]),
                          'flux_from_measured_budget':float(r['flux_from_measured'][j]),
                          'flux_from_qna_budget':float(r['flux_from_qna'][j]),
                          'cubic_over_qna':float(r['cubic_ratio'][j])}}
        print(json.dumps(info,indent=2))
        print('k_center cut cubic/QNA direct_flux budget_flux QNA_budget_flux')
        for i in range(len(m)):
            print(' '.join(f'{x:.8g}' for x in (r['k'][i],r['cut'][i],r['cubic_ratio'][i],
                            r['flux'][i],r['flux_from_measured'][i],r['flux_from_qna'][i])))
        assert relative<.025 and np.max(r['cubic_ratio'])<.85 and np.min(r['cubic_ratio'])>.6
        assert np.median(r['flux_from_qna']/r['flux'])>50
        assert 20 < info['matched_boundary']['qna_over_direct_change'] < 35
    q=Fraction(7,8); multiplier=q*(q-2)*(q-4)
    assert multiplier==Fraction(1575,512)
    print('Euler-operator incompatibility multiplier for k^(7/8):',multiplier)
    print('PASS cubic-closure reanalysis and exact rational no-go multiplier')

if __name__=='__main__': main()
