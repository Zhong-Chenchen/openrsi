"""Generate paired H-edge radial floor and specificity control predictions.

Use only the released inference geometry, source-distance summary and weights.
Run from PC-6824 after building local/graph_build/neighbors.so.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'scripts'))
from alignn_model import ALIGNN
from crystal_graph import CrystalGraphs
from train import batches

OLD = ROOT / 'verification/weight_edit'
TARGET_N = 13863
COLUMNS = ['raw', 'H01', 'H05', 'H10', 'other05']


def unpack(directory):
    path = OLD / 'inference.npz'
    assert sha256(path.read_bytes()).hexdigest() == (OLD / 'inference.sha256').read_text().split()[0]
    with np.load(path, allow_pickle=False) as pack:
        for name in ('z', 'frac', 'cell', 'ptr'):
            np.save(directory / f'{name}.npy', pack[name], allow_pickle=False)
        element = torch.from_numpy(pack['table'])
        ids = pack['entry_id']
    with np.load(HERE / 'exposure.npz', allow_pickle=False) as f:
        np.testing.assert_array_equal(ids[:TARGET_N], f['entry_id'])
        expected = f['counts'][:, [0, 2, 4, 3]]
    graphs = CrystalGraphs(directory)
    assert len(graphs) == len(ids) == TARGET_N + 256
    return ids, element, graphs, expected


def read_fit(tag):
    model = ALIGNN()
    if tag.startswith('cpu-'):
        size = tag.split('-')[1]
        path = OLD / 'inference.npz'
        with np.load(path, allow_pickle=False) as f:
            state = {key: torch.from_numpy(f[f'{size}/{key}']) for key in model.state_dict()}
        with np.load(OLD / 'weights.npz', allow_pickle=False) as f:
            probes = [f[f'{size}_{group}'][0] for group in ('h', 'id')]
    else:
        path = HERE / 'fits' / (tag + '.npz')
        info = json.loads(path.with_suffix('.json').read_text())
        assert sha256(path.read_bytes()).hexdigest() == info['fit_sha256']
        assert tag == 'cuda-{seed}-{n}'.format(**info['config'])
        with np.load(path, allow_pickle=False) as f:
            state = {key: torch.from_numpy(f[key]) for key in model.state_dict()}
            probes = [f[f'{group}_probe'] for group in ('h', 'id')]
    model.load_state_dict(state, strict=True)
    return model.eval(), probes, sha256(path.read_bytes()).hexdigest()


def changes(batch, floors):
    is_h = batch.species == 1
    linked = is_h[batch.src] | is_h[batch.dst]
    lengths = batch.length
    crystal = batch.crystal[batch.src]
    masks = (linked, linked, linked, ~linked)
    # The other-edge control applies only within crystals containing H.
    on_h_graph = torch.bincount(batch.crystal[is_h], minlength=len(batch.sizes)) > 0
    counts = []
    variants = [lengths]
    for mask, floor in zip(masks, [*floors, floors[1]]):
        selected = (lengths < floor) & mask & on_h_graph[crystal]
        counts.append(torch.bincount(crystal[selected], minlength=len(batch.sizes)))
        variants.append(lengths.masked_fill(selected, floor))
    return variants, torch.stack(counts, dim=1).numpy()


@torch.inference_mode()
def run(tags, device, limit):
    torch.set_num_threads(1)
    report = json.loads((HERE / 'geometry.json').read_text())
    floors = report['float32_floor']
    assert len(tags) == len(set(tags))
    models = {}
    probes = {}
    digests = {}
    for tag in tags:
        model, probes[tag], digests[tag] = read_fit(tag)
        models[tag] = model.to(device)
    start = perf_counter()
    with TemporaryDirectory() as directory:
        ids, table, graphs, expected = unpack(Path(directory))
        table = table.to(device)
        n = min(limit, TARGET_N)
        rows = [*range(n), *range(TARGET_N, len(ids))]
        out = {k: [] for k in tags}
        seen = []
        for first in range(0, len(rows), 32):
            structures = (graphs[i] for i in rows[first:first + 32])
            for cpu_batch in batches(structures, 115000):
                edits, counts = changes(cpu_batch, floors)
                seen.append(counts)
                batch = cpu_batch.to(device)
                versions = [batch._replace(length=e.to(device)) for e in edits]
                for tag, model in models.items():
                    values = [model(v, table) for v in versions]
                    out[tag].append(torch.stack(values, dim=1).cpu().numpy())
            if first % 2048 == 0:
                print(first, 'of', len(rows), round(perf_counter() - start, 2), 'seconds', flush=True)
        exposure = np.vstack(seen)
        np.testing.assert_array_equal(exposure[:n], expected[:n])
        assert not np.any(exposure[n:])
        for tag in tags:
            values = np.vstack(out[tag])
            assert values.shape == (n + 256, len(COLUMNS)) and np.isfinite(values).all()
            no_edit = np.where(exposure == 0)
            error = np.abs(values[no_edit[0], 0] - values[no_edit[0], no_edit[1] + 1])
            check = np.r_[values[:min(n, 256), 0], values[n:, 0]]
            baseline = np.r_[probes[tag][0][:min(n, 256)], probes[tag][1]]
            probe_delta = abs(check - baseline).max()
            assert probe_delta < 3e-5 and error.max() < 3e-5, (probe_delta, error.max())
            print(tag, 'count', n, 'no-op max', error.max(), 'raw probe max', probe_delta, flush=True)
            if n == TARGET_N:
                folder = HERE / 'forecasts'
                folder.mkdir(exist_ok=True)
                target = folder / f'{tag}.npz'
                if target.exists():
                    with np.load(target, allow_pickle=False) as ref:
                        np.testing.assert_array_equal(ref['entry_id'], ids)
                        assert ref['weights'].item() == digests[tag]
                        maximum = abs(ref['values'] - values).max()
                        assert maximum < 3e-5
                        print('replayed', tag, 'maximum deviation', maximum, flush=True)
                    continue
                with target.with_suffix('.tmp').open('wb') as stream:
                    np.savez_compressed(stream, entry_id=ids, values=values, columns=COLUMNS,
                                        weights=digests[tag])
                target.with_suffix('.tmp').replace(target)
                print(tag, sha256(target.read_bytes()).hexdigest(), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tags', nargs='+')
    parser.add_argument('--device', default='cpu')
    parser.add_argument('--limit', type=int, default=TARGET_N)
    args = parser.parse_args()
    run(args.tags, args.device, args.limit)
