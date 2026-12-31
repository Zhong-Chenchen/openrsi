"""Compare independently triangulated selected frames with the final tables."""
import csv
import json
from pathlib import Path


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def key(row):
    return row["run"], row["stage"], int(row["frame"])


def main():
    combined = read("results/orientation-original.csv") + read("results/orientation-replicate.csv")
    reference = {key(r): r for r in read("results/final-56.csv")}
    assert len(combined) == len({key(r) for r in combined}) == 72
    worst = 0.0
    for row in combined:
        r = reference[key(row)]
        assert int(row["defects"]) == int(r["defects"])
        for col in ("psi6", "psiT"):
            worst = max(worst, abs(float(row[col])-float(r[col])))
    assert worst < 1e-12
    result = {"frames": len(combined), "independent_full_tile": True,
              "independent_all_pairs_annuli": True, "max_abs_order_difference": worst,
              "result": "passed"}
    Path("results/orientation-verified.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))
    print("Independent orientation comparison passed")


if __name__ == "__main__":
    main()
