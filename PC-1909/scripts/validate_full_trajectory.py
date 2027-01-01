from pathlib import Path
import json

parts = sorted(Path('/tmp').glob('li2o_100227.part.*'),
               key=lambda p: int(p.name.rsplit('.', 1)[-1]))
out = Path('sources/raw/Li2O1_01_100227.full.json')
with out.open('wb') as f:
    for part in parts:
        f.write(part.read_bytes())
    f.write(Path('/tmp/li2o_100227.tail').read_bytes())
print('size', out.stat().st_size)
data = json.load(out.open())
print('valid steps', len(data['forces']), len(data['stress']),
      len(data['e_fr_energy']), len(data['structure']))
