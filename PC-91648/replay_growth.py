"""Replay the committed exact baseline without overwriting its output."""
from pathlib import Path
import builtins
import sys

import growth

directory = Path("results/replay")
directory.mkdir(exist_ok=True)


def replay_open(path, *args, **kwargs):
    path = Path(path)
    if path.parent == Path("results") and path.name.startswith("all-"):
        path = directory / path.name
    return builtins.open(path, *args, **kwargs)


growth.open = replay_open
for n in map(int, sys.argv[1:]):
    growth.run(n)
    original = Path(f"results/all-{n}.json").read_bytes()
    replayed = (directory / f"all-{n}.json").read_bytes()
    assert original == replayed, f"baseline changed at n={n}"
    print(f"n={n} exact probability file matches committed baseline", flush=True)
