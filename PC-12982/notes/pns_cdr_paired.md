# PNS 与电话样本的首府配对探索

## 配对及复现范围

26 个州首府在已有电话样本派生表中均存在唯一的 IBGE 市镇代码匹配。`results/linkage.csv` 对每个首府的电话来源代码与配对后的代码均标记为 `matched`，且与 PNS 派生表代码和城市名称一致。2013 年人口和 2019 年城市化面积逐项相等。电话派生表的七种既有控制年份和图年份版本，在各首府的 W 和 2019 年面积上均一致。联邦区单列，在本次 26 首府分析中排除。

这是派生表层面的可靠代码配对。PNS 是由州代码与首府调查域标识映射至市镇代码，电话居民位置通过原研究的推断方法确定。已使用的 W 来自既有见证表，主会话随后逐个对照原始电话工作簿，26 城的 K 和 Users 与配对表一致，结果见 `results/pns_cdr_paired/source_check.txt`。个人和联系人均未作配对，PNS 首府域也包括一部分农村受访者。

基于既有 26 城派生表重现的等城均值为 **5.04531230**，设计标准误为 **0.05713087**，以 2526 个自由度的 t 近似得到 95% 区间 **[4.93328417, 5.15734043]**。PNS 加权均值表与独立保存的设计估计表最大绝对差为 `9.77e-15`。区间与 `notes/pns2013.md` 的已报告结果一致。

此次配对复现读取已保存的加权城市汇总与设计协方差，未重新处理个人微数据。独立配对审查按既定路径 `.cache/pns2013/PNS_2013.zip` 查找未成功。主会话随后在本题本地 `research_agents/survey_resume/raw/pns2013.zip` 找到原始档案，其 SHA-256 与此前验证值一致。此前从微数据重算与独立设计审查的范围见 `notes/pns2013.md`。

## 配对斜率

对同一批 26 个城市分别拟合等城市权重模型

```text
log(城市指标) = 截距 + 人口系数 × log(2013 年人口)
                         + 面积系数 × log(2019 年城市化面积)
```

PNS 城市指标为以调查选定成人权重 `V00291` 计算的亲属及非亲属好友讨论人数均值。电话指标 W 为既有单运营商电话样本中不同呼出联系人数量的均值。原论文将联系人定义为其他同城样本用户，城市汇总无法独立验证逐条筛选。每个首府的调查加权均值进入回归一次，城市之间采用相等权重。

| 面积系数 | 点估计 | 城市 HC3、t(23) 95% 区间 | 配对城市 bootstrap 95% 百分位区间 |
| --- | ---: | ---: | ---: |
| PNS 讨论人数 | -0.078777 | [-0.394367, 0.236812] | [-0.322979, 0.167869] |
| 电话 W | -0.087360 | [-0.179400, 0.004680] | [-0.162334, 0.001815] |
| PNS 减电话 | 0.008583 | [-0.264199, 0.281366] | [-0.205493, 0.226855] |

差值的城市 HC3 直接拟合 `log(PNS 均值) - log(W)`，因此保留同一城市两项指标残差的协变动。城市 bootstrap 对完整的城市配对组和两个控制变量共同重抽样，每次重算两条斜率和差值，10,000 次抽样全部有效，随机种子为 `20261230`。两条斜率在城市 bootstrap 中的协方差为 `0.00275186`。该区间依赖把这些州首府作为可交换城市样本的工作模型，对于实际有意选取的首府集合应谨慎解释。

固定这 26 个城市、电话 W 和控制变量，用既有 PNS 设计协方差对 `log(PNS 均值)` 的面积系数作 delta 法传播，所得设计标准误为 **0.037074**。相应的 PNS 减电话斜率差设计正态近似 95% 区间为 **[-0.064080, 0.081247]**。它仅描述 PNS 调查设计部分，未计入电话抽样误差或城市之间变异。既有设计协方差将家庭居民校准目标、选定成人后分层及其协方差联合线性化，采用有放回的一阶抽样近似。公开文件缺少的部分抽中 PSU 无法补回，其覆盖率没有由此得到验证。

城市 bootstrap 反映首府间观测差异，PNS 城市均值本身已含调查噪声。该区间和固定城市调查设计区间分别陈述，不能在没有额外联合模型时将两个方差简单相加。城市 HC3 和 bootstrap 也未将电话抽样机制或地图测量误差建模。

## 指标与时间限制

