"""Recompute and audit the locally saved Cheon SiO2 summary tables.

The program uses only the Python standard library, reads inputs without changing
them, and writes one report beside this script. Run from any working directory.
"""

from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "sources" / "raw"
PREVIOUS = ROOT / "results" / "cheon_all_aggregate.csv"
REPORT = HERE / "report.txt"
INITIAL = {3: 10000, 4: 10000, 5: 1000, 6: 6000, 7: 2000, 8: 2000, 9: 2000}
CAP = {3: 2000, 4: 2000, 5: 2000, 6: 3000, 7: 3000, 8: 3000, 9: 3000}
CORE = {3: 8, 4: 8, 5: 32, 6: 32, 7: 32, 8: 32, 9: 32}


def read_rows(batch):
    path = RAW / f"SiO2_{batch:02d}_summary.txt"
    rows = []
    seen = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split(", ", 8)
        if len(parts) != 9:
            raise ValueError(f"{path}:{line_number}: expected nine fields")
        job, msg, energy, sg0, _sg1, volume, _vol1, formula_units, steps = parts
        prefix = f"SiO2_{batch:02d}_"
        if not job.startswith(prefix) or job in seen:
            raise ValueError(f"{path}:{line_number}: invalid or duplicate job ID {job}")
        seen.add(job)
        if "Electronic convergence reached: False" in msg:
            status = "electronic_false"
        elif ("Electronic convergence reached: True" in msg
              and "Ionic convergence reached: False" in msg):
            status = "ionic_false"
        elif msg == "error":
            status = "error"
        elif msg == "" and energy.endswith(" eV"):
            float(energy.removesuffix(" eV"))
            status = "converged"
        elif energy == "None":
            status = "unresolved"
        else:
            raise ValueError(f"{path}:{line_number}: unrecognized status {msg!r}, {energy!r}")
        rows.append({
            "job": job,
            "suffix": job.removeprefix(prefix),
            "message": msg,
            "status": status,
            "overflow": "Float overflow" in msg,
            "malformed": "malformed" in msg,
            "sg0": sg0,
            "volume": None if volume == "None" else float(volume),
            "volume_decimal": None if volume == "None" else Decimal(volume),
            "formula_units": None if formula_units == "None" else int(formula_units),
            "steps": None if steps == "None" else int(steps),
        })
    if len(rows) > INITIAL[batch]:
        raise ValueError(f"{path}: more rows than initial structures")
    return rows


def bounds(success, unknown, total, no_covariates=0):
    """Worst-case observed success bounds, allowing unknowns into the stratum."""
    denominator = total + no_covariates
    if denominator == 0:
        return "n/a"
    lower = success / denominator
    upper = (success + unknown + no_covariates) / denominator
    return f"[{100 * lower:.2f}%, {100 * upper:.2f}%]"


def selected(rows, formula_units=None, volume_window=None):
    result = []
    for row in rows:
        nfu = row["formula_units"]
        volume = row["volume"]
        if nfu is None or volume is None or nfu <= 0 or volume <= 0:
            continue
        if formula_units is not None and nfu not in formula_units:
            continue
        if volume_window is not None:
            per_formula = volume / nfu
            if not volume_window[0] <= per_formula < volume_window[1]:
                continue
        result.append(row)
    return result


