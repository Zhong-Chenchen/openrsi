"""Audit equal-budget volume comparisons in Cheon Li1Si1 summaries."""

from collections import Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "sources" / "raw"
CAP = 2000
SLOTS = range(1, CAP + 1)
BATCHES = {
    "02": {"planned": 5000, "target": 320, "cores": 8},
    "03": {"planned": 3000, "target": 400, "cores": 8},
    "04": {"planned": 2000, "target": 560, "cores": 8},
}


def classify(message, energy):
    if "Electronic convergence reached: False" in message:
        return "electronic_false"
    if ("Electronic convergence reached: True" in message
            and "Ionic convergence reached: False" in message):
        return "ionic_right_censored"
    if message == "" and energy.endswith(" eV"):
        return "clean"
    if message == "error":
        return "error"
    return "partial_or_unresolved"


def read_batch(code):
    path = RAW / f"Li1Si1_{code}_summary.txt"
    rows = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        fields = line.split(", ", 8)
        if len(fields) != 9:
            raise ValueError(f"{path}:{line_number}: expected 9 fields")
        job, message, energy, sg0, _sg1, volume, _vol1, nfu, steps = fields
        prefix = f"Li1Si1_{code}_"
        if not job.startswith(prefix):
            raise ValueError(f"{path}:{line_number}: unexpected ID {job}")
        suffix = int(job.removeprefix(prefix))
        if suffix in rows:
            raise ValueError(f"{path}:{line_number}: duplicate suffix {suffix}")
        rows[suffix] = {
            "status": classify(message, energy),
            "steps": None if steps == "None" else int(steps),
            "volume": None if volume == "None" else Decimal(volume),
            "formula_units": None if nfu == "None" else int(nfu),
            "sg0": sg0,
        }
    return path, rows


def count_status(rows):
    return Counter(row["status"] for row in rows.values())


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def segments(values):
    result = []
    for value in values:
        if not result or value != result[-1][1] + 1:
            result.append([value, value])
        else:
            result[-1][1] = value
    return result


def common_slots(data, code):
    missing = {"status": "missing", "steps": None}
    return {i: data[code].get(i, missing) for i in SLOTS}


def cap_bounds(rows, cap, liberal=False):
    lower = sum(row["status"] == "clean" and row["steps"] is not None
                and row["steps"] <= cap for row in rows.values())
    free = sum(row["status"] in ("partial_or_unresolved", "missing")
               or (liberal and row["status"] in ("error", "electronic_false"))
               for row in rows.values())
    return lower, lower + free


def full_summary(data):
    lines = ["FULL PLANNED-BATCH STATUS SUMMARY",
             "batch planned rows missing clean ionic_right_censored electronic_false error partial",
             "target_volume_A3 cores known_nfu_and_volume nfu_values volume_A3_per_formula_unit_range"]
    for code, meta in BATCHES.items():
        rows = data[code]
        c = count_status(rows)
        missing = meta["planned"] - len(rows)
        known = [r for r in rows.values()
                 if r["volume"] is not None and r["formula_units"] is not None]
        ratios = [r["volume"] / r["formula_units"] for r in known]
        nfu_values = sorted({r["formula_units"] for r in known})
        lines.append(f"{code} {meta['planned']} {len(rows)} {missing} {c['clean']} "
                     f"{c['ionic_right_censored']} {c['electronic_false']} "
                     f"{c['error']} {c['partial_or_unresolved']}")
        lines.append(f"{code}_meta target={meta['target']} cores={meta['cores']} "
                     f"known={len(known)} nfu={nfu_values} ratio={min(ratios):.6f}..{max(ratios):.6f} "
                     f"volume={min(r['volume'] for r in known):.6f}..{max(r['volume'] for r in known):.6f}")
    lines.extend(["", "FULL-CAP SUCCESS BOUNDS",
                   "Partial/missing rows may succeed. Error/electronic/ionic rows are known non-successes.",
                   "batch lower upper lower_rate upper_rate unknown_credits liberal_upper liberal_rate"])
    for code, meta in BATCHES.items():
        rows = data[code]
        c = count_status(rows)
        missing = meta["planned"] - len(rows)
        lower = c["clean"]
        unknown = c["partial_or_unresolved"] + missing
        liberal = unknown + c["error"] + c["electronic_false"]
        lines.append(f"{code} {lower} {lower + unknown} {lower/meta['planned']:.6f} "
                     f"{(lower + unknown)/meta['planned']:.6f} {unknown} "
                     f"{lower + liberal} {(lower + liberal)/meta['planned']:.6f}")
    return lines


