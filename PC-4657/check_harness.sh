#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
exec > check_output.txt 2>&1
if [[ -n "${PYTHON:-}" ]]; then
  PYTHON_BIN="$PYTHON"
elif [[ -n "${PYTHON3:-}" ]]; then
  PYTHON_BIN="$PYTHON3"
else
  PYTHON_BIN="$(command -v python3 || command -v python || true)"
fi
if [[ -z "$PYTHON_BIN" ]]; then
  echo 'No Python interpreter found; set PYTHON or PYTHON3.' >&2
  exit 127
fi
printf '%s\n' 'PC-4657 reproducibility harness'
printf 'UTC %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
printf 'Python interpreter %s\n' "$(basename "$PYTHON_BIN")"
printf '%s\n' 'Environment:'
"$PYTHON_BIN" - <<'PY'
import sys, numpy, scipy, mpmath, sympy
try:
 import shapely
 print('python',sys.version.replace('\n',' '),'numpy',numpy.__version__,'scipy',scipy.__version__,'shapely',shapely.__version__,'mpmath',mpmath.__version__,'sympy',sympy.__version__)
except Exception as e:
 print('python',sys.version.replace('\n',' '),'numpy',numpy.__version__,'scipy',scipy.__version__,'shapely_error',e)
PY
run_logarea_checks() {
  printf '%s\n' 'Deterministic singleton gap, log-area proof and TV certificate:'
  PYTHONPATH=src "$PYTHON_BIN" src/certify_marked_tv_taylor.py --out results/check_marked_tv_taylor.json
  PYTHONPATH=src "$PYTHON_BIN" src/certify_log_area.py --gap results/check_marked_tv_taylor.json --out results/check_log_area_certificate.json
  PYTHONPATH=src "$PYTHON_BIN" src/verify_log_area.py --out results/check_log_area_independent.json
  "$PYTHON_BIN" - <<'PY'
import json
c=json.load(open('results/check_log_area_certificate.json'))
v=json.load(open('results/check_log_area_independent.json'))['quadrature']
p=json.load(open('data/log_area/parent_log_area_verified.json'))
assert c['combined_tv_lower_interval'][0] > .295
assert c['fixed_Z_1_bound_interval'][0] > .05376954
assert abs(v['variance_log_X']-p['var_log_area']) < 1e-10
assert abs(v['tv_lower_integral']-p['tv_lower']) < 1e-10
assert abs(v['tv_upper_integral']-p['tv_upper']) < 1e-10
assert abs(v['unconditional_singleton_variance_bound']-p['singleton_unconditional']) < 1e-10
print('deterministic log-area and scalar-TV checks: PASS')
PY
}
if [[ "${CHECK_MODE:-full}" == logarea ]]; then
  printf '%s\n' 'CHECK_MODE=logarea: deterministic checks only; historical simulation and LP outputs are reused.'
  run_logarea_checks
  sha256sum src/certify_log_area.py src/verify_log_area.py README.md submission/solution.md
  exit 0
