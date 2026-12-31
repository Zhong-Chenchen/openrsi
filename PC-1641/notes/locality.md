# Input-band locality of nonlinear exports

The [locality code](../src/locality.py) measures signed contributions at fixed sharp cutoffs $K=3,4,8,12,16$ with band ratios $\lambda=2,4$. Positive values mean export. The generated states and the distinction between $N$ and $P_MN$ are specified in the [trajectory protocol](dns_states.md). Each measurement is an algebraic decomposition of a snapshot of one trajectory. Deleting bands for evaluation does not evolve a new flow.

## Which modes count

Write $w_k$ for the Fourier coefficients of vorticity. The two inputs $p,q$ of the advection contribute

$$
N_n=\sum_{p+q=n}\frac{p_y q_x-p_xq_y}{|p|^2}w_p w_q .
$$

For quartic exports a term has **five original wavenumbers** $p,q,a,b,c$ with $p+q+a+b+c=0$. For energy and enstrophy, the three are $p,q,a$ with $p+q+a=0$. The intermediate output $n=p+q$ and a quadratic product frequency such as $a+b$ enter the filter and projection weights only. Classifying those intermediate frequencies as additional inputs could mark a cancellation between two short waves as a long-wave input.

Let $h_k=\mathbf{1}_{|k|\le K}$, $A_{pq}=(p_y q_x-p_xq_y)/|p|^2$ and $d_n=1$ for the full output or $d_n=\mathbf{1}_{|n|\le M}$ for the evolved Galerkin process. In ordered quintet sums take the real part of $-d_n A_{pq}w_pw_qw_aw_bw_c$ times

| Observable | Multiplier |
| --- | --- |
| C | $4h_n h_a h_b h_c$ |
| B | $4 h_{a+b}^2$ |
| S | $h_n+3h_a$ |

The B multiplier follows from pairing the Fourier coefficients of $\omega^2$ and $\omega N$ at opposite wavenumbers. The S terms correspond to varying the filtered factor once and the three unfiltered factors. For the triad base $-d_n A_{pq}w_pw_qw_a$ the weights are $h_n^2/|n|^2$ for E and $h_n^2$ for Z. The mean mode vanishes. These expressions use the same half-normalized energy and enstrophy as the trajectory code.

An IR input satisfies $|k|\le K/\lambda$. A UV input satisfies $|k|\ge \lambda K$. Both inequalities include equality. The local band is open at both ends. **IR_only** includes every term with at least one IR input and no UV input, **UV_only** reverses those conditions, **both** contains at least one input in each exterior band, and **local** contains only interior inputs. The definition counts each ordered term once regardless of repeated labels. At $M=40$, $K=3,\lambda=4$ has no nonzero IR modes. At $K=12,16$, $\lambda=4$ the UV band lies beyond the disk. The corresponding structural zeros give no evidence for scale locality.

## Four evaluations and resolution

Apply the export polynomial $F$ to the full state, the state with all IR inputs removed, the state with all UV inputs removed and the state with both removed. Call the values $T,A,B',L$, respectively. Every ordered term survives an evaluation if and only if all its original inputs survive. Consequently

