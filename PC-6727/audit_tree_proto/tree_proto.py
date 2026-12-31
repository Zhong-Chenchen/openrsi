#!/usr/bin/env python3
"""Small exact checks for a spanning-tree mixture of pairwise mass ratios.

The model is

    p_mix(x) = prod_i p_i(x_i) * tau(W * R(x)) / tau(W),

where R_ij = p_ij/(p_i p_j), W is a fixed graph of non-negative edge weights,
and tau is any cofactor of the weighted graph Laplacian.  For a fixed tree the
same expression is the usual product of edge ratios.  This file deliberately
enumerates all assignments and all spanning trees for n <= 8 so that the
matrix-tree calculation has an independent exact check.

It also checks a two-layer zero model.  A binary activity mask uses the same
tree mixture.  Conditional on a mask, positive marks on active nodes use a
tree mixture with their own marginal mark distributions.  The construction is
only used on complete graphs in the mask test, so every active induced graph is
connected and the conditional mark law is defined for every mask.
"""

from __future__ import annotations

import csv
import itertools
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np


ROOT = Path(__file__).resolve().parent


Edge = Tuple[int, int]


def all_assignments(states: Sequence[int]) -> Iterable[Tuple[int, ...]]:
    return itertools.product(*(range(k) for k in states))


def edge_key(edge: Edge) -> Edge:
    i, j = edge
    return (i, j) if i < j else (j, i)


def is_tree(n: int, edges: Sequence[Edge]) -> bool:
    if len(edges) != n - 1:
        return False
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i, j in edges:
        ri, rj = find(i), find(j)
        if ri == rj:
            return False
        parent[ri] = rj
    root = find(0)
    return all(find(i) == root for i in range(n))


def spanning_trees(n: int, edges: Sequence[Edge]) -> List[Tuple[Edge, ...]]:
    edges = [edge_key(e) for e in edges]
    out: List[Tuple[Edge, ...]] = []
    for chosen in itertools.combinations(edges, n - 1):
        if is_tree(n, chosen):
            out.append(tuple(chosen))
    return out


def laplacian_cofactor(n: int, edges: Sequence[Edge], edge_values: Dict[Edge, float]) -> float:
    if n <= 1:
        return 1.0
    lap = np.zeros((n, n), dtype=float)
    for e in edges:
        i, j = edge_key(e)
        value = float(edge_values[e])
        lap[i, i] += value
        lap[j, j] += value
        lap[i, j] -= value
        lap[j, i] -= value
    sign, logdet = np.linalg.slogdet(lap[:-1, :-1])
    if sign <= 0:
        raise ValueError(f"non-positive Laplacian cofactor: sign={sign}, edges={edges}")
    return float(math.exp(logdet))


def tau_by_enumeration(n: int, edges: Sequence[Edge], edge_values: Dict[Edge, float]) -> float:
    total = 0.0
    for tree in spanning_trees(n, edges):
        product = 1.0
        for e in tree:
            product *= edge_values[e]
        total += product
    return total


def tree_mix_mass(
    x: Sequence[int],
    marginals: Sequence[np.ndarray],
    edges: Sequence[Edge],
    weights: Dict[Edge, float],
    ratios: Dict[Edge, np.ndarray],
) -> float:
    p0 = 1.0
    for i, state in enumerate(x):
        p0 *= float(marginals[i][state])
    edge_values = {
        e: float(weights[e]) * float(ratios[e][x[e[0]], x[e[1]]])
        for e in edges
    }
    denominator = laplacian_cofactor(len(marginals), edges, weights)
    numerator = laplacian_cofactor(len(marginals), edges, edge_values)
    return p0 * numerator / denominator


def tree_mix_mass_enum(
    x: Sequence[int],
    marginals: Sequence[np.ndarray],
    edges: Sequence[Edge],
    weights: Dict[Edge, float],
    ratios: Dict[Edge, np.ndarray],
) -> float:
    p0 = math.prod(float(marginals[i][state]) for i, state in enumerate(x))
    z = tau_by_enumeration(len(marginals), edges, weights)
    numerator = 0.0
    for tree in spanning_trees(len(marginals), edges):
        product = 1.0
        for e in tree:
            product *= weights[e] * ratios[e][x[e[0]], x[e[1]]]
        numerator += product
    return p0 * numerator / z


def binary_pair_ratio(pi: float, pj: float, delta: float) -> np.ndarray:
    q = np.array(
        [
            [(1.0 - pi) * (1.0 - pj) + delta, (1.0 - pi) * pj - delta],
            [pi * (1.0 - pj) - delta, pi * pj + delta],
        ],
        dtype=float,
    )
    if np.any(q <= 0.0):
        raise ValueError(f"invalid binary pair table for delta={delta}: {q}")
    p = np.array([1.0 - pi, pi])[:, None] * np.array([1.0 - pj, pj])[None, :]
    if not np.allclose(q.sum(axis=1), p.sum(axis=1)) or not np.allclose(q.sum(axis=0), p.sum(axis=0)):
        raise AssertionError("binary pair does not preserve margins")
    return q / p


