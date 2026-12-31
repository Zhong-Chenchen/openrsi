"""Create or verify SHA-256 coverage of every source and raw data file."""
import argparse
import hashlib
from pathlib import Path


MANIFEST = Path("results/artifact-manifest.sha256")


def paths():
    extensions = {".py", ".sh", ".cpp", ".npy", ".npz", ".json", ".md"}
    return sorted(p for root in (Path("src"), Path("data")) for p in root.rglob("*")
                  if p.is_file() and not p.is_symlink() and p.suffix in extensions)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.write == args.check:
        parser.error("choose exactly one of --write and --check")
    current = paths()
    if args.write:
        MANIFEST.write_text("".join(f"{digest(p)}  {p.as_posix()}\n" for p in current))
        print("Wrote", len(current), "raw-data and source hashes to", MANIFEST)
    else:
        expected = {}
        for line in MANIFEST.read_text().splitlines():
            value, name = line.split("  ", 1)
            assert name not in expected
            expected[name] = value
        assert set(expected) == {p.as_posix() for p in current}
        for p in current:
            assert digest(p) == expected[p.as_posix()], p
        print("All", len(current), "raw-data and source file hashes verified")


if __name__ == "__main__":
    main()
