#!/usr/bin/env python3
"""Independently audit volume curves and replay sequential fixed-budget policies."""

import bisect
import csv
import hashlib
import math
import statistics
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "sources" / "raw"
CURVES = ROOT / "verification" / "volume_equal_budget" / "equal_slot_curves.csv"
VOLUME_BATCHES = {"02": (5000, 320), "03": (3000, 400), "04": (2000, 560)}
SLOTS = 2000
CAP = 2000
BUDGETS = (250000, 500000, 750000, 1000000, 1250000)
REPLICATES = 1000
EXPECTED_HASHES = {
    "Li1Si1_02_summary.txt": "07e40745a5c0ad45350def2c1ea7b7470b2df4ea77539a9486660c9202829b1a",
    "Li1Si1_03_summary.txt": "d1d8a079cffef483bcaa87acd7f39c57f8758f13b0b09616260b3482177d5f0a",
    "Li1Si1_04_summary.txt": "9621b8ec0646e716faad1c19e3b7dbf9bb9cd581c9faac33c3e1119c761d7a48",
    "Li2Si1_02_summary.txt": "8ff007d3e67c50143dc0b4f17631881965a1c27d06835a5bd3737ca61bc42dd5",
    "Li2O1_01_summary.txt": "23855102c0eb188cdaa84669a0717ddb9fa85beab792d55dc746515c323c725e",
    "SiO2_03_summary.txt": "6c4cc26cc42e3d81c334a26f8272adbddc19361716c70d375f7f78a7cde09b1d",
    "SiO2_04_summary.txt": "6856d4207befb7af00d9747eeb66b2c2cff6c8608e44fbdcf39a3d7b0c0ad986",
}


def status(message, energy):
    if "Electronic convergence reached: False" in message:
        return "electronic"
    if ("Electronic convergence reached: True" in message
            and "Ionic convergence reached: False" in message):
        return "ionic"
    if not message and energy.endswith(" eV"):
        if not math.isfinite(float(energy[:-3])):
            raise ValueError("Non-finite energy")
        return "clean"
    if message == "error":
        return "error"
    return "partial"


def read_summary(name):
    records = {}
    with (RAW / (name + "_summary.txt")).open(newline="", encoding="utf-8") as source:
        for line_number, fields in enumerate(csv.reader(source), 1):
            if len(fields) != 9:
                raise ValueError((name, line_number, len(fields)))
            ident, message, energy, group, _, volume, _, size, steps = (
                field.strip() for field in fields
            )
            if not ident.startswith(name + "_") or ident in records:
                raise ValueError((name, line_number, ident))
            kind = status(message, energy)
            step_count = None if steps == "None" else int(steps)
            if kind == "clean" and not (step_count is not None and 1 <= step_count <= CAP):
                raise ValueError((ident, kind, step_count))
            if kind == "ionic" and step_count != CAP:
                raise ValueError((ident, kind, step_count))
            records[ident] = {
                "status": kind,
                "steps": step_count,
                "group": None if group == "None" else group,
                "volume": None if volume == "None" else float(volume),
                "size": None if size == "None" else int(size),
            }
    return records


def quantile(values, percentile):
    ordered = sorted(values)
    return ordered[math.ceil(percentile * len(ordered)) - 1]


def summary(values):
    return (f"mean={statistics.mean(values):.3f} median={statistics.median(values):.1f} "
            f"q025={quantile(values, .025)} q975={quantile(values, .975)} "
            f"min={min(values)} max={max(values)}")


def load_volume_batches():
    result = {}
    for code, (planned, target) in VOLUME_BATCHES.items():
        name = "Li1Si1_" + code
        records = read_summary(name)
        by_slot = {}
        for ident, row in records.items():
            slot = int(ident.rsplit("_", 1)[1])
            if not 1 <= slot <= planned or slot in by_slot:
                raise ValueError((name, slot))
            by_slot[slot] = row
        missing = {"status": "missing", "steps": None, "group": None,
                   "volume": None, "size": None}
        pool = [by_slot.get(slot, missing) for slot in range(1, SLOTS + 1)]
        known_volume = [r["volume"] for r in records.values() if r["volume"] is not None]
        sizes = {r["size"] for r in records.values() if r["size"] is not None}
        if sizes != {8}:
            raise ValueError((name, sizes))
        result[code] = pool
        counts = Counter(r["status"] for r in pool)
        print(f"{name}: planned={planned} recorded={len(records)} target={target} "
              f"recorded_volume={min(known_volume):.6f}..{max(known_volume):.6f} "
              f"slots_1_2000={dict(sorted(counts.items()))}")
    return result


