"""Exact finite-archive core-hour bounds for the Cheon LiSi batches."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "sources" / "raw"
BUDGET = 414_500
N02 = 5_000
CLEAN02 = 4_853
NONCLEAN02 = N02 - CLEAN02
N03 = 3_000
IONIC03 = 77
M03 = N03 - IONIC03
T03_MIN = 510_500


def read_summary(code):
    path = RAW / f"Li1Si1_{code}_summary.txt"
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        fields = line.split(", ", 8)
        if len(fields) != 9:
            raise ValueError(f"{path}:{line_number}: expected nine fields")
        job, message, energy, sg0, sg1, vol0, vol1, nfu, steps = fields
        if not job.startswith(f"Li1Si1_{code}_"):
            raise ValueError(f"{path}:{line_number}: unexpected job {job}")
        if "Ionic convergence reached: False" in message:
            status = "ionic"
        elif "Electronic convergence reached: False" in message:
            status = "electronic"
        elif message == "" and energy.endswith(" eV") and steps.isdigit():
            status = "clean"
        elif message == "error":
            status = "error"
        else:
            status = "partial"
        rows.append((job, status))
    return path, rows


def count_status(rows, planned):
    counts = Counter(status for _, status in rows)
    counts["missing"] = planned - len(rows)
    return counts


def tail_bound(M, B, T, x):
    if x < 1 or x > M or T <= B:
        raise ValueError((M, B, T, x))
    value = Fraction(M + 1 - x, M + 1) * Fraction(T, T - B)
    return min(Fraction(1), value)


def expected_upper(M, B, T):
    return sum((tail_bound(M, B, T, x) for x in range(1, M + 1)), Fraction(0))


def print_fraction(label, value):
    print(f"{label} exact={value.numerator}/{value.denominator} decimal={float(value):.12f}")


def independent_win_lower():
    denominator = comb(N02, 3_000)
    total = Fraction(0)
    for q in range(NONCLEAN02 + 1):
        probability_q = Fraction(comb(NONCLEAN02, q) * comb(CLEAN02, 3_000 - q), denominator)
        x = 3_000 - q
        p03 = Fraction(0) if x > M03 else tail_bound(M03, BUDGET, T03_MIN, x)
        total += probability_q * (1 - p03)
    return total


def main():
    path02, rows02 = read_summary("02")
    path03, rows03 = read_summary("03")
    counts02 = count_status(rows02, N02)
    counts03 = count_status(rows03, N03)
    assert counts02 == Counter(clean=4853, ionic=93, electronic=0, error=29, partial=24, missing=1)
    assert counts03 == Counter(clean=2875, ionic=77, electronic=0, error=27, partial=19, missing=2)
    print("PC-1909 finite archived core-hour bound")
    print("INPUT STATUS COUNTS")
    print("Li1Si1_02", dict(sorted(counts02.items())))
    print("Li1Si1_03", dict(sorted(counts03.items())))
    print("planned02", N02, "planned03", N03, "budget_core_hours", BUDGET)
    print("02_displayed_table_core_hours", 414000, "displayed_time_hours_times_8", 51800 * 8)
    print("03_displayed_table_core_hours", 511000, "displayed_time_hours_times_8", 63800 * 8)
    print("SHA256", path02.name, sha256(path02.read_bytes()).hexdigest())
    print("SHA256", path03.name, sha256(path03.read_bytes()).hexdigest())
    print()

    expected02 = Fraction(3_000 * CLEAN02, N02)
    print("02_FIXED_3000_SLOT_RESULT")
    print("nonclean_planned", NONCLEAN02, "minimum_clean", 3_000 - NONCLEAN02)
    print_fraction("expected_clean", expected02)
    print("full_archive_fits_if_total_core_hours_leq", BUDGET)
    print("headroom_from_414400_displayed_product", BUDGET - 414400)
    print("headroom_from_414000_displayed_total", BUDGET - 414000)
    print()

    print("03_REVERSE_SUFFIX_BOUND")
    print("scoreable_opportunities_M", M03, "explicit_ionic_failures", IONIC03)
    print("T_min", T03_MIN, "T_min_minus_B", T03_MIN - BUDGET)
    ratio = Fraction(T03_MIN, T03_MIN - BUDGET)
    print_fraction("T_over_T_minus_B", ratio)
    upper03 = expected_upper(M03, BUDGET, T03_MIN)
    print_fraction("expected_scoreable_success_upper", upper03)
    print_fraction("expected_scoreable_failure_lower", Fraction(M03) - upper03)
    print("reverse_stopping_identity", "K=min{k: reverse_suffix_cost_k >= T-B}; verified by small_exhaustive.py")
    print()

    p_independent = independent_win_lower()
    p_no_independence = 1 - tail_bound(M03, BUDGET, T03_MIN, 2_853)
    print("WINNING_PROBABILITY_BOUNDS")
    print_fraction("independent_permutations_lower", p_independent)
    print_fraction("no_independence_lower", p_no_independence)
    print("independence_model", "separate uniform permutations for the two batch archives")
    print("02_lower_used_without_independence", 2_853)
    print()

    print("SENSITIVITY_T_MIN")
    for extra in (0, 500, 1_000, 5_000, 10_000, 50_000):
        T = T03_MIN + extra
        upper = expected_upper(M03, BUDGET, T)
        print("extra_unrecorded_core_hours", extra, "T", T, "upper_decimal", f"{float(upper):.12f}", "upper_exact", f"{upper.numerator}/{upper.denominator}")
    print("SENSITIVITY_LOWER_ROUNDED_T")
    for T in (500_000, 510_000, 510_400, 510_500, 511_000, 512_000, 520_000):
        upper = expected_upper(M03, BUDGET, T)
        print("T_min", T, "upper_decimal", f"{float(upper):.12f}", "upper_exact", f"{upper.numerator}/{upper.denominator}")
    print("SENSITIVITY_BUDGET")
    for B in (414_000, 414_400, 414_500, 420_000):
        upper = expected_upper(M03, B, T03_MIN)
        print("B", B, "upper_decimal", f"{float(upper):.12f}", "upper_exact", f"{upper.numerator}/{upper.denominator}")


if __name__ == "__main__":
    main()
