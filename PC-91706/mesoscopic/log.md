# Mesoscopic estimate work log

## 2027-01-01 20:01–20:05 UTC

Read the archived 20:00 UTC problem, issue search, #18690 pinned proof, the participation instructions, the local proof and #18684 comparison. The earlier local centroid law, vanishing-deficit criterion and equality reduction are already covered by #18690. The stronger precursor in #18690 gives Δ≥2L(1−A+A_D)+o(1), so merely rewriting that at its original radius is not claimed as a new theorem.

Baseline reproduction, from the PC-91706 directory:

    python3 -B submission/check.py && python3 -B submission/independent_check.py && python3 -B virial/check.py && python3 -B examples/kernel_check.py && python3 -B examples/radial_energy.py --power 18 --replicates 8

The first three checks exited successfully. The first printed 2.149941562 for both reflected initial energy estimates. The second printed `PASS: independent moment and kernel checks`. The third reproduced the angular-kernel and virial checks, including the 1/4 unit-disk logarithmic energy. The fourth failed with `ModuleNotFoundError: No module named 'scipy'`, and the final command did not run due to `&&`. `/usr/bin/python3` is the current interpreter. The repository's previous output used Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1. `ls <home>/miniconda3/envs` failed because that directory does not exist. No dependency was installed. The pre-existing check_output.txt was not overwritten.

To extend #18690, first considered a fixed radial/axial decomposition of its O(1/√L) disk bound. It is an algebraic corollary of the stronger precursor and does not alone constitute an independent theorem. Then considered an arbitrary mesoscopic axial threshold ε^a with 0<a<1/2. The concentration disk has radius √ε and its center may have radial shift O(1/L), so the axial median is used to avoid assuming that shift is smaller than ε^a. On separated core–tail pairs the logarithmic loss is (1−a)L, not L. Integrated that observation over all intermediate scales and included the global radial penalty. The upper-bound derivation assumes #18690's concentration, rearrangement and kernel estimates, and needs independent expert review.

A subtle cutoff point arose in the layer-cake step: near s=L/2 the axial threshold 2e^(−s) is smaller than 4√ε. That final interval has length log 2, and its weighted tail is O(1/L), so omitting the extra restriction incurs O(1/L), as shown in the proof.

Independent algebraic coefficient check:

    python3 -B mesoscopic/check.py > mesoscopic/check_output.txt

Exit 0. The exact unit-disk/annulus logarithmic interactions and their limit are recorded in the script. For a=0.3 and L=10000 the calculated deficit is 0.979904359, approaching the predicted 0.980000000. This is a static planar example, not a smooth compact initial Euler family or a dynamical sharpness proof.
