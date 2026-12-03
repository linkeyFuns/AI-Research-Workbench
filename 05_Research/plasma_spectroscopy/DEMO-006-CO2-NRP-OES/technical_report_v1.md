---
title: DEMO-006 O I 777 nm 三重线公开数据分析记录
report_id: DEMO-006-TR-001
version: '1.1'
status: internal_example_pending_independent_review
updated: '2026-12-03'
scope: 4TU.ResearchData 公开 OES 数据的单条件示范；不代表本项目实验
source: Salden et al., 4TU.ResearchData DOI 10.4121/20254665.v1; Ceppelli et al., PSST 30 (2021), 115010
---

# DEMO-006 O I 777 nm 三重线公开数据分析记录

| 项目 | 记录 |
| --- | --- |
| 报告编号 / 版本 | DEMO-006-TR-001 / v1.1 |
| 用途 | 展示科研技术报告的来源、处理、结论和审查证据结构 |
| 数据性质 | 公开数据重绘及说明，不是用户实验数据 |
| 状态 | 内部示例，待独立审阅 |
| 对应案例 | [DEMO-006 案例说明](README.md) · [六维审查记录](../../../07_Quality_Reviews/DEMO-006-review.yaml) |
## 结论及适用范围

4TU 数据集中 E72（标称能量设置 72%）、首脉冲、延迟 105 ns 的 O I 777 nm 区间，在未平滑、未扣背景的 776.4–779.2 nm 显示窗口内共有 104 个原始样本。窗口最高样本位于 777.697323 nm；配对源拟合表报告三重线拟合中心 777.846260 nm 和 Stark FWHM 0.633243 nm。数据字典将 `center` 定义为三重线拟合中心、`j1/j2` 定义为相对组分权重；这两种信息均不能解释为某一条 O I 细结构跃迁的已确认实测线位或跃迁强度。

本报告只描述一个公开数据条件及工作站的候选线示范，不确认三条跃迁被仪器分辨，不判断局部窄样本的成因，不重算电子密度，也不把结果推广到其他脉冲、延迟或用户设备。

## 输入与来源

