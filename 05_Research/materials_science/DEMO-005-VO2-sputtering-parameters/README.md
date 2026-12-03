---
title: DEMO-005 VO2 反应磁控溅射参数文献案例
version: '0.1'
status: literature_extraction_pending_review
updated: '2026-12-02'
scope: 从一篇公开研究论文提取 VO2 薄膜反应磁控溅射制备条件，作为阶段07参数表与证据追溯案例；不代表用户实际设备或推荐工艺。
source: Zhang et al., Materials 2022, 15(21), 7849; DOI 10.3390/ma15217849; PMC9657141
---

# DEMO-005：VO₂ 反应磁控溅射参数文献案例

## 案例边界

本案例把论文报告的实验条件转换为可复核的参数记录，用来验证工作站的来源追溯、单位保留、缺项标记和参数表模板。它不是本项目用户的真实实验记录，也不是普适工艺窗口、设备配置建议或质量保证结论。论文使用单晶 p-Si (100) 与 r-cut sapphire 基片；本文表 1 标题说明参数对应两类基片，但没有逐个条件分别列出各基片的不同设定值。

## 论文元数据

Zhang, C.; Koughia, C.; Li, Y.; et al. “Effect of Substrate Temperature on the Structural, Optical and Electrical Properties of DC Magnetron Sputtered VO₂ Thin Films.” *Materials* **15**(21) (2022), 7849. DOI: [10.3390/ma15217849](https://doi.org/10.3390/ma15217849). [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9657141/) · [NCBI PMC XML（本文复核所用）](https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_xml/PMC9657141/unicode) · [Europe PMC 记录](https://europepmc.org/article/MED/36363006)。

NCBI PMC XML 于 2026-12-02 通过 HTTPS 获取并核对题名、期刊、卷期、页码/文章号、DOI、方法段落及表 1。PMC XML 披露 CC BY 4.0 许可。此处仅提取事实数据并自制表格，不复制论文图表。

## 报告条件

| 参数 | 论文报告值 | 单位 | 证据位置 | 备注 |
| --- | --- | --- | --- | --- |
| 靶材 | 高纯钒，99.95% | 纯度 | Methods | 品牌 Plasmionique；不代表本项目可采购或设备适配 |
| Ar 流量 | 100 | sccm | Methods | 稳定流量 |
| O₂ 流量 | 1.3 | sccm | Methods；Table 1 | 表列值 |
| 直流溅射功率 | 100 | W | Table 1 | 仅按论文报告记录，未推导功率密度 |
| 工作压力 | 1.3 | Pa | Methods | 正文表述 |
| 工作压力 | 1.33 | Pa | Table 1 | 与正文数值同时保留；可能是精度/舍入差异，但论文未解释，状态待核验 |
| 沉积时长 | 2 | h | Methods；Table 1 | 每次沉积 |
| 基片温度 | 350、400、450、500、550、600 | °C | Methods；Table 1 | 当前研究六个设定点；论文方法称六个不同温度 |
| 相组成 | ≤450°C: V₂O₅；≥500°C: VO₂ | — | Table 1 | 按表内相标注转录，不推断连续阈值或其他设备结果 |
| 基片 | 单晶 p-Si (100)、r-cut sapphire | — | Methods | 表 1 标题覆盖 Si 和 sapphire |
| 650°C 条件 | 650°C、O₂ 1.3 sccm、100 W、1.33 Pa、2 h、VO₂ | — | Table 1, row marked [17] | 应与本研究六个 TS 点分开：表内带引用 [17]，关联 Zhang et al. 2020。论文正文将 650°C 条件作为比较背景；不计作本文六个温度点之一 |
| 基片清洁 | 乙醇超声清洗，空气中干燥 | — | Methods | 超声时长、乙醇等级、干燥时长未报告，不补填 |

## 口径与证据限制

1. 正文给出的压力为 1.3 Pa，而表 1 为 1.33 Pa。两个原始写法均保留，不擅自统一有效数字，也不据此判断设备显示精度。
2. 方法段落规定当前研究的六个基片温度为 350–600°C。表 1 另列 650°C 并标记 [17]；该标记对应 Zhang et al. 2020（*Journal of Alloys and Compounds* 848, 156323, DOI 10.1016/j.jallcom.2020.156323）。650°C 仅作为引用/对照行呈现，不混入当前六组实验。
3. 论文报告总压，但未提供 Ar/O₂ 分压、靶基距离、基片偏压、靶材直径、基片转速、基片温度测量位置/误差、沉积速率或膜厚。均保持未报告。
4. 论文为公开研究的一项具体设备与材料体系。不可由此推出特定设备兼容性、可复现实验配方、普适相边界、过程安全要求或目标期刊格式标准。

## 可复用文件

- [结构化参数与证据映射](parameters.yaml)
- [CSV 参数行](parameters.csv)
- [来源提取与复核记录](SOURCE_EXTRACTION.md)
- [填好的 Markdown 参数表示例](../../../02_Templates/tables/EXPERIMENTAL_PARAMETERS_example_DEMO005.md)
- 图示背景：[DEMO-003 通用磁控溅射装置](../DEMO-003/README.md)
- 双语组合图、图注、生成与审查边界：[figure_v1/README.md](figure_v1/README.md)
- 六维图件审查记录：[DEMO-005-figure-review.yaml](../../../07_Quality_Reviews/DEMO-005-figure-review.yaml)

## 状态

`literature_extraction_pending_review`：原文数据已转录并检查差异，但尚无独立第二审阅者复核，也未按用户的实际机台资料验证可操作性。不可将本案例直接改写为用户实验数据。后续需阶段 06 质量审查记录后，才可考虑标记为案例审查完成。
