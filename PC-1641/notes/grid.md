# Resolution and product checks on prescribed waves

The [independent grid calculation](../src/grid_check.py) evaluates the velocity, vorticity and its derivatives from trigonometric functions. It forms $N$ by pointwise advection and applies FFT filters to the products in the three definitions. Its first test uses the exact #4542 input, recovering the three derivatives with maximum absolute error $3.47\times10^{-18}$ on a $32^2$ grid. The [raw run](../results/grid_check.json) uses extended precision with machine epsilon $1.0842\times10^{-19}$. Values near machine noise are implementation dependent.

## Travelling family and aliasing

Take $n=16$, $c=(1,\sqrt2)$ and set the two phase cosines by the [target formulas](stationary.md). The velocity and vorticity have maximum coordinate frequencies $(95,48)$. The nonlinear term has at most twice that support in each direction. Each integrated quartic variation has total polynomial degree at most five in the vorticity. A sufficient rectangular integration grid therefore has $N_x>5\cdot95$, $N_y>5\cdot48$ for the sharp test. More explicitly, in B one may pair the full quadratic with the cubic after putting the squared filter on the quadratic. The quadratic is represented exactly, and cyclic wrap from the cubic cannot reach that quadratic support. In S the same argument applies to the quadratic nonlinearity paired with a cubic. In C the projected field and nonlinearity are themselves resolved. This gives the same sufficient dimensions for any multiplier evaluated on the represented frequencies, including the Gaussian. The source force is constructed pointwise from (1) before filtering, including its high output modes.

| Shape | Target B,S | Sharp B,S at K=4 | Max. absolute closure error | Full nonlinear fourth drift |
| --- | --- | --- | ---: | ---: |
| 224 × 112 | 2, −3 | 397.142, 2993611.016 | $9.56\,10^{-10}$ | $-1.20\,10^7$ |
| 318 × 160 | 2, −3 | 2.000, 34772.463 | $3.10\,10^{-10}$ | $-6.69\,10^8$ |
| 480 × 250 | 2, −3 | 2.000, −3.000 | $1.51\,10^{-9}$ | $-3.75\,10^{-9}$ |
| 576 × 288 | 2, −3 | 2.000, −3.000 | $1.17\,10^{-10}$ | $-2.25\,10^{-9}$ |
| 480 × 250 | −2, 3 | −2.000, 3.000 | $1.51\,10^{-9}$ | $-3.73\,10^{-9}$ |

The first two rows are deliberately inadequate controls. Small closure error is expected because all terms are evaluated with the same quadrature and the measured time derivative has little aliasing here. The second grid exceeds three times the individual frequency bounds in both directions. Even a grid sufficient for a binary product projected back to the input rectangle can corrupt a degree-five functional. For instance $3R'-R=(-317,160)$ aliases to $(1,0)$ on the second grid. The $S$ sign changes. These comparisons are deterministic quadrature errors on known input fields.

Across the last three rows the sharp export errors are below $1.6\,10^{-9}$ and the low-frequency force RMS below $2.5\,10^{-15}$. A low filter with distinct gains $g_1=2/3,g_2=1/5$ and a full Gaussian $g=\exp(-|k|^2/8)$ also agree with the low-mode formulas within $1.6\,10^{-9}$. The Gaussian comparison includes a nonzero high-tail error. Here its first high input is already suppressed by at least $e^{-32}$ for occupied vorticity modes. The experiment uses finite-support solutions with constant spatially averaged diagnostics. There is no stochastic error estimate attached to these deterministic checks.

## Output truncation is a different error

Even on the two fully integrated grids, replacing $N$ by $P_{7n}N$ at the same input changes the first target's $S$ export from $-3$ to about $-13551131$ and produces a global fourth-moment drift about $54204512$. All vorticity modes fit inside that cutoff. This tests only truncation of the *output* of the quadratic nonlinearity. The exact infinite-dimensional budget uses the full output, which is paired with higher-degree products extending beyond the vorticity support. [Bowman §4](https://www.math.ualberta.ca/~bowman/publications/t4.pdf) discusses retaining intermediate products for a ternary convolution. The independent projection test here concerns an additional choice of which nonlinear outputs to retain.
