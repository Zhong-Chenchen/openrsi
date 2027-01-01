"""Post-process saved interaction archives with the independent audit code.

This deliberately does not run a weight forward. It is used after an
independent replay has already produced replay-DATA.csv, so a summary failure
cannot discard the expensive weight check.
"""

import argparse
import json
from pathlib import Path

import verify_transfer as audit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=("OQ", "MP"))
    parser.add_argument("--stage", default="verification/transfer")
    args = parser.parse_args()
    root = Path.cwd()
    stage = Path(args.stage)
    if not stage.is_absolute():
        stage = (root / stage).resolve()
    panel_data = audit.load_panel(args.dataset, root, stage)
    support_by_size = {n: audit.build_support(panel_data, n) for n in audit.SIZES}
    site_info = audit.prepare_test_sites(panel_data, support_by_size)
    out_dir = root / "verification/transfer_audit"
    support_rows = []
    for size, (motifs, allowed) in support_by_size.items():
        with __import__("numpy").load(stage / f"interaction/{args.dataset}-features.npz", allow_pickle=False) as packed:
            mismatch = sum(__import__("numpy").count_nonzero(packed[f"cover{m}"][audit.SIZES.index(size)] != group["support"][size]) for m, group in site_info["groups"].items())
        support_rows.append({"dataset": args.dataset, "size": size, "training_motifs": len(motifs), "allowed_subsets": len(allowed), "cover_flag_mismatches": int(mismatch), "test_sites": site_info["site_total"]})
    audit.save_csv(out_dir / f"support-{args.dataset}.csv", support_rows)
    values_by_size = {}
    for size in audit.SIZES:
        with __import__("numpy").load(stage / f"interaction/{args.dataset}-{size}.npz", allow_pickle=False) as packed:
            values_by_size[size] = (packed["outputs"].copy(), packed["exposure"].copy(), packed["unseen"].copy())
    metric_rows, metric_diffs = audit.compare_interaction_metrics(args.dataset, stage, panel_data, values_by_size, {n: values_by_size[n][1] for n in audit.SIZES})
    audit.save_csv(out_dir / f"interaction-metrics-{args.dataset}.csv", metric_rows)
    audit.save_csv(out_dir / f"interaction-mismatches-{args.dataset}.csv", metric_diffs)
    gap_rows, gap_diffs = audit.compare_gap_summary(args.dataset, stage, panel_data, values_by_size)
    audit.save_csv(out_dir / f"gap-check-{args.dataset}.csv", gap_rows)
    audit.save_csv(out_dir / f"gap-mismatches-{args.dataset}.csv", gap_diffs)
    structure_diffs, structure_count = audit.compare_structures(args.dataset, stage, panel_data, values_by_size, {n: values_by_size[n][1] for n in audit.SIZES}, {n: values_by_size[n][2] for n in audit.SIZES})
    audit.save_csv(out_dir / f"structure-mismatches-{args.dataset}.csv", structure_diffs)
    replay_path = out_dir / f"replay-{args.dataset}.csv"
    replay_rows = audit.read_csv(replay_path) if replay_path.exists() else []
    summary = {"dataset": args.dataset, "fixed_low_rows": int(len(audit.panel_groups(panel_data)[0])), "fixed_high_rows": int(len(audit.panel_groups(panel_data)[1])), "support_mismatch_total": int(sum(r["cover_flag_mismatches"] for r in support_rows)), "interaction_csv_mismatch_count": len(metric_diffs), "gap_csv_mismatch_count": len(gap_diffs), "structure_csv_mismatch_count": len(structure_diffs), "structure_rows_in_stage": structure_count, "independent_replay_rows": len(replay_rows)}
    (out_dir / f"postprocess-summary-{args.dataset}.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))
    if summary["support_mismatch_total"] or summary["interaction_csv_mismatch_count"] or summary["gap_csv_mismatch_count"] or summary["structure_csv_mismatch_count"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