def equal_slot(data, output):
    rows = {code: common_slots(data, code) for code in BATCHES}
    curves = {code: [] for code in BATCHES}
    lines = ["STRICT EQUAL-BUDGET COMPARISON",
             "Use planned suffix slots 1..2000 in each batch. At cap t, each condition has B=2000*t.",
             "lower counts clean exits by t. Strict upper adds partial/missing slots only.",
             "Liberal upper additionally credits explicit error/electronic rows.",
             "cap budget lower02 upper02 lower03 upper03 lower04 upper04"]
    with output.open("w", encoding="utf-8") as out:
        out.write("cap,budget,lower02,upper02,liberal_upper02,lower03,upper03,liberal_upper03,lower04,upper04,liberal_upper04\n")
        for cap in range(1, CAP + 1):
            vals = {}
            for code in BATCHES:
                low, upper = cap_bounds(rows[code], cap)
                _, liberal = cap_bounds(rows[code], cap, liberal=True)
                vals[code] = (low, upper, liberal)
                curves[code].append(vals[code])
            out.write(f"{cap},{CAP*cap},{vals['02'][0]},{vals['02'][1]},{vals['02'][2]},"
                      f"{vals['03'][0]},{vals['03'][1]},{vals['03'][2]},"
                      f"{vals['04'][0]},{vals['04'][1]},{vals['04'][2]}\n")
    for cap in (250, 500, 1000, 1500, 2000):
        values = [cap, CAP * cap]
        for code in BATCHES:
            values.extend(curves[code][cap - 1][:2])
        lines.append(" ".join(map(str, values)))
    for code in ("03", "04"):
        strict = [cap for cap in range(1, CAP + 1)
                  if curves["02"][cap - 1][0] > curves[code][cap - 1][1]]
        liberal = [cap for cap in range(1, CAP + 1)
                   if curves["02"][cap - 1][0] > curves[code][cap - 1][2]]
        lines.append(f"02_lower_gt_{code}_strict_upper {segments(strict)}")
        lines.append(f"02_lower_gt_{code}_liberal_upper {segments(liberal)}")
    return rows, lines


def window_sensitivity(rows, output):
    lines = ["200-SLOT WINDOW SENSITIVITY AT CAP 2000",
             "The common suffix range 1..2000 is partitioned before counting outcomes.",
             "strict_gt tests lower02 > strict upper of the comparator."]
    with output.open("w", encoding="utf-8") as out:
        out.write("lo,hi,clean02,unknown02,liberal02,clean03,unknown03,liberal03,clean04,unknown04,liberal04,strict02_gt03,strict02_gt04\n")
        for lo in range(1, 2001, 200):
            hi = lo + 199
            values = {}
            for code in BATCHES:
                c = count_status({i: rows[code][i] for i in range(lo, hi + 1)})
                clean = c["clean"]
                unknown = c["partial_or_unresolved"] + c["missing"]
                liberal = clean + unknown + c["error"] + c["electronic_false"]
                values[code] = (clean, unknown, liberal)
            gt03 = values["02"][0] > values["03"][0] + values["03"][1]
            gt04 = values["02"][0] > values["04"][0] + values["04"][1]
            out.write(f"{lo},{hi},{values['02'][0]},{values['02'][1]},{values['02'][2]},"
                      f"{values['03'][0]},{values['03'][1]},{values['03'][2]},"
                      f"{values['04'][0]},{values['04'][1]},{values['04'][2]},"
                      f"{int(gt03)},{int(gt04)}\n")
            lines.append(f"{lo}-{hi} 02={values['02']} 03={values['03']} 04={values['04']} "
                         f"strict_gt=(03:{gt03},04:{gt04})")
    return lines


