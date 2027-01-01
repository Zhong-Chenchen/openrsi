# PC-7588：速度协方差、D1 后验与宿主匹配核验

核验日期：2027-01-01。只读公开输入；数值计算没有重做删三宿主枚举。下文区分直接证据、条件假设和无法从当前汇总文件识别的部分。

## 可复核输入与方法

* 本地公开资料均在 `../research/submission-refresh/round11/sources/`：`README`、`Pantheon+SH0ES.dat`、`Pantheon+SH0ES_STATONLY.cov`、`Pantheon+SH0ES_STAT+SYS.cov`、Stiskalek et al. 的 `2509.09665.pdf` 和对应 `.txt`、Dong et al. 的 `2610.31181.pdf` 和对应 `.txt`。本地 Stiskalek PDF 的 SHA-256 为 `926182e298a03c158d16b8ec34bb3540c2e262b4ec7053fa5ef8da6f61a70c22`；PDF 第 9 页与第 25 页已直接用 `pdftotext -layout` 核对。
* 另只读核对两项原始论文公开 PDF：Brout et al., *The Pantheon+ Analysis: Cosmological Constraints*, arXiv:2202.04077，§2.2–2.3、§3.1.2–3.1.3，DOI 10.3847/1538-4357/ac8e04；Riess et al., *A Comprehensive Measurement of the Local Value of the Hubble Constant*, arXiv:2112.04510，Table 1、Fig. 2、§6.9，DOI 10.3847/2041-8213/ac5c5b。这两篇不在所给本地 snapshot 中；是在线只读核验，不能写成已在 snapshot 中下载。
* 从 `PC-7588` 执行 `python3 -B scripts/audit_covariance_scope.py` 可重现本文矩阵元素、计数、哈希和角距离。脚本标准库单线程、只读，检查表行数与两个矩阵 1701² 元素数。数据行号从 1 开始、**不含**表头；文件行号则是数据行号加 1。矩阵按 README 顺序将首行维数去除后行优先取值。
* 数据 SHA-256：表 `1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8`；STATONLY `9f177129a332735d3637affd20054080d5260815f3ca0809120c05b2c902297f`；STAT+SYS `abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc`。

### 另外两篇 PDF 的在线访问记录

以下为前述在线只读核验实际使用的 PDF 地址及工具，2027-01-01 UTC 访问；逐次调用的精确 UTC 时分秒当时未记录，现不能重建，故不编造访问时间。此段补记时本机 `date -u` 为 `2027-01-01 12:22:34 UTC`；这是**补记时间，不是 PDF 的访问时间**。

* Riess et al.，arXiv:2112.04510：`https://assets.science.nasa.gov/content/dam/science/missions/hubble/releases/2022/05/STScI-01G3BRDQACGQ2MY6083X8QXPK1.pdf#page=6`。使用 `web.run` 的 `search_query` 找到 NASA 托管 PDF，并用 `open`、`find` 读取 PDF 文本；通过 Table 1、Fig. 2 和 §6.9 核验宿主和较远样本。URL 中的 `#page=6` 是浏览器页面片段，工具的 PDF 文本搜索还覆盖全文其他页面。
* Brout et al.，arXiv:2202.04077：`https://www.pure.ed.ac.uk/ws/portalfiles/portal/326049804/2202.04077v2.pdf#page=15`。使用 `web.run` 的 `search_query` 找到爱丁堡大学托管 PDF，并用 `open`、`find` 读取 PDF 文本中的式 (3)、(5)、(14)–(15) 和 §3.1.2–3.1.3；`#page=15` 同样不限制文本搜索于该页。
* 两篇 PDF 均由在线工具返回文本内容，未将 PDF 字节保存到本地，故**没有这两次在线读取的文件 SHA-256**；工具结果也没有提供可审计的逐次 HTTP 状态、响应头或精确访问时间。不要把标题、arXiv 编号、网页缓存爬取时间或已有其他文件的哈希当作所访问 PDF 的哈希/时间。Brout 期刊站点的直接 `open/find` 返回 `Internal Error`；相关核验依据是上面的大学托管 PDF，不声称成功打开期刊页面。补记期间未再次联网。

## 逐行 VPEC 误差与发布协方差：什么可以证明

