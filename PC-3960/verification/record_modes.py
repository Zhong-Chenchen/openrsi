"""Optional observation of the six forced modes and the twelve transverse partners.

The original solvers call measure() exactly once per saved time. Copying these
coefficients there leaves the initial conditions, integrator and diagnostics intact.
"""
from importlib import import_module
from pathlib import Path
import sys

import numpy as np


def wavevectors(kf):
    axes = np.eye(3, dtype=int)
    forced = kf * np.vstack((axes, -axes))
    partners = [target - p for target in axes for p in forced if target @ p == 0]
    return np.vstack((forced, partners))


def main():
    output = Path(sys.argv[1])
    solver = Path(sys.argv[2])
    if solver.as_posix() not in ("dns/solver_v1.py", "dns/solver_v2.py", "dns/solver.py"):
        raise ValueError("unknown archived solver")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    module = import_module("dns." + solver.stem)
    samples = []
    vectors = wavevectors(int(sys.argv[sys.argv.index("--kf") + 1]))

    class ObservedNSE(module.NSE):
        def measure(self, state):
            indices = tuple((vectors % self.n).T)
            samples.append(state[(slice(None),) + indices].T.copy())
            return super().measure(state)

    # Each invocation is its own process. Use the archived CLI for every option,
    # including grid embedding and the parent of each restarted run.
    module.NSE = ObservedNSE
    sys.argv = sys.argv[2:]
    module.main()
    trajectory = Path(sys.argv[sys.argv.index("--output") + 1])
    with np.load(trajectory, allow_pickle=False) as run:
        times = run["time"]
        assert len(samples) == len(times)
        last = run["final_state"]
        assert np.array_equal(samples[-1], last[(slice(None),) + tuple(vectors.T)].T)
    with output.open("xb") as stream:
        np.savez_compressed(stream, time=times, vectors=vectors, coefficients=np.stack(samples))
    print("Saved transverse partners and forced velocities", output, len(samples))


if __name__ == "__main__":
    main()
