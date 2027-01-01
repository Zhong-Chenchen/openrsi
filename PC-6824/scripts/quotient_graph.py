"""Exact structural quotient of one periodic multigraph, preserving every atom.

The weights on line-graph arcs are per target representative. The original
number of arcs is sum(angle_mult * bond_mult[right]). No network is imported.
"""
from __future__ import annotations

from typing import NamedTuple

import numpy as np
import torch


class QuotientGraph(NamedTuple):
    species: np.ndarray
    src: np.ndarray
    dst: np.ndarray
    length: np.ndarray
    bond_mult: np.ndarray
    left: np.ndarray
    right: np.ndarray
    cosine: np.ndarray
    angle_mult: np.ndarray


def _geometry(src, dst, vectors, atom_count):
    """Compute CPU float32 lengths and angles, in nondecreasing right-edge order."""
    degree = np.bincount(dst, minlength=atom_count)
    incoming = np.split(np.argsort(dst, kind='stable'), np.cumsum(degree)[:-1])
    left = np.concatenate([incoming[atom] for atom in src])
    right = np.repeat(np.arange(len(src)), degree[src])
    keep = left != right
    left, right = left[keep], right[keep]
    r = torch.from_numpy(vectors)
    norm = torch.linalg.vector_norm(r, dim=1)
    product = (-r[left] * r[right]).sum(dim=1)
    cos = (product / (norm[left] * norm[right])).clamp(-1, 1)
    return norm.numpy(), left, right, cos.numpy()


def _intern(keys):
    table = {}
    labels = np.fromiter((table.setdefault(key, len(table)) for key in keys), dtype=np.int64)
    return labels, len(table)


def _partition(src, dst, length, left, right, cosine):
    """Refine bond classes by full multisets, including repeated incoming arcs."""
    labels, count = _intern(zip(src.tolist(), dst.tolist(), length.view(np.uint32).tolist()))
    sizes = [count]
    ends = np.cumsum(np.bincount(right, minlength=len(src)))
    starts = np.r_[0, ends[:-1]]
    bits = cosine.view(np.uint32).astype(np.int64)
    while True:
        # Pack the source class and exact cosine bits into one sortable word.
        keys = (labels[left] << 32) | bits
        ordered = keys[np.lexsort((keys, right))]
        signatures = ((color, ordered[lo:hi].tobytes())
                      for color, lo, hi in zip(labels, starts, ends))
        new_labels, new_count = _intern(signatures)
        if new_count == count:
            # Old labels participate in the signature, so a tie in count
            # proves stability. Both labelings use first-occurrence order.
            return labels, ordered, sizes
        labels, count = new_labels, new_count
        sizes.append(count)


def _representative_arcs(labels, representatives, right, sorted_keys):
    """Run-length encode the incoming list for one bond per stable class."""
    selected = right == representatives[labels[right]]
    dest = labels[right[selected]]
    words = sorted_keys[selected]
    if len(words) == 0:
        return words, dest, np.empty(0, dtype=np.float32), words.copy()
    change = (dest[1:] != dest[:-1]) | (words[1:] != words[:-1])
    starts = np.r_[0, np.flatnonzero(change) + 1]
    count = np.diff(np.r_[starts, len(words)])
    source = words[starts] >> 32
    cos = (words[starts] & 0xffffffff).astype(np.uint32).view(np.float32)
    return source, dest[starts], cos, count


def _build(graph):
    species, src, dst, vectors = graph
    if vectors.dtype != np.float32 or vectors.shape != (len(src), 3) or not len(src):
        raise ValueError('Expected a nonempty CrystalGraphs entry with float32 vectors')
    length, left, right, cosine = _geometry(src, dst, vectors, len(species))
    labels, ordered, sizes = _partition(src, dst, length, left, right, cosine)
    _, reps, bond_mult = np.unique(labels, return_index=True, return_counts=True)
    arcs = _representative_arcs(labels, reps, right, ordered)
    result = QuotientGraph(species, src[reps], dst[reps], length[reps], bond_mult, *arcs)
    return result, labels, sizes


