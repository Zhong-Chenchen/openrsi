# Exact directed-bond quotient and scalar feature reuse

This structural audit ran on 2026-12-29 UTC, starting at 17:32 (2026-12-30 01:32 Asia/Shanghai). The 17:42 verification used 128 hydrogen-free and 128 hydrogen-containing OQMD structures. The source group retained 82.80% of directed bonds and 72.15% of line-graph records after refinement. H-containing structures retained 96.16% and 93.96%, respectively. The scope is geometric compression. All atoms are retained. This audit used structures and the H indicator only. [Audit output](../results/quotient.json)

## Definition and implementation

`scripts/quotient_graph.py` provides `q = quotient_graph(graphs[i])` for an entry of `CrystalGraphs`. Its `QuotientGraph` tuple holds `species, src, dst, length, bond_mult, left, right, cosine, angle_mult`. Lengths and cosines are NumPy float32 arrays. Species, indices and multiplicities are int64. The reference for graph and layer semantics was read locally from `scripts/alignn_model.py`, SHA-256 `81aeff38643b96d8ad7ba67d239cef66bf59d80ca3138a5face3771ff4bd82a1`. The script computes geometry independently and imports no model or optimizer.

For edge $e$ from $s_e$ to $d_e$ with float32 displacement $r_e$, let $l_e=\|r_e\|_2$. A line-graph arc $a\to e$ is present if $d_a=s_e$ and $a\ne e$. The distinct-ID check applies even to same-site image bonds. Reverse bonds remain eligible. The cosine is the CPU PyTorch float32 value

$$
c_{ae}=\operatorname{clamp}\left(\frac{\sum_j(-r_{a,j})r_{e,j}}{l_a l_e},-1,1\right).
$$

Initial classes use $(s_e,d_e,\operatorname{bits}(l_e))$. With current label $C_t(e)$, split each class by the full multiset

$$
H_t(e)=\{\!\{(C_t(a),\operatorname{bits}(c_{ae}))\mid a\to e\}\!\}.
$$

Labels are assigned to pairs $(C_t(e),H_t(e))$. Every strict refinement increases the class count, bounded by the number of directed bonds. An unchanged count certifies stability. The implementation sorts 64-bit words containing the source class and the exact cosine bits. It compares full byte strings and preserves multiplicities. Signed zero bit patterns remain separate. The stable partition is the coarsest stable refinement of the given initial partition. Indeed, any stable refinement must respect every earlier split by induction, since its finer incoming histograms can be summed into the previous labels.

For a stable class $B$, `bond_mult[B]` is its size. Each returned line record encodes source class $A$, destination class $B$, cosine $c$ and `angle_mult` equal to the count of $(A,c)$ **at one target representative** of $B$. Thus the original line-graph size is $\sum_j \text{angle\_mult}_j\,\text{bond\_mult}_{\text{right}_j}$. Using this product as a message weight at a single representative would overcount its incoming list.

## Real-arithmetic equivalence and numerical limits

Assume fixed float32 geometric inputs treated as real constants and the deterministic, row-wise LayerNorm architecture inspected above. Initially all members of a bond class have equal edge embeddings. Each angle embedding is fixed by its cosine. At the atom stage, equal bond-class endpoints imply equal source and destination states. Equal bond states therefore produce equal gates and edge updates. For incoming terms of multiplicity $m_j$, gate $w_j$ and neighbor value $v_j$, the per-channel normalized aggregate is

$$
\frac{\sum_j m_jw_jv_j}{\sum_j m_jw_j+10^{-6}}.
$$

Use `bond_mult` at the atom stage. At the line stage the gate and angle update depend only on the two current bond states and the angle state. For each triple $(A,B,c)$ all copies have equal angle states by induction. Stability gives the same multiplicity of each incoming $(A,c)$ for every member of $B$. Use `angle_mult` at this stage. The residual and row-wise normalization preserve equality. This establishes the invariant for each alternating block, the remaining atom convolutions and the unchanged atom-average readout. Multiplicity scales the numerator and gate denominator. It does not scale the residual or the additive epsilon.

As a real function of shared trainable parameters the compressed computation agrees with the expanded one at every parameter value under those assumptions. Derivatives therefore agree wherever defined, provided all reused embeddings remain attached to the same differentiation graph and gradients of repeated uses are summed. Independent per-copy geometry derivatives need extra bookkeeping. A learned embedding cached across parameter updates would be stale. Fixed scalar IDs and fixed radial-basis values can be cached, and the learned embedding can be evaluated once per unique value on each forward pass, with indexed reuse and summed gradients. Batch-dependent normalization or independent per-copy randomness would need separate treatment.

Float32 summation order, multiplying by integer counts in place of repeated addition, and shape-dependent matrix kernels can change rounding in forward and backward passes. This audit checked structural identities and a scalar gate counterexample. Parameter gradients, training trajectories, model throughput and prediction accuracy remain unmeasured here.

## Independent checks and counterexamples

