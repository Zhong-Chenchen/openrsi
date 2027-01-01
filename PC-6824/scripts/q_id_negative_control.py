"""Independent all-variant ID negative control for q-column interventions.

This implementation does not import q_intervention.py. It runs every source
element and source_mean preactivation through all 256 H-free ID probe rows for
each saved checkpoint. It reads no reference labels.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import torch

from alignn_model import ALIGNN, cgcnn_table
from crystal_graph import CrystalGraphs
from splits import digest
from train import batches


RUNS = ('ref-80', 'ref-803', 'ref-8036')
CACHE = Path('local/oqmd')
WHEEL = Path('local/web/jarvis.whl')


def model_from(folder):
    state = torch.load(folder / 'latest.pt', weights_only=True, map_location='cpu')
    cfg = state['config']
    torch.manual_seed(cfg['seed'])
    model = ALIGNN()
    model.load_state_dict(state['model'])
    model.eval()
    return model, cfg


def targets(model, table, source_z):
    linear = model.atom_embedding.layer[0]
    w = linear.weight.detach()
    b = linear.bias.detach()
    source = torch.cat((table[source_z], torch.ones(len(source_z), 1)), dim=1)
    h = torch.cat((table[1], torch.ones(1)))
    w_aug = torch.cat((w, b[:, None]), dim=1)
    pre = (w_aug @ source.T).T
    mean = pre.mean(0, keepdim=True)
    return torch.cat((pre, mean), dim=0)


@torch.no_grad()
def predict(model, table, graphs, rows, max_pairs, replacement):
    linear = model.atom_embedding.layer[0]

    def hook(_module, _inputs, output):
        result = output.clone()
        mask = species == 1
        if mask.any():
            result[mask] = replacement
        return result

    handle = linear.register_forward_hook(hook)
    values = []
    try:
        for first in range(0, len(rows), 16):
            items = (graphs[i] for i in rows[first:first + 16])
            for batch in batches(items, max_pairs):
                species = batch.species
                values.append(model(batch, table).cpu().numpy())
    finally:
        handle.remove()
    return np.concatenate(values).astype(np.float32, copy=False)


def main():
    ap = ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    torch.set_num_threads(1)
    table = cgcnn_table(WHEEL)
    graphs = CrystalGraphs(CACHE)
    ids = np.load(CACHE / 'ids.npy', mmap_mode='r')
    source_z = np.array(json.loads(Path('results/population.json').read_text())['source_elements'], dtype=np.int64)
    labels = [f'Z{z}' for z in source_z] + ['source_mean']
    rows = {}
    for run in RUNS:
        folder = Path('local/experiments') / run
        model, cfg = model_from(folder)
        with np.load(folder / 'probes.npz', allow_pickle=False) as probes:
            id_rows = probes['id_rows'].copy()
            base_saved = probes['id_pred'].astype(np.float32)
        if np.any(np.load(CACHE / 'has_h.npy', mmap_mode='r')[id_rows]):
            raise ValueError('ID rows contain H')
        base = predict(model, table, graphs, id_rows, cfg['max_pairs'],
                       torch.zeros(256))
        # The replacement is never used because all rows are H-free. This
        # independently checks the hook path against the saved base probe.
        np.testing.assert_allclose(base, base_saved, rtol=1e-5, atol=1e-5)
        variants = np.stack([predict(model, table, graphs, id_rows, cfg['max_pairs'],
                                     replacement=targets(model, table, source_z)[i])
                             for i in range(len(labels))])
        rows[run] = dict(id_rows=id_rows, base=base, variants=variants,
                         checkpoint=sha256((folder / 'latest.pt').read_bytes()).hexdigest(),
                         ids_sha256=digest(ids[id_rows]))
        if np.max(np.abs(variants - base[None])) != 0:
            raise AssertionError('H-free ID control changed')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    arrays = dict(labels=np.array(labels), source_z=source_z, id_rows=rows[RUNS[0]]['id_rows'])
    manifest = dict(version=1, labels=labels, source_z=source_z.tolist(), runs=list(RUNS),
                    ids_sha256=digest(ids[rows[RUNS[0]]['id_rows']]), checkpoints={})
    for run in RUNS:
        arrays[run + '_base'] = rows[run]['base']
        arrays[run + '_variants'] = rows[run]['variants']
        manifest['checkpoints'][run] = rows[run]['checkpoint']
    tmp = args.out.with_suffix('.tmp')
    with tmp.open('wb') as dst:
        np.savez_compressed(dst, **arrays)
    tmp.replace(args.out)
    args.out.with_suffix('.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(dict(rows=256, variants=len(labels), id_ids_sha256=manifest['ids_sha256'],
                          max_abs_change=0.0, checkpoints=manifest['checkpoints']), indent=2))


if __name__ == '__main__':
    main()
