"""Independently audit enumerated block weights and selected London fits."""

import argparse
from hashlib import sha256
from itertools import combinations_with_replacement
import json
import math
from pathlib import Path

import numpy as np

from london_2021_bootstrap import inputs
from verify_london_independent import conditional_destination_fit, conditional_pair_fit


def weight(counts):
    remaining = 8
    result = 1
    for count in counts:
        result *= math.comb(remaining, count)
        remaining -= count
    assert remaining == 0
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    lines = [json.loads(line) for line in args.journal.read_text().splitlines()]
    header, rows = lines[0], lines[1:]
    summary = json.loads(args.summary.read_text())
    assert summary["journal_sha256"] == sha256(args.journal.read_bytes()).hexdigest()
    assert len(rows) == summary["patterns_recorded"]
    expected = combinations_with_replacement(range(8), 8)
    for index, row in enumerate(rows):
        draw = next(expected)
        counts = [draw.count(block) for block in range(8)]
        assert row["index"] == index and row["counts"] == counts
        assert row["weight"] == weight(counts)
    assert sum(row["weight"] for row in rows) == summary["weight_sum"]
    assert not summary["failures"] and all(row["status"] == "ok" for row in rows)

    seed_path = Path("results/london_2021_spatial_500.jsonl")
    seed_rows = [json.loads(line) for line in seed_path.read_text().splitlines()][1:]
    seed_estimates = {}
    for row in seed_rows:
        counts = tuple(row["draw"].count(block) for block in range(8))
        estimate = row["result"]["values"][:2]
        if counts in seed_estimates:
            assert np.allclose(seed_estimates[counts], estimate, atol=1e-12, rtol=0)
        seed_estimates[counts] = estimate
    reused = 0
    for row in rows:
        if row["source"] == "sample":
            assert row["estimates"] == seed_estimates[tuple(row["counts"])]
            reused += 1
        else:
            assert np.isfinite(row["estimates"]).all() and row["max_score"] < 5e-12

    chosen = {0, len(rows) // 2, len(rows) - 1}
    if summary["complete"]:
        assert len(rows) == 6435 and summary["weight_sum"] == 8 ** 8
        for index, name in enumerate(header["model_order"]):
            ordered = sorted(rows, key=lambda row: row["estimates"][index])
            for numerator in (1, 39):
                cumulative = 0
                for row in ordered:
                    cumulative += row["weight"]
                    if 40 * cumulative >= numerator * 8 ** 8:
                        quantile = summary["quantiles"][name][str(numerator / 40)]
                        value = row["estimates"][index]
                        assert value == quantile["value"]
                        assert sum(item["weight"] for item in rows if item["estimates"][index] < value) == quantile["mass_below"]
                        assert sum(item["weight"] for item in rows if item["estimates"][index] <= value) == quantile["mass_through"]
                        chosen.add(row["index"])
                        break
            negative = sum(row["weight"] for row in rows if row["estimates"][index] < 0)
            assert negative == summary["negative_probability"][name]["numerator"]

    flow, band, x, labels = inputs()[:4]
    checks = []
    for index in sorted(chosen):
        row = rows[index]
        node_weights = np.asarray(row["counts"])[labels]
        cell_weights = node_weights[:, None] * node_weights[None, :]
        selected = np.flatnonzero(node_weights)
        support = band[np.ix_(selected, selected)]
        distance = x[np.ix_(selected, selected)]
        weighted = (flow * cell_weights)[:, selected][:, :, selected]
        first = conditional_destination_fit(weighted[0], distance, support)
        second = conditional_destination_fit(weighted[1], distance, support)
        pair = conditional_pair_fit(weighted, distance, support)
        actual = [second[0] - first[0], pair[0]]
        error = max(abs(a - b) for a, b in zip(actual, row["estimates"]))
        assert error < 1e-8
        checks.append({"index": index, "maximum_absolute_difference": error,
                       "max_normalized_score": max(first[1], second[1], pair[1])})

    result = {"complete": True, "patterns_checked": len(rows), "weight_sum": summary["weight_sum"],
              "reused_seed_patterns_checked": reused,
              "refits": checks, "maximum_refit_error": max(x["maximum_absolute_difference"] for x in checks),
              "input_sha256": {str(path): sha256(path.read_bytes()).hexdigest()
                               for path in (args.journal, args.summary, seed_path,
                                            Path(__file__).resolve().relative_to(Path.cwd().resolve()))},
              "scope": "Checks saved combinatorial weights and independently refits selected patterns from the same aggregated inputs."}
    with args.out.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print("PASS", len(rows), "pattern weights and", len(checks), "independent refits")


if __name__ == "__main__":
    main()
