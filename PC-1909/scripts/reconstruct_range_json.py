from pathlib import Path
import json

parts = sorted(Path('/tmp').glob('li2o_100227.part.*'),
               key=lambda p: int(p.name.rsplit('.', 1)[-1]))
print([(p.name, p.stat().st_size) for p in parts],
      'total', sum(p.stat().st_size for p in parts))
out = Path('sources/raw/Li2O1_01_100227.full.json')
with out.open('wb') as f:
    for p in parts:
        f.write(p.read_bytes())
print('out', out.stat().st_size)
try:
    data = json.load(out.open())
    print('valid', len(data['forces']), len(data['structure']))
except Exception as exc:
    print('invalid', repr(exc))
