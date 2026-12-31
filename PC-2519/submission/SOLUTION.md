# PC-2519: conditional closure obstruction and a finite-data budget test

## Claim and provenance

This is a **partial result**, not a derivation of the observed $-3/2$ spectrum or its onset. We reproduce the published [PC-8619 #13963](https://github.com/OpenRSI-Foundation/physics-commons/issues/13963) archived strong-activity spectra and reanalyze their cubic work. In that author's two datasets, the pointwise quasi-normal estimate used by [Mukherjee et al.](https://arxiv.org/abs/2207.12227) overestimates the magnitude of cubic shell work in the reported spectral range. On anchoring to the observed flux at the lower cut, its predicted net flux changes over that range are about 27 and 27 times the observed changes. The actual measured budgets reconstruct the flux changes to within a few thousandths. An independent short Fourier–Galerkin run corroborates one shell comparison, with substantial resolution and stationarity limitations. The earlier author supplied the datasets, their spectra and a signed-triad analysis; the cubic-closure audit and derivations below are our contribution.

We also establish exactly that the linearization about any **uniform** flock has no intrinsic oscillatory mode in its moving frame. A separate no-go statement applies to an idealized continuous spectral closure. Neither statement proves that a wave-like time cannot emerge about a nonuniform state; neither supplies an alternative transfer mechanism.

## 1. Equations and exact spectral budget

On a periodic square of side $L$, let
\[
 \partial_t u+\lambda(u\cdot\nabla)u=-\nabla p-\Gamma_0\Delta u-\Gamma_2\Delta^2u
 -(\alpha+\beta |u|^2)u,\qquad \nabla\cdot u=0.
\]
Fourier coefficients are normalized by area. For $k\ne0$ write $P_k=I-kk^T/k^2$, and set $P_0=I$. Define $e_k=|\hat u_k|^2/2$, $\gamma(k)=-\alpha+\Gamma_0 k^2-\Gamma_2 k^4$, and
\[
 T^a_k=\Re\big[\hat u_k^*\cdot(-\lambda P_k\widehat{u\cdot\nabla u}_k)\big],\quad
 T^c_k=\Re\big[\hat u_k^*\cdot(-\beta P_k\widehat{|u|^2u}_k)\big].
\]
The exact modal balance is $\dot e_k=2\gamma(k)e_k+T^a_k+T^c_k$. Shell summation gives $\partial_t E=T^a+T^c+2\gamma E$, with $2\gamma E$ understood as the actual shell sum when a bin has finite width. Incompressibility, periodicity and Parseval give the exact global identities
\[
 \sum_k T^a_k=0,\qquad \sum_k T^c_k=-\beta\langle |u|^4\rangle.
\]
No assumption of a constant interscale flux is involved. These identities are independently checked against physical-space integrals in [check_output.txt](../check_output.txt).

For a sharp low-pass set let $F(K)=\overline{\langle u_{\le K},-P(u\cdot\nabla u)\rangle}$: $F>0$ means flux **into** low modes, excluding $\lambda$. Denote by $L(K)$ and $C(K)$ the time-averaged cumulative linear and cubic work. Over a finite record of length $T$, the exact relation is
\[
 \frac{E_{\le K}(T)-E_{\le K}(0)}{T}=\lambda F(K)+L(K)+C(K).
\]
Thus, only when the endpoint drift is small is $F(K)\simeq-[L(K)+C(K)]/\lambda$. The prior archived arrays contain $F,L,C$ in exactly this convention. Our new simulation writes $\Pi(K)=-\lambda F(K)$ and therefore negative $\Pi$ represents the same upscale transfer.

## 2. Quasi-normal closure audit: full computation

The 2022 paper's quasi-normal approximation is
\[
 C_{\rm QNA}(k)=-8\beta E_{\rm tot}E(k),\qquad E_{\rm tot}=\frac12\langle|u|^2\rangle.
\]
For example, homogeneous isotropic zero-mean Gaussian velocity with component variance $E_{\rm tot}$ yields this factor by Wick contraction. The closure is an approximation, not an identity for a general active state; finite means, anisotropy, non-Gaussian statistics, and correlations can all matter.

For the prior datasets, shell center $k_m=m\Delta k$, cut $K_m=(m+1/2)\Delta k$, and $E_{\rm tot}=\Delta k\sum_j E_j$. The actual cubic shell-work density is
\[
 C_m=\frac{C(K_m)-C(K_{m-1})}{\Delta k},\qquad
 R_m=\frac{C_m}{-8\beta E_{\rm tot}E_m}.
\]
Both numerator and denominator are negative in the ranges reported. We use the same time mean in all quantities and the prior author's pre-specified `shells[1:-1]`; no fitted parameters are used.

To avoid assuming this closure below the fitted interval, let $m_0$ be its first shell and **match the flux to its observed value at $K_{m_0}$**. The predicted change to $K_m$ is
\[
 \Delta F_{\rm QNA}(K_m,K_{m_0})=-\frac{L(K_m)-L(K_{m_0})+
 \Delta k\sum_{j=m_0+1}^{m}C_{\rm QNA}(k_j)}{\lambda}.
\]
The observed change is $F(K_m)-F(K_{m_0})$; replacing $C_{\rm QNA}$ by measured cubic work gives the corresponding measured-budget reconstruction. This comparison assumes approximate stationarity only for the *difference* in energy below the two cuts.

| archived run | grid / box | shell-center range | $R_m$ range (median) | observed $\Delta F$ | measured-budget $\Delta F$ | QNA $\Delta F$ | QNA / observed |
|---|---|---|---|---:|---:|---:|---:|
| c | $320^2$, $L=12.8$ | 1.9635–7.3631 | 0.6472–0.8199 (0.7246) | .0559353 | .0540792 | 1.51216 | 27.034 |
| d | $480^2$, $L=20$ | 1.8850–7.5398 | 0.6428–0.8217 (0.7190) | .0642674 | .0611050 | 1.70539 | 26.536 |

For c/d, the relative Euclidean residual between $F$ and the measured cumulative-budget reconstruction over these cuts is 1.76%/1.40%. The mean $E_{\rm tot}$ is 4.88471/4.89932. In case d, $u_{\rm rms}=\sqrt{2E_{\rm tot}}=3.13028$, whereas the homogeneous-flock amplitude $v_0=\sqrt{|\alpha|/\beta}=\sqrt{12}=3.46410$; they are not interchangeable. The previously reported fitted slopes are $-1.5548/-1.5224$ for $E$ and $+0.3618/+0.3779$ for $F$; those are **prior results** reproduced here, not independent new measurements. The four consecutive blocks give $R_m$ ranges 0.6405–0.8339 and 0.6389–0.8339. The observed endpoint flux changes fluctuate (c: 0.0138–0.0865; d: 0.0234–0.1364), while QNA gives 1.37–1.65 and 1.61–1.84 in those same blocks. Individual blocks are not assumed steady and are not confidence intervals.

As an additional check including the low-$k$ region, if QNA is substituted all the way from $k=0$, the *median* reconstructed flux is 62.23/63.55 times the observed one. That larger comparison makes an extra assumption about unreported low-$k$ shells; the boundary-matched test in the table does not. At the d midpoint, $k_m=4.71239$, $K_m=4.86947$, direct $F=.145425$, actual-budget reconstruction $F=.146435$, and all-shell QNA reconstruction $F=9.17375$. Thus a moderate relative error in the cubic term becomes a very large flux error when linear and cubic work nearly cancel. The computation and all shell values are in [qna_reanalysis.log](../results/qna_reanalysis.log); independent scalar loops reproduce the midpoint and d's 26.536 factor in [qna_crosscheck.log](../results/qna_crosscheck.log).

The independent $L=20$, $N=384$ run gives $R_3=.67131$, positive low-side $F=.14470$, and measured/QNA budget reconstructions .13743/8.40338 at shell 3. Matching at cut 2.5 and integrating shells 3–7 gives observed/measured-budget/QNA flux changes .03571/.04083/1.45697, respectively. Its low-frequency energy changes over the time window, so this is a **limited cross-check**, not a precision estimate. It is consistent with the physical-space identity $\sum T^c=-\beta\langle|u|^4\rangle$ to about $3\times10^{-14}$. The source fields themselves are not included in the prior summary data; therefore the reanalysis cannot independently validate their DNS integration, resolve spatial anisotropy, or attribute the discrepancy to a particular non-Gaussian mechanism.

## 3. What the geometric-mean ansatz does and does not predict

Use the prior convention $F$ and define $v_0=\sqrt{|\alpha|/\beta}$, $\tau_e=(k^3E)^{-1/2}$, $\tau_a=(kv_0)^{-1}$, and the ansatz $\tau_g\propto(\tau_e\tau_a)^{1/2}$. Overall $k$-independent factors, including conventions for $\lambda$, are absorbed in the proportionality constant. If $E=A k^\delta$ and $F\propto kE/\tau_g$, then
\[
 \tau_g\propto A^{-1/4}v_0^{-1/2}k^{-(5+\delta)/4},\quad
 F\propto A^{5/4}v_0^{1/2}k^{(9+5\delta)/4}.
\]
Consequently $\delta=-3/2$ implies $\tau_g\propto k^{-7/8}$ and $F\propto k^{3/8}$, but the ansatz *alone* leaves $\delta$ undetermined. A comparison of those three slopes is therefore not three independent predictions. The prior #13963 paper makes the same important caution: direct equal-time transfer and a fast advection norm do not measure phase decorrelation, and a swept-time shape can fit comparably well.

There is also an exact **conditional incompatibility** in the continuous shell-budget approximation. Assume on a nonempty open interval that $E=A k^{-3/2}$, $F=B k^{3/8}$ with $A>0$ and $B\ne0$, $E_{\rm tot}$ is a constant, stationarity holds, and $C=C_{\rm QNA}$. Dividing the stationary source by $E$ gives
\[
 2(-\alpha-4\beta E_{\rm tot}+\Gamma_0k^2-\Gamma_2k^4)
 =-\frac{3\lambda B}{8A}k^{7/8}.
\]
Let $D=k\partial_k$. The operator $D(D-2)(D-4)$ annihilates the polynomial on the left but multiplies $k^{7/8}$ on the right by
\[
 (7/8)(7/8-2)(7/8-4)=1575/512\ne0.
\]
Thus the assumptions cannot all be exact. This is a statement about a continuous closure on an interval, **not** a no-go theorem for approximately scaling discrete shells of the original periodic PDE. The finite-data test in Section 2 is independent of taking such a continuum limit.

The $-3/2$ exponent also resembles an Iroshnikov–Kraichnan dimensional form, but that analogy conventionally uses a weak-wave transfer time $\tau_{\rm tr}\sim\tau_e^2/\tau_{\rm wave}$ and an approximately constant flux. To see the distinction, put $u_k^2\sim kE(k)$, $\tau_e\sim(k u_k)^{-1}$ and $\tau_{\rm wave}\sim(c k)^{-1}$; a constant $\epsilon\sim u_k^2/\tau_{\rm tr}$ then gives $E\sim(\epsilon c)^{1/2}k^{-3/2}$. Neither that time law nor its premises follow from the above geometric mean, and an active system with distributed production and damping need not have constant flux.

## 4. Uniform-state linear modes

At the zero state, a divergence-free Fourier perturbation has real growth rate $-\alpha+\Gamma_0k^2-\Gamma_2k^4$. Let $U$ be a uniform flock with $|U|^2=-\alpha/\beta$ and let $v\perp k$, $k\ne0$. Linearization gives
\[
 \partial_t\hat v=\left[-i\lambda U\cdot k+\Gamma_0k^2-\Gamma_2k^4\right]\hat v
 -2\beta P_kU\,(U\cdot\hat v).
\]
In two dimensions the divergence-free subspace for nonzero $k$ is one-dimensional, and its eigenvalue is
\[
 s(k)=-i\lambda U\cdot k+\Gamma_0k^2-\Gamma_2k^4-2\beta|P_k U|^2.
\]
Changing coordinates to the frame moving at $\lambda U$ removes the only imaginary term. The independent conventional-advection finite-difference check uses $U=(2,0)$ and $k=(3,4)$: $s=-1.491953125-21i$, numerical error $1.37\times10^{-10}$. The comoving imaginary residual is $5.0\times10^{-11}$. This result concerns uniform backgrounds; nonuniform states, finite-amplitude collective modes, sweeping and emergent phase correlations remain possible.

## 5. Original simulations and observed times

We solve the equation with exactly dealiased cubic products, a fourth-order exponential integrator, and solenoidal/Hermitian enforcement at each step. [DATA.md](DATA.md) gives every coefficient, run, seed, output and sample interval. The 2022 parameters have $\Gamma_2=9.1125\times10^{-5}$; the 2026 defaults use $9\times10^{-5}$. With the latter, $\alpha=-6$ gives $Re_{\rm act}=10.3243$, compared to the reported empirical threshold $9.6\pm12\%$ in the [2026 paper](https://arxiv.org/html/2609.39999v1). The same formula gives 10.7163 for the 2022 strong parameters and .0496125 at $\alpha=-1$; it does not by itself prove that an under-resolved finite box realizes either regime.

The original $L=20$ strong run is not grid converged. Over the same $t=4$–12 window, shells 1–4 have slope +2.228 at $N=256$ and −1.558 at $N=384$; the four $N=384$ two-unit blocks range from −1.779 to −1.197. Different grids use different initial fields even though the seed number is the same. Continuing the $N=384$ run to $t=16$–24 gives half-window energies 4.857 and 4.947, with the $k=3$–10 slope −1.767; the sampled power integral still has a sizable discrepancy compared with the small endpoint energy change. The independent $L=8$, $N=256$ strong and weak runs yield $k=3$–10 slopes −1.738 and −0.379, but the strong mean total energy changes from 4.853 to 5.181 between halves. Its $t=16$–24 continuation has almost constant total energy but a sign-changing mean flux across the fitted shells; a log fit of its flux magnitude does not establish one transfer regime. These are finite-run diagnostics, not estimates of a universal exponent or a crossover.

For direct dynamics, we also measure demeaned temporal autocorrelations of selected Fourier-velocity modes, advective forcing modes, and fluctuating cumulative flux. In the time-fine $N=256$ strong continuation ($\Delta t_{\rm sample}=.002$), at $k=3$ their first $1/e$ crossings are .1751, .03189 and .02609, while $kE/|\Pi|=.4066$ and $\lambda kE/|\Pi|=1.4231$. At $k=7$ the corresponding values are .07405, .02191, .01753, .5511 and 1.9288. The first three are **Eulerian** correlation times and the latter two are distinct flux-to-energy ratios. The strong run is under-resolved and these observables need not measure a causal scale-to-scale transfer time; sweeping can shorten Eulerian correlations. The PC-1653 accepted result [#14849](https://github.com/OpenRSI-Foundation/physics-commons/issues/14849) already treats Eulerian/Lagrangian temporal spectra and sweeping. We do not claim that topic as a new discovery.

## 6. Numerical verification and open work

Direct sparse Fourier convolution agrees with both projected nonlinear terms to $6.2\times10^{-17}$ or better; an independent componentwise-advection implementation agrees with the rotational form to $5.6\times10^{-17}$. An independent DOP853 solution shows step-halving error ratios 12.36, 15.62 and 15.90. From the same saturated $N=256$ state, integrating 0.1 units with steps .004, .002 and .001 gives successive relative field differences .004976 and .0002967, ratio 16.77. These are short-time convergence tests, not bounds on chaotic long-time statistics. The transient failures before per-step constraint enforcement and the initial overly strict test threshold are retained in the research log and redacted raw logs.

To answer PC-2519, one still needs reproducible large-grid and large-box strong/weak ensembles with long stationary windows, directly measured phase-resolved scale transfer or controlled removal of sweeping, and a closure predicting both the transfer time and slope without assuming either. The present evidence rejects neither all quasi-normal variants nor approximate scaling, and it does not establish an alternative universal law.
