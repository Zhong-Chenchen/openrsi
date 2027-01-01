# Periodic graph construction and independent geometry checks

Recorded 2026-12-29 17:07–17:28 UTC (2026-12-30 01:07–01:28 Asia/Shanghai). This is a structural preprocessing check. The reader opens only `ptr.npy`, `z.npy`, `frac.npy` and `cell.npy` from `local/oqmd/`. The verifier additionally reads `has_h.npy` for stratified sampling and `ids.npy` for row identities. All performance and agreement numbers below refer to graphs. Energy prediction requires a separate evaluation.

## Reference conventions read locally

The following are SHA-256 fingerprints of the read-only reference files inspected on 2026-12-29 UTC. The wheel metadata identifies `jarvis-tools 2024.4.20`. Its equivalence to the authors' historical runtime is an assumption.

| Local source | Functions or fields checked | SHA-256 |
|---|---|---|
| `local/li-alignn/alignn/config.py` | `use_canonize=True`, cutoff 8 Å, 12 neighbors | `310c89379cd5eee1f4d40cee9ac5295bd35acade0583f2a5a4639136fe62dbd0` |
| `local/li-alignn/alignn/graphs.py` | `canonize_edge`, `nearest_neighbor_edges`, `build_undirected_edgedata`, `atom_dgl_multigraph` | `376e8c50ff425e928ed386e420bf6336d54b31550853858077c9683006aafecf` |
| `local/web/jarvis.whl` | `jarvis/core/atoms.py` constructor and `get_all_neighbors`, `jarvis/core/lattice.py` rounding, lengths, reciprocal lattice and coordinate conversion | `ed6c21c073bf2850a5f626e985d90779f52d50d542c01a4d4e890b8458ded578` |

Let $B$ have lattice vectors as rows, $A=\operatorname{round}(B,5)$, and $F$ contain the fractional row coordinates. The constructor's default fractional-coordinate mode gives $X=FA$. Selection uses the distance $\|(mB+X_j)-X_i\|_2$ for integer image $m$, with the **raw** matrix in the translation. The returned displacement is $((F_j+m)-F_i)A$. The norm of that displacement can differ from the selection distance by a few microångströms. The code keeps the two arithmetic paths separate.

JARVIS rounds $2\pi A^{-T}$ to five decimals and its row lengths $L_d$ to six. For radius $R$, the image range in axis $d$ is bounded below by $\lfloor\min F_d\rfloor-h_d$ and above, exclusively, by $\lceil\max F_d\rceil+h_d$, where $h_d=\lceil(R+0.15)L_d/(2\pi)\rceil$. The admissible distances satisfy $0.15 < d \le R$ in Å. Start at 8 Å. If any site has fewer than $k$ eligible neighbors, retry all sites at the longest rounded lattice length when it exceeds $R$, otherwise at $2R$.

Each site retains all candidates at or below its exact floating-point $k$th distance. A canonical key is $(i,j,m)$ for $i\le j$, or $(j,i,-m)$ for $j<i$. The union of these keys deduplicates selections by opposite sites. Equal site indices retain both image signs when selected. Every key emits its forward and reverse edge with opposite vectors, including self images. Edge order is deterministic lexicographic key order with adjacent reverse edges. The reference iterates a dictionary of image sets, so graph multiplicities and displacement directions are the comparison target. A different accumulation order may affect downstream floating-point reductions.

## Reproduction

Run from the PC-6824 directory with the prepared structural arrays and the single-threaded Python environment. The run used CPython 3.10.15, NumPy 2.0.1 with MKL 2023.1, GCC 10.5.0 and an Intel Xeon Silver 4210R. The library loads upon first graph access. Building it is explicit.

```sh
mkdir -p local/graph_build
export TMPDIR=local/graph_build XDG_CACHE_HOME=local/graph_build
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
g++ -std=c++17 -O3 -mfma -ffp-contract=off -Wall -Wextra -pedantic -fPIC -shared scripts/neighbors.cpp -o local/graph_build/neighbors.so
python scripts/check_graph.py --per-group 512 --benchmark 4096 --seed 6824 --scan
```

On CPUs without hardware FMA, omit `-mfma`. The kernel uses explicit `std::fma` for the three-term row product and disables contraction in the squared norm. These choices reproduce the local MKL operation order observed in numerical probes. Cross-platform BLAS, square root or decimal rounding differences near a shell boundary can change selected images. The reciprocal lengths use a cofactor calculation in C++ and a matrix inverse in the reference. The independent enumeration below tests whether the search covers the needed images.

For scripts in `scripts/`, or an interactive interpreter launched with `PYTHONPATH=scripts`, use

