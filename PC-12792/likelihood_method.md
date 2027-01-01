# Joint marked Poisson analysis

This note documents the self-contained numerical analysis in joint_likelihood.py for the SN 1987A IMB, Kamiokande-II (KII), and Baksan samples. It uses only event tables and response formulas printed in Fiorillo et al., arXiv:2308.01403, Appendix A--C. The script contains the public tables so a clean checkout can run without a project path.

For detector d, neutrino energy E_nu, and positron energy E_e = E_nu-Q, the detected true-energy rate is

s_d(E_e,t) = A r_d g(t+delta_d) f_nu(E_nu | Ebar, alpha) sigma_IBD(E_nu) eta_d(E_e),

where r_d=Np,d/Np,KII, A is the common source normalization (the full-burst KII count at a fixed reference spectrum), and g is normalized on non-negative source time. The spectral mark is the Gamma/alpha fit

f_nu(E) = [(1+alpha)^(1+alpha)/(Gamma(1+alpha) Ebar^(1+alpha))] E^alpha exp[-(1+alpha)E/Ebar].

The IBD cross section is Eq. (B1) of the source, including its weak-magnetism factor. The published efficiencies are used directly: IMB Eq. (A2), KII Eq. (A6), and Baksan Eq. (A9). For IMB, xi,zeta profile the additive +/-0.05 efficiency and +/-10% energy-scale systematics in Eq. (C6). The energy mark is convolved with a Gaussian of width E_sigma sqrt(E_e) (Table VI; 1.27, 0.60, and 0.72 MeV^1/2 for IMB, KII, and Baksan). The 35-ms IMB trigger dead time is represented by the 0.86 multiplicative factor used in Eq. (C4), obtained from 23 triggers in 5.6 s.

The time shape is a normalized cooling exponential plus an optional normalized Gaussian pulse:

g(t) = (1-f) exp(-t/tau)/tau + f phi(t;tp,sigma_p)/Phi(tp/sigma_p), for t >= 0.

The IMB offset is constrained to keep the background-free t=0 event after source start. KII and Baksan use the quoted broad clock boxes (KII +/-60 s and Baksan +20/-54 s), so pre-source marks are allowed to be background controls; fixed-clock controls bracket this non-identifiability. The offsets are nuisance coordinates, not synchronizations; no detector clock is treated as exact. For the source expectation, the event term is integrated over the complete modeled burst as in Eq. (C4), so mu_d=A r_d I_d/I_ref is independent of an unknown local clock offset. The all-event exposure uses the first-to-last KII span (0--23.814 s), while the late sensitivity subset is explicitly restricted to KII 9--13 s and Baksan 7--13 s. This avoids silently counting post-window marks against a shorter background exposure.

After Gaussian smearing, let q_d(E_obs) be the normalized detected energy mark and b_d(E_obs) the published low-energy background density. The marked non-homogeneous Poisson log likelihood is

log L = sum_d [-mu_d - B_d T_d + sum_i log{mu_d g(t_di+delta_d) q_d(E_di) + b_d(E_di)}].

The KII background is Eq. (A7) (integral 0.186889 Hz numerically); Baksan is Eq. (A10) (0.034468 Hz); IMB is treated as background-free after event-level muon rejection. All event energies remain marks, including low-energy and late events. The published source discussion identifies KII event 6 and events after 17 s as likely radioactive background and Baksan event 0 as historically discarded; the all-event fit deliberately retains them, while early and late subsets are sensitivity checks.

## Reproducibility and checks

Run:

    python3 PC-12792/joint_likelihood.py --quick

The script writes likelihood_results.json and likelihood_summary.txt. Random starts use the fixed map {all:0, early:101, late:202}. Numerical integrations use 800 true-energy and 401 reconstructed-energy grid points; direct event-mark quadrature is used during optimization. The independent validation.py generates marked Poisson realizations at A=8, tau=3.5 s, Ebar=15 MeV, alpha=2.3, and fixed offsets (0.25,0.30,5.30) s with the declared finite windows and profiles the amplitude with all shape and offsets fixed. In 120 replicates the nominal 95% likelihood-ratio interval covered 113/120 (0.9417), with exact Clopper--Pearson interval [0.8835,0.9762], mean estimate 7.9795 and standard deviation 2.586. This calibrates a fixed-shape amplitude kernel only; it is not a confidence level for the full nuisance fit or the real sparse data.

With the broad clock profile and mandatory fixed-clock candidates, the all-event cooling fit gives log L=-130.775819, A=23.459565, tau=2.102191 s, mean=11.541758 MeV, alpha=2.000000, and offsets (0,0,0) s. The selected fixed-template pulse gives log L=-128.010142, Delta TS=5.531353, f=0.124292, t_p=11 s, sigma=1.5 s. Its one-parameter fixed-template AIC difference is 2-TS=-3.531; the free three-parameter AIC reference is 6-TS=+0.469. The independent conditional profile audit finds a better feasible free pulse at log L=-126.736122, Delta TS=8.079394, Delta AIC=-2.079394, f=0.241195, t_p=8.043162 s, sigma=2.616202 s, tau=0.926865 s, all clocks zero. This is a finite conditional audit, not a global-optimum or mechanism claim. Fixed controls give (all offsets zero) Delta TS=5.559580 and (IMB,KII,Baksan)=(0,0,5.247) s Delta TS=3.705038. Early and late truncated fits are descriptive only and are not used to choose the conclusion.

Important limits are explicit: source fluxes are represented by a flexible analytic Gamma spectrum rather than a supplied Garching time series; IMB dead time is an average factor rather than a trigger-by-trigger history; Baksan/KII clock offsets are profiled but their exact absolute distributions are unknown; and the late subset is selected after looking at event times. The independent fixed-window Powell replay gives Delta TS=6.919 but Delta AIC=+0.919 with a fitted pulse center at 15.84 s, outside the 0--13 s KII window, so it is a window-tail sensitivity result rather than evidence for a pulse. The scan uses nominal chi-square references only; the background-only late-window calculation is a discrete tail diagnostic and is not source-vs-background significance.