def verify_prior_curves(pools):
    with CURVES.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    if len(rows) != CAP:
        raise ValueError("Prior cap table has an unexpected number of rows")
    for code in VOLUME_BATCHES:
        costs = sorted(r["steps"] for r in pools[code] if r["status"] == "clean")
        counts = Counter(r["status"] for r in pools[code])
        strict = counts["partial"] + counts["missing"]
        liberal = strict + counts["error"] + counts["electronic"]
        for cap, record in enumerate(rows, 1):
            clean = bisect.bisect_right(costs, cap)
            expected = (clean, clean + strict, clean + liberal)
            observed = tuple(int(record[key + code]) for key in
                             ("lower", "upper", "liberal_upper"))
            if expected != observed or int(record["budget"]) != SLOTS * cap:
                raise AssertionError((code, cap, expected, observed))
    print(f"Independent CSV parser and cumulative count match all {len(rows) * 3 * 3:,} "
          "prior clean/strict/liberal curve entries across 2,000 caps.")


def order_independent_bound(pools):
    print("\nORDER-INDEPENDENT FINITE-POOL BOUND")
    results = {}
    for code, rows in pools.items():
        clean = [row for row in rows if row["status"] == "clean"]
        counts = Counter(row["status"] for row in rows)
        clean_cost = sum(row["steps"] for row in clean)
        reserved = CAP * (len(rows) - len(clean))
        # Grant every non-ionic record a success, even explicit VASP errors.
        upper = len(rows) - counts["ionic"]
        results[code] = (len(clean), clean_cost, reserved, upper)
        print(f"{code} clean={len(clean)} clean_steps={clean_cost} "
              f"reserved_nonclean_steps={reserved} total_upper_cost={clean_cost + reserved} "
              f"liberal_max_successes={upper}")
    lower, clean_cost, reserved, _ = results["02"]
    budget = clean_cost + reserved
    if (lower, clean_cost, reserved, budget) != (1955, 1058294, 90000, 1148294):
        raise AssertionError("Unexpected fixed-budget bound")
    for code in ("03", "04"):
        assert lower > results[code][3]
        print(f"At B={budget}, 02 guarantees {lower} observed clean completions; "
              f"{code} has at most {results[code][3]} liberal successes at any budget.")
    print("The guarantee is independent of start order and charges every unresolved start 2000 steps.")


def prefix_costs(order, optimistic):
    costs = [0]
    credits = [0]
    for row in order:
        kind = row["status"]
        if kind == "clean":
            cost, credit = row["steps"], 1
        elif optimistic and kind != "ionic":
            cost, credit = 0, 1
        else:
            cost, credit = CAP, 0
        costs.append(costs[-1] + cost)
        credits.append(credits[-1] + credit)
    return costs, credits


def replay(pools):
    outcomes = {budget: {code: {"lower": [], "upper": []} for code in pools}
                for budget in BUDGETS}
    first_example = {}
    for seed in range(REPLICATES):
        for code, pool in pools.items():
            # A portable pseudorandom, outcome-blind ordering. Suffixes are not pairs.
            keys = [hashlib.sha256(f"PC1909|{seed}|{code}|{slot}".encode()).digest()
                    for slot in range(1, SLOTS + 1)]
            permutation = sorted(range(SLOTS), key=keys.__getitem__)
            order = [pool[i] for i in permutation]
            for optimistic, label in ((False, "lower"), (True, "upper")):
                costs, credits = prefix_costs(order, optimistic)
                for budget in BUDGETS:
                    included = bisect.bisect_right(costs, budget) - 1
                    outcome = credits[included]
                    outcomes[budget][code][label].append(outcome)
                    if seed == 0 and budget == 500000:
                        first_example[(code, label)] = (included, outcome, costs[included])
    print("\nSEQUENTIAL FIXED-BUDGET REPLAY")
    print(f"Seeds 0..{REPLICATES - 1}; independent SHA-256 orders per batch; "
          f"{SLOTS} planned slots per batch; cap={CAP} steps per start.")
    print("Lower: clean rows cost their step count; every other slot costs 2000 and earns zero.")
    print("Upper: clean rows cost their step count; ionic rows cost 2000 and earn zero;")
    print("       missing/partial/error/electronic rows cost zero and earn one.")
    print("A prefix completes within B; a partially funded next start earns no credit.")
    print("Quantiles describe permutation variation in this finite archive, not population confidence intervals.")
    for budget in BUDGETS:
        print(f"B={budget}")
        for code in VOLUME_BATCHES:
            values = outcomes[budget][code]
            print(f"  {code} lower {summary(values['lower'])}")
            print(f"  {code} upper {summary(values['upper'])}")
        for comparison in ("03", "04"):
            differences = [a - b for a, b in zip(outcomes[budget]["02"]["lower"],
                                                  outcomes[budget][comparison]["upper"])]
            wins = sum(difference > 0 for difference in differences)
            print(f"  02_lower-minus-{comparison}_upper {summary(differences)} "
                  f"strictly_positive={wins}/{REPLICATES}")
    print("seed=0 B=500000, (complete_prefix, success_credit, charged_steps):")
    for code in VOLUME_BATCHES:
        print(f"  {code} lower={first_example[(code, 'lower')]} "
              f"upper={first_example[(code, 'upper')]}")


