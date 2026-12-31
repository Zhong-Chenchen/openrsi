#!/usr/bin/env python3
"""Stream and compare the 2011 age and travel-mode workplace flows."""

import csv
import hashlib
import io
import itertools
import json
import os
from pathlib import Path
import zipfile


WORK = Path(__file__).resolve().parent
COMPARISON = WORK.parent
AGE_ARCHIVE = WORK / "cache/wu02ew_v2.zip"
MODE_ARCHIVE = COMPARISON / "cache/london_msoa/wu03ew_v2.zip"
LOOKUP = COMPARISON / "cache/london_msoa/lookup.csv"
SAVED = COMPARISON / "cache/london_msoa/wu03ew_borough_matrix.json"
EXPECTED = {
    str(AGE_ARCHIVE): "bd2bdcd90d467f648ebf6cafc608ffca28591ddffd351dd1f0c056bba5bde963",
    str(MODE_ARCHIVE): "9b0bea04a8c0f20ead0dd7b6b5f40d4eecae29cf807e435d8c62264ca1e7254a",
    str(LOOKUP): "68a2d55d288c80189fc41f460f4167eb51cfe7c5aa5d8b7b974db6c4326f2537",
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


for filename, expected in EXPECTED.items():
    assert sha256(Path(filename)) == expected, filename
saved = json.loads(SAVED.read_text(encoding="utf-8"))
names = saved["names"]
positions = {name: index for index, name in enumerate(names)}
assert len(names) == len(positions) == 33

borough = {}
with LOOKUP.open(encoding="utf-8-sig", newline="") as handle:
    for row in csv.DictReader(handle):
        code, name = row["MSOA11CD"], row["LAD11NM"]
        if code in borough:
            assert borough[code] == name
        borough[code] = name
assert len(borough) == 983 and set(borough.values()) == set(names)
code_positions = {code: index for index, code in enumerate(borough)}


def matrix(height, width):
    return [[0 for _ in range(width)] for _ in range(height)]


all_age = matrix(33, 33)
over_75 = matrix(33, 33)
age_16_74 = matrix(33, 33)
special = {}
seen = set()
counts = {"national_rows": 0, "london_to_london_rows": 0,
          "age_partition_mismatch": 0, "mode_partition_mismatch": 0,
          "matching_key_mismatch": 0, "matching_total_mismatch": 0,
          "work_from_home_mode_with_london_workplace": 0,
          "work_from_home_mode_in_cross_residence_area": 0}
combined_core = {"City of London", "Westminster"}

with zipfile.ZipFile(AGE_ARCHIVE) as age_zip, zipfile.ZipFile(MODE_ARCHIVE) as mode_zip:
    with (io.TextIOWrapper(age_zip.open("wu02ew_v2.csv"), encoding="utf-8-sig", newline="") as age_file,
          io.TextIOWrapper(mode_zip.open("wu03ew_v2.csv"), encoding="utf-8-sig", newline="") as mode_file):
        age_rows, mode_rows = csv.reader(age_file), csv.reader(mode_file)
        age_header, mode_header = next(age_rows), next(mode_rows)
        assert age_header == ["Area of residence", "Area of workplace", "All categories: Age 16 and over",
                              "16-24", "25-34", "35-49", "50-64", "65-74", "75+"]
        assert mode_header[:4] == ["Area of residence", "Area of workplace",
                                   "All categories: Method of travel to work", "Work mainly at or from home"]
        for age_row, mode_row in itertools.zip_longest(age_rows, mode_rows):
            assert age_row is not None and mode_row is not None, "row counts differ"
            counts["national_rows"] += 1
            assert age_row[:2] == mode_row[:2], (counts["national_rows"], age_row[:2], mode_row[:2])
            total = int(age_row[2])
            assert total == int(mode_row[2]), (counts["national_rows"], age_row[:3], mode_row[:3])
            ages = list(map(int, age_row[3:]))
            modes = list(map(int, mode_row[3:]))
            assert total == sum(ages) == sum(modes), (counts["national_rows"], age_row, mode_row)
            residence = borough.get(age_row[0])
            workplace = borough.get(age_row[1])
            if residence is None:
                continue
            if workplace is None:
                if age_row[1].startswith("OD"):
                    item = special.setdefault(age_row[1], {"all_16_plus": 0, "age_75_plus": 0, "rows": 0})
                    item["rows"] += 1
                    item["all_16_plus"] += total
                    item["age_75_plus"] += ages[-1]
                continue
            counts["london_to_london_rows"] += 1
            pair = code_positions[age_row[0]] * len(borough) + code_positions[age_row[1]]
            assert pair not in seen, (age_row[0], age_row[1])
            seen.add(pair)
            i, j = positions[residence], positions[workplace]
            all_age[i][j] += total
            over_75[i][j] += ages[-1]
            age_16_74[i][j] += sum(ages[:-1])
            counts["work_from_home_mode_with_london_workplace"] += modes[0]
            same_residence_area = residence == workplace or {residence, workplace} <= combined_core
            if not same_residence_area:
                counts["work_from_home_mode_in_cross_residence_area"] += modes[0]

assert counts["national_rows"] == 2402201
assert counts["london_to_london_rows"] == 352300
assert all_age == saved["matrix"]
assert sum(map(sum, all_age)) == 2926149
assert all(all_age[i][j] == age_16_74[i][j] + over_75[i][j]
           for i in range(33) for j in range(33))

residence_names = [name for name in names if name not in combined_core] + ["Westminster,City of London"]
residence_positions = {name: index for index, name in enumerate(residence_names)}
residence_positions["City of London"] = residence_positions["Westminster,City of London"]
residence_positions["Westminster"] = residence_positions["Westminster,City of London"]
selected = {"all_16_plus": matrix(32, 33), "age_16_74": matrix(32, 33),
            "age_75_plus": matrix(32, 33)}
sources = {"all_16_plus": all_age, "age_16_74": age_16_74, "age_75_plus": over_75}
for i, residence in enumerate(names):
    for j, workplace in enumerate(names):
        target = residence_positions[residence]
        if target == residence_positions[workplace]:
            continue
        for key, source in sources.items():
            selected[key][target][j] += source[i][j]

all_totals = {key: sum(map(sum, value)) for key, value in sources.items()}
selected_totals = {key: sum(map(sum, value)) for key, value in selected.items()}
assert selected_totals["all_16_plus"] == 2086834
assert selected_totals["all_16_plus"] == selected_totals["age_16_74"] + selected_totals["age_75_plus"]
result = {
    "description": "2011 released WU02EW v2 age rows compared to WU03EW v2, aggregated to London boroughs",
    "source_sha256": {"wu02ew_v2.zip": EXPECTED[str(AGE_ARCHIVE)],
                      "wu03ew_v2.zip": EXPECTED[str(MODE_ARCHIVE)],
                      "lookup.csv": EXPECTED[str(LOOKUP)],
                      "previous_33_by_33_matrix": sha256(SAVED)},
    "age_header": age_header, "mode_header": mode_header,
    "checks": counts, "special_destination_codes_for_london_residents": special,
    "within_london_33_by_33": {"residence_names": names, "workplace_names": names,
                               "totals": all_totals, "matrices": sources},
    "selected_32_by_33_cross_residence_area": {"residence_names": residence_names,
        "workplace_names": names, "totals": selected_totals, "matrices": selected},
}
output = WORK / "age_matrices_2011.json"
temporary = WORK / "age_matrices_2011.json.tmp"
temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
os.replace(temporary, output)
print(json.dumps({"checks": counts, "within_london": all_totals,
                  "selected_cross_residence_area": selected_totals,
                  "special_destinations": special, "output": output.name,
                  "output_sha256": sha256(output)}, indent=2))
