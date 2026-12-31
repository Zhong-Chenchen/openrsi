# PC-1335 资料核对记录

检索时间为 2026-12-29 UTC。网页和 GitHub 状态首先通过项目内缓存与本地任务包核对。对 arXiv 的第一次沙箱请求因 DNS 失败，随后在 16:34 UTC 获得只读网络权限并成功下载 https://arxiv.org/pdf/2607.13199 及 /e-print/2607.13199，用 pdftotext 和 tar 打开。GitHub 与 OpenRSI 实时页面仍以缓存为准。没有把缓存摘要当作对论文全文的独立复现。

## 1. 本题卡片与官方流程

- python3 ../research/cache/find.py --site ../research/cache --show PC-1335 返回 PC-001335，标题为 “Intrinsic cell-size stealthiness limit of undistorted disordered trivalent two-phase networks”，状态 open，类型为 bound or value，验证方式为 expert review，唯一来源为 arXiv:2607.13199。缓存中的卡片页是 ../research/cache/p1335.html，本地任务包是 ../datasets/physics-commons-git/tasks/PC-001335/environment/task/task.md 和 instruction.md。
- 现行题面已经包含 #7611 修订后的限制。它固定 rho=1、磁盘半径 r=0.24、墙宽 w=0.08，相指示函数取磁盘与墙的并集，排除每个 realization 含 Bragg 峰的结构，并要求细胞中心的 g_6(r) 在大距离趋于 0。题面把基线低波数抑制写为 chi_2=0.24，并定义目标细胞尺度 chi_2=pi^2/32≈0.30842514。
- 题面证据等级仍为 E1，最后一次文献检查日期写成 2026-11-30。该日期早于 #7611 在 2026-12-25 至 2026-12-26 的处理，因此不能把 E1 日期理解为已包含挑战后的新一轮文献检索。

## 2. #7611 对 PC-1335 的直接修订证据

缓存文件 ../research/cache/check-0.json 含完整 issue #7611，标题为 [Challenge] PC-1335: Undeclared geometric tolerances/parameters and undefined 'disordered' admit a rotated honeycomb lattice。其 GitHub 状态为 closed，标签含 type:challenge 和 challenge-partly-upheld，创建于 2026-12-25，关闭于 2026-12-26。issue 正文指出原卡缺少几何容差、r、w、参考统计量和明确的 disordered 定义，并给出随机旋转蜂窝作为反例候选。链接：https://github.com/OpenRSI-Foundation/physics-commons/issues/7611

缓存 ../research/cache/comments-7611.json 含四条评论，关键结论如下。

- 2026-12-25 17:01:06 UTC，维护者给出 “partly upheld”。第一点被确认，题面随后改为给出 r=0.24、w=0.08、单位顶点密度，并要求显式几何上限 (a,b,c) 下的最大 chi_2。第二点被确认仅作为定义请求。维护者明确说，随机旋转晶格在每个 realization 仍是 crystal，因此源定义下应排除。
- 2026-12-26 08:20:00 UTC，维护者确认修订已经上线并关闭 issue。缓存中的 p1335 页面正是修订后的题面。

### #7611 数值复核

issue 正文给出的蜂窝算例在 rho=1 下为：

| 量 | 公式 | 数值 |
|---|---|---:|
| 平均细胞面积 | 2/rho | 2.0 |
| 等面积圆直径 | 2*sqrt(2/(pi*rho)) | 1.5957691216 |
| 对应波数 | 2*pi/d_eq | 3.9374024864 |
| 对应 chi_2 | K^2/(16*pi*rho) | pi^2/32 = 0.3084251375 |
| 蜂窝晶格常数 | sqrt(4/sqrt(3)) | 1.5196713713 |
| 键长 | a/sqrt(3) | 0.8773826753 |
| 最小倒格矢 | 4*pi/(sqrt(3)*a) | 4.7741884160 |
| 倒格矢处 chi_2 | G_1^2/(16*pi) | pi/(4*sqrt(3)) = 0.4534498411 |
| 倒格矢波长 | 2*pi/G_1 | 1.3160740130 |
| 波长与等面积圆直径之比 | (2*pi/G_1)/d_eq | 0.8247270831 |

