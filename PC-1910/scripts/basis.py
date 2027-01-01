"""Common ridge readout on initial and trained graph maps, protocol C."""
import argparse
import hashlib
import json

import numpy as np
import torch

from contrasts import SIZES
from fit_inputs import save, training_labels
from graphs import Graphs
from learn import SEEDS, WEIGHTS, network
from score import PREDICTIONS, TASKS, Panel, checked_panel, manifest
from uniform import geometry_key

BASIS = ('initial', 'trained')


def maps(width, task, size, seed):
    torch.manual_seed(seed)
    initial = network(width)
    trained = network(width)
    archive = WEIGHTS / f'{task}-{size}-graph-{seed}.npz'
    with np.load(archive) as model:
        trained.load_state_dict({k: torch.from_numpy(model[k]) for k in trained.state_dict()})
    return initial.eval(), trained.eval()


@torch.no_grad()
def pooled(graphs, ids, models):
    """Float32 hidden activations, full site expansion and float64 means."""
    width = graphs.x.shape[1]
    result = np.empty((len(ids), width + 32 * len(models)))
    counts = np.diff(graphs.offsets)
    for start in range(0, len(ids), 128):
        batch = ids[start:start+128]
        n = counts[batch]
        ptr = np.r_[0, np.cumsum(n)[:-1]]
        x = graphs.x[graphs.sites(batch)].toarray()
        sites = torch.from_numpy(x.astype(np.float32))
        block = result[start:start+len(batch)]
        block[:, :width] = np.add.reduceat(x, ptr, axis=0) / n[:, None]
        for k, model in enumerate(models):
            h = model(sites).numpy().astype(float)
            pos = width + 32*k
            block[:, pos:pos+32] = np.add.reduceat(h, ptr, axis=0) / n[:, None]
    return result


def downstream(train, y, test):
    mean = train.mean(axis=0)
    variance = train.var(axis=0)
    active = variance >= 1e-20
    inv = np.divide(1., np.sqrt(variance), where=active, out=np.zeros_like(mean))
    x = (train - mean) * inv
    x_mean = x.mean(axis=0)
    x -= x_mean
    normal = x.T @ x + .015 * np.eye(x.shape[1])
    rhs = x.T @ (y - y.mean())
    beta = np.linalg.solve(normal, rhs)
    residual = np.linalg.norm(normal @ beta - rhs) / np.linalg.norm(rhs)
    if not residual < 1e-10:
        raise ValueError('Ridge equation not solved')
    prediction = y.mean() + ((test - mean) * inv - x_mean) @ beta
    return prediction, int(active.sum()), float(residual)


def fit(graphs, task, size, panel):
    tr, te, target = training_labels(graphs, task[0], int(task[1]))
    np.testing.assert_array_equal(te, panel.rows)
    idx = np.r_[tr[:size], te]
    width = graphs.x.shape[1]
    networks = [m for seed in SEEDS for m in maps(width, task, size, seed)]
    pooled_maps = pooled(graphs, idx, [net[:-1] for net in networks])
    columns = {name: {} for name in BASIS}
    for i, net in enumerate(networks):
        version = BASIS[i % 2]
        seed = SEEDS[i // 2]
        hidden = pooled_maps[:, width+32*i:width+32*(i+1)]
        if version == 'trained':
            head = net[-1]
            replay = (hidden[size:] @ head.weight.detach().numpy().T).ravel()
            replay += head.bias.item()
            expected = panel.pred[SIZES.index(size), :, panel.models.index(f'graph_{seed}')]
            discrepancy = float(np.max(np.abs(expected - replay)))
            print('pooled head replay max abs', discrepancy)
            if discrepancy > 2e-5:
                raise ValueError('Head replay disagrees with locked model')
        design = np.column_stack([pooled_maps[:, :width], hidden])
        pred, active, residual = downstream(design[:size], target[:size], design[size:])
        print(task, size, seed, version, 'active', active, 'relative residual', residual)
        columns[version][f'seed{seed}'] = pred
    for name, draws in columns.items():
        save(task, size, name, te, ensemble=np.mean(list(draws.values()), axis=0), **draws)


def lock(task):
    Panel.load(task, BASIS)
    path = PREDICTIONS / f'{task}-basis-lock.json'
    files = manifest(task, BASIS)
    if path.exists() and json.loads(path.read_text()) != files:
        raise ValueError(f'Conflicting lock {path}')
    path.write_text(json.dumps(files, indent=2) + '\n')
    print('locked', path, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', nargs='+', choices=TASKS)
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    print('PyTorch', torch.__version__, 'NumPy', np.__version__)
    for name in args.tasks:
        original = checked_panel(name)
        g = Graphs.load(geometry_key(name)[0])
        for size in SIZES:
            fit(g, name, size, original)
        lock(name)
        del g
