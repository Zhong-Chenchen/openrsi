"""Reconstruct PRE Fig. 11 and the length, time and energy conventions."""
import argparse
import json
from math import pi, sqrt
from pathlib import Path
import re
import subprocess

import numpy as np

from read_msd import D, ROOT, TAU, verified_file


def pre_defects(path):
    # Join lines for the filled (0.5%) series. The right endpoints of the guides
    # are clipped at x=556.289 and are not measured vertices. Drop them.
    raw = subprocess.check_output(['qpdf','--show-object=112','--filtered-stream-data',str(path)])
    segments = re.findall(rb'556\.289 [\d.]+ m\n((?:[\d.]+ [\d.]+ l\n){19,})S',raw)
    lines = [np.array([row.split()[:2] for row in seg.splitlines()],float) for seg in segments[:3]]
    assert len(lines)==3 and all(len(seg)==20 for seg in lines)
    x = lines[0][:,0]
    assert np.all(np.diff(x)<0) and all(np.allclose(x,z[:,0]) for z in lines)
    gamma_inv = .011 + .004*(x-346.889)/(533.01-346.889)
    # y-axis 0 through 0.03. Circle, triangle, square line order.
    y = np.column_stack([line[:,1] for line in lines])
    density = (y-586.699)*.03/(733.725-586.699)
    assert np.all((density>0)&(density<.03))
    return np.column_stack([gamma_inv,density])[::-1]


def units():
    # Centre field average, thesis Fig. 2.10. A scale for the figures,
    # not a claim about the exact density of a particular measurement.
    ell = 13.46
    a = ell / sqrt(pi)
    b = ell * sqrt(2 / sqrt(3))
    diam = D / ell
    return dict(d_um=D, D_um2_s=0.0295, tau_B_s=TAU,
                record_2p7h_tau=2.7*3600/TAU, record_10000s_tau=10000/TAU,
                rho_inv_sqrt_um=ell, a_um=a, triangular_spacing_um=b,
                field_of_view_number_estimate=1158*865/ell**2,
                d_over_a=D/a, d_over_ell=diam, d_over_b=D/b,
                prl_cutoffs_over_ell=[8*diam,24*diam],
                prl_cutoffs_over_b=[8*D/b,24*D/b],
                thesis_cutoffs_over_d=[2/diam,14/diam],
                gamma_exp=[1/ig for ig in (.0117,.0143,.0154)],
                gamma_mc=[1/ig for ig in (.01429,.01471,.01563)],
                thermal_pair_energy_at_b_over_gamma=(a/b)**3,
                pre_mc_cutoff_over_ell=10/sqrt(pi),
                pre_mc_box_size_over_ell=sqrt(16000),
                pre_mc_pins=round(.005*16000), pre_mc_sweeps_per_tau=36,
                pre_mc_equilibration_tau=500000/36, pre_mc_record_tau=100000/36,
                pre_initial_area_fraction_if_minimum_a=pi*(a/2)**2/ell**2,
                nearest_particle_distance_if_literal_0p25_percent_over_a=sqrt(.0025/.25),
                jump_rms_over_ell_one_dilute_sweep=diam/6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path,default=ROOT/'.private/sources')
    parser.add_argument('--out',type=Path,default=ROOT/'results')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    info = units()
    (args.out/'units.json').write_text(json.dumps(info,indent=2)+'\n')
    print(json.dumps(info, indent=2))
    defects = pre_defects(verified_file(args.sources,'pre.pdf'))
    np.savetxt(args.out/'pre_11.csv',defects,fmt='%.9f',delimiter=',',comments='',
               header='inv_gamma,single_particle_fraction,isolated_particle_fraction,bound_particle_fraction')
    print('PRE 11 vertices',len(defects))
    for target in (70,75,85,90):
        print(target,defects[np.argmin(abs(1/defects[:,0]-target))])


if __name__=='__main__':
    main()