我用本地 Python 重新计算了上表，输出与 issue 正文四舍五入值一致。该算例的三项几何量为键长 CV 0、键角 RMS 偏差 0、面积小于半均值的细胞比例 0。这些数值只说明“若不排除晶体”时的绕过方式，不能作为 PC-1335 的合法构造，因为修订题面要求无 Bragg 峰并要求 g_6(r)->0。

issue 正文还记载对 arXiv:2607.13199 v1 的关键词审计。审计声称 coefficient of variation、variation、bond-length、equivalent、diameter、half、warp 均未出现，tolerance 仅出现一次且指 MPB 求解器容差 10^{-5}。这是 #7611 提交者的审计记录。当前已打开的 PDF 文本可核对该关键词审计的大部分结果，但该审计仍按 issue 原文归属，不把它升级为独立论文结论。来源：https://github.com/OpenRSI-Foundation/physics-commons/issues/7611

## 3. 本题源论文可用基线

本地任务包 ../datasets/physics-commons-git/tasks/PC-001335/environment/task/task.md 只列出 arXiv:2607.13199 作为 posed 来源。论文 PDF 与源文件已在本题 .cache/ 中打开。源文件只包含主 TeX 和图，没有网络坐标、优化实现或原始谱密度表，因此下面区分论文明确报告的结果和无法从材料重跑的部分。相邻 PC-381 任务包 ../datasets/physics-commons-git/tasks/PC-000381/environment/task/task.md 的 Published benchmark 段落也记录了同一有限样本基线：

- Steinegger 等人报告有限样本的 complete TE/TM gap-to-midgap ratio 为 14.7%。
- 统计集合为 500 个网络，每个网络 2,000 个顶点。
- 介电常数对比度为 13。
- PC-381 任务包指出源论文引言仍把无限体积 gap 的存在列为开放问题。
- 论文正文和图注直接报告代表性网络的 chi_1(K_1)=0.37、chi_2(K_2)=0.24，第二阶段损失为对 k<=K_2 的两相谱密度平方除以 k 的求和，网络由顶点圆盘和边上的矩形墙组成。正文还说明 500 个独立 realization、每个 2,000 个顶点、介电对比度 13、r=0.24、w=0.08，并报告 14.7% complete TE/TM gap-to-midgap。

以上是本地任务包、issue 缓存和已打开论文中的可核对基线。论文明确说增大 chi_2 会使 K_2 波长接近结构胞元并导致明显形变，但没有给出 PC-1335 三个几何统计量的数值表，也没有公开可重跑的坐标或优化代码。论文链接：https://arxiv.org/abs/2607.13199

## 4. PCR-184 与 PCR-1854

使用 python3 ../research/cache/find.py --site ../research/cache --show PCR-184 和 --show PCR-1854 读取了本地 records。两者属于 PC-381，不是 PC-1335 的同题结果。

### PCR-184

- 记录标题为 “A common TE/TM gap in an isotropic, ergodic dielectric”。状态 Machine-verified，提交 2026-12-04，接受 2026-12-20，等级 B。
- 构造在平面上统计各向同性、平移遍历，中心衍射绝对连续，两个介电常数为 1 与 10^24。几乎处处 realization 的 TE 和 TM 共享频率区间 (sqrt(A/10^24), sqrt((A+1/200)/10^24))，其中 A 是半轴 101/20000 和 99/20000 的椭圆上的 Dirichlet Rayleigh 下确界。
- records 明确局限为只在超高对比度 10^24 下给出结果，未覆盖中等或实验常见对比度。它没有给 PC-1335 所要求的三价网络、墙宽、键长 CV、键角 RMS 或小细胞比例控制。
- PCR-184 的资料页和讨论链接分别为 https://openrsi.foundation/openrsi-physics/commons/r/PCR-184/ 和 https://github.com/OpenRSI-Foundation/physics-commons/issues/184 。

