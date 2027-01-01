"""Fetch/check immutable public inputs and compare a run of the original #13890 script."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess

PIN = "ec833355b999802746dd0a14da7a9ca25314a3e7"
BASE = ("https://raw.githubusercontent.com/QingyunQian/OpenProblemHunter/"
        f"{PIN}/problems/materials/PC-001910-matched-coverage")
ARCHIVE = Path(".cache/data/38521619.zip")
ARCHIVE_HASH = "d4c64660e9e1fa45c82bd8868a96ec10162195eed69636445972c05550d8d0d6"
PRIOR = Path(".cache/13890")
INPUTS = {
    "verify.py": "ebd59ee92efeaf88d37fdbeaf26aaf0b187f19e3c68d414fccc912b037317872",
    "check.txt": "36efd31b2b41b984437a1d9577c619f8a8f74aa8e40629b91b6625b9c2013c7b",
    "proof.md": "b63b09007347352073935051e28a58f966c6bf9d455329bc75b384e9e32c62e5",
    "README.md": "e8584053e7b0d5758bcc8bc7ad259e0862bd1eca287c3020cb3dc10c670adfcc",
    "log.md": "3ee0c4e75b3d948fe7ca36a5aff7831b850a1d58f2bb13572ae163e66d2397f8",
}


def check_file(path, expected):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1048576), b""):
            h.update(block)
    if h.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {path} has {h.hexdigest()}")


def retrieve(path, url, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        tmp = path.with_suffix(path.suffix + ".part")
        subprocess.run(["curl", "-q", "-fsSL", "--max-time", "1200", "--retry", "2",
                        "--output", str(tmp), url], check=True)
        check_file(tmp, expected)
        tmp.replace(path)
    check_file(path, expected)
    print(path, expected)


def compare(path):
    reference = (PRIOR / "check.txt").read_text().splitlines()
    actual = path.read_text().splitlines()
    if len(reference) != len(actual):
        raise ValueError(f"Expected {len(reference)} lines, received {len(actual)}")
    for number, (want, got) in enumerate(zip(reference, actual), 1):
        if want.startswith("training-only site threshold "):
            prefix, threshold = got.rsplit(" ", 1)
            delta = abs(float(threshold) - float(want.split()[-1]))
            if prefix != "training-only site threshold" or not delta <= 1e-12:
                raise ValueError(f"Threshold mismatch: {got}")
            print(f"line {number:02}  threshold |delta| = {delta:.10g}")
            continue
        # NumPy 2 includes dtype labels in Python list repr. Compare every printed digit.
        def normalized(s):
            return " ".join(re.sub(r"np\.float64\(([^)]+)\)", r"\1", s).split())
        if normalized(want) != normalized(got):
            raise ValueError(f"Line {number}: {want!r} versus {got!r}")
        print(f"line {number:02}  identical at printed precision  {got.split(' [')[0]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    if args.fetch:
        retrieve(ARCHIVE, "https://ndownloader.figshare.com/files/38521619", ARCHIVE_HASH)
        for filename, digest in INPUTS.items():
            retrieve(PRIOR / filename, f"{BASE}/{filename}", digest)
    if args.compare:
        check_file(PRIOR / "check.txt", INPUTS["check.txt"])
        compare(args.compare)
    if not (args.fetch or args.compare):
        parser.error("select --fetch and/or --compare FILE")
