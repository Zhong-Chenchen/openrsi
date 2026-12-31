#!/usr/bin/env python3
"""Download TLC Parquet files in verified, resumable byte ranges.

Every completed range is checked against the server's Content-Range header.
Failed attempts are retained under .cache/tlc_ranges, and the assembled file
is validated with PyArrow before it becomes available to analyses.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq

BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def run_curl(args: list[str], ledger) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(["curl", "-q", "-sS", "-L", "--fail",
                             "--connect-timeout", "12", "--max-time", "75", *args],
                            text=True, capture_output=True)
    entry = {"time": now(), "args": args, "exit_code": result.returncode,
             "stderr": result.stderr.strip(), "stdout": result.stdout.strip()}
    ledger.write(json.dumps(entry) + "\n")
    ledger.flush()
    return result


def fetch(year: int, month: int, cache: Path, part_bytes: int) -> dict:
    filename = f"yellow_tripdata_{year}-{month:02d}.parquet"
    url = f"{BASE_URL}/{filename}"
    parts_dir = cache / "tlc_ranges" / filename.removesuffix(".parquet")
    parts_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = parts_dir / "requests.jsonl"
    with ledger_path.open("a", encoding="utf-8") as ledger:
        head = run_curl(["-I", url], ledger)
        if head.returncode:
            raise RuntimeError(f"HEAD failed for {url}, see {ledger_path}")
        matches = re.findall(r"(?im)^content-length:\s*(\d+)\s*$", head.stdout)
        if not matches:
            raise RuntimeError(f"no Content-Length for {url}")
        size = int(matches[-1])
        target = cache / filename
        if target.exists() and target.stat().st_size == size:
            pq.ParquetFile(target).metadata
        else:
            for start in range(0, size, part_bytes):
                end = min(start + part_bytes, size) - 1
                part = parts_dir / f"{start:012d}-{end:012d}.part"
                if part.exists() and part.stat().st_size == end - start + 1:
                    continue
                success = False
                for attempt in range(3):
                    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
                    temporary = parts_dir / f"{part.name}.{stamp}.attempt"
                    headers = parts_dir / f"{part.name}.{stamp}.headers"
                    result = run_curl(["-H", "Accept-Encoding: identity", "--range", f"{start}-{end}",
                                       "-D", str(headers), "-o", str(temporary), url], ledger)
                    header_text = headers.read_text(errors="replace") if headers.exists() else ""
                    ranges = re.findall(r"(?im)^content-range:\s*bytes\s+(\d+)-(\d+)/(\d+)\s*$", header_text)
                    expected = (str(start), str(end), str(size))
                    if (result.returncode == 0 and temporary.exists()
                            and temporary.stat().st_size == end - start + 1
                            and ranges and ranges[-1] == expected):
                        temporary.rename(part)
                        success = True
                        break
                    print(f"{filename} range {start}-{end} attempt {attempt + 1} failed", flush=True)
                    time.sleep(attempt + 1)
                if not success:
                    raise RuntimeError(f"range {start}-{end} failed, see {ledger_path}")
                print(f"{filename} verified through {end + 1}/{size} bytes", flush=True)
            assembled = parts_dir / f"{filename}.assembled"
            with assembled.open("wb") as out:
                for start in range(0, size, part_bytes):
                    end = min(start + part_bytes, size) - 1
                    part = parts_dir / f"{start:012d}-{end:012d}.part"
                    with part.open("rb") as source:
                        while block := source.read(1024 * 1024):
                            out.write(block)
            if assembled.stat().st_size != size:
                raise RuntimeError(f"assembled size mismatch for {filename}")
            pq.ParquetFile(assembled).metadata
            # Preserve a previous incomplete target as evidence.
            if target.exists():
                old = parts_dir / f"previous-target-{int(time.time())}.incomplete"
                target.rename(old)
            assembled.rename(target)
        digest = hashlib.sha256()
        with target.open("rb") as source:
            while block := source.read(1024 * 1024):
                digest.update(block)
        metadata = pq.ParquetFile(target).metadata
        record = {"year": year, "month": month, "url": url, "path": str(target),
                  "bytes": size, "sha256": digest.hexdigest(),
                  "rows": metadata.num_rows, "checked_utc": now(), "ledger": str(ledger_path)}
        ledger.write(json.dumps({"completed": record}) + "\n")
        print(json.dumps(record, sort_keys=True), flush=True)
        return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=int, nargs="+", required=True)
    parser.add_argument("--month", type=int, required=True)
    parser.add_argument("--cache", type=Path, default=Path(".cache"))
    parser.add_argument("--part-bytes", type=int, default=5_000_000)
    args = parser.parse_args()
    failures = []
    for year in args.years:
        try:
            fetch(year, args.month, args.cache, args.part_bytes)
        except Exception as exc:
            failures.append({"year": year, "month": args.month, "error": str(exc), "time": now()})
            print(json.dumps(failures[-1]), file=sys.stderr, flush=True)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