fi
printf '%s\n' 'Compile:'
PYTHONPATH=src "$PYTHON_BIN" -m py_compile src/*.py
if [[ "${SKIP_LP:-0}" == 1 ]]; then
  printf '%s\n' 'SKIP_LP=1: reusing the recorded independent verifier and collective LP outputs; no LP is run.'
else
  printf '%s\n' 'Independent verifier:'
  PYTHONPATH=src "$PYTHON_BIN" src/independent_verify.py --out results/check_independent_verify.json
fi
printf '%s\n' 'Fixed-dimensional interval formulas and independent geometric checks:'
PYTHONPATH=src "$PYTHON_BIN" src/dimensions.py --out results/check_dimensions.json
PYTHONPATH=src "$PYTHON_BIN" src/verify_dimensions.py --reference results/check_dimensions.json --out results/check_dimensions_independent.json
PYTHONPATH=src "$PYTHON_BIN" src/certify_marked_tv_taylor.py --out results/check_marked_tv_taylor.json
PYTHONPATH=src "$PYTHON_BIN" src/verify_marked_tv_derivatives.py --out results/check_marked_tv_derivatives.json
run_logarea_checks
printf '%s\n' 'Jacobian audit:'
PYTHONPATH=src "$PYTHON_BIN" src/angle_density.py --out results/check_angle_density.json
printf '%s\n' 'Analytic isolation and independent angular verification:'
PYTHONPATH=src "$PYTHON_BIN" src/shape_isolation.py --out results/check_shape_isolation.json
PYTHONPATH=src "$PYTHON_BIN" src/verify_shape_isolation.py --out results/check_shape_isolation_independent.json
printf '%s\n' 'Exact singleton law and independent conditional Delaunay enumeration:'
PYTHONPATH=src "$PYTHON_BIN" src/lune_singleton.py --out results/check_lune_singleton.json
PYTHONPATH=src "$PYTHON_BIN" src/verify_lune_geometry.py --trials 1500 --seed 46570202 --out results/check_lune_geometry.json
PYTHONPATH=src "$PYTHON_BIN" src/compare_lune_baseline.py --prediction results/check_lune_singleton.json --out results/check_lune_baseline.json
printf '%s\n' 'Uniform state and uniform-start measures with independent quadrature:'
PYTHONPATH=src "$PYTHON_BIN" src/compare_sampling_laws.py --out results/check_sampling_laws.json
PYTHONPATH=src "$PYTHON_BIN" src/verify_sampling_laws.py --reference results/check_sampling_laws.json --out results/check_sampling_laws_independent.json
printf '%s\n' 'Six-point outward-rounded interval certificate:'
PYTHONPATH=src "$PYTHON_BIN" src/interval_geometry.py --out results/check_interval_geometry.json
printf '%s\n' 'Protected geometric replay:'
PYTHONPATH=src "$PYTHON_BIN" src/geometric_family.py --trials 100 --eta 0.001 --out data/check_motif
printf '%s\n' 'Single-tracer smoke baseline:'
PYTHONPATH=src "$PYTHON_BIN" src/run_baseline.py --M 32 --samples 2 --starts 20000 --validation-samples 1 --out data/check_baseline
if [[ "${SKIP_LP:-0}" != 1 ]]; then
  printf '%s\n' 'Collective LP smoke replay:'
  PYTHONPATH=src "$PYTHON_BIN" src/run_multibody.py --M 9 --samples 1 --starts 200 --n 2 --out data/check_multibody
fi
printf '%s\n' 'Assertions:'
PYTHONPATH=src "$PYTHON_BIN" - <<'PY'
import csv, json, math, os
from geometric_family import motif
iv=json.load(open('results/check_independent_verify.json'))
assert iv['summary']['max_layer_area_diff'] < 1e-12
assert iv['summary']['max_layer_l1'] < 1e-12
assert iv['simplex_assignment']['centroid_vs_index_mismatches'] == 0
ad=json.load(open('results/check_angle_density.json'))
assert ad['max_relative_error'] < 1e-8
mo=json.load(open('data/check_motif/motif.json'))
assert abs(mo['ratio_reference']-2.385640646055102) < 1e-12
assert [x['protected']['candidate_count'] for x in mo['reference']] == [4,1]
assert mo['variance_certificate']['certified'] is True
assert 'q_A*q_B' in mo['variance_bound_symbolic']
for a in (.5,1,2):
    scaled=motif(a=a,h=.8*a)
    assert abs(scaled['ratio']-mo['ratio_reference']) < 1e-12
    assert abs(scaled['root_radius']-2*a/math.sqrt(3)) < 1e-12
cert=json.load(open('results/check_interval_geometry.json'))
assert cert['A']['accepted']==[[0,1,2]] and len(cert['B']['accepted'])==4
assert cert['claimed_ratio_lower']==2.38 and cert['variance_lower']>=3.9e-151
assert cert['exact_R_variance_lower']>=5.3e-126
shape=json.load(open('results/check_shape_isolation.json'))
cross=json.load(open('results/check_shape_isolation_independent.json'))
assert shape['C_interval'][0] > .02647 and abs(cross['C_direct']-shape['C_interval'][0]) < 1e-12
assert all(row['variance_bound'][0] > float(row['rounded_down_claim']) for row in shape['rho_1_radius_bands'])
lune=json.load(open('results/check_lune_singleton.json'))
lg=json.load(open('results/check_lune_geometry.json'))
lb=json.load(open('results/check_lune_baseline.json'))
assert lune['rho1_density_mode_bound_interval'][0] > .0154
assert lune['unconditional_variance_bound_interval'][0] > .01118
assert [r['bound_interval'][0] > v for r,v in zip(lune['rho1_radius_bands'],(.01542,.01534,.01521))] == [True]*3
assert abs(lune['unconditional_singleton_fraction_shape_quadrature']-.52616075435)<1e-9
assert all(x['equivalence_mismatches']==0 for x in lg['cases'])
assert lb['states']==777 and lb['singletons']==425
sampling=json.load(open('results/check_sampling_laws.json'))
cross_sampling=json.load(open('results/check_sampling_laws_independent.json'))
assert abs(sampling['uniform_start_singleton_probability_quadrature']-.239793588639)<1e-10
assert abs(sampling['equal_disorder_mean_start_fraction']-.245747482583)<1e-10
assert sampling['kappa_closed_lower_interval'][0]>.02108
assert sampling['TV_lower_at_rho_pi_R2_1_interval'][0]>.01230
assert abs(cross_sampling['start_probability']-sampling['uniform_start_singleton_probability_quadrature'])<1e-10
dim=json.load(open('results/check_dimensions.json'))['dimensions']
dim_verify=json.load(open('results/check_dimensions_independent.json'))
assert abs(dim['2']['log_variance_coefficient'][0]-.02647073382536)<1e-12
assert dim['2']['tv_coefficient'][0]>.033407
assert dim['2']['planar_lune_mode_tv_lower'][0]>.01949
assert all(v['shape_variance'][0]>0 for v in dim.values())
assert max(max(v['abs_deviation_in_se']) for v in dim_verify['dimensions'])<8
assert json.load(open('results/check_marked_tv_taylor.json'))['interval'][0]>.28609
assert json.load(open('results/check_marked_tv_derivatives.json'))['result']=='pass'
sa=json.load(open('data/check_baseline/samples.json'))
assert max(abs(x['area_error']) for x in sa) < 1e-12
assert not json.load(open('data/check_baseline/failures.json'))
assert not json.load(open('data/check_multibody/failures.json'))
print(json.dumps({'reproducibility_harness':'pass','lp_execution':'skipped; recorded evidence reused' if os.environ.get('SKIP_LP')=='1' else 'run','layer_max_diff':iv['summary']['max_layer_area_diff'],'jacobian_max_rel_error':ad['max_relative_error'],'motif_ratio':mo['ratio_reference'],'shape_C_lower':shape['C_interval'][0],'baseline_max_area_error':max(abs(x['area_error']) for x in sa)},sort_keys=True))
PY
printf '%s\n' 'Hashes:'
sha256sum src/*.py README.md submission/solution.md submission/general_dimensions.md results/independent_verify.json results/angle_density.json results/results_tables.md

