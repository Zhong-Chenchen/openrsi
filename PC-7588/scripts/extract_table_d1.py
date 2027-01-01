#!/usr/bin/env python3
"""Extract the velocity columns of Table D1 from arXiv:2509.09665v3.

Requires Poppler's pdftotext. The PDF is verified before it is processed;
the output is generated from its text and contains no bundled table data.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys


PDF_SHA256 = "926182e298a03c158d16b8ec34bb3540c2e262b4ec7053fa5ef8da6f61a70c22"
CAPTION = "Table D1. Summary of the 35 Cepheid host galaxies"
FIELDS = (
    "host",
    "cz_cmb_kms",
    "manticore_vpec_kms",
    "manticore_err_low_kms",
    "manticore_err_high_kms",
    "c15_vpec_kms",
    "c15_err_low_kms",
    "c15_err_high_kms",
)
HOST_ROW = re.compile(
    r"^\s*([A-Z]\d{3,4})\s+[-−]?\d+\s+[-−]?\d+\s+(\d+)"
    r"\s+\d+\.\d+\s*\+\s*\d+\.\d+\s*$"
)


def verified_text(pdf: Path) -> str:
    digest = hashlib.sha256()
    with pdf.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual != PDF_SHA256:
        raise ValueError(f"PDF SHA-256 mismatch: expected {PDF_SHA256}, got {actual}")

    process = subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if process.returncode:
        detail = process.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"pdftotext failed (exit {process.returncode}): {detail}")
    return process.stdout.decode("utf-8")


def read_velocity(fragments: list[str], host: str, column: str) -> tuple[int, int, int]:
    # In this layout most entries read as "-81+99", then "-84". Two
    # entries put the superscript first: "+81", then "25-79". Preserve
    # line boundaries so a negative value is not mistaken for a lower error.
    tokens = [re.sub(r"\s+", "", x).replace("−", "-") for x in fragments if x.strip()]
    if len(tokens) == 2:
        normal = re.fullmatch(r"(-?\d+)\+(\d+)", tokens[0])
        low = re.fullmatch(r"-(\d+)", tokens[1])
        if normal and low:
            return int(normal[1]), int(low[1]), int(normal[2])

        high = re.fullmatch(r"\+(\d+)", tokens[0])
        inverted = re.fullmatch(r"(-?\d+)-(\d+)", tokens[1])
        if high and inverted:
            return int(inverted[1]), int(inverted[2]), int(high[1])

    raise ValueError(f"Unexpected {column} layout for {host}: {tokens!r}")


def extract(text: str) -> list[tuple[object, ...]]:
    pages = [page for page in text.split("\f") if CAPTION in page]
    if len(pages) != 1 or pages[0].count(CAPTION) != 1:
        raise ValueError("Table D1 caption must occur exactly once on one page")
    before_caption = pages[0].split(CAPTION, 1)[0]
    lines = before_caption.splitlines()

    headers = [line for line in lines if "Manticore-Local" in line and "czCMB" in line]
    c15_headers = [line for line in lines if "C15 [" in line]
    if len(headers) != 1 or len(c15_headers) != 1:
        raise ValueError("Could not uniquely locate the Table D1 column headers")
    header = headers[0]
    distance_header = re.search(r"[µμ]host\s*\[mag\]", header)
    if not distance_header:
        raise ValueError("Could not locate the host-distance column")

    # Derive boundaries from the headings instead of joining the lines: the
    # uncertainty superscripts and subscripts occupy their own output rows.
    mant_start = header.index("Manticore-Local")
    c15_start = c15_headers[0].index("C15 [")
    mant_left = (distance_header.end() + mant_start) // 2
    c15_left = (mant_start + len("Manticore-Local") + c15_start) // 2
    if not 0 < mant_left < c15_left:
        raise ValueError("Invalid Table D1 column boundaries")

    grouped: list[tuple[str, int, list[str], list[str]]] = []
    for line in lines:
        match = HOST_ROW.fullmatch(line[:mant_left])
        if match:
            grouped.append((match[1], int(match[2]), [], []))
        if grouped:
            if line[mant_left:c15_left].strip():
                grouped[-1][2].append(line[mant_left:c15_left])
            if line[c15_left:].strip():
                grouped[-1][3].append(line[c15_left:])

    if len(grouped) != 35:
        raise ValueError(f"Expected 35 host rows, found {len(grouped)}")
    if len({group[0] for group in grouped}) != 35:
        raise ValueError("Duplicate host identifiers in Table D1")
    return [
        (host, cz, *read_velocity(manticore, host, "Manticore-Local"),
         *read_velocity(c15, host, "C15"))
        for host, cz, manticore, c15 in grouped
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="unmodified arXiv:2509.09665v3 PDF")
    parser.add_argument("--output", "-o", type=Path, help="CSV path (default: standard output)")
    args = parser.parse_args()
    try:
        if args.output is not None and args.pdf.resolve() == args.output.resolve():
            raise ValueError("The PDF and output paths must differ")
        rows = extract(verified_text(args.pdf))
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
        if args.output is None:
            sys.stdout.write(buffer.getvalue())
        else:
            args.output.write_text(buffer.getvalue(), encoding="utf-8", newline="")
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
