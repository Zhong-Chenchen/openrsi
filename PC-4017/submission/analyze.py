#!/usr/bin/env python3
"""Recover filled markers from published Fig. 5 and analyze their coordinates."""
from pathlib import Path
import re
import numpy as np
from scipy import stats

text = Path(__file__).with_name('f5.eps').read_text()
red = text.split(' 255 0 0 C\n1021 2059 M B', 1)[1].split(' 0 0 0 C', 1)[0]
blue = text.split(' 0 0 255 C\n1240 -619 m B', 1)[1].split('stroke\ngrestore', 1)[0]

def points(section):
    out = []
    for polygon in section.split('CF M')[:-1]:
        coords = [(int(a), int(b)) for a, b in re.findall(r'(\d+) (\d+) L', polygon)]
        if not coords:
            raise ValueError('marker without absolute polygon coordinates')
        x, y = np.array(coords).mean(axis=0)  # use bounds instead, to avoid vertex-density bias
        x = (min(a for a, b in coords) + max(a for a, b in coords)) / 2
        y = (min(b for a, b in coords) + max(b for a, b in coords)) / 2
        out.append((-1.95 + (x-328)*1.2/1933, -2.25 + (y-306)*1.2/1955))
    return np.array(out)

R, A = points(red), points(blue)
assert len(R) == 13 and len(A) == 18, (len(R), len(A))
print('Figure 5 vector calibration: x= -1.95 + (X-328)*1.2/1933; y= -2.25 + (Y-306)*1.2/1955')
for group, arr in [('RGB', R), ('AGB', A)]:
    print('\n' + group + ' filled detections (O/H, Na/H)')
    for i, (x,y) in enumerate(arr, 1):
        print(f'{i:2} {x:.5f} {y:.5f}')
print('\nOne additional open RGB square at X=554, Y=1829 is an oxygen upper limit, excluded throughout.')

def fit(a, r):
    d = np.concatenate([a,r])
    g = np.r_[np.ones(len(a)), np.zeros(len(r))]
    design = np.column_stack((np.ones(len(d)), d[:,0]+1.2, g))
    beta, _, rank, _ = np.linalg.lstsq(design, d[:,1], rcond=None)
    if rank < 3: return np.nan, np.nan, np.nan
    residual = d[:,1] - design @ beta
    variance = residual @ residual / (len(d)-3)
    se = np.sqrt(variance * np.linalg.inv(design.T @ design)[2,2])
    return beta[2], se, beta[1]

print('\nO threshold  n_AGB n_RGB raw_mean_difference adjusted_difference O_slope adjusted_SE')
for cut in [-1.50, -1.40, -1.30, -1.20, -1.10]:
    a = A[A[:,0]>cut]; r = R[R[:,0]>cut]
    if len(a) < 3 or len(r) < 3: continue
    b,se,slope=fit(a,r)
    print(f'{cut:6.2f} {len(a):5} {len(r):5} {a[:,1].mean()-r[:,1].mean():+.5f} {b:+.5f} {slope:+.5f} {se:.5f}')

a=A[A[:,0]>-1.4]; r=R[R[:,0]>-1.4]
b,se,slope=fit(a,r)
critical=stats.t.ppf(.975,len(a)+len(r)-3)
print(f'\nPrimary conditional OLS: coefficient={b:+.5f}, residual SE={se:.5f}, 95% t interval=({b-critical*se:+.5f}, {b+critical*se:+.5f}), df={len(a)+len(r)-3}')
loo = [fit(np.delete(a,i,axis=0),r)[0] for i in range(len(a))]+[fit(a,np.delete(r,i,axis=0))[0] for i in range(len(r))]
print(f'Leave-one-out adjusted difference range: [{min(loo):+.5f}, {max(loo):+.5f}]')
rng=np.random.default_rng(4017)
boot=[]
for _ in range(20000):
    value=fit(a[rng.integers(len(a),size=len(a))],r[rng.integers(len(r),size=len(r))])[0]
    if np.isfinite(value): boot.append(value)
print('Stratified star bootstrap 20000 draws, percentile interval:', ' '.join(f'{v:+.5f}' for v in np.quantile(boot,[.025,.5,.975])))
print(f'Constant differential correction to cancel fitted AGB-RGB coefficient: {-b:+.5f} dex')
print('All uncertainty intervals describe sampling under the stated model; they omit systematic abundance errors and coordinate digitization.')

combined=np.concatenate([a,r])
g=np.r_[np.ones(len(a)), np.zeros(len(r))]
x=combined[:,0]+1.2
X=np.column_stack((np.ones(len(x)),x,g,x*g))
beta,_,_,_=np.linalg.lstsq(X,combined[:,1],rcond=None)
res=combined[:,1]-X@beta
cov=(res@res/(len(x)-4))*np.linalg.inv(X.T@X)
se_interaction=np.sqrt(cov[3,3])
print(f'Interaction model at O/H=-1.2: difference={beta[2]:+.5f}, RGB slope={beta[1]:+.5f}, AGB slope={beta[1]+beta[3]:+.5f}, slope difference={beta[3]:+.5f} +/- {se_interaction:.5f} SE')
print('Observed O ranges above -1.4:', f'AGB [{a[:,0].min():.5f}, {a[:,0].max():.5f}] RGB [{r[:,0].min():.5f}, {r[:,0].max():.5f}]')
print('Cut sensitivities: nearest distance to cut in dex among all detected markers')
for cut in [-1.50,-1.40,-1.30,-1.20,-1.10]:
    print(f'{cut:+.2f}: {min(abs(np.r_[A[:,0],R[:,0]]-cut)):.6f}')
print('For common group-constant corrected oxygen shift dO and sodium shift dNa, fixed membership gives coefficient beta_new = beta_old + dNa - slope*dO.')
for delta_o in [-.05,0,.05]:
    print(f'For differential oxygen correction {delta_o:+.2f} dex, required sodium correction {-b+slope*delta_o:+.5f} dex')
# Check the transformation by refitting after shifts while preserving membership.
shifted_a = a + np.array([.05, -b + slope*.05])
shifted_b, _, _ = fit(shifted_a, r)
assert abs(shifted_b) < 1e-12
print(f'Transformed-data refit at dO=+0.05 and cancelling dNa: {shifted_b:+.3e} dex')