```python
from pathlib import Path
from crystal_graph import CrystalGraphs

graphs = CrystalGraphs(Path('local/oqmd'), k=12)
z, src, dst, r = graphs[0]
```

The result contains atomic numbers and local source and destination indices as `int64` arrays. Displacements have shape `(E, 3)` and dtype `float32`, in Å, oriented from each source to the periodic image of its destination.

## Independent enumeration and failure-sensitive checks

`scripts/check_graph.py` enumerates a symmetric box using the **raw** inverse lattice. For any eligible vector $q=mB+X_j-X_i$, multiplying on the right by $B^{-1}$ and applying Cauchy–Schwarz gives

$$
|m_d| \le R\|(B^{-1})_{:d}\|_2 + \max_i (XB^{-1})_{id}-\min_i (XB^{-1})_{id}.
$$

The oracle rounds this upper bound up, includes both endpoints, evaluates all image distances in NumPy and fully sorts each eligible list. It reconstructs integer images from the native output by rounding $r A^{-1}+F_i-F_j$. It checks every resulting canonical key, the complete multiplicities, local indices, paired reverse vectors, per-site minimum degree and independently computed float64 displacements before and after float32 conversion.

The optimized native search uses an inexpensive interval bound. For an image translation $t$, all components of $t+X_j-X_i$ lie between $(t+\min X)-\max X$ and $(t+\max X)-\min X$. The Euclidean distance from zero to this box lower-bounds every pair in that image. The endpoint arithmetic follows the same order as individual pairs. The native search first probes a sphere containing $k+14$ sites at mean density, clipped at the reference radius. Once a site has $k$ eligible neighbors inside this probe, all its selected distances are at most the probe radius. A short list triggers a full-radius search for that site. The global radius expansion rule still applies. The implementation caps the number of image–site combinations per search at 4,000,000.

### Observed agreement

The final run began at 17:24:22 UTC. The random panel sampled without replacement with `np.random.default_rng(6824)`, first 512 rows without H and then 512 rows with H. The targeted panel combined nine initial probes with the distinct extremal rows from a full geometry scan. It uses zero-based rows `0, 1, 99, 291130, 732718, 666451, 261287, 251536, 1018449, 2880, 698099, 118726, 48, 549361, 9676, 467323, 252059, 399125`.

| Comparison | Stratified panel | Targeted panel |
|---|---:|---:|
| Crystals, including H | 1,024 total, 512 H | 18 total, 5 H |
| Sites | 11,565 | 535 |
| Directed edges, including self images | 156,130 | 7,664 |
| Directed self images | 10,602 | 1,296 |
| Missing or excess canonical keys | 0 | 0 |
| Displacement components differing after float32 conversion | 0 | 0 |
| Maximum component error against float64, Å | 2.37427e-7 | 4.27246e-7 |
| Maximum distance to integer image per component | 5.84636e-8 | 5.45316e-8 |
| Crystals requiring radius growth | 0 | 3 |
| Largest search radius, Å | 8 | 15.401399 |
| Sites with exact ties extending beyond rank 12 | 964 | 42 |
| Sites with a strictly larger distance within 8 ULP of rank 12 | 599 | 34 |
| Sites with a strictly larger distance within 1e-10 Å of rank 12 | 601 | 34 |
| Extra directed edges if 1e-10 Å slack were used | 2,804 | 92 |

The smallest positive observed rank-boundary gap was $4.440892098500626\times10^{-16}$ Å in both panels. Exact ties and positive near-ties can occur at the same site. On row 686742 (entry 884398), the minimum positive gap was $8.881784197001252\times10^{-16}$ Å and adding the slack would introduce 22 directed edges. This sensitivity is a reason to record the numerical environment.

The full geometry scan covered 1,018,450 cells and 7,081,677 sites. Every axis of every cached position lay in $[0,0.99999999]$. All five-decimal lattices had nonzero volume. The largest site count was 368, the largest lattice length ratio was 23.73157, and the largest product of basis lengths divided by volume was 72.37647. The maximum initial rectangular image–site upper bound was 15,379. The scan supplies extreme examples for the smaller oracle comparison. In the stratified panel the median shortest distinct-site distance within the primary cell was 2.28974 Å under the fractional interpretation and 0.42947 Å under a direct Cartesian reading. The corresponding median nearest eligible periodic distance in the implemented graph was 2.21098 Å. These diagnostics support the assumed coordinate convention.

Seven synthetic fixtures independently exercised boundary conditions. A single-site simple cubic lattice with $k=12$ produced 36 directed edges, including both signs of self images and reverse copies. The body-centered two-site case with $k=8$ produced 16. The sparse orthorhombic case required radii 8, 14 and 28 Å and produced 28 edges. The 0.15 Å exclusion fixture produced 4 edges. A one-ULP perturbation at $k=1$ produced 2 edges, with 2 more under the slack rule. Skewed and left-handed fixtures produced 48 and 50 respectively. These fixtures are numerical tests of the implementation.

