#!/usr/bin/env python3
"""Compatibility replay entry point for the standalone PC-4766 package.

The historical coordinator replay script imported a private replay7 harness. This
local entry point keeps the same purpose while using only relative paths and
standard subprocesses. It verifies deterministic CSV replay, independent scans,
the latitude test, all representative choices, and the committed C++ histogram.
"""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,cwd=ROOT):
 return subprocess.run(cmd,cwd=cwd,check=True,text=True,capture_output=True)
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--revision',default='local'); ap.add_argument('--published-tree',type=Path,default=None); args=ap.parse_args()
 sub=ROOT/'submission'; result_before=json.loads((sub/'results.json').read_text())
 run(['python3','submission/reproduce.py','--mc64','0','--mc141','0','--uncertainty-draws','2000'])
 result_after=json.loads((sub/'results.json').read_text())
 for x in (result_before,result_after): x.pop('generated_utc',None);x.pop('runtime_seconds',None)
 if result_before!=result_after: raise SystemExit('deterministic results changed')
 scan=json.loads(run(['python3','submission/verification/independent_scan_check.py']).stdout)
 if [scan[k]['max_count'] for k in ('baseline','current')] != [25,46]: raise SystemExit('simplified scan mismatch')
 audit_cmd=['python3','submission/verification/astropy_coordinate_audit.py']
 audit_root=ROOT/'work_galstreams/galstreams-6a304c05bea7f774390a11082ea127719e99b70a/galstreams'
 if audit_root.exists(): audit_cmd += ['--galstreams-root',str(audit_root)]
 with tempfile.TemporaryDirectory() as td:
  audit_path=Path(td)/'rotation.json'
  run(audit_cmd+['--out',str(audit_path)])
  audit=json.loads(audit_path.read_text())
 expected_audit=json.loads((sub/'verification/astropy_coordinate_audit.json').read_text())
 for section in ['baseline','current','sagittarius','R_z_sensitivity']:
  if audit[section]!=expected_audit[section]: raise SystemExit('coordinate mismatch in '+section)
 if audit['baseline']['astropy_stats']['scan_max'] != 25 or audit['current']['astropy_stats']['fixed_count'] != 32 or audit['current']['astropy_stats']['scan_max'] != 47: raise SystemExit('Astropy geometry audit mismatch')
 run(['python3','submission/verification/independent_bound_check.py'])
 run(['python3','submission/verification/counterexample_nonidentical.py'])
 run(['python3','submission/verification/conditional_longitude.py'])
 run(['python3','-B','submission/verification/check_representatives.py'])
 with tempfile.TemporaryDirectory() as td:
  exe=Path(td)/'calibrate';run(['g++','-O3','-std=c++17','-o',str(exe),'submission/verification/scan_mc.cpp'])
  got=run([str(exe),'2000']).stdout.encode(); expected=(sub/'verification/scan_mc_2000.jsonl').read_bytes()
  if got!=expected: raise SystemExit('C++ histogram mismatch')
  summary=json.loads((sub/'verification/scan_mc_summary.json').read_text())
  lines=[json.loads(x) for x in got.decode().splitlines()]
  for line,ref in zip(lines,summary['groups']):
   if line['histogram']!=ref['histogram']:raise SystemExit('histogram contents mismatch')
 print(json.dumps({'revision':args.revision,'deterministic_results':True,'independent_scan':[scan[k]['max_count'] for k in ('baseline','current')],'astropy_geometry':[audit['baseline']['astropy_stats']['scan_max'],audit['current']['astropy_stats']['scan_max']],'cxx_reps':2000,'conditional_replay':True,'representative_replay':True},indent=2))
if __name__=='__main__':main()
