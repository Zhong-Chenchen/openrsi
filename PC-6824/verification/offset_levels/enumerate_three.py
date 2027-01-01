"""Enumerate all offset triples directly, without the interval partition code."""
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path


def main():
    data = Path(__file__).resolve().parents[2] / "results/paper.json"
    raw = json.loads(data.read_bytes(), parse_float=Fraction)
    series = raw["S20"]["100%"]
    weights = series["heights_as_counts"]
    fixed = series["single_bin"]
    omitted = [i for i in range(100) if i not in fixed]
    count = sum(weights)
    unplaced = count - sum(weights[i] for i in fixed)
    assert (count, unplaced) == (13435, 890)

    # Independent convention: grid starts at -1, and j=0 denotes -1.
    distances = [[min(abs(c - i), abs(c - (i + 1))) for i in range(100)]
                 for c in range(101)]
    known = [[row[i] * weights[i] for i in fixed] for row in distances]
    penalty = [unplaced * min(row[i] for i in omitted) for row in distances]
    totals = {mode: (10**12, ()) for mode in ("discard", "single", "all", "82%", "100%")}
    trials = 0
    for a, b, c in combinations(range(101), 3):
        trials += 1
        visible = sum(map(min, known[a], known[b], known[c]))
        missing = min(penalty[a], penalty[b], penalty[c])
        exact = sum(weights[i] * min(distances[a][i], distances[b][i], distances[c][i])
                    for i in omitted)
        tail = min(a, 100 - c)
        costs = {
            "discard": visible + 428 * tail,
            "single": visible + missing + 428 * tail,
            "all": visible + exact + 428 * tail,
            "82%": 41 * (visible + missing) + 9 * count * tail,
            "100%": visible + missing,
        }
        for mode, value in costs.items():
            if value < totals[mode][0]:
                totals[mode] = value, (a - 20, b - 20, c - 20)
    assert trials == 166650
    assert [totals[key][0] for key in totals] == [84592, 90185, 93231, 3942970, 80666]
    print("offset triples", trials)
    for key, (value, centers) in totals.items():
        norm = {"82%": 50 * count, "100%": count}.get(key, 13863)
        print(key, value, "grid", centers, "MAE floor", Fraction(value, 20 * norm))

    # A second witness check uses thousandths of eV/atom and expanded rows.
    target = next(p["h"] for p in raw["S19"] if p["n"] == 803669)
    errors = []
    for i, frequency in enumerate(weights):
        errors.extend([(i - 20) * 50 + (20 if i >= 20 else 30)] * frequency)
    tail_value = (13863 * target * 1000 - sum(map(abs, errors))) / 428
    assert tail_value > 4000
    errors.extend([tail_value] * 428)
    assert len(errors) == 13863 and sum(map(abs, errors)) == 13863000 * target
    assert [sum(50 * (i - 20) <= x < 50 * (i - 19) for x in errors)
            for i in range(100)] == weights
    total = sum(min(abs(x - c) for c in [350, 1050, 2100, 3200]) for x in errors)
    assert total / 13863000 == Fraction(129176075029, 462100000000)
    print("four-level witness", total / 13863000, "PASS")


if __name__ == "__main__":
    main()