## Local version trail and timings

The first implementation enumerated the entire JARVIS image range. The final implementation adds interval pruning and the density probe. The wrapper change only wraps one condition over two lines. The baseline snapshots and unified diff are retained under `local/graph_build/`. The source and binary hashes below identify the versions loaded by separate experiments.

| Artifact | SHA-256 |
|---|---|
| `local/graph_build/neighbors-v1.cpp` | `d9762126a1d6b5023e04a6ef18b8c86b39d33e2f43e66266d8341e0e3378ed9f` |
| `local/graph_build/neighbors-v1.so` | `c1d669cedb04afbae4a81988faf183d1d6fe7d0ff10f51139232617f8848fff7` |
| `local/graph_build/crystal_graph-v1.py` | `93413beef73591d1065224deed5ca881b2a00b1f7fe7a177da71204c7be85740` |
| `local/graph_build/v1-to-final.diff` | `5eaca056fa82b7be19de3968b8f1e0c63115165ed81db5b2b9f4ba2a69956b8d` |
| `scripts/neighbors.cpp` | `180f6e55bf5a3631bc8998a779cfbe91154c72b74d64be0a214e34db8d51f163` |
| `local/graph_build/neighbors.so` | `72ec5d33f47b9d1b677b83c613d9558b0fde99a68014d372fb7015380880eda0` |
| `scripts/crystal_graph.py` | `292fb92e3f6b6234dc130724b09972d0220696e0ccb4436862a72b10e5149560` |
| `scripts/check_graph.py` | `aab4f3d97ac2a333aeca01399c230b1a016608f5b4f2cb27e7ee7c62a807ac9e` |

All times below are UTC on 2026-12-29. Local run files are under `local/graph_build/`.

- 17:07–17:12. An initial path-recording command hit a newline quoting error and succeeded after quoting was corrected. A smoke test failed to import `scripts.crystal_graph` under the installed Python environment. Using `PYTHONPATH=scripts` and `from crystal_graph import CrystalGraphs` succeeded. The first 1,000 rows had 98,920 directed edges.
- 17:14. `check-01.json` and `check-01.py` record the initial run with `--per-group 128 --benchmark 10000 --seed 6824`. The 256 random structures had 39,258 directed edges and the nine targeted structures had 5,718. Both panels matched every key and float32 component. The 10,000-row random benchmark took 2.075 CPU seconds and 22.858 wall seconds under contention.
- 17:17–17:19. `geometric_extrema.py` and `extrema-01.json` record the structure scan, incorporated into `--scan`. The baseline run with the reproduction command above gave `check-02.json`. The 4,096-row benchmark took 0.635 CPU and 0.688 wall seconds.
- 17:22. With the baseline still installed as `neighbors.so`, the prototype `neighbors-v2.cpp` and `neighbors-v2.so` were compared with the baseline using `PYTHONPATH=scripts python local/graph_build/compare-kernels.py`. `kernel-compare-01.json` records identical byte digests. The final variant skips an unused probe buffer insertion when the probe equals the full radius.
- 17:24. `check-03.json` records the final oracle run. Its fixture, geometry, stratified and targeted fields matched `check-02.json` exactly. The random benchmark generated 392,412 directed edges for 4,096 rows in 0.343 CPU and 0.346 wall seconds, approximately 11,821 graphs per wall second. Peak RSS for the entire verifier was 334,060 KiB. Timing depends on cache state and competing workloads.
- 17:26. `PYTHONPATH=scripts python local/graph_build/compare-final.py` generated `kernel-compare-final.json`. Across the same 4,096 random rows, the baseline, final, final and baseline kernels took 0.654, 0.341, 0.319 and 0.479 CPU seconds including hashing. The four byte digests of concatenated `z, src, dst, r` arrays were all `43ed521471a7fe7b55fd3a64bce1a23d48c52501a17a07a77a51638f7cd93163`.

The independent verifier additionally hashes each row index, entry ID, site count and edge count along with its arrays. Expected little-endian SHA-256 digests are `31359d8c9feeb06f93334a465096129a20ea2690b750e01eb22de15ee5d4fa72` for the stratified panel and `fe4761f6a155360ed9c7d91a0530109a27bfab7e4114af78d31c655b9298b97b` for the targeted panel. Agreement is measured on these panels against an independent implementation of the inspected conventions. Full-dataset graph identity and the original authors' training outcomes remain unverified here.
