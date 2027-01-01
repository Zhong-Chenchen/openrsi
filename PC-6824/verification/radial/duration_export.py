"""Archive the matched-step fits, with coverage verified from the sampler and RNG state."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from predict import HERE, OLD
from train import digest, subset, partition
from seal import digest as sha

MODELS = HERE / 'control'


def draws(seed, n, steps, rng):
    torch.manual_seed(seed)
    loader = torch.utils.data.DataLoader(np.arange(n), batch_size=16, shuffle=True,
                                         drop_last=True, num_workers=0)
    count = np.zeros(n, dtype=int)
    while steps:
        for rows in loader:
            count[rows.numpy()] += 1
            steps -= 1
            if steps == 0:
                break
    assert torch.equal(rng, torch.get_rng_state())
    return count


def export(path):
    report = json.loads((path/'report.json').read_text())
    checkpoint = path/'latest.pt'
    state = torch.load(checkpoint, map_location='cpu', weights_only=True)
    c = state['config']
    n, seed = c['n'], c['seed']
    steps = 37650 if n == 8036 else 12550
    assert c == report['config'] and state['history'] == report['epochs']
    assert state['scheduler']['last_epoch'] == state['scheduler']['total_steps'] == steps
    assert c['device'] == 'cuda' and c['batch_size'] == 16 and c['drop_last'] and c['draw'] == 0
    assert c['max_pairs'] == {42: 100000, 123: 20000}[seed]
    assert sha(Path('scripts/train.py')) == '409067ba7550cfb739a77d4f775e1838f485f6a7ba05001d476895df91c981b6'
    if n == 8036:
        for name, expected in c['code'].items():
            assert sha(Path('scripts')/name) == expected
        assert len(state['history']) == 75
    else:
        assert c['sha256'] == sha(HERE/'short.py') and c['updates'] == steps
    pool, held, target = partition(Path('local/oqmd'))
    rows = subset(pool, {8036:.01, 24110:.03, 80366:.1}[n], 0)
    ids = np.load('local/oqmd/ids.npy', mmap_mode='r')
    assert len(rows) == n and digest(ids[rows]) == c['ids_sha256']
    count = draws(seed, n, steps, state['rng'])
    assert count.sum() == 16 * steps
    if 'seen' in state:
        np.testing.assert_array_equal(count, state['seen'].numpy()[rows])
    report['seen_histogram'] = np.bincount(count).tolist()
    report['records_seen'] = int(np.count_nonzero(count))
    report['updates'] = steps
    arrays = {name: value.numpy() for name, value in state['model'].items()}
    with np.load(path/'probes.npz') as probes, np.load(OLD/'inference.npz') as pack:
        np.testing.assert_array_equal(ids[probes['h_rows']], pack['entry_id'][:256])
        np.testing.assert_array_equal(ids[probes['id_rows']], pack['entry_id'][-256:])
        arrays.update(h_probe=probes['h_pred'], id_probe=probes['id_pred'], frequency=count)
    MODELS.mkdir(exist_ok=True)
    dest = MODELS / f'fit-{seed}-{n}.npz'
    if dest.exists():
        with np.load(dest) as previous:
            assert set(previous) == set(arrays)
            for name, values in arrays.items():
                np.testing.assert_array_equal(values, previous[name])
    else:
        np.savez_compressed(dest, **arrays)
    report.update(checkpoint_sha256=sha(checkpoint), fit_sha256=sha(dest))
    dest.with_suffix('.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(dest.name, steps, report['records_seen'], report['fit_sha256'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('paths', nargs='+', type=Path)
    args = cli.parse_args()
    torch.set_num_threads(1)
    for path in args.paths:
        export(path)
