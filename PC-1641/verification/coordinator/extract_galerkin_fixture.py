"""Export nine representative saved spectra for portable diagnostic checks."""

from pathlib import Path
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from galerkin_tradeoff import frames


def main():
    payload = {}
    targets = np.array([100.0, 350.0, 600.0])
    for name in ("base", "fine60", "halfdt"):
        folder = ROOT / ".private" / "dns"
        with np.load(folder / f"{name}_diag.npz", allow_pickle=False) as data:
            indices = [np.flatnonzero(np.isclose(data["t"], t, rtol=0, atol=1e-10)).item()
                       for t in targets]
            for key in ("M", "q", "nu", "alpha", "kmin", "kmax", "dt", "seed", "cutoffs"):
                payload[f"{name}_{key}"] = data[key]
            for key in ("t", "table", "pair", "extra"):
                payload[f"{name}_{key}"] = data[key][indices]
        selected = []
        for index, frame in enumerate(frames(folder / f"{name}.npz")):
            if index in indices:
                selected.append(frame.copy())
            if index == indices[-1]:
                break
        if len(selected) != len(indices):
            raise ValueError(f"Missing a requested frame in {name}")
        payload[f"{name}_w"] = np.stack(selected)
        payload[f"{name}_source_indices"] = np.asarray(indices)
    destination = ROOT / "results" / "galerkin_snapshot_fixture.npz"
    np.savez_compressed(destination, **payload)
    print(f"wrote {destination.relative_to(ROOT)} with three frames per run")


if __name__ == "__main__":
    main()
