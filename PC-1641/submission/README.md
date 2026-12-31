# PC-1641 · Partial result for expert review

**Can the directions of the three fourth-order transfers be inferred from the same low-order velocity statistics?** In a family of stationary solutions with jointly designed band forcing, two directions can be chosen independently while the third is fixed. The family matches all velocity moment tensors through order four and the force covariance. The construction exploits a spectral gap and nonlocal transfer. The result leaves open the behavior of a developed turbulent cascade with an independent drive. [Exact theorem and proof](../notes/stationary.md) · [Four-mode stability witness](../notes/stability_witness.md) · [Comparison with Bowman's plots](../notes/bowman_figure.md)

**What does an independent white drive constrain?** For positive Gaussian filters, the dissipation of the two-point quartic observables gives an explicit lower bound on the larger of positive S and negative B export, including the Galerkin projection correction. Removing the known drag covariance sharpens the pair condition. In the finite data the sharpened bound is positive at $K=20,24$ for all three records. Their residuals use the measured transfers, making the numerical result a consistency check. [White-noise identities](../notes/white_audit.md) · [Projection theorem](../notes/galerkin_tradeoff.md) · [Sharper inequality and table](../notes/viscous_bound.md)

**How can a reader check this?** From the PC-1641 directory, use Python with NumPy and SciPy and run the command below. It checks the earlier sign example, exact solutions, white-noise controls, nine representative spectra, 1,188 root calculations and the force and stability calculations. The regeneration commands for the full trajectories appear in the projection note. [Complete output](../check_output.txt) · [Log](../log.md) · [All results and references](../README.md)

~~~sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B verification/coordinator/check.py
~~~
