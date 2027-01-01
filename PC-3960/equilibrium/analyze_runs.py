#!/usr/bin/env python3
"""Analyze saved DNS diagnostics, including per-sample equilibrium fits.

Default window is half-open [40,80); all arrays are treated as Fourier-series
coefficients. The code never alters inputs and refuses to overwrite results.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from equilibrium import predict


TARGETS = np.eye(3)
LABELS = ('LL','LF','FF','LH','FH','HH','visc')
SIGN_LABELS = ('--','-+','+-','++')


def project(v, sign):
    # v is (time, target, vector). All saved targets are Cartesian unit modes.
    return (v + sign*1j*np.cross(TARGETS[None,:,:],v))/2


def mean_square(v):
    return float(np.mean(np.sum(np.abs(v)**2,axis=-1)))


def channel_metrics(u,d, eq_u,eq_d, eq_fixed, energy, sign):
    if sign is not None:
        u,d = project(u,sign),project(d,sign)
    U,D = mean_square(u),mean_square(d)
    Umean = mean_square(np.mean(u,axis=0,keepdims=True))
    dc = d-np.mean(d,axis=0,keepdims=True)
    uc = u-np.mean(u,axis=0,keepdims=True)
    Ucenter,Dcenter = mean_square(uc),mean_square(dc)
    tau = np.sqrt(U/D)
    tau_eq_mixture = np.sqrt(np.mean(eq_u)/np.mean(eq_d))
    tau_eq_fixed = eq_fixed['tau']
    return {'U':U, 'D':D, 'tau':float(tau),
            'tau_eq_fixed':float(tau_eq_fixed),
            'tau_ratio_fixed':float(tau/tau_eq_fixed),
            'tau_eq_sample_mixture':float(tau_eq_mixture),
            'tau_ratio_sample_mixture':float(tau/tau_eq_mixture),
            'normalized_tau':float(np.sqrt(2*np.mean(energy))*tau),
            'coherent_fraction':float(Umean/U),
            'centered_U':Ucenter, 'centered_D':Dcenter,
            'centered_tau':float(np.sqrt(Ucenter/Dcenter))}


def cross_matrix(g):
    # g=(sample, target, group, vector); target average before time average.
    return np.mean(np.einsum('tmac,tmbc->tmab',g,g.conj()),axis=(0,1))


def block_and_full(time,measure,u,d,eq,start,end,K):
    channels = [('total',None),('plus',1),('minus',-1)]
    def evaluate(mask):
        Emean=float(np.mean(measure[mask,5]))
        Hmean=float(np.mean(measure[mask,6]))
        fixed=predict(K,Emean,[1,0,0],H=Hmean)
        result = {'samples':int(np.sum(mask)),
                  'E':float(np.mean(measure[mask,0])),
                  'E_low':Emean, 'H_low':Hmean,
                  'Kr_fixed':fixed['Kr'],
                  'Kr_sample_mean':float(np.mean(eq['Kr'][mask])),
                  'injection':float(np.mean(measure[mask,2])),
                  'dissipation':float(np.mean(measure[mask,3]))}
        for ch,sign in channels:
            x = channel_metrics(u[mask], d[mask],eq[ch+'_U'][mask],
                                eq[ch+'_D'][mask],fixed['channels'][ch],
                                measure[mask,5],sign)
            result.update({ch+'_'+key:value for key,value in x.items()})
        return result
    mask = (time>=start)&(time<end)
    full = evaluate(mask)
    blocks = []
    block_errors = {}
    for count in (2,4,5,8,10,20):
        length=(end-start)/count
        rows=[]
        for bi in range(count):
            lo=start+bi*length
            hi=start+(bi+1)*length
            bm = (time>=lo)&(time<hi)
            if not np.any(bm):
                raise ValueError('empty temporal block; save diagnostics more frequently')
            row = evaluate(bm)
            row.update({'block_length':length,'nblocks':count,'start':float(lo),'end':float(hi)})
            blocks.append(row); rows.append(row)
        block_errors[str(count)]={
            k:float(np.std([r[k] for r in rows],ddof=1)/np.sqrt(len(rows)))
            for k in full if k != 'samples'
        }
    return full,blocks,block_errors


def per_run(path,start,end):
    z=np.load(path,allow_pickle=False)
    params=json.loads(str(z['parameters']))
    t=z['time']; m=z['measures']; u=z['uk']; d=z['duk']
    select=(t>=start)&(t<end)
    if not np.any(select):
        raise ValueError('no data in requested window: '+str(path))
    kf=params['kf']; n=params['n']; nu=params['nu']; K=kf-1
    names=['Kr']+[s+'_'+v for s in ('total','plus','minus') for v in ('U','D')]
    eq={name:np.full(len(t),np.nan) for name in names}
    for i in np.flatnonzero(select):
        pred=predict(K,float(m[i,5]),[1,0,0],H=float(m[i,6]))
        eq['Kr'][i]=pred['Kr']
        for s in ('total','plus','minus'):
            eq[s+'_U'][i]=pred['channels'][s]['u2']
            eq[s+'_D'][i]=pred['channels'][s]['d2']
    full,blocks,errors=block_and_full(t,m,u,d,eq,start,end,K)
    first=(t>=start)&(t<(start+end)/2)
    second=(t>=(start+end)/2)&(t<end)
    E1=float(np.mean(m[first,0])); E2=float(np.mean(m[second,0]))
    Elow1=float(np.mean(m[first,5])); Elow2=float(np.mean(m[second,5]))
    U1=mean_square(u[first]); U2=mean_square(u[second])
    edge_fraction=float(np.mean(m[select,7])/np.mean(m[select,0]))
    kmax=np.ceil(n/3)-1
    kmax_eta=float(kmax*(nu**3/full['dissipation'])**0.25)
    closed=(t>=start)&(t<=end)
    tclosed=t[closed]; mc=m[closed]
    eint=float(np.trapezoid(mc[:,2]-mc[:,3],tclosed))
    edelta=float(mc[-1,0]-mc[0,0])
    full.update({'energy_first_half':E1,'energy_second_half':E2,
                 'energy_half_drift_relative':(E2-E1)/((E1+E2)/2),
                 'low_energy_half_drift_relative':(Elow2-Elow1)/((Elow1+Elow2)/2),
                 'target_U_half_drift_relative':(U2-U1)/((U1+U2)/2),
                 'injection_over_dissipation':full['injection']/full['dissipation'],
                 'edge_energy_fraction':edge_fraction,'kmax_eta_inscribed':kmax_eta,
                 'integrated_energy_change':edelta,'integrated_injection_minus_dissipation':eint,
                 'integrated_energy_residual':edelta-eint,
                 'energy_budget_integration_start':float(tclosed[0]),
                 'energy_budget_integration_end':float(tclosed[-1]),
                 'max_divergence':float(np.max(m[select,8]))})
    clean={k:params.get(k) for k in ('n','kf','nu','amp','force','relative_phase',
                                     'phase_axis','shift','dt','steps','stride','seed')}
    result={'file':path.name,'parameters':clean,'window':[start,end],
            'K':K,'full':full,'block_standard_errors':errors}
    matrices=[]
    if z['groups'].size:
        g=z['groups'][select]
        visc=-nu*u[select,:,None,:]  # all three targets have |k|=1
        g=np.concatenate((g,visc),axis=2)
        rhs=g.sum(axis=2)
        recon=float(np.max(abs(rhs-d[select])))
        mats={}
        for name,sgn in [('total',None),('plus',1),('minus',-1)]:
            gg=g if sgn is None else (g+sgn*1j*np.cross(TARGETS[None,:,None,:],g))/2
            mat=cross_matrix(gg)
            samples=[]
            ts=t[select]
            for lo in np.arange(start,end,10):
                sel=(ts>=lo)&(ts<lo+10)
                samples.append(cross_matrix(gg[sel]))
            se=np.std(np.real(samples),axis=0,ddof=1)/np.sqrt(len(samples))
            sei=np.std(np.imag(samples),axis=0,ddof=1)/np.sqrt(len(samples))
            mats[name]={'labels':LABELS,'matrix':mat.real.tolist(),
                        'imaginary_matrix':mat.imag.tolist(),
                        'standard_error_10':se.tolist(),'imaginary_standard_error_10':sei.tolist(),
                        'sum':float(mat.real.sum()), 'diagonal_sum':float(np.trace(mat.real)),
                        'offdiagonal_sum':float(mat.real.sum()-np.trace(mat.real))}
            for i,a in enumerate(LABELS):
                for j,b in enumerate(LABELS):
                    matrices.append({'channel':name,'row':a,'column':b,
                                     'value':mat[i,j].real,'imaginary':mat[i,j].imag,
                                     'standard_error_10':se[i,j],
                                     'imaginary_standard_error_10':sei[i,j]})
        if recon>1e-10:
            raise ArithmeticError('group + viscosity does not reconstruct stored RHS')
        result['rhs_reconstruction_max_error']=recon
        result['rhs_cross']=mats
    signs=[]
    if z['sign_groups'].size:
        st=z['sign_times']; ss=(st>=start)&(st<end)
        # p sign then q sign; FH includes both forced/unforced orderings.
        sg=z['sign_groups'][ss,:,4].reshape(-1,3,4,3)
        matching=np.searchsorted(t,st[ss])
        if np.any(matching>=len(t)) or not np.allclose(t[matching],st[ss],rtol=0,atol=1e-10):
            raise ValueError('source-sign sample times do not match diagnostic samples')
        sign_reconstruction=float(np.max(abs(sg.sum(axis=2)-z['groups'][matching,:,4])))
        if sign_reconstruction>1e-10:
            raise ArithmeticError('source-sign terms do not reconstruct FH group')
        mats={}
        for name,sgn in [('total',None),('plus',1),('minus',-1)]:
            gg=sg if sgn is None else (sg+sgn*1j*np.cross(TARGETS[None,:,None,:],sg))/2
            mat=cross_matrix(gg); ts=st[ss]
            blockm=[cross_matrix(gg[(ts>=lo)&(ts<lo+10)]) for lo in np.arange(start,end,10)]
            se=np.std(np.real(blockm),axis=0,ddof=1)/np.sqrt(len(blockm))
            sei=np.std(np.imag(blockm),axis=0,ddof=1)/np.sqrt(len(blockm))
            mats[name]={'labels':SIGN_LABELS,'matrix':mat.real.tolist(),
                        'imaginary_matrix':mat.imag.tolist(),
                        'standard_error_10':se.tolist(),'imaginary_standard_error_10':sei.tolist(),
                        'sum':float(mat.real.sum()),'diagonal_sum':float(np.trace(mat.real)),
                        'offdiagonal_sum':float(mat.real.sum()-np.trace(mat.real))}
            for i,a in enumerate(SIGN_LABELS):
                for j,b in enumerate(SIGN_LABELS):
                    signs.append({'channel':name,'row':a,'column':b,
                                  'value':mat[i,j].real,'imaginary':mat[i,j].imag,
                                  'standard_error_10':se[i,j],
                                  'imaginary_standard_error_10':sei[i,j]})
        result['FH_source_sign_cross']=mats
        result['FH_source_sign_samples']=int(np.sum(ss))
        result['FH_source_sign_reconstruction_max_error']=sign_reconstruction
    sample_rows=[]
    for i in np.flatnonzero(select):
        row={'time':float(t[i]),'E_low':float(m[i,5]),'H_low':float(m[i,6])}
        row.update({k:float(v[i]) for k,v in eq.items()})
        sample_rows.append(row)
    return result,blocks,matrices,signs,sample_rows


def write_csv(path,rows):
    if not rows:
        return
    with path.open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('runs',nargs='+',type=Path)
    p.add_argument('--start',type=float,default=40.)
    p.add_argument('--end',type=float,default=80.)
    p.add_argument('--output-dir',type=Path,required=True)
    a=p.parse_args()
    a.output_dir.mkdir(parents=True,exist_ok=False)
    results=[]; blocks=[]; matrices=[]; signs=[]; sample=[]; summaries=[]
    for path in a.runs:
        result,b,m,s,raw=per_run(path,a.start,a.end)
        results.append(result)
        for source,destination in ((b,blocks),(m,matrices),(s,signs),(raw,sample)):
            destination.extend([{'run':path.name,**x} for x in source])
        sm={'run':path.name,**result['parameters'],**result['full']}
        for count, vals in result['block_standard_errors'].items():
            sm.update({k+'_se_nblocks_'+count:v for k,v in vals.items()})
        summaries.append(sm)
        print(json.dumps({'run':path.name,**result['full']},sort_keys=True),flush=True)
    (a.output_dir/'results.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
    write_csv(a.output_dir/'summary.csv',summaries)
    write_csv(a.output_dir/'blocks.csv',blocks)
    write_csv(a.output_dir/'rhs_cross.csv',matrices)
    write_csv(a.output_dir/'FH_source_cross.csv',signs)
    write_csv(a.output_dir/'sample_equilibrium.csv',sample)


if __name__ == '__main__':
    main()
