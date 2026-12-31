# 分享包核查摘要

原 `review` 清单的 18 个文件和原 `common_msoa` 清单的 47 个文件均通过 SHA-256 校验。共享包中的流量矩阵、拟合结果、MSOA 面积表、borough 覆盖及分块清单取自这些结果。几何汇总移除了原始源路径、运行平台和无效环的位置坐标，保留面积、原因类型和四条修复记录。

基线模型使用外部 `analysis.json` 重放，完整结果、八次删块和参考结果一致，耗时 2.37 秒，峰值 RSS 为 96,796 KiB。共同支持模型重放了完整支持与三个共同支持口径的通勤和两种机会模型，完整结果及八次删块与保存值一致，耗时 7.51 秒，峰值 RSS 为 98,312 KiB。数值库单线程，环境为 Python 3.10.15、NumPy 2.0.1 和 SciPy 1.14.1。

增加显式流量文件参数后，使用包内矩阵再次重放共同支持模型，通过同样的结果核对，耗时 8.71 秒，峰值 RSS 为 98,452 KiB。

```sh
python -B replay_baseline.py --analysis "$EXTERNAL_ANALYSIS"
python -B replay_common.py --analysis "$EXTERNAL_ANALYSIS"
python -B replay_common.py --analysis "$EXTERNAL_ANALYSIS" --flows results/flows.json
```

2021 对照表提取器对既有 GLA ZIP 生成 1,002 条记录，输出 SHA-256 与原审计对照表一致。参数化几何比较和流量汇总脚本已检查命令行入口，本次整理未再次扫描完整源表。原始扫描曾校验 2011 年 2,402,201 行、2021 年 120 个分块和两年的完整区级矩阵。21 个同站重复分块未保存第二份响应，不能从本包重新核验当时的重复读取。

包校验程序检查 SHA-256 清单、Markdown 内部相对链接、禁止的原始数据文件类型，以及常见用户目录路径和本机用户名模式。该扫描覆盖可识别的模式。每个包内文件的来源和许可状态见 [来源与许可](SOURCES.md)。
