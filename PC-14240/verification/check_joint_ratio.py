#!/usr/bin/env python3
"""Independent shared-weight certificate for the two low-energy depth bands.

The PDF parser is the independent parser in submission/verify14240_threshold.py.
For each band this script enumerates all 18*17 ordered insertions of the two
missing IDs and evaluates all 2^18 event-weight corners with integer units 2/5
(Gamma=5/2). It then checks the exact shared Gamma=51/20 witness with Fraction
arithmetic and the expected denominator/tau values.
"""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parents[1]
THRESHOLD_PATH = HERE / "submission" / "verify14240_threshold.py"
spec = importlib.util.spec_from_file_location("verify14240_threshold", THRESHOLD_PATH)
threshold = importlib.util.module_from_spec(spec)
spec.loader.exec_module(threshold)

PDF_SHA256 = threshold.PDF
BANDS = ("8-11", "11-14")
MISSING = (7, 11)
GAMMA_LOW = Fraction(5, 2)
GAMMA_WITNESS = Fraction(51, 20)
UPWEIGHTED = {2, 3, 7, 11, 15, 16, 18}


def sign(x):
    return int(x > 0) - int(x < 0)


def rank_order(classes, depth, slots):
    """Return integer ranks from an ordered insertion of IDs 7 and 11."""
    known = sorted(depth, key=depth.get)
    order = known[:]
    for event, slot in sorted(zip(MISSING, slots), key=lambda pair: pair[1]):
        order.insert(slot, event)
    if len(order) != 18 or len(set(order)) != 18:
        raise AssertionError("invalid ordered insertion")
    return {event: rank for rank, event in enumerate(order)}


def corner_scores(classes, depth):
    """Return max numerator over 306 completions for each 2^18 corner.

    The 16 reported-pair contribution is built once. Each missing-event/gap
    interaction is then an independent vector over the same aligned corner
    masks, so all 306 ordered insertions are checked without a floating solver.
    """
    ids = sorted(classes)
    missing = list(MISSING)
    known = sorted(depth, key=depth.get)
    n = len(ids)
    masks = np.arange(1 << n, dtype=np.uint32)
    weights = {event: (2 + 3*((masks >> bit) & 1)).astype(np.int64)
               for bit, event in enumerate(ids)}
    known_groups = []
    for event in known:
        if not known_groups or depth[event] != depth[known_groups[-1][0]]:
            known_groups.append([event])
        else:
            known_groups[-1].append(event)
    base = np.zeros(len(masks), dtype=np.int64)
    for i, j in combinations(known, 2):
        base += sign(classes[i]-classes[j]) * sign(depth[i]-depth[j]) * weights[i] * weights[j]
    interactions = {}
    for event in missing:
        current = np.zeros(len(masks), dtype=np.int64)
        for other in known:
            current -= sign(classes[event]-classes[other]) * weights[other]
        best_by_gap = [current.copy()]
        for block in known_groups:
            for other in block:
                current += 2 * sign(classes[event]-classes[other]) * weights[other]
            best_by_gap.append(current.copy())
        interactions[event] = best_by_gap
    best = np.full(len(masks), -10**18, dtype=np.int64)
    best_slots = [None] * len(masks)
    placements = 0
    for first in range(18):
        for second in range(18):
            if first == second:
                continue
            # Slot positions are in the final 18-item order. Convert them to
            # gaps among the 16 reported values after the other insertion.
            slots = (first, second)
            gaps = [slot - sum(previous < slot for previous in slots)
                    for slot, previous in ((first, second), (second, first))]
            # The tuple above is event 7 then event 11. Reorder explicitly.
            gap7, gap11 = gaps
            pair_sign = sign((first-second) * (classes[7]-classes[11]))
            score = (base + weights[7] * interactions[7][gap7]
                     + weights[11] * interactions[11][gap11]
                     + pair_sign * weights[7] * weights[11])
            update = score > best
            best[update] = score[update]
            for index in np.flatnonzero(update):
                best_slots[int(index)] = slots
            placements += 1
    if placements != 306:
        raise AssertionError(f"expected 306 insertions, got {placements}")
    return best, best_slots

