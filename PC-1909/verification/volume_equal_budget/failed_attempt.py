"""Retained first probe. It incorrectly expected every recorded volume to equal Table 1."""

from pathlib import Path


for code, target in (("02", 320.0), ("03", 400.0), ("04", 560.0)):
    path = Path(__file__).resolve().parents[2] / "sources" / "raw" / f"Li1Si1_{code}_summary.txt"
    first = path.read_text(encoding="utf-8").splitlines()[0].split(", ", 8)
    assert float(first[5]) == target, (code, first[5], target)