def quotient_graph(graph) -> QuotientGraph:
    """Return the exact quotient of a (species, src, dst, displacement) entry."""
    return _build(graph)[0]


def _audit(graph, quotient, labels, sizes):
    """Independent dense incidence oracle and member-by-member histogram check."""
    from collections import Counter

    z, src, dst, vectors = graph
    assert np.array_equal(quotient.species, z)
    assert np.array_equal(quotient.src[labels], src)
    assert np.array_equal(quotient.dst[labels], dst)
    assert np.array_equal(quotient.bond_mult, np.bincount(labels))
    incidence = src[:, None] == dst[None, :]
    np.fill_diagonal(incidence, False)
    right, left = np.nonzero(incidence)
    vectors = torch.from_numpy(vectors)
    length = torch.linalg.vector_norm(vectors, dim=1)
    dot = torch.sum(-vectors.index_select(0, torch.from_numpy(left)) *
                    vectors.index_select(0, torch.from_numpy(right)), dim=1)
    cos = torch.clamp(dot / (length[left] * length[right]), -1, 1)
    lengths = length.numpy().view(np.uint32)
    angles = cos.numpy().view(np.uint32)
    assert np.array_equal(quotient.length.view(np.uint32)[labels], lengths)
    assert len(left) == int(quotient.angle_mult @ quotient.bond_mult[quotient.right])

    # Use Python tuple keys and counters, with class IDs in sorted-key order.
    def classify(records):
        classes = {key: i for i, key in enumerate(sorted(set(records)))}
        return [classes[key] for key in records], len(classes)

    colors, count = classify(list(zip(src.tolist(), dst.tolist(), lengths.tolist())))
    history = [count]
    arcs = list(zip(left.tolist(), right.tolist(), angles.tolist()))
    while True:
        bags = [Counter() for _ in src]
        for a, b, bits in arcs:
            bags[b][colors[a], bits] += 1
        records = [(color, tuple(sorted(bag.items()))) for color, bag in zip(colors, bags)]
        refined, n_new = classify(records)
        if n_new == count:
            break
        history.append(n_new)
        colors, count = refined, n_new
    assert history == sizes
    assert len(set(zip(labels.tolist(), colors))) == len(quotient.src) == count

    # Use the proven bijection to compare each original recipient with the
    # corresponding quotient histogram, including every repeated angle.
    rename = dict(zip(labels.tolist(), colors))
    compressed = [Counter() for _ in quotient.src]
    for a, b, bits, weight in zip(quotient.left, quotient.right,
                                  quotient.cosine.view(np.uint32), quotient.angle_mult):
        key = rename[a], int(bits)
        assert key not in compressed[b] and weight > 0
        compressed[b][key] = int(weight)
    assert all(bags[e] == compressed[c] for e, c in enumerate(labels))
    return len(left), np.unique(lengths), np.unique(angles)