README 第 46–47、56–57 行定义 `VPECERR` 和把它在给定 LCDM 下传播为星等误差的 `m_b_corr_err_VPEC`。本表所有 1701 行的 `VPECERR` 都是 250 km/s；这只规定一个表格中的误差列，**不等于证明其平方在释放的联合矩阵的每一个对角元中都作为独立加项存在**。README 第 12、24、27 行说矩阵包含同一 SN 重复观测的统计相关与 Cepheid 宿主协方差，并警告星等误差列只能用于画图。

对当前文件直接取值（单位为 mag²，表中数值未经重新拟合）：

| 数据行 / 对象 | `m_b_corr_err_VPEC` | 列值平方 | STATONLY 对角 | STAT+SYS 对角 | `m_b_corr_err_DIAG` 平方 |
|---|---:|---:|---:|---:|---:|
| 1 / 2011fe, survey 51 | 1.4960 | 2.23801600 | 0.03079947 | 0.03177108 | 2.29889276 |
| 100 / 1999cp, survey 57 | 0.1967 | 0.03869089 | 0.01840825 | 0.02000169 | 0.07162153 |
| 342 / 2009cz, survey 56，HF | 0.0797 | 0.00635209 | 0.03179089 | 0.03522214 | 0.06701316 |

77 个 calibrator 光变行中有 **61 行**的 `m_b_corr_err_VPEC² > C_STAT+SYS[ii]`；D1 匹配子集的 73 行中也是 61 行。277 个 SH0ES Hubble-flow 行中该计数为 0；这个 0 **不证明**其矩阵分解恰为 250 km/s 列值平方。假设 `C = C_other + diag(m_b_corr_err_VPEC²)` 且 `C_other` 是协方差，则这 61 行的 `C_other[ii] < 0`，不可能成立。直接从全部这些 calibrator 对角线扣除此列的平方会得到非法矩阵。这个反例不排除较小的速度项、与其他项的交叉协方差、或其他协方差构造；它也不证明每个 calibrator 的所有速度相关误差都完全不存在。

表列的 `m_b_corr_err_DIAG²` 同样不能当作这两个 `.cov` 文件对应对角元素：上例 2011fe 的画图列平方约 2.299，而全矩阵同一行对角元为 0.03177。README 虽把该列描述为对角线误差并警告只能作图，但它没有说明它怎样对应到这些联合矩阵的逐项分解。以本次快照的实际数值为准，不能据列名假定逐行相等。

Brout et al. 的 Pantheon+ 方法式 (3)、(5) 明确一般的 SN 距离统计预算和重复 SN 行相关可包含红移及速度不确定度；§3.1.3 还讨论速度图系统项。其正文速度底噪为 240 km/s，而这里表列 `VPECERR` 是 250 km/s，故不能把论文通式直接当成此处全部行的精确 250 km/s 分块分解。Brout §2.3 式 (14)–(15) 的标准 SH0ES 联合似然在校准宿主处使用 Cepheid 距离、添加其协方差；§3.1.2 说明这一步的宿主红移不用于 SN–Cepheid 距离比较。这解释了为何必须区分 calibrator 和 HF 的使用场景，但不提供本快照中每个速度项的完整分解。

重复/共享的实际矩阵例子：2011fe 的两条光变行之间 STATONLY 为 0.00551919，STAT+SYS 为 0.00575443；N5468 中不同 SN 的 1999cp 和 2002cr（行 100、102）对应 0.01095859 和 0.01114426。这里不以这些合计元素反推每一种物理来源。**在完整协方差已使用的地方再独立加入同一已编码的噪声分量，会重复该分量；但仅凭汇总矩阵不能认定 D1 的新速度不确定度与旧项完全相同、完全不同，或计算其重叠量。**

## D1 条件化了哪些信息

本地 Stiskalek PDF 第 25 页 Table D1 和 Appendix D（`.txt` 第 2195–2219 行）明确：35 个宿主的距离与两套速度估计均采用 **SN apparent-magnitude selection**；Manticore 的速度把采样的外流 `V_ext` 纳入，并堆叠 MCMC 步和 80 个重建 realization。文中 `172.5 ± 27.3 km/s` 被报告为残余速度散布，不是 Table D1 给出的逐宿主、跨宿主联合样本。

更关键的是 PDF 第 9 页 §3.3.2 的式 (27) 与 (32)（`.txt` 第 690–735 行）：SN 亮度选择进入归一化，模型还使用 SH0ES **bias-corrected SN apparent magnitudes** 及其协方差构造 SN 亮度似然；同一宿主有多颗 SN 时只选最亮一颗。第 13 页 §5.1（`.txt` 第 1048–1059 行）再次说明 SN 亮度选择会使推断与 SN 数据耦合，而换成 Cepheid 亮度或宿主红移选择则有不同的依赖。

