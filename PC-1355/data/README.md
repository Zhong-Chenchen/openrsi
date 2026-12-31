# Simulation data

All files in this directory were generated locally from the recorded seeds;
they are not third-party trajectories. `probe-*` and `implant-probe` are
short exploratory runs. The main study contains:

| prefix | N | pin maps | preparation |
|---|---:|---|---|
| `small-cp` | 1,024 | 135530–135532 | commensurate lattice |
| `small-rp` | 1,024 | 135530–135532 | fluid pins, implanted mobile lattice |
| `base-cp` | 4,356 | 135510–135511 | commensurate lattice |
| `base-rp` | 4,356 | 135510–135511 | fluid pins and fluid-cooled mobiles |
| `matched-rp` | 4,356 | 135510–135511 | identical `base-rp` pins, implanted mobiles |
| `large-cp` | 9,216 | 135530–135532 | commensurate lattice |
| `large-rp` | 9,216 | 135530–135532 | fluid pins, implanted mobile lattice |

The small and large labels reuse numerical seed values; cross-size samples
are not asserted independent or naturally paired. Each folder has `spec.json`,
`complete.json`, `quenched.npy` and one `.npz` per recorded stage. The `.npz`
keys are `initial` (N×2 initial positions), `positions` (frames×N×2), `box`
(2), and `pins` (scalar). All coordinates use σ=1 and the first `pins`
particles are fixed in that stage. For the RP fluid stage `pins=0`; pin
positions are selected afterward. `implant_sites.npy` records ideal sites
assigned to pins for the implanted path.

`high_warmup.npz`, `high.npz`, `high-record.json` occur only where the high
stage was run. `age.npz` and `age-record.json` exist for `base-cp-135510`,
`base-cp-135511`, `matched-rp-135510` and `matched-rp-135511`. Each aging
record has 40,000 sweeps, 20 frames, the extension RNG seed, the source hash,
the data hash, attempted and accepted moves, and an energy reconciliation.
The scripts check source-state continuity. Other fields and stage temperatures
are defined in [methods.md](../methods.md); commands and version information
are in [log.md](../log.md). The 2026-12-31 scripts have been retained, including
the original pre-implant simulator. Not every attempted state or individual MC
proposal is stored: only the indicated frames and stage initial conditions are
saved.
