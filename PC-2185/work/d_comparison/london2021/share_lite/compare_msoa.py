#!/usr/bin/env python3
"""Compare locally saved 2011 and 2021 London MSOA codes and polygons."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import platform
import statistics
import sys
import zipfile

import shapefile
import shapely
from shapely.geometry import shape
from shapely.validation import explain_validity


ROOT = Path(__file__).resolve().parent
OLD_PREFIX = "statistical-gis-boundaries-london/ESRI/MSOA_2011_London_gen_MHW"
parser = argparse.ArgumentParser()
parser.add_argument("--old-zip", type=Path, required=True)
parser.add_argument("--new-zip", type=Path, required=True)
parser.add_argument("--old-lookup", type=Path, required=True)
parser.add_argument("--new-lookup", type=Path, required=True)
parser.add_argument("--output-dir", type=Path, required=True)
args = parser.parse_args()
OLD_ZIP = args.old_zip
NEW_ZIP = args.new_zip
OLD_LOOKUP = args.old_lookup
NEW_LOOKUP = args.new_lookup
OUTPUT = args.output_dir


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def shape_reader(archive, prefix):
    return shapefile.Reader(shp=io.BytesIO(archive.read(prefix + ".shp")),
                            shx=io.BytesIO(archive.read(prefix + ".shx")),
                            dbf=io.BytesIO(archive.read(prefix + ".dbf")))


def load_lookup(path, code_key, name_key, lad_code_key, lad_name_key):
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            code = row[code_key]
            value = (row[name_key], row[lad_code_key], row[lad_name_key])
            if code in result and result[code] != value:
                raise ValueError(f"Conflicting lookup rows for {code}")
            result[code] = value
    return result


def load_shapes(path, prefixes, fields):
    result = {}
    repairs = []
    projections = set()
    with zipfile.ZipFile(path) as archive:
        if prefixes is None:
            prefixes = sorted(name[:-4] for name in archive.namelist() if name.endswith(".shp"))
        for prefix in prefixes:
            projections.add(archive.read(prefix + ".prj").decode("utf-8-sig"))
            for entry in shape_reader(archive, prefix).iterShapeRecords():
                attributes = entry.record.as_dict()
                code = attributes[fields[0]]
                if code in result:
                    raise ValueError(f"Duplicate MSOA shape {code}")
                geometry = shape(entry.shape.__geo_interface__)
                if not geometry.is_valid:
                    reason = explain_validity(geometry)
                    original_area = geometry.area
                    geometry = shapely.make_valid(geometry)
                    if not geometry.is_valid:
                        raise ValueError(f"Unable to repair {code}")
                    repairs.append({"code": code, "reason": reason,
                                    "area_before_m2": original_area,
                                    "area_after_m2": geometry.area,
                                    "repaired_type": geometry.geom_type})
                if geometry.is_empty or geometry.area <= 0:
                    raise ValueError(f"Empty polygon {code}")
                result[code] = {
                    "attributes": tuple(attributes[field] for field in fields[1:]),
                    "geometry": geometry,
                }
    return result, repairs, sorted(projections)


def check_lookup(label, geometries, lookup):
    if set(geometries) != set(lookup):
        raise ValueError(f"{label} lookup and shape code sets differ")
    for code, row in geometries.items():
        if row["attributes"] != lookup[code]:
            raise ValueError(f"{label} lookup and shape attributes differ for {code}")


old_lookup = load_lookup(OLD_LOOKUP, "MSOA11CD", "MSOA11NM", "LAD11CD", "LAD11NM")
new_lookup = load_lookup(NEW_LOOKUP, "msoa21cd", "msoa21nm", "lad22cd", "lad22nm")
old, old_repairs, old_projections = load_shapes(
    OLD_ZIP, [OLD_PREFIX], ("MSOA11CD", "MSOA11NM", "LAD11CD", "LAD11NM"))
new, new_repairs, new_projections = load_shapes(
    NEW_ZIP, None, ("msoa21cd", "msoa21nm", "lad22cd", "lad22nm"))
check_lookup("2011", old, old_lookup)
check_lookup("2021", new, new_lookup)
if len(old) != 983 or len(new) != 1002:
    raise ValueError("Unexpected number of London MSOA polygons")
if len(old_projections) != 1 or len(new_projections) != 1:
    raise ValueError("Inconsistent projection inside a year's shapefiles")
if any("British_National_Grid" not in item or 'UNIT["Meter",1.0]' not in item
       for item in old_projections + new_projections):
    raise ValueError("Expected British National Grid metre coordinates")

old_codes = set(old)
new_codes = set(new)
common_codes = old_codes & new_codes
rows = []
for code in sorted(old_codes | new_codes):
    old_entry = old.get(code)
    new_entry = new.get(code)
    old_attributes = old_entry["attributes"] if old_entry else ("", "", "")
    new_attributes = new_entry["attributes"] if new_entry else ("", "", "")
    row = {
        "msoa_code": code,
        "membership": "both" if old_entry and new_entry else ("2011_only" if old_entry else "2021_only"),
        "msoa_name_2011": old_attributes[0], "msoa_name_2021": new_attributes[0],
        "lad_code_2011": old_attributes[1], "lad_code_2021": new_attributes[1],
        "lad_name_2011": old_attributes[2], "lad_name_2021": new_attributes[2],
        "lad_code_stable": (old_attributes[1] == new_attributes[1]) if old_entry and new_entry else "",
        "lad_name_stable": (old_attributes[2] == new_attributes[2]) if old_entry and new_entry else "",
        "area_2011_m2": old_entry["geometry"].area if old_entry else "",
        "area_2021_m2": new_entry["geometry"].area if new_entry else "",
        "intersection_m2": "", "union_m2": "", "symmetric_difference_m2": "", "iou": "",
    }
    if old_entry and new_entry:
        old_geometry, new_geometry = old_entry["geometry"], new_entry["geometry"]
        intersection = old_geometry.intersection(new_geometry).area
        union = old_geometry.union(new_geometry).area
        symmetric_difference = old_geometry.symmetric_difference(new_geometry).area
        if union <= 0 or abs(union - (old_geometry.area + new_geometry.area - intersection)) > max(union * 1e-8, 1e-4):
            raise ValueError(f"Unexpected intersection or union area for {code}")
        row.update({"intersection_m2": intersection, "union_m2": union,
                    "symmetric_difference_m2": symmetric_difference, "iou": intersection / union})
    rows.append(row)

shared = [row for row in rows if row["membership"] == "both"]
stable = [row for row in shared if row["lad_code_stable"] and row["lad_name_stable"]]
iou_values = sorted(row["iou"] for row in stable)
if not iou_values:
    raise ValueError("No stable administrative MSOA codes")


def quantile(values, fraction):
    position = (len(values) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    return values[lower] + (position - lower) * (values[upper] - values[lower])


summary = {
    "description": "Comparison of London MSOA codes and same-code polygon representations",
    "source_sha256": {name: sha256(path) for name, path in (
        ("2011_boundary_zip", OLD_ZIP), ("2021_boundary_zip", NEW_ZIP),
        ("2011_lookup_csv", OLD_LOOKUP), ("2021_lookup_csv", NEW_LOOKUP))},
    "versions": {"python": sys.version, "platform": platform.platform(),
                 "pyshp": shapefile.__version__, "shapely": shapely.__version__,
                 "geos": shapely.geos_version_string},
    "projection_wkt": {"2011": old_projections[0], "2021": new_projections[0]},
    "boundary_caution": "2011 polygons are generalised MHW, 2021 polygons are from another "
                        "representation. Differences do not alone identify administrative changes.",
    "counts": {"2011": len(old), "2021": len(new), "common_codes": len(shared),
               "2011_only": len(old_codes - new_codes), "2021_only": len(new_codes - old_codes),
               "common_stable_lad_code_and_name": len(stable),
               "changed_lad_code": sum(not row["lad_code_stable"] for row in shared),
               "changed_lad_name": sum(not row["lad_name_stable"] for row in shared)},
    "shared_admin_changes": [row for row in shared if not row["lad_code_stable"] or not row["lad_name_stable"]],
    "iou_stable_lad": {"min": iou_values[0], "p01": quantile(iou_values, 0.01),
                       "p05": quantile(iou_values, 0.05), "p10": quantile(iou_values, 0.10),
                       "median": statistics.median(iou_values), "p90": quantile(iou_values, 0.90),
                       "p95": quantile(iou_values, 0.95), "p99": quantile(iou_values, 0.99),
                       "max": iou_values[-1],
                       "counts_at_or_above": {str(t): sum(value >= t for value in iou_values)
                                              for t in (0.9, 0.95, 0.98, 0.99, 0.995)}},
    "geometry_repairs": {"method": "shapely.make_valid", "2011": old_repairs, "2021": new_repairs},
    "by_lad": {},
}
for row in rows:
    for year, suffix in (("2011", "2011"), ("2021", "2021")):
        lad = row[f"lad_name_{suffix}"]
        if lad:
            counts = summary["by_lad"].setdefault(lad, Counter())
            counts[year] += 1
            if row["membership"] == "both" and row["lad_code_stable"] and row["lad_name_stable"]:
                counts[f"common_stable_{year}"] += 1

OUTPUT.mkdir(mode=0o700, parents=True, exist_ok=True)
with (OUTPUT / "msoa_comparison.csv").open("x", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
with (OUTPUT / "geography.json").open("x", encoding="utf-8") as handle:
    json.dump(summary, handle, indent=2, ensure_ascii=False)
    handle.write("\n")
print(json.dumps({"counts": summary["counts"], "iou_stable_lad": summary["iou_stable_lad"],
                  "repairs": {"2011": len(old_repairs), "2021": len(new_repairs)},
                  "shared_admin_changes": summary["shared_admin_changes"]}, indent=2))