$$
\mathrm{IR\_only}=B'-L,\quad \mathrm{UV\_only}=A-L,\quad
\mathrm{both}=(T-A)-(B'-L),\quad \mathrm{local}=L.
$$

The code also records $T-L$ as **nonlocal**, including a term with both kinds of exterior input once. These are signed sums. Cancellations can produce a small net class even when individual interactions are large. Ratios to a near-zero net export are unstable. Fixed band ratios at fixed resolution cannot establish asymptotic locality or a self-similar cascade.

The computation shares identical input masks across $K$ and $\lambda$ and rebuilds the velocity, vorticity gradients, nonlinearity and functional factors for every surviving field. The default geometry uses 21 distinct masks per snapshot. With surviving radius bounded by $R$, a real grid of width strictly greater than $5R$ resolves the zero-frequency contribution of the degree-five product. Each coordinate of a quadratic product is bounded by $2R$ and is resolved before filtering. The comparison uses grids of widths 32, 45, 64, 81, 125, 162 and 216 for radii 6, 8, 12, 16, 24, 32 and 40. In the Galerkin column only the nonlinear output is projected to the original fixed $M$, independent of $R$.

For $K\le M$, $P_K P_M N=P_K N$ gives equality of the two output conventions for C, E and Z. Denote the surviving input field by $v$, its filtered part by $z$, and the discarded nonlinear output by $N_>=(1-P_M)N(v)$. The solver-minus-full corrections for B and S are $4\langle P_K(v^2)vN_>\rangle$ and $3\langle z v^2 N_>\rangle$. Here the sharp filter is idempotent. Both corrections vanish if $2R\le M$.

## Reproduction and output

Use the Swift environment and one CPU worker as in [the generator protocol](dns_states.md). The first two commands after the environment setup are the sparse check and a single real-frame comparison. The full 500-unit analysis is a separate run. Use fresh file names for each invocation.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 TMPDIR=.private/dns
nice -n 12 python -B src/locality.py --check
nice -n 12 python -B src/locality.py .private/dns/base.npz .private/dns/locality_single.npz --reference .private/dns/base_diag.npz --start 100 --count 1
nice -n 12 python -B src/locality.py .private/dns/base.npz .private/dns/base_locality.npz --reference .private/dns/base_diag.npz --start 100 --stats results/locality_base
~~~

The archive **table** has axes time, ratio, K, observable, direction, part. The labels are stored in **t**, **ratios**, **cutoffs**, **obs**, **terms**, **parts**. Directions are full **Pi** and Galerkin **Pi_solver**. Part order is total, IR_only, UV_only, both, local, nonlocal. The reference option checks the metadata and compares the unmasked totals with the sharp entries in the budget archive for all retained times. The trajectory reader streams frames. The option **--stride 2** uses every other frame with the same starting index.

With the optional statistics stem, the CSV contains consecutive 25-time-unit block means and the JSON contains trapezoidal mean, mean absolute value, RMS, first and last half means, the effect of doubling the sample spacing, and standard errors using block lengths 25, 50 and 100. Each standard error is the sample standard deviation of those block means divided by the square root of the number of blocks. For the 500-unit interval the numbers of blocks are 20, 10 and 5. The paired difference $T-L$ is formed at each time before averaging and estimating its uncertainty. Adjacent blocks may retain serial correlation. Changes across block lengths and half intervals can reveal sensitivity to the averaging period. To summarize an existing archive independently use

~~~sh
nice -n 12 python -B src/locality.py .private/dns/base_locality.npz --stats results/locality_recheck
~~~

## Verification and UTC log

All times below are on 2026-12-29 UTC. This log covers implementation and small controls. The main run is scheduled separately. The local tool trace extends the trajectory generator's subagent record.

- 17:56:23–17:57:00. Read **src/budgets.py**, **src/budget_check.py**, **src/block_stats.py**, the base run metadata, the NPZ headers of the original and diagnostic archives and the existing trace copier. The original array is C-order complex128, shape $(1201,81,81)$, and the diagnostic is $(1201,24,6,5)$ with 12 sharp radii followed by 12 Gaussian radii. Load averaged 34.45, 33.80, 32.94 on 40 CPUs.
- 17:58:27–17:59:57. Implemented mask sharing, reduced-grid evaluation, both directions, the sparse direct sum, diagnostic comparisons and block statistics. Source SHA-256 ad3432550903a64db6c8c69d641661f2c5b899b7cc755cdaa7f620dcef2cc611. Before running the controls the load was 36.15, 34.96, 33.58 and available memory was 16,913,100 KiB. The tests used Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1, nice 12, one thread, with **prlimit --as=536870912 --cpu=4** on each small test. The four-second CPU cap applies to those tests only.
- 18:00:16. The deterministic sparse check used 18 signed modes with dyadic complex coefficients, $M=8$, $K=2,3,4$ and $\lambda=2,4$. Explicit ordered triad and quintet enumeration sums the multipliers above without masking or Fourier transforms. The maximum difference from the deletion calculation over both directions and all classes was $5.55\times10^{-16}$. The maximum difference from unmasked **Budgets.evaluate** was $1.94\times10^{-16}$. Each quartic class was exercised. The maxima over observables and geometries were 0.09724, 0.05599, 0.04241 and 0.08454 in class order. The largest effect of projecting the nonlinear output was 0.07214. Wall time 2.68 s including import.
- 18:00:25. The single saved base frame at $t=100$ used the existing trajectory with seed 164101. The largest deviation from **base_diag.npz** was $2.22\times10^{-14}$. This one-frame invocation took 0.671 s CPU and 1.332 s wall after import, 2.32 s wall including import. At $K=8$, $\lambda=2$ the instantaneous full C, B, S totals were 20.78675, 4.60749, 12.65182. The corresponding local contributions were 0.08692, −0.88768, 0.60440. These values test indexing and sign at one time.
- 18:00:57. Confirmed exact zero in geometrically absent classes and equality of the two E, Z, C directions in that frame. The largest B/S projection effect was 0.11430. A synthetic block-index test set $t_i=25i$ and $X_i=(i+1)X$ for $i=0,\ldots,8$, with $X$ the single-frame table. All 100 rows gave mean $5X$, half means $3X$ and $7X$, doubling-spacing difference zero, and 100-unit block standard error $2|X|$ within $10^{-12}$. This synthetic input tests the summary function only. The invocation took 2.67 s wall including import. Total wall time for all three small numerical checks was under 8 seconds.
