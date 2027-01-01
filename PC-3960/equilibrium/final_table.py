#!/usr/bin/env python3
"""Format recorded analysis results; no simulation or external access."""
import json
from pathlib import Path

files=[Path('equilibrium/analysis-final-v1/results.json'),
       Path('equilibrium/analysis-continuation-final/results.json')]
results=sum((json.loads(p.read_text()) for p in files),[])
boundary={}
for filename in ('stationarity_audit.jsonl','stationarity-n40.jsonl',
                 'stationarity-continuation.jsonl'):
    for line in Path('equilibrium',filename).read_text().splitlines():
        row=json.loads(line)
        boundary[row['file']]=row['boundary_over_D']

def label(r):
    p=r['parameters']; s=p['force']
    if 'mixedphase' in r['file']:
        s+=' phase'
    return f"{s}, kf={p['kf']}, N={p['n']}, {r['window'][0]:g}–{r['window'][1]:g}"

print('# Finite-window summary')
print()
print('Values are exploratory single-trajectory diagnostics; see ANALYSIS.md and STATIONARITY.md for definitions and limitations.')
print()
print('| Case, time | τ_RHS | τ_eq fixed | τ_RHS/τ_eq | k√(2E_low)τ | coherent fraction | centered τ |')
print('|---|---:|---:|---:|---:|---:|---:|')
for r in results:
    q=r['full']
    print(f"| {label(r)} | {q['total_tau']:.3f} | {q['total_tau_eq_fixed']:.3f} | {q['total_tau_ratio_fixed']:.3f} | {q['total_normalized_tau']:.3f} | {q['total_coherent_fraction']:.3f} | {q['total_centered_tau']:.3f} |")
print()
print('Standard errors below are block-to-block sample standard deviations divided by the square root of the number of blocks. Blocks are serially correlated; these values are not validated confidence intervals. The energy and target-U changes compare the second half with the first, divided by their mean.')
print()
print('| Case, time | SE ratio: 4 blocks | 5 blocks | 10 blocks | 20 blocks | kmax η | edge/E | ΔE_low | ΔU | B/D |')
print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for r in results:
    q=r['full']; se=r['block_standard_errors']
    values=[se[n]['total_tau_ratio_fixed'] for n in ('4','5','10','20')]
    print(f"| {label(r)} | {values[0]:.3f} | {values[1]:.3f} | {values[2]:.3f} | {values[3]:.3f} | {q['kmax_eta_inscribed']:.3f} | {q['edge_energy_fraction']:.4f} | {q['low_energy_half_drift_relative']:.3f} | {q['target_U_half_drift_relative']:.3f} | {boundary[r['file']]:.3f} |")
print()
print('For the first window, four blocks have length 10; for the 80–200 continuation they have length 30. B/D is a closed-window quadrature check, whereas the main τ uses half-open samples. N40 entries use the corrected integer wavenumber grid. All ratios and drift values are dimensionless.')