def compare_baseline(batches, lines):
    with PREVIOUS.open(newline="", encoding="utf-8") as source:
        previous = {row["composition"]: row for row in csv.DictReader(source)
                    if row["composition"].startswith("SiO2_")}
    lines.append("BASELINE REPRODUCTION AND PLANNED-TRIAL CONVERGENCE BOUNDS")
    lines.append("batch Nplanned Nrows missing conv ionic_false electronic_false unresolved error "
                 "overflow(including overlaps) bounds_for_converged")
    for batch, rows in batches.items():
        counts = Counter(row["status"] for row in rows)
        missing = INITIAL[batch] - len(rows)
        unknown = counts["unresolved"] + counts["error"] + missing
        expected = previous[f"SiO2_{batch:02d}"]
        compared = {
            "total_rows": len(rows),
            "converged": counts["converged"],
            "ionic_right_censored": counts["ionic_false"],
            "electronic_false": counts["electronic_false"],
            "malformed_or_partial": counts["unresolved"],
            "job_error": counts["error"],
            "unparsed_line": 0,
        }
        discrepancies = {key: (value, expected[key]) for key, value in compared.items()
                         if value != int(expected[key])}
        if discrepancies:
            raise AssertionError(f"Batch {batch:02d} baseline disagrees: {discrepancies}")
        lines.append(
            f"{batch:02d} {INITIAL[batch]} {len(rows)} {missing} "
            f"{counts['converged']} {counts['ionic_false']} {counts['electronic_false']} "
            f"{counts['unresolved']} {counts['error']} {sum(r['overflow'] for r in rows)} "
            f"{bounds(counts['converged'], unknown, INITIAL[batch])}"
        )
    lines.append("All seven status rows exactly reproduce the previous aggregate CSV. "
                 "Unresolved, error, and absent rows are success-unknown in the bounds.")


def initial_metadata(batches, lines):
    lines.append("\nINITIAL METADATA, AS RECORDED IN SUMMARY ROWS")
    for batch, rows in batches.items():
        nfu = Counter(row["formula_units"] for row in rows)
        known = selected(rows)
        ratios = [row["volume"] / row["formula_units"] for row in known]
        counts = ", ".join(f"{key}:{nfu[key]}" for key in sorted(n for n in nfu if n is not None))
        lines.append(f"{batch:02d} formula_units {{{counts}}}, missing={nfu[None]}, "
                     f"initial_volume_per_formula range={min(ratios):.3f}..{max(ratios):.3f} Å³; "
                     f"cap={CAP[batch]}, cores={CORE[batch]}")
    lines.append("The paper's Table 1 lists batch 05 as 2 formula units. "
                 "Its summary contains valid nfu values 2 through 12.")


def pair_identity(batches, lines):
    lines.append("\nPAIR IDENTITY CHECK")
    lines.append("left-right shared_suffix both_have_initial_nfu_and_volume "
                 "same_suffix_nfu_and_exact_volume any_suffix_nfu_and_exact_volume "
                 "any_suffix_nfu_near_volume_and_same_sg")
    for left, right in combinations(batches, 2):
        a = {row["suffix"]: row for row in batches[left]}
        b = {row["suffix"]: row for row in batches[right]}
        shared = set(a) & set(b)
        eligible = [key for key in shared if all((a[key]["formula_units"] is not None,
                     b[key]["formula_units"] is not None, a[key]["volume"] is not None,
                     b[key]["volume"] is not None))]
        identical = [key for key in eligible if a[key]["formula_units"] == b[key]["formula_units"]
                     and a[key]["volume_decimal"] == b[key]["volume_decimal"]]
        signatures = []
        for batch in (left, right):
            signatures.append({(r["formula_units"], r["volume_decimal"])
                               for r in selected(batches[batch])})
        same_anywhere = signatures[0] & signatures[1]
        near_matches = 0
        for nfu in set(row["formula_units"] for row in selected(batches[left])):
            candidates = sorted((row["volume"], row["sg0"], row["suffix"])
                                for row in selected(batches[right], {nfu}))
            candidate_volumes = [row[0] for row in candidates]
            for row in selected(batches[left], {nfu}):
                tolerance = row["volume"] * 1e-9
                lower = bisect_left(candidate_volumes, row["volume"] - tolerance)
                upper = bisect_right(candidate_volumes, row["volume"] + tolerance)
                near_matches += sum(candidate[1] == row["sg0"]
                                    for candidate in candidates[lower:upper])
        lines.append(f"{left:02d}-{right:02d} {len(shared)} {len(eligible)} "
                     f"{len(identical)} {len(same_anywhere)} {near_matches}")
    lines.append("Near-volume comparison uses relative tolerance 1e-9 and matching "
                 "initial space-group text. A match is only a candidate starting structure.")


