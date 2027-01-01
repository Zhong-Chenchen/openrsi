# within-bin 审计报告

审计模型为 **GPT-6.1 Terra ultra**。审计只读取协调会话提供的三个文件、PC-1910 已锁定的 coverage、estimate、锁文件和本地 JARVIS 归档。没有改动预测文件、锁文件或私有轨迹。所有新写入仅限本文件。

## 输入指纹

工作目录为 `PC-1910`。以下 SHA-256 是审计开始和结束时读取到的值。

| 文件 | SHA-256 | 行数 |
|---|---|---:|
| `../research/verification/PC-1910/within_bin.py` | `a0303a55f51edc65bcb50a01ca1ec204029e32f9253edccaeabca384016ee08e` | 173 |
| `../research/verification/PC-1910/within_bin.csv` | `354c550a9bbf721727d131ec952273cbb111d80fbcbe924b09ac2ee8aadbdf1c` | 81，含表头 |
| `../research/verification/PC-1910/log.md` | `17b81bc6a3cb2290c5c9042d6f16b92b6117804c258cd0696870ef09057cb5f6` | 201 |
| `.cache/data/38521619.zip` | `d4c64660e9e1fa45c82bd8868a96ec10162195eed69636445972c05550d8d0d6` | — |

## 审计命令

```sh
cd PC-1910
sha256sum ../research/verification/PC-1910/within_bin.py \
  ../research/verification/PC-1910/within_bin.csv \
  ../research/verification/PC-1910/log.md
python3 -B - <<'PY'
from pathlib import Path
import hashlib, subprocess
src = Path('../research/verification/PC-1910/within_bin.py')
saved = Path('../research/verification/PC-1910/within_bin.csv').read_bytes()
run = subprocess.run(['python3', '-B', str(src)], capture_output=True, check=True)
print(hashlib.sha256(run.stdout).hexdigest())
print(hashlib.sha256(saved).hexdigest())
print(run.stdout == saved)
PY
```

上面的重放输出为

```text
354c550a9bbf721727d131ec952273cbb111d80fbcbe924b09ac2ee8aadbdf1c
354c550a9bbf721727d131ec952273cbb111d80fbcbe924b09ac2ee8aadbdf1c
True
```

独立数字复算使用标准库的 `JSONDecoder(parse_float=Decimal)` 读取同一个归档，单独读取两个 coverage CSV 和每个 task 的预测 CSV。复算实现重新建立 HH、LL 分组，按标签 `min` 和 `max` 选端点，按高端预测减低端预测计算两个 size 的差值，枚举同式有序置换，并用整数权重卷积 Poisson-binomial 分布。此 stdin 脚本没有创建文件。额外的完整置换核对命令为

```sh
python3 -B - <<'PY'
import math, sys
from itertools import permutations
sys.path.insert(0, '../research/verification/PC-1910')
import within_bin as w
checks = 0
for task in ('J4', 'J5'):
    common, pred, needed = w.panel(task)
    y = w.labels(needed)
    for side in ('HH', 'LL'):
        for ids in (g[side] for g in common):
            if len(ids) > 6:
                continue
            lo = min(ids, key=y.get)
            hi = max(ids, key=y.get)
            d = y[hi] - y[lo]
            if not d:
                continue
            for model in ('graph', 'frozen'):
                def wins(i, j):
                    gaps = [v-u for u, v in zip(pred[model][i], pred[model][j], strict=True)]
                    return all(0 < z < 2*d for z in gaps)
                pair_count = sum(wins(i, j) for i, j in permutations(ids, 2))
                full_count = sum(wins(p[ids.index(lo)], p[ids.index(hi)])
                                 for p in permutations(ids))
                assert full_count == math.factorial(len(ids)-2) * pair_count
                checks += 1
print('checks', checks, 'status', 'PASS')
PY
```

该独立核对实际完成 118 个模型与分组断言。只统计 HH 时为 62 个断言，与 `log.md` 的 62 个结果一致。

独立 Poisson-binomial 复算还逐行比较了 CSV 的 80 个数据行，输出为 `reference_rows_checked 80 all_match True`。

## 分组和极值选择

`within_bin.py` 第 80–88 行使用

```python
if 2 * b >= n: HH
if 2 * a < n:  LL
```

其中 `a=poor20000`，`b=poor55000`。这正好实现协议中的 `[.5,1]` HH 和 `[0,.5)` LL。独立读取 coverage 得到

| task | common formulas | HH rows | LL rows | HH within-side pairs | LL within-side pairs |
|---|---:|---:|---:|---:|---:|
| J5 | 5 | 9 | 11 | 5 | 21 |
| J4 | 82 | 300 | 371 | 1,823 | 4,983 |

