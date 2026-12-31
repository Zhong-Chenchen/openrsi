# 伦敦 2011—2021 年共同 MSOA 支持复核

[研究报告](report.md) 汇总完整支持、共有 MSOA 以及事后选定的 IoU 阈值结果。[来源与许可](SOURCES.md) 列出每个文件的来源、地理数据署名和仍待确认的授权问题。

本包保存派生 MSOA 面积对照、borough 流量矩阵、拟合结果、输入哈希及重建脚本。模型使用的固定距离和全区人口位于包外 `analysis.json`。该文件以及原始普查表、边界 ZIP、分块、工作簿和第三方 GeoJSON 均须由复核者单独提供。

2021 年处于疫情期间。两个年份的流量均包括 16 岁及以上人员，2021 年年龄表无法单独剔除 75 岁及以上人员。IoU ≥ 0.90 和 ≥ 0.95 为查看几何后选择的敏感性阈值。跨年边界和 2021 年工作地口径的限制见报告。

2011 边界 ZIP 自带的地理许可需要 ONS 与 Ordnance Survey 署名。2021 ZIP 的具体权利链以及本项目代码的再分发授权仍需由发布者确认。固定距离的第三方 GeoJSON 来源仓库提供 MIT 许可证，其上游地理数据来源仍需核实。 [许可详情](SOURCES.md)

## 检查与模型重放

在本目录执行下列命令核验随包文件。检查脚本使用 Python 标准库。

```sh
sha256sum -c SHA256SUMS
python -B verify_package.py
```

将 `EXTERNAL_ANALYSIS` 指向接收者自行取得的既有分析文件后，可使用 NumPy 和 SciPy 重放基线与全部共同支持模型。两个脚本默认只读取包内文件并将结果写到标准输出。它们在导入数值库前设置单线程。

```sh
python -B replay_baseline.py --analysis "$EXTERNAL_ANALYSIS"
python -B replay_common.py --analysis "$EXTERNAL_ANALYSIS"
```

上面使用的 `analysis.json` 包含 32 区固定距离、2011 与 2021 年的整个 borough 人口、八个地理块及既有基线矩阵。本次使用的文件为 90,984 字节，SHA-256 为 `b0cc5b52ba215c12998f625417f4649bd3d75398f114f58fdbb08c8472b86860`。完整来源及所有外部输入的哈希见 [输入清单](inputs/source_hashes.json)。

## 从原始数据重建

以下命令使用接收者自己提供的 `OLD_ZIP`、`NEW_ZIP`、`OLD_LOOKUP`、`AGE_ZIP`、`CHUNKS_DIR` 和 `EXTERNAL_ANALYSIS`。`OUT` 应指向新的输出目录。几何比较需要 Shapely 和 pyshp。脚本使用已下载文件与随包分块哈希清单。

```sh
mkdir -p "$OUT"
python -B extract_lookup.py --new-zip "$NEW_ZIP" --output "$OUT/lookup2021.csv"
python -B compare_msoa.py --old-zip "$OLD_ZIP" --new-zip "$NEW_ZIP" \
  --old-lookup "$OLD_LOOKUP" --new-lookup "$OUT/lookup2021.csv" --output-dir "$OUT/geometry"
python -B aggregate_flows.py --analysis "$EXTERNAL_ANALYSIS" --age-zip "$AGE_ZIP" \
  --chunks-dir "$CHUNKS_DIR" --comparison "$OUT/geometry/msoa_comparison.csv" --output-dir "$OUT/flows"
python -B replay_common.py --analysis "$EXTERNAL_ANALYSIS" --flows "$OUT/flows/flows.json"
```

`compare_msoa.py` 与 `aggregate_flows.py` 是将既有工作区脚本改为显式输入和输出参数的版本。本包已验证它们的命令行入口，尚未使用参数化副本重新扫描完整原始表。2021 对照表提取器已对既有边界 ZIP 测试，生成的 1,002 条对照与原审计 SHA-256 一致。模型重放检查及资源记录见 [审计摘要](AUDIT.md)。
