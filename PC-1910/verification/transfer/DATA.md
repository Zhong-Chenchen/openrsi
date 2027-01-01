# Data and verification

From the PC-1910 root run `python -B verification/advance-replay/replay.py` to execute the 14 offline commands in a temporary copy. It checks the saved log digests and 179 selected file hashes before and after the run. Exact figure bytes and floating-point serialization depend on the recorded environment. [Full stdout and stderr](../advance-replay/standalone.log) · [Command and hash inventory](../advance-replay/manifest.json)

Run from the PC-1910 root in a separate writable copy. The archived numerical checks use Python 3.10, NumPy 2.0.1, SciPy 1.14.1 and Matplotlib 3.8.4. CPU training uses PyTorch 2.6.0+cu124 and Linux multiprocessing. All reported analyses use one numerical library thread per process. The expert-review task has no official machine checker.

## Offline, including every central table and scalar proof

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
D=verification/transfer
python -B "$D/freeze.py"
python -B "$D/lookup_lock.py"
python -B "$D/score.py"
python -B "$D/independent.py"
python -B "$D/interaction_score.py"
python -B "$D/lookup_score.py"
python -B "$D/hull_score.py"
python -B "$D/direct.py"
python -B "$D/mixture.py"
python -B "$D/check_mixture.py"
python -B "$D/repeat_score.py"
python -B "$D/check_repeat.py"
python -B "$D/witness.py"
python -B "$D/figure.py"
~~~

`check_mixture.py` can run alone from a fresh checkout. It verifies every bound using the saved atom counts, reference values, solver directions and rational coefficients without solving any optimization problem. `hull_score.py` maximizes over all training rows after taking a conservative allowance for the compression error recorded at extraction. `direct.py` explicitly expands the finite differences on all fixed rows. A full independent check from source features appears below.

## Data definitions and provenance

