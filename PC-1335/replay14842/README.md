# PC-1335 independent replay of issue #14842

The files here audit the fixed issue #14842 submission at commit `b865b9581e979fcc7c53f3480725d55b39acd2bd`. The Git commit, the tree it names and the downloaded blob hashes were verified. All samples are finite periodic supercells. The original materials are downloaded into `../.cache/issue14842/`, which is not committed in this repository.

## Follow-up calculation

[Full union calculation and Newton refinement](union_repair.md) covers all target modes in the six N=800 unregularized controls and the N=2,000 seed-201 unregularized control. It also provides an independent exposed-boundary calculation and updated coordinates. The broader geometry comparison and original verifier are recorded below.

## Saved samples and original verifier

The upstream `submission/verify.py` completed all three parts, including its stored-witness checks and its from-scratch N=200 Stage-1 and Stage-2 optimizations, in 138.56 seconds. Full output is in `verify_replay.txt`. This is a successful execution of the author's diagnostic, and the interpretation of its finite periodic results remains subject to the limitations below.

`geometry_replay.py` independently reconstructed oriented faces from coordinates and edge lists, computed polygon areas and edge lengths, cyclic bond angles, ring histograms, and vertex-disk overlap pairs. For six saved N=800 samples per protocol, the resulting mean and sample standard deviation match the upstream table.

| Protocol | target chi_2 | a | b in degrees | c | samples with disk overlap |
|---|---:|---:|---:|---:|---:|
| unregularized source objective | 0.24 | 0.14184 ± 0.00496 | 11.046 ± 0.302 | 0 | 0/6 |
| unregularized source objective | pi²/32 | 0.15672 ± 0.00607 | 12.721 ± 0.499 | 0 | 4/6 |
| balanced ALM | 0.24 | 0.12223 ± 0.00290 | 9.532 ± 0.212 | 0 | 0/6 |
| balanced ALM | pi²/32 | 0.14499 ± 0.00450 | 10.724 ± 0.516 | 0 | 0/6 |

At N=2000, seed 201, the unregularized 0.24 sample has `(a,b,c)=(0.137489,10.6587°,0)` and no disk-overlap pair, while its target sample has `(0.153471,12.3594°,0)` and six overlapping disk pairs. The balanced ALM target sample gives `(0.145342,11.4191°,0)` with no overlapping disk pair. The independent face reconstruction confirms `p_nonhex=0.292` for all three and checks the new face-balance inequality.

The live N=200 replay gave unregularized `(a,b)=(0.1408,10.83°)` at 0.24 and `(0.1490,12.03°)` at pi²/32, with both passing the upstream overlap check. Balanced ALM at the target gave `(0.1347,10.70°)`. The six-seed N=800 aggregates are from saved witnesses, not six live reoptimizations.

## Actual union spectrum when disks overlap

The upstream Fourier formula adds disk indicators and endpoint-cap-trimmed walls. Its simple disjoint decomposition applies when the stated non-overlap conditions hold. The N=2000 unregularized target witness has six overlapping disk pairs, all bonded. Its minimum nonincident vertex–edge distance is 0.39347, minimum nonincident edge–edge distance is 0.39347, and minimum incident angle is 76.97 degrees, so the only overlap failure detected by the pinned check is disk–disk overlap.

For each such pair with distance `d`, in coordinates centered on the bond midpoint the disk lens has `|y| <= sqrt(r²-d²/4)` and `|x| <= sqrt(r²-y²)-d/2`. Inside the wall strip `|y|<=0.04`, the analytically continued cap-trim wall term is signed and subtracts the doubled disk contribution. Outside the strip, the lens remains double-counted. `exact_lens_check.py` integrates these six outside-strip lenses for selected reciprocal modes and subtracts their Fourier coefficients from the upstream additive formula. At reciprocal mode `(1,0)`, the correction is approximately `-0.0007134356+0.0202197721i` in indicator-amplitude units and the corrected union spectral density is `2.0466946e-7`. The upstream additive calculation reports a maximum over *all* target modes of `7.6159e-16`. Quadrature error estimates are numerical rather than certified intervals, and the independent raster check below corroborates the correction.

`overlap_correction.py` calculates the difference between the additive and union fields on grids of 2048, 4096 and 8192 pixels per side, including the negative continuation of cap-trim walls inside the common disk lens. For `(1,0)` it gives correction spectral densities `2.0453e-7`, `2.0522e-7` and `2.0327e-7`, consistent with the lens integral. The correction grids are empirical quadrature. `raster_union_check.py` separately rasterizes the actual disk/wall union, and its 512–4096 FFT values show appreciable pixel discretization error. The much smaller upstream Fourier residual cannot be inferred from those raster values alone.

## Orientational diagnostics and scope

`g6_replay.py` recomputes pair sums and bins independently from the upstream face centers and face adjacency, reproducing its output exactly. The N=2400 low-a multigrain sample has `I6=2.879`, with `g6≈0.695` at bin center `r=3.125` and `g6≈0.413` at `r=6.125`. Its N=2000 balanced amorphous comparison has `I6=0.703`, with respective bin values `0.133` and `0.0104`. These quantities depend on the specified centroid and adjacency convention, bin width 0.25, and square periodic cell. They are finite-size diagnostics.

The finite periodic samples and their nonzero indicator harmonics have reciprocal-lattice Bragg peaks under periodic repetition. The script's `bragg/N<0.002` assertion controls a sampled finite-amplitude statistic and does not establish the absence of Bragg peaks in a thermodynamic limit. A single finite `g6` tail and a small mean `psi6` likewise do not establish the required large-distance decay or statistical isotropy. The cited revision's N=2400 multigrain generator is not supplied in `save_n2000_witnesses.py`; that file copies the multigrain arrays from an existing archive or earlier workspace file. The second issue review asks for that generation code and stronger multigrain evidence.

## Reproduction

See `log.md` for the source and object checks, interpreter, environment, failures and complete commands. From `PC-1335`, acquire the fixed tree and blobs as follows.

```sh
mkdir -p .cache
curl -fsSL 'https://api.github.com/repos/TianyuCodings/physics-commons-solutions/git/trees/e18333e2803339072616d604f9dd72005e9f0c9b?recursive=1' -o .cache/issue14842-tree.json
python3 -B replay14842/fetch_pinned.py
```

Then run the following. No random seed is used in our geometry, overlap, spectral, or g6 checks. The upstream verifier sets the seeds of its own live checks.

```sh
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python3 -u -W error .cache/issue14842/submission/verify.py
OPENBLAS_NUM_THREADS=1 python3 -B replay14842/geometry_replay.py
OPENBLAS_NUM_THREADS=1 python3 -B replay14842/g6_replay.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B replay14842/raster_union_check.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B replay14842/overlap_correction.py
OPENBLAS_NUM_THREADS=1 python3 -B replay14842/exact_lens_check.py
```

The 8192-square correction grid requires approximately 64 MiB for its uint8 count array, plus temporary indexing arrays. The 4096 FFT requires substantially more memory. `g6_replay.py` independently computes the correlation from face centers and adjacency produced by the pinned face-extraction routine. The independent face and angle computation is in `geometry_replay.py`.
