"""Rebuild the six additional NYC months from separately verified inputs."""
from datetime import datetime, timezone
import json
from pathlib import Path

from od_gravity import distance_grid, zone_centroids
from selection_common_support import write_output
from tlc_panel import GEOMETRY, ROOT, SAMPLES, run
from validate_tlc_inputs import digest_file


def main():
    manifest = Path("results/tlc_q2_extension_manifest.json")
    target = Path("results/q2_panel.json")
    ids, coords = zone_centroids(GEOMETRY)
    distance = distance_grid(coords)
    band = (distance >= 1) & (distance <= 10)
    ROOT.mkdir(parents=True, exist_ok=True)
    files = json.loads(manifest.read_text())["files"]
    expected = {(y, m) for y in (2023, 2024, 2025) for m in (5, 6)}
    assert {(f["year"], f["month"]) for f in files} == expected and len(files) == 6
    output = dict(manifest_sha256=digest_file(manifest), samples=SAMPLES, records=[],
                  implementation_sha256=digest_file(Path("src/tlc_panel.py")), complete=False)
    for entry in files:
        y, m = entry["year"], entry["month"]
        record = run(y, m, ids, band, entry, {})
        output["records"].append(record)
        output["complete"] = len(output["records"]) == len(expected)
        write_output(target, output)
        print(datetime.now(timezone.utc).isoformat(), y, m, record["counts_1_10"], flush=True)


if __name__ == "__main__":
    main()
