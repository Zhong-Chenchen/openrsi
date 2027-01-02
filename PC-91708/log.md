# PC-91708 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:35.649443+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091708/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #17968.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91708.json` and the adjacent sources request log.

## 2027-01-01 UTC · Baseline and source record

The starting papers and public arguments examined were

- Physics Commons [PC-91708](https://openrsi.foundation/openrsi-physics/commons/p/PC-091708/) and [proposal #17968](https://github.com/OpenRSI-Foundation/physics-commons/issues/17968).
- Coupier et al., [The Planar Lattice Two-Neighbor Graph Percolates](https://arxiv.org/abs/2412.20781), including the quoted connective-constant bound and simulation parametrization.
- Bäumler et al., [Local criteria for global connectivity comparisons](https://arxiv.org/abs/2510.03934).
- Chen, [A Peierls bound for planar soft-stick percolation](https://arxiv.org/abs/2609.10067), Lemma 2, Table 1 and the 0.99 estimate.
- Feng-Yuan Kuang, [#18613](https://github.com/OpenRSI-Foundation/physics-commons/issues/18613), [pinned compression and cover argument](https://github.com/fykuang02/open-problem/blob/a2b57f158bf72d628f982c724bd1670ef3d10e1c/problems/PC-91708/README.md).

The source cache is in the parent workspace under `research/submission-refresh/round17/sources/`. The full baseline program, [baseline.py](submission/baseline.py), enumerates the site laws, checks the quoted simulation probabilities after converting p to ε, counts self-avoiding paths through length 12 and evaluates Chen's rational bound. The square-lattice connective constant bound is quoted via Coupier et al. It gives the shared lower bound 264161501/535838499. An early informal generating-function attempt used the pairs (5/8,4), (16/25,7/2), (3/5,5) and (31/50,4). It produced no certificate and supplies no bound here. The initial selection and the first research thread preceded the coordinator's production of the final baseline script. The calculations were checked again in dependency order for final replay.

## Directed-path calculation

The short-window path program was developed around 18:18–18:37 UTC. Widths 10, 14 and 16 failed to give the target corner certificate. Width 18 gave the two final lower bounds. Larger trial values including 0.630 for corners were inconclusive. The compilations used `g++ -O3 -Wall -Wextra -std=c++17 submission/paths.cpp -o scratch/paths`. [Geodesics](submission/geodesics.md) explains the proof, the matrix size, lattice coordinates and the upward-rounded integer test. [Path audit](review/audit_log.md) records the separate exact probability checks. The full commands and unmodified parameter sweeps are indexed below.

## Contour methods and new public result

The first contour experiment replaced some nonspecific side weights with exact singleton costs. The SciPy eigenvalue estimates are exploratory. The order-10 test was inconclusive at δ=0.0235, while the order-12 exact integer certificate succeeded for δ=0.025. The [separate review](contour-review/log.md) verifies all 81,233 matrix rows and the counts of marked singleton edges. This earlier result was superseded by a stronger public comparison.

The coordinator reran `python3 -B research/submission-refresh/refresh_five.py round1702` and `python3 -B research/submission-refresh/round17_overlap.py` from the parent folder. Initial network attempts failed on DNS and were retained. The successful source comparison is in `research/submission-refresh/round1702/refresh-20270101T190115Z/`, including the pinned proof for issue #18613. The new proof reuses its compressed-cell decomposition and reproduces the 0.95 calculation at depth zero. The new prefix test keeps the actual visited vertices, cell centres, signed direction, and two parent edges before relaxing the entire suffix to a finite cover. The table in [recursive.md](submission/recursive.md) gives the exact inequality and explains why it applies at arbitrary nesting depth.

At δ=0.06, f=0.044, z=11/5, side 32 and winding modulus 24, the depth-zero and depth-three certificate values are 0.0445242453 and 0.0442388354, both too large. The depth-seven value 0.043444777216148… is strictly smaller than f. Independent code verified the 49,152 states using Python integers and matched 669 stopping and 129,309 frontier prefixes with a separate search. The check reuses the submitted candidate vectors. See [the review](recursion-review/review.md) for scope. The argument gives three bounds but leaves the relative threshold order open.

## Reproduction record

The [README](README.md) gives the final commands in order. Their six standard outputs are concatenated in [check_output.txt](check_output.txt). The additional commands `python3 -B review/check_paths.py`, `python3 -B contour-review/check_matrix.py`, `python3 -B contour-review/check_polygons.py` and `OPENBLAS_NUM_THREADS=1 python3 -B recursion-review/independent_check.py` produce the outputs in their respective directories. The archived sweeps below use the same compiler and Python 3.10, with NumPy 2.0.1 and SciPy 1.14.1 for exploratory runs. A nonzero trial exit for inconclusive parameters signals an insufficient certificate. The exact attempts and negative results are retained. All paths in the table are relative to this repository. The final replay command from its parent is `/usr/bin/python3 -B research/submission-refresh/replay17.py 91708`.

## Experiment index

| Command | Full standard output |
|---|---|
| `python3 -I -B submission/baseline.py` | [baseline](history/baseline.txt) |
| `python3 -B submission/contour.py 10 Z .020 .021 .022 .023 .024 .025 --estimate (Z = 3, 3.5, 4, 4.5, 5 in order)` | [contour-estimates-10](history/contour-estimates-10.txt) |
| `python3 -B submission/contour.py 8 4 .015 .016 .017 .018 .02 .025 .03 --estimate` | [contour-estimates-8-4](history/contour-estimates-8-4.txt) |
| `python3 -B submission/contour.py 10 15/4 .023 .0235 --iterations 60` | [contour-exact-10](history/contour-exact-10.txt) |
| `python3 -B submission/contour.py 12 15/4 .024 .0245 .025 --iterations 60` | [contour-exact-12](history/contour-exact-12.txt) |
| `scratch/paths corner 10 1000 40 550 600 620 640 660 680 700 720 740` | [corner_10_1000_40_550_600_620_640_660_680_700_720_740](history/corner_10_1000_40_550_600_620_640_660_680_700_720_740.txt) |
| `scratch/paths corner 14 1000 40 620 650 680 710 740` | [corner_14_1000_40_620_650_680_710_740](history/corner_14_1000_40_620_650_680_710_740.txt) |
| `scratch/paths corner 14 1000 70 575 580 585 590 595 600` | [corner_14_1000_70_575_580_585_590_595_600](history/corner_14_1000_70_575_580_585_590_595_600.txt) |
| `scratch/paths corner 16 1000 70 590 595 600 605` | [corner_16_1000_70_590_595_600_605](history/corner_16_1000_70_590_595_600_605.txt) |
| `scratch/paths corner 16 1000 70 610 620 630 640` | [corner_16_1000_70_610_620_630_640](history/corner_16_1000_70_610_620_630_640.txt) |
| `scratch/paths corner 18 1000 68 625 630 635 640` | [corner_18_1000_68_625_630_635_640](history/corner_18_1000_68_625_630_635_640.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B history/excursions-pilot.py 12 12 11/5 .055 .034 .036 .038 .04 .042 .044` | [excursion_12_12_11x5_.055_.034_.036_.038_.04_.042_.044](history/excursion_12_12_11x5_.055_.034_.036_.038_.04_.042_.044.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 12 12 11/5 .058 .036 .038 .040 .042 --depth 6` | [excursion_12_12_11x5_.058_.036_.038_.040_.042_--depth_6](history/excursion_12_12_11x5_.058_.036_.038_.040_.042_--depth_6.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 16 16 11/5 .057 .042 .044 --depth 6` | [excursion_16_16_11x5_.057_.042_.044_--depth_6](history/excursion_16_16_11x5_.057_.042_.044_--depth_6.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B history/excursions-pilot.py 16 16 11/5 .058 .036 .038 .040 .042 .044 .046` | [excursion_16_16_11x5_.058_.036_.038_.040_.042_.044_.046](history/excursion_16_16_11x5_.058_.036_.038_.040_.042_.044_.046.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B history/excursions-pilot.py 16 16 11/5 .060 .036 .038 .040 .042 .044` | [excursion_16_16_11x5_.060_.036_.038_.040_.042_.044](history/excursion_16_16_11x5_.060_.036_.038_.040_.042_.044.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 16 16 11/5 .060 .036 .039 .042 .045 --depth 6` | [excursion_16_16_11x5_.060_.036_.039_.042_.045_--depth_6](history/excursion_16_16_11x5_.060_.036_.039_.042_.045_--depth_6.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 16 16 11/5 .062 .036 .038 .040 .042 --depth 6` | [excursion_16_16_11x5_.062_.036_.038_.040_.042_--depth_6](history/excursion_16_16_11x5_.062_.036_.038_.040_.042_--depth_6.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 24 24 11/5 .058 .040 .042 .044 --depth 6` | [excursion_24_24_11x5_.058_.040_.042_.044_--depth_6](history/excursion_24_24_11x5_.058_.040_.042_.044_--depth_6.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 24 24 11/5 .060 .042 .044 .046 --depth 6` | [excursion_24_24_11x5_.060_.042_.044_.046_--depth_6](history/excursion_24_24_11x5_.060_.042_.044_.046_--depth_6.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 32 24 11/5 .060 .044 --depth 7` | [excursion_32_24_11x5_.060_.044_--depth_7](history/excursion_32_24_11x5_.060_.044_--depth_7.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B history/excursions-pilot.py 8 12 9/4 .05 .04` | [excursion_8_12_9x4_.05_.04](history/excursion_8_12_9x4_.05_.04.txt) |
| `OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 8 12 9/4 .05 .04 --depth 0 --iterations 240` | [excursion_8_12_9x4_.05_.04_--depth_0_--iterations_240](history/excursion_8_12_9x4_.05_.04_--depth_0_--iterations_240.txt) |
| `python3 -I -B submission/contour.py 12 15/4 .025 --iterations 60` | [final-contour](history/final-contour.txt) |
| `scratch/paths corner 18 1000 68 625` | [final-corner](history/final-corner.txt) |
| `scratch/paths stick 18 1000 85 500` | [final-stick](history/final-stick.txt) |
| `scratch/paths stick 14 1000 40 490 510 530 550 570` | [stick_14_1000_40_490_510_530_550_570](history/stick_14_1000_40_490_510_530_550_570.txt) |
| `scratch/paths stick 16 1000 65 502 507 512 517` | [stick_16_1000_65_502_507_512_517](history/stick_16_1000_65_502_507_512_517.txt) |
| `scratch/paths stick 18 1000 85 493 495 500` | [stick_18_1000_85_493_495_500](history/stick_18_1000_85_493_495_500.txt) |

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:38.346897+00:00 returned the following direct solution issues for this problem: #18613. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91708
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:15:01.382427+00:00. Listed accepted results at that snapshot were [#18613](https://github.com/OpenRSI-Foundation/physics-commons/issues/18613). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 12 commands reproduced 6 stored output file(s) at the reviewed revision.
