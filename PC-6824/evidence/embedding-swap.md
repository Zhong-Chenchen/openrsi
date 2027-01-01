# Matched-basis H embedding swaps

This diagnostic uses the completed 80- and 803-structure H-free fits with the same initialization seed, the same unlabelled 256-structure H probe, and the same 256-structure ID probe. It reads model checkpoints and structure species only. No H formation energy enters the script or the result. The code was written before this stage and run before the GPT-6.1 Terra continuation. The artifact is retained as an earlier model stage.

The first atom embedding is an affine map followed by LayerNorm and SiLU. For each fitted model, replace the H atom's preactivation with the value from the other model, or with the initialization value, while leaving every H-free atom unchanged. A rank-one edit in an H-only source-null direction verifies the replacement without changing any source-element preactivation. The ID probe is a negative control. Replaying the original H and ID predictions gave maximum H retrace gaps of 4.77e-7 and unchanged ID predictions.

On the fixed H probe, the model mean moved from -0.687155 to -0.615686, a change of 0.071469 eV/atom. The symmetric decomposition of the pre-LayerNorm swap was

| component | mean contribution | standard deviation | mean absolute value |
|---|---:|---:|---:|
| H embedding factor | 0.050741 | 0.031121 | 0.052141 |
| remaining network factor | 0.020728 | 0.470075 | 0.355938 |
| total model change | 0.071469 | 0.473931 | 0.358962 |

Using the post-LayerNorm/SiLU value gives 0.051545 and 0.019924 for the two factors. The interaction term is -0.031047 before normalization and -0.031660 after normalization. The two decompositions are symmetric averages of the four matched combinations. They describe this pair of checkpoints and probe predictions, not a target error or a causal site energy.

The first affine map diagnostic found no movement in the two H-active columns with zero source support. Their 512 float32 entries stayed identical in both final checkpoints. The shared null component changed, and its signed projection accounted for -0.039974 of the 80-row model's total H preactivation change and -0.078819 of the 803-row change. The first data gradient projection on the shared null was 1.67e-8 and 1.15e-8 relative to the Frobenius norm. The first AdamW update moved the shared-null projection by 3.19e-4 and 2.09e-4 in these runs. A source-invisible direction therefore changes through optimizer preconditioning even when its raw gradient is nearly orthogonal.

## Replay

Run the following commands from the PC-6824 directory.

    python scripts/check_pathways.py local/experiments/ref-80 local/experiments/ref-803 > local/replay/pathways-80-803.json
    python scripts/swap_embeddings.py local/experiments/ref-80 local/experiments/ref-803 local/replay/swap-80-803

The recorded swap report is [results/swap-80-803.json](../results/swap-80-803.json). The local report SHA-256 is c4d2a4919ab4da4a7f2fcf6d0872931d6543fcb9c9269c3937dfd222314afd8d, and the script SHA-256 is 68155e93adc75cfa66f9395f7d429e7075cf5f9ef3a24f0d459893128c21a3dd.

This early stage covered one seed pair and 256 probe structures. The December 31 continuation completed the 8,036 checkpoint, a matched-update control and the final label evaluation. [Prediction-locked results](scoring-results.md)
