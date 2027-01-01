"""Export model tensors and inference geometry from the three original local fits."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import torch

from generate import CACHE, ROOT, RUNS, TABLE, cgcnn_table

HERE = Path(__file__).resolve().parent
FROZEN = ROOT / "results/frozen"


def identifiers(table):
    with (FROZEN / table).open(newline="") as stream:
        return [int(row["entry_id"]) for row in csv.DictReader(stream)]


def main():
    h_ids = identifiers("probe.csv")
    id_ids = identifiers("id.csv")
    probe = set(h_ids)
    h_ids.extend(i for i in identifiers("all.csv") if i not in probe)
    ordered = h_ids + id_ids
    assert len(h_ids) == 13863 and len(set(ordered)) == len(ordered) == 14119
    manifest = json.loads((FROZEN / "manifest.json").read_text())
    assert json.loads((CACHE / "manifest.json").read_text()) == json.loads(
        (ROOT / "results/population.json").read_text()
    )

    def read(name):
        return np.load(CACHE / (name + ".npy"), mmap_mode="r", allow_pickle=False)

    ids = read("ids")
    lookup = {i: pos for pos, i in enumerate(ids)}
    rows = np.array([lookup[i] for i in ordered])
    np.testing.assert_array_equal(read("has_h")[rows], np.arange(len(rows)) < len(h_ids))
    ptr = read("ptr")
    atoms = np.concatenate([np.arange(ptr[i], ptr[i + 1]) for i in rows])
    arrays = dict(entry_id=ids[rows], z=read("z")[atoms], frac=read("frac")[atoms],
                  cell=read("cell")[rows], ptr=np.r_[0, np.cumsum(np.diff(ptr)[rows])],
                  table=cgcnn_table(TABLE).numpy())
    with ZipFile(TABLE) as wheel:
        notice = wheel.read("jarvis_tools-2024.4.20.dist-info/LICENSE.rst")
        (HERE / "JARVIS-LICENSE.rst").write_bytes(notice)
    for size in RUNS:
        run = ROOT / "local/experiments" / ("ref-" + size)
        path = run / "latest.pt"
        assert sha256(path.read_bytes()).hexdigest() == manifest["checkpoints"][size]
        state = torch.load(path, weights_only=True, map_location="cpu")
        with np.load(run / "probes.npz", allow_pickle=False) as probes:
            np.testing.assert_array_equal(probes["h_rows"], rows[:256])
            np.testing.assert_array_equal(probes["id_rows"], rows[-256:])
        arrays[size + "/max_pairs"] = state["config"]["max_pairs"]
        for key, weight in state["model"].items():
            arrays[size + "/" + key] = weight.numpy()
        print(size, len(state["model"]), "tensors", state["config"]["max_pairs"], "max pairs")
    out = HERE / "inference.npz"
    with out.with_suffix(".tmp").open("wb") as stream:
        np.savez_compressed(stream, **arrays)
    out.with_suffix(".tmp").replace(out)
    digest = sha256(out.read_bytes()).hexdigest()
    (HERE / "inference.sha256").write_text(digest + "  inference.npz\n")
    print(len(ordered), "structures", len(atoms), "atoms", out.stat().st_size, "bytes", digest)


if __name__ == "__main__":
    main()
