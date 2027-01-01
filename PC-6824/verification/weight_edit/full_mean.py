"""Extend the source-mean weight edit to all H entries without reading energies."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import torch

from generate import CACHE, ROOT, RUNS, TABLE
from alignn_model import ALIGNN, cgcnn_table
from crystal_graph import CrystalGraphs
from train import predict


HERE = Path(__file__).resolve().parent
DEST = ROOT / "local/weight-mean"
FROZEN = ROOT / "results/frozen"


def identifiers(name):
    with (FROZEN / name).open(newline="") as stream:
        return [int(row["entry_id"]) for row in csv.DictReader(stream)]


@torch.inference_mode()
def execute(task):
    size, indices, rows = task
    torch.set_num_threads(1)
    path = ROOT / f"local/experiments/ref-{size}/latest.pt"
    expected = json.loads((FROZEN / "manifest.json").read_text())["checkpoints"][size]
    assert sha256(path.read_bytes()).hexdigest() == expected
    state = torch.load(path, weights_only=True, map_location="cpu")
    model = ALIGNN()
    model.load_state_dict(state["model"])
    model.eval()
    groups = json.loads((ROOT / "results/population.json").read_text())["source_elements"]
    table = cgcnn_table(TABLE)
    graphs = CrystalGraphs(CACHE)
    layer = model.atom_embedding.layer[0]
    original = layer.weight.double()
    pre = table.double() @ original.T + layer.bias.double()
    difference = pre[groups].mean(0) - pre[1]
    for column in (19, 36):
        layer.weight[:, column] = (original[:, column] + difference / 2).float()
    updated = table.double() @ layer.weight.double().T + layer.bias.double()
    assert torch.equal(updated[groups], pre[groups])
    assert float((updated[1] - pre[groups].mean(0)).abs().max()) < 1e-6
    for block in indices:
        chunk = rows[block * 256:(block + 1) * 256]
        file = DEST / f"{size}-{block}.npz"
        if not file.exists():
            values = predict(model, table, graphs, chunk, state["config"]["max_pairs"])
            assert len(values) == len(chunk) and np.isfinite(values).all()
            with file.with_suffix(".tmp").open("wb") as out:
                np.savez(out, rows=chunk, prediction=values, checkpoint=expected)
            file.with_suffix(".tmp").replace(file)
        with np.load(file, allow_pickle=False) as saved:
            np.testing.assert_array_equal(chunk, saved["rows"])
            assert str(saved["checkpoint"]) == expected
        print("complete", size, block, len(chunk), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    probe = identifiers("probe.csv")
    complete = identifiers("all.csv")
    first = set(probe)
    order = probe + [i for i in complete if i not in first]
    assert len(first) == 256 and len(set(order)) == len(order) == 13863
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    rows = np.flatnonzero(np.load(CACHE / "has_h.npy", mmap_mode="r"))
    index = {int(ids[i]): i for i in rows}
    assert set(index) == set(order)
    rows = np.array([index[i] for i in order])
    blocks = (len(rows) + 255) // 256
    jobs = [(size, range(j, blocks, args.workers), rows)
            for size in RUNS for j in range(args.workers)]
    with ProcessPoolExecutor(args.workers) as pool:
        list(pool.map(execute, jobs))
    result = {"entry_id": np.array(order)}
    with np.load(HERE / "weights.npz", allow_pickle=False) as checked:
        assert checked["names"][-1] == "source_mean"
        for size in RUNS:
            pieces = []
            for block in range(blocks):
                with np.load(DEST / f"{size}-{block}.npz", allow_pickle=False) as data:
                    pieces.append(data["prediction"])
            result[size] = np.concatenate(pieces)
            np.testing.assert_array_equal(result[size][:256], checked[size + "_h"][-1])
    output = DEST / "mean.npz"
    with output.with_suffix(".tmp").open("wb") as stream:
        np.savez_compressed(stream, **result)
    output.with_suffix(".tmp").replace(output)
    print("PASS 41589 predictions and 768 exact probe overlaps", sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
