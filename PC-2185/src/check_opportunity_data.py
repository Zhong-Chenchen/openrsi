"""Audit a cached LODES-derived sample and two tract-geometry mirrors."""

import csv
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache"
FLOW_PATH = CACHE / "opportunity_hudson_flows.csv"
WORKER_PATH = CACHE / "opportunity_hudson_workers.csv"
GEOMETRY_PATHS = {
    "nyc_2020_simplified": (CACHE / "opportunity_nyc_tracts_2020_simplified.geojson", "geoid"),
    "nyc_2023_tiger_mirror": (CACHE / "opportunity_nyc_tracts_2023.geojson", "tract_id"),
}
DESTINATIONS = ("hy_9901", "hy_9902", "hy_9903")
YEARS = tuple(range(2009, 2021))


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def main():
    rows = read_csv(FLOW_PATH)
    workers = read_csv(WORKER_PATH)
    worker_keys = Counter((r["year"], r["h_trct"]) for r in workers)
    flow_keys = Counter((r["year"], r["GEOID"]) for r in rows)
    if any(n != 1 for n in worker_keys.values()) or any(n != 1 for n in flow_keys.values()):
        raise ValueError("Duplicate tract-year keys")
    worker_lookup = {(r["year"], r["h_trct"]): int(r["total_workers"]) for r in workers}
    mismatched_workers = [
        [r["year"], r["GEOID"]]
        for r in rows
        if worker_lookup.get((r["year"], r["GEOID"])) != int(r["workers"])
    ]
    invalid_flows = [
        [r["year"], r["GEOID"]]
        for r in rows
        if (
            any(int(r[k]) < 0 for k in DESTINATIONS)
            or sum(int(r[k]) for k in DESTINATIONS) != int(r["hy"])
            or int(r["hy"]) > int(r["workers"])
        )
    ]
    by_year = defaultdict(list)
    for row in rows:
        by_year[int(row["year"])].append(row)
    if set(by_year) != set(YEARS):
        raise ValueError("Unexpected set of years")

    geometries = {}
    geometry_keys = {}
    for name, (path, key) in GEOMETRY_PATHS.items():
        with path.open(encoding="utf-8") as stream:
            collection = json.load(stream)
        features = collection["features"]
        counts = Counter(feature["properties"][key] for feature in features)
        geometry_keys[name] = set(counts)
        geometries[name] = {
            "features": len(features),
            "unique_geoid": len(counts),
            "duplicate_geoid": sorted(k for k, n in counts.items() if n != 1),
            "missing_geometry": sum(feature.get("geometry") is None for feature in features),
        }

    support = set.intersection(*(set(r["GEOID"] for r in by_year[y]) for y in YEARS))
    support &= geometry_keys["nyc_2020_simplified"]
    output = {
        "flow_rows": len(rows),
        "worker_rows": len(workers),
        "worker_disagreements": mismatched_workers,
        "invalid_flows": invalid_flows,
        "geometries": geometries,
        "all_year_support_size_2020_geometry": len(support),
        "yearly_observed": {},
        "yearly_common_support": {},
    }
    for year in YEARS:
        annual = by_year[year]
        annual_ids = set(r["GEOID"] for r in annual)
        output["yearly_observed"][str(year)] = {
            "home_tracts": len(annual),
            "positive_exposure": sum(int(r["workers"]) > 0 for r in annual),
            "missing_2020_geometry": sorted(annual_ids - geometry_keys["nyc_2020_simplified"]),
            "missing_2023_geometry": sorted(annual_ids - geometry_keys["nyc_2023_tiger_mirror"]),
            "zero_cells_by_destination": {k: sum(int(r[k]) == 0 for r in annual) for k in DESTINATIONS},
        }

        common = [r for r in annual if r["GEOID"] in support]
        totals = [int(r["workers"]) for r in common]
        denominator = (sum(totals) ** 2 - sum(v * v for v in totals)) // 2
        numerator = 0
        for key in DESTINATIONS:
            values = [int(r[key]) for r in common]
            numerator += (sum(values) ** 2 - sum(v * v for v in values)) // 2
        masks = Counter(
            sum((1 << i) for i, key in enumerate(DESTINATIONS) if int(r[key]) > 0)
            for r in common
        )
        positive_pairs = sum(n * (n - 1) // 2 for mask, n in masks.items() if mask)
        positive_pairs += sum(masks[a] * masks[b] for a, b in combinations(masks, 2) if a & b)
        output["yearly_common_support"][str(year)] = {
            "home_tracts": len(common),
            "tract_pairs": len(common) * (len(common) - 1) // 2,
            "positive_tract_pairs": positive_pairs,
            "workers": sum(totals),
            "destination_totals": {k: sum(int(r[k]) for r in common) for k in DESTINATIONS},
            "worker_pairs": denominator,
            "same_target_tract_pairs": numerator,
            "pair_fraction": numerator / denominator,
        }

    example = {}
    for year in (2019, 2020):
        selected = {r["GEOID"]: r for r in by_year[year] if r["GEOID"] in {"36005000400", "36005001600"}}
        a, b = selected["36005000400"], selected["36005001600"]
        example[str(year)] = {
            "workers": [int(a["workers"]), int(b["workers"])],
            "destination_counts": [[int(a[k]), int(b[k])] for k in DESTINATIONS],
            "worker_pairs": int(a["workers"]) * int(b["workers"]),
            "same_target_tract_pairs": sum(int(a[k]) * int(b[k]) for k in DESTINATIONS),
        }
    output["example_tract_pair"] = example
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
