"""Export compact, row-locked inputs for the portable certificate checker."""

import csv
import hashlib
import json
from pathlib import Path

from score import checked_panel
from structures import jarvis_records, mp_records
from uniform import formation, unary_energies

OUT = Path("evidence/audit/certificate-lock.csv")


def source_labels(task, rows):
    if task.startswith("U"):
        refs = unary_energies()
        rec = jarvis_records()
        return (
            [formation(rec[i], refs) for i in rows],
            [float(rec[i]["formation_energy_peratom"]) for i in rows],
        )
    if task.startswith("J"):
        rec = jarvis_records()
        return (
            [float(rec[i]["formation_energy_peratom"]) for i in rows],
            [float(rec[i]["formation_energy_peratom"]) for i in rows],
        )
    at = set(rows)
    values = {}
    for i, (_, y) in enumerate(mp_records()):
        if i in at:
            values[i] = float(y)
    out = [values[i] for i in rows]
    return out, out


def main():
    records = []
    for task in ("U4", "M4"):
        panel = checked_panel(task)
        target, native = source_labels(task, panel.rows.tolist())
        for j, row in enumerate(panel.rows):
            records.append(
                {
                    "task": task,
                    "row": int(row),
                    "id": panel.ids[j],
                    "formula": panel.formulas[j],
                    "sites": int(panel.sites[j]),
                    "poor20000": int(panel.poor[0, j]),
                    "poor55000": int(panel.poor[1, j]),
                    "target": repr(float(target[j])),
                    "native_target": repr(float(native[j])),
                    "graph20": repr(float(panel.pred[0, j, panel.models.index("graph")])),
                    "graph55": repr(float(panel.pred[1, j, panel.models.index("graph")])),
                    "composition20": repr(
                        float(panel.pred[0, j, panel.models.index("composition")])
                    ),
                    "composition55": repr(
                        float(panel.pred[1, j, panel.models.index("composition")])
                    ),
                    "frozen20": repr(float(panel.pred[0, j, panel.models.index("frozen")])),
                    "frozen55": repr(float(panel.pred[1, j, panel.models.index("frozen")])),
                }
            )
    fields = list(records[0])
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "path": str(OUT),
        "sha256": digest,
        "rows": len(records),
        "tasks": ["U4", "M4"],
        "source": "locked coverage and prediction CSVs; labels joined from JARVIS archive/unary or Matbench snapshot",
    }
    Path("evidence/audit/certificate-lock.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
