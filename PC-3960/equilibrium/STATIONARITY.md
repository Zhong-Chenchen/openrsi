# Finite-window correlation-curvature identity

This note specifies exactly what the saved endpoint check establishes. It
does not assume that a finite trajectory is stationary and it does not use
the 2017 paper's half-height definition of correlation time.

Let `u_j(t)` be the complex, three-component velocity coefficient at each
of the three recorded wavevectors `(1,0,0),(0,1,0),(0,0,1)`. The argument
also applies to either helical projection of these vectors. For a continuously
differentiable trajectory on `[a,b]`, set `T=b−a` and define

```text
U = (1/(3T)) Σ_j ∫_a^b |u_j(t)|² dt,
D = (1/(3T)) Σ_j ∫_a^b |du_j/dt|² dt,
B = (1/(3T)) Re Σ_j [u_j(t)* · du_j(t)/dt]_(t=a)^(t=b).
```

Suppose the underlying finite-dimensional spectral ODE solution has the
second time derivative needed below and extends slightly past b. For
`τ≥0` near zero, define a fixed-start-window correlation by

```text
C(τ) = (1/(3 T U)) Σ_j ∫_a^b Re[u_j(t)* · u_j(t+τ)] dt.
```

The integration interval does not shrink with lag. Thus `C(0)=1` and

```text
C'(0) = [Σ_j (|u_j(b)|² − |u_j(a)|²)]/(6 T U),
−C''(0) = (D−B)/U.
```

The second identity follows by integrating `u_j* · d²u_j/dt²` by parts.
Neither boundary term has to vanish on a finite realization, and `C'(0)`
need not be zero. Even when `D−B>0`, its formal curvature scale
`sqrt(U/(D−B))` describes the quadratic coefficient of this particular
fixed-start function; a nonzero linear term still precludes reading it as
the short-time width of an even, stationary correlation. If `D−B≤0`,
there is no real positive parabolic decay scale of this form. Averaging
over an exactly stationary differentiable ensemble, under conditions that
justify exchanging derivatives and expectations, makes the expected
boundary term vanish. Ergodicity and a suitable long-window limit may
provide another justification; none is assumed for the reported finite runs.

When `D−B>0`, and U,D,B are defined on the *same* interval and with the
same integration convention, their relation to the directly computed
instantaneous-RHS proxy is

```text
τ_RHS = sqrt(U/D),
sqrt(U/(D−B)) / τ_RHS = 1/sqrt(1−B/D).
```

The fixed-start function requires the ODE trajectory beyond b to interpret
its positive-lag values. The stored `[a,b]` endpoints and RHS are sufficient
to evaluate the formal derivative identity, but they do not themselves
provide an autocorrelation measurement beyond b.

`stationarity_audit.py` evaluates B from the RHS stored at exactly a and b;
it does **not** finite-difference the velocity. It approximates D by the
trapezoidal rule applied to the saved values of `|du_j/dt|²`, averaged over
the three targets. For the first N24/N30/N32 data, outputs occur every 0.4
time unit, so `[40,80]` has 100 trapezoids. The underlying RK4 steps are
0.04, ten steps per output. The reported B/D is therefore affected by
time-integration error and finite quadrature spacing; no certified error
bound for the trapezoid approximation is claimed. `stationarity_audit.jsonl`
retains each component and ratio, and `timestep_compare.json` separately
checks dt=0.02 versus 0.04 on a different, early interval.

`analyze_runs.py` instead uses an equally weighted half-open set of samples
`40≤t<80` to calculate the main proxy and the canonical comparison, as
documented in `ANALYSIS.md`. Hence multiplying that reported proxy by a
factor derived from the closed-window trapezoidal D would mix numerical
quadratures; it is shown only as a diagnostic, not an exact conversion.
The endpoint test is sensitive to the chosen window and one realization;
large B/D is not a proof that the full statistical ensemble lacks
stationarity, and small B/D does not establish stationarity or convergence.
