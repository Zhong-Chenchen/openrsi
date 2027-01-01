"""Exact finite certificate for every real coefficient of the H fraction."""
from collections import Counter
import csv
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
N = 13863
EPS = Q(1, 10**6)
FLOOR = Q(2966, 10000)


def frequencies():
    raw = (RESULTS / "frozen/all.csv").read_bytes()
    assert sha256(raw).hexdigest() == "e713a1c834bb0580f2909edb33708d49d14524bf5f566dfc7d7c354d7c9272c4"
    rows = list(csv.DictReader(raw.decode().splitlines()))
    assert len({row["entry_id"] for row in rows}) == len(rows) == N
    counts = Counter(Q(int(row["hydrogen"]), int(row["sites"])) for row in rows)
    assert 0 < min(counts) and max(counts) == 1 and len(counts) == 278
    return counts


def histogram_expectation(hist, phi, multiplier, mae):
    # At knots j, the residual is (j-100)/100. On each open subinterval
    # phi(x)-multiplier*|x| is affine. On the tails it is minimized at an edge.
    adjusted = [v - multiplier * Q(abs(j - 100), 100) for j, v in enumerate(phi)]
    minima = [min(adjusted[5 * i:5 * i + 6]) for i in range(100)]
    known = set(hist["single_bin"])
    unknown = set(range(100)) - known
    assert unknown == {5, 6, 15, 16, 27, 28, 49, 50}
    weights = hist["heights_as_counts"]
    assert sum(weights[i] for i in known) == 12545 and hist["min_denominator"] == 13435
    total = sum(weights[i] * minima[i] for i in known)
    total += 890 * min(minima[i] for i in unknown)
    total += 428 * min(adjusted[0], adjusted[-1])
    return total / N + multiplier * mae - abs(multiplier) * EPS


def at_tick(phi, tick, counts):
    # tick/1000 times the H fraction. Interpolate on 0.01-spaced knots.
    value = Q(0)
    for fraction, count in counts.items():
        quotient, rem = divmod(tick * fraction.numerator, 10 * fraction.denominator)
        if quotient >= 400:
            term = phi[-1] + tick * fraction / 1000 - 4
        else:
            j = quotient + 100
            term = phi[j] + (phi[j + 1] - phi[j]) * Q(rem, 10 * fraction.denominator)
        value += count * term
    return value / N


def main():
    raw = (RESULTS / "paper.json").read_bytes()
    assert sha256(raw).hexdigest() == "9f4777bd30b0a5986152b6fa13bb01ad91691ec49ea7c1a659f427fe47d3bf84"
    paper = json.loads(raw, parse_float=Q)
    curve = {p["n"]: p["h"] for p in paper["S19"]}
    hist = paper["S20"]["100%"]
    counts = frequencies()
    mean = sum(z * w for z, w in counts.items()) / N
    positive = sum(hist["heights_as_counts"][i] * Q(max(0, i - 20), 20)
                   for i in hist["single_bin"]) / N
    mae = curve[803669]
    floors = [positive, mae - EPS - Q(307, 100) * mean, Q(446, 100) * mean - mae - EPS]
    print("H distribution", N, "distinct", len(counts), "mean", float(mean))
    print("k negative, 0 to 3.07, 4.46 and above", *(float(v) for v in floors))
    certificate = json.loads((HERE / "fraction_dual.json").read_text())
    scale = certificate["scale"]
    current = 3070
    for block in certificate["blocks"]:
        a, b = block["start"], block["stop"]
        assert a == current < b <= 4460
        current = b
        phi = [Q(v, scale) for v in block["phi"]]
        multiplier = Q(block["lambda"], scale)
        assert len(phi) == 501 and abs(multiplier) <= 1
        assert max(abs(x - y) for x, y in zip(phi, phi[1:])) <= Q(1, 100)
        first = histogram_expectation(hist, phi, multiplier, mae)
        peak = max(at_tick(phi, tick, counts) for tick in range(a, b + 1))
        # Every real slope in the block lies within 0.0005 of a tick.
        bound = first - peak - mean / 2000
        print(a, b, "lambda", multiplier, "lower", f"{float(bound):.12f}")
        floors.append(bound)
    assert current == 4460
    print("minimum", min(floors), f"{float(min(floors)):.12f}")
    assert min(floors) > FLOOR > curve[8036] + EPS
    print("PASS all real per-H offsets, MAE > 0.2966 > 0.29292284")


if __name__ == "__main__":
    main()
