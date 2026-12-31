#!/usr/bin/env python3
"""Compare the phone workbook with retained city aggregates and an optional journal copy."""

import argparse
import csv
from decimal import Decimal
import hashlib
import io
from pathlib import Path
import tarfile

import openpyxl


ARCHIVE = Path(".cache/literature/mobile-src.tar.gz")
WITNESS = Path("results/calibration_audit_terra_witness.csv")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal", type=Path, help="Optional journal supplementary XLSX")
    args = parser.parse_args()

    with tarfile.open(ARCHIVE) as archive:
        extracted = archive.extractfile("data-scaling.xlsx")
        assert extracted is not None
        workbook_bytes = extracted.read()
    digest = hashlib.sha256(workbook_bytes).hexdigest()
    assert digest == "947dd17948360bb6977fa0a7333c073f11cd50300acbd7f1b8c47c7d8bea9c50"
    print("arXiv workbook SHA-256:", digest)
    if args.journal is not None:
        journal_bytes = args.journal.read_bytes()
        assert journal_bytes == workbook_bytes
        print("Journal and arXiv workbook bytes match:", True)

    book = openpyxl.load_workbook(io.BytesIO(workbook_bytes), read_only=True, data_only=True)
    try:
        values = book["Completo"].iter_rows(max_row=101, values_only=True)
        header = next(values)
        source = [dict(zip(header, row)) for row in values]
    finally:
        book.close()
    assert len(source) == 100
    by_code = {int(row["Code"]): row for row in source}
    assert len(by_code) == 100
    with WITNESS.open(encoding="utf-8", newline="") as handle:
        rows = [
            row for row in csv.DictReader(handle)
            if row["control_year"] == row["graph_year"] == "2010"
        ]
    assert len(rows) == len({row["code"] for row in rows}) == 99
    for row in rows:
        original = by_code[int(row["code"])]
        assert row["city"] == original["City"]
        assert int(row["u"]) == original["Users"] == original["N"]
        assert int(row["n_control"]) == original["Population 2010"]
        assert Decimal(row["w"]) == Decimal(str(original["K"]))
        assert original["Detected Users"] > original["Users"]
    assert set(by_code) - {int(row["code"]) for row in rows} == {2303501}
    print("All 99 codes, names, Users, K and 2010 population match.")
    print("Workbook N equals Users, and Detected Users exceeds Users, in all 99 cities.")
    print("The workbook values alone do not establish field inclusion rules.")
    if args.journal is not None:
        print("Journal and arXiv copies contain the same underlying source data.")
    else:
        print("No journal workbook was supplied for the byte comparison.")


if __name__ == "__main__":
    main()
