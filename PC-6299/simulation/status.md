# Coordinator status, 2027-01-01 22:25 UTC+08

- Implemented and checked a true 2D-periodic Ewald sum for the planar 1/r
  potential with a uniform neutralizing sheet, and single-process Metropolis MC.
  Initial triangular energy per particle agrees with the NASA report to its
  6-decimal rounding. Independent Python snapshot energy checks of finished C++
  simulations agree to 5e-9 in total energy. Forces, scaling and Ewald-parameter
  independence also pass. All details and commands are in `simulation/log.md`.
- Finished 1000-sweep paired block g(r), vector S(k), and energy data for
  Gamma,N = (1,64), (5,64), (10,64), (10,100), (36,64), (36,100). The last
  two settings with N=64 Gamma=10 and N=100 Gamma=36 each have two seeds; all
  others have one. Every run has 3000 burn and 10000 production sweeps; one
  CPU thread, 20 or 50 sweep sample spacing, and 10 paired blocks per seed.
- Gamma 1 and 5 thermal energies agree approximately with NASA Table II. At
  Gamma 10,N=64 the two chain means are 0.7345 and 0.7501, pooled 0.74229 +/−
  0.00533 block SEM, while at N=100 0.74701 +/− 0.00393 (one seed). The source
  reports 0.75 to two decimals, based on original MC; the first chain discrepancy
  illustrates why one seed is weak. Gamma 36,N=100 g vs NASA VI has RMSE
  0.01179 over 50 rounded OCR data points; S vs NASA VII has shell RMSE 0.06024
  over 37 points with a 0.04 wave-number window. Source OCR images were not
  visually verified; keep these approximate.
- Gamma 10 g(N=64) vs g(N=100) RMS difference on 0.5<=r<=5 is 0.02517;
  Gamma 36 difference is 0.02322. These are combined sample and size differences;
  the N=100 at Gamma 10 and N=64 at Gamma 36 have only one seed. Full results
  and all commands are in `simulation/log.md` and `simulation/README.md`.
- The finite-N g normalization is `2*unordered_pair_count/(samples*N*n*shell)`,
  with n=N/A=1/pi, so fixed-N ideal-gas g=(N−1)/N. The same samples yield
  direct S(k)=|rho|²/N and the `joint.csv` pair and disk-J0 checks. No extra
  N/(N−1) factor is applied to g. Radial data stop at the largest inscribed disk.
- At Gamma=36,N=100, the first measured nonzero k=0.32989 gives
  c_sr=54.3±20.4 from direct OZ inversion, k=0.38093 gives 133.4±23.1. The
  errors are approximate block jackknife sampling errors only. This diagnostic
  illustrates the numerical problem when S is small; it does not establish
  exact directional anisotropy, HNC error, a bridge, or a thermodynamic limit.
- All requested MC runs have finished. The coordinator may integrate these
  outputs and conclusions; no further action is needed from the coordinator to
  complete this subtask.