def archived_oracle(data, output):
    """Optimistic equal-total-step path-selection sensitivity."""
    records = {}
    for code, meta in BATCHES.items():
        rows = data[code]
        costs = sorted(r["steps"] for r in rows.values()
                       if r["status"] == "clean" and r["steps"] is not None)
        prefix = [0]
        for cost in costs:
            prefix.append(prefix[-1] + cost)
        c = count_status(rows)
        missing = meta["planned"] - len(rows)
        strict_free = c["partial_or_unresolved"] + missing
        liberal_free = strict_free + c["error"] + c["electronic_false"]
        records[code] = (costs, prefix, strict_free, liberal_free)
    lines = ["ARCHIVED-PATH EQUAL-TOTAL-STEP SENSITIVITY",
             "For each batch, the oracle chooses cheapest known clean paths and credits unresolved",
             "rows for free. This supplies a cost bound with advance outcome knowledge, not an operational schedule.",
             "budget lower02 strict_upper02 liberal_upper02 lower03 strict_upper03 liberal_upper03 lower04 strict_upper04 liberal_upper04"]
    budgets = [0, 500000, 1000000, 1500000, 2000000, 2500000, 3000000, 3500000, 4000000]
    with output.open("w", encoding="utf-8") as out:
        out.write("budget,lower02,strict_upper02,liberal_upper02,lower03,strict_upper03,liberal_upper03,lower04,strict_upper04,liberal_upper04\n")
        for budget in budgets:
            values = []
            for code in BATCHES:
                costs, prefix, strict_free, liberal_free = records[code]
                k = max(i for i, total in enumerate(prefix) if total <= budget)
                values.append((k, strict_free + k, liberal_free + k))
            out.write(f"{budget},{values[0][0]},{values[0][1]},{values[0][2]},"
                      f"{values[1][0]},{values[1][1]},{values[1][2]},"
                      f"{values[2][0]},{values[2][1]},{values[2][2]}\n")
            lines.append(f"{budget} 02={values[0]} 03={values[1]} 04={values[2]} "
                         f"strict_rates=(02:{values[0][0]/BATCHES['02']['planned']:.6f},"
                         f"03:{values[1][0]/BATCHES['03']['planned']:.6f},"
                         f"04:{values[2][0]/BATCHES['04']['planned']:.6f})")
    return records, lines


def price_sensitivity(records):
    costs02, prefix02, _, _ = records["02"]
    costs04, _prefix04, free04, liberal04 = records["04"]
    upper04_strict = len(costs04) + free04
    upper04_liberal = len(costs04) + liberal04
    lines = ["PRICE SENSITIVITY AT B=4,000,000",
             "q multiplies every Li1Si1_02 clean-path ionic-step cost relative to Li1Si1_04.",
             "The threshold is exact for the archived-path oracle and the stated upper policy."]
    for label, upper04 in (("strict", upper04_strict), ("liberal", upper04_liberal)):
        need = 0
        while Fraction(need, BATCHES["02"]["planned"]) <= Fraction(upper04, BATCHES["04"]["planned"]):
            need += 1
        threshold = Fraction(4000000, prefix02[need])
        lines.append(f"{label} upper04={upper04}/2000 need02={need}/5000 "
                     f"q<{threshold}={float(threshold):.9f}")
    return lines


def metadata_identity(data):
    lines = ["START METADATA IDENTITY CHECK",
             "Equal suffixes are labels only and are not treated as paired structures."]
    for left, right in (("02", "03"), ("02", "04"), ("03", "04")):
        shared = set(data[left]) & set(data[right])
        exact = 0
        for suffix in shared:
            a, b = data[left][suffix], data[right][suffix]
            if (a["formula_units"] is not None and b["formula_units"] is not None
                    and a["volume"] is not None and b["volume"] is not None
                    and a["formula_units"] == b["formula_units"]
                    and a["volume"] == b["volume"]):
                exact += 1
        lines.append(f"{left}-{right} shared_rows={len(shared)} exact_nfu_and_volume={exact}")
    return lines


def main():
    data = {}
    paths = {}
    for code in BATCHES:
        paths[code], data[code] = read_batch(code)
    folder = HERE
    lines = ["Cheon Li1Si1 initial-volume equal-budget audit",
             "Source: public Cheon et al. v3 summaries cached under PC-1909/sources/raw.",
             "All counts are deterministic text parses.", ""]
    lines.extend(full_summary(data))
    lines.append("")
    slot_rows, slot_lines = equal_slot(data, folder / "equal_slot_curves.csv")
    lines.extend(slot_lines)
    lines.append("")
    lines.extend(window_sensitivity(slot_rows, folder / "window_sensitivity.csv"))
    lines.append("")
    records, oracle_lines = archived_oracle(data, folder / "archived_budget.csv")
    lines.extend(oracle_lines)
    lines.append("")
    lines.extend(price_sensitivity(records))
    lines.append("")
    lines.extend(metadata_identity(data))
    lines.append("")
    lines.append("SOURCE SHA256")
    for code in BATCHES:
        lines.append(f"{paths[code].name} {sha(paths[code])}")
    lines.append(f"2012.02920.pdf {sha(RAW / '2012.02920.pdf')}")
    (folder / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print((folder / "report.txt").read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