def centered_mark_ratio(pi: np.ndarray, pj: np.ndarray, theta: float) -> np.ndarray:
    """A finite-support pair ratio with exact margins.

    a and b are bounded centered scores under the supplied margins.  The
    perturbation 1 + theta*a*b is used only when it is strictly positive.
    """
    a = np.linspace(-1.0, 1.0, len(pi))
    b = np.linspace(-1.0, 1.0, len(pj))
    a -= np.dot(pi, a)
    b -= np.dot(pj, b)
    ratio = 1.0 + theta * a[:, None] * b[None, :]
    if np.min(ratio) <= 0.0:
        raise ValueError("mark ratio is not positive")
    if not np.allclose(np.dot(pi, ratio), np.ones(len(pj)), atol=1e-12):
        raise AssertionError("row-centering failed")
    if not np.allclose(np.dot(ratio, pj), np.ones(len(pi)), atol=1e-12):
        raise AssertionError("column-centering failed")
    return ratio


def permutation_check(
    n: int,
    states: Sequence[int],
    marginals: Sequence[np.ndarray],
    edges: Sequence[Edge],
    weights: Dict[Edge, float],
    ratios: Dict[Edge, np.ndarray],
) -> Dict[str, float]:
    perm = tuple(reversed(range(n)))
    p_m = [marginals[i] for i in perm]
    edges_m = [edge_key((perm.index(i), perm.index(j))) for i, j in edges]
    weights_m = {edge_key((perm.index(i), perm.index(j))): weights[edge_key((i, j))] for i, j in edges}
    ratios_m = {}
    for i, j in edges:
        ni, nj = perm.index(i), perm.index(j)
        new_edge = edge_key((ni, nj))
        old_ratio = ratios[edge_key((i, j))]
        # tree_mix_mass always indexes a table by the ordered edge endpoints.
        # If the permutation reverses the old endpoint order, transpose the
        # pair table along with the labels.
        old_order_at_new = (perm[new_edge[0]], perm[new_edge[1]])
        if old_order_at_new[0] < old_order_at_new[1]:
            ratios_m[new_edge] = old_ratio
        else:
            ratios_m[new_edge] = old_ratio.T
    max_abs = 0.0
    max_rel = 0.0
    for x in all_assignments(states):
        y = tuple(x[perm[k]] for k in range(n))
        a = tree_mix_mass(x, marginals, edges, weights, ratios)
        b = tree_mix_mass(y, p_m, edges_m, weights_m, ratios_m)
        max_abs = max(max_abs, abs(a - b))
        max_rel = max(max_rel, abs(a - b) / max(a, b, 1e-300))
    return {"max_abs": max_abs, "max_rel": max_rel}


def check_graph_case(name: str, marginals: Sequence[np.ndarray], edges: Sequence[Edge], weights: Dict[Edge, float], ratios: Dict[Edge, np.ndarray]) -> Dict[str, object]:
    n = len(marginals)
    states = [len(p) for p in marginals]
    trees = spanning_trees(n, edges)
    tau_enum = tau_by_enumeration(n, edges, weights)
    tau_det = laplacian_cofactor(n, edges, weights)
    max_formula_error = 0.0
    total = 0.0
    one_marginal_error = 0.0
    one_marginals = [np.zeros(k, dtype=float) for k in states]
    for x in all_assignments(states):
        m_det = tree_mix_mass(x, marginals, edges, weights, ratios)
        m_enum = tree_mix_mass_enum(x, marginals, edges, weights, ratios)
        max_formula_error = max(max_formula_error, abs(m_det - m_enum))
        total += m_det
        for i, state in enumerate(x):
            one_marginals[i][state] += m_det
    for expected, observed in zip(marginals, one_marginals):
        one_marginal_error = max(one_marginal_error, float(np.max(np.abs(expected - observed))))
    perm = permutation_check(n, states, marginals, edges, weights, ratios)
    return {
        "name": name,
        "n": n,
        "state_sizes": states,
        "edge_count": len(edges),
        "tree_count": len(trees),
        "tau_enum": tau_enum,
        "tau_det": tau_det,
        "tau_abs_error": abs(tau_enum - tau_det),
        "max_mass_formula_abs_error": max_formula_error,
        "total_mass": total,
        "normalization_abs_error": abs(total - 1.0),
        "max_one_marginal_abs_error": one_marginal_error,
        "permutation": perm,
    }


