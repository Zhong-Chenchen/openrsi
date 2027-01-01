# Source-domain-equivalent H preactivation intervention

This is a new retrospective mechanism intervention started after the locked H scoring pass. The H labels are not read by the prediction-generation script and do not select elements, coordinates, checkpoints or variants. The resulting predictions are frozen before the separate scoring script reads the already archived H labels. The intervention uses the saved ref-80, ref-803 and ref-8036 checkpoints and their common 256-row H and ID probes.

## Fixed intervention set

The recovered H-free source alphabet has 85 elements

    3,4,5,6,7,8,9,11,12,13,14,15,16,17,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,89,90,91,92,93,94.

All 85 are used in ascending atomic-number order. The fixed named subset Li/Na/K, C/N/O/F is contained in this list. He (Z=2) is excluded because it is absent from the recovered H-free source alphabet. A final source_mean variant uses the arithmetic mean of the 85 source-element first-layer preactivations. No target label or target error enters this choice.

## Intervention definition

Let W be the first atom linear map including its bias coordinate, h the H feature vector, and q the vector with ones in source-invisible H columns 19 and 36 and zeros elsewhere. For each source element z define

    v_z = W x_z,       W_z = W + (v_z - W h) q^T / (q^T h).

The denominator is 2. Since every H-free source row x has q^T x=0, W_z x = W x for every source element. Since q^T h=2, W_z h=v_z. The implementation evaluates the same operation with a forward hook that replaces only H rows after the first linear layer. It checks the rank-one equality in float64 and checks that ID predictions are bitwise unchanged for every variant. The remaining LayerNorm, SiLU and graph pathway are evaluated normally.

For each of the three checkpoints, the script generates the raw H predictions for all 85 source elements and source_mean, plus one unmodified H prediction and one unmodified ID prediction. It writes the prediction matrix and hashes before any scoring. The separate scoring script then reports bias, MAE, prediction drift, and a label-free constant mean anchor for every variant. The anchor subtracts the variant's unlabelled prediction-mean difference from that same checkpoint's base H prediction.

## Falsifiable contrasts

The main test asks whether source-domain-equivalent representations give different H predictions and whether the direction of their mean drift changes with source size. The ID rows are a negative control and must remain unchanged. A second negative control is the base retrace. The scoring table records all variants, including variants that worsen H MAE and variants whose mean anchor fails to help.

The resulting rows are exploratory because this intervention was designed after the historical figures and after the earlier locked score. The predictions are generated without label access, and scoring is a separate post-lock operation. The result does not assign a physical site energy to any atom.
