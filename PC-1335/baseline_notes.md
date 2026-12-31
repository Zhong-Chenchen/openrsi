# PC-1335 baseline reproduction notes

## Scope and evidence boundary

Checked on 2026-12-29 UTC from the local read-only cache and the isolated `PC-1335` repository. The problem page is [PC-1335](https://openrsi.foundation/openrsi-physics/commons/p/PC-001335/). The only cited source on that page is [arXiv:2607.13199](https://arxiv.org/abs/2607.13199). A first sandboxed download attempt failed with DNS resolution, then the authorized read-only retry succeeded at 2026-12-29 16:34 UTC. The PDF and arXiv source archive were opened with `pdftotext` and `tar`. The archive contains the main TeX and figures but no coordinates, optimization implementation, or supplementary data table. Therefore the source's reported two-stage value `chi_2 = 0.24` is independently checked as a paper statement and parameter definition, but the optimized coordinates and a raw numerical spectral-density reproduction remain unavailable.

The cached page gives `rho = 1`, disk radius `r = 0.24`, wall width `w = 0.08`, the reported low-k suppression target `chi_2 = 0.24`, and the cell-scale target `chi_2 = pi^2/32`. The cached comments for [#7611](https://github.com/OpenRSI-Foundation/physics-commons/issues/7611) state that the challenge was partly upheld on 2026-12-25 and that these geometric parameters and the explicit disorder definition were added to the listing. The opened paper states the two-stage targets `chi_1 = 0.37` and `chi_2 = 0.24`, the two-phase disk-and-wall construction, and the loss `sum chi_tilde_V(k)^2/k` for `k <= K_2`. It reports 500 realizations of 2,000 vertices and says the current source does not decide whether cell-scale deformation is an optimization artifact or an intrinsic limitation.

For nearby literature context, the cached accepted export was inspected for [#184](https://github.com/OpenRSI-Foundation/physics-commons/issues/184), [#1854](https://github.com/OpenRSI-Foundation/physics-commons/issues/1854), and [#3797](https://github.com/OpenRSI-Foundation/physics-commons/issues/3797). These are PC-381 and PC-15509 results rather than same-card PC-1335 baselines. Their cached records concern common TE/TM gaps or disk-wall media and do not provide the missing PC-1335 optimization coordinates.

## Deterministic analytical reproduction

The script `baseline_repro.py` evaluates the definitions directly. It uses Python 3 standard-library math only and has no random seed. The command was

```text
python3 baseline_repro.py | tee baseline_output.txt
```

The resulting values are

```text
rho=1
disk_radius=0.24
wall_width=0.08
source_reported_chi2=0.24
source_reported_K=3.473286021879685
source_reported_wavelength=1.809003136395669
cell_target_chi2=pi^2/32=0.3084251375340424
cell_target_K=3.937402486430605
cell_target_wavelength=1.595769121605731
honeycomb_bond_length=0.8773826753016617
honeycomb_primitive_area=2
honeycomb_vertex_density_check=0.9999999999999998
honeycomb_mean_cell_area=2
honeycomb_equivalent_circle_diameter=1.595769121605731
honeycomb_first_honeycomb_bragg_k=4.774188415956813
honeycomb_first_bragg_chi2=0.4534498410585543
honeycomb_bond_cv=0
honeycomb_bond_angle_rms_deg=0
honeycomb_small_cell_fraction=0
```

The honeycomb reference uses two vertices per primitive cell with area `3 sqrt(3) ell^2 / 2`. Setting the vertex density to one gives

```text
ell = sqrt(4/(3 sqrt(3))) = 0.8773826753016617
```

The equivalent-circle diameter from the problem definition is `2 sqrt(2/pi) = 1.595769121605731`. Substitution into `chi_2 = K^2/(16 pi rho)` gives `K = 3.937402486430605` at the cell-scale target. The reported source target has `K = 3.473286021879685`, so its wavelength is `1.809003136395669`, about `13.35%` larger than the equivalent-circle diameter.

For the ordered honeycomb comparison, the shortest primitive reciprocal-vector magnitude is `4 pi/(3 ell) = 4.774188415956813`, corresponding to `chi_2 = pi sqrt(3)/12 = 0.4534498410585543`. This is an ordered Bragg-spacing calculation and is not an admissible disordered construction under PC-1335.

## Finite periodic lattice-sum check

The script `honeycomb_structure_factor.py` checks the ordered reference on a `16 x 16` periodic supercell containing 512 vertices. The first attempt with `/usr/bin/python3` failed because that interpreter lacks NumPy. The prescribed environment was then used successfully

```text
~/.conda/envs/swift/bin/python honeycomb_structure_factor.py | tee honeycomb_structure_output.txt
```

This run is deterministic and uses no random seed. It produced

```text
N_vertices=512
K_cut_chi024=3.473286021879685
low_k_grid_count=498
low_k_max_S=1.739e-28
first_bragg_k=4.774188415956813
first_bragg_S=128.0000000000001
```

The low-k check is a vertex lattice-sum sanity check for an ordered periodic reference. It does not evaluate the two-phase disk-and-wall form factor, and it does not establish the no-Bragg-peak or decaying-`g_6` conditions required for PC-1335.

## Reproduction status

The source statement and parameter definitions are independently checked from the cached PDF and TeX source. The reported ensemble baseline is `chi_1=0.37`, `chi_2=0.24`, 500 realizations of 2,000 vertices, with the source reporting a 14.7% complete TE/TM gap-to-midgap ratio at dielectric contrast 13. The optimized vertex coordinates, raw spectral-density arrays, and optimization implementation are absent from the archive, so a byte-level reproduction of the source ensemble is still unavailable. No claim about the largest admissible `chi_2(a,b,c)` is made by these notes.