def make_binary_case(n: int, dense: bool) -> Tuple[List[np.ndarray], List[Edge], Dict[Edge, float], Dict[Edge, np.ndarray]]:
    probs = np.linspace(0.22, 0.68, n)
    marginals = [np.array([1.0 - p, p]) for p in probs]
    if dense:
        edges = [e for e in itertools.combinations(range(n), 2)]
    else:
        edges = [edge_key((i, i + 1)) for i in range(n - 1)]
        if n >= 4:
            edges.append((0, 2))
            edges.append((1, 3))
    weights = {e: 0.7 + 0.11 * (e[0] + 2 * e[1]) for e in edges}
    ratios = {}
    for e in edges:
        pi, pj = probs[e[0]], probs[e[1]]
        bound = min((1.0 - pi) * pj, pi * (1.0 - pj), pi * pj, (1.0 - pi) * (1.0 - pj))
        ratios[e] = binary_pair_ratio(pi, pj, 0.18 * bound)
    return marginals, edges, weights, ratios


def make_count_case(n: int) -> Tuple[List[np.ndarray], List[Edge], Dict[Edge, float], Dict[Edge, np.ndarray]]:
    # Finite NB-like margins on 0,...,4.  The renormalized probabilities are
    # intentionally non-identical, so the test is not relying on equal margins.
    marginals = []
    for i in range(n):
        raw = np.array([1.0, 0.75 + 0.08 * i, 0.45 + 0.03 * i, 0.22 + 0.02 * i, 0.08 + 0.01 * i])
        marginals.append(raw / raw.sum())
    edges = [e for e in itertools.combinations(range(n), 2)]
    weights = {e: 0.9 + 0.07 * (1 + e[0] + e[1]) for e in edges}
    ratios = {}
    for e in edges:
        ratios[e] = centered_mark_ratio(marginals[e[0]], marginals[e[1]], 0.55 + 0.02 * (e[0] + e[1]))
    return marginals, edges, weights, ratios


def positive_mark_marginal(mean: float, kmax: int = 6) -> np.ndarray:
    if mean < 1.0 or mean > kmax:
        raise ValueError(f"mean {mean} outside positive support [1,{kmax}]")
    out = np.zeros(kmax, dtype=float)
    lo = int(math.floor(mean))
    if lo == kmax:
        out[-1] = 1.0
    else:
        out[lo - 1] = lo + 1.0 - mean
        out[lo] = mean - lo
    return out


def mask_and_mark_check() -> Dict[str, object]:
    n = 4
    x = np.array([1.0, 2.0, 4.0, 8.0])
    beta = 0.5
    alpha = 0.8
    active_prob = np.array([0.80, 0.70, 0.60, 0.50])
    mask_marginals = [np.array([1.0 - q, q]) for q in active_prob]
    mask_edges = [e for e in itertools.combinations(range(n), 2)]
    mask_weights = {e: 1.0 + 0.13 * (e[0] + 2 * e[1]) for e in mask_edges}
    mask_ratios = {
        e: binary_pair_ratio(active_prob[e[0]], active_prob[e[1]], 0.10 * min(
            (1 - active_prob[e[0]]) * active_prob[e[1]],
            active_prob[e[0]] * (1 - active_prob[e[1]]),
        ))
        for e in mask_edges
    }
    mask_check = check_graph_case("binary_activity_mask", mask_marginals, mask_edges, mask_weights, mask_ratios)

    target_unconditional_mean = alpha * x**beta
    conditional_means = target_unconditional_mean / active_prob
    mark_marginals = [positive_mark_marginal(float(m), 6) for m in conditional_means]

    # Use the complete geographic graph in this proof-of-concept so each active
    # induced graph is connected.  The sparse-graph extension requires a forest
    # law or a connected-component convention and is recorded as future work.
    mark_edge_tables = {
        e: centered_mark_ratio(mark_marginals[e[0]], mark_marginals[e[1]], 0.10)
        for e in mask_edges
    }
    full_joint_mass = 0.0
    unconditional_means = np.zeros(n, dtype=float)
    conditional_norm_max_error = 0.0
    conditional_marginal_max_error = 0.0
    for z in all_assignments([2] * n):
        pz = tree_mix_mass(z, mask_marginals, mask_edges, mask_weights, mask_ratios)
        active = [i for i, zi in enumerate(z) if zi == 1]
        if not active:
            conditional_norm_max_error = max(conditional_norm_max_error, abs(1.0 - 1.0))
            full_joint_mass += pz
            continue
        if len(active) == 1:
            mark_total = 1.0
            mark_mean = np.array([float(np.dot(mark_marginals[active[0]], np.arange(1, 7)))])
        else:
            sub_edges = [e for e in mask_edges if e[0] in active and e[1] in active]
            sub_marginals = [mark_marginals[i] for i in active]
            index = {node: k for k, node in enumerate(active)}
            sub_edges = [edge_key((index[e[0]], index[e[1]])) for e in sub_edges]
            sub_weights = {e: mask_weights[edge_key((active[e[0]], active[e[1]]))] for e in sub_edges}
            sub_ratios = {e: mark_edge_tables[edge_key((active[e[0]], active[e[1]]))] for e in sub_edges}
            mark_total = 0.0
            mark_mean = np.zeros(len(active), dtype=float)
            for y in all_assignments([len(p) for p in sub_marginals]):
                py = tree_mix_mass(y, sub_marginals, sub_edges, sub_weights, sub_ratios)
                mark_total += py
                for k, state in enumerate(y):
                    mark_mean[k] += py * (state + 1)
        conditional_norm_max_error = max(conditional_norm_max_error, abs(mark_total - 1.0))
        for k, node in enumerate(active):
            conditional_marginal_max_error = max(
                conditional_marginal_max_error,
                abs(mark_mean[k] - conditional_means[node]),
            )
            unconditional_means[node] += pz * mark_mean[k]
        full_joint_mass += pz * mark_total

    return {
        "n": n,
        "beta": beta,
        "alpha": alpha,
        "active_prob": active_prob.tolist(),
        "target_unconditional_mean": target_unconditional_mean.tolist(),
        "conditional_mark_mean": conditional_means.tolist(),
        "mask": mask_check,
        "full_joint_mass": full_joint_mass,
        "full_joint_normalization_abs_error": abs(full_joint_mass - 1.0),
        "conditional_mark_normalization_abs_error": conditional_norm_max_error,
        "conditional_mark_mean_abs_error": conditional_marginal_max_error,
        "unconditional_mean_abs_error": float(np.max(np.abs(unconditional_means - target_unconditional_mean))),
        "unconditional_means": unconditional_means.tolist(),
    }


