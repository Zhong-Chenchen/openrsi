"""Export a compact lock for exploratory full tolerance frontiers."""

import csv
import hashlib
import json
import re
from pathlib import Path

from score import checked_panel

OUT = Path("evidence/audit/large-gap-lock.csv")


def element_count(formula):
    return len(re.findall(r"[A-Z][a-z]?", formula))


def main():
    panels = {task: checked_panel(task) for task in ("J5", "U5", "M5")}
    jform = set(panels["J5"].formulas)
    rows = []
    for task, p in panels.items():
        labels = p.labels()
        ids = {m: p.models.index(m) for m in p.models}
        for i, row in enumerate(p.rows):
            d = {
                "task": task,
                "row": int(row),
                "id": p.ids[i],
                "formula": p.formulas[i],
                "elements": element_count(p.formulas[i]),
                "sites": int(p.sites[i]),
                "poor20": int(p.poor[0, i]),
                "poor55": int(p.poor[1, i]),
                "target": repr(float(labels[i])),
                "jarvis_overlap": str(task == "M5" and p.formulas[i] in jform),
            }
            for size, t in ((20, 0), (55, 1)):
                for name in ("graph", "composition", "frozen"):
                    d[f"{name}{size}"] = repr(float(p.pred[t, i, ids[name]]))
                for seed in (1910, 1911, 1912):
                    d[f"graph{size}_{seed}"] = repr(float(p.pred[t, i, ids[f"graph_{seed}"]]))
            rows.append(d)
    fields = list(rows[0])
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    meta = {
        "path": str(OUT),
        "sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "rows": len(rows),
        "tasks": ["J5", "U5", "M5"],
        "models": ["graph ensemble", "graph seeds", "composition", "frozen"],
    }
    Path("evidence/audit/large-gap-lock.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
