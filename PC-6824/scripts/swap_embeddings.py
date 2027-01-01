"""Diagnostic H preactivation and embedding substitutions on two completed fits.

No energy file is loaded. The mean anchor and all swaps use predictions only.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import torch

from alignn_model import cgcnn_table
from check_pathways import CACHE, WHEEL, directions, first_matrix, fit
from crystal_graph import CrystalGraphs
from feature_support import table
from mean_anchor import estimate_shift
from splits import digest, partition
from train import batches


def stats(values):
    values = np.asarray(values, dtype=np.float64)
    return dict(mean=float(values.mean()), sd=float(values.std()),
                mean_abs=float(np.abs(values).mean()), rms=float(np.sqrt(np.mean(values**2))),
                max_abs=float(np.abs(values).max()))


def substitutions(model, donor, initial, parts, features):
    # Work in float64 for the geometric decomposition, then cast just once.
    w = first_matrix(model)
    current = w @ parts['h']
    pre = dict(retrace=current, freeze_h=initial @ parts['h'],
               swap_pre=first_matrix(donor) @ parts['h'])
    for component in ('q', 'r', 'null'):
        pre['freeze_' + component] = current - (w - initial) @ parts[component]
    proof = {}
    for name, response in pre.items():
        # Explicit source-invisible affine edit, including the unchanged bias.
        edited = w + np.outer(response - current, parts['q']) / 2
        assert np.array_equal(edited @ features.T, w @ features.T)
        gap = float(np.max(np.abs(edited @ parts['h'] - response)))
        assert gap < 1e-12
        proof[name] = gap
    normalizer = model.atom_embedding.layer[1:]
    pre_values = {key: torch.tensor(value, dtype=torch.float32) for key, value in pre.items()}
    after = {key: normalizer(value) for key, value in pre_values.items()}
    after['swap_post'] = donor.atom_embedding.layer[1:](pre_values['swap_pre'])
    assert torch.equal(after['freeze_q'], after['retrace'])
    assert torch.equal(after['freeze_null'], after['freeze_r'])
    return after, proof


def predict_variants(model, elements, graphs, rows, limit, options):
    # A registered hook replaces exactly the H sites after the first embedding.
    # Reuse identical replacements and skip duplicate forwards on H-free batches.
    unique = {}
    representative = {}
    for key, value in options.items():
        same = next((k for k, other in unique.items() if torch.equal(value, other)), None)
        representative[key] = same or key
        if same is None:
            unique[key] = value
    values = {key: [] for key in ['base', *unique]}
    for begin in range(0, len(rows), 16):
        items = (graphs[i] for i in rows[begin:begin + 16])
        for graph in batches(items, limit):
            is_h = graph.species == 1
            plain = model(graph, elements).numpy()
            values['base'].append(plain)
            for key, vector in unique.items():
                def replace(module, inputs, output):
                    changed = output.clone()
                    changed[is_h] = vector
                    return changed
                if not is_h.any() and key != 'freeze_h':
                    values[key].append(plain)
                    continue
                hook = model.atom_embedding.register_forward_hook(replace)
                try:
                    prediction = model(graph, elements).numpy()
                finally:
                    hook.remove()
                values[key].append(prediction)
    result = {key: np.concatenate(items).astype(float) for key, items in values.items()}
    for key, rep in representative.items():
        result[key] = result[rep]
    assert all(len(v) == len(rows) and np.isfinite(v).all() for v in result.values())
    return result


def effects(left, right, mode):
    # First slot is the donor H value. Second slot is the receiving network.
    aa, bb = left['retrace'], right['retrace']
    ba, ab = left[mode], right[mode]
    h_value = ((ba - aa) + (bb - ab)) / 2
    rest = ((ab - aa) + (bb - ba)) / 2
    assert np.max(abs(h_value + rest - (bb - aa))) < 1e-12
    return dict(aa=stats(aa), ab=stats(ab), ba=stats(ba), bb=stats(bb),
                h_value=stats(h_value), rest=stats(rest), total=stats(bb - aa),
                interaction=stats(bb - ab - ba + aa))


@torch.no_grad()
def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('left', type=Path)
    parser.add_argument('right', type=Path)
    parser.add_argument('out', type=Path, help='New local directory with per-crystal predictions')
    parser.add_argument('--limit', type=int, help='Use a prefix only for an implementation check')
    args = parser.parse_args()
    torch.set_num_threads(1)
    args.out.mkdir(exist_ok=False, parents=True)
    pool, heldout, target = partition(CACHE)
    ids = np.load(CACHE / 'ids.npy', mmap_mode='r')
    graphs = CrystalGraphs(CACHE)
    elements = cgcnn_table(WHEEL)
    features = table(WHEEL)
    full_z = np.array(json.loads(Path('results/population.json').read_text())['source_elements'])
    source = features[full_z-1]
    rank, parts = directions(source, features[0])
    left, initial, _, config_l = fit(args.left, ids, pool)
    right, start_r, _, config_r = fit(args.right, ids, pool)
    assert np.array_equal(initial, start_r) and config_l['seed'] == config_r['seed']
    assert config_l['id_h_probe'] == config_r['id_h_probe']
    probe = config_l['id_h_probe']
    rng = np.random.RandomState(6824)
    id_rows = rng.permutation(heldout)[:probe][:args.limit]
    h_rows = rng.permutation(target)[:probe][:args.limit]
    assert len(h_rows) == len(id_rows) and len(h_rows) > 0
    out = dict(per_group=len(id_rows), h_ids_sha256=digest(ids[h_rows]),
               id_ids_sha256=digest(ids[id_rows]), rank=rank, fits={})
    predictions = []
    for side, path, model, donor, config in [('a', args.left, left, right, config_l),
                                              ('b', args.right, right, left, config_r)]:
        vectors, proof = substitutions(model, donor, initial, parts, source)
        forward = lambda rows: predict_variants(model, elements, graphs, rows, config['max_pairs'], vectors)
        id_pred = forward(id_rows)
        assert all(np.array_equal(id_pred['base'], v) for v in id_pred.values())
        h_pred = forward(h_rows)
        with np.load(path / 'probes.npz', allow_pickle=False) as original:
            for name, rows, values in [('h', h_rows, h_pred), ('id', id_rows, id_pred)]:
                assert np.array_equal(original[name + '_rows'][:len(rows)], rows)
                old = original[name + '_pred'][:len(rows)]
                np.testing.assert_allclose(old, values['base'], rtol=1e-5, atol=1e-5)
        check = stats(h_pred['retrace'] - h_pred['base'])
        assert check['max_abs'] < 3e-5
        deltas = {k: stats(v - h_pred['retrace']) for k, v in h_pred.items() if k != 'base'}
        arrays = dict(h_rows=h_rows, id_rows=id_rows, id_pred=id_pred['base'], **h_pred)
        np.savez(args.out / (side + '.npz'), **arrays)
        fingerprint = sha256(b''.join(v.astype('<f8').tobytes() for v in arrays.values())).hexdigest()
        out['fits'][side] = dict(name=path.name, n=config['n'], seed=config['seed'], draw=config['draw'],
                                 array_sha256=fingerprint, id_mean=float(id_pred['base'].mean()),
                                 max_id_change=0., base=stats(h_pred['base']), retrace_gap=check,
                                 h_changes=deltas, rank_one_max_error=proof)
        predictions.append(h_pred)
        print(f'{side}: {path.name} finished', file=sys.stderr, flush=True)
    a, b = predictions
    out['mean_anchor'] = estimate_shift(a['base'][None], b['base'][None])
    out['id_change'] = out['fits']['b']['id_mean'] - out['fits']['a']['id_mean']
    for name in ('swap_pre', 'swap_post'):
        out[name] = effects(a, b, name)
    report = json.dumps(out, indent=2, allow_nan=False)
    (args.out / 'report.json').write_text(report + '\n')
    print(report)


if __name__ == '__main__':
    main()
