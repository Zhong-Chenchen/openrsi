# Tree-mixture literature check

检索和核对日期为 2026-12-30 UTC。只读打开了以下公开 PDF，并用 pdftotext -layout 阅读了相关页。

| 文献 | 实际核对范围 | 与本原型的重合 |
|---|---|---|
| Sergey Kirshner, *Learning with Tree-Averaged Densities and Distributions* (NeurIPS 2007), [PDF](https://proceedings.neurips.cc/paper_files/paper/2007/file/731c83db8d2ff01bdc000083fd3c3740-Paper.pdf) | pp. 1–7, 尤其 Eq. (4)–(8) 和 §5.2 | 完全重合。Eq. (6) 给出树模型的边 copula 比率乘积，Eq. (7) 给出按边权乘积的所有生成树混合，Theorem 2 用加权 Laplacian 余子式归一化，Eq. (8) 给出 log |L*(beta_c)| - log |L*(beta)|。§5.2 还给出零降雨/正降雨的 hurdle 边际和正值 copula 层。 |
| Loïc Schwaller, Stéphane Robin, Michael Stumpf, *A closed-form approach to Bayesian inference in tree-structured graphical models* (arXiv:1504.02723v4), [PDF](https://arxiv.org/pdf/1504.02723) | pp. 1–3, 5, 9–11 | 树结构混合与 Matrix-Tree 精确积分是既有方法。文中把 copula、multinomial 和 Gaussian 作为同一树混合框架的实例。 |
| Erzsébet Kovács, Tamás Szántai, *On the connection between cherry-tree copulas and truncated R-vine copulas* (arXiv:1604.03269), [PDF](https://arxiv.org/pdf/1604.03269) | pp. 1–3, 9–15 | 相关的 junction-tree/cherry-tree copula 先例。它讨论的是更高阶簇与条件 pair-copula 构造，不替代本原型的生成树混合公式。 |

OpenAlex 的题名检索还返回了 *Modeling Spatial Extremes via Ensemble-of-Trees of Pairwise Copulas* (2016, DOI 10.1109/TSP.2016.2614485)。其公开 NTU 下载地址在本次访问时返回 1450 字节 HTML challenge，未把题名元数据当作公式证据，也没有引用其未打开的细节。该题名提示空间极值方向已有接近工作，不能据此把本方法称为新颖。

因此，本目录的代码目标是独立、可复核地验证公式在城市尺度离散边际和零掩码分层下的代数性质，增量只可能来自后续在 PC-6727 的固定地理图、均值约束、beta=1 兼容性检验和反驳性校准中的实证结果。
