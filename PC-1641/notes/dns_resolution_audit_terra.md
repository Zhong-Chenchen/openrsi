# DNS resolution audit

The audit covers the source definitions in `src/dns_states.py`, `src/budgets.py`, and `src/block_stats.py`, the block summaries, and the DNS run metadata. The block summaries use the interval `t=100..600`, which is 500 time units. Their `value`, `I`, `D`, `Pi`, and `Pi_solver` columns follow `block_stats.py`. The block closure is `endpoint + Pi_solver - I - D`. `Pi` uses the full nonlinear output and `Pi_solver` uses the Galerkin projection. `SE50` is the sample standard error over ten 50-unit blocks. The CSV files contain twenty 25-unit blocks.

The main session generated `results/blocks_fine60.*` and `results/blocks_halfdt.*` during 03:24--03:30 UTC. The child audit only read the resulting files and did not start a computation, use the network, use Git, or edit source files.

## Run metadata and global quartic diagnostics

| run | trajectory M/dt/seed | trajectory grid / budget pad | snapshot interval | mean M | mean Z4 | flatness | A | D0 | full drift mean / max abs | solver drift mean / max abs | Z4 endpoint | Z4 closure |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 40 / 0.01 / 164101 | 125 / 216 | 0.50 | 6.293999 | 127.070867 | 3.207692 | 75.527987 | 77.234429 | -1.19e-16 / 1.11e-13 | 0.389278 / 2.96506 | 0.006711 | 1.323875 |
| fine60 | 60 / 0.01 / 164101 | 192 / 320 | 0.50 | 6.236726 | 122.967315 | 3.161377 | 74.840715 | 73.887803 | -1.67e-15 / 5.68e-14 | 0.017784 / 0.341198 | -0.077456 | -1.048152 |
| halfdt | 40 / 0.005 / 164102 | 125 / 216 | 0.25 | 6.113622 | 119.136651 | 3.187486 | 73.363463 | 72.528190 | 2.90e-16 / 1.71e-13 | 0.341371 / 3.61125 | 0.039191 | -1.137453 |

The full nonlinear fourth-moment drift stays at roundoff for all three runs. The solver projection drift is much smaller for `M=60` at the same time step. The half-step run has a similar mean projection drift to the base run and a larger maximum.

## Gaussian Gram test

The code applies the dissipative Gram test to Gaussian filters. Every tested cutoff passed. The entries below are `Gram / D0^2`, followed by the minimum instantaneous normalized gap over the `t=100..600` samples.

| run | K=4 | K=8 | K=16 | K=32 | K=40 |
|---|---:|---:|---:|---:|---:|
| base Gram | 1.185941 | 0.796935 | 0.275735 | 0.048177 | 0.023801 |
| base min gap | 0.914279 | 0.536796 | 0.143023 | 0.020901 | 0.009997 |
| fine60 Gram | 1.198137 | 0.799656 | 0.275623 | 0.049823 | 0.025119 |
| fine60 min gap | 0.976835 | 0.575714 | 0.165543 | 0.024101 | 0.011618 |
| halfdt Gram | 1.194988 | 0.802806 | 0.276358 | 0.048073 | 0.023728 |
| halfdt min gap | 0.920165 | 0.526349 | 0.141640 | 0.020312 | 0.009720 |

The smallest instantaneous gaps over all Gaussian cutoffs occur at `K=40` and remain positive. The `C` dissipation bound ratio at `K=40` is 0.0394373 for base, 0.0391021 for fine60, and 0.0394930 for halfdt.

## Block SE, projection difference, and C/B/S closure

At Gaussian `K=40`, the following rows give `Pi`, `Pi_solver`, their difference, `SE50(Pi)`, the block closure, `SE50(closure)`, projection RMS, and projection maximum absolute value.

