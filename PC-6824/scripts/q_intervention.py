"""Generate source-equivalent H preactivation counterfactuals without labels.

The script reads only checkpoints, structure graphs, IDs, the H-presence mask
and the JARVIS atom feature table. It never opens source_y.npy or any H label
file. Each variant replaces H rows after the first atom linear map. The q
rank-one certificate verifies that every H-free source-element preactivation
is preserved in exact arithmetic.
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


CACHE = Path('local/oqmd')
WHEEL = Path('local/web/jarvis.whl')
RUNS = ('ref-80', 'ref-803', 'ref-8036')


def load_model(folder):
    state = torch.load(folder / 'latest.pt', weights_only=True, map_location='cpu')
    config = state['config']
    torch.manual_seed(config['seed'])
    model = ALIGNN()
    model.load_state_dict(state['model'])
    model.eval()
    return model, config


@torch.no_grad()
def predict_rows(model, table, graphs, rows, max_pairs, replacement=None):
    values = []
    hook = None
    if replacement is not None:
        linear = model.atom_embedding.layer[0]

        def replace(_module, _inputs, output):
            changed = output.clone()
            mask = current_species == 1
            if mask.any():
                changed[mask] = replacement
            return changed

        hook = linear.register_forward_hook(replace)
    try:
        for first in range(0, len(rows), 16):
            items = (graphs[i] for i in rows[first:first + 16])
            for batch in batches(items, max_pairs):
                current_species = batch.species
                values.append(model(batch, table).cpu().numpy())
    finally:
        if hook is not None:
            hook.remove()
    result = np.concatenate(values).astype(np.float32, copy=False)
    if not np.isfinite(result).all() or len(result) != len(rows):
        raise ValueError('nonfinite or incomplete prediction')
    return result


def certificate(model, table, source_z):
    linear = model.atom_embedding.layer[0]
    weight = linear.weight.detach().double()
    bias = linear.bias.detach().double()
    w_aug = torch.cat((weight, bias[:, None]), dim=1)
    h_aug = torch.cat((table[1].double(), torch.ones(1)))
    q = torch.zeros(93, dtype=torch.float64)
    q[[19, 36]] = 1
    denominator = float(q @ h_aug)
    if denominator != 2:
        raise ValueError('unexpected q dot H')
    source_aug = torch.cat((table[source_z].double(), torch.ones(len(source_z), 1)), dim=1)
    h_pre = w_aug @ h_aug
    desired = (w_aug @ source_aug.T).T
    source_gaps, h_gaps = [], []
    for target in desired:
        edited = w_aug + torch.outer(target - h_pre, q) / denominator
        source_gaps.append(float((edited @ source_aug.T - (w_aug @ source_aug.T)).abs().max()))
        h_gaps.append(float((edited @ h_aug - target).abs().max()))
    mean_target = desired.mean(dim=0)
    edited = w_aug + torch.outer(mean_target - h_pre, q) / denominator
    source_gaps.append(float((edited @ source_aug.T - (w_aug @ source_aug.T)).abs().max()))
    h_gaps.append(float((edited @ h_aug - mean_target).abs().max()))
    labels = [f'Z{int(z)}' for z in source_z] + ['source_mean']
    targets = torch.cat((desired, mean_target[None]), dim=0).numpy().astype(np.float32)
    return labels, targets, dict(q_columns=[19, 36], denominator=denominator,
                                max_source_gap=max(source_gaps), max_h_gap=max(h_gaps),
                                source_preactivation_shape=list(targets.shape))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    torch.set_num_threads(1)
    table = cgcnn_table(WHEEL)
    graphs = CrystalGraphs(CACHE)
    ids = np.load(CACHE / 'ids.npy', mmap_mode='r')
    has_h = np.load(CACHE / 'has_h.npy', mmap_mode='r')
    source_z = np.array(json.loads(Path('results/population.json').read_text())['source_elements'], dtype=np.int64)
    if len(source_z) != 85 or 2 in source_z:
        raise ValueError('unexpected source alphabet')
    run_data, common_h, common_id = {}, None, None
    for run in RUNS:
        folder = Path('local/experiments') / run
        model, config = load_model(folder)
        with np.load(folder / 'probes.npz', allow_pickle=False) as probes:
            h_rows = probes['h_rows'].copy()
            id_rows = probes['id_rows'].copy()
            base_h_saved = probes['h_pred'].astype(np.float32)
            base_id_saved = probes['id_pred'].astype(np.float32)
        if common_h is None:
            common_h, common_id = h_rows, id_rows
        np.testing.assert_array_equal(h_rows, common_h)
        np.testing.assert_array_equal(id_rows, common_id)
        if np.any(has_h[id_rows]) or not np.all(has_h[h_rows]):
            raise ValueError('probe masks disagree')
        labels, targets, cert = certificate(model, table, source_z)
        base_h = predict_rows(model, table, graphs, h_rows, config['max_pairs'])
        base_id = predict_rows(model, table, graphs, id_rows, config['max_pairs'])
        np.testing.assert_allclose(base_h, base_h_saved, rtol=1e-5, atol=1e-5)
        np.testing.assert_allclose(base_id, base_id_saved, rtol=1e-5, atol=1e-5)
        variants = []
        for target in targets:
            variants.append(predict_rows(model, table, graphs, h_rows, config['max_pairs'],
                                         torch.from_numpy(target)))
        variants = np.stack(variants)
        id_li = predict_rows(model, table, graphs, id_rows, config['max_pairs'],
                             torch.from_numpy(targets[labels.index('Z3')]))
        run_data[run] = dict(config=config, labels=labels, targets=targets,
                             h_base=base_h, id_base=base_id, h_variants=variants,
                             id_li=id_li, certificate=cert,
                             checkpoint_sha256=sha256((folder / 'latest.pt').read_bytes()).hexdigest(),
                             h_ids_sha256=digest(ids[h_rows]), id_ids_sha256=digest(ids[id_rows]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    arrays = dict(source_z=source_z, h_rows=common_h, id_rows=common_id,
                  labels=np.array(run_data[RUNS[0]]['labels']))
    metadata = dict(version=1, runs=list(RUNS), source_z=source_z.tolist(),
                    h_ids_sha256=digest(ids[common_h]), id_ids_sha256=digest(ids[common_id]),
                    q_columns=[19, 36], checkpoints={}, certificates={})
    for run in RUNS:
        item = run_data[run]
        arrays[run + '_h_base'] = item['h_base']
        arrays[run + '_id_base'] = item['id_base']
        arrays[run + '_h_variants'] = item['h_variants']
        arrays[run + '_id_li'] = item['id_li']
        metadata['checkpoints'][run] = item['checkpoint_sha256']
        metadata['certificates'][run] = item['certificate']
        if np.max(np.abs(item['id_li'] - item['id_base'])) != 0:
            raise AssertionError('ID negative control changed')
    tmp = args.out.with_suffix('.tmp')
    with tmp.open('wb') as dst:
        np.savez_compressed(dst, **arrays)
    tmp.replace(args.out)
    manifest = args.out.with_suffix('.json')
    manifest.write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(dict(out=str(args.out), manifest=str(manifest),
                          source_elements=len(source_z), variants=len(arrays['labels']),
                          h_rows=len(common_h), id_rows=len(common_id),
                          h_ids_sha256=metadata['h_ids_sha256'],
                          id_ids_sha256=metadata['id_ids_sha256'],
                          checkpoint_sha256=metadata['checkpoints']), indent=2))


if __name__ == '__main__':
    main()