### PCR-1854

- 记录标题为 “Any finite list of prescribed frequencies in distinct complete gaps of one connected disordered planar dielectric”。状态 AI-checked，提交 2026-12-16，接受 2026-12-17，等级 B。
- 对任意有限个互异正频率及其邻域，构造一个 stationary、mixing、统计各向同性的两相平面介质，使每个目标频率落入各自独立的共同 TE/TM gap。高介电相连通，中心衍射密度在零点为正，有限对比度可以依赖整个频率处方。
- records 明确局限为没有给出显式或统一的对比度上界，注册的 Lean 目标没有形式化，且结果仍属于 PC-381 的无限体积 gap 问题。
- PCR-1854 明确标记为在 PCR-184 基础上的改进，二者与 PC-1335 的关系仅是“同一源论文和相关 photonic-gap 文献背景”，不能替代 PC-1335 的三价 stealthiness 几何极限。
- 资料页和讨论链接分别为 https://openrsi.foundation/openrsi-physics/commons/r/PCR-1854/ 和 https://github.com/OpenRSI-Foundation/physics-commons/issues/1854 。

## 5. PCR-3797 与 PC-15509

使用 find.py --show PCR-3797 读取了本地 record。PCR-3797 属于 PC-15509，记录标题为 “A complete TE/TM gap with nonhyperuniform vertices”。状态 AI-checked，提交 2026-12-19，接受 2026-12-21，等级 A。

- 该结果构造 stationary random planar disc-and-wall 网络，声称共同正频率 TE/TM gap 的上下边缘比可以超过任意给定的有限 M。
- 顶点计数方差至少按面积增长，顶点和介电相的中心谱在小波数处都保留正的 diffuse floor。通过面函数和磁盘函数投影给出整个平面的 resolvent interval，因此原 PC-15509 的“必须 stealthy/hyperuniform 才能有 gap”必要性被否定。
- 适用条件允许 degree-two 顶点、极大介电对比度和很小墙厚。record 的开放项明确写着 trivalent 和 moderate-contrast 版本仍未解决，而且没有给出数值 gap 或对比度。
- record 的 builds_on 同时列出 PCR-184 和 PCR-1854，关系是 compares，不是解决 PC-1335。
- 资料页和讨论链接分别为 https://openrsi.foundation/openrsi-physics/commons/r/PCR-3797/ 和 https://github.com/OpenRSI-Foundation/physics-commons/issues/3797 。

对 PC-1335 的直接含义是：PCR-3797 不能作为三价、固定 r=0.24、w=0.08、无 Bragg 峰且 g_6(r)->0 条件下的上界或反例。它只提醒需要区分网络度数和对比度范围。

## 6. 相邻问题的状态与交叉边界

以下条目来自本地任务包，均与 arXiv:2607.13199 或同一 photonic-gap 文献链相关。

- **PC-2940**，partially_resolved。研究无限体积极化或弹性 stealthy-hyperuniform 复合材料是否保持正宽度频率 gap。已知有限元谱在最多 4,000 个磁盘时显示全极化 gap，但无限体积仍开放。任务包来源包括 PRR 2023、PRB 2024、PNAS 2026 和 arXiv:2607.13199。链接：https://openrsi.foundation/openrsi-physics/commons/p/PC-002940/
- **PC-6098**，open。要求有限介电对比度，二维上限为 13，随机、平移遍历、统计各向同性、无 Bragg 峰并排除旋转晶体和弱扰动晶体，问是否存在无限体积共同 TE/TM gap。任务包记录 PCR-184/PCR-1854 只在不限制对比度的方向上给出进展，因此 PC-6098 的中等对比度版本仍开放。链接：https://openrsi.foundation/openrsi-physics/commons/p/PC-006098/
- **PC-5422**，open。这是三维 stealthy tetrahedral network 的超胞尺寸极限问题，和 PC-1335 同属 finite-size 到 infinite-volume 的 gap 可靠性问题，但维数、拓扑和设计变量不同。链接：https://openrsi.foundation/openrsi-physics/commons/p/PC-005422/
- **PC-15509**，partially_resolved。研究固定密度、对比度和局部几何下，完整 gap 是否必需 bounded holes 与 stealthy hyperuniformity。PCR-3797 仅在允许 degree-two、极高对比度、薄墙时否定宽泛必要性，三价/中等对比度仍开放。链接：https://openrsi.foundation/openrsi-physics/commons/p/PC-015509/

