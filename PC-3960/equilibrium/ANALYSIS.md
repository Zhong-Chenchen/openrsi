# Finite-window analysis and reproduction

`analyze_runs.py` reads the original saved `.npz` trajectory diagnostics.
It refuses to overwrite its output directory. It expects the three saved
targets to be `(1,0,0)`, `(0,1,0)`, `(0,0,1)`, the low-band energy and
helicity to use the same integer sphere `0<|k|≤kf−1`, and the diagnostic
series to contain the requested window. Only the original samples within
`40≤t<80` are used for window statistics. The integrated energy budget
uses the additional `t=80` endpoint if present.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python equilibrium/analyze_runs.py --output-dir equilibrium/replay-analysis \
  dns/runs/abc-k3-n24-t80.npz dns/runs/cba-k3-n24-t80.npz \
  dns/runs/abc-k4-n24-t80.npz dns/runs/cba-k4-n24-t80.npz \
  dns/runs/abc-k5-n30-t80.npz dns/runs/cba-k5-n30-t80.npz \
  dns/runs/abc-k4-n32-t80.npz dns/runs/cba-k4-n32-t80.npz
```

The principal equilibrium comparison first averages `E_low,H_low` over the
window, then fits one canonical equilibrium on the *same* finite sphere.
The secondary sensitivity applies the fit to each saved sample, takes the
mean predicted velocity and acceleration variances, and forms their ratio.
These are different statistical models. The time-domain diagnostic is
`τ=sqrt(<|u_k|²>/<|du_k/dt|²>)`, averaging over time and target vectors
before the ratio; the helical channels use `P_±` on both u and du/dt. The
normalization printed as `normalized_tau` is `k sqrt(2 E_low) τ`, with
`|k|=1` here. The quantities are instantaneous curvature proxies unless
stationarity and differentiability have been established.

The coherent fraction is `Σ_targets |<u_k>|² / <Σ_targets |u_k|²>`, and
the centered proxy subtracts the finite-window means of u and du/dt before
forming the same variance ratio. No averaging in space of physically distinct
target phases is performed. Every temporal block is centered by its own
mean, so short blocks can give biased centered proxies. Block standard
errors are `std(block estimates, ddof=1)/sqrt(number of blocks)`. The report
includes 4 ten-unit blocks and 5, 10, 20 block partitions of the full window;
they are descriptive sensitivity checks, not independent or guaranteed
confidence intervals. Compare them with the two half-window drifts before
interpreting apparent precision.

`rhs_cross.csv` and `results.json` hold the complete real and imaginary
Gram matrices for target helicity total, plus and minus. The groups are
low/low (`LL`), low/forced (`LF`), forced/forced (`FF`), low/remainder
(`LH`), forced/remainder (`FH`), remainder/remainder (`HH`) and viscosity.
The remainder includes **all** retained modes other than the low sphere
and six forced vectors, including unforced modes just below kf. Matrix entry
`a,b` is `<g_a · g_b*>`; the physical variance contribution of an unordered
off-diagonal pair is twice its real part. The matrix total equals the
variance of the *complete* RHS, so negative interference is not a negative
energy or a probability. Source-sign records occur at every fifth diagnostic
sample and are analyzed at their own times. Their labels `--,-+,+-,++`
refer to the ordered signs of the advecting p and advected q modes. Because
the FH class includes both forced/remainder orderings, these positions are
not individually synonymous with "forced sign" and "remainder sign".

`edge_energy_fraction` is the ratio of energy in the code's outer Cartesian
slabs to total energy. The `kmax_eta_inscribed` diagnostic uses the
largest integer axis retained by the dealiased grid and
`eta=(ν³/<dissipation>)^(1/4)`. Its common isotropic-turbulence use is a
rough resolution indicator; it is not a proof of convergence or a direct
measurement of the dissipation scale in a finite coherent flow. Energy
budget agreement, time-step convergence over a short interval, and
near-equal mean injection and dissipation are likewise not proofs of a
stationary distribution or a continuum solution.

`stationarity_audit.py` records a separate finite-window check. For fixed
start times integrated over `[a,b]`, differentiable u and
`D=(b−a)⁻¹∫|du/dt|²dt`, integration by parts gives

```text
−(b−a)⁻¹ ∫ Re[u* · d²u/dt²] dt = D − B,
B = [Re(u* · du/dt)]_a^b / (b−a).
```

It applies to the right curvature of the fixed-start average correlation,
assuming the trajectory exists beyond the upper endpoint. The recorded `D`
uses trapezoidal quadrature at saved diagnostic times; `B` is the directly
saved endpoint value. A large B/D shows why `sqrt(U/D)` should be called
an RHS proxy on that finite record, not that the underlying flow is proven
nonstationary. The difference disappears only after an appropriate
stationary/ergodic limit or another justified boundary argument.

The source PDFs and derivation, including the distinction between the 2017
paper's half-height correlation times and these parabolic times, are
described in `DERIVATION.md` and `log.md`. The outputs are numerical
diagnostics from saved fields, not digitized reproductions of the paper.
