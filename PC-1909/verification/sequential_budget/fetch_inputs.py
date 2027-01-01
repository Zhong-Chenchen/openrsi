#!/usr/bin/env python3
"""Fetch and verify the public summary inputs required by verify.py."""

import hashlib
import urllib.request

from verify import EXPECTED_HASHES, RAW


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for filename, expected in EXPECTED_HASHES.items():
        path = RAW / filename
        if path.exists():
            data = path.read_bytes()
        else:
            batch = filename.removesuffix("_summary.txt")
            url = f"https://storage.googleapis.com/gresearch/crystal-relaxations/{batch}/summary.txt"
            request = urllib.request.Request(url, headers={"User-Agent": "PC-1909-reproduction/1.0"})
            with urllib.request.urlopen(request, timeout=120) as response:
                data = response.read()
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            raise ValueError(f"SHA256 mismatch for {filename}: {actual}")
        if not path.exists():
            path.write_bytes(data)
        print(f"{filename} {actual} OK")


if __name__ == "__main__":
    main()
