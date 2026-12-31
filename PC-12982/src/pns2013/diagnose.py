#!/usr/bin/env python3
"""Audit the 2013 PNS sampling keys and selected-person calibration fields."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import pathlib
import zipfile


EXPECTED_SHA256 = "623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pns", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    digest = hashlib.sha256(args.pns.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"Unexpected PNS archive hash: {digest}")

    counts = Counter()
    interview_status = Counter()
    selected_conditions = Counter()
    key_missing = Counter()
    n001_codes = Counter()
    informant_by_e011 = Counter()
    all_psus = set()
    valid_psus = set()
    psu_areas = defaultdict(set)
    psu_strata = defaultdict(set)
    strata_states = defaultdict(set)
    poststrata = defaultdict(lambda: {"preweight": 0.0, "weight": 0.0, "targets": set(), "n": 0, "areas": set()})
    health_weight = 0.0
    good_health_weight = 0.0
    adult_weight = 0.0

    with zipfile.ZipFile(args.pns) as archive, archive.open("PNS_2013.txt") as data:
        for line in data:
            counts["records"] += 1
            state = line[0:2].decode("ascii")
            stratum = line[2:9].decode("ascii")
            psu = line[9:16].decode("ascii")
            household_status = line[29:31].decode("ascii")
            area = line[38:39].decode("ascii")
            selected = line[39:40].decode("ascii")
            interview = line[520:521].decode("ascii")
            for label, key in (("state", state), ("stratum", stratum), ("psu", psu)):
                if not key.strip():
                    key_missing[label] += 1
            if all(key.strip() for key in (state, stratum, psu)):
                full_psu = (state, stratum, psu)
                all_psus.add(full_psu)
                psu_areas[full_psu].add(area)
                psu_strata[(state, psu)].add(stratum)
                strata_states[stratum].add(state)
            else:
                full_psu = None

            if selected == "1":
                interview_status[interview] += 1
                selected_conditions[f"household={household_status},interview={interview}"] += 1
            if household_status != "01" or selected != "1" or interview != "1":
                continue

            counts["selected_completed"] += 1
            weight_raw = line[1404:1418].strip()
            preweight_raw = line[1376:1390].strip()
            target_raw = line[1427:1444].strip()
            group = line[1447:1452].decode("ascii").strip()
            try:
                weight = float(weight_raw)
                preweight = float(preweight_raw)
                target = float(target_raw)
            except ValueError:
                counts["missing_weight_or_target"] += 1
                continue
            if min(weight, preweight, target) <= 0 or not group or full_psu is None:
                counts["invalid_design_values"] += 1
                continue
            valid_psus.add(full_psu)
            counts["selected_valid_design"] += 1
            adult_weight += weight
            cell = poststrata[group]
            cell["preweight"] += preweight
            cell["weight"] += weight
            cell["targets"].add(target)
            cell["areas"].add((state, area))
            cell["n"] += 1
            health = line[551:552].decode("ascii")
            n001_codes[health] += 1
            if health in "12345":
                health_weight += weight
                if health in "12":
                    good_health_weight += weight
            if area == "1":
                e011 = line[151:152].decode("ascii")
                informant = line[522:523].decode("ascii")
                informant_by_e011[f"E011={e011},M003={informant}"] += 1

    all_strata = defaultdict(set)
    valid_strata = defaultdict(set)
    for state, stratum, psu in all_psus:
        all_strata[(state, stratum)].add(psu)
    for state, stratum, psu in valid_psus:
        valid_strata[(state, stratum)].add(psu)
    empty_psus = all_psus - valid_psus
    unique_targets = sum(len(cell["targets"]) != 1 for cell in poststrata.values())
    max_target_error = max(
        abs(cell["weight"] - next(iter(cell["targets"]))) for cell in poststrata.values()
    )
    report = {
        "input_sha256": digest,
        "counts": counts,
        "selected_adult_interview_status": interview_status,
        "selected_household_interview_conditions": selected_conditions,
        "missing_key_counts": key_missing,
        "n001_codes_completed_selected": n001_codes,
        "informant_by_e011_capitals": informant_by_e011,
        "total_calibrated_adult_weight": adult_weight,
        "health_valid_weight": health_weight,
        "health_good_or_very_good_share": good_health_weight / health_weight,
        "psus_any_record": len(all_psus),
        "strata_any_record": len(all_strata),
        "psus_with_completed_valid_adult": len(valid_psus),
        "strata_with_completed_valid_adult": len(valid_strata),
        "psus_without_completed_valid_adult": len(empty_psus),
        "psus_without_completed_valid_adult_by_area_set": dict(Counter(
            ",".join(sorted(psu_areas[psu])) for psu in empty_psus
        )),
        "psus_without_completed_valid_adult_by_state": dict(Counter(
            state for state, stratum, psu in empty_psus
        )),
        "strata_without_completed_valid_adult": len(set(all_strata) - set(valid_strata)),
        "psu_count_distribution_any_record": dict(sorted(Counter(map(len, all_strata.values())).items())),
        "psu_count_distribution_completed": dict(sorted(Counter(map(len, valid_strata.values())).items())),
        "state_psu_pairs_in_multiple_strata": sum(len(values) > 1 for values in psu_strata.values()),
        "stratum_codes_in_multiple_states": sum(len(values) > 1 for values in strata_states.values()),
        "poststrata_count": len(poststrata),
        "poststrata_with_multiple_target_values": unique_targets,
        "max_absolute_poststratum_sum_weight_target_difference": max_target_error,
        "poststrata_spanning_capital_and_noncapital": sum(
            len({area for state, area in cell["areas"]}) > 1 for cell in poststrata.values()
        ),
        "poststrata_spanning_states": sum(
            len({state for state, area in cell["areas"]}) > 1 for cell in poststrata.values()
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
