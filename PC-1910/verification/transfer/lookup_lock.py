"""Protect all training-site lookups and U5 controls before reference scoring."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from freeze import HERE, verify, digest, SIZES

DIR = HERE/'lookup'
LOCK = HERE/'lookup-lock.json'


def validate(create=False):
    verify()
    paths = [HERE/x for x in ('lookup.py','lookup-plan.md','intervene.py','interaction-plan.md','lock.json')]
    paths.extend(sorted(DIR.glob('*.npz')))
    paths.extend(sorted((HERE/'interaction').glob('*.npz')))
    assert len(list(DIR.glob('lookup-*.npz'))) == 6
    assert all((DIR/f'lookup-{ds}-{n}.npz').exists() for ds in ('OQ','MP','U5') for n in SIZES)
    manifest = {str(p.relative_to(HERE)):digest(p) for p in paths}
    manifest['evidence/coverage/J5.csv'] = digest(Path('evidence/coverage/J5.csv'))
    if create and not LOCK.exists():
        with LOCK.open('x') as stream:
            json.dump(dict(utc=datetime.now(timezone.utc).isoformat(), files=manifest),stream,indent=2)
            stream.write('\n')
    actual = json.loads(LOCK.read_text())
    assert manifest == actual['files']
    print('lookup lock', actual['utc'], len(manifest), sha256(LOCK.read_bytes()).hexdigest())


if __name__=='__main__':
    validate(create=True)
