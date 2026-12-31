# Bowman 图 4、5、9、10 的独立基线复核日志

时间为 Asia/Shanghai (UTC+8)。仅复核原文图示。所有命令从本题根目录执行，单线程，无随机数，无新增依赖。对原始资料的访问均为读取主会话已下载文本、PDF 或本地缓存。完整命令和返回值由本子会话时间戳轨迹记录，原件仅私有保存，公开前须脱敏并去除第三方受限内容。

## 2026-12-30 00:30:38 至 00:31:55

- 执行 `pwd`、`ls -la`、`ls -la .private/refs`、`date --iso-8601=seconds`、`cat ../research/cache/join-night.txt`、`sed -n '133,255p' .private/refs/join.txt`、`python3 ../research/cache/find.py --site ../research/cache --show PC-1641`，读 `.private/refs/p1641.html`、`gh1641.json`、`gh4542-comments.json`。题面为专家审查，已有 #4542 只涉及瞬时符号反例。来源 [规则](https://openrsi.foundation/openrsi-physics/join.txt)、[题面](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/)、[挑战](https://github.com/OpenRSI-Foundation/physics-commons/issues/4542)。
- 用 `rg -n -i 'fig(ure)?|flux|forcing|[Dd]ata|supplement|repository|availab|https?|ftp|viscosity' .private/refs/t4.txt` 及 `sed -n` 分段核对 Bowman 全文 §§1–6、公式和参考文献开头，尤其 pp. 366–375。核对 `pdfinfo`、`qpdf --show-pages`、`pdfimages -list`、`pdfdetach -list`、`sha256sum .private/refs/t4.pdf .private/refs/t4.txt`。13 页，无嵌入文件、无位图，文内开源链接为 FFTW++ 的卷积库，未给 DNS 快照或时间序列。第二组强迫带正文与图注不同。[Bowman 2013 作者 PDF](https://www.math.ualberta.ca/~bowman/publications/t4.pdf)
- 环境为系统 Python 3.10.12，conda swift Python 3.10.15，qpdf 10.6.3，Poppler 22.02.0。探测 `which pdftotext pdfinfo pdftocairo mutool gs qpdf` 返回 1，缺 mutool。两 Python 均无 fitz、pypdf、PyPDF2、pdfminer、pdfplumber、pikepdf。改用 qpdf 和标准库。

## 2026-12-30 00:32:13 至 00:35:06

- 首次组装内嵌 Python 时 JS 字符串换行处理有误，命令尚未执行。改用原样字符串。执行 `qpdf --list-attachments .private/refs/t4.pdf` 再次确认无附件。用 `qpdf --show-object=N [--filtered-stream-data] .private/refs/t4.pdf` 经 Python subprocess 读取页、资源、表单流。页 7/8/10/11 的内容流 397/435/486/520 及资源 395/433/484/518 分别给出表单 62/63/73/74。无表单内坐标变换。每图七次 S，依次是坐标轴、蓝实线、红虚线、黑色点状零线、蓝红图例及边框。确认两个有色图例符号为路径填充。
- 首次逐行正则未去前导空格，蓝/红路径顶点误计为 560/720、601/720、493/1443、752/1443。核对遗漏行后逐行 `split()`，改得 563/724、604/724、495/1448、754/1448。各条横向坐标严格递增。图 5 蓝线起止差 −0.263 图形点。图 10 的纵轴主标仅 0 与 10²，须用小刻度位置作等距检查。
- 以 `mkdir -p .private/fig` 创建私有工作区，`python3 -B .private/fig/own_figure_tools.py` 按当前 CODEX_THREAD_ID 在本人 rollout 中筛取 response_item 的公开助手消息与工具调用、输出行，原样增量保存于 `.private/traces/figure-tools.jsonl`。

## 2026-12-30 00:35:50 至 00:38:53

- 校准按横轴首末十进刻度、纵轴零和最高标注。以 PDF 图形点为单位，四图刻度其余各点最大残差分别为 (0.002126,0.001000)、(0.001005,0.001000)、(0.001762,0.001250)、(0.001834,0.000500)。红线除首点外与半整数网格吻合至 0.00235 点以内，蓝线每个顶点的横坐标均出现于红线。未将半整数网格当作者明示的划壳方法。
- 00:36:39 先用 `pdftoppm -f 7 -l 7 -singlefile -r 288 -x 1162 -y 1590 -W 44 -H 95 .private/refs/t4.pdf` 通过 Python 管道读取图例。00:36:58 用标准库二分插值试读，同步检查纵轴全部小刻度。图 10 仅标注 0 和 100，线性解释下其他刻度为 −50、50、150 附近。
- 00:38:23 独立光栅初试，以 `pdftoppm` 按 576 dpi 渲染至内存。左轴内 4 点处只选一列找刻度，图 5 漏 −2，图 9、10 漏 0，部分列由有色线覆盖。00:38:53 改为 15 列合并近黑色像素，剔除仅一像素的孤立段，所有主刻度复原。图像仅在内存处理。

## 2026-12-30 00:39:55 至 00:43:55

- `src/bowman_figure.py` 版本 SHA-256 `401229b679b8c1c4fe1c7959b67be8e0ebf14a264e82923f64eae0a50ef3d3bd`。00:40:06 运行 `python3 -B src/bowman_figure.py .private/refs/t4.pdf > .private/fig/first-extraction.json`。00:40:34 用标准库核对结果并运行 `uptime`，当时负载 64.90/46.47/34.73，`nproc` 报 40。只继续轻量逐图单线程解析与光栅核验。
- 00:41:00 实测光栅法。每页一个 1680 × 1520 像素裁剪，色彩通道超出其余通道 70，单列至少 6 像素，优先读取上层红色，蓝色限无红色遮挡列。00:41:27 另用 216 dpi 分别渲染四图的 37 × 71 像素图例区域，核对蓝色 Π 和红色 η 以及四阶下标。`src/bowman_figure_render.py` 版本 SHA-256 `b48b0d7d5982a263891cef1429ff6fe9913a91e73b2e70f77b57a91976c40317`。00:42:31 运行 `python3 -B src/bowman_figure_render.py .private/refs/t4.pdf > .private/fig/first-render.json`。
- 00:42:57、00:43:36 各独立重跑一次。00:43:55 以 `cmp` 比较前后结果，均逐字节相同。下列各行为单独命令。

```sh
python3 -B src/bowman_figure.py .private/refs/t4.pdf > results/bowman_figure.json
python3 -B src/bowman_figure_render.py .private/refs/t4.pdf > results/bowman_figure_render.json
cmp .private/fig/first-extraction.json results/bowman_figure.json
cmp .private/fig/first-render.json results/bowman_figure_render.json
sha256sum results/bowman_figure.json results/bowman_figure_render.json
```

- 输出 SHA-256 依次为 `8d88513dd28e74ba61ed4e05ffec859718806bfbef51663de3f4d1cd27967511`、`48c213372e84cc2b6c50c855eef4adb5522d0957b5c35501b9ba7db7ed8fb643`。以论文图 3/8 检验能谱的波数区间 [10,65] 与 [51,200] 作参照，计算印刷曲线在对数波数坐标上的均值和极差。图 4/5/9/10 蓝线均值 0.15335、7.556、1.06240、165.68，红线均值 0.15239、7.510、1.06237、166.77。蓝线极差相对均值分别为 0.243%、8.465%、0.029%、2.717%。光栅读出 1433/1462 列，各图最大偏差 0.000116、0.02364、0.000448、0.206，均小于对应线宽之半。图 5 蓝线终点 −0.0304，视觉半线宽 0.0542。该差异不能单独识别数值截断漂移。

## 2026-12-30 00:45:06 至 00:45:14

- 写成英文复核说明 `notes/bowman_figure.md`。执行 `sed -n '730,835p' .private/refs/t4.txt` 核对完整参考文献，再对全文检索种子、时间平均、采样、时长、快照和数据归档等词。未在论文或 PDF 附件内找到 DNS 数据、随机种子或平均时长。完整基线范围限于作者 PDF 所绘曲线。时序相关误差、单项泵入及阻尼不能由这些图直接还原。

## 2026-12-30 00:46:29 至 00:46:43

- 首次六文件检查的内嵌脚本把零字节直接送入命令，创建进程前即被拒绝。改为原样字符串后，以 Python 标准库逐个读取两个源码、两个结果和两份说明，检查源码可编译、JSON 均含四图、无尾随空格或零字节，全部通过。最后由仅限本子会话的私有导出脚本增量收录此前调用及返回值。
