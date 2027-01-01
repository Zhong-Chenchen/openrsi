# Stokes response, spectra, and the observable mismatch

The 2312.08091 channel calculation uses the sPTT conformation tensor c and the streamwise velocity v. Its dimensionless momentum equation is (paper source, Eq. (2))

\[
 \mathrm{Re}(\partial_t v+v\!\cdot\!\nabla v)
 =-\nabla p+\beta\nabla^2v+{1-\beta\over\mathrm{Wi}}\nabla\!\cdot c+f_{\rm ext},
 \qquad \nabla\!\cdot v=0 .
\]

For an unbounded or triply periodic domain, a nonzero Fourier mode k can be projected with

\[
 P_{i\ell}(k)=\delta_{i\ell}-{k_i k_\ell\over k^2}
\]

to remove pressure. With c' denoting the fluctuation about the x,z,t mean profile, the familiar periodic response is

\[
 \widehat v_i(k,t)={1-\beta\over\beta\,\mathrm{Wi}}
 {i\over k^2}P_{i\ell}(k)k_j\widehat{c'_{\ell j}}(k,t)
 +\widehat v_i^{\rm ext}(k,t) .
\tag{D1}
\]

Equation D1 is not a mode-by-mode prescription for the wall-bounded channel: only x and z are periodic, while y has no-slip walls. The exact channel statement uses the Leray projection P_NS onto solenoidal fields with zero normal trace. The no-slip Stokes operator A_S=-P_NS Delta imposes the full zero velocity on its operator domain:

\[
 \beta A_S u'={1-\beta\over\mathrm{Wi}}P_{NS}(\nabla\!\cdot c'),
 \qquad
 u'={1-\beta\over\beta\,\mathrm{Wi}}A_S^{-1}P_{NS}(\nabla\!\cdot c') .
\tag{D1-channel}
\]

After Fourier transforming only x and z, each (kx,kz) block is a y-dependent no-slip Stokes boundary-value solve. The scalar k^2 inverse in D1 is only the unbounded/triperiodic analogue or a local scaling mnemonic. At nonzero Re the projected equation instead contains Re P_NS(\partial_t u'+u\!\cdot\!\nabla u') and is not instantaneous; the Stokes expression is the Re-to-zero response. The external pressure-gradient forcing and laminar profile are spatially uniform in x and therefore do not enter kx>0 fluctuation spectra.

The actual 1D spectra in 2312.08091 are

\[
 E_{u'u'}(k_x)=\left\langle\int dk_z\,|\widehat{u'}(k_x,0,k_z)|^2\right\rangle_t,
 \qquad
 S_c(k_x)=\left\langle\int dk_z\,|\operatorname{Tr}\widehat{c'}(k_x,0,k_z)|^2\right\rangle_t .
\tag{D2}
\]

If the angular tensor factor P_{i ell} k_j and the ratio between the relevant stress component and Tr c' vary slowly across a scaling interval, D1 gives an amplitude factor |v| proportional to k^(-1)|c'| and hence the conditional power relation E_u'u'(k_x) proportional to k_x^(-2) S_tau(k_x). It predicts S_tau proportional to k_x^(-2) for the reported E_u'u' proportional to k_x^(-4). The digitised Fig.3 curves give reference slopes -4.000 and -2.300; fits to the Wi>=90 means over 1<=k_x<=10 give velocity [-4.16,-4.09] and trace [-2.53,-2.28]. Thus the observed -2.3 is a finite, reproducible departure from the scalar Stokes estimate. The departure can arise from the pressure projector, tensor-component/trace cancellation, k_z integration, line-versus-shell geometry, center-plane conditioning, stress diffusion, and intermittent time weighting. This conditional relation is not an identity without testing those factors.

Total trace and trace fluctuation must be kept separate. The field decomposition in the paper is c=<c(y)>_{x,z,t}+c'; Tr<c(y)> has no nonzero k_x modes, so subtracting the mean changes only k_x=0. At nonzero k_x, a plotted total trace and Tr c' coincide mathematically, but the zero mode and any finite-window leakage do not. The reported spectral slope is therefore a fluctuation slope, not a scaling law for the mean polymer stretch or for the maximum trace.

The 2611.11953 frontogenesis paper studies a different observable and a different spectral integration. It defines B=C^(1/2), then a 3D shell-integrated conformation spectrum

\[
 E_p(k)=\int_{|k|=k}\left\langle\widehat B_{ij}\widehat B_{ij}^{*}\right\rangle dS_k .
\tag{D3}
\]

For a codimension-one front with R=Tr C-3 and local amplitude-thickness law R_f(ell) proportional to ell^(-a_bar), its measured a_bar approximately 1/2 gives S_2,B(r) proportional to r^(1-a_bar) and therefore E_p(k) proportional to k^(-(2-a_bar))=k^(-3/2). Its Stokes argument then gives E_f(k) proportional to E_p(k)^2/k proportional to k^(-4). This is a shell spectrum of the square-root tensor B in homogeneous Oldroyd-B/FENE-P DNS; it is not the channel line spectrum of Tr c' in D2. A numerical equality between -3/2 and -2.3 would conflate B versus Tr C, shell versus line integration, and 3D versus center-plane conditioning.

The same paper makes the intermediate force observable explicit in its Eqs. (16)-(20). It defines the solenoidally active stress Theta_i=i P_{i ell} k_j f_1 C_{ell j}/k and its shell spectrum E_Theta. Its Eq. (17) is

\[
 E_f(k)\simeq \left({\mu_p\over\mu_f\tau_p}\right)^2 {E_\Theta(k)\over k^2},
\]

where the square applies only to the material prefactor; the spectrum appears linearly and the denominator contributes one k^2. The sheet closure in Eqs. (18)-(19) gives E_Theta(k) proportional to k E_p(k)^2 and then E_f(k) proportional to E_p(k)^2/k. Hence Eq. (20) predicts the triplet E_p proportional to k^(-3/2), E_Theta proportional to k^(-2), and E_f proportional to k^(-4). The channel S_c is neither E_Theta nor E_p: trace alone does not determine the projected tensor divergence. The only defensible channel consistency check from the opened figures is that E_u'u' near k^(-4) is compatible with an active stress near k^(-2) under a scale-local Stokes response; it does not validate the front law for the trace line spectrum.

The testable front diagnostics proposed by 2611.11953 require the missing channel fields: calculate B=C^(1/2), M_ij=partial_i B_ab partial_j B_ab, the front normal from the largest eigenvector of M, strain eigenvalues s1>=s2>=s3, alignment |n dot e3|, and a_loc=g_f/(-s3) with g_f=D_t log(Tr C-3). The prediction is near-plane strain (s1,s2,s3) approximately (s,0,-s), normal alignment with e3, and a_loc approximately 1/2 on strong-gradient events. No c(x,y,z,t) or B gradient snapshots are present in the opened 2312.08091 archive; the Fig.S1/S2 extraction supplies only a spectral cutoff proxy. It cannot establish the local front law, front count, or true front spacing.

A sharp tensor counterexample sets c-hat'(k)=q(k) I. Its trace can have any chosen spectrum, but k_j c-hat'_{ell j}=k_ell q and P_{i ell} k_ell=0, so the solenoidal velocity response is exactly zero. Therefore a trace spectrum by itself cannot determine the velocity spectrum; anisotropic active stress is required.
