"""Edge-list implementation of the LayerNorm ALIGNN used for PC-6824.

Match the parameter ordering and names of the public LayerNorm fork for
independent weight and backward-pass checks. No DGL runtime needed here.
"""
from hashlib import sha256
import json
from typing import NamedTuple
from zipfile import ZipFile

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


JARVIS_DIGEST = 'ed6c21c073bf2850a5f626e985d90779f52d50d542c01a4d4e890b8458ded578'


def cgcnn_table(wheel):
    if sha256(wheel.read_bytes()).hexdigest() != JARVIS_DIGEST:
        raise ValueError('Expected jarvis-tools 2024.4.20 wheel')
    with ZipFile(wheel) as jarvis:
        data = json.loads(jarvis.read('jarvis/core/atom_init.json'))
    rows = [data[str(i)] for i in range(1, 101)]
    return torch.tensor([[0.0] * 92] + rows, dtype=torch.float32)


class GraphBatch(NamedTuple):
    species: torch.Tensor
    crystal: torch.Tensor
    sizes: torch.Tensor
    src: torch.Tensor
    dst: torch.Tensor
    length: torch.Tensor
    left: torch.Tensor
    right: torch.Tensor
    cosine: torch.Tensor

    def to(self, device):
        return GraphBatch(*(x.to(device) for x in self))


def line_graph(src, dst, n):
    """Pair every bond ending at site j with every bond starting at j."""
    incoming = np.argsort(dst, kind='stable')
    indegree = np.bincount(dst, minlength=n)
    count = indegree[src]
    right = np.repeat(np.arange(len(src)), count)
    base = np.cumsum(indegree) - indegree
    local = np.arange(len(right)) - (np.cumsum(count) - count)[right]
    left = incoming[base[src[right]] + local]
    # DGL 1.1.2 keeps reverse bonds but never pairs an edge with itself,
    # including when a periodic image produces a same-site edge.
    distinct = left != right
    return left[distinct], right[distinct]


def batch_graphs(graphs):
    z, sources, destinations, offsets = zip(*graphs)
    sizes = np.array([len(entry) for entry in z], dtype=np.int64)
    starts = np.cumsum(sizes) - sizes
    src = np.concatenate([a + b for a, b in zip(sources, starts)])
    dst = np.concatenate([a + b for a, b in zip(destinations, starts)])
    species = np.concatenate(z).astype(np.int64, copy=False)
    crystal = np.repeat(np.arange(len(sizes)), sizes)
    left, right = line_graph(src, dst, len(species))
    r = torch.from_numpy(np.concatenate(offsets))
    length = torch.linalg.vector_norm(r, dim=1)
    left = torch.from_numpy(left)
    right = torch.from_numpy(right)
    dot = (-r[left] * r[right]).sum(1)
    cosine = (dot / (length[left] * length[right])).clamp(-1, 1)
    return GraphBatch(torch.from_numpy(species), torch.from_numpy(crystal), torch.from_numpy(sizes),
                      torch.from_numpy(src), torch.from_numpy(dst), length, left, right, cosine)


class Expansion(nn.Module):
    def __init__(self, bottom, top, count):
        super().__init__()
        self.register_buffer('centers', torch.linspace(bottom, top, count))
        self.gamma = float(1 / np.diff(self.centers.numpy()).mean())

    def forward(self, values):
        return (-self.gamma * (values[:, None] - self.centers).square()).exp()


class Embedding(nn.Module):
    def __init__(self, inputs, outputs):
        super().__init__()
        self.layer = nn.Sequential(nn.Linear(inputs, outputs), nn.LayerNorm(outputs), nn.SiLU())

    def forward(self, features):
        return self.layer(features)


def segment_sum(values, index, count):
    result = values.new_zeros((count, values.shape[1]))
    return result.index_add_(0, index, values)


class GatedConv(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.src_gate = nn.Linear(width, width)
        self.dst_gate = nn.Linear(width, width)
        self.edge_gate = nn.Linear(width, width)
        self.bn_edges = nn.LayerNorm(width)
        self.src_update = nn.Linear(width, width)
        self.dst_update = nn.Linear(width, width)
        self.bn_nodes = nn.LayerNorm(width)

    def forward(self, nodes, edges, src, dst, *, update_edges=True):
        gate_input = self.src_gate(nodes).index_select(0, src) + self.dst_gate(nodes).index_select(0, dst)
        gate_input = gate_input + self.edge_gate(edges)
        weight = gate_input.sigmoid()
        neighbors = self.dst_update(nodes).index_select(0, src)
        received = segment_sum(weight * neighbors, dst, len(nodes))
        received = received / (segment_sum(weight, dst, len(nodes)) + 1e-6)
        nodes = nodes + F.silu(self.bn_nodes(self.src_update(nodes) + received))
        if update_edges:
            edges = edges + F.silu(self.bn_edges(gate_input))
        return nodes, edges


class AlternatingBlock(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.node_update = GatedConv(width)
        self.edge_update = GatedConv(width)

    def forward(self, graph, x, y, z, *, last):
        x, y = self.node_update(x, y, graph.src, graph.dst)
        y, z = self.edge_update(y, z, graph.left, graph.right, update_edges=not last)
        return x, y, z


class ALIGNN(nn.Module):
    def __init__(self, width=256, embedding=64, n_radial=80, n_angle=40):
        super().__init__()
        self.atom_embedding = Embedding(92, width)
        self.edge_embedding = nn.Sequential(Expansion(0, 8, n_radial),
                                            Embedding(n_radial, embedding), Embedding(embedding, width))
        self.angle_embedding = nn.Sequential(Expansion(-1, 1, n_angle),
                                             Embedding(n_angle, embedding), Embedding(embedding, width))
        self.alignn_layers = nn.ModuleList(AlternatingBlock(width) for _ in range(2))
        self.gcn_layers = nn.ModuleList(GatedConv(width) for _ in range(2))
        self.fc = nn.Linear(width, 1)

    def forward(self, graph, elements):
        x = self.atom_embedding(elements[graph.species])
        y = self.edge_embedding(graph.length)
        z = self.angle_embedding(graph.cosine)
        for i, block in enumerate(self.alignn_layers):
            x, y, z = block(graph, x, y, z, last=i == len(self.alignn_layers) - 1)
        for i, layer in enumerate(self.gcn_layers):
            x, y = layer(x, y, graph.src, graph.dst, update_edges=i < len(self.gcn_layers) - 1)
        pooled = segment_sum(x, graph.crystal, len(graph.sizes)) / graph.sizes[:, None]
        return self.fc(pooled).flatten()


def optimizer_for(model, steps_per_epoch, epochs, max_lr=0.001, decay=1e-5):
    regular, exempt = [], []
    for name, parameter in model.named_parameters():
        skip = any(k in name for k in ('bias', 'bn', 'norm'))
        (exempt if skip else regular).append(parameter)
    opt = torch.optim.AdamW([{'params': regular}, {'params': exempt, 'weight_decay': 0.0}],
                            lr=max_lr, weight_decay=decay)
    lr = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=max_lr, epochs=epochs,
                                              steps_per_epoch=steps_per_epoch, pct_start=0.3)
    return opt, lr
