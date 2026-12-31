"""Enumerate the fixed eight-block resampling distribution of two London estimates."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations_with_replacement, groupby
import json
import math
from pathlib import Path
import time

import numpy as np

from dual_fit import conditional_pair, count_projection
from london_2021_bootstrap import inputs


SEED_DRAWS = Path("results/london_2021_spatial_500.jsonl")
TOTAL_PATTERNS = math.comb(15, 7)
TOTAL_ORDERED_DRAWS = 8 ** 8


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def multiplicities(draw):
    return tuple(draw.count(block) for block in range(8))


def probability_weight(counts):
    value = math.factorial(8)
    for count in counts:
        value //= math.factorial(count)
    return value


def fit_changes(counts, data):
    flow, band, x, labels = data[:4]
    node_weight = np.asarray(counts)[labels]
    cell_weight = node_weight[:, None] * node_weight[None, :]
    support = band & (cell_weight > 0)
    weighted = flow * cell_weight
    early = count_projection(weighted[0], x, support)[0]
    late = count_projection(weighted[1], x, support)[0]
    paired = conditional_pair(weighted, x, support)[0]
    return [late["coef"][0] - early["coef"][0], paired["coef"][0]], max(
        early["score"], late["score"], paired["score"])


def discrete_quantile(records, index, numerator):
    ordered = sorted((row["estimates"][index], row["weight"]) for row in records)
    cumulative = 0
    for value, group in groupby(ordered, key=lambda item: item[0]):
        previous = cumulative
        cumulative += sum(weight for _, weight in group)
        if 40 * cumulative >= numerator * TOTAL_ORDERED_DRAWS:
            return {"value": value, "mass_below": previous, "mass_through": cumulative,
                    "denominator": TOTAL_ORDERED_DRAWS}
    raise ValueError("The recorded probability weights do not reach the requested quantile")


def validate_seed_metadata(metadata, sources):
    expected = {"type": "metadata", "reps": 500, "support": "common_stable",
                "block_count": 8, "draws_per_replicate": 8}
    if any(metadata.get(key) != value for key, value in expected.items()):
        raise ValueError("Seed journal metadata does not match the requested resampling design")
    if metadata.get("sources_sha256") != {str(path): digest(path) for path in sources}:
        raise ValueError("Seed journal source hashes differ from the current inputs")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--limit", type=int, default=TOTAL_PATTERNS)
    args = parser.parse_args()
    if not 1 <= args.limit <= TOTAL_PATTERNS:
        raise ValueError("Limit must be between one and the total number of patterns")

    data = inputs()
    seeds = [json.loads(line) for line in SEED_DRAWS.read_text().splitlines()]
    assert len(seeds) == 501 and all(row["status"] == "ok" for row in seeds[1:])
    validate_seed_metadata(seeds[0], data[8])
    observed = {}
    maximum_reuse_difference = 0.0
    for row in seeds[1:]:
        counts = multiplicities(row["draw"])
        values = row["result"]["values"][:2]
        if counts in observed:
            maximum_reuse_difference = max(maximum_reuse_difference,
                                           max(abs(a - b) for a, b in zip(values, observed[counts])))
        else:
            observed[counts] = values
    assert maximum_reuse_difference < 1e-9
    source_paths = [*data[8], SEED_DRAWS, Path("src/london_2021_bootstrap.py"),
                    Path(__file__).resolve().relative_to(Path.cwd().resolve())]
    header = {"type": "metadata", "patterns": TOTAL_PATTERNS,
              "ordered_draws": TOTAL_ORDERED_DRAWS,
              "model_order": ["commute_ppml", "commute_directed_pair"],
              "source_sha256": {str(path): digest(path) for path in source_paths}}

    if args.journal.exists():
        raw_lines = args.journal.read_bytes().splitlines(keepends=True)
        if any(not line.endswith(b"\n") for line in raw_lines):
            raise ValueError("Journal has an incomplete line. Preserve it before resuming.")
        saved = [json.loads(line) for line in raw_lines]
        if not saved or saved[0] != header:
            raise ValueError("Journal metadata differs from the current inputs")
        rows = saved[1:]
    else:
        with args.journal.open("x") as stream:
            stream.write(json.dumps(header, allow_nan=False) + "\n")
        rows = []

    start = time.monotonic()
    patterns = combinations_with_replacement(range(8), 8)
    with args.journal.open("a") as stream:
        for index, draw_tuple in enumerate(patterns):
            if index >= args.limit:
                break
            draw = list(draw_tuple)
            counts = multiplicities(draw)
            weight = probability_weight(counts)
            if index < len(rows):
                previous = rows[index]
                assert previous["index"] == index and previous["counts"] == list(counts)
                assert previous["weight"] == weight
                continue
            record = {"index": index, "counts": list(counts), "weight": weight}
            try:
                if counts in observed:
                    record.update(status="ok", estimates=observed[counts], source="sample")
                else:
                    estimates, score = fit_changes(counts, data)
                    record.update(status="ok", estimates=estimates, source="new", max_score=score)
            except (ArithmeticError, ValueError, np.linalg.LinAlgError) as error:
                record.update(status="failed", error_type=type(error).__name__, error=str(error))
            stream.write(json.dumps(record, allow_nan=False) + "\n")
            stream.flush()
            rows.append(record)
            if (index + 1) % 500 == 0:
                print("patterns", index + 1, "elapsed", round(time.monotonic() - start, 2), flush=True)

    failures = [row for row in rows if row["status"] != "ok"]
    complete = len(rows) == TOTAL_PATTERNS
    result = {"complete": complete, "patterns_recorded": len(rows),
              "source_counts": dict(Counter(row.get("source", "failed") for row in rows)),
              "maximum_reuse_difference": maximum_reuse_difference, "failures": failures,
              "weight_sum": sum(row["weight"] for row in rows),
              "journal_sha256": digest(args.journal)}
    if complete and not failures:
        assert result["weight_sum"] == TOTAL_ORDERED_DRAWS
        result["quantiles"] = {
            name: {str(p / 40): discrete_quantile(rows, index, p) for p in (1, 39)}
            for index, name in enumerate(header["model_order"])
        }
        result["negative_probability"] = {
            name: {"numerator": sum(row["weight"] for row in rows if row["estimates"][index] < 0),
                   "denominator": TOTAL_ORDERED_DRAWS}
            for index, name in enumerate(header["model_order"])
        }
    with args.summary.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print("recorded", len(rows), "complete", complete, "failed", len(failures), flush=True)


if __name__ == "__main__":
    main()
