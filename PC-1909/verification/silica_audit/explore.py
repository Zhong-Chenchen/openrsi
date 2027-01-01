"""Inspect local Cheon SiO2 summaries without modifying the source files."""

from collections import Counter
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "PC-1909" / "sources" / "raw"


def read_rows(batch):
    path = RAW / f"SiO2_{batch:02d}_summary.txt"
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = line.split(", ", 8)
        if len(fields) != 9:
            raise ValueError(f"Unexpected row in {path}: {line!r}")
        job, message, energy, sg0, sg1, vol0, vol1, nfu, steps = fields
        suffix = job.removeprefix(f"SiO2_{batch:02d}_")
        if job == suffix or suffix in rows:
            raise ValueError(f"Invalid or duplicate job identifier {job}")
        rows[suffix] = {
            "id": job, "message": message, "energy": energy, "sg0": sg0,
            "vol0": vol0, "nfu": nfu, "steps": steps,
        }
    return rows


def main():
    batches = {batch: read_rows(batch) for batch in range(3, 10)}
    for batch, rows in batches.items():
        print(f"\nBATCH {batch:02d}, rows={len(rows)}")
        print("formula units:", sorted(Counter(row["nfu"] for row in rows.values()).items()))
        patterns = Counter()
        for row in rows.values():
            msg = row["message"]
            patterns[("overflow" if "Float overflow" in msg else "no overflow",
                      "malformed" if "malformed" in msg else "no malformed",
                      "electronic false" if "Electronic convergence reached: False" in msg else "no electronic false",
                      "ionic false" if "Ionic convergence reached: False" in msg else "no ionic false",
                      "error" if msg == "error" else "no error",
                      "energy missing" if row["energy"] == "None" else "energy present")] += 1
        for pattern, count in sorted(patterns.items(), key=lambda item: (-item[1], item[0])):
            print(count, pattern)

    print("\nPAIR COUNTS: shared suffix, then identical initial nfu+volume, plus same symmetry")
    for left, right in combinations(batches, 2):
        a, b = batches[left], batches[right]
        shared = set(a) & set(b)
        same = [key for key in shared if a[key]["nfu"] != "None"
                and a[key]["vol0"] != "None"
                and (a[key]["nfu"], a[key]["vol0"]) == (b[key]["nfu"], b[key]["vol0"])]
        same_sg = [key for key in same if a[key]["sg0"] == b[key]["sg0"]]
        print(f"{left:02d}-{right:02d}: {len(shared)}, {len(same)}, {len(same_sg)}")
        if same_sg:
            for key in sorted(same_sg)[:3]:
                print("    ", key, a[key]["nfu"], a[key]["vol0"], a[key]["sg0"])


if __name__ == "__main__":
    main()