第 126–142 行用 `min(ids, key=y.get)` 和 `max(ids, key=y.get)` 选 DFT 标签最低和最高的端点。预测差值按 `pred[high] - pred[low]` 计算，方向与标签排序一致。独立复算的极值组数为 J4 HH 41、J4 LL 37、J5 HH 3、J5 LL 1。跨度至少 `0.05` eV/atom 时分别为 J4 HH 19、J4 LL 14，J5 两侧均为 0。

相同标签的 `min` 和 `max` 按 CSV 的原始行顺序取首个极值。J5 HH 的 `C6CuFeK2N6` 中 row 1791 和 row 6401 都是 `-0.06701`，源码因此选 row 1791 作为高端点。这个行为与 `log.md` 所述的 first raw index 规则相符。

## 严格误差条件

对于正的 DFT 跨度 `d`，源码第 132–134 行要求两个 size 同时满足

```python
min(pred_high - pred_low) > 0
max(pred_high - pred_low) < 2 * d
```

这与每个 size 的 `abs(predicted_gap - d) < d` 完全等价。独立实现逐个比较两种写法，在所有非零跨度有序端点置换上没有不一致。`predicted_gap == 0` 和 `predicted_gap == 2*d` 的边界等值在这些检查中均为 0 次，因此当前表格没有由边界等值触发的差异。

`evaluate` 的 `span < minimum` 是严格小于，因而 `minimum=0.05` 包含恰好 `0.05`。所有实际极值跨度都不等于 `0.05`。离阈值最近的 J4 HH 跨度是 `0.04764`，J4 LL 是 `0.05403`，J5 HH 是 `0.03084`，J5 LL 是 `0.02671`，所以 `.05` 子集计数不受当前五位标签的等值边界影响。

## Native 数字复算

下表中的 `G/F` 表示 graph 与 frozen。`ordered` 只要求两个预测 gap 均为正。`better` 还要求两个 gap 均严格小于 `2*d`。`ref μ` 是每个 eligible formula 一票的随机置换期望，单位是公式数。

| task/bin/min gap | eligible formulas | ordered G/F | better G/F | ref μ ordered G/F | ref μ better G/F | all-pairs n |
|---|---:|---:|---:|---:|---:|---:|
| J5 HH / 0 | 3 | 1 / 2 | 1 / 2 | 0.83333 / 1.33333 | 0.83333 / 1.33333 | 4 |
| J5 LL / 0 | 1 | 0 / 1 | 0 / 1 | 0.40476 / 0.50000 | 0.35714 / 0.47619 | 21 |
| J4 HH / 0 | 41 | 12 / 27 | 11 / 22 | 14.76099 / 18.71128 | 13.10980 / 14.08912 | 1,823 |
| J4 LL / 0 | 37 | 20 / 26 | 15 / 15 | 13.85421 / 17.69304 | 11.53384 / 10.42901 | 4,983 |
| J4 HH / .05 | 19 | 10 / 14 | 9 / 11 | 6.97210 / 8.81128 | 6.87091 / 7.21689 | 458 |
| J4 LL / .05 | 14 | 9 / 11 | 8 / 8 | 5.22492 / 6.71122 | 4.96616 / 5.50174 | 1,373 |
| J5 HH / .05 | 0 | 0 / 0 | 0 / 0 | — | — | 0 |
| J5 LL / .05 | 0 | 0 / 0 | 0 / 0 | — | — | 0 |

这些值与 `within_bin.csv` 逐字段相符。随机置换的每个公式试验有 `m(m-1)` 个等概率有序端点，成功数为 `a` 时概率为 `a/[m(m-1)]`。第 102–123 行的整数卷积、期望、2.5% 与 97.5% 分位点及 `P(reference >= observed)` 计算均通过独立重算。

## 公式权重

端点 observed 和 Poisson-binomial reference 都是每个公式一票。`all_pairs_equal_formula_fraction` 先在每个公式内计算 pair fraction，再对 eligible formulas 取算术平均。这是源码第 164–169 行的明确公式加权定义，不是把所有 pair 合并后按 pair 数加权。

两种分母会产生明显不同的数字。例如 J4 HH、min gap 0、graph、better 的 CSV 数值是公式等权 `0.180003`。若按 1,823 个 pair 合并后加权，独立计算为 `883/1823 = 0.484366`。这不是 CSV 的算术错误，字段名已经标明了 equal-formula fraction，但报告结果时不能把它解释成 pair-weighted fraction。

## 标签精度

