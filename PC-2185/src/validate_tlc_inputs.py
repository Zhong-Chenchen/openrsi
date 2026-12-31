#!/usr/bin/env python3
"""Check the downloaded TLC input files against the recorded manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

import pyarrow.parquet as pq

ZONE_ZIP_SHA256 = "f6d711917bb4340f8f644d5366c51665489eb2d426dd1a4a55677721ae5adf17"


def digest_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path(".cache"))
    parser.add_argument("--geo-dir", type=Path, default=Path("data/geo"))
    parser.add_argument("--manifest", type=Path, default=Path("results/tlc_input_manifest.json"))
    parser.add_argument("--years", nargs="+", type=int, default=list(range(2019, 2026)))
    parser.add_argument("--months", nargs="+", type=int, default=[1, 4])
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    by_period = {(r["year"], r["month"]): r for r in manifest["files"]}
    periods = [(year, month) for year in sorted(set(args.years)) for month in sorted(set(args.months))]
    for year, month in periods:
        row = by_period[(year, month)]
        path = args.cache / f"yellow_tripdata_{year}-{month:02d}.parquet"
        checks = {"bytes": path.stat().st_size, "sha256": digest_file(path),
                  "rows": pq.ParquetFile(path).metadata.num_rows}
        for field, actual in checks.items():
            if actual != row[field]:
                raise ValueError(f"{path}: {field} mismatch: {actual} != {row[field]}")
        print(f"OK {year}-{month:02d} {checks['rows']} rows {checks['sha256']}")
    zone_zip = args.cache / "taxi_zones.zip"
    if digest_file(zone_zip) != ZONE_ZIP_SHA256:
        raise ValueError(f"zone archive SHA-256 mismatch: {zone_zip}")
    with zipfile.ZipFile(zone_zip) as archive:
        members = [m for m in archive.namelist() if m.endswith((".shp", ".shx", ".dbf", ".prj", ".cpg"))]
        if len(members) != 5:
            raise ValueError(f"expected five shapefile members, found {len(members)}")
        for member in members:
            extracted = args.geo_dir / member
            expected = hashlib.sha256(archive.read(member)).hexdigest()
            if digest_file(extracted) != expected:
                raise ValueError(f"extracted zone member mismatch: {extracted}")
    print(f"OK zone archive {ZONE_ZIP_SHA256} and {len(members)} extracted members")


if __name__ == "__main__":
    main()
