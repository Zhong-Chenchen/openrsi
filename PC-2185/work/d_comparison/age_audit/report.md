# 伦敦通勤数据年龄与对象口径复核

## 数据对象

2001 年 SWS103 的工作地统计对象为 **16–74 岁且在职的人**。2001 年人口普查表格说明将 W103 列为该年龄与就业范围内的通勤方式表。2001 年英格兰和威尔士问卷对 75 岁及以上人员设置年龄过滤，工作地地址与交通方式问题又面向普查前一周在工作的人。原项目使用的 GLA 工作簿是 SWS103 的伦敦行政区提取。 [2001 年人口普查定义与输出表](https://ukdataservice.ac.uk/app/uploads/2001_defs_filters.pdf) · [GLA 2001 区际通勤数据](https://data.london.gov.uk/dataset/borough-commuting-patterns-census-2001-2npwx)

2011 年 WU01UK、WU02EW 和 WU03EW 的工作地统计对象为 **16 岁及以上、普查前一周在职的通常居民**。WU02EW 按年龄，WU03EW 按通勤方式分别给出 MSOA 居住地到 MSOA 工作地的流量。WU02EW v2 CSV 单列 16–24、25–34、35–49、50–64、65–74、75+ 六组，因此可直接按有向居住地—工作地对汇总 75+，并将前五组相加得到 16–74。 [Nomis 数据说明](https://www.nomisweb.co.uk/sources/census_2011_od) · [ONS OD 数据指南](https://www.ons.gov.uk/file?uri=%2Fcensus%2F2011census%2F2011censusdata%2Foriginanddestinationdata%2Fsecureoriginanddestinationtables%2F2011censusoduserguide_tcm77-383888.pdf)

## 2011 年年龄分组表与一致性

先对公开镜像读取 64 KiB，检查实际 CSV 表头与样本，再下载完整 WU02EW v2 文件。压缩包大小 12,232,636 字节，SHA-256 为 `bd2bdcd90d467f648ebf6cafc608ffca28591ddffd351dd1f0c056bba5bde963`。全文件 MD5 与服务器单段 ETag 一致，ZIP 各成员 CRC 检查通过。 [英国数据服务公开镜像](https://s3-eu-west-1.amazonaws.com/statistics.digitalresources.jisc.ac.uk/dkan/files/FLOW/wu02ew_v2/wu02ew_v2.zip)

单线程顺序读取 WU02EW v2 与 WU03EW v2 的 **2,402,201 行**，每行居住地代码、工作地代码和 16+ 总数均相同。两张表的年龄分项和通勤方式分项也分别加总到同一总数。伦敦居住地与工作地均在内的 352,300 条 MSOA 对无重复，按伦敦行政区聚合后的 33×33 全年龄矩阵与先前保存的 WU03EW 矩阵全部一致。

| 2011 年伦敦内部的发布流量 | 16 岁及以上 | 16–74 岁 | 75 岁及以上 |
|---|---:|---:|---:|
| 全部 33×33 伦敦居住区—工作区 | 2,926,149 | 2,913,675 | 12,474 |
| 合并居住区内工作已排除 | 2,086,834 | 2,079,396 | 7,438 |

后一行先将 City of London 与 Westminster 合为一个居住区，再排除工作地位于同一合并居住区的流量。75+ 占所选 16+ 流量约 0.356%。`age_matrices_2011.json` 保存三个年龄口径的 33×33 和 32×33 有向矩阵，`age_matrices_2011_32x32.json` 保存将 City 与 Westminster 同时合并为一个工作区后的 32×32 矩阵。

ONS 于 2014 年 8 月 11 日公布修正，指出此前公布的 WU01EW、WU02EW、WU03EW 存在小范围漏计，修正使全国表格总数增加 8,599 人。此处获得的两张文件均标识为 v2，且总数逐 MSOA 对一致。2011 年公开结果受统计披露保护，所保存的是发布表中的年龄分组值。 [ONS 修正记录](https://cy.ons.gov.uk/census/2011census/2011censusdata/censusproductsissuesandcorrections)

## 固定年龄后的模型估计

沿用既有伦敦基线的固定边界、32 个居住区、面积质心距离和 2–50 km 范围。两年选定通勤流量均限制为 16–74 岁，2001 年为 1,790,290，2011 年为 2,079,396。八个地理块的两年配对删块给出下列标准误。

| 32 区通勤流模型 | 2001 γ | 2011 γ | 2011 减 2001 | 八块删块 SE |
|---|---:|---:|---:|---:|
| 双约束 PPML | 2.023451572 | 1.889738862 | −0.133712710 | 0.038353409 |
| 有向对条件模型 | — | — | −0.094958288 | 0.034384379 |

居民区对的同工作区构造组合，使用相同的年龄统一流量、距离和 496 个无序跨居住区对。下表的居民分母仍为 **所有年龄的通常居民对**，工作者分母为选定跨居住区流量中的 **16–74 岁工作者对**。两种分母保留了既有机会分析的定义。

| 工作区口径 | 居民分母 Δγ | SE | 工作者分母 Δγ | SE |
|---|---:|---:|---:|---:|
| 33 个工作区，City 与 Westminster 分开 | +0.043020996 | 0.025566817 | −0.011774418 | 0.008307559 |
| 32 个工作区，City 与 Westminster 合并 | +0.064603419 | 0.029204751 | +0.010526954 | 0.009679986 |

统一年龄前的 2011 年 16+ 口径及其相同地理删块结果一并保存在 `age_matched_fits.json`。两个年龄口径的对照采用同一位置与距离定义。居民对组合及工作区组合都是区级构造量，实际接触或同一工作场所需要其他数据。

## 在家、无固定工作地及披露控制

2011 年特殊工作地使用独立代码。伦敦通常居民中，主要在家或从家工作为 387,501，其中 75+ 为 6,836。无固定工作地为 421,194，其中 75+ 为 2,330。海上设施为 7,006，其中 75+ 为 105。英国境外为 6,255，其中 75+ 为 64。上述特殊代码均在本次固定伦敦地理工作区矩阵之外。按 WU03EW 通勤方式分类，所选伦敦地理工作区行中主要在家或从家工作的人数合计为零。 [ONS OD 数据指南](https://www.ons.gov.uk/file?uri=%2Fcensus%2F2011census%2F2011censusdata%2Foriginanddestinationdata%2Fsecureoriginanddestinationtables%2F2011censusoduserguide_tcm77-383888.pdf)

ONS 指出 2001 年英格兰和威尔士没有单独的在家工作准工作地代码，进行含区内工作者的整体比较时需考虑 2011 年相应特殊类别。项目使用的 2001 GLA 文件明确区分含及不含在家工作者的区内计数，本次跨居住区拟合删除区内工作地。ONS 将 2011 年无固定工作地的处理描述为与 2001 年相同。人们自报工作地点、居住地和就业状态，数据本身记录的是发布的居住地—工作地联系。

2001 年 OD 表使用小单元调整，并受记录交换、填补与其他人口普查误差影响。ONS 指出不同表之间以及许多区域汇总后可能出现差异。2011 年使用记录交换等披露控制。两年发布表的保护机制存在差异，逐单元年龄相加验证了发布表内部的代数一致性。 [ONS 2001 OD 指引](https://www.ons.gov.uk/census/2001censusandearlier/dataandproducts/dataandproductnotes/origindestinationguidance) · [ONS 2011 数据质量说明](https://www.ons.gov.uk/census/2011census/2011censusdata/2011censususerguide/frequentlyaskedquestions)

## 可复核文件

- `age_matrices.py` 构建并核查 2011 年分年龄矩阵，`age_matrices_2011.json` 保存详细矩阵与特殊代码汇总。
- `age_matrices_2011_32x32.json` 保存年龄统一的 32 区有向输入。初次导出时文件末尾误写了两个转义字符，随后的记录命令已修正并重新通过 JSON 解析。
- `age_matched_fits.py` 和 `age_matched_fits.json` 保存通勤与两种工作区口径拟合及逐块删除值。该拟合使用既有项目中的固定距离、人口工作簿和独立拟合函数。

数据归属为英国国家统计局，派生汇总使用 ONS 数据及伦敦地理对照表。ONS OD 指南要求对改编数据保留 ONS 与开放政府许可署名。 [ONS 署名说明](https://www.ons.gov.uk/file?uri=%2Fcensus%2F2011census%2F2011censusdata%2Foriginanddestinationdata%2Fsecureoriginanddestinationtables%2F2011censusoduserguide_tcm77-383888.pdf)
