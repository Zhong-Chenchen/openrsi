"""Independent standard-library audit of the OQMD ridge output tables."""

from collections import defaultdict
from datetime import datetime
from pathlib import Path
import csv
import hashlib
import json
import math


ROOT = Path("evidence/oqmd")
TAU = 0.10


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a, b, tol=2e-10):
    return abs(float(a) - float(b)) <= tol


def mean(values):
    return sum(values) / len(values)


def main():
    summary = json.loads((ROOT / "ridge-summary.json").read_text())
    lock = json.loads((ROOT / "ridge-prediction-lock.json").read_text())
    if lock["contains_test_targets"] or lock["test_target_indexed_before_lock"]:
        raise AssertionError("unlabeled prediction lock is marked as contaminated")
    if sha256(ROOT / "ridge-predictions-unlabeled.csv") != lock["csv_sha256"]:
        raise AssertionError("prediction lock CSV hash mismatch")
    if datetime.fromisoformat(lock["timestamp_utc"]) >= datetime.fromisoformat(summary["test_target_read_timestamp_utc"]):
        raise AssertionError("test target timestamp does not follow prediction lock")
    for key, filename in (("coverage", "coverage-full.csv"), ("unlabeled_predictions", "ridge-predictions-unlabeled.csv"), ("prediction_lock", "ridge-prediction-lock.json"), ("rows", "ridge-rows.csv"), ("pairs", "ridge-pairs.csv"), ("formula_summary", "ridge-formula-summary.csv"), ("certificates", "ridge-certificates.csv")):
        if sha256(ROOT / filename) != summary["file_sha256"].get(key):
            raise AssertionError(f"hash mismatch for {filename}")

    with (ROOT / "ridge-rows.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 12374 or len({row["formula"] for row in rows}) != 3386:
        raise AssertionError("row or formula count mismatch")
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        row["index"] = index
        for size in ("20000", "55000"):
            row["poor" + size] = int(row["poor" + size])
            row["sites"] = int(row["sites"])
            row["p" + size] = float(row["p" + size])
            if not close(row["p" + size], row["poor" + size] / row["sites"], 1e-15):
                raise AssertionError("poor fraction mismatch")
        groups[row["formula"]].append(row)
    for size, expected in (("20000", (374, 1367)), ("55000", (105, 256))):
        supported = []
        pair_count = 0
        for formula, members in groups.items():
            low = [r for r in members if 2 * r["poor" + size] < r["sites"]]
            high = [r for r in members if 2 * r["poor" + size] >= r["sites"]]
            if low and high:
                supported.append(formula)
                pair_count += len(low) * len(high)
        if (len(supported), pair_count) != expected:
            raise AssertionError(f"support mismatch at {size}: {(len(supported), pair_count)}")

    with (ROOT / "ridge-predictions-unlabeled.csv").open() as handle:
        predictions = list(csv.DictReader(handle))
    if len(predictions) != len(rows):
        raise AssertionError("prediction lock row count mismatch")
    for row, pred in zip(rows, predictions):
        for field in ("row", "id", "formula", "n_elements", "sites", "poor20000", "poor55000", "composition20000", "structure20000", "composition55000", "structure55000"):
            if field in ("composition20000", "structure20000", "composition55000", "structure55000"):
                if not close(row[field], pred[field], 1e-14):
                    raise AssertionError(f"prediction lock value mismatch at {field}")
            elif field in ("sites", "poor20000", "poor55000", "n_elements", "row", "id"):
                if int(row[field]) != int(pred[field]):
                    raise AssertionError(f"prediction lock identity mismatch at {field}")
            elif row[field] != pred[field]:
                raise AssertionError(f"prediction lock identity mismatch at {field}")
    for size in ("20000", "55000"):
        by_formula = defaultdict(list)
        for row in rows:
            by_formula[row["formula"]].append(float(row["composition" + size]))
        max_spread = max(max(values) - min(values) for values in by_formula.values())
        if max_spread > 1e-12:
            raise AssertionError(f"composition spread is not numerical zero at {size}")

    with (ROOT / "ridge-pairs.csv").open() as handle:
        pairs = list(csv.DictReader(handle))
    formula_pairs = defaultdict(list)
    for pair in pairs:
        size = pair["size"]
        low = rows[int(pair["low_index"])]
        high = rows[int(pair["high_index"])]
        if pair["formula"] != low["formula"] or low["formula"] != high["formula"]:
            raise AssertionError("pair formula mismatch")
        if 2 * low["poor" + size] >= low["sites"] or 2 * high["poor" + size] < high["sites"]:
            raise AssertionError("pair is not low/high at its size")
        reference_gap = float(high["y"]) - float(low["y"])
        graph_gap = float(high["structure" + size]) - float(low["structure" + size])
        composition_gap = float(high["composition" + size]) - float(low["composition" + size])
        if not close(pair["reference_gap"], reference_gap) or not close(pair["graph_gap"], graph_gap) or not close(pair["composition_gap"], composition_gap):
            raise AssertionError("pair gap mismatch")
        if not close(pair["graph_loss"], abs(graph_gap - reference_gap)) or not close(pair["composition_loss"], abs(composition_gap - reference_gap)):
            raise AssertionError("pair loss mismatch")
        formula_pairs[(size, pair["formula"])].append(pair)
    with (ROOT / "ridge-formula-summary.csv").open() as handle:
        formula_summary = list(csv.DictReader(handle))
    if len(formula_summary) != 479:
        raise AssertionError("formula summary row count mismatch")
    for item in formula_summary:
        q = formula_pairs[(item["size"], item["formula"]) ]
        if len(q) != int(item["pairs"]):
            raise AssertionError("formula pair denominator mismatch")
        if not close(item["graph_gap_mae"], mean([float(p["graph_loss"]) for p in q])):
            raise AssertionError("graph formula MAE mismatch")
        if not close(item["composition_gap_mae"], mean([float(p["composition_loss"]) for p in q])):
            raise AssertionError("composition formula MAE mismatch")
        if not close(item["zero_gap_mae"], mean([abs(float(p["reference_gap"])) for p in q])):
            raise AssertionError("zero gap formula MAE mismatch")

    with (ROOT / "ridge-certificates.csv").open() as handle:
        certificates = list(csv.DictReader(handle))
    expected_certificates = []
    for formula, members in groups.items():
        low = [r for r in members if 2 * r["poor20000"] < r["sites"] and 2 * r["poor55000"] < r["sites"]]
        high = [r for r in members if 2 * r["poor20000"] >= r["sites"] and 2 * r["poor55000"] >= r["sites"]]
        for left in low:
            for right in high:
                worst = max(float(left["structure_error20000"]), float(right["structure_error20000"]), float(left["structure_error55000"]), float(right["structure_error55000"]))
                gap = abs(float(right["y"]) - float(left["y"]))
                expected_certificates.append((formula, left["index"], right["index"], worst, gap))
    if len(certificates) != len(expected_certificates):
        raise AssertionError("persistent certificate denominator mismatch")
    cert_map = {(c["formula"], int(c["low_index"]), int(c["high_index"])): c for c in certificates}
    if len(cert_map) != len(certificates):
        raise AssertionError("duplicate certificate key")
    nonempty = strict = 0
    for formula, left, right, worst, gap in expected_certificates:
        c = cert_map[(formula, left, right)]
        if not close(c["worst_structure_error"], worst) or not close(c["gap"], gap):
            raise AssertionError("certificate numeric mismatch")
        nonempty += worst < gap / 2.0
        strict += worst < TAU
    if (nonempty, strict) != (0, 11):
        raise AssertionError(f"certificate counts mismatch: {(nonempty, strict)}")
    if summary["certificates"]["pairs"] != len(certificates) or summary["certificates"]["nonempty_intervals"] != nonempty or summary["certificates"]["strict_tau_010_both_sizes"] != strict:
        raise AssertionError("summary certificate counts mismatch")

    print("OK independent ridge-table audit")
    print(f"rows={len(rows)} formulas={len(groups)} pairs20k={sum(1 for p in pairs if p['size']=='20000')} pairs55k={sum(1 for p in pairs if p['size']=='55000')}")
    print(f"persistent_pairs={len(certificates)} nonempty_intervals={nonempty} strict_tau_010={strict}")
    for size in ("20000", "55000"):
        for model in ("composition", "structure"):
            errors = [abs(float(row[model + "" + size]) - float(row["y"])) for row in rows]
            print(f"{model}{size}_mae={mean(errors):.12f} success={sum(value < TAU for value in errors)}/{len(errors)}")


if __name__ == "__main__":
    main()
