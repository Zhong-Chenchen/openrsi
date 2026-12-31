"""Rebuild the RNG, initial states and every original-stage continuation."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment


def lattice(side):
    a = np.sqrt(2/(np.sqrt(3)*0.628))
    x, y = np.meshgrid(np.arange(side), np.arange(side))
    return np.column_stack(((x.ravel()+0.5*(y.ravel()%2))*a,
                            y.ravel()*np.sqrt(3)*a/2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs", type=Path, nargs="+")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    counts = {"runs": 0, "original_stages": 0, "fluid_maps": 0,
              "optimal_implant_assignments": 0}
    for run in args.runs:
        spec = json.loads((run/"spec.json").read_text())
        records = json.loads((run/"complete.json").read_text())["stages"]
        rng = np.random.default_rng(spec["seed"])
        crystal = lattice(spec["side"])
        state = crystal.copy()
        n, pins = spec["n"], spec["pins"]
        box = np.array(spec["box"])
        is_random = spec["protocol"] == "random"
        if is_random:
            fluid = records[0]
            assert fluid["name"] == "fluid"
            assert fluid["seed"] == int(rng.integers(1, 2**63))
            with np.load(run/"fluid.npz") as data:
                assert np.array_equal(data["initial"], state)
                state = data["positions"][-1].copy()
            counts["original_stages"] += 1
            counts["fluid_maps"] += 1
            records = records[1:]
        if pins:
            state = state[rng.permutation(n)]
        assert np.array_equal(state[:pins], np.load(run/"quenched.npy"))
        if is_random and spec.get("initial", "fluid") == "implanted":
            assigned = np.load(run/"implant_sites.npy")
            assert assigned.shape == (pins,) and len(np.unique(assigned)) == pins
            delta = state[:pins, None, :] - crystal[None, :, :]
            delta -= box*np.rint(delta/box)
            cost = np.einsum("ijk,ijk->ij", delta, delta)
            rr, cc = linear_sum_assignment(cost)
            assert np.array_equal(rr, np.arange(pins))
            assert np.array_equal(cc, assigned)
            free = np.ones(n, dtype=bool)
            free[assigned] = False
            state = np.concatenate((state[:pins], crystal[free]))
            counts["optimal_implant_assignments"] += 1
        for rec in records:
            assert rec["seed"] == int(rng.integers(1, 2**63)), (run, rec["name"])
            with np.load(run/(rec["name"]+".npz")) as data:
                assert np.array_equal(state, data["initial"]), (run, rec["name"])
                state = data["positions"][-1].copy()
            counts["original_stages"] += 1
        counts["runs"] += 1
    result = {**counts, "result": "passed"}
    args.out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))
    print("Independent seed, pin selection, assignment and stage-lineage checks passed")


if __name__ == "__main__":
    main()
