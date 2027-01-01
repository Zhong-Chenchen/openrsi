# Uniform reference route review

审查由 GPT-6.1 Terra ultra 完成。审查脚本位于 scripts/verify_uniform_terra.py。运行命令是

    python3 -B -u scripts/verify_uniform_terra.py

脚本只读检查来源、标签、CSV 和锁状态，没有启动训练，也没有写入已有结果。

## 来源和单位

- JARVIS archive 是 .cache/data/38521619.zip，SHA-256 为 d4c64660e9e1fa45c82bd8868a96ec10162195eed69636445972c05550d8d0d6。压缩包只包含 jdft_3d-12-12-2022.json，共有 75,993 行，所有行的 func 都是 OptB88vdW。
- 归档中的 optb88vdw_total_energy 有 75,993 个有限值。它的数值精度主要是五位小数，字段名包含 total_energy，但本发布中的数值按每原子能量使用。
- 归档里 75,993 行使用每原子解释时，field - unary_mean - formation_energy_peratom 的绝对误差分位数为 3.70190476e-6、3.36097333e-4、1.34035067e-1、5.5655e-1。共有 70,763 行低于 1e-3 eV/atom。
- 把同一字段误当作 cell total 后再除以原子数，绝对误差分位数变为 2.66435831、5.30430031、6.76110856、9.52347875 eV/atom，只有 310 行低于 1e-3 eV/atom。
- wheel .cache/ref/jarvis_tools-2022.12.11.whl 的 SHA-256 为 a72c44d1754b66fe3d7131c06ecd44a5a14e89125403cfa429611fad2570eec4。其中 jarvis/analysis/thermodynamics/energetics.py 的 form_enp 先以 cell total 减去元素参考，再除以原子数并四舍五入五位。jarvis/db/vasp_to_xml.py 的导出逻辑把 relaxed_energy 写成 final_energy / num_atoms 后四舍五入五位。这解释了 archive 字段在这里应按 eV/atom 解释。

## unary 参考和算术

- .cache/data/unary.json 的 SHA-256 为 c1072ce55297a814774e8d151cf5160b38eb88f13930be29917d2e95f1ecc583，包含 89 个元素。wheel 内置的 jarvis/analysis/thermodynamics/unary.json 与该文件字节级一致。
- scripts/uniform.py:22-30 校验 unary 文件哈希，把参考值转成 Python float，用 math.fsum 累加实际 atom list，再除以原子数。formation 在减法后没有再次四舍五入。
- 独立 Decimal 重算了全部 75,993 行，并与 production float 路径比较。最大绝对差为 2.17581449e-15 eV/atom，没有一行超过 1e-14 或 1e-12。这说明 float 实现没有引入达到标签精度的数值变化。
- U targets 保存在 float64 的 NPZ 中。U5 和 U4 的 target 都与 production formation() 位级相同。与 Decimal 结果转成 float 的最大绝对差分别为 2.08166817e-15 和 2.17881269e-15 eV/atom。

## U5 和 U4 标签、划分与复现

- 两个任务都使用 55,000 个训练行、2,500 个开发行和各自的测试行。U5 测试有 463 行，U4 测试有 4,064 行。每个任务的训练和测试集合均无重叠，缓存的 J split 与当前 split() 逐项一致。
- U5 的 20,000 行和 55,000 行 target SHA-256 分别是 0f2fabba0ffcfe7d7864da6cb604a65ab6081295921f0dcf4903c151ada9d746 和 2047bcea0d1f350393bc9769f2e234e8538a928f50ee82c3ca82adb30e5b0fb7。
- U4 的 20,000 行和 55,000 行 target SHA-256 分别是 fbd99b5f43250de8883fc290ae6d7d51b849581beaa1dc342876c6daeafb802c 和 2bcb8272f4503682abf7b16683ef1c87f63f28c143d0727ef49bde0949140099。
- U4 和 U5 训练前缀共享 40,699 个 row ID，这些行的 target 完全相同。不同任务的标签没有发生交叉覆盖。
- 按同一规则重算的 standardized target 相对 native formation_energy_peratom 的绝对偏移，在全 archive 上中位数为 3.7019e-6，超过 1e-3、1e-2 和 1e-1 eV/atom 的行数分别为 5,230、2,032 和 929。uniform-training 记录的 U4/U5 训练前缀计数与脚本重算一致。这个偏移来自参考约定和发布字段，U 路线保留了每一行，没有筛除异常行。
- fit_inputs.training_labels() 只读取 U 的训练 NPZ。learn.run() 把 target[:n] 传给 fit，测试索引只用于生成预测。训练脚本没有导入 score 标签。score.Panel.labels() 在评分阶段才从同一 archive 和同一 unary 表重算 U 测试标签，因此训练和测试使用同一参考规则。
- learn.py 固定 PyTorch 和 NumPy seed 为 1910、1911、1912，启用 deterministic algorithms 和单线程。checkpoint digest 包含任务、规模、模型、seed、输入数组和脚本内容。这个静态设置支持可复现训练，但本次审查没有启动 graph 或 composition 训练。

## U CSV 和锁

当前已经出现四个 frozen U CSV，均通过独立行级检查，且没有写入改动。

| 文件 | 行数 | 测试行对齐 | 独立 frozen ridge replay 最大绝对差 | SHA-256 |
| --- | ---: | --- | ---: | --- |
| U5-20000-frozen.csv | 463 | 通过 | 3.27e-13 | e64e83a881223e907ca2f3cccab5e9405093bf25de9fff7cff6727411e67e770 |
| U5-55000-frozen.csv | 463 | 通过 | 2.77e-13 | 96227f31ec5230de7ab0ccfe0c00c0b784e8cd35a163c5bfaf209b46042a5523 |
| U4-20000-frozen.csv | 4,064 | 通过 | 2.03e-13 | 2642c76bdc13ec19087f2935c900ff89cad8c1c6959e4d74af7db94056cbcb2e |
| U4-55000-frozen.csv | 4,064 | 通过 | 4.87e-13 | 8a05eebf0d0474785b41a4f233ccdbd16e6972ce32f29239cc7bbf96d66e28d3 |

独立 replay 只在内存中重建 frozen feature 和 ridge 解，没有启动训练，也没有覆盖 CSV。差异在 BLAS/累加顺序造成的 1e-12 eV/atom 以内，CSV 中所有预测均为有限值。

U5 和 U4 的 graph、composition CSV 尚未出现，因此 score.py --lock 目前无法为 U 任务建立完整 manifest。当前没有 U5-lock.json 或 U4-lock.json。这意味着四个 frozen 文件尚未得到 lock 保护。

scripts/fit_inputs.py:59-70 通过临时文件后 tmp.replace(path) 写预测文件，已有预测文件可以被同名重跑覆盖。score.py:132-136 在普通评分前重新比较 lock manifest，内容变化会使评分失败。score.py:173-180 在创建 lock 时也拒绝与旧 lock 不一致的文件。保护机制会在后续锁校验时 fail closed，但当前 U 没有 lock，所以现有 frozen CSV 暂时不具备锁定后的不可变性。

## 结论

统一 U 路线的来源、单位解释、unary 参考、Decimal/float 算术、训练标签和测试标签路径均通过独立检查。U4/U5 target 工件可复现，四个已生成的 frozen CSV 行级完整且可在 5e-13 eV/atom 量级重放。U graph/composition 训练和完整 U locks 仍未产生，因此 U 预测整体尚未达到锁定状态。后续若生成全部模型，应先创建并保留 U4/U5 locks，再进行 score.py 评分。
