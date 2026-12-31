# 来源、署名与许可核查

本包包含研究代码、处理后的区级流量和 MSOA 几何比较结果。地理属性和面积结果使用 ONS、GLA 与 Ordnance Survey 地理数据，模型还使用第三方 borough GeoJSON 构造的固定质心距离。下述来源条件应随派生结果一并核查。源文件哈希保存在 [输入哈希清单](inputs/source_hashes.json)。

## ONS 与 GLA 来源

2011 年历史边界 ZIP 内含 `Geography-licensing.pdf`。该文件说明数字边界使用 Open Government Licence 和 Ordnance Survey OpenData licence，并要求以下两条署名。该文件还提醒使用者核查其他机构的知识产权。 [OS OpenData 现行产品说明](https://www.ordnancesurvey.co.uk/products/open-data) · [OGL 2.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/2/) · [OGL 3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)

> Contains National Statistics data © Crown copyright and database right 2012
>
> Contains Ordnance Survey data © Crown copyright and database right 2012

GLA 统计边界数据页标示 Open Government Licence 2.0，并列出以下地理数据署名。2021 年 MSOA ZIP 内未发现单独的许可或版权文件，尚未确认该页面的 2015 年署名对该 ZIP 中每个数据层的具体适用情况。ONS 当前地理许可页还要求核查适用的数据年份和第三方权利。 [GLA 统计边界目录](https://data.london.gov.uk/dataset/statistical-gis-boundary-files-for-london-20od9) · [ONS 地理数据许可](https://www.ons.gov.uk/methodology/geography/licences)

> Contains National Statistics data © Crown copyright and database right 2015
>
> Contains Ordnance Survey data © Crown copyright and database right 2015

ONS 公布的内容按 Open Government Licence v3.0 使用时需要保留来源及适用的版权声明，并核查任何第三方权利。2011 年 WU02EW 和 2021 年 ODWP01EW 的发布来源与具体下载渠道见下表。GLA 人口汇总数据页标示 Open Government Licence 2.0。 [ONS 版权与许可](https://www.ons.gov.uk/aboutus/transparencyandgovernance/copyright) · [GLA 历史人口](https://data.london.gov.uk/dataset/historical-census-population-expjm)

> Source: Office for National Statistics licensed under the Open Government Licence v.3.0

| 包外输入 | 用途及来源 |
|---|---|
| 2011 年 WU02EW v2 年龄 ZIP | 2011 年 16 岁及以上 OD 流量，逐行核对年龄分组。 [公开镜像](https://s3-eu-west-1.amazonaws.com/statistics.digitalresources.jisc.ac.uk/dkan/files/FLOW/wu02ew_v2/wu02ew_v2.zip) |
| 2011 年 WU03EW v2 ZIP | 可选的通勤方式逐行交叉核对，模型重放及本包汇总脚本无需它。 [公开镜像](https://s3-eu-west-1.amazonaws.com/statistics.digitalresources.jisc.ac.uk/dkan/files/FLOW/wu03ew_v2/wu03ew_v2.zip) |
| 2021 年 120 个 ODWP01EW CSV 分块 | 2021 年 16 岁及以上流量。 [ONS 可视化](https://www.ons.gov.uk/visualisations/censusorigindestination/embed/odwp01ew/) · [ONS 项目](https://github.com/ONSvisual/census-od-map) |
| 2011 年 GLA 边界 ZIP | 2011 MSOA 广义化 MHW 多边形及随包地理许可说明。 [GLA 文件](https://data.london.gov.uk/download/20od9/9ba8c833-6370-4b11-abdc-314aa020d5e0/statistical-gis-boundaries-london.zip) |
| 2021 年 GLA 边界 ZIP | 2021 MSOA 与 LAD22 属性及多边形。 [GLA 文件](https://data.london.gov.uk/download/20od9/f6d9340a-2ccb-46ad-846b-c9122b4b5d1f/LB_MSOA2021_shp.zip) |
| 2011 年 GLA OA—MSOA—LAD 对照 CSV | 2011 MSOA 与 borough 对照。 [GLA 文件](https://data.london.gov.uk/download/2og0w/4435e90b-37ba-4fbc-a474-867422f39f83/2011%20_OA-LSOA-MSOA-LA.csv) |
| GLA 1801—2021 年人口工作簿 | 整个 borough 的所有年龄人口分母。 [GLA 文件](https://data.london.gov.uk/download/expjm/2c7867e5-3682-4fdd-8b9d-c63e289b92a6/population%201801%20to%202021.xlsx) |
| 既有 borough GeoJSON | 用于固定质心及距离，行政边界年份和上游原始地理数据权利未核实。来源仓库根目录提供 MIT 许可证，署名为 Emil Culic，2014 年。该仓库声明与其上游地理数据的完整权利链均需结合具体再利用方式核查。 [GeoJSON 文件](https://raw.githubusercontent.com/radoi90/housequest-data/master/london_boroughs.geojson) · [来源仓库及许可证](https://github.com/radoi90/housequest-data) |
| 外部 `analysis.json` | 既有研究生成的区级矩阵、固定距离、全区人口和地理块。模型重放需要该输入，其 SHA-256 和字节数列于本包。 |
| 2021 MSOA 对照 CSV | 可由包内 `extract_lookup.py` 从外部 2021 GLA ZIP 生成，哈希列于本包。 |

120 个分块中有 99 个与 ONS 公开项目的 Git blob 哈希一致。其余 21 个曾从同一 ONS 站点读取两次并获得相同 SHA-256，第二份响应字节未保留，发行方独立哈希未取得。随包的 [分块清单](inputs/chunks.json) 保存当前副本的哈希和当时的核对类型。

## 包内每个文件的来源与适用条件

“本项目材料”指研究工作区编写或整理的材料。本次未在本研究目录发现明确的代码再分发许可证，本包也未为这些材料另行指定许可证。对外发布者需确认其授权。ONS、GLA、Ordnance Survey 和第三方几何来源的条件继续适用于相应派生内容。

| 文件 | 来源及条件 |
|---|---|
| `README.md` | 本项目编写的使用说明。 |
| `SOURCES.md` | 本项目整理的来源及许可说明，包含上列要求保留的署名。 |
| `report.md` | 本项目报告，引用下列 ONS、GLA 和第三方几何来源的派生结果。 |
| `AUDIT.md` | 本项目整理的核查过程与资源摘要。 |
| `aggregate_flows.py` | 本项目共同支持汇总代码的参数化副本。 |
| `compare_msoa.py` | 本项目几何比较代码的参数化副本。 |
| `extract_lookup.py` | 本项目为从 2021 GLA 边界 ZIP 生成对照表编写的代码。 |
| `fit_core.py` | 本项目条件目标模型求解代码的摘录。 |
| `replay_baseline.py` | 本项目基线重放代码的参数化副本。 |
| `replay_common.py` | 本项目共同支持模型重放代码的参数化副本。 |
| `verify_package.py` | 本项目编写的包内路径、文件、结果和隐私模式检查代码。 |
| `inputs/chunks.json` | 本项目依据 ONS 公开项目和既有下载核查整理的文件名、哈希、行数与校验类型清单。 |
| `inputs/source_hashes.json` | 本项目整理的外部输入大小与 SHA-256 清单。 |
| `results/borough_coverage.csv` | 本项目从 ONS 流量和 GLA 地理支持汇总的 borough 覆盖率。 |
| `results/fits.json` | 本项目由 ONS 流量、GLA 人口与地理支持及第三方几何衍生固定距离计算的模型结果。 |
| `results/flows.json` | 本项目从 ONS 流量和 GLA 地理支持汇总的 borough 矩阵及覆盖率。 |
| `results/geography.json` | 本项目从 GLA 2011、2021 MSOA 边界派生的摘要及无效几何修复信息，已去除本机平台和原始源路径。 |
| `results/msoa_comparison.csv` | 本项目从 GLA MSOA 属性和多边形派生的代码、行政归属、面积和 IoU 对照。 |
| `results/original_fits.json` | 本项目既有基线结果，使用 ONS 流量、GLA 人口及第三方几何衍生固定距离。 |
| `results/verification.json` | 本项目既有汇总矩阵、几何、模型和资源核对结果。 |
| `SHA256SUMS` | 本项目对上述文件生成的 SHA-256 清单。 |

外部 `analysis.json`、原始 ZIP、源分块、工作簿及第三方 GeoJSON 的具体许可和获取条件由接收者按照各来源单独核对。不同来源的版权声明和本项目代码授权需要一并考虑。
