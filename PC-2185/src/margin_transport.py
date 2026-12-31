"""Reconcile common-support PPML and conditional-pair changes using balanced fitted flows."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import resource

import numpy as np

from pair_effects import fit_pair, restrict_margins, weighted_blocks
from selection_common_support import write_output
from temporal_bootstrap import PERIODS, balance, fit, setup
from tlc_panel import GEOMETRY, SAMPLES, zone_centroids
from validate_tlc_inputs import digest_file
from verify_london_independent import read_inputs

ROOT = Path(".cache/london_14159")
COMPARISONS = ((2019, 2023), (2023, 2025), (2019, 2025), (2024, 2025))


def project(y, x, support):
    return fit(y.sum(1), y.sum(0), float(np.sum(y * x)), x, support)[0]


def transport(kernel, target):
    """Rake the pair-adjusted fitted kernel to a chosen pair of marginal vectors."""
    rows = target.sum(1)
    cols = target.sum(0)
    u, v, _, _ = balance(kernel, rows, cols, initial=np.ones_like(cols))
    fitted = u[:, None] * kernel * v[None, :]
    residuals = [np.abs(fitted.sum(axis) - target.sum(axis)) / np.maximum(target.sum(axis), 1)
                 for axis in (0, 1)]
    return fitted, float(np.max(residuals))


def decompose(counts, x, initial):
    """Build a two-by-two table of period margins by period kernel, including OD zeros."""
    y = np.where(initial, counts, 0).astype(float)
    report, expected, support = fit_pair(*y, x, initial, return_means=True)
    if not report["converged"]:
        raise RuntimeError(report["reason"])
    if not np.array_equal(initial, support):
        raise ValueError("Prune unsupported margins or separated cells before comparing margins")
    delta = report["delta_gamma_later_minus_earlier"]
    observed = np.array([project(flow, x, support) for flow in y])
    table = np.zeros((2, 2))
    residuals = []
    for m, target in enumerate(y):
        for k, kernel in enumerate(expected):
            fitted, residual = transport(kernel, target)
            table[m, k] = project(fitted, x, support)
            residuals.append(residual)
    diagonal_error = float(np.max(np.abs(table.diagonal() - observed)))
    pair_error = float(np.max(np.abs(expected.sum(0) - y.sum(0))))
    margin_change = table[1] - table[0]
    kernel_change = table[:, 1] - table[:, 0]
    observed_change = float(observed[1] - observed[0])
    closure = float(observed_change - margin_change.mean() - kernel_change.mean())
    if (max(residuals) > 2e-10 or diagonal_error > 2e-7 or abs(closure) > 3e-7
            or pair_error > 1e-7 or np.any(kernel_change * np.sign(delta) < -2e-7)):
        raise ValueError(f"Transport identity failed {table}, {delta}, {observed}")
    return dict(gamma=observed.tolist(), ppml_change=observed_change, pair_change=delta,
                projection_table=table.tolist(), kernel_by_margin=kernel_change.tolist(),
                margin_by_kernel=margin_change.tolist(), margin_component=float(margin_change.mean()),
                kernel_component=float(kernel_change.mean()), closure_error=closure,
                max_diagonal_error=diagonal_error, max_raking_residual=max(residuals),
                max_pair_sum_error=pair_error, conditional_score=report["max_absolute_normalized_gradient"],
                conditional_components=report["informative_graph_components"],
                candidate_cells=int(support.sum()), informative_cells=report["informative_cells_used"],
                zero_cells=[int((support & (flow == 0)).sum()) for flow in y],
                trips=[int(flow.sum()) for flow in y])


def shared_mask(cubes, x, initial):
    """Use one comparison support over filters, reporting any further boundary exclusions."""
    support = initial.copy()
    separated = []
    for _ in range(20):
        previous = support.copy()
        # The first sample is nested in all others, so it suffices for marginal pruning.
        support, _ = restrict_margins(*cubes[0], support)
        for sample, counts in enumerate(cubes):
            report = fit_pair(*counts, x, support)
            for cell in report["separated_cells_excluded"]:
                support[cell["origin_index"], cell["destination_index"]] = False
                separated.append(dict(sample_index=sample, **cell))
        if np.array_equal(previous, support):
            return support, separated
    raise ValueError("Could not obtain shared estimable support")


def comparison(cubes, labels, x, initial, groups, do_deletions):
    runs = []
    blocks = [-1, *range(8)] if do_deletions else [-1]
    for block in blocks:
        mask = initial.copy()
        if block >= 0:
            mask &= (groups[:, None] != block) & (groups[None, :] != block)
        shared, excluded = shared_mask(cubes, x, mask)
        runs.append(dict(block=block, zero_or_separated_cells_lost=int(mask.sum()-shared.sum()),
                         separated=excluded,
                         fits={s: decompose(y, x, shared) for s, y in zip(labels, cubes)}))
    out = dict(full=runs[0], deletions=runs[1:])
    if do_deletions:
        check = {}
        for name in labels:
            check[name] = {}
            for key in ("ppml_change", "pair_change", "margin_component", "kernel_component"):
                values = np.array([r["fits"][name][key] for r in runs[1:]])
                se = np.sqrt(7 / 8 * np.sum((values - values.mean()) ** 2))
                check[name][key] = dict(se=float(se), min=float(values.min()), max=float(values.max()))
        out["paired_delete_geography"] = check
    return out


def london(do_deletions):
    _, coords, distance, counts = read_inputs(ROOT)
    cells = (distance >= 2) & (distance <= 50)
    x = np.log(np.where(cells, distance, 1))
    groups = np.zeros(32, dtype=int)
    for axis in (0, 1, 0):
        before = groups.copy()
        for k in np.unique(before):
            idx = np.flatnonzero(before == k)
            order = idx[np.argsort(coords[idx, axis])]
            groups[order] = 2 * k
            groups[order[len(idx)//2:]] += 1
    result = comparison([counts], ["commute"], x, cells, groups, do_deletions)
    fitted = result["full"]["fits"]["commute"]
    assert abs(fitted["ppml_change"] + .133124462) < 1e-8
    assert abs(fitted["pair_change"] + .094416253) < 1e-8
    if do_deletions:
        check = result["paired_delete_geography"]["commute"]
        assert abs(check["ppml_change"]["se"] - .037970339) < 1e-8
        assert abs(check["pair_change"]["se"] - .034154372) < 1e-8
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    scripts = ["margin_transport", "temporal_bootstrap", "pair_effects", "tlc_panel"]
    output = {"script_sha256": {s: digest_file(Path(f"src/{s}.py")) for s in scripts},
              "pilot": args.pilot, "complete": False, "nyc": {}, "london": london(not args.pilot)}
    write_output(args.out, output)
    print("London", output["london"]["full"]["fits"]["commute"], flush=True)
    ids, x, _, fixed, info, monthly = setup()
    _, coords = zone_centroids(GEOMETRY)
    groups, _ = weighted_blocks(coords, monthly[0, 0].sum(1))
    output["support"] = info
    output["blocks"] = [ids[groups == k].tolist() for k in range(8)]
    tasks = [(4, 2023, 2025)] if args.pilot else [
        (month, a, b) for month in (1, 4) for a, b in COMPARISONS]
    for month, first, last in tasks:
        key = f"{month:02d}_{first}_{last}"
        idx = [PERIODS.index((year, month)) for year in (first, last)]
        cubes = monthly[idx].transpose(1, 0, 2, 3)
        result = comparison(cubes, SAMPLES, x, fixed, groups, not args.pilot)
        output["nyc"][key] = result
        write_output(args.out, output)
        for name, r in result["full"]["fits"].items():
            print(datetime.now(timezone.utc).isoformat(), key, name,
                  *(round(r[k], 8) for k in ("ppml_change", "pair_change", "margin_component", "kernel_component")),
                  "peak_kib", resource.getrusage(0).ru_maxrss, flush=True)
    output["complete"] = True
    write_output(args.out, output)


if __name__ == "__main__":
    main()