def stage_visibility(batches, lines):
    lines.append("\nEARLIEST VISIBLE SUMMARY EVIDENCE")
    lines.append("batch category rows numeric_steps min median <=1 <=5 <=10 <=100; "
                 "categories overlap and step count is parsed output, not an SCF failure index")
    for batch, rows in batches.items():
        groups = {
            "explicit_electronic_false": [r for r in rows if r["status"] == "electronic_false"],
            "unresolved_malformed": [r for r in rows if r["status"] == "unresolved" and r["malformed"]],
            "float_overflow_message": [r for r in rows if r["overflow"]],
            "ionic_false": [r for r in rows if r["status"] == "ionic_false"],
        }
        for name, group in groups.items():
            if not group:
                continue
            steps = [row["steps"] for row in group if row["steps"] is not None]
            limits = [sum(value <= bound for value in steps) for bound in (1, 5, 10, 100)]
            lines.append(f"{batch:02d} {name} {len(group)} {len(steps)} "
                         f"{min(steps) if steps else 'NA'} "
                         f"{median(steps) if steps else 'NA'} " + " ".join(map(str, limits)))


def stratum_line(batch, rows, formula_units, volume_window):
    group = selected(rows, formula_units, volume_window)
    counts = Counter(row["status"] for row in group)
    no_covariates = INITIAL[batch] - len(selected(rows))
    unknown = counts["unresolved"] + counts["error"]
    by_2000 = sum(row["status"] == "converged" and row["steps"] is not None
                  and row["steps"] <= 2000 for row in group)
    later = sum(row["status"] == "converged" and row["steps"] is not None
                and row["steps"] > 2000 for row in group)
    return (f"{batch:02d} {len(group)} {counts['converged']} {counts['ionic_false']} "
            f"{counts['electronic_false']} {counts['unresolved']} {counts['error']} "
            f"{by_2000} {later} {no_covariates} "
            f"{bounds(counts['converged'], unknown, len(group), no_covariates)}")


def comparable_windows(batches, lines):
    lines.append("\nCOMMON INITIAL-SIZE AND VOLUME WINDOW (POST-HOC DESCRIPTIVE SELECTION)")
    lines.append("nfu in {2,3,4}; 61 <= initial volume / nfu < 66 Å³")
    lines.append("batch observed converged ionic_false electronic_false unresolved error "
                 "conv_by_2000 conv_after_2000 unknown_initial_metadata "
                 "conservative_final_success_bounds")
    for batch in (3, 4, 5, 6):
        lines.append(stratum_line(batch, batches[batch], {2, 3, 4}, (61, 66)))
    lines.append("Unknown initial metadata is the number of planned trials lacking a usable "
                 "summary size or volume. Bounds pessimistically allow all those trials "
                 "to belong to this stratum. Final success has the batch's own step cap.")

    lines.append("\nBATCHES 06-09 BY NORMALIZED INITIAL VOLUME, INCLUDING ALL RECORDED SIZES")
    lines.append("The 3000-step and 32-core settings match the paper's table. "
                 "Ranges are lower-inclusive and upper-exclusive in Å³ per formula unit.")
    for window in ((45, 55), (55, 65), (65, 75), (75, 85), (85, 95)):
        lines.append(f"V/nfu in [{window[0]}, {window[1]}):")
        for batch in (6, 7, 8, 9):
            lines.append(stratum_line(batch, batches[batch], None, window))


def main():
    batches = {batch: read_rows(batch) for batch in INITIAL}
    lines = ["Cheon SiO2 summary audit", "", "LOCAL SOURCE SHA-256"]
    for batch in batches:
        path = RAW / f"SiO2_{batch:02d}_summary.txt"
        lines.append(f"{path.name} {sha256(path.read_bytes()).hexdigest()}")
    for path in (PREVIOUS, ROOT / "sources" / "raw" / "2012.02920.pdf"):
        lines.append(f"{path.name} {sha256(path.read_bytes()).hexdigest()}")
    lines.append("")
    compare_baseline(batches, lines)
    initial_metadata(batches, lines)
    pair_identity(batches, lines)
    stage_visibility(batches, lines)
    comparable_windows(batches, lines)
    report = "\n".join(lines) + "\n"
    REPORT.write_text(report, encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    main()
