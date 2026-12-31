"""Compare every retained deletion fit against the pinned author's code."""

import argparse
import json
import os
import runpy
from pathlib import Path

import numpy as np

from verify_london_independent import read_inputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--independent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    input_dir = args.input_dir.resolve()
    output_path = args.output.resolve()
    with args.independent.open() as handle:
        saved = json.load(handle)
    names, centroids, distances, counts = read_inputs(input_dir)
    original = runpy.run_path(str(input_dir / "verify.py"), run_name="pinned_london_code")
    os.chdir(input_dir)
    author_names, author_centroids, author_distances, author_counts = original["london"]()
    if names != author_names or not np.array_equal(counts, author_counts):
        raise ValueError("independently parsed names or counts differ")
    log_distance = np.log(np.where(author_distances > 0, author_distances, 1.0))
    indices = np.arange(len(names))
    by_name = {name: i for i, name in enumerate(names)}
    blocks = [np.array([by_name[name] for name in block]) for block in saved["blocks"]]
    result = {
        "count_matrices_equal": True,
        "max_centroid_absolute_difference_km": float(np.max(np.abs(centroids - author_centroids))),
        "max_distance_absolute_difference_km": float(np.max(np.abs(distances - author_distances))),
        "bands": [],
    }

    for band in saved["bands"]:
        low, high = band["band_km"]
        full_mask = (author_distances >= low) & (author_distances <= high)

        def author_fit(use):
            ix = np.ix_(use, use)
            x = log_distance[ix]
            mask = full_mask[ix]
            y = author_counts[:, use][:, :, use]
            first = original["fit"](y[0], x, mask)
            second = original["fit"](y[1], x, mask)
            change = original["change"](y, x, mask)
            return np.array([first, second, second - first, change])

        samples = [indices]
        samples.extend(np.delete(indices, i) for i in indices)
        samples.extend(np.setdiff1d(indices, block) for block in blocks)
        saved_fits = [band["full"], *band["node_deletions"], *band["block_deletions"]]
        differences = [author_fit(use) - np.array(fit["values"])
                       for use, fit in zip(samples, saved_fits, strict=True)]
        max_difference = float(np.max(np.abs(differences)))
        result["bands"].append({"band_km": [low, high],
                                "sample_count": len(samples),
                                "max_absolute_coefficient_difference": max_difference})
        print(f"{low}–{high} km: {len(samples)} samples; maximum difference {max_difference:.12g}",
              flush=True)
    result["max_absolute_coefficient_difference"] = max(
        row["max_absolute_coefficient_difference"] for row in result["bands"]
    )
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    if result["max_absolute_coefficient_difference"] > 1e-7:
        raise RuntimeError("pinned and independent fits do not agree")


if __name__ == "__main__":
    main()
