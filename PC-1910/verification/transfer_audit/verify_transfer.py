"""Independent replay of the PC-1910 transfer interaction intervention.

The script never imports or calls the staging implementation's pack(),
eval_masks(), calculate(), interaction_score(), or panels code. It rebuilds
site motifs from the raw CSR feature cache, derives training-supported subsets
from the actual training rows, evaluates the saved network weights, and checks
the staged interaction archives and fixed-panel CSVs.

Run from PC-1910 with one numerical thread

    python3 -B verification/transfer_audit/verify_transfer.py OQ
    python3 -B verification/transfer_audit/verify_transfer.py MP

The --stage and --cache arguments make the script usable after the temporary
stage is copied into verification/transfer.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix


SIZES = (20000, 55000)
OQ_SEEDS = tuple(range(1910, 1916))
MP_SEEDS = tuple(range(1913, 1919))
NAMES = ("raw", "order4", "seen", "order3", "order4_envelope", "seen_envelope")


def read_csv(path: Path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def sigmoid(x):
    # All saved preactivations are moderate, but this branch keeps the replay
    # finite if a future staged weight has a large negative value.
    out = np.empty_like(x)
    positive = x >= 0
    out[positive] = x[positive] / (1.0 + np.exp(-x[positive]))
    exp_x = np.exp(x[~positive])
    out[~positive] = exp_x * x[~positive] / (1.0 + exp_x)
    return out


def load_network(path: Path):
    with np.load(path, allow_pickle=False) as archive:
        keep = [key for key in archive.files if key.endswith(("weight", "bias")) or key == "pred"]
        return {key: archive[key].astype(np.float64, copy=False) for key in keep}


def linear_site(pre, network):
    h = sigmoid(pre @ network["2.weight"].T + network["2.bias"])
    return h @ network["4.weight"].T + network["4.bias"]


def evaluate_dense(x, network):
    h = sigmoid(x @ network["0.weight"].T + network["0.bias"])
    return linear_site(h, network)[:, 0]


def motif_from_slice(indices, values, width):
    nonzero = values != 0
    indices = indices[nonzero]
    values = values[nonzero]
    central = indices[indices < width]
    if len(central) != 1 or abs(values[np.flatnonzero(indices == central[0])[0]] - 1.0) > 1e-12:
        raise AssertionError("central one-hot is not unique")
    center = int(central[0])
    radial = indices[indices >= width]
    colors = tuple(sorted(set((radial % width).tolist()) - {center}))
    return center, colors


def masks(m):
    return ((np.arange(2**m, dtype=np.int64)[:, None] >> np.arange(m)) & 1).astype(bool)


def popcounts(m):
    return np.asarray([int(i).bit_count() for i in range(2**m)], dtype=np.int64)


def load_panel(dataset: str, root: Path, stage: Path):
    if dataset == "OQ":
        panel_path = root / "evidence/oqmd/coverage-full.csv"
        feature_path = root / ".cache/features/transfer-O5.npz"
        with np.load(feature_path, allow_pickle=False) as archive:
            ids = archive["ids"].copy()
            alphabet = archive["alphabet"].copy()
            offsets = archive["offsets"].copy()
            indptr = archive["indptr"].copy()
            indices = archive["indices"].copy()
            data = archive["data"].copy()
        panel = read_csv(panel_path)
        test_positions = np.arange(57500, 57500 + len(panel), dtype=np.int64)
        train_rows = np.arange(57500, dtype=np.int64)
        panel_ids = np.asarray([int(row["id"]) for row in panel], dtype=np.int64)
        if not np.array_equal(ids[test_positions], panel_ids):
            raise AssertionError("OQ test IDs do not match transfer feature order")
        labels = {int(row["row"]): float(row["e_form"]) for row in read_csv(stage / "outcomes.csv")}
        label_rows = np.asarray([int(row["row"]) for row in panel], dtype=np.int64)
        y = np.asarray([labels[row] for row in label_rows], dtype=np.float64)
    else:
        panel_path = root / "evidence/coverage/M5.csv"
        feature_path = root / ".cache/features/M.npz"
        sites_path = root / ".cache/features/M5_sites.npz"
        with np.load(feature_path, allow_pickle=False) as archive:
            ids = archive["ids"].copy()
            alphabet = archive["alphabet"].copy()
            offsets = archive["offsets"].copy()
            indptr = archive["indptr"].copy()
            indices = archive["indices"].copy()
            data = archive["data"].copy()
        with np.load(sites_path, allow_pickle=False) as archive:
            train_rows = archive["tr"].copy()
            test_positions = archive["te"].copy()
        panel = read_csv(panel_path)
        if not np.array_equal(ids[test_positions].astype(str), np.asarray([row["id"] for row in panel])):
            raise AssertionError("MP test IDs do not match M5 site order")
        labels = {int(row["row"]): float(row["native"]) for row in read_csv(root / "evidence/pairwise/labels-M5.csv")}
        label_rows = np.asarray([int(row["row"]) for row in panel], dtype=np.int64)
        y = np.asarray([labels[row] for row in label_rows], dtype=np.float64)
    if len(panel) != (12374 if dataset == "OQ" else 3265):
        raise AssertionError("unexpected panel size")
    d = len(alphabet)
    # The sparse matrix stores one row per site. Structure rows are represented
    # separately by offsets, exactly as in the original feature cache.
    feature = csr_matrix((data, indices, indptr), shape=(len(indptr) - 1, 3 * d))
    formulas = np.asarray([row["formula_key"] if dataset == "OQ" else row["formula"] for row in panel])
    p = np.asarray([[int(row[f"poor{n}"]) / int(row["sites"]) for row in panel] for n in SIZES], dtype=np.float64)
    sites = np.asarray([int(row["sites"]) for row in panel], dtype=np.int64)
    return {
        "dataset": dataset, "root": root, "stage": stage, "panel": panel,
        "feature": feature, "ids": ids, "alphabet": alphabet, "offsets": offsets,
        "train_rows": train_rows, "test_positions": test_positions, "formulas": formulas,
        "p": p, "sites": sites, "y": y, "d": d,
    }


def build_support(panel_data, n):
    feature = panel_data["feature"]
    offsets = feature.indptr
    row_offsets = panel_data["offsets"]
    d = panel_data["d"]
    motifs = set()
    for row in panel_data["train_rows"][:n]:
        for site in range(int(row_offsets[row]), int(row_offsets[row + 1])):
            a, b = int(offsets[site]), int(offsets[site + 1])
            center, colors = motif_from_slice(feature.indices[a:b], feature.data[a:b], d)
            motifs.add((center, colors))
    allowed = set()
    for center, colors in motifs:
        for mask in range(1 << len(colors)):
            allowed.add((center, tuple(colors[k] for k in range(len(colors)) if mask & (1 << k))))
    # The staged code explicitly treats the empty subset as present even when a
    # center never occurred in training.
    for center in range(d):
        allowed.add((center, ()))
    return motifs, allowed


def prepare_test_sites(panel_data, support_by_size):
    feature = panel_data["feature"]
    row_offsets = panel_data["offsets"]
    d = panel_data["d"]
    test_rows = panel_data["test_positions"]
    central = []
    self1 = []
    self2 = []
    colors_by_m = defaultdict(list)
    w1_by_m = defaultdict(list)
    w2_by_m = defaultdict(list)
    site_indices_by_m = defaultdict(list)
    global_site = 0
    for row in test_rows:
        for site in range(int(row_offsets[row]), int(row_offsets[row + 1])):
            a, b = int(feature.indptr[site]), int(feature.indptr[site + 1])
            cols = feature.indices[a:b]
            vals = feature.data[a:b]
            center, colors = motif_from_slice(cols, vals, d)
            lookup = dict(zip(cols.tolist(), vals.tolist()))
            m = len(colors)
            central.append(center)
            self1.append(lookup.get(d + center, 0.0))
            self2.append(lookup.get(2 * d + center, 0.0))
            colors_by_m[m].append(colors)
            w1_by_m[m].append([lookup.get(d + color, 0.0) for color in colors])
            w2_by_m[m].append([lookup.get(2 * d + color, 0.0) for color in colors])
            site_indices_by_m[m].append(global_site)
            global_site += 1
    counts = (row_offsets[test_rows + 1] - row_offsets[test_rows]).astype(np.int64)
    info = {
        "counts": counts, "central": np.asarray(central, dtype=np.int64),
        "self1": np.asarray(self1), "self2": np.asarray(self2),
        "groups": {}, "site_total": global_site,
    }
    for m in sorted(colors_by_m):
        count = len(colors_by_m[m])
        # Groups are collected by motif size while sites are traversed in
        # crystal-major order. Preserve the explicit global site positions.
        group = np.asarray(site_indices_by_m[m], dtype=np.int64)
        colors = np.asarray(colors_by_m[m], dtype=np.int64).reshape(count, m) if m else np.empty((count, 0), dtype=np.int64)
        w1 = np.asarray(w1_by_m[m], dtype=np.float64).reshape(count, m) if m else np.empty((count, 0), dtype=np.float64)
        w2 = np.asarray(w2_by_m[m], dtype=np.float64).reshape(count, m) if m else np.empty((count, 0), dtype=np.float64)
        support_flags = {}
        for size, (_, allowed) in support_by_size.items():
            flags = np.empty((count, 1 << m), dtype=bool)
            for i, color_row in enumerate(colors):
                c = int(info["central"][group[i]])
                for mask in range(1 << m):
                    subset = tuple(int(color_row[k]) for k in range(m) if mask & (1 << k))
                    flags[i, mask] = (c, subset) in allowed
            support_flags[size] = flags
        info["groups"][m] = {"indices": group, "colors": colors, "w1": w1, "w2": w2, "support": support_flags}
    if sum(len(group_data["indices"]) for group_data in info["groups"].values()) != global_site:
        raise AssertionError("site groups do not cover test sites")
    return info


def eval_interactions(site_info, network, d, size):
    site_total = site_info["site_total"]
    result = np.zeros((site_total, 6), dtype=np.float64)
    W = network["0.weight"]
    b = network["0.bias"]
    for m, group_data in site_info["groups"].items():
        group = group_data["indices"]
        colors = group_data["colors"]
        w1 = group_data["w1"]
        w2 = group_data["w2"]
        k = 1 << m
        bit_masks = masks(m)
        cardinality = popcounts(m)
        center = site_info["central"][group]
        # Saved layer-0 weights have shape (hidden, input). Gather columns
        # first, then transpose to one row per site.
        pre = W[:, center].T + b
        pre = pre + site_info["self1"][group, None] * W[:, d + center].T
        pre = pre + site_info["self2"][group, None] * W[:, 2 * d + center].T
        if m:
            first = np.transpose(W[:, d + colors], (1, 2, 0))
            second = np.transpose(W[:, 2 * d + colors], (1, 2, 0))
            delta = w1[:, :, None] * first + w2[:, :, None] * second
        else:
            delta = np.empty((len(group), 0, W.shape[0]), dtype=np.float64)
        for off in range(0, len(group), max(1, 4096 // k)):
            sl = slice(off, min(len(group), off + max(1, 4096 // k)))
            x = pre[sl, None, :] + np.einsum("km,nmd->nkd", bit_masks.astype(np.float64), delta[sl])
            flat = x.reshape(-1, x.shape[-1])
            hidden = sigmoid(flat)
            hidden = sigmoid(hidden @ network["2.weight"].T + network["2.bias"])
            values = (hidden @ network["4.weight"].T + network["4.bias"])[:, 0].reshape(len(group[sl]), k)
            coef = values.copy()
            for bit in range(m):
                for mask in range(k):
                    if mask & (1 << bit):
                        coef[:, mask] -= coef[:, mask ^ (1 << bit)]
            idx = group[sl]
            result[idx, 0] = values[:, -1]
            result[idx, 1] = coef[:, cardinality <= 3].sum(axis=1)
            result[idx, 3] = coef[:, cardinality <= 2].sum(axis=1)
            result[idx, 4] = np.abs(coef[:, cardinality > 3]).sum(axis=1)
            supported = group_data["support"][size][sl]
            result[idx, 2] = (coef * supported).sum(axis=1)
            result[idx, 5] = (np.abs(coef) * ~supported).sum(axis=1)
        if not np.isfinite(result[group]).all():
            raise AssertionError("nonfinite interaction output")
    first = np.cumsum(site_info["counts"]) - site_info["counts"]
    return np.add.reduceat(result, first, axis=0) / site_info["counts"][:, None], result


def evaluate_composition(panel_data, network):
    feature = panel_data["feature"]
    test_rows = panel_data["test_positions"]
    d = panel_data["d"]
    site_rows = []
    counts = (panel_data["offsets"][test_rows + 1] - panel_data["offsets"][test_rows]).astype(np.int64)
    for row in test_rows:
        site_rows.extend(range(int(panel_data["offsets"][row]), int(panel_data["offsets"][row + 1])))
    data = feature[site_rows]
    onehot = data[:, :d].toarray()
    first = np.cumsum(counts) - counts
    fractions = np.add.reduceat(onehot, first, axis=0) / counts[:, None]
    x = np.hstack((onehot, np.repeat(fractions, counts, axis=0), np.zeros_like(onehot)))
    return np.add.reduceat(evaluate_dense(x, network), first) / counts


def panel_groups(panel_data):
    formula = panel_data["formulas"]
    p = panel_data["p"]
    low = (p[0] < .5) & (p[1] < .5)
    high = (p[0] >= .5) & (p[1] >= .5)
    common = set(formula[low]) & set(formula[high])
    low_idx = np.asarray([i for i in np.flatnonzero(low) if formula[i] in common], dtype=np.int64)
    high_idx = np.asarray([i for i in np.flatnonzero(high) if formula[i] in common], dtype=np.int64)
    return low_idx, high_idx


def compare_structures(dataset, stage, panel_data, outputs_by_size, exposure_by_size, unseen_by_size):
    expected = {row["entry"]: row for row in read_csv(stage / "interaction/structures.csv") if row["dataset"] == dataset}
    diffs = []
    for i, row in enumerate(panel_data["panel"]):
        entry = row["id"] if dataset == "OQ" else row["id"].split("-")[-1]
        exp = expected.get(entry)
        if exp is None:
            diffs.append({"dataset": dataset, "entry": entry, "field": "missing"})
            continue
        for size in SIZES:
            values = outputs_by_size[size][0].mean(axis=0)
            for name in NAMES[:4]:
                field = f"{name}{size}"
                delta = abs(float(exp[field]) - float(values[i, NAMES.index(name)]))
                if delta > 2e-8:
                    diffs.append({"dataset": dataset, "entry": entry, "field": field, "delta": delta})
            for field, actual in ((f"unseen{size}", int(unseen_by_size[size][i])),):
                if int(exp[field]) != actual:
                    diffs.append({"dataset": dataset, "entry": entry, "field": field, "expected": exp[field], "actual": actual})
        five = int(exposure_by_size[20000][i])
        if int(exp["five"]) != five:
            diffs.append({"dataset": dataset, "entry": entry, "field": "five", "expected": exp["five"], "actual": five})
    return diffs, len(expected)


def metric_row(dataset, cohort, side, method, tolerance, size, panel_data, values_by_size, exposure_by_size, envelope_idx):
    low, high = panel_groups(panel_data)
    selected = low if side == "low" else high
    if cohort != "fixed":
        raise AssertionError("this independent audit is for the fixed panel")
    selected = selected
    if size == "20000":
        slots = [20000]
    elif size == "55000":
        slots = [55000]
    else:
        slots = [20000, 55000]
    index = {"raw": 0, "order4": 1, "seen": 2, "order3": 3}[method]
    ensemble = {n: values_by_size[n][0].mean(axis=0) for n in SIZES}
    base = np.stack([ensemble[n][selected, index] for n in slots])
    envelope = np.stack([ensemble[n][selected, envelope_idx] for n in slots])
    truth = panel_data["y"][selected]
    raw = np.abs(np.stack([ensemble[n][selected, 0] for n in slots]) - truth)
    edited = np.abs(base - truth)
    distance = np.abs(base - np.stack([ensemble[n][selected, 0] for n in slots]))
    hit_raw = np.all(raw < tolerance, axis=0)
    hit_edit = np.all(edited < tolerance, axis=0)
    affected = np.all(np.stack([exposure_by_size[n][selected] > 0 for n in slots]), axis=0)
    result = {
        "dataset": dataset, "cohort": cohort, "side": side, "method": method,
        "tolerance": tolerance, "size": size, "count": len(selected),
        "baseline": int(hit_raw.sum()), "edited": int(hit_edit.sum()),
        "both_hit": int((hit_raw & hit_edit).sum()), "lost": int((hit_raw & ~hit_edit).sum()),
        "gained": int((hit_edit & ~hit_raw).sum()), "raw_mae": float(raw.max(axis=0).mean()),
        "edited_mae": float(edited.max(axis=0).mean()), "mean_abs_change": float(distance.max(axis=0).mean()),
        "median_abs_change": float(np.median(distance.max(axis=0))), "p95_abs_change": float(np.quantile(distance.max(axis=0), .95)),
        "has5": int(affected.sum()), "has5_hits": int((hit_raw & affected).sum()),
    }
    if method != "order3":
        result.update(
            bounded_shared=int(np.all(edited + distance < tolerance, axis=0).sum()),
            bounded_terms=int(np.all(edited + envelope < tolerance, axis=0).sum()),
            bounded_terms_has5=int(np.all(edited + envelope < tolerance, axis=0)[affected].sum()),
            bounded_shared_has5=int(np.all(edited + distance < tolerance, axis=0)[affected].sum()),
        )
    return result


def compare_interaction_metrics(dataset, stage, panel_data, values_by_size, exposure_by_size):
    expected = [row for row in read_csv(stage / "interaction/results.csv") if row["dataset"] == dataset and row["cohort"] == "fixed"]
    actual = []
    for size in ("20000", "55000", "both"):
        for side in ("low", "high"):
            for method, envelope_idx in (("order4", 4), ("seen", 5), ("order3", None)):
                for tolerance in (0.1, 0.05):
                    actual.append(metric_row(dataset, "fixed", side, method, tolerance, size, panel_data, values_by_size, exposure_by_size, envelope_idx if envelope_idx is not None else 4))
    diffs = []
    common_keys = ("count", "baseline", "edited", "both_hit", "lost", "gained", "has5", "has5_hits")
    bounded_keys = ("bounded_shared", "bounded_terms", "bounded_terms_has5", "bounded_shared_has5")
    for row in actual:
        matches = [r for r in expected if r["side"] == row["side"] and r["method"] == row["method"] and r["size"] == row["size"] and abs(float(r["tolerance"]) - row["tolerance"]) < 1e-12]
        if len(matches) != 1:
            diffs.append({"key": row, "problem": "missing or duplicate staged row"})
            continue
        exp = matches[0]
        keys = common_keys if row["method"] == "order3" else common_keys + bounded_keys
        for key in keys:
            if int(exp[key]) != row[key]:
                diffs.append({"dataset": dataset, "side": row["side"], "method": row["method"], "size": row["size"], "tolerance": row["tolerance"], "field": key, "expected": exp[key], "actual": row[key]})
        for key in ("raw_mae", "edited_mae", "mean_abs_change", "median_abs_change", "p95_abs_change"):
            if abs(float(exp[key]) - row[key]) > 2e-8:
                diffs.append({"dataset": dataset, "side": row["side"], "method": row["method"], "size": row["size"], "tolerance": row["tolerance"], "field": key, "expected": exp[key], "actual": row[key]})
    return actual, diffs


def compare_gap_summary(dataset, stage, panel_data, values_by_size):
    low, high = panel_groups(panel_data)
    formulas = panel_data["formulas"]
    grouped = defaultdict(list)
    for left in low:
        for right in high:
            if formulas[left] != formulas[right]:
                continue
            gap = panel_data["y"][right] - panel_data["y"][left]
            values = []
            for size in SIZES:
                ensemble = values_by_size[size][0].mean(axis=0)
                observed = ensemble[right] - ensemble[left]
                values.append(abs(gap) - abs(observed - gap))
            grouped[formulas[left]].append(values)
    expected = [row for row in read_csv(stage / "interaction/gaps.csv") if row["dataset"] == dataset]
    rows = []
    diffs = []
    rng_seed = 191057
    elements = (". H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr").split()
    def sort_formula(value):
        if dataset != "OQ":
            return value
        parts = (pair.split("x") for pair in value[1:].split("_"))
        return "".join(sorted(elements[int(z)] + (count if count != "1" else "") for z, count in parts))
    for method_index, method in enumerate(("raw", "order4", "seen", "order3")):
        pair_count = 0
        formula_values = []
        # np.unique in the staged implementation sorts the formula strings.
        # Keep that order before the seeded formula bootstrap.
        for formula in sorted(grouped, key=sort_formula):
            vals = []
            for left in low[formulas[low] == formula]:
                for right in high[formulas[high] == formula]:
                    gap = panel_data["y"][right] - panel_data["y"][left]
                    adv = []
                    for size in SIZES:
                        ensemble = values_by_size[size][0].mean(axis=0)
                        observed = ensemble[right, method_index] - ensemble[left, method_index]
                        adv.append(abs(gap) - abs(observed - gap))
                    vals.append(adv + [adv[1] - adv[0]])
            if vals:
                formula_values.append(np.mean(vals, axis=0))
                pair_count += len(vals)
        formula_values = np.asarray(formula_values, dtype=np.float64)
        point = formula_values.mean(axis=0)
        rng = np.random.default_rng(rng_seed)
        draws = rng.integers(0, len(formula_values), (3999, len(formula_values)))
        bounds = np.quantile(formula_values[draws].mean(axis=1), [.025, .975], axis=0)
        row = {"dataset": dataset, "method": method, "pairs": pair_count, "formulas": len(formula_values), "adv20000": point[0], "adv55000": point[1], "gain": point[2], "adv20000_lo": bounds[0, 0], "adv20000_hi": bounds[1, 0], "adv55000_lo": bounds[0, 1], "adv55000_hi": bounds[1, 1], "gain_lo": bounds[0, 2], "gain_hi": bounds[1, 2]}
        rows.append(row)
        matches = [r for r in expected if r["method"] == method]
        if len(matches) != 1:
            diffs.append({"method": method, "field": "row", "problem": "missing or duplicate"})
            continue
        for key in ("pairs", "formulas"):
            if int(matches[0][key]) != row[key]:
                diffs.append({"method": method, "field": key, "expected": matches[0][key], "actual": row[key]})
        field_map = {"adv20000": "adv20", "adv20000_lo": "adv20_lo", "adv20000_hi": "adv20_hi", "adv55000": "adv55", "adv55000_lo": "adv55_lo", "adv55000_hi": "adv55_hi", "gain": "gain", "gain_lo": "gain_lo", "gain_hi": "gain_hi"}
        for key, expected_key in field_map.items():
            if abs(float(matches[0][expected_key]) - row[key]) > 2e-10:
                diffs.append({"method": method, "field": key, "expected": matches[0][expected_key], "actual": row[key]})
    return rows, diffs


def save_csv(path, rows):
    if not rows:
        path.write_text("\n")
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=("OQ", "MP"))
    parser.add_argument("--stage", default="verification/transfer")
    args = parser.parse_args()
    root = Path.cwd()
    stage = Path(args.stage)
    if not stage.is_absolute():
        stage = (root / stage).resolve()
    panel_data = load_panel(args.dataset, root, stage)
    support_by_size = {n: build_support(panel_data, n) for n in SIZES}
    site_info = prepare_test_sites(panel_data, support_by_size)
    out_dir = root / "verification/transfer_audit"
    out_dir.mkdir(parents=True, exist_ok=True)

    support_rows = []
    for size, (motifs, allowed) in support_by_size.items():
        packed = np.load(stage / f"interaction/{args.dataset}-features.npz", allow_pickle=False)
        mismatch = 0
        for m, group_data in site_info["groups"].items():
            expected = packed[f"cover{m}"][SIZES.index(size)]
            actual = group_data["support"][size]
            mismatch += int(np.count_nonzero(expected != actual))
        support_rows.append({"dataset": args.dataset, "size": size, "training_motifs": len(motifs), "allowed_subsets": len(allowed), "cover_flag_mismatches": mismatch, "test_sites": site_info["site_total"]})
        packed.close()
    save_csv(out_dir / f"support-{args.dataset}.csv", support_rows)

    values_by_size = {}
    replay_rows = []
    composition_rows = []
    for size in SIZES:
        seed_values = []
        for seed in (OQ_SEEDS if args.dataset == "OQ" else MP_SEEDS):
            if args.dataset == "OQ":
                path = stage / f"fits/graph-{size}-{seed}.npz"
            else:
                path = root / f"evidence/fresh-seeds/M5-{size}-{seed}.npz"
            network = load_network(path)
            outputs, _ = eval_interactions(site_info, network, panel_data["d"], size)
            seed_values.append(outputs)
            expected_path = stage / f"interaction/{args.dataset}-{size}.npz"
            with np.load(expected_path, allow_pickle=False) as packed:
                expected = packed["outputs"][len(seed_values) - 1]
                expected_exposure = packed["exposure"]
                expected_unseen = packed["unseen"]
            exp_pred = network["pred"]
            # Exposure and unseen are deterministic support counts, not weight dependent.
            first = np.cumsum(site_info["counts"]) - site_info["counts"]
            # Use site-level reduction for exposure and unseen without relying on
            # the packed archive implementation.
            site_exp = np.zeros(site_info["site_total"], dtype=np.int64)
            site_unseen = np.zeros(site_info["site_total"], dtype=np.int64)
            for m, group_data in site_info["groups"].items():
                idx = group_data["indices"]
                if m > 3:
                    site_exp[idx] = 1
                site_unseen[idx] = ~group_data["support"][size][:, -1]
            exposure = np.add.reduceat(site_exp, first)
            unseen = np.add.reduceat(site_unseen, first)
            replay_rows.append({"dataset": args.dataset, "size": size, "seed": seed, "raw_prediction_max_delta": float(np.max(np.abs(outputs[:, 0] - exp_pred))), "interaction_max_delta": float(np.max(np.abs(outputs - expected))), "exposure_mismatch": int(np.count_nonzero(exposure != expected_exposure)), "unseen_mismatch": int(np.count_nonzero(unseen != expected_unseen))})
            if args.dataset == "OQ":
                comp_path = stage / f"fits/composition-{size}-{seed}.npz"
                comp_net = load_network(comp_path)
                comp_pred = evaluate_composition(panel_data, comp_net)
                with np.load(comp_path, allow_pickle=False) as archive:
                    composition_rows.append({"dataset": args.dataset, "size": size, "seed": seed, "max_prediction_delta": float(np.max(np.abs(comp_pred - archive["pred"])))})
            print(args.dataset, size, seed, "replayed", flush=True)
        values_by_size[size] = (np.stack(seed_values), exposure, unseen)
        print(args.dataset, size, "all seeds replayed", flush=True)
    save_csv(out_dir / f"replay-{args.dataset}.csv", replay_rows)
    save_csv(out_dir / f"composition-{args.dataset}.csv", composition_rows)

    # Compare the ensemble-level interaction rows and all structure rows.
    metric_rows, metric_diffs = compare_interaction_metrics(args.dataset, stage, panel_data, values_by_size, {n: values_by_size[n][1] for n in SIZES})
    print(args.dataset, "interaction metrics compared", flush=True)
    save_csv(out_dir / f"interaction-metrics-{args.dataset}.csv", metric_rows)
    save_csv(out_dir / f"interaction-mismatches-{args.dataset}.csv", metric_diffs)
    structure_diffs, structure_count = compare_structures(args.dataset, stage, panel_data, values_by_size, {n: values_by_size[n][1] for n in SIZES}, {n: values_by_size[n][2] for n in SIZES})
    save_csv(out_dir / f"structure-mismatches-{args.dataset}.csv", structure_diffs)

    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(), "dataset": args.dataset,
        "panel_rows": len(panel_data["panel"]), "fixed_low_rows": int(len(panel_groups(panel_data)[0])), "fixed_high_rows": int(len(panel_groups(panel_data)[1])),
        "support_mismatch_total": int(sum(row["cover_flag_mismatches"] for row in support_rows)),
        "replay_max_interaction_delta": max(row["interaction_max_delta"] for row in replay_rows),
        "replay_max_raw_prediction_delta": max(row["raw_prediction_max_delta"] for row in replay_rows),
        "replay_exposure_mismatch_total": sum(row["exposure_mismatch"] for row in replay_rows),
        "replay_unseen_mismatch_total": sum(row["unseen_mismatch"] for row in replay_rows),
        "interaction_csv_mismatch_count": len(metric_diffs), "structure_csv_mismatch_count": len(structure_diffs),
        "structure_rows_in_stage": structure_count,
        "composition_max_prediction_delta": max((row["max_prediction_delta"] for row in composition_rows), default=None),
    }
    (out_dir / f"summary-{args.dataset}.json").write_text(__import__("json").dumps(summary, indent=2, sort_keys=True) + "\n")
    print(__import__("json").dumps(summary, indent=2, sort_keys=True))
    if any(value for key, value in summary.items() if key.endswith("mismatch_total") or key.endswith("mismatch_count")):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
