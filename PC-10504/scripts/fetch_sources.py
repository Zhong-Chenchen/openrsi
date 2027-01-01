#!/usr/bin/env python3
"""Download and verify the public source PDFs used by this submission.

Run from the PC-10504 directory.  Existing files are never silently accepted:
their SHA-256 is checked against the table below.  This helper is independent
of the coordinator's research snapshot and writes only to sources/.
"""
from __future__ import annotations
import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "sources"
FILES = {
    "codata2022.pdf": ("https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf", "b60ec7272ba990a2975277b9d9109d4e6f372874d1872bae5e43e39b6716372f"),
    "2302.07537.pdf": ("https://arxiv.org/pdf/2302.07537", "7d74766c13def6c309acc35df753d789aac355eb3d377d0ef411214a7af74a20"),
    "2602.14980.pdf": ("https://arxiv.org/pdf/2602.14980", "758181d221327797c87758f17cabfece0632a9f0394138da0c9ebac10d4b25f4"),
    "2604.26401.pdf": ("https://arxiv.org/pdf/2604.26401", "79b0e291be20049b5df9bf895722c6b39a4c2e68e5e17bc86669de5a6e0ebe7e"),
    "2111.08554.pdf": ("https://arxiv.org/pdf/2111.08554", "144185488657ca5e27d19bdd0b6f2dfcc4624a03fb146c290393f5a7203d36c9"),
    "1607.03165.pdf": ("https://arxiv.org/pdf/1607.03165", "98b2e00b2ce92a451aaccb2c730e897d2ed0d042879f1ed8d97bac5d73187128"),
}

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):
            h.update(block)
    return h.hexdigest()

def main() -> int:
    DEST.mkdir(exist_ok=True)
    failures=[]
    for name,(url,want) in FILES.items():
        p=DEST/name
        try:
            if not p.exists():
                with urllib.request.urlopen(url, timeout=60) as r:
                    p.write_bytes(r.read())
            got=sha(p)
            if got != want:
                failures.append(f"{name}: expected {want}, got {got}")
                print(f"FAIL {name} {url} sha256={got}")
            else:
                print(f"PASS {name} {url} sha256={got}")
        except Exception as exc:
            failures.append(f"{name}: {type(exc).__name__}: {exc}")
            print(f"FAIL {name} {url} {type(exc).__name__}: {exc}")
    if failures:
        print("Failures:")
        print("\n".join(failures))
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
