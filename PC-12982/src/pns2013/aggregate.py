#!/usr/bin/env python3
"""Aggregate public PNS 2013 records for state capitals; do not print records."""

import argparse
import collections
import csv
import hashlib
import json
import math
import pathlib
import zipfile


CAPITAL_CODES = {
    "11": "1100205", "12": "1200401", "13": "1302603",
    "14": "1400100", "15": "1501402", "16": "1600303",
    "17": "1721000", "21": "2111300", "22": "2211001",
    "23": "2304400", "24": "2408102", "25": "2507507",
    "26": "2611606", "27": "2704302", "28": "2800308",
    "29": "2927408", "31": "3106200", "32": "3205309",
    "33": "3304557", "35": "3550308", "41": "4106902",
    "42": "4205407", "43": "4314902", "50": "5002704",
    "51": "5103403", "52": "5208707", "53": "5300108",
}


def checked_sha256(path, expected):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected SHA-256 for {path}: {digest}")


def series(path, variable, year):
    source = json.loads(path.read_text(encoding="utf-8"))
    selected = next(row for row in source if row["id"] == variable)
    return {
        row["localidade"]["id"]: (row["localidade"]["nome"], row["serie"][year])
        for result in selected["resultados"]
        for row in result["series"]
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pns", type=pathlib.Path, required=True)
    parser.add_argument("--population", type=pathlib.Path, required=True)
    parser.add_argument("--area", type=pathlib.Path, required=True)
    parser.add_argument("--outdir", type=pathlib.Path, required=True)
    args = parser.parse_args()

    checked_sha256(args.pns, "623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913")
    checked_sha256(args.population, "fabc449c11d2dfa26eb44ecf278b5ebcb25a9b16a6ee5e0dd9e237b268d0e52f")
    checked_sha256(args.area, "0ab948c793ca5e52c580a9b53000e23db3e12798d63a3130454895c7ba92fea2")
    populations = series(args.population, "9324", "2013")
    areas = series(args.area, "12749", "2019")

    totals = collections.Counter()
    missing = collections.Counter()
    counts = collections.Counter()
    informants = collections.Counter()
    domains = collections.defaultdict(lambda: {
        "n": 0, "sum_w": 0.0, "sum_w2": 0.0, "sum_family": 0.0,
        "sum_friend": 0.0, "sum_zero": 0.0, "psus": set(), "strata": set(),
    })

    with zipfile.ZipFile(args.pns) as archive, archive.open("PNS_2013.txt") as data:
        for line in data:
            totals["all_records"] += 1
            if line[38:39] != b"1":
                continue
            totals["capital_records"] += 1
            state = line[0:2].decode("ascii")
            if state not in CAPITAL_CODES:
                raise ValueError(f"Unexpected state code {state}")
            if line[29:31] != b"01" or line[39:40] != b"1" or line[520:521] != b"1":
                continue
            totals["selected_capital_interviews"] += 1
            informants[line[522:523].decode("ascii")] += 1
            family = line[543:545].strip()
            friend = line[545:547].strip()
            weight_field = line[1404:1418].strip()
            if not family.isdigit() or not friend.isdigit():
                missing["family=" + family.decode("ascii") + ",friend=" + friend.decode("ascii")] += 1
                continue
            family_n = int(family)
            friend_n = int(friend)
            if family_n > 98 or friend_n > 98:
                missing["out_of_dictionary_range"] += 1
                continue
            try:
                weight = float(weight_field)
            except ValueError:
                weight = float("nan")
            if not math.isfinite(weight) or weight <= 0:
                missing["missing_or_invalid_weight"] += 1
                continue
            item = domains[state]
            item["n"] += 1
            item["sum_w"] += weight
            item["sum_w2"] += weight * weight
            item["sum_family"] += weight * family_n
            item["sum_friend"] += weight * friend_n
            item["sum_zero"] += weight * (family_n + friend_n == 0)
            item["psus"].add(line[9:16].decode("ascii"))
            item["strata"].add(line[2:9].decode("ascii"))
            counts["family=" + str(family_n)] += 1
            counts["friend=" + str(friend_n)] += 1
            totals["complete_capital_interviews"] += 1

    args.outdir.mkdir(parents=True, exist_ok=True)
    columns = ["state", "code", "city", "population_2013", "urban_area_km2_2019",
               "sample_n", "psus", "strata", "kish_neff", "weighted_family_mean",
               "weighted_friend_mean", "weighted_total_mean", "weighted_zero_share"]
    rows = []
    for state, code in sorted(CAPITAL_CODES.items()):
        if state not in domains or code not in populations or code not in areas:
            raise ValueError(f"Incomplete candidate city data for state={state}, municipality={code}")
        name, population = populations[code]
        area_name, area = areas[code]
        if name != area_name:
            raise ValueError(f"Inconsistent city labels for {code}: {name}, {area_name}")
        item = domains[state]
        family_mean = item["sum_family"] / item["sum_w"]
        friend_mean = item["sum_friend"] / item["sum_w"]
        rows.append({
            "state": state, "code": code, "city": name, "population_2013": population,
            "urban_area_km2_2019": area, "sample_n": item["n"],
            "psus": len(item["psus"]), "strata": len(item["strata"]),
            "kish_neff": item["sum_w"] ** 2 / item["sum_w2"],
            "weighted_family_mean": family_mean, "weighted_friend_mean": friend_mean,
            "weighted_total_mean": family_mean + friend_mean,
            "weighted_zero_share": item["sum_zero"] / item["sum_w"],
        })

    with (args.outdir / "capital_aggregates.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    report = {
        "record_counts": dict(totals), "excluded_complete_case_reasons": dict(missing),
        "informant_codes_before_missing_exclusions": dict(informants),
        "family_friend_response_frequencies": dict(sorted(counts.items())),
        "matching_count": len(rows),
        "warning": "Brasilia mapping is provisional; test the Federal District capital domain before treating it as one municipality.",
        "population": "2013 municipality estimate",
        "area": "2019 IBGE urbanized area, not 2013",
        "random_seed": None,
    }
    (args.outdir / "pns_audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