def exact_score(classes, ranks, weights):
    num = den = Fraction(0)
    for i, j in combinations(sorted(classes), 2):
        mass = weights[i] * weights[j]
        num += mass * sign(classes[i]-classes[j]) * sign(ranks[i]-ranks[j])
        den += mass
    return num, den


def witness_ranks(classes, depth):
    # Event 11 is below all 16 reported values and event 7 above them.
    known = sorted(depth, key=depth.get)
    order = [11] + known + [7]
    return {event: rank for rank, event in enumerate(order)}


def main():
    parser = ArgumentParser()
    parser.add_argument("--pdf", type=Path,
                        default=HERE / "verification" / "inputs" / "2610.39866v1.pdf")
    parser.add_argument("--output", type=Path,
                        default=HERE / "verification" / "joint_ratio_results.json")
    args = parser.parse_args()
    digest = sha256(args.pdf.read_bytes()).hexdigest()
    if digest != PDF_SHA256:
        raise ValueError(f"wrong PDF SHA-256 {digest}")
    classes, depths = threshold.read_pdf(args.pdf)
    if sorted(classes) != list(range(1, 19)):
        raise AssertionError("unexpected event IDs")

    band_max = {}
    band_slots = {}
    for band in BANDS:
        scores, slots = corner_scores(classes, depths[band])
        band_max[band] = scores
        band_slots[band] = slots
        if scores.shape != (1 << 18,):
            raise AssertionError("wrong corner count")

    scalar = 2 * band_max["8-11"] + band_max["11-14"]
    max_scalar = int(scalar.max())
    scalar_index = int(np.argmax(scalar))
    ids = sorted(classes)
    lower_upweighted = [event for bit, event in enumerate(ids)
                        if (scalar_index >> bit) & 1]
    if max_scalar != -5:
        raise AssertionError(f"expected scalar maximum -5, got {max_scalar}")

    weights = {event: (GAMMA_WITNESS if event in UPWEIGHTED else Fraction(1))
               for event in ids}
    witness = {}
    for band in BANDS:
        ranks = witness_ranks(classes, depths[band])
        numerator, denominator = exact_score(classes, ranks, weights)
        witness[band] = {
            "numerator": str(numerator),
            "denominator": str(denominator),
            "tau": str(numerator / denominator),
        }
    expected = {
        "8-11": (Fraction(331, 400), Fraction(155161, 400), Fraction(331, 155161)),
        "11-14": (Fraction(9, 400), Fraction(155161, 400), Fraction(9, 155161)),
    }
    for band, (num, den, tau) in expected.items():
        got = witness[band]
        if (Fraction(got["numerator"]) != num or Fraction(got["denominator"]) != den
                or Fraction(got["tau"]) != tau):
            raise AssertionError(f"witness mismatch for {band}: {got}")

    output = {
        "source_sha256": digest,
        "parser": "submission/verify14240_threshold.py::read_pdf",
        "events": 18,
        "ordered_insertions_per_band": 306,
        "corners": 2**18,
        "weight_units_at_lower_gamma": [2, 5],
        "lower_gamma": str(GAMMA_LOW),
        "lower_scalarization": "2*N_8-11 + N_11-14",
        "lower_max_scalar_integer_units": max_scalar,
        "lower_corner_upweighted": lower_upweighted,
        "lower_corner_slots_zero_based": {
            "8-11": list(band_slots["8-11"][scalar_index]),
            "11-14": list(band_slots["11-14"][scalar_index]),
        },
        "upper_gamma": str(GAMMA_WITNESS),
        "upper_upweighted": sorted(UPWEIGHTED),
        "upper_missing_completion": {
            "event_11": "below all reported depths",
            "event_7": "above all reported depths",
        },
        "upper_witness": witness,
        "bracket": ["2.5", "2.55"],
        "conclusion": "The shared finite-sample threshold is strictly above 2.5 and at most 2.55."
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
