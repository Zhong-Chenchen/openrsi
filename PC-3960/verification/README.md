# Independent clean replay

At 2027-01-01 08:27–08:29 UTC, an archive of local research commit `ce96e5977f50cf9b3513c7bf2b52ab7f9d7b6c1f` was unpacked into a fresh, ignored directory. It contained only the files tracked at that commit; no local source PDFs or private sessions were used. Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1 were used with one numerical-library thread per process.

The archived `check_all.sh` passed in that directory. Its full output is [check_output_clean.txt](check_output_clean.txt). In addition, both $k_f=4$, $N=24$ ABC and CBA trajectories were run again from their seed and saved for all 2,000 RK4 steps over time 0–80 using the archived `dns/solver_v1.py`. The [ABC](abc-k4-replay.log) and [CBA](cba-k4-replay.log) logs record all parameters and timestamps. The regenerated data were compared against the committed originals with `dns/compare_runs.py`: [ABC comparison](replay_abc.txt), [CBA comparison](replay_cba.txt). Every saved time, diagnostic, target velocity, RHS, nonlinear group, source-sign group and final Fourier coefficient agreed exactly on this machine. ZIP container timestamps and the JSON output-path field were intentionally not compared.

## Full integration replay

At 08:35–08:58 UTC a separate clean export of `e3b8c7e569c7b5c189d418c1f5d8fca2667a60e4` passed the suite and reintegrated all 19 cases including the pilots, phase control, restarts and resolution checks. The initial comparator halted at file 15, the original no-triad pilot, with `ValueError: missing array groups`. That pilot stored six arrays. Its regenerated file adds three empty triad fields. The revised reader normalizes these empty fields, the original optional-argument defaults, the output directory and the restart parent directory. It compares the restart basename, physical settings, array keys, types, shapes and finite values.

All 168 numerical arrays (18 × 9 + 6) matched elementwise at zero tolerance. Three negative controls on copies of `pilot-triad.npz` removed the `groups` field, added one to the seed or incremented flat entry 3 of `final_state` by 0.02i. The comparator rejected each copy for the intended reason. The [full transcript](all_trajectories.txt) gives all commands, maximum errors and the comparator digest. The complete reproduction on the reference machine uses the commands below.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sh check_all.sh
sh dns/run_all.sh rebuilt
for saved in dns/runs/*.npz
do
    python3 -B dns/compare_runs.py "$saved" "rebuilt/${saved##*/}" --rtol 0 --atol 0
done
```

This checks deterministic regeneration on one software stack. The independent convolution, conservation, convergence and Gaussian-ensemble checks are documented separately in the main suite.
