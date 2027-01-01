#!/usr/bin/env python3
"""Compare complete trajectory arrays and parameters, including the early no-triad pilot."""
import argparse
import json
from pathlib import Path

import numpy as np


def read_run(path):
    with np.load(path, allow_pickle=False) as contents:
        params = json.loads(str(contents["parameters"]))
        arrays = {key: contents[key] for key in contents if key != "parameters"}
    params.pop("output")
    if params["restart"] is not None:
        params["restart"] = Path(params["restart"]).name
    if "triads" not in params:
        # The original pilot predates the optional triad and phase diagnostics.
        if any(key in arrays for key in ("groups", "sign_groups", "sign_times")):
            raise ValueError("unexpected triad fields in legacy data")
        params.update(triads=False, source_sign_every=5, shift=[0., 0., 0.], relative_phase=None)
    required = {"time", "measures", "uk", "duk", "nonlinear", "final_state"}
    for key in ("groups", "sign_groups", "sign_times"):
        if params["triads"]:
            required.add(key)
        elif key in arrays:
            if arrays[key].shape != (0,):
                raise ValueError("unexpected nonempty triad array " + key)
            del arrays[key]
    if set(arrays) != required:
        raise ValueError("unexpected or missing fields " + str(sorted(set(arrays) ^ required)))
    return params, arrays


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("recorded")
    parser.add_argument("replayed")
    parser.add_argument("--rtol", type=float, default=1e-10)
    parser.add_argument("--atol", type=float, default=1e-12)
    args = parser.parse_args()
    original, x = read_run(args.recorded)
    replay, y = read_run(args.replayed)
    if original != replay:
        raise ValueError("simulation parameter mismatch")
    print("Parameters match, triads enabled:", original["triads"])
    for key in sorted(x):
        left, right = x[key], y[key]
        if left.shape != right.shape or left.dtype != right.dtype:
            raise ValueError("shape or dtype mismatch " + key)
        if not np.isfinite(left).all() or not np.isfinite(right).all():
            raise ValueError("nonfinite array " + key)
        err = float(np.max(abs(left - right))) if left.size else 0.
        print(key, "max_abs_difference", format(err, ".8g"))
        if not np.allclose(left, right, rtol=args.rtol, atol=args.atol):
            raise AssertionError("array mismatch " + key)
    print("REPLAY ARRAY COMPARISON PASS")


if __name__=='__main__':
    main()
