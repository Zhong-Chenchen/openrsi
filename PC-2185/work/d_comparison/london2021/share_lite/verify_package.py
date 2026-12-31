#!/usr/bin/env python3
"""Check hashes, local links, basic privacy patterns and saved audit results."""

from collections import Counter
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


manifest = {}
for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
    if not match:
        raise ValueError("Malformed SHA256SUMS entry")
    digest, name = match.groups()
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts or name in manifest:
        raise ValueError(f"Invalid or duplicate manifest path: {name}")
    manifest[name] = digest
files = {path.relative_to(ROOT).as_posix(): path for path in ROOT.rglob("*") if path.is_file()}
expected = set(files) - {"SHA256SUMS"}
if set(manifest) != expected:
    raise ValueError(f"Manifest coverage differs: {set(manifest) ^ expected}")
for name, digest in manifest.items():
    if sha256(files[name]) != digest:
        raise ValueError(f"SHA-256 mismatch: {name}")

for name, path in files.items():
    if path.is_symlink():
        raise ValueError(f"Symlink is not permitted in the package: {name}")
    if path.suffix.lower() in {".zip", ".shp", ".shx", ".dbf", ".xlsx", ".geojson"}:
        raise ValueError(f"Unexpected source data file: {name}")
    text = path.read_text(encoding="utf-8")
    markers = ["/" + "home" + "/", "/" + "Users" + "/", "C:" + "\\" + "Users" + "\\"]
    login = os.environ.get("USER", Path.home().name)
    if len(login) >= 4 and login not in {"root", "user", "admin"}:
        markers.append(login)
    if any(marker in text for marker in markers):
        raise ValueError(f"Personal path or local login found in {name}")

links = 0
for name, path in files.items():
    if path.suffix != ".md":
        continue
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        relative = Path(unquote(parsed.path))
        if relative.is_absolute():
            raise ValueError(f"Absolute local link in {name}: {target}")
        destination = (path.parent / relative).resolve()
        if not destination.is_relative_to(ROOT) or not destination.exists():
            raise ValueError(f"Missing or external relative link in {name}: {target}")
        links += 1

source_document = (ROOT / "SOURCES.md").read_text(encoding="utf-8")
for name in files:
    if f"`{name}`" not in source_document:
        raise ValueError(f"File provenance missing from SOURCES.md: {name}")

geography = json.loads((ROOT / "results/geography.json").read_text())
flows = json.loads((ROOT / "results/flows.json").read_text())
fits = json.loads((ROOT / "results/fits.json").read_text())
chunks = json.loads((ROOT / "inputs/chunks.json").read_text())
source_hashes = json.loads((ROOT / "inputs/source_hashes.json").read_text())
with (ROOT / "results/msoa_comparison.csv").open(encoding="utf-8", newline="") as handle:
    rows = list(csv.DictReader(handle))
memberships = Counter(row["membership"] for row in rows)
if memberships != {"both": 963, "2011_only": 20, "2021_only": 39}:
    raise ValueError("Unexpected 2011/2021 MSOA code memberships")
common = [row for row in rows if row["membership"] == "both"]
for row in common:
    if row["lad_code_stable"] != "True" or row["lad_name_stable"] != "True":
        raise ValueError("A common MSOA changes administrative assignment")
    intersection, union = float(row["intersection_m2"]), float(row["union_m2"])
    if not math.isclose(float(row["iou"]), intersection / union, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("A saved MSOA IoU does not match its areas")
counts = {"common_stable": len(common),
          "iou_ge_0_90": sum(float(row["iou"]) >= 0.90 for row in common),
          "iou_ge_0_95": sum(float(row["iou"]) >= 0.95 for row in common)}
if counts != flows["support_counts"] or geography["counts"]["common_codes"] != len(common):
    raise ValueError("Geometry and flow support counts differ")

for year_index, year in enumerate(("2011", "2021")):
    year_flows = flows["years"][year]
    for scenario in ("full", *counts):
        item = year_flows["full"] if scenario == "full" else year_flows["scenarios"][scenario]
        cross = sum(map(sum, item["selected_32_by_33"]))
        expected_cross = item["totals"]["cross_residence"] if scenario == "full" else item["both"]["cross_residence"]
        observed = fits["scenarios"][scenario]["commuting_16_plus"]["full"]["observed_counts"][year_index]
        if cross != expected_cross or cross != observed:
            raise ValueError(f"Flow and model counts differ for {year} {scenario}")
methods = Counter(item["verification"] for item in chunks["files"])
if len(chunks["files"]) != 120 or methods != {"github_blob_sha1": 99, "repeat_download_equal": 21}:
    raise ValueError("Unexpected 2021 chunk verification methods")
if flows["source_sha256"]["analysis_json"] != source_hashes["files"]["external_analysis_json"]["sha256"]:
    raise ValueError("External analysis input hashes differ")

print(json.dumps({"manifest_files": len(manifest), "local_links_checked": links,
                  "msoa_code_rows": len(rows), "flow_and_model_scenarios_checked": 8,
                  "chunk_verification_methods": dict(methods),
                  "privacy_pattern_scan": "passed"}, indent=2))
