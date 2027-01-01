"""Repeat the two fixed MP training sizes for the new, prespecified random seeds."""
import argparse
import contextlib
import hashlib
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch

from fit_inputs import training_labels
from graphs import Graphs
from learn import SIZES, fingerprint, fit, prepare

DEST = Path("evidence/fresh-seeds")
SEEDS = range(1913, 1919)


def train_seed(seed):
    # Linux fork shares the read-only packed graph pages across workers.
    for size in SIZES:
        tag = f"M5-{size}-{seed}"
        path = DEST / (tag + ".npz")
        digest = hashlib.sha256(f"{signature} {tag}".encode()).hexdigest()
        if path.exists():
            with np.load(path, allow_pickle=False) as old:
                assert str(old["digest"]) == digest
                np.testing.assert_array_equal(old["rows"], test_rows)
            continue
        with path.with_suffix(".txt").open("w") as stream, contextlib.redirect_stdout(stream):
            print(tag, digest, torch.__version__, np.__version__, flush=True)
            pred, state = fit(features, labels[:size], size, test_indices, seed)
            assert len(pred) == len(test_rows) == 3265 and np.isfinite(pred).all()
            tmp = path.with_suffix(".tmp")
            with tmp.open("wb") as out:
                np.savez_compressed(out, digest=digest, rows=test_rows, pred=pred, **state)
            tmp.replace(path)
            print("PASS", hashlib.sha256(path.read_bytes()).hexdigest())
        print(tag, "complete", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=6)
    args = cli.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    DEST.mkdir(exist_ok=True)
    graph = Graphs.load("M")
    train_rows, test_rows, target = training_labels(graph, "M", 5)
    features = prepare(graph, np.r_[train_rows, test_rows], False)
    test_indices = np.arange(len(train_rows), len(train_rows) + len(test_rows))
    signature = fingerprint(features, train_rows, test_rows, target)
    labels = torch.tensor(target, dtype=torch.float32)
    print("M5", signature, features.features.shape, flush=True)
    del graph
    with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context("fork")) as pool:
        list(pool.map(train_seed, SEEDS))
    print("PASS 12 fits", flush=True)
