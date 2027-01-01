"""CSR-only fixed-panel replay using the independent transfer implementation."""

import argparse
import csv
from pathlib import Path

import numpy as np

import verify_transfer as audit


def write(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def subset(panel_data):
    low, high = audit.panel_groups(panel_data)
    fixed = np.sort(np.r_[low, high])
    out = dict(panel_data)
    for key in ("panel", "test_positions", "formulas", "p", "sites", "y"):
        if key == "panel":
            out[key] = [panel_data[key][int(i)] for i in fixed]
        elif key == "p":
            out[key] = panel_data[key][:, fixed]
        else:
            out[key] = panel_data[key][fixed]
    return out, fixed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=("OQ", "MP"))
    parser.add_argument("--stage", default="verification/transfer")
    args = parser.parse_args()
    root = Path.cwd()
    stage = Path(args.stage)
    if not stage.is_absolute():
        stage = (root / stage).resolve()
    full = audit.load_panel(args.dataset, root, stage)
    panel_data, fixed = subset(full)
    support = {n: audit.build_support(panel_data, n) for n in audit.SIZES}
    site_info = audit.prepare_test_sites(panel_data, support)
    rows = []
    for size in audit.SIZES:
        for seed in (audit.OQ_SEEDS if args.dataset == "OQ" else audit.MP_SEEDS):
            path = stage / f"fits/graph-{size}-{seed}.npz" if args.dataset == "OQ" else root / f"evidence/fresh-seeds/M5-{size}-{seed}.npz"
            network = audit.load_network(path)
            outputs, _ = audit.eval_interactions(site_info, network, panel_data["d"], size)
            with np.load(stage / f"interaction/{args.dataset}-{size}.npz", allow_pickle=False) as archive:
                expected = archive["outputs"][list(audit.OQ_SEEDS if args.dataset == "OQ" else audit.MP_SEEDS).index(seed)][fixed]
            rows.append({"dataset": args.dataset, "size": size, "seed": seed, "fixed_rows": len(fixed), "raw_prediction_max_delta": float(np.max(np.abs(outputs[:, 0] - network["pred"][fixed]))), "interaction_max_delta": float(np.max(np.abs(outputs - expected)))})
    out_dir = root / "verification/transfer_audit"
    write(out_dir / f"fixed-csr-replay-{args.dataset}.csv", rows)
    support_rows = []
    with np.load(stage / f"interaction/{args.dataset}-features.npz", allow_pickle=False) as packed:
        # The packed cover archive is full-panel ordered. Rebuild the selected
        # site flags from raw CSR and compare after selecting fixed structures.
        for size, (motifs, allowed) in support.items():
            mismatch = 0
            # The site_info groups are in selected-panel order. Compare only the
            # corresponding full archive site indices.
            all_sites = []
            for row in full["test_positions"]:
                all_sites.extend(range(int(full["offsets"][row]), int(full["offsets"][row + 1])))
            selected_sites = []
            for row in panel_data["test_positions"]:
                selected_sites.extend(range(int(panel_data["offsets"][row]), int(panel_data["offsets"][row + 1])))
            full_position = {int(value): i for i, value in enumerate(all_sites)}
            selected_sites = np.asarray(selected_sites, dtype=np.int64)
            for m, group in site_info["groups"].items():
                archive_positions = np.asarray([full_position[int(value)] for value in selected_sites[group["indices"]]], dtype=np.int64)
                archive = np.empty((len(archive_positions), 1 << m), dtype=bool)
                packed_indices = packed[f"index{m}"]
                inverse = {int(value): i for i, value in enumerate(packed_indices)}
                positions = np.asarray([inverse[int(value)] for value in archive_positions], dtype=np.int64)
                archive[:] = packed[f"cover{m}"][audit.SIZES.index(size), positions]
                mismatch += int(np.count_nonzero(archive != group["support"][size]))
            support_rows.append({"dataset": args.dataset, "size": size, "fixed_rows": len(fixed), "fixed_sites": site_info["site_total"], "training_motifs": len(motifs), "allowed_subsets": len(allowed), "cover_flag_mismatches": mismatch})
    write(out_dir / f"fixed-csr-support-{args.dataset}.csv", support_rows)
    print(rows)
    print(support_rows)


if __name__ == "__main__":
    main()
