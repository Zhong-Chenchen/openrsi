"""Evaluation-only source-pool controls, reciprocal H transplants and linear readout probes."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import json

import numpy as np
import torch

from predict import HERE, TARGET_N, ALIGNN, unpack, batches, read_fit
from seal import digest

CONTROL = HERE / 'control'
PATHS = HERE / 'paths'


def load_control(seed, n, device):
    name = CONTROL / f'fit-{seed}-{n}.npz'
    report = json.loads(name.with_suffix('.json').read_text())
    assert report['fit_sha256'] == digest(name)
    model = ALIGNN()
    with np.load(name) as f:
        model.load_state_dict({key: torch.from_numpy(f[key]) for key in model.state_dict()})
        probes = np.r_[f['h_probe'], f['id_probe']]
    return model.eval().to(device), probes, digest(name)


def publish(path, ids, values, weights):
    assert np.isfinite(values).all() and len(values) == len(ids)
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        with np.load(path) as archive:
            np.testing.assert_array_equal(ids, archive['ids'])
            np.testing.assert_array_equal(weights, archive['weights'])
            error = abs(archive['values']-values).max()
            assert error < 3.e-5, error
            print('replay', path.name, 'max delta', error)
    else:
        with path.with_suffix('.tmp').open('wb') as f:
            np.savez_compressed(f, ids=ids, values=values, weights=weights)
        path.with_suffix('.tmp').replace(path)
    print(path.name, digest(path), flush=True)


def readout(net, batch, table, replacement=None):
    # Evaluate the same equations as the released network. The normal forward
    # pass on each natural fit was saved separately by predict.py.
    h = batch.species == 1
    x = net.atom_embedding(table[batch.species])
    if replacement is not None:
        x[h] = replacement
    bonds = net.edge_embedding(batch.length)
    angles = net.angle_embedding(batch.cosine)
    for i, block in enumerate(net.alignn_layers):
        x, bonds, angles = block(batch, x, bonds, angles, last=i == len(net.alignn_layers)-1)
    for i, layer in enumerate(net.gcn_layers):
        x, bonds = layer(x, bonds, batch.src, batch.dst, update_edges=i < len(net.gcn_layers)-1)
    signal = net.fc(x).flatten().double()
    components = torch.stack([signal*h, signal*~h], dim=1)
    pooled = components.new_zeros((len(batch.sizes), 2))
    return pooled.index_add_(0, batch.crystal, components) / batch.sizes[:, None]


@torch.inference_mode()
def run(mode, seed, sizes, device, limit):
    torch.set_num_threads(1)
    start = perf_counter()
    control = mode == 'control'
    models = {}
    probes = {}
    hashes = {}
    assert control or 8036 not in sizes
    for n in sizes if control else [8036, *sizes]:
        if control:
            models[n], probes[n], hashes[n] = load_control(seed, n, device)
        else:
            net, _, hashes[n] = read_fit(f'cuda-{seed}-{n}')
            models[n] = net.to(device)
    with TemporaryDirectory() as d:
        ids, table, graphs, _ = unpack(Path(d))
        table = table.to(device)
        h = {s: net.atom_embedding(table[1:2])[0] for s,net in models.items()}
        rows = [*range(limit), *range(TARGET_N, len(ids))]
        results = {n: [] for n in sizes}
        for first in range(0, len(rows), 32):
            data = (graphs[i] for i in rows[first:first+32])
            for cpu in batches(data, 115000):
                batch = cpu.to(device)
                if control:
                    for n in sizes:
                        results[n].append(models[n](batch, table).cpu().numpy())
                    continue
                small = models[8036]
                aa = readout(small, batch, table)
                for n in sizes:
                    large = models[n]
                    ab = readout(large, batch, table, h[8036])
                    ba = readout(small, batch, table, h[n])
                    bb = readout(large, batch, table)
                    results[n].append(torch.stack([aa, ab, ba, bb], dim=1).cpu().numpy())
            if first % 4096 == 0:
                print(seed, first, 'of', len(rows), 's', round(perf_counter()-start,2), flush=True)
        for n in sizes:
            output = np.concatenate(results[n])
            if control:
                err = abs(np.r_[output[:256], output[limit:]] - probes[n]).max()
                ref = hashes[n]
                path = CONTROL / f'pred-{seed}-{n}.npz'
            else:
                assert output.shape == (limit + 256, 4, 2)
                assert not output[limit:, :, 0].any()
                np.testing.assert_allclose(output[limit:, :2], output[limit:, 2:], atol=3.e-5, rtol=0)
                err = 0.
                for size, idx in [(8036, 0), (n, 3)]:
                    with np.load(HERE/'forecasts'/f'cuda-{seed}-{size}.npz') as raw:
                        np.testing.assert_array_equal(raw['entry_id'], ids)
                        err = max(err, abs(output[:, idx].sum(axis=1) - raw['values'][rows, 0]).max())
                ref = [hashes[8036], hashes[n]]
                path = PATHS / f'swap-{seed}-{n}.npz'
            print(n, 'max reference delta', err, flush=True)
            assert err < 3.e-5 and np.isfinite(output).all()
            if limit == TARGET_N:
                publish(path, ids, output, ref)


if __name__ == '__main__':
    cli = ArgumentParser()
    cli.add_argument('mode', choices=['control','swap'])
    cli.add_argument('seed', type=int, choices=[42,123])
    cli.add_argument('sizes', type=int, nargs='+', choices=[8036,24110,80366])
    cli.add_argument('--device', default='cpu')
    cli.add_argument('--limit', type=int, default=TARGET_N)
    args = cli.parse_args()
    assert 256 <= args.limit <= TARGET_N
    run(args.mode, args.seed, args.sizes, args.device, args.limit)