本地 `literature_audit_notes.md` 中“the study does not use SH0ES SN data in its H0 inference; it forward-models Cepheid periods/magnitudes, geometric anchors and host redshifts”的概括对 D1 所用 SN-selection 分支不成立。Stiskalek 第 3 页 §2 的确有类似“we do not use any SH0ES SN data”的宽泛句子，但具体的 §3.3.2 式 (32)、§5.1 与 D1 表注限定并澄清了该分支实际使用 SN 星等；不能只引用第 3 页的概括来断言 D1 的速度后验与本分析 SN 星等独立。

因此：

1. D1 是依赖 Cepheid 数据、宿主红移、重建模型和 SN 亮度选择及其 SN 星等似然的后验摘要，不是独立测得的原始速度 likelihood。若将它当作独立先验后再乘入同一批 SN 亮度的完整似然，就会复用其中已有的 SN 信息；如果再把相同的体积/选择因子原样相乘，也会重复该条件化。是否可以转换到另一选择模型，要有原模型的联合后验/样本和相应可计算的权重比；不能把表格的逐宿主区间自行当作该比值。
2. D1 所用最亮 SN 每宿主规则和 Pantheon 发布的多光变曲线规则并不完全相同；两者有观测与模型层面的重叠，不应声称两套似然逐行、逐项完全相同。全矩阵还包含 Cepheid 宿主协方差，而 D1 也使用相同梯级的 Cepheid 信息。D1 的速度与本分析中星等、Cepheid 误差的联合相关没有由每行边际区间给出，因此未知重叠不可通过把两个误差简单独立相加而消除。
3. `scripts/hierarchical_partial_id.py` 第 100–122 行把 D1 边际区间近似为 split-normal，指定宿主间相关，再与全发布协方差中的 GLS 噪声独立卷积。它没有直接再乘同一个体积选择因子，第 127–138 行的选择压力与 D1 传播是分开计算的；但这种 cut/pressure 模拟仍是条件敏感性示例，**不是**已验证的共享数据联合后验。不能据此判断重复速度方差的符号和大小，也不能证明结果是无偏的。
4. 给 D1 中场重建速度再加 `172.5 ± 27.3 km/s` 的残余模型是额外假设；D1 表注显示其速度包含采样 `V_ext` 与重建 realization，但仅凭表中边际摘要无法重建该残差与距离、选择和场速度的完整条件联合分布。不能断言额外残差必然重复，也不能断言它必然独立。重建误差/外流已进 D1 的具体部分，更不能再次无条件当成全新独立场误差。
5. Pantheon 光变曲线的 `biasCor_m_b` 修正与 Cepheid 宿主是否入样的 D1 选择函数是不同层次的问题；仅凭二者都涉及“selection”不能断言它们是同一个修正、也不能把两者自动视为相互独立。

## 1999dq 不属于 N5468

Riess et al. (arXiv:2112.04510) 的 Table 1 明确列出 `N0976 — 1999dq`、`N5468 — 1999cp,2002cr`、`N0105 — 2007A`；同文 §6.9 明确 1999dq 与 2007A 是两个较远、独立项目的宿主。Stiskalek 本地 PDF 第 3 页排除两个更远宿主，第 25 页 D1 包含 N5468，而无 N0976/N0105。故 D1 匹配样本排除 1999dq 与 2007A 是对的，**不能把 1999dq 的 N0976 主宿主归到 N5468**。

Pantheon 表给出：1999dq 数据行 148–149 的 `(RA,DEC)=(38.4987°,20.9751°)`、`zCMB=0.01334`；1999cp 行 100–101 的 `(211.6300°,-5.4469°)`、`zCMB=0.00998`；二者天角距约 163.103°。由此 `czCMB` 分别为 3999.23 和 2991.93 km/s；D1 的 N5468 值是 2992 km/s。Pantheon 自身 HOST_RA/HOST_DEC 为 sentinel，宿主名称的确定来自 Riess Table 1，而不只是角距或接近的红移。

现有 `notes/manticore_cid_map.tsv`、`scripts/intercept_replay.py` 把 1999dq 排除，规则正确；但 `host_cid_match_audit.tsv` 的 N5468 候选行仍列入 `1999dq`，与该文件自称的 `|Δcz|<2 km/s` 规则和实际数据不符，应视为错误的历史候选记录，不应用作映射依据。该提醒不改写其他人正在使用的文件。
