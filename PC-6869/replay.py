#!/usr/bin/env python3
"""Rebuild the checks from a temporary clean git archive of HEAD."""
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory(prefix='pc6869-archive-') as temp:
    archive = subprocess.check_output(['git', 'archive', 'HEAD'])
    subprocess.run(['tar', '-x', '-C', temp], input=archive, check=True)
    root = Path(temp)
    output = []
    for script in ('check.py', 'independent.py', 'coverage.py'):
        result = subprocess.run([sys.executable, '-B', 'submission/' + script],
                                cwd=root, capture_output=True, check=True)
        output.append(result.stdout)
        print(script, 'PASS', len(result.stdout), 'bytes')
    expected = (root / 'check_output.txt').read_bytes()
    if b''.join(output) != expected:
        raise SystemExit('Archive output differs from check_output.txt')
    print('PASS archive output matches check_output.txt:', len(expected), 'bytes')
    print('commit', subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())
