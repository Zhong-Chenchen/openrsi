"""Independently maximize each piecewise linear test over every real slope in its block."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "results"


def maximize(values, left, right, counts, scale):
    # Piecewise slopes of the unnormalized, integer-scaled sum over all rows.
    changes = defaultdict(Fraction)
    slope = Fraction(0)
    total = Fraction(0)
    for z, count in counts.items():
        index = int(100 * z * left)
        start = min(index, 400)
        for j in range(start, 401):
            if j == 400:
                gradient = scale
            else:
                gradient = 100 * (values[101 + j] - values[100 + j])
            if j == start:
                total += count * (values[100 + j] + gradient * (z * left - Fraction(j, 100)))
                slope += count * gradient * z
            else:
                breakpoint = Fraction(j, 100) / z
                if breakpoint > right:
                    break
                changes[breakpoint] += count * z * (gradient - previous)
            previous = gradient
    current = left
    maximum = total
    changes[right] += 0
    for point in sorted(changes):
        assert current < point <= right
        total += slope * (point - current)
        maximum = max(maximum, total)
        slope += changes[point]
        current = point
    return maximum, len(changes)


if __name__ == "__main__":
    raw = (DATA / "h_fractions.json").read_bytes()
    assert sha256(raw).hexdigest() == "a9b9e9b16d4a2bc6554abaf58597640c7a2c6c730d7a8e784fd4d538ab653491"
    counts = {Fraction(s): n for s, n in json.loads(raw)["frequencies"].items()}
    assert sum(counts.values()) == 13863 and len(counts) == 278
    law = json.loads((DATA / "paper.json").read_text())["S20"]["100%"]
    proof = json.loads((HERE / "fraction_dual.json").read_text())
    sum_scale = proof["scale"]
    threshold = Fraction(2966, 10000)
    moment = Fraction("1.64356649")
    error = Fraction("0.000001")
    mean = sum(z * n for z, n in counts.items()) / 13863
    assert moment - error - Fraction("3.07") * mean > threshold
    assert Fraction("4.46") * mean - moment - error > threshold
    assert sum((i - 20) * law["heights_as_counts"][i] for i in law["single_bin"] if i > 20) > 13863 * 20
    current = 3070
    for record in proof["blocks"]:
        assert record["start"] == current < record["stop"]
        values = record["phi"]
        multiplier = record["lambda"]
        assert len(values) == 501 and abs(multiplier) <= sum_scale
        assert all(100 * abs(a - b) <= sum_scale for a, b in zip(values, values[1:]))
        # Integer units of 1 / (100 * sum_scale) on the residual side.
        costs = [100 * v - abs(j - 100) * multiplier for j, v in enumerate(values)]
        raw_lower = 428 * min(costs[0], costs[-1])
        unresolved = []
        for i, weight in enumerate(law["heights_as_counts"]):
            cost = min(costs[j] for j in range(5 * i, 5 * i + 6))
            if i in law["single_bin"]:
                raw_lower += cost * weight
            else:
                unresolved.append(cost)
        raw_lower += 890 * min(unresolved)
        correction, n = maximize(values, Fraction(current, 1000),
                                 Fraction(record["stop"], 1000), counts, sum_scale)
        floor = (Fraction(raw_lower, 100) - correction) / 13863
        floor = (floor + multiplier * moment - abs(multiplier) * error) / sum_scale
        print(current, record["stop"], "segments", n, "lower", f"{float(floor):.12f}")
        assert floor > threshold
        current = record["stop"]
    assert current == 4460
    print("PASS exact breakpoint sweep")