The oracle builds a dense Boolean incidence matrix, removes its diagonal, and enumerates all surviving pairs. It uses Python counters of exact tuple keys and a sorted-key labeling independent of the packed-word implementation. For every sampled graph it checks the complete refinement count history and a bijection of final classes, all original endpoints and lengths, multiplicities, and each individual target's incoming histogram against its compressed representative. All 39,258 original directed bonds and 541,986 original line arcs passed these checks.

- **Lengths and endpoints alone can fail.** Take one site with two copies each of $\pm x,\pm y,\pm 2x$, where $x,y$ are orthogonal unit vectors. The 12 self-image bonds produce $12\cdot11=132$ arcs. Two initial classes split into three, each with four members. The representative incoming counts sum to 33. With $g(c)=\operatorname{sigmoid}(1+c)$, let the neighbor value equal 1 for long bonds and 0 for short bonds. A short $+x$ or $+y$ target receives short-bond gate sum $S=g(-1)+4g(0)+2g(1)$. Its long-bond gate sum $L$ equals $2[g(-1)+g(1)]$ or $4g(0)$, respectively. The normalized values $L/(S+L+10^{-6})$ are 0.34748294 and 0.36056860.
- **One split can fail.** A directed chain with forward bonds $0\to1$ of vector $2x$, $1\to2$ of vectors $x,y$ and $2\to3$ of vectors $x,y$, plus all reverse bonds, gives class counts $6\to7\to9\to10$. The two forward bonds at the far end see equivalent initial incoming lists. The earlier directional asymmetry propagates after the first split.
- **Rounding can merge distinct inputs.** Two parallel one-way bonds with lengths 1 and the next larger float32 value have no line arcs. Exact equality keeps both classes.

These constructed examples exercise the algorithm separately from the observed OQMD measurements.

## Observed counts

Sampling used `np.random.default_rng(6824)` without replacement from the ordered indices of `has_h == False` followed by `has_h == True`. The reported fractions are ratios of totals within each group. The equal group sizes are diagnostic sampling choices and do not estimate the natural H prevalence.

| Quantity | Hydrogen-free | Hydrogen-containing |
|---|---:|---:|
| Structures | 128 | 128 |
| Atoms | 815 | 2,107 |
| Directed bonds | 11,298 | 27,960 |
| Initial bond classes | 7,917 | 25,460 |
| Stable bond classes | 9,355 | 26,886 |
| Line arcs | 165,750 | 376,236 |
| Representative angle records | 119,596 | 353,529 |
| Structures with no line-arc reduction | 64 | 95 |
| Structures with 0, 1, 2, 3 strict splitting rounds | 23, 100, 5, 0 | 43, 73, 7, 5 |
| CPU seconds for quotient construction including geometry, excluding native graph loading and oracle | 0.295 | 0.447 |

### Scalar reuse before message passing

Each entry below counts distinct float32 patterns within a consecutive batch of the sampled order and sums those counts over the group. For example the 32-structure row sums four independent batches. These counts apply to lengths and cosines at the initial feature expansion. Subsequent contextual edge states can differ even for equal scalars.

| Batch size | Hydrogen-free lengths | Hydrogen-free cosines | H-containing lengths | H-containing cosines |
|---:|---:|---:|---:|---:|
| 1 | 2,357 | 26,136 | 8,392 | 109,011 |
| 16 | 2,357 | 24,844 | 8,391 | 108,164 |
| 32 | 2,351 | 24,341 | 8,391 | 107,935 |
| 64 | 2,351 | 23,887 | 8,389 | 107,628 |
| 128 | 2,334 | 23,485 | 8,385 | 107,220 |

In batches of 32, unique scalar evaluations would use about 20.8% of the original length rows and 14.7% of the original cosine rows in the hydrogen-free sample. The H-containing sample gives 30.0% and 28.7%. These are counts before indexing overhead and subsequent message passing.

## Reproduction and local records

From the PC-6824 directory, use the CPU graph library built as described in `evidence/graph-check.md` and the same structural cache. The verified environment used CPython 3.10.15, NumPy 2.0.1 and PyTorch 2.6.0+cu124 on CPU with one thread. Peak RSS was 443,844 KiB.

```sh
mkdir -p local/graph_build/quotient
export TMPDIR=local/graph_build/quotient XDG_CACHE_HOME=local/graph_build/quotient
export TORCH_HOME=local/graph_build/quotient CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=scripts
nice -n 15 python scripts/quotient_graph.py --per-group 128 --seed 6824
```

The pilot at 17:37 UTC used `local/graph_build/quotient/pilot.py`. The initial command placed `PYTHONPATH=scripts` after `nice` and failed to start Python. Moving the environment assignment before `nice` produced `pilot-02.json` and the two per-row files. The verified run at 17:42:09 UTC reproduced the pilot counts and added the independent audits and unique-scalar measurements. Its local output is `local/graph_build/quotient/audit-01.json`, SHA-256 `937420df8cd67c52e2a8ff4c615969b3c3d12911f49343fca008bbbf94ed9b22`. The audited `scripts/quotient_graph.py` has SHA-256 `a77b8758815a077fbe9463c4f3a93b930a42e46e6ecedcaedfd4cde133d0ecb1`.
