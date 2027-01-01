# Reusing the first scalar embeddings and linear projections

A single-threaded CPU check on 2026-12-29 at 17:47:56–17:48:06 UTC (2026-12-30 01:47:56–01:48:06 Asia/Shanghai) used a default randomly initialized ALIGNN on two fixed hydrogen-free structures. Both predicted values agreed exactly in float32 in this run. The relative L2 discrepancy over all parameter gradients was $8.516\times10^{-9}$. Mean forward-plus-backward CPU time was 198.57 ms for the original path and 157.25 ms for the shared path, a 1.26-fold ratio in this small pilot.

## Scope and implementation

Call `shared_forward(model, graph, elements)` from `scripts/shared_frontend.py` with the existing `ALIGNN`, `GraphBatch` and CGCNN element table. This function uses the same model parameters, graph and atom pooling. It shares only the first scalar-dependent operations within each forward pass.

For lengths and cosines separately, the function reinterprets each contiguous float32 array as int32 and computes the exact unique bit patterns with their inverse indices. Let $u_j$ be a distinct scalar and $p_i$ the associated index for occurrence $i$. With scalar embedding $f$ and the first edge projection $W$, evaluate

$$
h_j=f(u_j),\qquad b_j=W(h_j),\qquad
q_i=S(x_{s_i})+D(x_{d_i})+b_{p_i}.
$$

Here $S$ and $D$ are the original source and destination projections. The first atom convolution uses the radial embedding and the first line convolution uses the angle embedding. Both gather the projected values only after `edge_gate`. The residual uses $h_{p_i}$ and its context-specific update from $q_i$. Hence different endpoint pairs with the same scalar can acquire different states immediately. All subsequent alternating and graph convolutions operate on full individual records, with the original edge order, per-edge gates and normalized sums. Atom states, bond states and angle states retain their full cardinality. The code preserves distinct signed zeros and performs fresh deduplication on each invocation.

For deterministic row-wise functions the gathered values are identical in real arithmetic to evaluating $f$ and $W$ independently per occurrence. Differentiation of each gather adds its cotangents at the corresponding unique row, so the parameter gradients of shared $f$ and $W$ equal the sums over occurrences. PyTorch performs this accumulation automatically. Both the residual and the projected path remain connected to the autograd graph. Trainable outputs are recomputed after each parameter change. If geometry requires gradients, the inputs use a different dtype, or the model has zero alternating layers, the function calls the original forward path. The implementation assumes the inspected LayerNorm architecture. Per-occurrence random operations, batch-dependent normalization or custom hooks on the bypassed convolution wrappers would need separate analysis.

## Verification and timing

The run used PyTorch 2.6.0+cu124 on CPU with one intra-op and one inter-op thread, CPython 3.10.15 and NumPy 2.0.1. The host had 40 logical CPUs. The one-minute load average was 33.57 at 17:47:27 UTC and a 0.3-second CPU sample at 17:47:36 showed 18.7% idle time. The check ran at niceness 15.

- `torch.manual_seed(6824)` preceded construction of one default `ALIGNN()` with width 256, embedding width 64, 80 radial basis functions and 40 angle basis functions. Both paths used this same model with fixed parameters.
- The batch used cache rows 0 and 1. The test asserted that all nine atomic numbers differed from 1. The 140 directed bonds had 26 unique length patterns. The 2,384 line arcs had 280 unique cosine patterns.
- The backward pass supplied a fixed output cotangent $[0.75,-1.25]$. This tests a vector–Jacobian product with no labels, optimizer steps or training loop. The ordinary and shared passes produced non-null gradients for the same set of 102 parameter tensors. The comparison accumulated squared differences and squared reference gradients in float64.
- Both output vectors were $[-0.1814253330,-0.7796997428]$. The maximum absolute gradient difference was $4.09782\times10^{-8}$ in `edge_embedding.1.layer.0.bias`. The global relative L2 gradient discrepancy was $8.5156642\times10^{-9}$. The executable checks absolute output error below $10^{-5}$ and relative gradient error below $10^{-4}$.

Each path ran once for the numerical comparison before the timed original–shared–shared–original sequence. Inputs and the element table were prepared once. Timers started after clearing gradients. Each shared timing includes bit reinterpretation, both unique calls, inverse indexing and all contextual computations. CPU timing uses `process_time` and elapsed timing uses `perf_counter`.

| Order | Path | Forward CPU ms | Backward CPU ms | Combined CPU ms | Elapsed ms |
|---:|---|---:|---:|---:|---:|
| 1 | Original | 108.436 | 114.895 | 223.331 | 224.462 |
| 2 | Shared | 70.267 | 84.294 | 154.561 | 154.641 |
| 3 | Shared | 63.423 | 96.511 | 159.934 | 159.982 |
| 4 | Original | 80.044 | 93.768 | 173.813 | 173.832 |

Process high-water RSS was 528,452 KiB in each timed observation. This cumulative figure includes imports, both paths and the warm-up comparison. It cannot resolve path-specific peak memory. The timing has only two observations per path on the same small batch. Scalar duplication, CPU contention and matrix shape can all affect the observed ratio. Alternative reduction orders and shape-dependent kernels can cause floating-point drift over training. No training trajectory or generalization metric was assessed.

## Reproduction

Use the structural cache, JARVIS wheel and native library specified in `evidence/graph-check.md`. Run from the PC-6824 directory in the Python environment above.

```sh
mkdir -p local/graph_build/quotient
export TMPDIR=local/graph_build/quotient XDG_CACHE_HOME=local/graph_build/quotient
export TORCH_HOME=local/graph_build/quotient CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=scripts
nice -n 15 python scripts/shared_frontend.py
```

| Local artifact | SHA-256 |
|---|---|
| `scripts/shared_frontend.py` | `1dccb4a0ca94da838ae4ccd796767cf0e5cfc1eb10bba69ef6838b0c3e8b8a02` |
| `scripts/alignn_model.py` | `81aeff38643b96d8ad7ba67d239cef66bf59d80ca3138a5face3771ff4bd82a1` |
| `local/graph_build/quotient/shared-01.json` | `aad60d67d9c3a576027561701064e588688872e992c31b9edd66ec38cbb91f83` |
