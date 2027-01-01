#!/usr/bin/env python3
"""Analyze paired block output from mc; no hidden paths or input data."""
import argparse
from pathlib import Path
import numpy as np
from scipy.special import j1


def read(prefix, name):
    return np.atleast_1d(np.genfromtxt(f"{prefix}_{name}.csv", delimiter=",", names=True))


def sem(x):
    x = np.asarray(x)
    return float(np.std(x, ddof=1) / np.sqrt(x.size)) if x.size > 1 else float('nan')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gamma', type=float, required=True)
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--g36-reference', action='store_true')
    ap.add_argument('prefix', nargs='+')
    args = ap.parse_args()
    energy = [read(p, 'energy') for p in args.prefix]
    gs = [read(p, 'g') for p in args.prefix]
    ss = [read(p, 'sk') for p in args.prefix]
    joints = [read(p, 'joint') for p in args.prefix]
    uth = np.concatenate([x['thermal_corrected'] for x in energy])
    ep = np.concatenate([x['e_per_particle'] for x in energy])
    chain_means = np.array([x['thermal_corrected'].mean() for x in energy])
    paired_blocks = np.concatenate([(x['thermal_corrected'][:len(x)//2*2:2]
                                      + x['thermal_corrected'][1:len(x)//2*2:2])/2
                                     for x in energy])
    print(f"Gamma={args.gamma:g} N={args.n} seeds={len(energy)} blocks={len(uth)}")
    print(f"E/N={ep.mean():.8f} +/- {sem(ep):.5f} (block SEM)")
    print(f"corrected Uth/NkT={uth.mean():.6f} +/- {sem(uth):.6f} (block SEM); "
          f"doubled-block SEM={sem(paired_blocks):.6f}; seed SEM={sem(chain_means):.6f}")
    print("chain means=" + ', '.join(f'{v:.6f}' for v in chain_means))
    for i, x in enumerate(energy):
        h = len(x)//2
        print(f"seed {i+1}: first half={x['thermal_corrected'][:h].mean():.6f}; "
              f"second half={x['thermal_corrected'][h:].mean():.6f}; "
              f"acceptance={x['acceptance'].mean():.4f}; "
              f"max absolute total-energy drift={np.max(np.abs(x['energy_drift'])):.3g}")

    ref_energy = {1.: 0.32, 5.: 0.61, 10.: 0.75, 30.: 1.01, 40.: 1.08}
    if args.n == 64 and args.gamma in ref_energy:
        print(f"Gann Table II rounded 0.01 reference={ref_energy[args.gamma]:.2f}; "
              f"delta={uth.mean()-ref_energy[args.gamma]:+.6f}")
    if args.g36_reference:
        if args.gamma != 36 or args.n != 100:
            raise ValueError('g36 source points are for Gamma=36, N=100')
        reference = np.genfromtxt(Path(__file__).with_name('gann_table_vi_g36.csv'),
                                  delimiter=',', names=True)
        curves = []
        for x in gs:
            bins = np.unique(x['bin']); blocks = np.unique(x['block'])
            curve = np.array([x['g'][x['bin'] == b].mean() for b in bins])
            # Each block has the same bins, so pick the first block for centers.
            xx = x[x['block'] == blocks[0]]
            radius = (xx['r_low'] + xx['r_high'])/2
            curves.append(np.interp(reference['radius'], radius, curve))
        pred = np.mean(curves, axis=0)
        diff = pred-reference['g']
        print(f"Gann Table VI g(36): {len(diff)} tabulated points, r/a 1.11–3.91; "
              f"RMSE={np.sqrt(np.mean(diff**2)):.5f}, max abs error={np.max(np.abs(diff)):.5f}")
        for r in (1.51, 1.74, 2.60, 3.51):
            i = int(np.argmin(abs(reference['radius']-r)))
            print(f"  r={reference['radius'][i]:.2f} source={reference['g'][i]:.3f} MC={pred[i]:.4f}")

        reference_s = np.genfromtxt(Path(__file__).with_name('gann_table_vii_s36.csv'),
                                    delimiter=',', names=True)
        # Group vector S at each distinct reciprocal vector and then include
        # vectors within a fixed-width shell around each tabulated wavenumber.
        # The source may employ a different binning convention; the two are
        # not claimed to be exactly matched, especially around a sharp peak.
        k=ss[0][ss[0]['block'] == 0]['k']
        pred_s = []
        selected = []
        for target, published in zip(reference_s['k'], reference_s['S']):
            vals=[]
            for data in ss:
                blocks=np.unique(data['block'])
                v=np.array([data['S'][data['block'] == block] for block in blocks]).mean(axis=0)
                vals.append(v)
            mask=np.abs(k-target)<=0.04
            if mask.sum():
                selected.append((target,published,k[mask].mean(),np.mean(np.array(vals)[:,mask]),mask.sum()))
                pred_s.append(selected[-1][3]-published)
        print(f"Gann Table VII S(36): {len(selected)}/{len(reference_s)} points with "
              f"|k-k_source|<=0.04; shell RMSE={np.sqrt(np.mean(np.array(pred_s)**2)):.5f}")
        for t in (2.55, 3.52, 3.78, 4.38):
            matches=[v for v in selected if abs(v[0]-t)<1e-7]
            if matches:
                target,pub,kmean,value,nvec=matches[0]
                print(f"  k source={target:.2f}, shell mean k={kmean:.4f}, "
                      f"source S={pub:.3f}, MC={value:.4f}, unique half-plane vectors={nvec}")

    max_pair_error = max(np.max(np.abs(j['S_density'] - j['S_pairs'])) for j in joints)
    print(f"max S-density vs direct-pair identity error={max_pair_error:.3g}")
    # Check histogram-to-J0 transform against a second calculation on each
    # configuration. No g=0 logarithm is formed. The integration assumes a
    # piecewise constant g within each bin and retains only the sampled disk.
    all_disk_errors=[]; all_trunc_diff=[]
    n = 1/np.pi
    for g, joint in zip(gs, joints):
        for row in joint:
            h = g[g['block'] == row['block']]
            k = row['k']; r0, r1 = h['r_low'], h['r_high']
            integral = (2*np.pi*n/k)*np.sum(h['g']*(r1*j1(k*r1)-r0*j1(k*r0)))
            all_disk_errors.append(integral-row['disk_J0_pairs'])
            R = r1[-1]
            s_trunc = 1 + integral - 2*np.pi*n*R*j1(k*R)/k
            all_trunc_diff.append(s_trunc-row['S_density'])
    print(f"max histogram vs direct J0 disk-pair error={np.max(np.abs(all_disk_errors)):.5g}")
    print(f"disk-truncated isotropic S(k) minus measured vector S(k): "
          f"range [{np.min(all_trunc_diff):.5f}, {np.max(all_trunc_diff):.5f}]; "
          "includes missing tail and finite-cell anisotropy")


if __name__ == '__main__':
    main()
