from datetime import datetime, timezone
from pathlib import Path
import shlex
import subprocess
import sys

if len(sys.argv)<3:
    raise SystemExit("run.py OUTPUT PROGRAM [ARG ...]")
output = Path(sys.argv[1])
command = sys.argv[2:]
stamp = datetime.now(timezone.utc).isoformat()
with Path('log.md').open('a') as log:
    display_command = shlex.join(command).replace(str(Path.home()), '~')
    print(f"\n- {stamp} — `{display_command}` → [{output}]({output})", file=log)
with output.open("wb") as record:
    rc = subprocess.call(command, stdout=record, stderr=subprocess.STDOUT)
with Path('log.md').open('a') as log:
    print(f"  Exit {rc} at {datetime.now(timezone.utc).isoformat()} for [{output}]({output}).", file=log)
print(output.read_text()[-1600:])
sys.exit(rc)
