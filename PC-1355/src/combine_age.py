"""Add newly analysed aging frames to the preserved first analysis tables."""
import csv
from pathlib import Path


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def key(row):
    return row["run"], row["stage"], int(row["frame"])


def main():
    added_runs = {"base-cp-135511", "matched-rp-135511"}
    for suffix in ("56", "215", "angle5"):
        original = read(Path(f"results/study-{suffix}.csv"))
        new = read(Path(f"results/newage-{suffix}.csv"))
        previous = {key(r): r for r in original}
        assert len(previous) == len(original)
        # Reanalysed pre-existing frames must reproduce every CSV field.
        additions = []
        for row in new:
            if row["stage"] == "age":
                assert row["run"] in added_runs and key(row) not in previous
                additions.append(row)
            else:
                assert previous[key(row)] == row, key(row)
        assert len(additions) == 40
        assert {r["run"] for r in additions} == added_runs
        assert all(sum(r["run"] == name for r in additions) == 20 for name in added_runs)
        combined = original + additions
        with Path(f"results/final-{suffix}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=original[0].keys())
            writer.writeheader()
            writer.writerows(combined)
        print(suffix, "preserved", len(original), "added", len(additions), "total", len(combined))


if __name__ == "__main__":
    main()