| 编号 / 数据项 | 来源与版本 | 未提供信息及对结论的影响 |
| --- | --- | --- |
| D01 — 公开实测 OES | `source/PSST_Ceppelli_2021_Data/Stark/Stark_E72_1st_pulse_oxygen_corrected_[20201125].txt`；4TU.ResearchData v1，CC BY 4.0；SHA-256 `61bbf6d0a30965a1962551cd7daa0edc0e6d5c6f5bc054386d3a2979b006a4ef` | 原始采集上下文与独立波长轴残差未提供，不能判断偏移原因 |
| D02 — 数据集拟合参数表 | `source/PSST_Ceppelli_2021_Data/Stark/Stark_E72_1st_pulse_oxygen_corrected_fits_[20201125].txt`；同一数据包；SHA-256 `d029195dd77c4afb18a984238c7181054153551c9a8a251ccb5b5c7a2175f1ea` | 参数映射、中心数学定义与优化细节未完整公开；仅作为数据集报告的拟合值引用 |
| D03 — 原子线候选位置 | NIST ASD 5.12，O I lines query；查询记录见 `sources.yaml`；空气波长 777.194、777.417、777.539 nm | 只用于候选对照，不能替代样品波长校准或实测归属 |
| D04 — 方法来源 | Ceppelli et al. (2021), *Plasma Sources Science and Technology* 30, 115010, DOI [10.1088/1361-6595/ac2411](https://doi.org/10.1088/1361-6595/ac2411)；Appendix A | 报告仪器 triplet-response FWHM 为 0.29 ± 0.01 nm；未获得作者原始拟合程序，需与模型审计合读 |

数据集记录：[4TU.ResearchData DOI 10.4121/20254665.v1](https://doi.org/10.4121/20254665.v1)。该许可只适用于数据集；期刊论文另受其自身访问和版权条款约束。本报告不复制论文 PDF。

## 方法与复现

1. 从数据包的 O I 校正谱文件读取对应条件，按 72% 设置、首脉冲、105 ns 延迟筛选。
2. 只取 776.4–779.2 nm 的 104 个原始样本。未重采样、平滑、扣背景、移轴或按峰阈值剔除样本；保留原始值。
3. 读取配对拟合表的 `center`、`gamma`、`Stark`、`j1`、`j2` 等字段，按数据随附 README 的定义解释；不将其重新命名为某一条细结构线的实测量。
4. 以 NIST O I 空气波长作为候选位置，参考论文报告的仪器响应宽度作量级比较。绘图、摘要和点审计由 `scripts/analyze_triplet.py` 生成，输出见 `outputs/`。该脚本运行和依赖环境证据见 `environment-demo-006.yaml`。
5. 另行执行的六排列敏感性筛查采用明示假设，只用于检验 `j1/j2` 是否能由该区间数据唯一反推；它不是对源模型的复现。所有映射及不同局部样本屏蔽结果见 `outputs/model_mapping_screen_2026-12-03.json`，具体假设见 [模型复现审计](model_reconstruction_audit.md)。

## 结果与证据

| 编号 | 观察、数值与证据位置 | 适用限制 |
| --- | --- | --- |
| E01 | 窗口内最高原始样本为 777.697323 nm、33.5762 任意单位。见 `outputs/analysis_summary.json` 和原始输入 D01。 | 单个采样点，不视为拟合线心或已确认峰位 |
| E02 | 相邻样本插值的半突出度宽度采样网格近似上界 `<0.053962 nm`，约为报告仪器 triplet FWHM 0.29 nm 的 18.6%。见 `outputs/raw_sample_audit_105ns.json`。 | 不是测得的物理线宽；不判断噪声、探测器伪影或其他原因；未自动删点 |
| E03 | 源表给出 `center=777.846260 nm`、`gamma=0.316622 nm`、`Stark=0.633243 nm`、`j1=2.398286`、`j2=0.071306`。见 D02 和 `outputs/analysis_summary.json`。 | `center` 是三重线拟合中心；映射、目标函数和参数定义仍未完全披露 |
| E04 | 三条 NIST 候选线相邻间距为 0.223 与 0.122 nm，总跨度 0.345 nm。见 `data/NIST_OI_777_triplet.csv` 和 NIST ASD 5.12。 | 论文所报仪器响应 FWHM 与细结构间距同一量级；不声称分辨了三条线 |
| E05 | 六种权重排列的最佳名次随局部样本筛查变化，多个结果误差近似并列。见 `outputs/model_mapping_screen_2026-12-03.json`。 | 依赖筛选与假设模型；不能确定作者的 `j1/j2` 映射或判断样本成因 |

## 审查与交付

已记录来源与许可证、样本筛选、原始数据保留策略、输出审查范围和模型限制。Windows 11 / CPython 3.13.14 下，依赖锁定安装与原案例脚本运行证据见环境记录；本报告文件本身尚未进行独立学科审阅。当前案例六维审查总体为 `needs_revision`；科学正确性与科研诚信门槛不因本报告的存在而视为通过。DOCX 由 `scripts/build_technical_report_docx.py` 从本 Markdown 生成；PDF 在本机 Word 导出，共 2 页 A4，并逐页进行版面检查。

归档入口：[案例目录](README.md)、[输出与图件](outputs/README_outputs.md)、[来源档案](sources.yaml)、[模型审计](model_reconstruction_audit.md)、[六维审查](../../../07_Quality_Reviews/DEMO-006-review.yaml)。


## 可编辑文档与版面检查

- [DOCX 可编辑版](technical_report_v1_1.docx)：由相邻构建脚本从本报告 Markdown 生成，依赖 `python-docx` 1.2.0。
- [PDF 阅读版](technical_report_v1_1.pdf)：在本机 Word 导出。页面为 A4，共 2 页；已逐页检查标题层级、表格换行、页脚和分页。
- 核验仅覆盖本机 Word 导出的当前版面；其他 Word/LibreOffice 版本、操作系统和目标投稿规格未测试。独立学科审阅仍待进行。

## 待核验

- 作者或数据维护者是否能提供 `j1/j2` 对应组分、`center` 的数学定义及原拟合程序/优化设置。
- 数据采集的原始上下文、波长轴标准校准残差及 777.697 nm 局部特征的来源。
- 独立审阅者对图件、谱线解释和本报告的核对。
- 若用于正式投稿，先确定目标期刊并按其官方图表和报告要求核验。
