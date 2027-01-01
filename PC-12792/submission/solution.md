# Derivation and result

Let d index IMB, KII, and Baksan. For a neutrino spectrum with mean energy Ebar and Gamma alpha-fit parameter alpha, the source mark density is

    f(E_nu) = (1+alpha)^(1+alpha) E_nu^alpha exp[-(1+alpha) E_nu/Ebar]
             / (Gamma(1+alpha) Ebar^(1+alpha)).

With E_e=E_nu-Q, Q=1.293 MeV, the true positron event weight is

    w_d(E_e) = N_p,d f(E_e+Q) sigma_IBD(E_e+Q) eta_d(E_e).

The IBD cross section is the recoil and weak-magnetism expression in Eq. (B1) of 2308.01403. The trigger efficiencies are the printed detector fits. The reconstructed mark density q_d(E_obs) is obtained by convolving w_d with a Gaussian of width sigma_E=E_sigma,d sqrt(E_e), with E_sigma=(1.27,0.60,0.72) MeV^1/2. IMB uses the Eq. (C6) nuisance deformation, and the resulting source weight is multiplied by 0.86 to represent the documented average dead time.

The cooling time density is g_c(s)=exp(-s/tau)/tau for s>=0. The optional pulse is the unit-normalized Gaussian density truncated to s>=0, with center t_p and width sigma_p. The mixture is g(s)=(1-f)g_c(s)+f g_p(s). Each detector has an independent offset delta_d, so its source coordinate for an event at detector time t is s=t+delta_d. The offsets are nuisance coordinates and do not synchronize the detectors.

For a common source normalization A, the intensity in energy and time is

    lambda_d(t,E) = mu_d g(t+delta_d) q_d(E) + beta_d b_d(E),

where mu_d is the complete-burst source expectation obtained from the detector response, b_d is the published background density, and beta_d is one for IMB and a profiled positive scale for KII/Baksan. The marked Poisson log likelihood is

    log L = sum_d [-mu_d - beta_d B_d T_d
                   + sum_i log(lambda_d(t_di,E_di))].

The all-event KII exposure T_d is 23.814 s because the four marks after 17 s are retained as background-mixture marks. The main Baksan exposure is [-5.247,13] s, so event 0 is retained as a background mark and the exposure is 18.247 s. The late sensitivity subset uses fixed windows [9,13] s for KII and [7,13] s for Baksan. The source expectation is integrated over the complete normalized burst as in Eq. (C4); the finite local windows enter event selection and background exposure. A separate Powell implementation uses overlap integrals for a window-aware sensitivity check.

The current production fit and independent audit agree on cooling log L=-130.85208915 and free-pulse log L=-126.81957533, Delta TS=8.06502764 and nominal three-parameter Delta AIC=6-TS=-2.06502764. The feasible pulse point has f=0.241168, t_p=8.042113 s, sigma_p=2.614588 s, tau=0.927062 s, and all clocks zero. It is an audited finite-start conditional point, not a proven global optimum. Fixed-clock controls for the selected fixed template give Delta TS=5.5150 for all-zero offsets and 3.6873 for Baksan 5.247 s; that fixed template has one additional amplitude parameter and nominal AIC difference 2-TS. Earlier response-convention values -130.77581909 and -126.73612212 are historical and remain recorded in the log. The nonnegative boundary, clock nuisance and post-data template choice prevent a discovery interpretation.

A fixed grid with 24 (t_p,sigma_p) templates is an exploratory sensitivity family chosen after inspecting the data. Its chi-square comparison is only a nominal reference; nonnegative boundaries, unknown clocks, and width selection invalidate a discovery interpretation. The late-window calculation uses the full [7,13] s Baksan exposure and a discrete joint Poisson tail, and is a background diagnostic only.

The independent fixed-window Powell replay gives cooling log L=-116.79196076 and pulse log L=-112.95357191, Delta TS=7.676778 and Delta AIC=-1.676778. Its center is 8.773364 s in source coordinates and KII clock offset is 11.800863 s; it remains a sensitivity calculation and does not resolve the origin.

The 120-replicate validation uses the same detector response and finite-window overlap, with shape fixed at tau=3.5 s, Ebar=15 MeV, alpha=2.3 and A=8. It covers 113/120 intervals (0.9417), with exact Clopper--Pearson 95% interval [0.8835,0.9762]. This validates the one-dimensional amplitude kernel only. It does not calibrate the full shape, clock, background, and pulse search simultaneously.

The independent Akaho fallback template comparison and its full assumptions, statistics, sensitivities and limitations are given in [fallback.md](fallback.md). The 7--13 s common-proxy all-rank envelope is 0.0561; the newer exploratory last-rank calculation gives 0.03713 for normal and 0.01226 for inverted ordering. The selected window and test direction are post-data, and this does not exclude fallback as a physical family.
