#!/usr/bin/env python3
"""Derive the 2021 London MSOA/LAD lookup from the external GLA archive."""

import argparse
import csv
import io
from pathlib import Path
import zipfile

import shapefile


parser = argparse.ArgumentParser()
parser.add_argument("--new-zip", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
fields = ("msoa21cd", "msoa21nm", "lad22cd", "lad22nm")
rows = []
with zipfile.ZipFile(args.new_zip) as archive:
    if archive.testzip() is not None:
        raise ValueError("Boundary archive CRC check failed")
    dbfs = sorted(name for name in archive.namelist() if name.endswith(".dbf"))
    if len(dbfs) != 33:
        raise ValueError("Expected 33 borough DBF files")
    for name in dbfs:
        reader = shapefile.Reader(dbf=io.BytesIO(archive.read(name)))
        for record in reader.iterRecords():
            item = record.as_dict()
            if set(item) != set(fields) or item["lad22nm"] != Path(name).stem:
                raise ValueError(f"Unexpected DBF fields or borough in {name}")
            rows.append({field: item[field] for field in fields})
if len(rows) != 1002 or len({item["msoa21cd"] for item in rows}) != 1002:
    raise ValueError("Unexpected or duplicate 2021 MSOA codes")
rows.sort(key=lambda item: item["msoa21cd"])
with args.output.open("x", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
print(f"Extracted {len(rows)} 2021 MSOA lookup records")