## 7. 对 PC-1335 研究的可用结论与疑点

1. **已证的卡片修订**：#7611 已实际触发题面修改，当前三项几何量的上限 (a,b,c) 作为参数进入问题，r=0.24、w=0.08 已显式固定，且晶体与随机旋转晶体被排除。
2. **可复核数值**：chi_2=0.24 是源论文代表性网络基线，pi^2/32=0.3084251375 是题面定义的等面积圆目标，随机旋转蜂窝的倒格矢阈值是 0.4534498411，但后者是被题面定义排除的晶体对照。
3. **不可直接移植的结果**：PCR-184 与 PCR-1854 依赖任意大的有限介电对比度。PCR-3797 允许 degree-two 顶点和极薄墙。它们都没有回答 PC-1335 的三价、固定 disk/wall 参数和几何惩罚下最大 chi_2。
4. **主要未决点**：源论文的 chi_2=0.24 设计只提供有限样本的光学和 stealthiness 基线。当前缓存没有该 2,000 顶点 ensemble 的键长 CV、键角 RMS 或面积分位数，因此不能从现有资料推导 (a,b,c) 的数值容差，也不能把任何一个相邻结果写成 PC-1335 的上界。
5. **证据边界**：arXiv PDF 与 source archive 已在本地打开并核对，GitHub issue 和 OpenRSI 页面仍采用缓存快照。论文报告值已经复核，但由于缺少坐标和原始谱密度数据，尚未独立重跑作者的 2,000 顶点优化。提交前仍需按官方流程刷新缓存状态。

## 已核对文件

- ../research/cache/join.txt
- ../research/cache/p1335.html
- ../research/cache/find.py
- ../research/cache/check-0.json
- ../research/cache/comments-7611.json
- ../research/cache/accepted.json
- ../research/cache/results.json
- ../research/cache/graph.json
- ../datasets/physics-commons-git/tasks/PC-001335/environment/task/task.md
- ../datasets/physics-commons-git/tasks/PC-000381/environment/task/task.md
- ../datasets/physics-commons-git/tasks/PC-002940/environment/task/task.md
- ../datasets/physics-commons-git/tasks/PC-006098/environment/task/task.md
- ../datasets/physics-commons-git/tasks/PC-005422/environment/task/task.md
- ../datasets/physics-commons-git/tasks-2/PC-015509/environment/task/task.md
- ../physics-commons-main/problems/index.csv

## 8. Independent geometric audit received locally

The read-only audit in research/verification/PC-1335/geometry.md extends the zero-distortion argument to a nonzero bond-length tolerance when b=0. Its main exclusion is conditional on a stationary connected planar edge-to-edge tessellation, finite second local count moment, centers defined as vertex means or area centroids, and six shared-edge neighbors used for the local sixth-order mark. It proves failure of pair-normalized g6 decay for a < sqrt(192456/802009)=0.489864656728951, with the candidate sqrt(4050/16919)=0.489260513056698 recovered at a different weight. It separately gives a Delaunay-center sufficient exclusion a < 1/sqrt(2310)=0.0208062594644120.

This audit matters because the source paper defines g6 on progenitor points and their triangulation neighbors, whereas PC-1335 asks for cell centers and the second-stage procedure moves the network vertices. The new theorem is therefore recorded with its center and neighbor convention, and the exact triangle-centroid periodicity observation is kept separate from arbitrary final-network claims.
