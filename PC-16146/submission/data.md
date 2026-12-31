# Input data and extraction

The only numerical spectrum input is the `fig05a.pdf` plot in the publicly available source archive of [arXiv:1008.0718](https://arxiv.org/e-print/1008.0718). It depicts the authors' semiclassical order-11 `A1` spectrum for four spheres with `d/R = 10`. In units `R=1` its **visible** axes cover `0 <= Re k <= 5000` and `-0.46 <= Im k <= -0.20`. The published caption and §V report the cycle-expansion orders, comparison of orders 10 and 11, and convergence region; we do not reproduce those cycle expansions. Figure 5(a) displays a shorter range than the `K < 6000` range discussed in the text. Missing plot regions are not inferred from the graphic.

We extract the vector paths after `pdftocairo` conversion. Each red cross is a vertical and horizontal segment; the main parser verifies both halves and uses the vertical centre. There are 32,725 such markers. In the original graphical coordinates the horizontal axis goes from 670 to 3450 for 0 to 5000 and the vertical coordinate 2400 corresponds to `Im k=-0.2` with 400 graphical units per 0.05. PDF conversion changes a coordinate by at most about 0.03 in `Re k` relative to the plotted lattice. The underlying graphical lattice has `q = 5000/5560 = 0.8992805755` in `Re k`. It is a *plotting* lattice: an individual original `Re k` cannot be recovered more accurately than roughly `q/2`, even though the PDF retains every cross. The vertical plotter step is approximately `0.0000625` in `Im k`; sensitivity to `C +/- 0.00004` is printed. This ignores possible source-level errors and missing markers outside the plotted region.

`fig05b.pdf` supplies independently drawn count curves and `fig08a.pdf` independently drawn fitted-exponent curves, all from the same 2010 source archive. They are **not independent resonance calculations**. Fig. 5(b) uses log-log coordinates; its curves are interpolated in the log-log plane. The 2010 paper's Table I supplies `1+d_H=1.1888` and Table VII supplies `gamma_0=0.57619`, used solely to locate the curve at `2C/gamma_0` in Fig. 8(a).

External inputs and SHA-256:

| Input | SHA-256 |
| --- | --- |
| `https://arxiv.org/e-print/1008.0718` | `21d3c5ed5fde58eee54d7327af5de570f958742492604554dc882a1bac64277a` |
| archive member `fig05a.pdf` | `4054b9e82ecf0c60a347142b48f5d48a971cce00cebffe4add1b51d62d2b88bb` |
| archive member `fig05b.pdf` | `95343a9a9b975d95fefb16845ffd8517024b83ae9fae2e147f0445c8c50bd17a` |
| archive member `fig08a.pdf` | `0d75c4b73ef4d9f14e859a614dba0a129bc88072578dd6891e4baeabaf0e3ac4` |
| `https://arxiv.org/pdf/1008.0718` | `d13f751639b4f8496fcb6bbd9a9f5b87446f377cd1eba52bccda41f991d30e42` |

The full paper provides the independent page-10 replay, which parses horizontal strokes and produces the same 32,725 crosses. It makes no use of `scripts/explore_vector.py`. Small differences in integer-threshold counts are expected because the full-page rendering and the standalone figure round coordinates differently. The reported summaries are derived statistics; individual third-party point coordinates, original PDFs, and original figures are not committed. No experimentally measured spectrum, input from a gated source, or new quantum/cycle-expansion spectrum was used.

The strip `C=0.35` lies inside the graphical and source-reported convergence region. We also examine `C=0.34` and `0.37` rather than select a single threshold. All strip tests exclude the lower boundary `Im k=-C`; finite graphic resolution makes points very close to the boundary inherently ambiguous. The graphic alone cannot guarantee the absence of resonances above its `Im k=-0.2` boundary, although the comparison to the independently drawn count curves constrains any such omission over the tested range.

One plotted marker lies exactly at the rounded `Re k=0` axis, including in the `C=0.35` strip. The primary count includes it at positive sampled `K`, treating it as a possible positive resonance whose coordinate rounded to the axis. Its unrounded sign cannot be established from the figure; at most one count is affected by this convention. The high-`K` boundary has a similar, small uncertainty and the two independent renderings show differences of a few counts at some integer thresholds.
