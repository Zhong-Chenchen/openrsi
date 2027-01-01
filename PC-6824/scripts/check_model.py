"""Compare our PyTorch path to the pinned author's DGL classes, CPU only."""
import ast
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Optional, Tuple, Union

import dgl
import dgl.function as fn
from dgl.nn import AvgPooling
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from alignn_model import ALIGNN, batch_graphs, cgcnn_table
from crystal_graph import CrystalGraphs


UPSTREAM = {
    'utils.py': ('4bb755aaf8dc097f116db0dd123bdbce682a3ca9602f72c2956f7282e79ab7f5',
                 ['RBFExpansion']),
    'alignn_layernorm.py': ('acfaf431be6d2850926729fa8b0bf95c0565a7a97b2b5f539554668e1fc72c3d',
                            ['EdgeGatedGraphConv', 'ALIGNNConv', 'MLPLayer', 'ALIGNN'])
}


def reference():
    # Evaluate just the inspected, digest-locked model classes. Supply configuration
    # fields directly, avoiding dependency on the fork's old Pydantic package.
    scope = dict(torch=torch, nn=nn, F=F, dgl=dgl, fn=fn, np=np, AvgPooling=AvgPooling,
                 Tuple=Tuple, Union=Union, Optional=Optional, ALIGNNConfig=SimpleNamespace)
    for file, (digest, names) in UPSTREAM.items():
        source = (Path('local/li-alignn/alignn/models') / file).read_bytes()
        if sha256(source).hexdigest() != digest:
            raise ValueError('Unrecognized upstream revision')
        classes = [obj for obj in ast.parse(source).body
                   if isinstance(obj, ast.ClassDef) and obj.name in names]
        assert [obj.name for obj in classes] == names
        exec(compile(ast.Module(body=classes, type_ignores=[]), file, 'exec'), scope)
    config = SimpleNamespace(classification=False, atom_input_features=92, edge_input_features=80,
                             triplet_input_features=40, hidden_features=256, embedding_features=64,
                             alignn_layers=2, gcn_layers=2, output_features=1, link='identity')
    with redirect_stdout(io.StringIO()):
        return scope['ALIGNN'](config)


def dgl_batch(items, table):
    graphs, lines = [], []
    for species, src, dst, vectors in items:
        graph = dgl.graph((src, dst), num_nodes=len(species))
        graph.ndata['atom_features'] = table[torch.from_numpy(species)]
        r = torch.from_numpy(vectors)
        graph.edata['r'] = r
        line = graph.line_graph(shared=True)
        a, b = line.edges()
        left, right = -r[a], r[b]
        cosine = (left * right).sum(1) / (left.norm(dim=1) * right.norm(dim=1))
        line.edata['h'] = cosine.clamp(-1, 1)
        graphs.append(graph)
        lines.append(line)
    return dgl.batch(graphs), dgl.batch(lines)


def compare(graphs, rows, dtype):
    torch.manual_seed(123)
    target = reference().to(dtype)
    torch.manual_seed(123)
    local = ALIGNN().to(dtype)
    expected, actual = target.state_dict(), local.state_dict()
    assert list(expected) == list(actual)
    for name in expected:
        torch.testing.assert_close(actual[name], expected[name], rtol=0, atol=0)
    items = [graphs[i] for i in rows]
    table = cgcnn_table(Path('local/web/jarvis.whl')).to(dtype)
    batch = batch_graphs(items)
    pair = dgl_batch(items, table)
    if dtype == torch.float64:
        batch = batch._replace(length=batch.length.double(), cosine=batch.cosine.double())
        # Compare in double with the same double recomputation of bond lengths.
        pair[0].edata['r'] = pair[0].edata['r'].double()
        pair[1].edata['h'] = pair[1].edata['h'].double()
        lengths = pair[0].edata['r'].norm(dim=1)
        batch = batch._replace(length=lengths)
    a, b = pair[1].edges()
    edge_count = len(batch.src)
    reference_order = torch.argsort(a * edge_count + b)
    local_order = torch.argsort(batch.left * edge_count + batch.right)
    assert torch.equal(batch.left[local_order], a[reference_order])
    assert torch.equal(batch.right[local_order], b[reference_order])
    torch.testing.assert_close(batch.cosine[local_order], pair[1].edata['h'][reference_order],
                               rtol=0, atol=0)
    y1, y2 = target(pair).flatten(), local(batch, table)
    tol = 1e-11 if dtype == torch.float64 else 3e-5
    torch.testing.assert_close(y1, y2, atol=tol, rtol=tol)
    # Unequal coefficients ensure that permutation and batching errors are visible.
    weights = torch.linspace(-0.7, 1.3, len(rows), dtype=dtype)
    (y1 * weights).sum().backward()
    (y2 * weights).sum().backward()
    checked, unused, biggest = 0, 0, 0.0
    for name, param in target.named_parameters():
        a, b = param.grad, local.get_parameter(name).grad
        if a is None or b is None:
            assert a is None and b is None
            unused += 1
            continue
        torch.testing.assert_close(a, b, atol=tol, rtol=tol)
        biggest = max(biggest, (a-b).abs().max().item())
        checked += 1
    return dict(dtype=str(dtype), rows=rows, atoms=len(batch.species), bonds=edge_count,
                triplets=len(batch.cosine), max_prediction_error=(y1-y2).detach().abs().max().item(),
                max_gradient_error=biggest, tensors_checked=checked, unused_gradients=unused,
                parameters=sum(p.numel() for p in local.parameters()))


def main():
    torch.set_num_threads(1)
    cache = Path('local/oqmd')
    graphs = CrystalGraphs(cache)
    has_h = np.load(cache / 'has_h.npy')
    small_h = np.flatnonzero(has_h & (np.diff(graphs.ptr) <= 8))[:2].tolist()
    rows = [0, 1, 2] + small_h
    assert len(rows) == 5
    print(json.dumps(dict(dgl=dgl.__version__, torch=torch.__version__,
                          checks=[compare(graphs, rows, dtype) for dtype in (torch.float64, torch.float32)]),
                     indent=2))


if __name__ == '__main__':
    main()