def _counterexamples():
    from math import exp

    # Same endpoints and short lengths, but only the x direction is collinear
    # with the long bonds. Duplicate signs model periodic self images.
    directions = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0],
                           [2, 0, 0], [-2, 0, 0]], dtype=np.float32)
    ids = np.zeros(12, dtype=np.int64)
    graph = np.array([6]), ids, ids, np.repeat(directions, 2, axis=0)
    q, labels, sizes = _build(graph)
    lines, _, _ = _audit(graph, q, labels, sizes)
    assert sizes == [2, 3] and labels[0] != labels[4] and lines == 132
    gate = [1 / (1 + exp(-v)) for v in (0, 1, 2)]
    short = gate[0] + 4 * gate[1] + 2 * gate[2]
    long = [2 * (gate[0] + gate[2]), 4 * gate[1]]
    message = [weight / (short + weight + 1e-6) for weight in long]
    assert abs(message[0] - message[1]) > .01
    examples = {'self_images': {'classes': sizes, 'line_edges': lines,
                                 'representative_incoming': int(q.angle_mult.sum()),
                                 'messages': message}}

    # The asymmetric neighbor at atom 0 is only seen at the far end after
    # a first round split has propagated along the directed chain.
    src = np.array([0, 1, 1, 2, 2])
    dst = np.array([1, 2, 2, 3, 3])
    r = directions[[4, 0, 2, 0, 2]]
    graph = np.full(4, 6), np.r_[src, dst], np.r_[dst, src], np.vstack([r, -r])
    q, labels, sizes = _build(graph)
    _audit(graph, q, labels, sizes)
    assert len(sizes) > 2 and labels[3] != labels[4]
    examples['chain'] = {'classes': sizes}

    # Two one-way bonds have no line-graph arcs and differ by a single ULP.
    r = directions[[0, 0]].copy()
    r[1, 0] = np.nextafter(np.float32(1), np.float32(2))
    graph = np.array([6, 6]), np.array([0, 0]), np.array([1, 1]), r
    q, labels, sizes = _build(graph)
    _audit(graph, q, labels, sizes)
    assert sizes == [2] and not len(q.left)
    examples['one_ulp'] = {'classes': sizes}
    return examples


def _measure(graphs, rows):
    from collections import Counter
    from time import process_time

    totals, rounds = Counter(), Counter()
    lengths, cosines = [], []
    cpu = 0.0
    for i in rows:
        graph = graphs[i]
        start = process_time()
        q, labels, sizes = _build(graph)
        cpu += process_time() - start
        line_count, distinct_lengths, distinct_cosines = _audit(graph, q, labels, sizes)
        lengths.append(distinct_lengths)
        cosines.append(distinct_cosines)
        rounds[len(sizes) - 1] += 1
        totals.update(atoms=len(graph[0]), bonds=len(labels), lines=line_count,
                      initial=sizes[0], bond_types=len(q.src), angle_types=len(q.left),
                      unchanged_bonds=int(len(q.src) == len(labels)),
                      unchanged_lines=int(len(q.left) == line_count))

    def batch_uniques(samples, size):
        return sum(len(np.unique(np.concatenate(samples[j:j + size])))
                   for j in range(0, len(samples), size))

    distinct = {size: [batch_uniques(lengths, size), batch_uniques(cosines, size)]
                for size in (1, 16, 32, 64, len(rows))}
    return {'totals': dict(totals), 'strict_splits': dict(sorted(rounds.items())),
            'retained_bonds': totals['bond_types'] / totals['bonds'],
            'retained_angles': totals['angle_types'] / totals['lines'],
            'unique_lengths_cosines': distinct, 'quotient_cpu_s': cpu}


def main():
    import argparse
    from datetime import datetime, timezone
    import json
    from pathlib import Path
    import resource
    import sys
    from crystal_graph import CrystalGraphs

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, default=Path('local/oqmd'))
    parser.add_argument('--per-group', type=int, default=128)
    parser.add_argument('--seed', type=int, default=6824)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run this structure audit with Python assertions enabled')
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    result = {'utc': datetime.now(timezone.utc).isoformat(), 'python': sys.version.split()[0],
              'torch': torch.__version__, 'numpy': np.__version__, 'seed': args.seed,
              'per_group': args.per_group, 'counterexamples': _counterexamples()}
    graphs = CrystalGraphs(args.cache)
    has_h = np.load(args.cache / 'has_h.npy', mmap_mode='r')
    rng = np.random.default_rng(args.seed)
    for name, flag in [('non_H', False), ('H', True)]:
        rows = rng.choice(np.flatnonzero(has_h == flag), args.per_group, replace=False)
        result[name] = _measure(graphs, rows)
    result['rss_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
