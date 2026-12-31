#!/usr/bin/env python3
"""Stream saved 2011 and 2021 OD tables into common-MSOA borough matrices."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--analysis", type=Path, required=True)
parser.add_argument("--age-zip", type=Path, required=True)
parser.add_argument("--chunks-dir", type=Path, required=True)
parser.add_argument("--comparison", type=Path, required=True)
parser.add_argument("--output-dir", type=Path, required=True)
args = parser.parse_args()
RESULTS = args.output_dir
ANALYSIS = args.analysis
CHUNK_MANIFEST = ROOT / "inputs/chunks.json"
CHUNKS = args.chunks_dir
AGE_ZIP = args.age_zip
GEOGRAPHY = args.comparison


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def matrix(rows, columns):
    return [[0] * columns for _ in range(rows)]


def selected_matrix(raw, borough_names, home_index):
    selected = matrix(32, 33)
    for origin, residence in enumerate(borough_names):
        home = home_index[residence]
        for destination, workplace in enumerate(borough_names):
            if home != home_index[workplace]:
                selected[home][destination] += raw[origin][destination]
    return selected


def add_stats(stats, value, cross):
    stats["within_london"] += value
    if cross:
        stats["cross_residence"] += value


data = json.loads(ANALYSIS.read_text())
manifest = json.loads(CHUNK_MANIFEST.read_text())
work_names = data["workplace_names"]
residence_names = data["residence_names"]
work_index = {name: index for index, name in enumerate(work_names)}
home_index = {part: index for index, name in enumerate(residence_names) for part in name.split(",")}
if len(work_names) != 33 or len(residence_names) != 32 or set(work_index) != set(home_index):
    raise ValueError("Unexpected borough ordering")

with GEOGRAPHY.open(encoding="utf-8", newline="") as handle:
    geo_rows = list(csv.DictReader(handle))
mapping = {"2011": {}, "2021": {}}
support = {"common_stable": set(), "iou_ge_0_90": set(), "iou_ge_0_95": set()}
for row in geo_rows:
    code = row["msoa_code"]
    for year in mapping:
        name = row[f"lad_name_{year}"]
        if name:
            if name not in work_index or code in mapping[year]:
                raise ValueError(f"Unexpected {year} MSOA lookup {code}")
            mapping[year][code] = name
    if row["membership"] == "both" and row["lad_code_stable"] == "True" and row["lad_name_stable"] == "True":
        support["common_stable"].add(code)
        iou = float(row["iou"])
        if iou >= 0.90:
            support["iou_ge_0_90"].add(code)
        if iou >= 0.95:
            support["iou_ge_0_95"].add(code)
if [len(mapping["2011"]), len(mapping["2021"])] != [983, 1002]:
    raise ValueError("Unexpected source geography size")
if [len(support[key]) for key in support] != [963, 920, 900]:
    raise ValueError("Unexpected common geography size")
if sha256(AGE_ZIP) != data["source_sha256"]["wu02ew_v2.zip"]:
    raise ValueError("2011 WU02EW zip hash differs from review package")

all_results = {}
for year in ("2011", "2021"):
    year_results = {
        "full": {"matrix": matrix(33, 33), "age_75_plus": Counter()},
        "scenarios": {
            name: {"matrix": matrix(33, 33), "both": Counter(),
                   "origin_only": Counter(), "destination_only": Counter(),
                   "age_75_plus": Counter()}
            for name in support
        },
        "special_destinations_by_origin_support": {name: Counter() for name in ("full", *support)},
    }
    all_results[year] = year_results


def process_london_pair(year, origin, destination, value, age_75=0):
    origin_name = mapping[year][origin]
    destination_name = mapping[year][destination]
    i, j = work_index[origin_name], work_index[destination_name]
    cross = home_index[origin_name] != home_index[destination_name]
    result = all_results[year]
    result["full"]["matrix"][i][j] += value
    add_stats(result["full"]["age_75_plus"], age_75, cross)
    for name, codes in support.items():
        scenario = result["scenarios"][name]
        origin_retained = origin in codes
        destination_retained = destination in codes
        if origin_retained:
            add_stats(scenario["origin_only"], value, cross)
        if destination_retained:
            add_stats(scenario["destination_only"], value, cross)
        if origin_retained and destination_retained:
            scenario["matrix"][i][j] += value
            add_stats(scenario["both"], value, cross)
            add_stats(scenario["age_75_plus"], age_75, cross)


def process_special(year, origin, destination, value):
    if destination and destination[0].isdigit():
        result = all_results[year]["special_destinations_by_origin_support"]
        result["full"][destination] += value
        for name, codes in support.items():
            if origin in codes:
                result[name][destination] += value


old_seen = set()
old_indices = {code: index for index, code in enumerate(mapping["2011"])}
old_rows = 0
with zipfile.ZipFile(AGE_ZIP) as archive:
    with io.TextIOWrapper(archive.open("wu02ew_v2.csv"), encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        expected_header = ["Area of residence", "Area of workplace", "All categories: Age 16 and over",
                           "16-24", "25-34", "35-49", "50-64", "65-74", "75+"]
        if next(reader) != expected_header:
            raise ValueError("Unexpected 2011 age table columns")
        for row in reader:
            old_rows += 1
            value = int(row[2])
            ages = [int(item) for item in row[3:]]
            if value < 0 or value != sum(ages):
                raise ValueError(f"2011 age partition mismatch at row {old_rows}")
            origin, destination = row[:2]
            if origin not in mapping["2011"]:
                continue
            if destination not in mapping["2011"]:
                process_special("2011", origin, destination, value)
                continue
            pair = old_indices[origin] * len(old_indices) + old_indices[destination]
            if pair in old_seen:
                raise ValueError(f"Duplicate 2011 pair {origin}, {destination}")
            old_seen.add(pair)
            process_london_pair("2011", origin, destination, value, ages[-1])
if old_rows != 2402201 or len(old_seen) != 352300:
    raise ValueError("Unexpected 2011 national or London OD row count")

new_prefixes = sorted({code[:-1] for code in mapping["2021"]})
manifest_files = {item["name"]: item for item in manifest["files"]}
expected_names = {f"odwp01ew_{prefix}.csv" for prefix in new_prefixes}
if set(manifest_files) != expected_names or len(new_prefixes) != 120:
    raise ValueError("2021 chunk manifest and required prefixes differ")
destination_copy = matrix(33, 33)
new_seen_origins = set()
new_rows = 0
new_pairs = 0
origin_digest = 0
destination_digest = 0
modulus = 1 << 128
checks_by_method = Counter()
for prefix in new_prefixes:
    path = CHUNKS / f"odwp01ew_{prefix}.csv"
    entry = manifest_files[path.name]
    blob = path.read_bytes()
    if len(blob) != entry["bytes"] or hashlib.sha256(blob).hexdigest() != entry["sha256"]:
        raise ValueError(f"Chunk hash or length mismatch: {path.name}")
    if entry["verification"] == "github_blob_sha1":
        git_header = f"blob {len(blob)}\0".encode("ascii")
        if hashlib.sha1(git_header + blob).hexdigest() != entry["github_blob_sha1"]:
            raise ValueError(f"Chunk publisher blob hash mismatch: {path.name}")
    checks_by_method[entry["verification"]] += 1
    file_rows = 0
    with io.TextIOWrapper(io.BytesIO(blob), encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["from", "to", "value"]:
            raise ValueError(f"Unexpected 2021 chunk columns: {path.name}")
        for row in reader:
            file_rows += 1
            origin, destination, value = row["from"], row["to"], int(row["value"])
            if value < 0 or not (origin.startswith(prefix) or destination.startswith(prefix)):
                raise ValueError(f"Invalid 2021 chunk row in {path.name}")
            origin_native = origin.startswith(prefix) and origin in mapping["2021"]
            destination_native = destination.startswith(prefix) and destination in mapping["2021"]
            if origin_native:
                new_seen_origins.add(origin)
                if destination not in mapping["2021"]:
                    process_special("2021", origin, destination, value)
            if origin not in mapping["2021"] or destination not in mapping["2021"]:
                continue
            encoded = f"{origin},{destination},{value}".encode("ascii")
            pair_hash = int.from_bytes(hashlib.sha256(encoded).digest()[:16], "big")
            if origin_native:
                new_pairs += 1
                process_london_pair("2021", origin, destination, value)
                origin_digest = (origin_digest + pair_hash) % modulus
            if destination_native:
                i = work_index[mapping["2021"][origin]]
                j = work_index[mapping["2021"][destination]]
                destination_copy[i][j] += value
                destination_digest = (destination_digest + pair_hash) % modulus
    if file_rows != entry["rows"]:
        raise ValueError(f"Chunk row count mismatch: {path.name}")
    new_rows += file_rows
if new_seen_origins != set(mapping["2021"]) or new_pairs != 302912:
    raise ValueError("Unexpected 2021 origin or London pair coverage")
if destination_copy != all_results["2021"]["full"]["matrix"] or origin_digest != destination_digest:
    raise ValueError("2021 origin and destination chunks disagree")
if f"{origin_digest:032x}" != data["source_checks"]["2021"]["origin_destination_pair_digest"]:
    raise ValueError("2021 pair digest differs from review package")

for year in ("2011", "2021"):
    result = all_results[year]
    raw = result["full"]["matrix"]
    if raw != data["flows_33_by_33"][year]:
        raise ValueError(f"{year} baseline 33-by-33 matrix mismatch")
    selected = selected_matrix(raw, work_names, home_index)
    if selected != data["selected_cross_area_32_by_33"][year]:
        raise ValueError(f"{year} baseline selected matrix mismatch")
    result["full"]["selected_32_by_33"] = selected
    result["full"]["totals"] = {"within_london": sum(map(sum, raw)),
                                "cross_residence": sum(map(sum, selected))}
    for scenario in result["scenarios"].values():
        selected = selected_matrix(scenario["matrix"], work_names, home_index)
        if sum(map(sum, scenario["matrix"])) != scenario["both"]["within_london"]:
            raise ValueError(f"{year} within-London support count mismatch")
        if sum(map(sum, selected)) != scenario["both"]["cross_residence"]:
            raise ValueError(f"{year} cross-area support count mismatch")
        scenario["selected_32_by_33"] = selected
        scenario["coverage_both"] = {
            key: scenario["both"][key] / result["full"]["totals"][key]
            for key in ("within_london", "cross_residence")
        }
if all_results["2011"]["full"]["age_75_plus"]["cross_residence"] != 7438:
    raise ValueError("2011 baseline 75+ cross-area total mismatch")
if dict(all_results["2021"]["special_destinations_by_origin_support"]["full"]) != data["source_checks"]["2021"]["special_destination_counts"]:
    raise ValueError("2021 special destination totals differ from review package")

payload = {
    "description": "London 16+ OD flows with both MSOA endpoints restricted to a common support",
    "support_definitions": {
        "common_stable": "Identical MSOA code and unchanged LAD code and name in both source vintages",
        "iou_ge_0_90": "common_stable with polygon IoU >= 0.90, chosen after examining the representations",
        "iou_ge_0_95": "common_stable with polygon IoU >= 0.95, chosen after examining the representations",
    },
    "support_counts": {name: len(codes) for name, codes in support.items()},
    "support_counts_by_borough": {
        name: {borough: sum(mapping["2011"][code] == borough for code in codes) for borough in work_names}
        for name, codes in support.items()
    },
    "residence_names": residence_names,
    "workplace_names": work_names,
    "source_sha256": {"age_zip_2011": sha256(AGE_ZIP), "analysis_json": sha256(ANALYSIS),
                      "chunk_manifest": sha256(CHUNK_MANIFEST), "msoa_comparison": sha256(GEOGRAPHY)},
    "checks": {"2011_national_rows": old_rows, "2011_london_pairs": len(old_seen),
               "2011_age_partitions_checked": old_rows,
               "2021_chunks": len(new_prefixes), "2021_chunk_rows": new_rows,
               "2021_origin_msoas": len(new_seen_origins), "2021_london_pairs": new_pairs,
               "2021_origin_destination_matrix_and_pair_digest_agree": True,
               "2021_pair_digest": f"{origin_digest:032x}", "2021_chunk_verification_methods": checks_by_method,
               "baseline_matrices_match_review_package": True},
    "years": all_results,
}
RESULTS.mkdir(mode=0o700, parents=True, exist_ok=True)
with (RESULTS / "flows.json").open("x", encoding="utf-8") as handle:
    json.dump(payload, handle, indent=2)
    handle.write("\n")
print(json.dumps({"support_counts": payload["support_counts"], "checks": payload["checks"],
                  "totals": {year: {"full": all_results[year]["full"]["totals"],
                                    **{name: {"both": scenario["both"],
                                              "coverage_both": scenario["coverage_both"]}
                                       for name, scenario in all_results[year]["scenarios"].items()}}
                             for year in ("2011", "2021")}}, indent=2))
