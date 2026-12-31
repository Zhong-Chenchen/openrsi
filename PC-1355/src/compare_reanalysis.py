"""Compare a fresh from-snapshot analysis against every archived final row."""
import csv
import json
import math
from pathlib import Path


def read(path, keys):
    with Path(path).open(newline="") as f:
        rows = list(csv.DictReader(f))
    result = {tuple(row[k] for k in keys): row for row in rows}
    assert len(result) == len(rows)
    return result


def main():
    suffixes = {
        "56": ("run", "stage", "frame"),
        "215": ("run", "stage", "frame"),
        "angle5": ("run", "stage", "frame"),
        "maps": ("run", "stage", "gap", "threshold"),
        "summary": ("n", "protocol", "initial", "stage", "gamma_inverse", "gap", "threshold"),
    }
    worst = 0.0
    counts = {}
    for suffix, keys in suffixes.items():
        original = read(f"results/final-{suffix}.csv", keys)
        fresh = read(f"results/recomputed-{suffix}.csv", keys)
        assert original.keys() == fresh.keys(), suffix
        for key, row in original.items():
            other = fresh[key]
            assert row.keys() == other.keys(), suffix
            for name, value in row.items():
                if value == other[name]:
                    continue
                try:
                    a, b = float(value), float(other[name])
                except ValueError:
                    raise AssertionError((suffix, key, name, value, other[name]))
                if math.isnan(a) and math.isnan(b):
                    continue
                difference = abs(a-b)
                assert difference <= 1e-12, (suffix, key, name, difference)
                worst = max(worst, difference)
        counts[suffix] = len(original)
    result = {"rows": counts, "max_abs_numeric_difference": worst, "result": "passed"}
    Path("results/reanalysis-audit.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))
    print("Fresh full reanalysis agrees with all archived final rows")


if __name__ == "__main__":
    main()
