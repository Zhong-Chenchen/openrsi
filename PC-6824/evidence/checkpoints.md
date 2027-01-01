# Source-only ALIGNN diagnostics before the published turn

These experiments use actual H-free structures and formation energies, with the 25-epoch architecture, sampling plan and reconstructed hyperparameters documented separately. Each size starts independently from the same seed 123. The two sets are nested for draw 0. Both had 16 structures per update, with gradients accumulated over microbatches for memory. The first two fits ran on one CPU thread each using the unreduced model. The first graph implementation is fixed by revision 1c83926. [Experimental settings](design.md) · [Original implementation audit](protocol.md) · [Graph and kernel checks](graph-check.md) · [DGL comparison](../results/dgl_check.json)

## Fit diagnostics

The ID probe contains 256 H-free holdouts. The second probe consists of 256 H-containing structures without labels. Both use a NumPy RandomState(6824) permutation of the H-free holdout followed by one permutation of the H population. Each row below is one final model. The train column averages minibatch MAE online during the last epoch. The dashed ID curve from S19 is a representative ID series with unspecified element identity. Differences use the probe minus that series. All reported energies are eV/atom.

| Train n | Updates | Train | Probe ID MAE | S19 ID | Difference | Probe ID bias | H predictions, mean | H predictions, SD |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 80 | 125 | 0.033362 | 0.373234 | 0.462339 | −0.089105 | −0.085960 | −0.687155 | 1.008973 |
| 803 | 1,250 | 0.016244 | 0.231016 | 0.233574 | −0.002559 | −0.047358 | −0.615686 | 0.896661 |

The mean H prediction increases by 0.071469 between the fits. Over this fixed probe the change in mean signed error must be the same, independently of the unknown target values. The ID prediction mean also increases by 0.038601. These diagnostics occur well below 8,036, the minimum on the published H curve. They supply a local implementation comparison. They cannot establish the sign of either H bias, the H MAE, the behavior at larger N or an expected slope. [80-row report](../results/ref-80.json) · [803-row report](../results/ref-803.json)

## The first affine map

Use the same $s,q,r$ basis for both runs, computed on all 85 H-free elements. Recreate the initial weights, the first shuffled 16 examples, the first MSE gradient $G$ and the actual first AdamW step. For final preactivations define $D=W_{\rm final}-W_{\rm init}$. Report Euclidean norms and the signed contribution $\langle Dr,Dh\rangle/\|Dh\|^2$. This scalar is a projection in the initial hidden channel basis. A negative value means motion opposed to the total preactivation change in that projection. Layer normalization and all downstream computations intervene between this quantity and the energy. [Feature geometry](support.md) · [Script](../scripts/check_pathways.py) · [Both numerical records](../results/pathways-80-803.json)

| Train n | $\|G r\|/(\|G\|_F\|r\|)$ | First $\|\Delta W r\|$ | $\|Ds\|$ | $\|Dq\|$ | $\|Dr\|$ | $\|Dh\|$ | Signed r projection |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 80 | 1.67e−8 | 0.00031919 | 0.196997 | 0 | 0.020556 | 0.188530 | −0.039974 |
| 803 | 1.15e−8 | 0.00020924 | 0.491126 | 0 | 0.048758 | 0.454209 | −0.078819 |

Under the separate sample-specific alphabets, the ranks are 57 and 59 and the corresponding residual motions are 0.020080 and 0.047916. The first data gradient is orthogonal to the shared null direction in exact arithmetic. A measurable null-direction displacement occurs immediately after the optimizer step. The two completely unsupported columns behave differently. All 512 entries were unchanged in both final checkpoints. The exact-arithmetic decoupled decay factors from the OneCycle schedules would have been 0.9999993725 and 0.9999936800. Every per-step factor rounds to 1 when cast to float32 in this implementation. These measurements rule out direct movement of those two columns as a cause of any output change between these particular models. Their fixed values still affect downstream computations.

~~~sh
python scripts/check_pathways.py local/experiments/ref-80 local/experiments/ref-803 > local/replay/pathways-80-803.json
cmp results/pathways-80-803.json local/replay/pathways-80-803.json
~~~
