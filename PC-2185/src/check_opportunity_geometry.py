"""Compare the cached 2020 and 2023 NYC tract-geometry mirrors."""

import csv
import json
from collections import defaultdict
from pathlib import Path

import geopandas as gpd


ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache"


def main():
    city = gpd.read_file(CACHE / "opportunity_nyc_tracts_2020_simplified.geojson")
    tiger = gpd.read_file(CACHE / "opportunity_nyc_tracts_2023.geojson")
    summary = {
        "city_source_crs": str(city.crs),
        "tiger_source_crs": str(tiger.crs),
        "city_invalid_geometries": int((~city.geometry.is_valid).sum()),
        "tiger_invalid_geometries": int((~tiger.geometry.is_valid).sum()),
        "city_empty_geometries": int(city.geometry.is_empty.sum()),
        "tiger_empty_geometries": int(tiger.geometry.is_empty.sum()),
    }
    city = city.set_index("geoid").to_crs(2263)
    tiger = tiger.set_index("tract_id").to_crs(2263)
    if not city.index.is_unique or not tiger.index.is_unique:
        raise ValueError("Duplicate geometry GEOIDs")
    common = city.index.intersection(tiger.index).sort_values()
    shifts_feet = city.loc[common].geometry.centroid.distance(tiger.loc[common].geometry.centroid)
    home_by_year = defaultdict(set)
    with (CACHE / "opportunity_hudson_flows.csv").open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            home_by_year[int(row["year"])].add(row["GEOID"])
    home_common = set.intersection(*home_by_year.values())
    shifts_common = shifts_feet.loc[sorted(home_common)]
    summary["matched_tracts"] = len(common)
    summary["city_only"] = sorted(set(city.index) - set(tiger.index))
    summary["tiger_only"] = sorted(set(tiger.index) - set(city.index))
    summary["centroid_shift_feet"] = {
        "median": float(shifts_feet.quantile(0.5)),
        "p95": float(shifts_feet.quantile(0.95)),
        "p99": float(shifts_feet.quantile(0.99)),
        "max": float(shifts_feet.max()),
        "largest_five": {key: float(value) for key, value in shifts_feet.nlargest(5).items()},
    }
    summary["common_home_tract_centroid_shift_feet"] = {
        "tracts": len(shifts_common),
        "median": float(shifts_common.quantile(0.5)),
        "p95": float(shifts_common.quantile(0.95)),
        "p99": float(shifts_common.quantile(0.99)),
        "max": float(shifts_common.max()),
        "over_1000_feet": int((shifts_common > 1000).sum()),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