def sparse_induced_mask_failure() -> Dict[str, object]:
    """Record why a sparse induced active graph needs an extra convention.

    On a geographic chain, the active set {0, 3} has no induced edge.  A
    spanning-tree mark layer on the active nodes therefore has zero tree
    normalizer.  This is a structural failure, not a floating-point failure.
    """
    n = 4
    edges = [(0, 1), (1, 2), (2, 3)]
    active = (0, 3)
    induced = [e for e in edges if e[0] in active and e[1] in active]
    try:
        count = len(spanning_trees(len(active), induced))
        if count == 0:
            raise ValueError("active induced graph has no spanning tree")
    except ValueError as exc:
        return {
            "status": "expected_structural_failure",
            "graph": "chain_0-1-2-3",
            "active_nodes": list(active),
            "induced_edges": induced,
            "message": str(exc),
            "implication": "use a complete/connected active graph, a forest law, or an explicit cross-component mark convention",
        }
    return {"status": "unexpected_success", "induced_edges": induced}


def main() -> None:
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("MKL_NUM_THREADS", "1")
    cases = []
    for n in (4, 6, 8):
        marginals, edges, weights, ratios = make_binary_case(n, dense=False)
        cases.append(check_graph_case(f"binary_sparse_{n}", marginals, edges, weights, ratios))
    for n in (4, 6):
        marginals, edges, weights, ratios = make_binary_case(n, dense=True)
        cases.append(check_graph_case(f"binary_complete_{n}", marginals, edges, weights, ratios))
    marginals, edges, weights, ratios = make_count_case(4)
    cases.append(check_graph_case("finite_count_complete_4", marginals, edges, weights, ratios))
    mask = mask_and_mark_check()

    result = {
        "method": "fixed_graph_spanning_tree_mixture",
        "formula": "prod_i p_i(x_i) * tau(W*R(x))/tau(W)",
        "literature_scope": "Kirshner 2007 tree-averaged copulas and precipitation hurdle; exact prior art",
        "cases": cases,
        "mask_mark": mask,
        "sparse_mask_failure": sparse_induced_mask_failure(),
    }
    (ROOT / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    with (ROOT / "checks.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "name", "n", "edge_count", "tree_count", "tau_abs_error",
            "max_mass_formula_abs_error", "normalization_abs_error",
            "max_one_marginal_abs_error", "permutation_max_abs", "permutation_max_rel",
        ])
        for row in cases:
            writer.writerow([
                row["name"], row["n"], row["edge_count"], row["tree_count"],
                row["tau_abs_error"], row["max_mass_formula_abs_error"],
                row["normalization_abs_error"], row["max_one_marginal_abs_error"],
                row["permutation"]["max_abs"], row["permutation"]["max_rel"],
            ])
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
