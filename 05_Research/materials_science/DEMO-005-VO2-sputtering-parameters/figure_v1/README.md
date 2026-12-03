---
title: DEMO-005 双语组合图：沉积条件与相组成
version: '1.0'
status: internal_draft_pending_independent_review
updated: '2026-12-02'
scope: 基于公开论文报告值制作的内部双语组合图；不代表用户实验数据、工艺建议或投稿合规稿
source: Zhang et al., Materials 15(21), 7849 (2022), DOI 10.3390/ma15217849
---

# DEMO-005 双语组合图

## 文件

- `outputs/figure_zh.png`、`outputs/figure_en.png`：300 dpi 预览。
- `outputs/figure_zh.pdf`、`outputs/figure_en.pdf`：矢量 PDF，文字可提取。
- `outputs/figure_zh.svg`、`outputs/figure_en.svg`：可编辑文本 SVG。
- `figure_outline.json`、`phase_data.csv`、`make_vector_composite.py`：版式、绘图数据和生成脚本。
- `outputs/alignment_render_zh.json`、`outputs/alignment_render_en.json`：Matplotlib 最终输出的版面对齐审查结果。
- `outputs/collision_zh.json`：中文 PDF 文字碰撞审查。

## 双语图注

**中文。** 公开论文报告的 VO₂ 薄膜反应磁控溅射条件，以及基片温度与表列物相的对应关系。实心点表示本文当前研究的六个温度条件（350–600 °C）；空心方点为表 1 中带引用 [17] 的 650 °C 比较条件，不属于本文六组实验。压力按原文分别保留：正文 1.3 Pa，表 1 为 1.33 Pa。此图为据文献重新绘制的内部草稿，不是本项目的实测数据。

**English.** Reported reactive magnetron sputtering conditions for VO₂ films and the tabulated phase assignments by substrate temperature. Filled markers denote the six temperatures studied in the article (350–600 °C); the open square is the 650 °C comparison condition marked [17] in Table 1 and is not part of the six experiments. Pressure values are retained as reported: 1.3 Pa in Methods and 1.33 Pa in Table 1. This is an internally prepared literature-based draft, not data measured in this project.

## 方法与质量边界

绘图数据只来自 `phase_data.csv`，参数摘录及缺失项见案例目录的 `parameters.yaml`、`SOURCE_EXTRACTION.md`。图采用项目六色板和 `academic-compact-color` 配置，通过 figure-style 的 Matplotlib 样式函数导出；最终 PDF 的双语文字与尺寸另做检查。Matplotlib 实际输出版面对齐报告为 PASS（1 项比较，0 fail、0 warn）；中文 PDF 文本碰撞审查为 0 fail、0 warn，最小文字 6 pt。源文件静态预检结果为 18 PASS、3 WARN、0 FAIL；提示为尚未指定目标期刊、未生成 600 dpi TIFF、成图宽度 150.5 mm 需按目标要求核验。

工作站的 `workstation.py export` 样式守卫曾拒绝 SVG：它报告当前配置下 SVG 样式/色值/字体规则不匹配。此守卫未被绕过；本版由 Matplotlib 按项目 profile 导出矢量文件，并保留该限制以便后续统一样式配置。该工作站导出门未通过，不能称为其门禁通过。

本记录是初审，不构成独立审阅或投稿批准。六维质量状态见 `07_Quality_Reviews/DEMO-005-figure-review.yaml`。未经目标期刊及最终投稿规格核验，不应将预览 DPI、尺寸或字体作为投稿合规结论。

## 来源

Zhang, C.; Koughia, C.; Li, Y.; et al. “Effect of Substrate Temperature on the Structural, Optical and Electrical Properties of DC Magnetron Sputtered VO₂ Thin Films.” *Materials* 15(21) (2022), 7849. [全文与许可](https://pmc.ncbi.nlm.nih.gov/articles/PMC9657141/) · [DOI](https://doi.org/10.3390/ma15217849)。来源复核日期：2026-12-02。