- OQMD uses the [Xiao–Tadano snapshot](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/README.md) and its `e_form` field as eV/atom. Source SHA-256 `1b27be26250a2ed4b812a150b4d6a97cfd41401624c25a1b8da7f976ef7a0a30`. Follow the sibling [preparation commands](../../../PC-6824/README.md) to produce `../PC-6824/local/oqmd`. The archived analyses need only this repository. The original-source audit uses the CSV as an additional input. The descriptor and model use explicit coordinates and atomic numbers. The source `natoms` metadata sometimes differs from those arrays. Read [the full source check](witness.log) and [coverage audit](../../evidence/oqmd/README.md). The 20 principal examples have no such discrepancy. Reviewed source rows include 176 training and three other test discrepancies. A metadata discrepancy does not by itself invalidate a per-atom field.
- For MP use the [Matbench MP formation snapshot](https://ml.materialsproject.org/projects/matbench_mp_e_form.json.gz). IDs are zero-based rows of that version. For JARVIS use the [December 2022 snapshot](https://ndownloader.figshare.com/files/38521619) and [unary reference](https://github.com/usnistgov/jarvis/blob/48d2921e423626a63e544a4d51889bc5bf5b9a95/jarvis/analysis/thermodynamics/unary.json). Place them in `.cache/data` as in [source hashes](../../evidence/audit/source-hashes.txt). See [earlier reconstruction](../../README.md) for reference choices, source reconciliation and adaptation details. Every target is per atom in the relevant database convention. Subtracting a common elemental linear form leaves each exact same-composition gap and mixture obstruction invariant. No comparison requires a shared energy zero across datasets.
- `evidence/oqmd/coverage-full.csv` uses zero-based data rows, entry IDs, integer-reduced atomic-number keys and actual site and poor counts. `outcomes.csv` supplies the corresponding test label by row. `structures.csv` includes mapped formulas and test quantities. The permutation generator is NumPy `default_rng(93254)`, the 55k prefix is followed by 2,500 development structures. OQMD contains 983,656 eligible source candidates. MP, U5 and OQMD use the same split logic independently. Element order is increasing atomic number for OQMD and alphabetical for MP and U5. The random descriptor projection uses seed 5963. Inputs are a central one-hot and 1.9/3.0 Å radial blocks (width 0.46 Å, cutoff 4 Å). The graph network uses 64 and 32 SiLU units followed by a scalar linear map. AdamW has learning rate 0.003, weight decay 0.0001, cosine minimum 0.00015, batch 128, Huber delta 0.1 and 48 epochs. The composition control replaces the two radial blocks by cell fractions and zeros.
- `fits/` archives 24 OQMD model tensors and training records. MP uses twelve files under `evidence/fresh-seeds`. `lookup/` supplies six U5 weights and the U5 anchored outputs. Each `*-features.npz` stores the inputs for masked evaluations. `interaction/*.npz` contains all per-seed unedited, four-species, seen-subset and three-species outputs, absolute envelopes and exposures. `lookup/lookup-*.npz` contains whole-panel metrics and each fixed query site's true index, 20 neighbors, distances, readouts and alternate radial ranking. `fixed.csv` uses the primary five-neighbor poor-only substitution. `both` in the results CSVs uses the mean of each crystal's maximum absolute error across training sizes. A two-size success requires both strict inequalities.
- `hull/*-panel.npz` stores counts and row ordering with the training prefix first, followed by matched queries ordered low then high. Each network archive stores its training coordinates as int16, a reconstruction scale and maximum error per coordinate, full query coordinates, bias and readout. `*-proof.npz` stores separating directions and approximate nearest mixtures. A nonpositive certified margin is unresolved. `*-fractions.npz` provides atom-fraction witnesses. Full numerical rank and readout validation is in [the uncompressed check](hull-independent.log).
- `mixture/` contains training row indices and values, four extremal problems per feasible composition (reference and trained prediction, each sign), exact rational certificates, full bounds, raw losses and intersections. In each JSON entry the dual is an integer list in units of 1e−10, using the listed element coordinates. `rows` index actual training order starting at zero. `weights`, `bound` and `feasible` are fractions. Both upper-endpoint fields use the negated objective. Missing bounds denote no positive mixture witness. `reference_either` includes failure at one or both sizes. `reference_every` requires failure at each. `outside` tests whether the model output itself misses the interval by more than 1e−7. `joint.csv` gives one row per high crystal with composition feasible at both sizes. Each additional intersection is described in [witness.py](witness.py).
- `replications/` archives complete input membership, counts, training labels and poor counts, 12 additional weights, training progress and exact proofs under two fresh draws. An infeasible mixture in a redraw has either zero eligible rows or a strict rational separator. `cases.csv` retains the original 63 high rows regardless of current support. Draws share test labels. The recalculated three-seed baseline uses the saved PyTorch predictions. The six-seed hull checks recompute from weights at float64 precision.

## Full rebuild or independent source checks

Prepare MP and JARVIS as above. The commands below rebuild raw CSR matrices and check against the archived predictions. Full fitting uses an empty destination for the relevant fit archives. Keep a separate original checkout with locks and proofs. Stage files in an empty copy when intentionally deriving a new lock. In a populated copy the digest guards protect the exact prior run. The study generated OQMD graph and composition fits, reused the earlier MP and U5 weights, and trained two extra sets of OQMD graph models.

~~~sh
python -B scripts/graphs.py M
python -B scripts/graphs.py J
python -B scripts/coverage_sites.py M --orders 5
python -B scripts/coverage_sites.py J --orders 5
python -B scripts/uniform.py --orders 5
python -B scripts/learn.py U --orders 5
python -B scripts/fit_new_seeds.py --workers 6
python -B scripts/oqmd_coverage.py --tag replay
cmp evidence/oqmd/coverage-replay.csv evidence/oqmd/coverage-full.csv
python -B "$D/train.py" --workers 4
python -B "$D/freeze.py"
python -B "$D/score.py"
python -B "$D/independent.py" --sites
python -B "$D/intervene.py" OQ --pack
python -B "$D/intervene.py" MP --pack
python -B "$D/interaction_score.py"
python -B "$D/lookup.py" U5 OQ MP
python -B "$D/lookup_lock.py"
python -B "$D/lookup_score.py"
python -B "$D/hidden.py" U5 OQ MP
python -B "$D/separate.py" U5 OQ MP
python -B "$D/hull_score.py"
python -B "$D/check_hull.py"
python -B "$D/direct.py"
python -B "$D/mixture.py" --export
python -B "$D/check_mixture.py"
python -B "$D/replicate.py" 93255
python -B "$D/replicate.py" 93256
python -B "$D/repeat_score.py"
python -B "$D/check_repeat.py" --sites
python -B "$D/witness.py" --source ../PC-6824/local/web/OQMD.csv
python -B "$D/figure.py"
~~~

The MP fresh-seed and JARVIS weight preparation details are in [fresh-seeds.md](../../evidence/audit/fresh-seeds.md) and [the original guide](../../README.md). For an additional CSR audit run `python -B verification/transfer_audit/fixed_csr_replay.py OQ --stage verification/transfer` and the corresponding MP command. [Scope of independent review](../transfer_audit/audit-report.md)

## Distinguishing the two seed intersections

For the main 0.10 OQMD comparison use `mixture/joint.csv`. The `reference` flag requires a graph hit and an energy exclusion at both sizes and `all_seed_ref` adds the individual-fit test, giving 20 and 12. In `mixture/summary.csv` the `reference_allseed` column uses an exclusion at **either** size and every seed accurate at both sizes, giving 14. Similarly `reference_hidden` uses either size. The 20, 12 and 21 figures in `replications/summary.csv` refer to the `high` rows of the separate three-seed comparison across training draws.