PNS 问的是能舒适地讨论几乎任何事情的亲属和非亲属好友，问题未限定对方居住同城，也没有规定联系时间窗口。电话 W 统计运营商样本中的不同呼出电话联系人，观察对象、抽样机制和联系定义都不同。PNS 实地调查从 **2013-08-12 至 2014-02**，电话呼叫窗口为 2013 年 3—4 月，原论文正文和附录给出的确切日期不同，人口估计时点为 2013-07-01。城市化面积名义年份是 2019，存在六年错位。

六年比较的是调查名义年份与面积产品名义年份，不能解释为每次访谈与面积影像的精确时差。独立复核发现，26 首府已完成访谈的 M003 信息提供者字段有 24,999 条空白。由于跳题条件尚未核实，不能将这些空白直接判定为本人作答。

最新复核从原始公开档案重新计算 25,206 份完成访谈的 26 城加权均值，并按 FWL 公式重算斜率，结果与既有派生表及配对结果一致。它还以原种子重放城市 bootstrap，未重新构造 PSU 协方差。主会话改写输入路径后只复跑了 `--draws 0` 的短检查，计数、配对、斜率与固定城市设计传播结果均与该复核逐项一致。复核代码使用 `xlrd` 读取字典，提交的汇总输出不复制个人记录或字典原文。代码 SHA-256 为 `d9fdffc098a644c3da9bc72fe94b493206aafc1d38367ec6d535bb62530a0088`，短复核 JSON SHA-256 为 `ea3766bad94c4e6b84852c59f4d819d38bfbb7c76c1d24ab49804990086ad74a`。

两项斜率和其差值是探索性描述，不能用于验证模型接触数 `n_c`，也不能测量电话样本或 PNS 的实际误差。

## 来源与许可状态

输入为已有的 `results/pns2013_capitals.csv`、`results/pns2013_design_capitals.csv`、`results/pns2013_design_covariance.csv`、`results/calibration_audit_terra_witness.csv` 和 `results/linkage.csv`。每项 SHA-256 及完整结果保存在 `results/pns_cdr_paired/results.json`。PNS 的加权、调查设计、抽样计划、公开档案与时段记载见 `notes/pns2013.md`，电话资料与人口、面积来源见根目录 `README.md`。

PNS 2013 档案据现有说明可公开下载，IBGE 将其与另行受限的可识别微数据区分。该档案的明确再分发许可证在现有说明中未找到。电话工作簿和人口、面积聚合资料的具体再分发许可未在此次限定资料中核实。所有输出仅为本地派生汇总和代码，没有复制个人记录或受限原始数据。后续分享前需单独核实适用条款。

## 文件及运行

- `src/pns2013/paired_compare.py` 进行配对检查、加权汇总复核、斜率估计与抽样。
- `src/pns2013/paired_compare_check.py` 使用单次重抽样循环及独立最小二乘实现复核估计与区间。
- `results/pns_cdr_paired/paired_capitals.csv` 保存 26 行匹配后的城市汇总。
- `results/pns_cdr_paired/results.json` 保存参数、输入哈希、数值结果和抽样诊断。
- 独立审查目录的 `commands.txt` 保存运行环境、检视命令、失败和程序哈希。

独立校验的 10,000 次 bootstrap 差值区间与主程序的最大绝对差为 `1.25e-15`。PNS 的控制人口后的面积系数还由 Frisch–Waugh–Lovell 残差公式复核，差异小于 `1e-13`。另一项预先列明的独立复核从公开原始档案重算了 25,206 名选定成人的首府加权均值，并逐城删除、改变人口年份及调查设计协方差；结果和限定见 `notes/pns_paired_robust.md`。

## Reproduction

Run from the task root. The first command writes regenerated outputs only to the ignored replay directory. The second uses the saved derived output and separately checks the paired city bootstrap. The third checks the city codes, sample counts and phone means against the original workbook and verifies the PNS archive hash without processing PNS records.

```sh
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/pns2013/paired_compare.py --draws 10000 --seed 20261230 --outdir .cache/pns_cdr_paired_replay
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/pns2013/paired_compare_check.py
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/pns2013/paired_source_check.py
```

For the later independent review, supply local paths to the PNS ZIP, its XLS dictionary and SAS layout. Install or otherwise provide `xlrd` 2.0.1 in the selected environment. The optional `--xlrd-wheel` argument accepts a local wheel path. This example skips the already completed bootstrap and writes no file.

```sh
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/pns2013/paired_adversarial_check.py --pns "$PNS_INPUT" --dictionary "$PNS_DICTIONARY" --sas-layout "$PNS_SAS_LAYOUT" --draws 0
```

Use `--draws 10000 --seed 20261230` to repeat the same-seed bootstrap if needed. An optional `--output` writes a new aggregate JSON and refuses to overwrite an existing file.
