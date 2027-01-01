"""Finite-level corrections for Li et al. S20. All optimization uses integers."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "results/paper.json"
PAPER_HASH = "9f4777bd30b0a5986152b6fa13bb01ad91691ec49ea7c1a659f427fe47d3bf84"
UNIT = 20  # One integer step is 0.05 eV/atom.
N = 13_863


def load():
    raw = PAPER.read_bytes()
    assert sha256(raw).hexdigest() == PAPER_HASH
    paper = json.loads(raw, parse_float=Fraction)
    histogram = paper["S20"]["100%"]
    full = histogram["heights_as_counts"]
    assert len(full) == 100 and sum(full) == histogram["min_denominator"] == 13_435
    singles = set(histogram["single_bin"])
    assert len(singles) == 92 and sum(full[i] for i in singles) == 12_545
    missing = sorted(set(range(100)) - singles)
    assert missing == [5, 6, 15, 16, 27, 28, 49, 50]
    curve = {p["n"]: p["h"] for p in paper["S19"]}
    return full, singles, missing, curve


def segment_table(cells):
    """Weighted interval medians for every contiguous block of occupied bins."""
    table = {}
    for start in range(len(cells)):
        endpoints = [0] * 101
        mass = 0
        for end in range(start + 1, len(cells) + 1):
            left, right, weight = cells[end - 1]
            endpoints[left] += weight
            endpoints[right] += weight
            mass += weight
            cumulative = 0
            for center, count in enumerate(endpoints):
                cumulative += count
                if cumulative >= mass:
                    break
            cost = sum(w * max(a - center, center - b, 0) for a, b, w in cells[start:end])
            table[start, end] = cost, center
    return table


def optimize(frequencies, outside):
    """Split sorted cells at codeword boundaries. Either tail can be cheapest."""
    cells = [(i, i + 1, f) for i, f in enumerate(frequencies) if f]
    if outside:
        # The tie between left and right tails may be broken either way.
        edge, weight = outside
        cells.append((edge, edge, weight))
        cells.sort()
    cost = segment_table(cells)
    best = {0: (0, ())}
    solutions = {}
    for k in range(1, 5):
        current = {}
        for end in range(k, len(cells) + 1):
            options = []
            for cut, (subtotal, centers) in best.items():
                if cut >= end:
                    continue
                part, center = cost[cut, end]
                options.append((subtotal + part, centers + (center - UNIT,)))
            current[end] = min(options)
        solutions[k] = current[len(cells)]
        best = current
    return solutions


def minimum(full, singles, missing, mode, retention):
    """Minimize over one common location for all unassigned mass of each type."""
    inside = sum(full)
    multiplier = retention.numerator
    outside = (retention.denominator - multiplier) * inside
    choices = missing if mode == "single" else [None]
    best = {}
    for bin_index in choices:
        frequencies = [f if i in singles or mode == "all" else 0 for i, f in enumerate(full)]
        if bin_index is not None:
            frequencies[bin_index] += inside - sum(frequencies)
        frequencies = [multiplier * f for f in frequencies]
        tails = [(0, outside), (100, outside)] if outside else [None]
        for tail in tails:
            for k, (cost, centers) in optimize(frequencies, tail).items():
                candidate = (Fraction(cost, UNIT * retention.denominator * inside), centers)
                if k not in best or candidate < best[k]:
                    best[k] = candidate
    return best


def four_level_example(full, published_mae):
    """A possible histogram completion. Its offsets have access to true errors."""
    values = []
    for i, count in enumerate(full):
        # Use 40% of a bin from the endpoint closer to zero.
        location = Fraction(2 if i >= UNIT else 3, 5)
        error = (i - UNIT + location) / UNIT
        assert i - UNIT < error * UNIT < i + 1 - UNIT
        values.append((error, count))
    outside = N - sum(full)
    tail = (N * published_mae - sum(w * abs(x) for x, w in values)) / outside
    assert tail > 4
    values.append((tail, outside))
    assert sum(w * abs(x) for x, w in values) == N * published_mae
    offsets = [Fraction(i, UNIT) for i in (7, 21, 42, 64)]
    loss = sum(w * min(abs(x - c) for c in offsets) for x, w in values) / N
    return tail, loss


def main():
    full, singles, missing, curve = load()
    base = curve[8_036]
    upper = base + Fraction(1, 1_000_000)
    inferred = Fraction(sum(full), N)
    print("paper.json SHA256", PAPER_HASH)
    print("S19 8036 upper with coordinate tolerance", upper, float(upper))
    print("S20 single-bin count / unallocated / exterior", sum(full[i] for i in singles),
          sum(full[i] for i in missing), N - sum(full))
    for mode, retention in [
            ("discard", inferred), ("single", inferred), ("all", inferred),
            ("single", Fraction(82, 100)), ("single", Fraction(1))]:
        results = minimum(full, singles, missing, mode, retention)
        print("mode", mode, "retention", retention)
        for k, (value, centers) in results.items():
            print(k, "levels", value, f"{float(value):.12f}", "grid", centers)
        if retention == inferred:
            assert results[3][0] > upper
            if mode == "discard":
                assert results[1][0] == Fraction(235272, UNIT * N)
                assert results[3][0] == Fraction(84592, UNIT * N)
            if mode == "single":
                assert results[3][0] == Fraction(90185, UNIT * N)
        if mode == "single":
            # At most 1e-8 conditional mass error per trusted bin, moved by at
            # most the full 5 eV/atom window, including the unallocated mass.
            robust = results[3][0] - Fraction(5 * len(singles), 10**8)
            print("three-level lower with mass perturbations", robust, f"{float(robust):.12f}")
            assert robust > upper
    tail, loss = four_level_example(full, curve[803_669])
    print("witness upper tail", tail, f"{float(tail):.12f}")
    print("four-level witness MAE", loss, f"{float(loss):.12f}")
    assert loss < base - Fraction(1, 1_000_000)
    print("PASS")


if __name__ == "__main__":
    main()
