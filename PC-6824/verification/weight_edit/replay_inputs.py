"""Run the edited networks offline, using the committed inference tensors and coordinates."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from alignn_model import ALIGNN
from crystal_graph import CrystalGraphs
from train import predict

SIZES = ("80", "803", "8036")
H_COUNT = 13863


def unpack(directory):
    path = HERE / "inference.npz"
    assert sha256(path.read_bytes()).hexdigest() == (HERE / "inference.sha256").read_text().split()[0]
    fits = {}
    with np.load(path, allow_pickle=False) as pack:
        for name in ("z", "frac", "cell", "ptr"):
            np.save(directory / (name + ".npy"), pack[name], allow_pickle=False)
        table = torch.from_numpy(pack["table"])
        ids = pack["entry_id"]
        for size in SIZES:
            model = ALIGNN()
            state = {key: torch.from_numpy(pack[size + "/" + key]) for key in model.state_dict()}
            model.load_state_dict(state, strict=True)
            layer = model.atom_embedding.layer[0]
            fits[size] = (model.eval(), layer.weight.detach().clone(), int(pack[size + "/max_pairs"]))
    reference = {}
    with np.load(HERE / "weights.npz", allow_pickle=False) as probe:
        np.testing.assert_array_equal(ids[:256], probe["h_ids"])
        np.testing.assert_array_equal(ids[H_COUNT:], probe["id_ids"])
        source = json.loads((ROOT / "results/population.json").read_text())["source_elements"]
        assert probe["names"].tolist() == [f"Z{i}" for i in source] + ["source_mean"]
        for size in SIZES:
            for group in ("id", "h"):
                reference[size, group] = probe[size + "_" + group]
    with np.load(HERE / "mean.npz", allow_pickle=False) as complete:
        np.testing.assert_array_equal(ids[:H_COUNT], complete["entry_id"])
        for size in SIZES:
            reference[size, "mean"] = complete[size]
    graphs = CrystalGraphs(directory)
    assert len(graphs) == len(ids) == len(set(ids)) == H_COUNT + 256
    contains_h = np.logical_or.reduceat(graphs.z == 1, graphs.ptr[:-1])
    np.testing.assert_array_equal(contains_h, np.arange(len(ids)) < H_COUNT)
    return graphs, table, source, fits, reference


@torch.inference_mode()
def replay(job):
    size, group, variant, start, count = job
    model, original, limit = fits[size]
    layer = model.atom_embedding.layer[0]
    layer.weight.copy_(original)
    if variant:
        base = table.double() @ original.double().T + layer.bias.double()
        target = base[source].mean(0) if variant == 86 else base[source[variant - 1]]
        for column in (19, 36):
            layer.weight[:, column] = (original[:, column].double() + (target - base[1]) / 2).float()
        after = table.double() @ layer.weight.double().T + layer.bias.double()
        torch.testing.assert_close(after[source], base[source], rtol=0, atol=0)
        torch.testing.assert_close(after[1], target, rtol=0, atol=1e-6)
    offset = H_COUNT if group == "id" else 0
    rows = range(offset + start, offset + start + count)
    values = predict(model, table, graphs, rows, limit)
    expected = reference[size, group]
    if group != "mean":
        expected = expected[variant]
    expected = expected[start:start + count]
    np.testing.assert_allclose(values, expected, rtol=0, atol=1e-5)
    return count, np.count_nonzero(values != expected), float(np.max(abs(values - expected)))


def jobs(mode):
    for size in SIZES:
        if mode == "quick":
            for group in ("h", "id"):
                for variant in (0, 86):
                    yield size, group, variant, 0, 16
            yield size, "mean", 86, 256, 16
        if mode == "mean":
            for start in range(0, H_COUNT, 256):
                yield size, "mean", 86, start, min(256, H_COUNT - start)
        if mode == "variants":
            for variant in range(87):
                for group in ("h", "id"):
                    yield size, group, variant, 0, 256


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("quick", "mean", "variants"), default="quick")
    parser.add_argument("--workers", default=1, type=int)
    args = parser.parse_args()
    torch.set_num_threads(1)
    with TemporaryDirectory() as temporary:
        graphs, table, source, fits, reference = unpack(Path(temporary))
        if args.workers == 1:
            checks = list(map(replay, jobs(args.mode)))
        else:
            # Fork shares the immutable geometry and checkpoints across CPU workers.
            with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context("fork")) as pool:
                checks = list(pool.map(replay, jobs(args.mode)))
        total = sum(row[0] for row in checks)
        assert total == {"quick": 240, "mean": 41589, "variants": 133632}[args.mode]
        print("PASS", args.mode, total, "network outputs,", sum(row[1] for row in checks),
              "differ at float32 precision, maximum error", max(row[2] for row in checks))
