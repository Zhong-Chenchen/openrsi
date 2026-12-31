# Bootstrap 与 GDP sensitivity 审查报告

审查时间为 2026-12-30 UTC。本阶段使用 GPT-6.1 Terra ultra，延续前阶段 GPT-6.3 Astra 的结果，未覆盖前阶段记录。所有命令在 PC-6727 执行，使用 scripts/run 将 BLAS、OpenMP 和 NumExpr 限制为单线程。没有启动新的长实验，没有 GPU，没有对外操作，也没有执行 Git 写入。

## 审查范围

- scripts/hierarchy_bootstrap.py
- scripts/gdp_sensitivity.py
- results/us_gdp/hierarchy_mc_6727311/
- results/us_gdp/hierarchy_mc_6727312/
- results/us_gdp/hierarchy_mc_6727313/
- results/us_gdp/sensitivity.csv
- results/us_gdp/sensitivity_starts.csv

审查脚本和所有原始重放日志保存在本目录下的 audit_bootstrap/。manifest.json 记录完整命令、行数、校验和、失败和修正。

## hierarchy bootstrap

主结果 hierarchy_mc_6727311 有 201 行 draws 数据，对应 replicate 0 到 200，另有 19 行测试汇总。所有数值有限，参数都在 Hierarchy 的边界内。独立审查脚本从 draws 重新计算 19 个检验的 observed value、exceed count、Monte Carlo p 值、分位数和二项置信区间，全部与 tests.csv 相符。

两次从空目录开始的 seed 6727312 重放得到完全相同的文件。每次都有 3 行 draws，replicate 0 到 2，以及 19 行 tests。

seed 6727313 先完整生成 replicate 0 到 2，然后保留完整目录，并把断点截为 header 加 replicate 0、1，再继续到 replicate 2。审查暴露出原脚本的文本重放问题。断点读取时，starts 被解析成浮点数，恢复后文本中的 1 变成 1.0。数值和 tests 完全相同，draws 的字节哈希因此不同。修正后将 replicate 和 starts 都按整数读取，恢复结果与完整运行逐字节一致。原始问题输出保留在 audit_bootstrap/hierarchy_mc_6727313_postfix_bug/，没有删除中间证据。

当前三个 seed 目录均同时包含 draws.csv 和 tests.csv，没有残留 running.csv，也没有活动的 bootstrap 进程。

## GDP sensitivity

完整重放 scripts/gdp_sensitivity.py 与重放前的两个输出逐字节相同。输出有 8 个预期模型和约束组合，sensitivity_starts.csv 有 27 个优化起点记录。独立审查验证了行顺序、样本数 n=381、自由参数数 k、扩展后的参数边界、beta=1 约束、logit 变换、BIC 公式、每个模型的最佳起点和投影梯度。所有数值有限，最大投影梯度为 3.65e-5。

| 模型 | 约束 | beta | BIC | K3 p |
|---|---|---:|---:|---:|
| Matérn expanded | free | 1.144043885 | 7235.849751 | 0.072952 |
| Matérn expanded | linear | 1 | 7384.228697 | 3.22e-15 |
| Exponential expanded | free | 1.144993597 | 7236.247816 | 0.066311 |
| Exponential expanded | linear | 1 | 7385.446899 | 3.97e-15 |
| Matérn hetero | free | 1.127567407 | 7235.577452 | 0.085278 |
| Matérn hetero | linear | 1 | 7245.765977 | 0.143649 |
| Matérn quadratic | free | 1.138016875 | 7241.380535 | 0.126261 |
| Matérn hinge | free | 1.105834427 | 7239.598690 | 0.153739 |

这些数值只表示审查对现有结果的复核，不改变模型适配性结论。bootstrap 的 200 次重拟合仍按原结果解释，不能由这次文件完整性审查单独扩大推断范围。

## 重放命令

    URBAN_PYTHON=python3 sh scripts/run scripts/hierarchy_bootstrap.py --seed 6727312 --count 2
    URBAN_PYTHON=python3 sh scripts/run scripts/hierarchy_bootstrap.py --seed 6727313 --count 2
    URBAN_PYTHON=python3 sh scripts/run audit_bootstrap/audit_hierarchy_bootstrap.py
    URBAN_PYTHON=python3 sh scripts/run scripts/gdp_sensitivity.py
    URBAN_PYTHON=python3 sh scripts/run audit_bootstrap/audit_gdp_sensitivity.py

## 当前 SHA-256

    scripts/hierarchy_bootstrap.py  74dd61e0ab9308e735f0a0b44d99e2a632a96eef3a5e665137f5633c244f4633
    scripts/gdp_sensitivity.py      8dfe4357040c0b03a3567d9583fb4447a3b24302c7e073625a8bc45946d8454e
    hierarchy_mc_6727311/draws.csv  edb19152722e80c17e3d0cc73310c34bf097b48f06b4e87c0e986440e172c28c
    hierarchy_mc_6727311/tests.csv  85bd682f87ebaf7833f2ed82aeaa5072273874707cab6ee6325d7961b3394390
    hierarchy_mc_6727312/draws.csv  e78a829a3dceb197be32ed5b64e7171cc498fa2e1f680ccc7f321a804831beca
    hierarchy_mc_6727312/tests.csv  9b69283abb9cb54414c96868dbc91447e6e6c9350ebd5a08bcf4cd17c0c4384d
    hierarchy_mc_6727313/draws.csv  6a017f80a7f01c004aa50cfc57681c045299cdd9f4e109d1a4154468aeb7f9fd
    hierarchy_mc_6727313/tests.csv  1b0151b1fad6c6b8edb2732ef68479b80aae34bdb98c7bb018cc531cb1d762ba
    sensitivity.csv                  59b593ebca1988232f927cbdec50509edb152ab3c3de41e47f88e247519d13e0
    sensitivity_starts.csv           a7b1ba77274521dbbb4477867f5cbaa7261214f8a0a9c0c806f74b9261919595

修正的最小文本差异另存为 audit_bootstrap/hierarchy_bootstrap.patch。完整命令与证据索引见 audit_bootstrap/manifest.json。

