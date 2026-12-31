#!/usr/bin/env python3
"""Directed-interval lower bound for departures from inverse coverage."""

import csv
from pathlib import Path

import mpmath as mp

from inverse_coverage_witness import area_weights


def main():
    source = Path("results/calibration_audit_terra_witness.csv")
    with source.open(encoding="utf-8", newline="") as handle:
        rows = [
            row for row in csv.DictReader(handle)
            if row["control_year"] == row["graph_year"] == "2010"
        ]
    assert len(rows) == 99
    mp.iv.dps = 80
    iv = mp.iv
    weights = area_weights(rows)
    assert all(weight > 0 or weight < 0 for weight in weights)
    samples = [
        int(row["sample_upper"] if weight > 0 else row["sample_lower"])
        for row, weight in zip(rows, weights)
    ]
    assert samples == [int(row["sample_favorable"]) for row in rows]
    baseline = sum(
        weight * iv.ln(
            iv.mpf(sample) * (int(row["n_graph"]) - 1)
            / (int(row["u"]) * (int(row["u"]) - 1))
        )
        for row, sample, weight in zip(rows, samples, weights)
    )
    norm = sum(weight if weight > 0 else -weight for weight in weights)
    assert baseline < 0 and norm > 0
    exponent = -baseline / norm
    ratio = iv.exp(exponent)
    doubled = iv.exp(2 * exponent)
    relative = (doubled - 1) / (doubled + 1)
    assert iv.mpf("0.0515552664688410080526491") < relative
    assert relative < iv.mpf("0.0515552664688410080526492")
    print("99-city inverse-coverage sensitivity, 2010 control and graph populations")
    print("favorable baseline slope:", baseline)
    print("sum of absolute regression weights:", norm)
    print("continuous symmetric-relative-error crossing:", relative)
    print("continuous reciprocal-factor crossing:", ratio)
    print("No positive slope is possible at or below the displayed lower rho bound.")
    print("Integer total-arc and strong-connectivity constraints can only tighten it.")
    print("Recorded areas and populations are treated as exact; no random numbers used.")


if __name__ == "__main__":
    main()