对同一归档分别使用默认 float 再 `Decimal(str(value))`，以及 `JSONDecoder(parse_float=Decimal)` 直接保留 JSON 数字，691 个 J4/J5 common-support 行的 formation label 完全相同。formation label 的小数位分布为

```text
5 位 610 行，4 位 69 行，3 位 12 行
```

因此源码的 Decimal 转换没有引入新的二进制浮点尾数。按归档实际数字复算得到的极值阈值结果与 CSV 一致。

relaxed field 在同一 691 行上的小数位分布是 5 位 627 行、4 位 53 行、3 位 8 行、2 位 2 行、1 位 1 行。对 relaxed field 使用同样的 ±0.000005 包络时，除下表三组外，J4 LL 的 `CoFe3Li4O8` 也出现两端差 `0.00001` 的合并歧义。relaxed field 也没有极值跨度处于 `0.05 ± 0.00001`。

数据库导出字段按五位小数保存。若把每个值视为独立的 ±0.000005 eV/atom 舍入包络，以下极值存在标签精度歧义

| task/bin/formula | 受影响端点 | 当前标签情况 |
|---|---|---|
| J4 HH / `C5CdH6O4` | 低端 row 22059 或 18950 | `-0.59372` 与 `-0.59371`，差 `0.00001`，包络允许合并 |
| J4 LL / `B2H8KNa` | 两端可能合并 | `-0.40101` 与 `-0.40100`，差 `0.00001` |
| J5 HH / `C6CuFeK2N6` | 高端 row 1791 或 6401 | 两者都是 `-0.06701`，差 `0.00000` |

没有一个极值跨度处于 `0.05 ± 0.00001`。因此 `.05` eligible 公式数稳定，但 min-gap 0 下的极小跨度端点和命中标志不能被五位标签精度完全保证。J5 HH 的高端若从 row 1791 改为 row 6401，graph 的两个正 gap 会从成功变为失败。这是标签精度的敏感性，属于源码之外的审计限制。

## relaxed-energy 替代

`log.md` 第 139–140 行把 `formation_energy_peratom` 和 `optb88vdw_total_energy` 读为两种标签。PC-1910 的来源核查记录将后者确定为 eV/atom 的 rounded relaxed field，协议说明同一 reduced formula 内的共同 elemental reference 会抵消，所以用 relaxed field 直接形成同式 gap 在逻辑上成立。

我把 native label 替换为 `optb88vdw_total_energy`，保持锁定预测不变，并分别用 relaxed label 选端点和计算 `d`。结果如下。

| task/bin/min gap | native ordered G/F | native better G/F | relaxed ordered G/F | relaxed better G/F |
|---|---:|---:|---:|---:|
| J4 HH / 0 | 12 / 27 | 11 / 22 | 12 / 27 | 11 / 22 |
| J4 HH / .05 | 10 / 14 | 9 / 11 | 10 / 14 | 9 / 11 |
| J4 LL / 0 | 20 / 26 | 15 / 15 | 20 / 26 | 15 / 15 |
| J4 LL / .05 | 9 / 11 | 8 / 8 | 9 / 11 | 8 / 8 |
| J5 HH / 0 | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 1 |
| J5 LL / 0 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 |

J4 的 aggregate endpoint flags 在两种标签下完全不变，`CoLiO4Si` 的 HH 低端 ID 从 row 39837 变为 row 59290，但两个模型的 flags 都不变。J5 HH 的 `C5H3NO2S` native span 是 `0.03084`，relaxed span 是 `0.02875`。frozen 预测 gap 为 `0.0611511` 和 `0.0608128`，native 时都小于 `2d=0.06168`，relaxed 时都大于 `2d=0.05750`，所以 frozen better 标志从 2/3 变为 1/3。这个差异来自 relaxed 替代本身，不能把 `log.md` 对 J4 的“same aggregate contingency table”概括为 J5 也相同。

## 结论

1. J4/J5 的 native CSV 可由锁定输入逐字重放。HH、LL 方向、极值排序、严格 `<` 误差条件以及随机置换卷积没有发现代码或数字错误。
2. 公式权重是有意的 equal-formula weighting。`all_pairs_n` 不能用来推断该列采用了 pair weighting。
3. Decimal 读取没有改变 691 个标签的数值，但五位导出精度对三个极小跨度极值组留下可见敏感性。J5 HH 的一个 graph 端点命中会随并列高端选择改变。
4. relaxed-energy 直接 gap 替代在同式、同单位 eV/atom 的前提下成立。J4 聚合 flags 稳定，J5 HH frozen better 指标对该替代敏感，且 J5 的同式支持很稀疏。