def geometry_summary(pools):
    print("\nINITIAL SPACE GROUP STRATIFICATION, 2,000-SLOT POOLS")
    print("Non-clean records are charged 2,000 steps and receive no success credit.")
    for code, rows in pools.items():
        for label in ("P1", "other_known", "unknown"):
            selected = [row for row in rows if (
                "unknown" if row["group"] is None else
                "P1" if row["group"] == "P1" else "other_known") == label]
            clean = [r for r in selected if r["status"] == "clean"]
            if not selected:
                continue
            cost = sum(r["steps"] for r in clean) + CAP * (len(selected) - len(clean))
            print(f"{code} {label} n={len(selected)} clean={len(clean)} "
                  f"clean_mean_steps={statistics.mean(r['steps'] for r in clean) if clean else 0:.3f} "
                  f"charged_steps_per_start={cost / len(selected):.3f} "
                  f"clean_per_1000_charged_steps={1000 * len(clean) / cost:.6f}")


def composition_bounds():
    print("\nCOMPOSITION AND CELL-SIZE AUDIT")
    print("Groups select known 15-18 atom starts. Unknown size means absent size or missing job.")
    print("Lower assigns all unknown size to the group as failures; upper assigns them as successes.")
    print("Upper additionally credits every known non-ionic status as a success.")
    configs = (
        ("Li1Si1_02", 5000, 2, {8}),
        ("Li2Si1_02", 5000, 3, {5, 6}),
        ("Li2O1_01", 5000, 3, {5, 6}),
        ("SiO2_03", 10000, 3, {5, 6}),
        ("SiO2_04", 10000, 3, {5, 6}),
    )
    bounds = {}
    for name, planned, atoms_per_formula, sizes in configs:
        records = read_summary(name)
        rows = list(records.values())
        selected = [row for row in rows if row["size"] in sizes]
        unknown = planned - len(rows) + sum(row["size"] is None for row in rows)
        counts = Counter(row["status"] for row in selected)
        lower_n = counts["clean"]
        upper_n = len(selected) - counts["ionic"] + unknown
        denominator = len(selected) + unknown
        bounds[name] = (lower_n, upper_n, denominator)
        print(f"{name} atoms={sorted(atoms_per_formula * size for size in sizes)} "
              f"selected={len(selected)} counts={dict(sorted(counts.items()))} "
              f"unknown_size={unknown} lower={lower_n}/{denominator}={lower_n / denominator:.8f} "
              f"upper={upper_n}/{denominator}={upper_n / denominator:.8f}")
    li_lower, _, li_den = bounds["Li2Si1_02"]
    _, si_upper, si_den = bounds["SiO2_04"]
    assert li_lower * si_den > si_upper * li_den
    print("Li2Si_02 lower > SiO2_04 liberal upper by "
          f"{100 * (li_lower / li_den - si_upper / si_den):.6f} percentage points.")


def reported_core_hours():
    print("\nREPORTED WHOLE-BATCH CORE-HOURS, TABLE 1")
    print("The inputs are the rounded aggregate numbers printed by Cheon et al.;")
    print("these are ratios for different whole batches, not an equal-budget replay.")
    for code, clean, core_hours in (("02", 4853, 414000), ("03", 2875, 511000),
                                    ("04", 1912, 231000)):
        print(f"{code} clean={clean} reported_core_hours={core_hours} "
              f"clean_per_100000_core_hours={100000 * clean / core_hours:.6f}")


def provenance():
    print("INPUT SHA256")
    for name, expected in EXPECTED_HASHES.items():
        path = RAW / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Unexpected SHA256 for {path.name}: {actual}")
        print(actual, path.name, "MATCH")


def main():
    print("PC-1909 independent volume and sequential-budget verification")
    provenance()
    print("\nSAME-COMPOSITION INPUT AUDIT")
    pools = load_volume_batches()
    verify_prior_curves(pools)
    order_independent_bound(pools)
    replay(pools)
    geometry_summary(pools)
    composition_bounds()
    reported_core_hours()
    print("\nVERIFICATION PASS")


if __name__ == "__main__":
    main()
