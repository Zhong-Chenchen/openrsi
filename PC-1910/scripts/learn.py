"""Fit the locked graph and composition models. Test labels are unavailable here."""
import argparse
from dataclasses import dataclass
import hashlib
from pathlib import Path

import numpy as np
import torch
from torch import nn

from fit_inputs import save, training_labels
from graphs import Graphs
from coverage_sites import SIZES
from uniform import geometry_key

SEEDS = (1910, 1911, 1912)
EPOCHS = 48
BATCH = 128
WEIGHTS = Path('.cache/models')


@dataclass
class Packed:
    features: torch.Tensor
    mass: torch.Tensor
    offsets: np.ndarray

    def batch(self, indices):
        count = np.diff(self.offsets[indices[:, None] + np.array([0, 1])], axis=1).ravel()
        total = np.cumsum(count)
        base = self.offsets[indices] - (total - count)
        sites = torch.from_numpy(np.repeat(base, count) + np.arange(total[-1]))
        owners = torch.from_numpy(np.repeat(np.arange(len(indices)), count))
        return (self.features.index_select(0, sites), self.mass.index_select(0, sites), owners)


def prepare(graphs, rows, composition):
    """Coalesce exactly identical float32 inputs *within* each crystal, preserving mass."""
    d = len(graphs.alphabet)
    features, masses, counts = [], [], []
    if composition:
        # One representative per element. Every instance has the same neighbor statistics.
        count = sum(len(graphs.keys[i]) for i in rows)
        x = np.zeros((count, 3*d), dtype=np.float32)
        mass = np.empty(count, dtype=np.float32)
        first = 0
        for i in rows:
            a, b = graphs.offsets[i:i+2]
            z, mult = np.unique(graphs.central[a:b], return_counts=True)
            idx = np.arange(first, first + len(z))
            x[idx, z] = 1.
            mass[idx] = mult / (b - a)
            x[idx[:, None], d + z] = mass[idx]
            counts.append(len(z))
            first += len(z)
    else:
        for off in range(0, len(rows), 512):
            group = rows[off:off + 512]
            block = graphs.x[graphs.sites(group)].astype(np.float32).toarray()
            raw = block.view(f'V{block.strides[0]}').ravel()
            kept = []
            start = 0
            for i in group:
                n = graphs.offsets[i+1] - graphs.offsets[i]
                _, pos, freq = np.unique(raw[start:start+n], return_index=True, return_counts=True)
                order = np.argsort(pos)
                kept.extend(start + pos[order])
                masses.extend(freq[order] / n)
                counts.append(len(pos))
                start += n
            features.append(block[kept])
        x = np.concatenate(features)
        mass = np.asarray(masses, dtype=np.float32)
    offsets = np.r_[0, np.cumsum(counts)]
    np.testing.assert_allclose(np.add.reduceat(mass, offsets[:-1]), 1., atol=1e-6)
    if len(x) != offsets[-1]:
        raise ValueError('Feature count mismatch')
    return Packed(torch.from_numpy(x), torch.from_numpy(mass), offsets)


def network(width):
    return nn.Sequential(nn.Linear(width, 64), nn.SiLU(), nn.Linear(64, 32), nn.SiLU(),
                         nn.Linear(32, 1))


def predict(model, pack, ids):
    features, mass, owners = pack.batch(ids)
    values = model(features).squeeze(1) * mass
    return values.new_zeros(len(ids)).index_add_(0, owners, values)


def fit(pack, y, train_size, testing, seed):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = network(pack.features.shape[1])
    optimizer = torch.optim.AdamW(model.parameters(), lr=.003, weight_decay=.0001)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, EPOCHS, eta_min=.00015)
    loss_fn = nn.HuberLoss(delta=.1)
    for epoch in range(1, EPOCHS + 1):
        shuffle = rng.permutation(train_size)
        total = 0.
        for off in range(0, train_size, BATCH):
            ids = shuffle[off:off+BATCH]
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(predict(model, pack, ids), y[ids])
            loss.backward()
            optimizer.step()
            total += loss.item() * len(ids)
        schedule.step()
        if not np.isfinite(total):
            raise ValueError('Nonfinite training loss')
        if epoch == 1 or epoch % 8 == 0:
            print('seed', seed, 'epoch', epoch, 'online train Huber', total / train_size,
                  flush=True)
    model.eval()
    with torch.no_grad():
        pred = torch.cat([predict(model, pack, testing[i:i+BATCH])
                          for i in range(0, len(testing), BATCH)])
    return pred.numpy().astype(float), {k: v.numpy() for k, v in model.state_dict().items()}


def fingerprint(pack, tr, te, y):
    h = hashlib.sha256()
    h.update(f'torch={torch.__version__} numpy={np.__version__}'.encode())
    for p in ('learn.py', 'fit_inputs.py', 'graphs.py', 'structures.py', 'coverage_sites.py',
              'uniform.py'):
        h.update(Path(__file__).with_name(p).read_bytes())
    for arr in (tr, te, y, pack.features.numpy(), pack.mass.numpy(), pack.offsets):
        h.update(memoryview(arr).cast('B'))
    return h.hexdigest()


def run(g, task, kind, resume):
    tr, te, target = training_labels(g, task[0], int(task[1]))
    pack = prepare(g, np.r_[tr, te], kind == 'composition')
    print('task', task, kind, 'packed inputs', tuple(pack.features.shape), flush=True)
    testing = np.arange(len(tr), len(tr) + len(te))
    inputs = fingerprint(pack, tr, te, target)
    y = torch.tensor(target, dtype=torch.float32)
    for n in SIZES:
        columns = {}
        for seed in SEEDS:
            tag = f'{task}-{n}-{kind}-{seed}'
            digest = hashlib.sha256(f'{inputs} {tag}'.encode()).hexdigest()
            print(tag, digest, flush=True)
            archive = WEIGHTS / f'{tag}.npz'
            if resume and archive.exists():
                with np.load(archive) as cached:
                    if str(cached['digest']) != digest:
                        raise ValueError(f'Stale {archive}')
                    model = network(pack.features.shape[1]).eval()
                    model.load_state_dict({k: torch.from_numpy(cached[k]) for k in model.state_dict()})
                    pred = cached['pred']
                    with torch.no_grad():
                        replay = torch.cat([predict(model, pack, testing[i:i+BATCH])
                                            for i in range(0, len(testing), BATCH)])
                    np.testing.assert_array_equal(pred, replay.numpy().astype(float))
                    print('verified checkpoint', tag)
            else:
                pred, state = fit(pack, y[:n], n, testing, seed)
                tmp = archive.with_suffix('.part.npz')
                np.savez(tmp, pred=pred, digest=digest, **state)
                tmp.replace(archive)
            columns[f'seed{seed}'] = pred
        ensemble = np.mean(list(columns.values()), axis=0)
        save(task, n, kind, te, ensemble=ensemble, **columns)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', choices=['J', 'M', 'U'])
    parser.add_argument('--orders', type=int, choices=[4, 5], nargs='+', default=[5, 4])
    parser.add_argument('--models', choices=['graph', 'composition'], nargs='+',
                        default=['graph', 'composition'])
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    print('PyTorch', torch.__version__, 'NumPy', np.__version__, 'CPU threads', torch.get_num_threads())
    WEIGHTS.mkdir(parents=True, exist_ok=True)
    dataset = Graphs.load(geometry_key(args.source))
    for order in args.orders:
        for model_kind in args.models:
            run(dataset, f'{args.source}{order}', model_kind, args.resume)
