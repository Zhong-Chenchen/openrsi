"""Share scalar-only work through the first edge projection of each graph."""
import torch
from torch.nn import functional as F

from alignn_model import segment_sum


def _first_layer(layer, embedding, scalars, nodes, src, dst, *, update_edges=True):
    # Sorting integer bit patterns keeps every float32 distinction, including ±0.
    bits, inverse = torch.unique(scalars.contiguous().view(torch.int32), return_inverse=True)
    encoded = embedding(bits.view(torch.float32))
    projected = layer.edge_gate(encoded)
    gate = (layer.src_gate(nodes).index_select(0, src)
            + layer.dst_gate(nodes).index_select(0, dst))
    gate = gate + projected.index_select(0, inverse)
    weights = gate.sigmoid()
    neighbors = layer.dst_update(nodes).index_select(0, src)
    total = segment_sum(weights * neighbors, dst, len(nodes))
    received = total / (segment_sum(weights, dst, len(nodes)) + 1e-6)
    updated = nodes + F.silu(layer.bn_nodes(layer.src_update(nodes) + received))
    edges = None
    if update_edges:
        edges = encoded.index_select(0, inverse) + F.silu(layer.bn_edges(gate))
    return updated, edges


def shared_forward(model, graph, elements):
    """Evaluate an existing ALIGNN with per-forward reuse of fixed geometry."""
    if not len(model.alignn_layers) or any(
        x.dtype != torch.float32 or x.requires_grad for x in (graph.length, graph.cosine)
    ):
        return model(graph, elements)
    x = model.atom_embedding(elements[graph.species])
    for i, block in enumerate(model.alignn_layers):
        last = i == len(model.alignn_layers) - 1
        if i == 0:
            x, y = _first_layer(block.node_update, model.edge_embedding, graph.length,
                                x, graph.src, graph.dst)
            y, z = _first_layer(block.edge_update, model.angle_embedding, graph.cosine,
                                y, graph.left, graph.right, update_edges=not last)
        else:
            x, y, z = block(graph, x, y, z, last=last)
    for i, layer in enumerate(model.gcn_layers):
        x, y = layer(x, y, graph.src, graph.dst, update_edges=i < len(model.gcn_layers) - 1)
    pooled = segment_sum(x, graph.crystal, len(graph.sizes)) / graph.sizes[:, None]
    return model.fc(pooled).flatten()


def _check():
    """Two fixed source structures, a synthetic output cotangent, no optimizer."""
    from datetime import datetime, timezone
    import json
    from pathlib import Path
    import resource
    from time import perf_counter, process_time
    from alignn_model import ALIGNN, batch_graphs, cgcnn_table
    from crystal_graph import CrystalGraphs

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.manual_seed(6824)
    model = ALIGNN()
    table = cgcnn_table(Path('local/web/jarvis.whl'))
    graphs = CrystalGraphs(Path('local/oqmd'))
    graph = batch_graphs([graphs[0], graphs[1]])
    assert not (graph.species == 1).any()
    upstream = torch.tensor([0.75, -1.25])
    result = {'utc': datetime.now(timezone.utc).isoformat(), 'torch': torch.__version__,
              'seed': 6824, 'rows': [0, 1], 'atoms': len(graph.species),
              'bonds': len(graph.length), 'arcs': len(graph.cosine),
              'lengths': len(graph.length.view(torch.int32).unique()),
              'cosines': len(graph.cosine.view(torch.int32).unique())}

    def run(shared):
        model.zero_grad(set_to_none=True)
        wall = perf_counter()
        start = process_time()
        output = shared_forward(model, graph, table) if shared else model(graph, table)
        middle = process_time()
        output.backward(upstream)
        finish = process_time()
        timing = {'shared': shared, 'forward_cpu_s': middle - start,
                  'backward_cpu_s': finish - middle, 'wall_s': perf_counter() - wall,
                  'process_peak_KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        return output.detach(), timing

    expected, _ = run(False)
    gradients = {key: p.grad.detach().clone() for key, p in model.named_parameters()
                 if p.grad is not None}
    actual, _ = run(True)
    assert set(gradients) == {key for key, p in model.named_parameters() if p.grad is not None}
    result['original_output'] = expected.tolist()
    result['shared_output'] = actual.tolist()
    result['max_output_abs'] = (actual - expected).abs().max().item()
    error = reference = 0.0
    maxima = {}
    for name, parameter in model.named_parameters():
        if name in gradients:
            grad = gradients[name].double()
            diff = parameter.grad.double() - grad
            error += diff.square().sum().item()
            reference += grad.square().sum().item()
            maxima[name] = diff.abs().max().item()
    result['gradient_tensors'] = len(gradients)
    result['gradient_rel_l2'] = (error / reference) ** 0.5
    result['max_gradient_abs'] = max(maxima.values())
    result['max_gradient_tensor'] = max(maxima, key=maxima.get)
    del gradients
    result['timings'] = [run(shared)[1] for shared in (False, True, True, False)]
    result['rss_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, indent=2, allow_nan=False), flush=True)
    assert result['max_output_abs'] < 1e-5 and result['gradient_rel_l2'] < 1e-4


if __name__ == '__main__':
    _check()