| run | observable | Pi / Pi_solver | solver - full | SE50(Pi) | closure | SE50(closure) | projection RMS / max abs |
|---|---|---:|---:|---:|---:|---:|---:|
| base | C | 3.080081 / 2.909731 | -0.170350 | 0.117068 | 1.259639 | 1.227216 | 0.225751 / 1.359495 |
| base | B | 1.859955 / 1.630688 | -0.229267 | 0.069588 | 1.281866 | 1.244349 | 0.302880 / 1.758069 |
| base | S | 0.871370 / 0.546415 | -0.324955 | 0.033604 | 1.307546 | 1.264532 | 0.426676 / 2.505081 |
| fine60 | C | 2.914200 / 2.911271 | -0.002929 | 0.078347 | -1.017148 | 1.153694 | 0.005652 / 0.070548 |
| fine60 | B | 1.757181 / 1.750572 | -0.006609 | 0.047552 | -1.027807 | 1.169545 | 0.011558 / 0.121187 |
| fine60 | S | 0.828310 / 0.815650 | -0.012660 | 0.022502 | -1.040201 | 1.188521 | 0.022683 / 0.254006 |
| halfdt | C | 2.925212 / 2.775646 | -0.149566 | 0.142616 | -1.104789 | 1.430312 | 0.205095 / 1.939713 |
| halfdt | B | 1.769102 / 1.568113 | -0.200989 | 0.086292 | -1.115838 | 1.451258 | 0.272786 / 2.214055 |
| halfdt | S | 0.826845 / 0.541777 | -0.285068 | 0.040628 | -1.129265 | 1.475998 | 0.383982 / 3.150800 |

Gaussian `K=4` has smaller closure magnitudes. The `C/B/S` closure values for base are `0.072994`, `0.509529`, and `0.557341`, with `SE50` values `0.072990`, `0.593507`, and `0.569358`. Fine60 gives `-0.086904`, `-0.516840`, and `-0.571384`, with `SE50` values `0.078863`, `0.492213`, and `0.573650`. Halfdt gives `-0.061174`, `-0.473145`, and `-0.522041`, with `SE50` values `0.077025`, `0.720508`, and `0.661981`.

For sharp `K=4`, the closure values for `C/B/S` are `(-0.010808, 0.458144, 0.109747)` in base, `(-0.008138, -0.574399, -0.354128)` in fine60, and `(0.006546, -0.456194, -0.103686)` in halfdt. At sharp `K=40`, the three closures are approximately `(1.323875, 1.323772, 1.323875)`, `(-1.045298, -1.049284, -1.047192)`, and `(-1.137453, -1.137406, -1.137453)` for base, fine60, and halfdt. Their `SE50` values are about `(1.2773, 1.2772, 1.2773)`, `(1.1997, 1.2001, 1.2002)`, and `(1.4917, 1.4916, 1.4917)`.

The CSV-to-JSON block averages agree within `5.7e-14` for base, `7.1e-14` for fine60, and `5.7e-14` for halfdt.

## Resolution assessment

The spatial comparison uses the same seed and `dt=0.01`. Increasing `M` from 40 to 60 changes the mean quartic level by about 3.2 percent and the mean enstrophy by about 0.9 percent. At Gaussian `K=40`, the mean `C/B/S` values change by about 5 percent. The Gaussian Gram values stay close, while the mean solver drift falls from `0.389278` to `0.017784` and the maximum falls from `2.96506` to `0.341198`. The full-output drift is roundoff in both runs. These results support `M=60` as a substantial reduction of Galerkin projection drift and preserve the Gaussian inequality. They do not establish a complete statistical convergence result from one 500-unit trajectory.

The time-step comparison uses different seeds, `164101` for base and `164102` for halfdt, so it cannot provide a paired trajectory convergence estimate. The Gaussian `K=40` projection differences shrink from `(-0.170350,-0.229267,-0.324955)` to `(-0.149566,-0.200989,-0.285068)` for `C/B/S`, and the Gram values remain nearly unchanged. The second-order invariant signed defects in the metadata fall from `5.24e-7` to `3.51e-8` for energy and from `9.82e-5` to `8.31e-6` for enstrophy. The lower CFL values support improved time-step stability, but the seed change and the remaining solver drift limit a timestep-resolution conclusion.

The metadata `integrated_budget` values cover `0<=t<=600` and contain only `E` and `Z`. The block summaries are the only files used here for the `t>=100` fourth-order, block-SE, Gram, and C/B/S diagnostics.
