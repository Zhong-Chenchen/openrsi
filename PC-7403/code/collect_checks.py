#!/usr/bin/env python3
"""Collect the complete captured local check outputs without rerunning simulations."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
checks = [
    ('Original 2031bd1 local checks', 'baseline_check_output_2031bd1.txt'),
    ('python code/verify.py (baseline replay)', 'round6_baseline_verify.txt'),
    ('python code/restart_experiment.py (baseline CSV replay)', 'round6_baseline_restart.txt'),
    ('python code/reproduce_runs.py --audit', 'round6_baseline_audit.txt'),
    ('python code/verify_coupling.py', 'round6_coupling_check.txt'),
    ('python code/check_stiffness.py', 'round6_stiffness_check.txt'),
    ('python code/coupled_restart.py (40 production runs)', 'round6_coupled_run.txt'),
    ('python code/coupled_restart.py --audit', 'round6_coupled_audit.txt'),
    ('python code/crosscheck_results.py', 'round6_crosscheck.txt'),
    ('python code/two_particle_spectral.py', 'two_particle_spectral.txt'),
    ('python code/verify_speed.py', 'round6_speed_check.txt'),
    ('python code/plot_coupled.py', 'round6_plot.txt'),
    ('python code/check_submission.py', 'round6_form_check.txt'),
    ('python code/check_duplicates.py --online', 'round6_dedup_online.txt'),
]
parts = ['Physics Commons PC-7403: no checking program for this problem.\n'
         'The following are complete local outputs, not an expert or formal-proof verdict.\n'
         'The 40 per-trajectory commands and solver logs are additionally retained in results/coupled/.\n']
for command, filename in checks:
    output = (root/'results'/filename).read_text()
    parts.append(f'\nCommand: {command}\n{output.rstrip()}\n')
(root/'check_output.txt').write_text(''.join(parts))
print(f'PASS collected {len(checks)} captured check and production outputs')
