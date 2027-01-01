"""Check the updated H preactivation against the source span and AdamW."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import torch

from alignn_model import ALIGNN, cgcnn_table, optimizer_for
from crystal_graph import CrystalGraphs
from feature_support import alphabet, decompose, table
from splits import digest, partition, subset
from train import step


CACHE = Path('local/oqmd')
WHEEL = Path('local/web/jarvis.whl')


def first_matrix(model, gradient=False):
    linear = model.atom_embedding.layer[0]
    params = (linear.weight, linear.bias)
    weight, bias = (p.grad if gradient else p.detach() for p in params)
    return torch.column_stack((weight, bias)).double().numpy()


def initialize(seed):
    torch.manual_seed(seed)
    return ALIGNN()


def fit(path, ids, pool):
    state = torch.load(path / 'latest.pt', weights_only=True, map_location='cpu')
    config = state['config']
    if len(state['history']) != config['epochs']:
        raise ValueError('Requires a completed final epoch')
    rows = subset(pool, config['fraction'], config['draw'])
    assert config['n'] == len(rows) and digest(ids[rows]) == config['ids_sha256']
    assert config['code']['alignn_model.py'] == sha256(Path(__file__).with_name('alignn_model.py').read_bytes()).hexdigest()
    model = initialize(config['seed'])
    start = first_matrix(model)
    model.load_state_dict(state['model'])
    model.eval()
    return model, start, rows, config


def directions(source, h):
    rank, s, q, r = decompose(source, h)
    return rank, dict(s=s, q=q, r=r, null=q+r, h=h)


def norms(matrix, parts):
    return {key: float(np.linalg.norm(matrix @ vec)) for key, vec in parts.items()}


def decay_factors(scheduler, decay):
    # Evaluate the PyTorch cosine schedule on the steps actually used by AdamW.
    # t=0 is the LR at construction. The scheduler step after the last update
    # supplies no additional decay. Cross-check the recorded history below.
    rates = []
    group = scheduler.optimizer.param_groups[0]
    begin = 0.0
    for phase in scheduler.state_dict()['_schedule_phases']:
        end = phase['end_step']
        start_lr, end_lr = (group[phase[key]] for key in ('start_lr', 'end_lr'))
        index = np.arange(0 if not rates else int(begin) + 1, int(end) + 1)
        portion = (index - begin) / (end - begin)
        rates.append(end_lr + (start_lr - end_lr) * (1 + np.cos(np.pi * portion)) / 2)
        begin = end
    rates = np.concatenate(rates)
    assert len(rates) == scheduler.total_steps
    assert abs(rates[0] - group['lr']) < 1e-15
    return rates, float(np.exp(np.log1p(-rates * decay).sum()))


def first_step(rows, config, graphs, source_y, parts, history):
    model = initialize(config['seed'])
    features = cgcnn_table(WHEEL)
    torch.manual_seed(config['seed'])
    loader = torch.utils.data.DataLoader(rows, batch_size=config['batch_size'], shuffle=True,
                                         num_workers=0, drop_last=True)
    assert len(loader) == config['steps_per_epoch']
    opt, scheduler = optimizer_for(model, len(loader), config['epochs'], config['lr'], config['decay'])
    rates, factor = decay_factors(scheduler, config['decay'])
    recorded = np.array([entry['lr_after'] for entry in history[:-1]])
    assert np.max(abs(rates[len(loader)::len(loader)] - recorded), initial=0) < 1e-15
    batch = next(iter(loader)).numpy()
    assert np.isfinite(source_y[batch]).all()
    before = first_matrix(model)
    mae = step(model, features, graphs, batch, source_y, opt, scheduler, config['max_pairs'])
    delta = first_matrix(model) - before
    grad = first_matrix(model, gradient=True)
    assert not np.count_nonzero(grad[:, [19, 36]])
    assert not np.count_nonzero(delta[:, [19, 36]])
    return dict(batch_sha256=digest(batch), first_batch_mae=float(mae),
                projected_gradient_l2=norms(grad, parts), projected_first_update_l2=norms(delta, parts),
                gradient_frobenius=float(np.linalg.norm(grad)),
                projected_r_relative=float(np.linalg.norm(grad @ parts['r']) /
                                           (np.linalg.norm(grad) * np.linalg.norm(parts['r']))),
                lr_max=float(rates.max()), lr_sum=float(rates.sum()),
                real_arithmetic_private_factor=factor,
                distinct_fp32_factors=np.unique((1 - rates * config['decay']).astype('f4')).tolist())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+')
    args = parser.parse_args()
    torch.set_num_threads(1)
    pool, _, target = partition(CACHE)
    graphs = CrystalGraphs(CACHE)
    ids = np.load(CACHE / 'ids.npy', mmap_mode='r')
    source_y = np.load(CACHE / 'source_y.npy', mmap_mode='r')
    assert np.isnan(source_y[target]).all()
    features = table(WHEEL)
    full_z = np.array(json.loads(Path('results/population.json').read_text())['source_elements'])
    rank, parts = directions(features[full_z-1], features[0])
    results = {}
    for path in args.paths:
        model, start, rows, config = fit(path, ids, pool)
        assert config['device'] == 'cpu' and np.isfinite(source_y[rows]).all()
        report = json.loads((path / 'report.json').read_text())
        assert report['config'] == config
        observed = alphabet(graphs.ptr, graphs.z, rows)
        subrank, local = directions(features[observed-1], features[0])
        delta = first_matrix(model) - start
        assert not np.count_nonzero(delta[:, [19, 36]])
        change = delta @ parts['h']
        projection = {key: float((delta @ parts[key]) @ change / (change @ change))
                      for key in ('s', 'q', 'r')}
        assert abs(sum(projection.values()) - 1) < 1e-11
        results[path.name] = dict(n=len(rows), seed=config['seed'], draw=config['draw'],
                                  steps=config['steps_per_epoch'] * config['epochs'],
                                  full_rank=rank, sampled_rank=subrank, sampled_z=len(observed),
                                  initial_l2=norms(start, parts), final_delta_l2=norms(delta, parts),
                                  final_delta_sample_span_l2=norms(delta, local),
                                  projected_shares=projection,
                                  changed_private_entries=int(np.count_nonzero(delta[:, [19, 36]])),
                                  first=first_step(rows, config, graphs, source_y, parts, report['epochs']))
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
