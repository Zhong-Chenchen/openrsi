# Repairing the spectrum of the actual two-phase union

The [problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-001335/) takes the indicator of the union of disks and walls. We start with seven finite periodic controls from [issue #14842](https://github.com/OpenRSI-Foundation/physics-commons/issues/14842) at the [fixed source revision](https://github.com/TianyuCodings/physics-commons-solutions/tree/b865b9581e979fcc7c53f3480725d55b39acd2bd/PC-001335). Their key suffix is unreg_src_cell. The original verifier flags overlapping controls. The corrected amplitudes below quantify what those flags mean. The disjoint ALM samples are separate controls and the discrepancy reported here does not apply to them.

## What changes for an overlapping pair

In a square of area $N$, write $L=\sqrt{N}$, $k=2\pi m/L$, $m\in\mathbb Z^2$ and
$$
 I(k)=\int_{[0,L)^2}\!{\bf1}_{\rm union}(x)e^{-ik\cdot x}\,dx,\qquad
 \widetilde{\chi}_V(k)=|I(k)|^2/N.
$$
At the requested target the half-set consists of $0<|m|^2<\pi N/8$ with $m_x>0$ or $m_x=0,m_y>0$. It has 494 modes for $N=800$ and 1,234 for $N=2000$. Conjugate symmetry accounts for the other half.

Let $R=0.24$, $H=0.04$ and use bond coordinates with origin at the midpoint. For bond length $\ell$ let $a(y)=\ell/2-\sqrt{R^2-y^2}$ and denote the tangential and normal components of $k$ by $p,t$. Each disk contributes $2\pi R J_1(R|k|)/|k|$ times its position phase. The signed wall term, apart from its midpoint phase, is
$$
 F=4\int_0^H\cos(ty)\,a(y)\operatorname{sinc}(p a(y))\,dy,\qquad
 \operatorname{sinc}(z)=\sin(z)/z .
$$
Where $a<0$ it already subtracts a double-counted lens inside the strip. A bonded pair has half lens height $Y=\sqrt{(R^2-\ell^2/4)_+}$. The remaining overcount is exactly the lens outside the strip. Extending the above signed integral to $\max(H,Y)$ subtracts it. In particular, $\ell<2R$ alone does not imply a spectral error. There is an error in the indicator when $\ell<2\sqrt{R^2-H^2}=0.473286\ldots$ under the contact conditions below. Seed 102 is an instructive small-overlap control.

The calculations test the following conditions on every saved or corrected sample. Disk intersections are isolated bonded pairs, no disk intersects a nonincident wall, nonincident wall rectangles are disjoint, and incident wall strips outside the vertex disk are disjoint. Periodic spatial trees enumerate supersets of candidates from segment midpoints and half diagonals. Distances from vertices to finite segments and four separating axes for every candidate pair of rectangles test endpoint proximity and interior crossings. The minimum sector exceeds $2\arcsin(H/R)$. Each bond is shorter than $L/6$, so the candidate nearest images cover every possible intersection. A further check verifies that the three removed arcs on each disk are disjoint.

## Independent computations

1. [Area code](union_modes.py) uses full disks, subtracts the entire common lens for each intersecting pair and adds the positive width of exposed wall. It checks Gauss–Legendre orders 8 and 12 and compares five modes against the separate [adaptive outside-strip integration](exact_lens_check.py). At $N=2000$ the largest order discrepancy was $1.87\times10^{-14}$ or less in amplitude. The signed maximum $7.61586\times10^{-16}$ occurs at $(22,12)$. The true union maximum $2.92796\times10^{-7}$ occurs at $(19,18)$. At $(1,0)$ alone, the two values are $1.42431\times10^{-16}$ and $2.04669\times10^{-7}$. The smallest of all 1,234 corrected powers before optimization was $2.13012\times10^{-11}$. [All original modes](union_modes.csv) · [Summary](union_modes.json)
2. [Boundary code](boundary_check.py) uses the divergence theorem, integrating $i(k\cdot n)e^{-ik\cdot x}/|k|^2$ around the exposed boundary. Each bond cuts out a disk arc of half angle $\max\{\arcsin(H/R),\arccos(\min(1,\ell/(2R)))\}$. Each straight side has exposed length $(\ell-2\sqrt{R^2-H^2})_+$. Opposite sides combine into a sine times a sinc. For the arcs, expanding the plane wave into angular harmonics and taking minus the radial derivative gives weights $-R(-i)^j J'_j(R|k|)/|k|$ times the integrated angular basis. The expansion retains orders $-18$ through $18$ with $R|k|<0.945$. All modes on the seven initial and seven final networks agreed with the area method to within $3\times10^{-14}$ in absolute amplitude. [Complete comparison](boundary_check.jsonl)

## Construction

[Newton solver](repair.py) stacks real and imaginary amplitudes as $f$ and differentiates the extended signed integral. The moving upper limit contributes zero because $a(Y)=0$ whenever $Y>H$. The bond variables are length, direction and midpoint. The derivative of $a\,\operatorname{sinc}(pa)$ in $a$ is $\cos(pa)$. The angular derivatives of $p,t$ are $t,-p$. The solver includes the disk and midpoint phase derivatives. For each step it computes
$$
 \Delta x=-J^\top (JJ^\top)^{-1}f
$$
by Cholesky factorization, keeps the bond list fixed and wraps the new coordinates. It checks the contact assumptions again and updates the active lens set. Quadrature orders are 6 inside the strip and 12 on the extra lens. The stop test is a maximum numerical power below $10^{-25}$, followed by the two independent evaluations above. A centered difference test uses a unit random direction, seed 1335, step $10^{-5}$, and every 31st half-set mode. For the 2,000-point sample the maximum directional discrepancy was $7.98\times10^{-9}$ or less.

| $N$, seed | Disk pairs before → after | Initial union max | Final union max | Final $a$ | Final $b$ in degrees |
|---|---:|---:|---:|---:|---:|
| 800, 101 | 0 → 0 | 3.516e−17 | 6.565e−30 | 0.153522 | 12.62513 |
| 800, 102 | 1 → 1 | 9.081e−17 | 4.136e−30 | 0.151293 | 11.87034 |
| 800, 103 | 4 → 4 | 7.798e−8 | 8.837e−30 | 0.162604 | 13.25890 |
| 800, 104 | 4 → 5 | 4.946e−7 | 3.423e−30 | 0.157310 | 12.81995 |
| 800, 105 | 2 → 2 | 3.822e−8 | 5.900e−26 | 0.164800 | 13.18396 |
| 800, 106 | 0 → 0 | 8.349e−17 | 6.157e−30 | 0.150469 | 12.61176 |
| 2,000, 201 | 6 → 6 | 2.928e−7 | 1.170e−29 | 0.153276 | 12.36945 |

Table maxima use the independent boundary calculation. Each final $c=0$. At $N=2000$ the area method gives $1.27433\times10^{-29}$ after four updates with RMS point displacement 0.00235065 and maximum displacement 0.0369981. The initial $a=0.153471$ and $b=12.35941^\circ$ change slightly in opposite directions. The minimum final area is 1.55291. Using vertex-mean centers and shared edges, the final mean mark has magnitude 0.07375 and the mean real product over 294,836 center pairs in $[L/4,L/2)$ is −0.001529. Each saved spectrum is a floating-point residual, with values close to roundoff dependent on evaluation order.

[Input and output geometry](face_identity.jsonl) · [Large-sample iterations](repair.jsonl) · [Six smaller runs](small_repairs.jsonl) · [Initial failed fixed-contact check](small_repairs_attempt1.txt)

The seven NPZ archives contain points (two float64 coordinates per vertex), edges (zero-based endpoints), modes (integer half-set vectors) and amplitude (complex128 indicator integrals in the same order). The 2,000-vertex file is repaired.npz and the other filenames include their seeds. The structures were refined from the credited controls. The target is achieved numerically on a finite reciprocal set only. Repeating any finite cell gives a periodic medium. Absence of Bragg peaks, large-distance orientational decay, isotropy and the thermodynamic optimum require separate arguments.

## Reproduction

With Python, NumPy, SciPy and SymPy, run the following from PC-1335. The first line is an offline check of the bundled corrected networks. Before the other commands, follow the pinned download instructions in [the baseline replay](README.md#reproduction).

~~~sh
python3 -B verify.py
python3 -B replay14842/union_modes.py
python3 -B replay14842/repair.py
python3 -B replay14842/small_repairs.py
python3 -B replay14842/boundary_check.py
python3 -B replay14842/face_identity.py
~~~

The three construction commands starting at union_modes.py write the mode CSV and NPZ samples. Use a fresh working copy for a replay. All runs here used one BLAS and FFT worker.
