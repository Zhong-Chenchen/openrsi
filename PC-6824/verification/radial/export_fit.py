"""Archive inference-only weights, training provenance and original probe forecasts."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent


def export(path):
    report = json.loads((path / 'report.json').read_text())
    raw = path / 'latest.pt'
    state = torch.load(raw, map_location='cpu', weights_only=True)
    c = state['config']
    assert len(state['history']) == c['epochs'] == 25
    assert c == report['config'] and state['history'] == report['epochs']
    assert c['epochs'] * c['steps_per_epoch'] == state['scheduler']['last_epoch']
    assert c['device'] == 'cuda' and c['draw'] == 0 and c['seed'] in (42, 123)
    assert c['steps_per_epoch'] == c['n'] // 16 and c['batch_size'] == 16
    assert c['max_pairs'] == {42: 100000, 123: 20000}[c['seed']]
    for name, expected in c['code'].items():
        assert sha256((Path('scripts') / name).read_bytes()).hexdigest() == expected
    split = json.loads(Path('results/splits.json').read_text())
    rec, = [e for e in split['sizes'] if e['csv_n'] == c['n']]
    assert c['ids_sha256'] == rec['ids_sha256'][0]
    with np.load(path / 'probes.npz', allow_pickle=False) as probes:
        ids = np.load('local/oqmd/ids.npy', mmap_mode='r')
        with np.load('verification/weight_edit/inference.npz', allow_pickle=False) as pack:
            np.testing.assert_array_equal(ids[probes['h_rows']], pack['entry_id'][:256])
            np.testing.assert_array_equal(ids[probes['id_rows']], pack['entry_id'][-256:])
        arrays = dict(h_probe=probes['h_pred'], id_probe=probes['id_pred'])
    arrays.update({key: w.numpy() for key, w in state['model'].items()})
    tag = f"cuda-{c['seed']}-{c['n']}"
    folder = HERE / 'fits'
    folder.mkdir(exist_ok=True)
    target = folder / f'{tag}.npz'
    with target.with_suffix('.tmp').open('wb') as out:
        np.savez_compressed(out, **arrays)
    target.with_suffix('.tmp').replace(target)
    report['checkpoint_sha256'] = sha256(raw.read_bytes()).hexdigest()
    report['fit_sha256'] = sha256(target.read_bytes()).hexdigest()
    target.with_suffix('.json').write_text(json.dumps(report, indent=2) + '\n')
    print(tag, c['n'], state['scheduler']['last_epoch'], report['fit_sha256'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', type=Path, nargs='+')
    for run in parser.parse_args().runs:
        export(run)
