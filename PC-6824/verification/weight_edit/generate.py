"""Label-blind check of the H intervention by editing actual first-layer weights."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from alignn_model import ALIGNN, cgcnn_table
from crystal_graph import CrystalGraphs
from train import batches


CACHE = ROOT / "local/oqmd"
RUNS = ("80", "803", "8036")
OUTPUT = ROOT / "local/weight-edit"
TABLE = ROOT / "local/web/jarvis.whl"


def forward_batches(graphs, indices, limit):
    packed = []
    for start in range(0, len(indices), 16):
        items = (graphs[i] for i in indices[start:start + 16])
        packed.extend(batches(items, limit))
    return packed


@torch.inference_mode()
def worker(task):
    size, indices, source = task
    torch.set_num_threads(1)
    folder = ROOT / "local/experiments" / ("ref-" + size)
    weights = folder / "latest.pt"
    expected = json.loads((ROOT / "results/frozen/manifest.json").read_text())
    assert sha256(weights.read_bytes()).hexdigest() == expected["checkpoints"][size]
    checkpoint = torch.load(weights, weights_only=True, map_location="cpu")
    model = ALIGNN()
    model.load_state_dict(checkpoint["model"])
    model.eval()
    limit = checkpoint["config"]["max_pairs"]
    table = cgcnn_table(TABLE)
    graphs = CrystalGraphs(CACHE)
    with np.load(folder / "probes.npz", allow_pickle=False) as old:
        parts = {g: forward_batches(graphs, old[g + "_rows"], limit) for g in ("h", "id")}

    def predict(group):
        return torch.cat([model(batch, table) for batch in parts[group]]).numpy()

    layer = model.atom_embedding.layer[0]
    original = layer.weight.detach().clone()
    # Work with the true parameters used on every atom, without a hook.
    # The two unsupported columns vanish identically on every source row.
    absent = torch.tensor([19, 36])
    assert not table[source][:, absent].any() and (table[1, absent] == 1).all()
    pre = table.double() @ original.double().T + layer.bias.double()
    desired = torch.cat([pre[source], pre[source].mean(0, keepdim=True)])
    started = time.monotonic()
    for index in indices:
        destination = OUTPUT / f"{size}-{index}.npz"
        if destination.exists():
            continue
        layer.weight.copy_(original)
        if index >= 0:
            addition = (desired[index] - pre[1]) / 2
            layer.weight[:, absent] = (original[:, absent].double() + addition[:, None]).float()
        current = table.double() @ layer.weight.double().T + layer.bias.double()
        assert torch.equal(current[source], pre[source])
        target = pre[1] if index < 0 else desired[index]
        delta = float((current[1] - target).abs().max())
        assert delta < 1e-6
        h_pred, id_pred = predict("h"), predict("id")
        assert h_pred.shape == id_pred.shape == (256,)
        assert np.isfinite(h_pred).all() and np.isfinite(id_pred).all()
        with destination.with_suffix(".tmp").open("wb") as stream:
            np.savez(stream, h=h_pred, id=id_pred, gap=delta)
        destination.with_suffix(".tmp").replace(destination)
        print(size, index, f"{time.monotonic() - started:.1f}s", flush=True)


def main():
    ap = ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    torch.set_num_threads(1)
    OUTPUT.mkdir(exist_ok=True)
    source = json.loads((ROOT / "results/population.json").read_text())["source_elements"]
    assert len(source) == len(set(source)) == 85 and 1 not in source
    # Interleave runs so every worker can contribute to all three sizes.
    tasks = [(size, range(start - 1, len(source) + 1, args.workers), source)
             for size in RUNS for start in range(args.workers)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(worker, tasks))
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    matrices = {"names": np.array([f"Z{i}" for i in source] + ["source_mean"])}
    for size in RUNS:
        records = []
        for index in range(-1, len(source) + 1):
            with np.load(OUTPUT / f"{size}-{index}.npz", allow_pickle=False) as item:
                records.append((item["h"], item["id"], item["gap"]))
        h, control, gaps = map(np.stack, zip(*records))
        with np.load(ROOT / f"local/experiments/ref-{size}/probes.npz", allow_pickle=False) as old:
            for split, value in (("h", h), ("id", control)):
                ids_key = split + "_ids"
                these = ids[old[split + "_rows"]]
                np.testing.assert_array_equal(matrices.setdefault(ids_key, these), these)
                np.testing.assert_allclose(value[0], old[split + "_pred"], atol=1e-5, rtol=1e-5)
                matrices[size + "_" + split] = value
        assert np.array_equal(control, np.broadcast_to(control[0], control.shape))
        matrices[size + "_gaps"] = gaps
        print(size, "max H preactivation error", gaps.max(), "all ID predictions exact")
    result = OUTPUT / "weights.npz"
    with result.with_suffix(".tmp").open("wb") as stream:
        np.savez_compressed(stream, **matrices)
    result.with_suffix(".tmp").replace(result)
    print("PASS sealed weight matrices", sha256(result.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
