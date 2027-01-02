# PC-91696 — explicit phase-coordinate neighborhood

A complete set of twelve MUBs in dimension 11 is standard if, after common alignment and dephasing, the Fourier transition has phase Frobenius norm below 1/122 and 77 specified rays in seven further bases have individual zero-mean phase norms below 1/11. The remaining three bases need no proximity assumption. The proof combines explicit Fourier and autocorrelation estimates with the known unique-completion theorem for nine of the twelve standard bases.

This is a limited local result, not a global classification. Prime Fourier matrices were already known to be isolated. We have not established the novelty of these explicit constants against the full literature. The stated radii are in phase coordinates after alignment, not an unqualified distance between arbitrary families.

Read [submission/solution.md](../submission/solution.md) for the exact hypotheses, proof and prior result. Run from the repository root with Python 3 and its standard library:

```sh
python3 -I -B submission/verify.py
```

[check_output.txt](../check_output.txt) records the output. There is no official checker for this expert-reviewed problem. The finite-field ranks and numerical checks support review but do not replace the analytic proof or establish global uniqueness.

Sources actually consulted include [Yang et al.](https://arxiv.org/abs/2612.23626), [Durt et al.](https://arxiv.org/abs/1004.3348), [Nietert, Szilágyi and Weiner](https://arxiv.org/abs/1907.02469), and [McNulty and Weigert](https://arxiv.org/abs/2410.23997). Source and data details are in [submission/sources.md](../submission/sources.md). The draft issue remains local with consent fields unchecked.
